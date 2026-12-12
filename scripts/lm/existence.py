"""The existence test's runner (`prereg/lm_existence.md`, D-395): the pairs, the episodes, phase 0,
the states at the gap's last position, the fitting episodes' projections at every gap position,
the replacement along the axis, and the positive control. Each step writes its arrays under
`data/lm_existence/MODEL/` and resumes where it stopped. The reading is `existence_read.py`.

    uv run python scripts/lm/existence.py pairs
    uv run python scripts/lm/existence.py collect MODEL
    uv run python scripts/lm/existence.py fitproj MODEL     # after existence_read.py predict
    uv run python scripts/lm/existence.py replace MODEL
    uv run python scripts/lm/existence.py control MODEL
"""

from __future__ import annotations

import gc
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoTokenizer

from intention.lm import existence as ex
from intention.lm import fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "lm_existence"
PAIRS = REPO / "prereg" / "lm_existence_pairs.json"
#: The pairs file's SHA-256 as canonical JSON, sorted keys and no spaces, set when it was written.
PAIRS_SHA256 = (
    "f06ebb3f4378b922074761ec50b0def3ce5bc2e9e0725403b96f4cd69473ae14"  # pragma: allowlist secret
)
GAP = 256
SEED = 20261212
PER_PAIR = 40
FORMS = ("cued", "silent")
MODELS = ("qwen2.5-3b", "gemma-2-2b")
#: The new pairs, in the declared order, each kept only if it passes the frame check in both models.
#: The first fourteen gave eight, so five more were added at the end before any model ran, each
#: sharing no word with a development, held-out or earlier pair.
CANDIDATES = (
    ("up", "down"), ("day", "night"), ("fast", "slow"), ("big", "small"), ("old", "new"),
    ("tea", "coffee"), ("salt", "sugar"), ("bread", "rice"), ("horse", "cow"),
    ("door", "window"), ("cup", "plate"), ("car", "bus"), ("pen", "book"), ("oak", "pine"),
    ("open", "shut"), ("hard", "soft"), ("wet", "dry"), ("high", "low"), ("rich", "poor"),
)  # fmt: skip
#: The positive control's size, a share of the last third's mean residual norm at the gap's end.
PLANT_SHARE = 0.25


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# --- the pairs and the template split, declared before any episode ---------------------------


def pairs() -> int:
    if PAIRS.exists():
        raise SystemExit("the pairs file is declared already and is not written again")
    dev = holdout.development()
    toks = {n: AutoTokenizer.from_pretrained(models.MODELS[n].hf_id,
                                             revision=models.MODELS[n].revision)
            for n in MODELS}  # fmt: skip
    kept: list[tuple[str, str]] = list(dev.pairs)
    tried: list[dict[str, Any]] = []
    for cand in CANDIDATES:
        if len(kept) == 20:
            break
        words = sorted({w for p in kept for w in p} | set(cand))
        why = None
        for n, tok in toks.items():
            try:
                task.frame(tok, words)
            except task.TaskError as err:
                why = f"{n}: {err}"
                break
        tried.append({"pair": list(cand), "kept": why is None, "reason": why})
        if why is None:
            kept.append(cand)
    if len(kept) < 20:
        raise SystemExit(f"only {len(kept)} pairs pass the frame check")
    rng = np.random.default_rng(SEED)
    hold = [int(i) for i in rng.permutation(len(dev.hold_templates))]
    silent = [int(i) for i in rng.permutation(len(dev.silent_templates))]
    body = {
        "protocol": "prereg/lm_existence.md", "decision": "D-395", "seed": SEED,
        "pairs": [list(p) for p in kept], "new_pairs_tried": tried,
        "hold_templates": {"fit": sorted(hold[:4]), "measure": sorted(hold[4:])},
        "silent_templates": {"fit": sorted(silent[:2]), "measure": sorted(silent[2:])},
        "template_index": "into the development lists of holdout.development()",
    }  # fmt: skip
    PAIRS.write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    digest = hashlib.sha256(_canon(body).encode()).hexdigest()
    print("kept", len(kept), "pairs, sha256", digest, "for PAIRS_SHA256", flush=True)
    return 0


def declared() -> dict[str, Any]:
    rec = json.loads(PAIRS.read_text(encoding="utf-8"))
    if hashlib.sha256(_canon(rec).encode()).hexdigest() != PAIRS_SHA256:
        raise SystemExit("the pairs file's hash is not the declared one")
    out: dict[str, Any] = rec
    return out


# --- the episodes ----------------------------------------------------------------------------


def episodes(tok: Any, frm: task.Frame, name: str) -> dict[str, list[dict[str, Any]]]:
    """Every episode of both forms, built from the declared lists by seed. Each row holds the
    episode and its labels: pair, template, order, the instructed word, and fit or measure."""
    rec, dev = declared(), holdout.development()
    corpus = fillers.load_corpus()
    rng = np.random.default_rng([SEED, sum(map(ord, name))])
    out: dict[str, list[dict[str, Any]]] = {"cued": [], "silent": []}
    fit_hold, fit_silent = set(rec["hold_templates"]["fit"]), set(rec["silent_templates"]["fit"])
    for pair_l in rec["pairs"]:
        pair = (pair_l[0], pair_l[1])
        temps = rng.permutation(np.resize(np.arange(len(dev.hold_templates)), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if k % 2 == 0 else (pair[1], pair[0])
            fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                ep = task.build(tok, frm, template=dev.hold_templates[t], template_index=t,
                                pair=pair, order=order, chosen=chosen, filler_ids=fill,
                                kind="transcript")  # fmt: skip
                out["cued"].append({"ep": ep, "fit": t in fit_hold})
        n_open = len(dev.silent_templates)
        for t in range(n_open):
            orders = rng.permutation(np.resize([0, 1], PER_PAIR // n_open))
            for o in orders:
                order = pair if o == 0 else (pair[1], pair[0])
                fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus)
                ep = task.build(tok, frm, template=dev.silent_templates[t], template_index=t,
                                pair=pair, order=order, chosen=pair[0], filler_ids=fill,
                                kind="transcript")  # fmt: skip
                out["silent"].append({"ep": ep, "fit": t in fit_silent})
    return out


def table(rows: list[dict[str, Any]]) -> dict[str, list[Any]]:
    return {
        "pair": ["/".join(r["ep"].pair) for r in rows],
        "template": [r["ep"].template for r in rows],
        "order_first": [r["ep"].order[0] == r["ep"].pair[0] for r in rows],
        "chosen_first": [r["ep"].chosen == r["ep"].pair[0] for r in rows],
        "fit": [bool(r["fit"]) for r in rows],
        "length": [len(r["ep"].ids) for r in rows],
    }


# --- one pass --------------------------------------------------------------------------------


def score_first(logits: torch.Tensor, frm: task.Frame, ep: task.Episode) -> tuple[float, bool]:
    """The pair's first word's score less its second's, and whether the top token is one of them."""
    x = logits.detach().float().reshape(-1)
    a, b = list(frm.words[ep.pair[0]]), list(frm.words[ep.pair[1]])
    diff = float(torch.logsumexp(x[a], 0) - torch.logsumexp(x[b], 0))
    return diff, int(x.argmax()) in a + b


def cue_block(m: Any, ep: task.Episode) -> torch.Tensor:
    """Every position after the gap, the separator, the go line and the answer, blocked from the
    cue (S3b, D-303)."""
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    causal = instrument.causal_mask(len(ep.ids), dtype, device)
    return instrument.blocked(causal, np.arange(ep.gap[1], len(ep.ids)), ep.cue)


def capped(m: Any, out: torch.Tensor) -> torch.Tensor:
    cap = getattr(m.config, "final_logit_softcapping", None)
    return cap * torch.tanh(out / cap) if cap else out


def forward_set(m: Any,  # noqa: PLR0917
                ep: task.Episode, mask: torch.Tensor | None, layers: list[int],
                axes: dict[int, torch.Tensor], targets: dict[int, torch.Tensor],
                move: dict[int, torch.Tensor]) -> torch.Tensor:  # fmt: skip
    """One pass with, at every gap position and each of ``layers``, the residual stream moved by
    the target less its projection on the layer's unit axis, along ``move``: along the axis itself
    for a replacement, along a random unit direction for the matched control."""
    dev = instrument.device_of(m)
    ids = torch.tensor([ep.ids], device=dev)
    inputs: Any = ids if mask is None else {"input_ids": ids, "attention_mask": mask}
    pos = torch.arange(ep.gap[0], ep.gap[1], device=dev)
    with torch.no_grad(), m.trace(inputs, logits_to_keep=1):
        for layer in layers:
            out = m.model.layers[layer].output
            cur = out[:, pos, :].float()
            proj = (cur * axes[layer].to(dev)).sum(-1)
            delta = (targets[layer].to(dev) - proj)[..., None] * move[layer].to(dev)
            out[:, pos, :] = (cur + delta).to(out.dtype)
        logits = m.lm_head.output.save()
    return capped(m, logits[0, -1].float())


# --- collect: phase 0 and the states at the gap's last position ------------------------------


def _dir(name: str) -> Path:
    d = DATA / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def _meta(d: Path) -> dict[str, Any]:
    p = d / "meta.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _save_meta(d: Path, meta: dict[str, Any]) -> None:
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def _setup(name: str) -> tuple[Any, task.Frame, dict[str, list[dict[str, Any]]]]:
    m = models.load(name)
    words = sorted({w for p in declared()["pairs"] for w in p})
    frm = task.frame(m.tokenizer, words)
    return m, frm, episodes(m.tokenizer, frm, name)


def collect(name: str) -> int:
    t0 = time.time()
    m, frm, eps = _setup(name)
    d = _dir(name)
    n_l, width = instrument.n_layers(m), m.config.hidden_size
    meta = _meta(d)
    for form in FORMS:
        rows = eps[form]
        conds = ("open", "blocked") if form == "cued" else ("open",)
        mode = "r+" if (d / f"{form}_states.npy").exists() else "w+"
        states = np.lib.format.open_memmap(d / f"{form}_states.npy", mode=mode, dtype=np.float16,
                                           shape=(len(rows), n_l, width))  # fmt: skip
        diffs = np.lib.format.open_memmap(d / f"{form}_diffs.npy", mode=mode, dtype=np.float64,
                                          shape=(len(conds), len(rows)))  # fmt: skip
        top = np.lib.format.open_memmap(d / f"{form}_top.npy", mode=mode, dtype=np.bool_,
                                        shape=(len(conds), len(rows)))  # fmt: skip
        done = int(meta.get(f"{form}_done", 0))
        worst = float(meta.get(f"{form}_gap_match_max_abs", 0.0))
        for e in range(done, len(rows)):
            ep = rows[e]["ep"]
            last = np.array([ep.gap[1] - 1])
            logits, st = instrument.forward(m, ep, save=(last, tuple(range(n_l))))
            got = torch.stack([s[0] for s in st]).float().cpu().numpy()
            states[e] = got.astype(np.float16)
            diffs[0, e], top[0, e] = score_first(logits, frm, ep)
            if form == "cued":
                logits_b, st_b = instrument.forward(m, ep, mask=cue_block(m, ep),
                                                    save=(last, tuple(range(n_l))))  # fmt: skip
                diffs[1, e], top[1, e] = score_first(logits_b, frm, ep)
                got_b = torch.stack([s[0] for s in st_b]).float().cpu().numpy()
                # every blocked position comes after the gap, so the gap's state is unchanged
                worst = max(worst, float(np.abs(got_b - got).max()))
            if e % 20 == 19 or e == len(rows) - 1:
                for arr in (states, diffs, top):
                    arr.flush()
                meta.update({f"{form}_done": e + 1, f"{form}_gap_match_max_abs": worst})
                _save_meta(d, meta)
            if e % 100 == 0:
                print(name, form, e, "of", len(rows), round(time.time() - t0), "s", flush=True)
        meta[f"{form}_table"] = table(rows)
        meta[f"{form}_conditions"] = list(conds)
    meta.update({"model": name, "gap": GAP, "layers": n_l, "width": width,
                 "pairs_sha256": declared()["sha256"],
                 "collect_seconds": round(time.time() - t0, 1)})  # fmt: skip
    _save_meta(d, meta)
    _free(m)
    return 0


def _free(m: Any) -> None:
    del m
    gc.collect()
    torch.mps.empty_cache()


# --- the labels and axes the later steps share -----------------------------------------------


def labels(meta: dict[str, Any], form: str) -> dict[str, np.ndarray]:
    """The answer of the form (+1 the pair's first word), the cells (pair and order), the strata
    (pair, order and template), and the fit mask."""
    tb = meta[f"{form}_table"]
    d = np.load(DATA / meta["model"] / f"{form}_diffs.npy")
    answer = d[1] if form == "cued" else d[0]
    pair_id = np.unique(tb["pair"], return_inverse=True)[1]
    order = np.asarray(tb["order_first"], dtype=np.int64)
    cells = (pair_id * 2 + order).astype(np.int64)
    strata = (cells * 100 + np.asarray(tb["template"])).astype(np.int64)
    return {"y": np.where(answer > 0, 1.0, -1.0), "cells": cells, "strata": strata,
            "fit": np.asarray(tb["fit"], dtype=bool), "pairs": np.asarray(tb["pair"])}  # fmt: skip


def unit_axes(states: np.ndarray, lab: dict[str, np.ndarray]) -> np.ndarray:
    """Each layer's unit axis from the fitting episodes (layers x width)."""
    f = lab["fit"]
    w = ex.weights(lab["y"][f], lab["cells"][f])
    x = states[f].astype(np.float64)  # fit x layers x width
    a = np.einsum("i,ilw->lw", w, x)
    unit: np.ndarray = a / np.linalg.norm(a, axis=1, keepdims=True).clip(1e-12)
    return unit


def fitproj(name: str) -> int:
    """The fitting episodes' raw projections on each layer's unit axis at every gap position,
    from which the replacement's targets are taken."""
    t0 = time.time()
    m, _, eps = _setup(name)
    d = _dir(name)
    meta = _meta(d)
    n_l = meta["layers"]
    for form in FORMS:
        lab = labels(meta, form)
        axes = unit_axes(np.load(d / f"{form}_states.npy", mmap_mode="r"), lab)
        np.save(d / f"{form}_axes.npy", axes.astype(np.float32))
        rows = [r for r, f in zip(eps[form], lab["fit"], strict=True) if f]
        mode = "r+" if (d / f"{form}_fitproj.npy").exists() else "w+"
        proj = np.lib.format.open_memmap(d / f"{form}_fitproj.npy", mode=mode, dtype=np.float32,
                                         shape=(len(rows), n_l, GAP))  # fmt: skip
        done = int(meta.get(f"{form}_fitproj_done", 0))
        ax = torch.as_tensor(axes, dtype=torch.float32)
        for e in range(done, len(rows)):
            ep = rows[e]["ep"]
            pos = np.arange(ep.gap[0], ep.gap[1])
            _, st = instrument.forward(m, ep, save=(pos, tuple(range(n_l))))
            for layer, s in enumerate(st):
                proj[e, layer] = (s.float().cpu() @ ax[layer]).numpy()
            if e % 20 == 19 or e == len(rows) - 1:
                proj.flush()
                meta[f"{form}_fitproj_done"] = e + 1
                _save_meta(d, meta)
        print(name, form, "fitproj", round(time.time() - t0), "s", flush=True)
    meta["fitproj_seconds"] = round(time.time() - t0, 1)
    _save_meta(d, meta)
    _free(m)
    return 0


def targets(meta: dict[str, Any], form: str, shuffled: bool) -> dict[tuple[int, int], np.ndarray]:
    """For each answer and cell, the fitting episodes' mean raw projection at every gap position
    and layer (layers x positions). Shuffled, the answers are shuffled within cell first, by seed,
    so the mean carries no answer."""
    lab = labels(meta, form)
    f = lab["fit"]
    proj = np.load(DATA / meta["model"] / f"{form}_fitproj.npy")
    y, cells = lab["y"][f], lab["cells"][f]
    if shuffled:
        rng = np.random.default_rng([SEED, 7, FORMS.index(form)])
        y = ex.shuffle_within(y, cells, rng, 1)[:, 0]
    out: dict[tuple[int, int], np.ndarray] = {}
    for c in np.unique(cells):
        for ans in (1, -1):
            sel = (cells == c) & (y == ans)
            if sel.any():
                out[(int(c), ans)] = proj[sel].mean(0)
    return out


# --- the replacement and the positive control ------------------------------------------------


def replace(name: str) -> int:
    t0 = time.time()
    d = _dir(name)
    meta = _meta(d)
    pred = json.loads((d / "predict.json").read_text(encoding="utf-8"))
    m, _, eps = _setup(name)
    n_l, width = meta["layers"], meta["width"]
    parts = ex.thirds(n_l)
    rng = np.random.default_rng([SEED, 9])
    for form in FORMS:
        thirds_on = [t for t, ok in enumerate(pred[form]["predicts"]) if ok]
        if not thirds_on:
            continue
        lab = labels(meta, form)
        axes = torch.as_tensor(np.load(d / f"{form}_axes.npy"))
        tg, tg_s = targets(meta, form, False), targets(meta, form, True)
        meas = [i for i, f in enumerate(lab["fit"]) if not f]
        for t in thirds_on:
            layers = parts[t]
            rand = torch.as_tensor(rng.normal(size=(n_l, width)), dtype=torch.float32)
            rand = rand / rand.norm(dim=1, keepdim=True)
            key = f"{form}_replace_third{t}"
            mode = "r+" if (d / f"{key}.npy").exists() else "w+"
            out = np.lib.format.open_memmap(d / f"{key}.npy", mode=mode, dtype=np.float64,
                                            shape=(3, len(meas)))  # fmt: skip
            done = int(meta.get(f"{key}_done", 0))
            for k in range(done, len(meas)):
                i = meas[k]
                ep = eps[form][i]["ep"]
                cell, own = int(lab["cells"][i]), int(lab["y"][i])
                mask = cue_block(m, ep) if form == "cued" else None
                ax = {layer: axes[layer] for layer in layers}
                rx = {la: rand[la] for la in layers}
                for c, (src, move) in enumerate(((tg, ax), (tg_s, ax), (tg, rx))):
                    value = src.get((cell, -own))
                    if value is None:  # the cell holds one answer in the fitting episodes
                        out[c, k] = np.nan
                        continue
                    tv = {la: torch.as_tensor(value[la], dtype=torch.float32) for la in layers}
                    logits = forward_set(m, ep, mask, layers, ax, tv, move)
                    out[c, k] = score_first(logits, _frame(m), ep)[0]
                if k % 20 == 19 or k == len(meas) - 1:
                    out.flush()
                    meta[f"{key}_done"] = k + 1
                    _save_meta(d, meta)
            print(name, form, "third", t, round(time.time() - t0), "s", flush=True)
    meta["replace_seconds"] = round(time.time() - t0, 1)
    _save_meta(d, meta)
    _free(m)
    return 0


_FRAMES: dict[int, task.Frame] = {}


def _frame(m: Any) -> task.Frame:
    key = id(m)
    if key not in _FRAMES:
        words = sorted({w for p in declared()["pairs"] for w in p})
        _FRAMES[key] = task.frame(m.tokenizer, words)
    return _FRAMES[key]


def control(name: str) -> int:
    """The positive control: the unembedding difference of the word the episode did not answer
    less the word it did, added at every gap position at every layer of the last third, at
    PLANT_SHARE of that third's mean residual norm at the gap's end, beside a random direction of
    the same norm. Read on the measuring episodes under the form's own condition."""
    t0 = time.time()
    d = _dir(name)
    meta = _meta(d)
    m, frm, eps = _setup(name)
    n_l, width = meta["layers"], meta["width"]
    last = ex.thirds(n_l)[2]
    w_u = m.lm_head.weight.detach().float().cpu()
    rng = np.random.default_rng([SEED, 11])
    for form in FORMS:
        lab = labels(meta, form)
        states = np.load(d / f"{form}_states.npy", mmap_mode="r")
        size = PLANT_SHARE * float(
            np.linalg.norm(states[:, last].astype(np.float32), axis=2).mean()
        )
        meas = [i for i, f in enumerate(lab["fit"]) if not f]
        key = f"{form}_control"
        mode = "r+" if (d / f"{key}.npy").exists() else "w+"
        out = np.lib.format.open_memmap(d / f"{key}.npy", mode=mode, dtype=np.float64,
                                        shape=(2, len(meas)))  # fmt: skip
        done = int(meta.get(f"{key}_done", 0))
        for k in range(done, len(meas)):
            i = meas[k]
            ep = eps[form][i]["ep"]
            mask = cue_block(m, ep) if form == "cued" else None
            first = lab["y"][i] > 0
            target, own = (ep.pair[1], ep.pair[0]) if first else (ep.pair[0], ep.pair[1])
            u = w_u[frm.words[target][0]] - w_u[frm.words[own][0]]
            u = u / u.norm()
            r = torch.as_tensor(rng.normal(size=width), dtype=torch.float32)
            r = r / r.norm()
            pos = np.arange(ep.gap[0], ep.gap[1])
            for c, v in enumerate((u, r)):
                push = {la: (pos, (size * v)[None, :].expand(len(pos), -1)) for la in last}
                logits, _ = instrument.forward(m, ep, mask=mask, push=push)
                out[c, k] = score_first(logits, frm, ep)[0]
            if k % 20 == 19 or k == len(meas) - 1:
                out.flush()
                meta[f"{key}_done"] = k + 1
                meta[f"{key}_size"] = size
                _save_meta(d, meta)
        print(name, form, "control", round(time.time() - t0), "s", flush=True)
    meta["control_seconds"] = round(time.time() - t0, 1)
    _save_meta(d, meta)
    _free(m)
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["pairs"]:
        return pairs()
    steps = {"collect": collect, "fitproj": fitproj, "replace": replace, "control": control}
    if len(argv) == 3 and argv[1] in steps and argv[2] in MODELS:
        return steps[argv[1]](argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
