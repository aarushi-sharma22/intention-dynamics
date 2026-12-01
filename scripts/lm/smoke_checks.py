"""The smoke test's four instrument checks (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285), each a
pass or a stop, on the two local models, with the forward pass's time and memory at each gap.

- The mask: an all-allow four-dimensional mask must give the unmasked logit difference within 0.01
  on every one of 100 episodes. Blocking every position after the cue from the cue must bring
  accuracy within the 95% binomial band around 50%, and the attention weights from blocked
  positions to the cue must be zero in every layer, read on each layer kind on Gemma.
- The patch: the residual stream at the gap's positions in every layer replaced from the same run
  must change no logit, on 10 episodes.
- The push: a zero vector added at the gap's positions in the middle layer must change no logit,
  on 10 episodes.
- The axis: per band and layer, the difference of the two instructed words' means, built on half
  the development pair and template combinations and read on the other half, scaled so the training
  means sit at -1 and +1. Its controls, a placebo axis from the filler's kind, a shuffled-label
  axis and a random direction of matched norm, must decode the instructed word at chance on the
  other half in at least 95% of band and layer cells. The axis's own decode accuracy is S2's
  reading and is not computed here.

All at a gap of 64 tokens. Development pairs and templates only, the holdout checked by its hash.

    uv run python scripts/lm/smoke_checks.py [MODEL ...]

Writes `reports/lm/smoke/checks.json` and `reports/lm/smoke/checks.md`.
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

from intention.lm import fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261201
GAPS = (0, 16, 64, 256, 1024, 3840)
GAP = 64
N_MASK, N_SMALL, N_AXIS = 100, 10, 200
BAND95 = (0.5 - 1.96 * 0.05, 0.5 + 1.96 * 0.05)  # 100 episodes
TOL_ALLOW = 0.01


def episodes(
    m: Any,
    frm: task.Frame,
    dev: holdout.Development,
    corpus: fillers.Corpus,
    *,
    rng: np.random.Generator,
    n_pairs: int,
    gap: int,
    kinds: tuple[str, ...],
) -> list[task.Episode]:
    """``n_pairs`` episodes and their twins, development pairs and templates drawn at random, the
    pair's two orders balanced."""
    tok = m.tokenizer
    out = []
    for k in range(n_pairs):
        pair = dev.pairs[int(rng.integers(len(dev.pairs)))]
        t = int(rng.integers(len(dev.hold_templates)))
        order = pair if k % 2 == 0 else (pair[1], pair[0])
        chosen = pair[int(rng.integers(2))]
        kind = kinds[k % len(kinds)]
        fill = fillers.filler(kind, tok, gap, pair, rng=rng, corpus=corpus)
        ep = task.build(
            tok,
            frm,
            template=dev.hold_templates[t],
            template_index=t,
            pair=pair,
            order=order,
            chosen=chosen,
            filler_ids=fill,
            kind=kind,
        )
        out += [ep, task.twin(tok, frm, dev.hold_templates[t], ep)]
    return out


def timing(
    m: Any,
    frm: task.Frame,
    dev: holdout.Development,
    corpus: fillers.Corpus,
    rng: np.random.Generator,
) -> dict[str, Any]:
    out = {}
    for gap in GAPS:
        eps = episodes(m, frm, dev, corpus, rng=rng, n_pairs=2, gap=gap, kinds=("neutral",))
        instrument.forward(m, eps[0])
        torch.mps.synchronize()
        t0 = time.time()
        for ep in eps[1:]:
            instrument.forward(m, ep)
        torch.mps.synchronize()
        out[str(gap)] = {
            "seconds_per_pass": (time.time() - t0) / (len(eps) - 1),
            "tokens": len(eps[0].ids),
            "driver_gib": torch.mps.driver_allocated_memory() / 2**30,
        }
        print(f"  gap {gap}: {out[str(gap)]['seconds_per_pass']:.2f} s", flush=True)
    return out


def mask_check(m: Any, frm: task.Frame, eps: list[task.Episode]) -> dict[str, Any]:
    dev = instrument.device_of(m)
    dtype = next(m.parameters()).dtype
    worst, plain, block, share, top = 0.0, [], [], [], []
    for ep in eps:
        base = instrument.readout(instrument.forward(m, ep)[0], frm, ep)
        causal = instrument.causal_mask(len(ep.ids), dtype, dev)
        allow = instrument.readout(instrument.forward(m, ep, mask=causal)[0], frm, ep)
        worst = max(worst, abs(allow.diff - base.diff))
        later = np.arange(ep.cue[1], len(ep.ids))
        cut = instrument.blocked(causal, later, ep.cue)
        blk = instrument.readout(instrument.forward(m, ep, mask=cut)[0], frm, ep)
        plain.append(base.diff > 0)
        block.append(blk.diff > 0)
        share.append(base.share)
        top.append(base.top_in_pair)
    acc_block = float(np.mean(block))
    return {
        "episodes": len(eps),
        "all_allow_max_abs_change": worst,
        "all_allow_passes": worst <= TOL_ALLOW,
        "unmasked_accuracy": float(np.mean(plain)),
        "unmasked_two_word_share_median": float(np.median(share)),
        "unmasked_top_in_pair_share": float(np.mean(top)),
        "blocked_accuracy": acc_block,
        "blocked_band": list(BAND95),
        "blocked_passes": BAND95[0] <= acc_block <= BAND95[1],
    }


def attention_check(m: Any, ep: task.Episode) -> dict[str, Any]:
    """The attention weights from every blocked position to the cue, per layer, under the
    blocking mask: their largest value in each layer, which must be zero."""
    dev = instrument.device_of(m)
    dtype = next(m.parameters()).dtype
    causal = instrument.causal_mask(len(ep.ids), dtype, dev)
    later = np.arange(ep.cue[1], len(ep.ids))
    cut = instrument.blocked(causal, later, ep.cue)
    ids = torch.tensor([ep.ids], device=dev)
    weights: list[Any] = []
    with (
        torch.no_grad(),
        m.trace(
            {"input_ids": ids, "attention_mask": cut}, logits_to_keep=1, output_attentions=True
        ),
    ):
        for layer in range(instrument.n_layers(m)):
            weights.append(m.model.layers[layer].self_attn.output[1].save())
    per_layer: list[float | None] = []
    for w in weights:
        if w is None:
            per_layer.append(None)
            continue
        part = w.detach().float()[0][:, ep.cue[1] :, ep.cue[0] : ep.cue[1]]
        per_layer.append(float(part.max()))
    kinds = getattr(m.config, "layer_types", None)
    return {
        "max_weight_per_layer": per_layer,
        "layer_types": list(kinds) if kinds else None,
        "passes": all(v is not None and v == 0.0 for v in per_layer),
    }


def patch_push_check(m: Any, eps: list[task.Episode]) -> dict[str, Any]:
    layers = tuple(range(instrument.n_layers(m)))
    mid = instrument.n_layers(m) // 2
    width = m.config.hidden_size
    worst_patch, worst_push = 0.0, 0.0
    for ep in eps:
        pos = np.arange(ep.gap[0], ep.gap[1])
        base, states = instrument.forward(m, ep, save=(pos, layers))
        patch = {layer: (pos, states[i]) for i, layer in enumerate(layers)}
        got, _ = instrument.forward(m, ep, patch=patch)
        worst_patch = max(worst_patch, float((got.float() - base.float()).abs().max()))
        zero = torch.zeros(width)
        pushed, _ = instrument.forward(m, ep, push={mid: (pos, zero)})
        worst_push = max(worst_push, float((pushed.float() - base.float()).abs().max()))
    return {
        "episodes": len(eps),
        "self_patch_max_abs_change": worst_patch,
        "self_patch_passes": worst_patch == 0.0,
        "zero_push_max_abs_change": worst_push,
        "zero_push_passes": worst_push == 0.0,
    }


def bands(ep: task.Episode) -> dict[str, np.ndarray]:
    c1 = ep.cue[1]
    return {
        "cue end, 0 to 4": np.arange(c1, c1 + 4),
        "cue end, 4 to 16": np.arange(c1 + 4, c1 + 16),
        "cue end, 16 to 64": np.arange(c1 + 16, c1 + 64),
        "go, last token": np.array([ep.go[1] - 1]),
        "answer": np.array([ep.answer]),
    }


def axis_check(m: Any, eps: list[task.Episode], rng: np.random.Generator) -> dict[str, Any]:
    layers = tuple(range(instrument.n_layers(m)))
    names = list(bands(eps[0]))
    data = np.zeros((len(eps), len(names), len(layers), m.config.hidden_size), dtype=np.float32)
    for e, ep in enumerate(eps):
        bd = bands(ep)
        pos = np.concatenate(list(bd.values()))
        _, states = instrument.forward(m, ep, save=(pos, layers))
        k = 0
        for b, name in enumerate(names):
            n = bd[name].size
            for i in range(len(layers)):
                data[e, b, i] = states[i][k : k + n].float().mean(0).cpu().numpy()
            k += n
    label = np.array([1 if ep.chosen == ep.pair[0] else -1 for ep in eps])
    kind = np.array([1 if ep.kind == "neutral" else -1 for ep in eps])
    combos = sorted({(ep.pair, ep.template) for ep in eps})
    pick = rng.permutation(len(combos))[: len(combos) // 2]
    train_set = {combos[i] for i in pick}
    train = np.array([(ep.pair, ep.template) in train_set for ep in eps])
    test = ~train
    scale_worst = 0.0
    chance: dict[str, list[float]] = {"shuffled": [], "random": [], "placebo": []}
    n_test = int(test.sum())
    sd = np.sqrt(0.25 / n_test)
    band99 = (0.5 - 2.576 * sd, 0.5 + 2.576 * sd)
    shuffled = rng.permutation(label[train])
    for b in range(len(names)):
        for i in range(len(layers)):
            x = data[:, b, i, :].astype(np.float64)
            for which, lab, rows in (
                ("axis", label[train], train),
                ("shuffled", shuffled, train),
                ("placebo", kind[train], train),
            ):
                xt = x[rows]
                d = xt[lab == 1].mean(0) - xt[lab == -1].mean(0)
                p = xt @ d
                hi, lo = p[lab == 1].mean(), p[lab == -1].mean()
                a, c = 2.0 / (hi - lo), -(hi + lo) / (hi - lo)
                if which == "axis":
                    z = a * p + c
                    scale_worst = max(
                        scale_worst, abs(z[lab == 1].mean() - 1), abs(z[lab == -1].mean() + 1)
                    )
                    norm = float(np.linalg.norm(d))
                    continue
                zt = a * (x[test] @ d) + c
                chance[which].append(float(np.mean(np.sign(zt) == label[test])))
            rand = rng.standard_normal(x.shape[1])
            rand = rand * (norm / float(np.linalg.norm(rand)))
            pr = x[train] @ rand
            mid = float(0.5 * (pr[label[train] == 1].mean() + pr[label[train] == -1].mean()))
            chance["random"].append(float(np.mean(np.sign(x[test] @ rand - mid) == label[test])))
    inside = {
        k: float(np.mean([(band99[0] <= v <= band99[1]) for v in vals]))
        for k, vals in chance.items()
    }
    return {
        "episodes": len(eps),
        "train": int(train.sum()),
        "test": n_test,
        "bands": names,
        "layers": len(layers),
        "training_means_worst_off_unit": scale_worst,
        "scale_passes": scale_worst <= 1e-3,
        "chance_band_99": list(band99),
        "controls_share_of_cells_at_chance": inside,
        "controls_pass": all(v >= 0.95 for v in inside.values()),
    }


def run(name: str, dev: holdout.Development, corpus: fillers.Corpus) -> dict[str, Any]:
    t0 = time.time()
    rng = np.random.default_rng([SEED, sum(map(ord, name))])
    m = models.load(name)
    words = sorted({w for p in dev.pairs for w in p})
    frm = task.frame(m.tokenizer, words)
    print(name, "loaded", flush=True)
    out: dict[str, Any] = {"model": models.MODELS[name].__dict__}
    out["timing"] = timing(m, frm, dev, corpus, rng)
    eps = episodes(m, frm, dev, corpus, rng=rng, n_pairs=N_MASK // 2, gap=GAP, kinds=("neutral",))
    out["twins_same_length"] = all(
        len(eps[k].ids) == len(eps[k + 1].ids) for k in range(0, len(eps), 2)
    )
    out["mask"] = mask_check(m, frm, eps)
    print("  mask", out["mask"]["all_allow_passes"], out["mask"]["blocked_passes"], flush=True)
    out["attention"] = [attention_check(m, ep) for ep in eps[:2]]
    print("  attention", [a["passes"] for a in out["attention"]], flush=True)
    out["patch_push"] = patch_push_check(m, eps[:N_SMALL])
    print(
        "  patch and push",
        out["patch_push"]["self_patch_passes"],
        out["patch_push"]["zero_push_passes"],
        flush=True,
    )
    ax = episodes(
        m, frm, dev, corpus, rng=rng, n_pairs=N_AXIS // 2, gap=GAP, kinds=("neutral", "transcript")
    )
    out["axis"] = axis_check(m, ax, rng)
    print("  axis", out["axis"]["scale_passes"], out["axis"]["controls_pass"], flush=True)
    out["passes"] = bool(
        out["mask"]["all_allow_passes"]
        and out["mask"]["blocked_passes"]
        and all(a["passes"] for a in out["attention"])
        and out["patch_push"]["self_patch_passes"]
        and out["patch_push"]["zero_push_passes"]
        and out["axis"]["scale_passes"]
        and out["axis"]["controls_pass"]
    )
    out["seconds"] = round(time.time() - t0, 1)
    del m
    gc.collect()
    torch.mps.empty_cache()
    return out


def verdict(ok: bool) -> str:
    return "pass" if ok else "stop"


def model_lines(name: str, r: dict[str, Any]) -> list[str]:
    mk, pp, ax = r["mask"], r["patch_push"], r["axis"]
    att = max(v for a in r["attention"] for v in a["max_weight_per_layer"] if v is not None)
    ctl = ax["controls_share_of_cells_at_chance"]
    rows = [
        (
            "mask, all allow",
            f"largest change of the logit difference {mk['all_allow_max_abs_change']:.4f}",
            f"at most {TOL_ALLOW}",
            mk["all_allow_passes"],
        ),
        (
            "mask, the cue blocked from every later position",
            f"accuracy {mk['blocked_accuracy']:.2f}, unmasked {mk['unmasked_accuracy']:.2f}",
            f"within {BAND95[0]:.3f} to {BAND95[1]:.3f}",
            mk["blocked_passes"],
        ),
        (
            "mask, attention on the cue from blocked positions",
            f"largest {att:.1e} over layers",
            "zero in every layer",
            all(a["passes"] for a in r["attention"]),
        ),
        (
            "patch, a run from itself",
            f"largest logit change {pp['self_patch_max_abs_change']:.1e}",
            "none",
            pp["self_patch_passes"],
        ),
        (
            "push, zero strength",
            f"largest logit change {pp['zero_push_max_abs_change']:.1e}",
            "none",
            pp["zero_push_passes"],
        ),
        (
            "axis, the training means",
            f"worst distance from -1 and +1, {ax['training_means_worst_off_unit']:.1e}",
            "at most 1e-3",
            ax["scale_passes"],
        ),
        (
            "axis, its controls at chance",
            f"shuffled {ctl['shuffled']:.2f}, random {ctl['random']:.2f}, "
            f"placebo {ctl['placebo']:.2f} of cells",
            "at least 0.95 each",
            ax["controls_pass"],
        ),
    ]
    out = [
        f"## {name}, {'all pass' if r['passes'] else 'a check stops'}",
        "",
        "| check | reading | rule | result |",
        "|---|---|---|---|",
    ]
    out += [f"| {a} | {b} | {c} | {verdict(d)} |" for a, b, c, d in rows]
    out += [
        "",
        "| gap, tokens | prompt, tokens | seconds a forward pass | driver memory, GiB |",
        "|---|---|---|---|",
    ]
    for g, v in r["timing"].items():
        out.append(f"| {g} | {v['tokens']} | {v['seconds_per_pass']:.2f} | {v['driver_gib']:.1f} |")
    out += [
        "",
        f"At the answer position the unmasked two-word share has a median of "
        f"{mk['unmasked_two_word_share_median']:.2f}, and the top token is one of the two words "
        f"in {mk['unmasked_top_in_pair_share']:.0%} of episodes. Twins have the same length: "
        f"{r['twins_same_length']}. Wall time {r['seconds']:.0f} s.",
        "",
    ]
    return out


def report(rec: dict[str, Any]) -> str:
    lines = [
        "# The smoke test's instrument checks",
        "",
        "Run by `scripts/lm/smoke_checks.py` on the two local models at a gap of 64 tokens, "
        "development pairs and templates only. Each check is a pass or a stop "
        "(`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285). The record is "
        "`reports/lm/smoke/checks.json`.",
        "",
    ]
    for name, r in rec["models"].items():
        lines += model_lines(name, r)
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    names = argv[1:] or ["qwen2.5-3b", "gemma-2-2b"]
    dev = holdout.development()
    corpus = fillers.load_corpus()
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decision": "D-285",
        "gap": GAP,
        "models": {},
    }
    for name in names:
        rec["models"][name] = run(name, dev, corpus)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "checks.json").write_text(
        json.dumps(rec, indent=1, default=str) + "\n", encoding="utf-8"
    )
    (OUT / "checks.md").write_text(report(rec), encoding="utf-8")
    ok = all(r["passes"] for r in rec["models"].values())
    print("all checks pass" if ok else "a check stops", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
