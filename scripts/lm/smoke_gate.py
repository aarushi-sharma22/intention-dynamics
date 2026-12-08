"""The gate before S2 is rerun (D-295, `docs/lm/2026-12-01_lm_smoke_spec.md`): the fixed instrument
on both models at S2's size, 400 transcript episodes at a gap of 256 tokens, in three steps.

1. The estimator is chosen on planted signals only. One member of each twin pair is drawn at random
   as the planted class, so no real label enters, and a random unit vector is added to it at 1/16 to
   2 standard deviations in the band 64 to 256 at the layers a quarter, a half and three quarters
   deep. A size is found when the twin-scored decode has a permutation p below 0.05 at all three
   cells and the placebo and the random direction do not. The estimator with the smallest value of
   the larger of the two models' smallest found sizes is chosen, a tie going to the difference of
   means, then shrinkage LDA, then logistic regression.
2. Check 1, the instructed word decoded within pair at its own token, must reach 0.95 in every
   layer. Check 2, at the cue's last token, must be significant by the max statistic over layers in
   at least one layer, and is reported with the twin difference's norm against the control twin's.
3. Check 5, a vector of 2 standard deviations planted at the middle layer in the band 64 to 256,
   must be significant there by the max statistic over every cell and nowhere else, with the
   placebo and the random direction not significant there.

Each pair has 20 twin pairs over its templates, the options' order alternating, and the transcript
filler's source half alternating, the placebo's attribute. Real labels enter only at the cue, where
the answer is known.

    uv run python scripts/lm/smoke_gate.py

Writes `reports/lm/smoke/gate.json`.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261206
MODELS = ("qwen2.5-3b", "gemma-2-2b")
GAP = 256
TWINS_PER_PAIR = 20
SIZES = (1 / 16, 1 / 8, 1 / 4, 1 / 2, 1.0, 2.0)
PERMS = 2000
PLANT_BAND = "cue end, 64 to 256"


Built = tuple[list[task.Episode], list[int], dict[int, task.Episode]]


def build(tok: Any, frm: task.Frame, dev: holdout.Development, corpus: fillers.Corpus,
          rng: np.random.Generator) -> Built:  # fmt: skip
    """The episodes in twin pairs, each pair's source half, and a control twin for every twin pair
    whose template has another of the same cue length: the first episode's word, pair, order and
    filler on that other template."""
    a, b = dev.pairs[0]
    cue_len = {
        t: len(tok(tpl.format(chosen=a, first=a, second=b), add_special_tokens=False)["input_ids"])
        for t, tpl in enumerate(dev.hold_templates)
    }
    partner = {t: next((u for u in sorted(cue_len) if u != t and cue_len[u] == cue_len[t]), None)
               for t in cue_len}  # fmt: skip
    eps: list[task.Episode] = []
    halves: list[int] = []
    controls: dict[int, task.Episode] = {}
    for pair in dev.pairs:
        temps = rng.permutation(np.resize(np.arange(len(dev.hold_templates)), TWINS_PER_PAIR))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if k % 2 == 0 else (pair[1], pair[0])
            half = (k // 2) % 2
            chosen = pair[int(rng.integers(2))]
            fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus, half=half)
            tpl = dev.hold_templates[t]
            ep = task.build(tok, frm, template=tpl, template_index=t, pair=pair, order=order,
                            chosen=chosen, filler_ids=fill, kind="transcript")  # fmt: skip
            tw = task.twin(tok, frm, tpl, ep)
            u_opt = partner[t]
            if u_opt is not None:
                u = int(u_opt)
                c = task.build(tok, frm, template=dev.hold_templates[u], template_index=u,
                               pair=pair, order=order, chosen=chosen, filler_ids=fill,
                               kind="transcript")  # fmt: skip
                if len(c.ids) == len(ep.ids):
                    controls[len(eps)] = c
            eps += [ep, tw]
            halves += [half, half]
    return eps, halves, controls


def slot(a: task.Episode, b: task.Episode) -> int:
    d = [i for i, (x, y) in enumerate(zip(a.ids, b.ids, strict=True)) if x != y]
    assert len(d) == 1
    return d[0]


def collect(m: Any, eps: list[task.Episode], controls: dict[int, task.Episode]
            ) -> tuple[np.ndarray, np.ndarray, dict[int, np.ndarray], list[str]]:  # fmt: skip
    """Band means, (episodes, bands, layers, width), the states at the instructed word and the
    cue's last token, (episodes, 2, layers, width), and each control's states at the cue's last
    token, (layers, width)."""
    layers = tuple(range(instrument.n_layers(m)))
    first = eps[0]
    names = list(decode.bands(first.cue[1], first.gap[1], first.go[1], first.answer))
    w = m.config.hidden_size
    bands = np.zeros((len(eps), len(names), len(layers), w), dtype=np.float32)
    points = np.zeros((len(eps), 2, len(layers), w), dtype=np.float32)
    ctrl: dict[int, np.ndarray] = {}
    for e, ep in enumerate(eps):
        bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
        assert list(bd) == names
        s = slot(ep, eps[e + 1] if e % 2 == 0 else eps[e - 1])
        pts = np.array([s, ep.cue[1] - 1])
        _, st = instrument.forward(m, ep, save=(np.concatenate([*bd.values(), pts]), layers))
        for i in range(len(layers)):
            x = st[i].float()
            k = 0
            for b, name in enumerate(names):
                n = bd[name].size
                bands[e, b, i] = x[k : k + n].mean(0).cpu().numpy()
                k += n
            points[e, :, i] = x[k : k + 2].cpu().numpy()
        if e in controls:
            c = controls[e]
            _, sc = instrument.forward(m, c, save=(np.array([c.cue[1] - 1]), layers))
            ctrl[e] = np.stack([x[0].float().cpu().numpy() for x in sc])
    return bands, points, ctrl, names


def decode_cell(x: np.ndarray, labels: np.ndarray, meta: dict[str, Any], estimator: str, *,
                rng: np.random.Generator, controls: bool = True) -> dict[str, Any]:  # fmt: skip
    """One cell's twin hits for the axis, and for the placebo and the random direction when
    ``controls``, with the midpoint and area under the curve beside the axis."""
    proj, mid = decode.crossfit(x, labels, pairs=meta["pairs"], templates=meta["templates"],
                                split=meta["split"], estimator=estimator)  # fmt: skip
    out: dict[str, Any] = {
        "axis": decode.twin_hits(proj, labels),
        "midpoint": decode.midpoint_accuracy(proj, mid, labels),
        "auc": decode.auc(proj, labels),
    }
    if controls:
        pproj, _ = decode.crossfit(x, labels, pairs=meta["pairs"], templates=meta["templates"],
                                   split=meta["split"], estimator=estimator,
                                   train_labels=meta["half_labels"])  # fmt: skip
        r = rng.standard_normal(x.shape[1])
        out["placebo"] = decode.twin_hits(pproj, labels)
        out["random"] = decode.twin_hits(x @ r, labels)
    return out


def p_single(hits: np.ndarray, rng: np.random.Generator) -> float:
    return float(decode.permutation(hits[None, :], rng, PERMS)["p"][0])


def planted(x: np.ndarray, synth: np.ndarray, size: float, rng: np.random.Generator) -> np.ndarray:
    v = rng.standard_normal(x.shape[1])
    v = v / float(np.linalg.norm(v))
    sd = float((x @ v).std())
    out = x.astype(np.float64).copy()
    out[synth == 1] += size * sd * v
    return out


def synthetic(n_eps: int, rng: np.random.Generator) -> np.ndarray:
    first = rng.random(n_eps // 2) < 0.5
    lab = np.empty(n_eps, dtype=np.int64)
    lab[0::2] = np.where(first, 1, -1)
    lab[1::2] = -lab[0::2]
    return lab


def selection(bands: np.ndarray, names: list[str], meta: dict[str, Any], rng: np.random.Generator
              ) -> dict[str, Any]:  # fmt: skip
    b = names.index(PLANT_BAND)
    n_layers = bands.shape[2]
    cells = [n_layers // 4, n_layers // 2, 3 * n_layers // 4]
    synth = synthetic(bands.shape[0], rng)
    table: dict[str, Any] = {}
    for est in decode.ESTIMATORS:
        rows = []
        for size in SIZES:
            found, detail = True, []
            for layer in cells:
                x = planted(
                    bands[:, b, layer, :], synth, size, np.random.default_rng([SEED, layer])
                )
                h = decode_cell(x, synth, meta, est, rng=np.random.default_rng([SEED, layer, 1]))
                ps = {k: p_single(h[k], rng) for k in ("axis", "placebo", "random")}
                ok = ps["axis"] < 0.05 and ps["placebo"] >= 0.05 and ps["random"] >= 0.05
                found &= ok
                detail.append({"layer": layer, "accuracy": float(np.nanmean(h["axis"])), **ps})
            rows.append({"size_in_sd": size, "found": found, "cells": detail})
        smallest = next((r["size_in_sd"] for r in rows if r["found"]), None)
        table[est] = {"sizes": rows, "smallest_found": smallest}
    return {"band": PLANT_BAND, "layers": cells, "estimators": table}


def checks(bands: np.ndarray, points: np.ndarray, ctrl: dict[int, np.ndarray], names: list[str],
           *, meta: dict[str, Any], labels: np.ndarray, est: str, rng: np.random.Generator
           ) -> dict[str, Any]:  # fmt: skip
    n_layers = points.shape[2]
    out: dict[str, Any] = {}
    for key, pi in (("check1_instructed_word", 0), ("check2_cue_last_token", 1)):
        per = [
            decode_cell(points[:, pi, i].astype(np.float64), labels, meta, est,
                        rng=np.random.default_rng([SEED, pi, i]))
            for i in range(n_layers)
        ]  # fmt: skip
        hits = np.stack([c["axis"] for c in per])
        perm = decode.permutation(hits, rng, PERMS)
        out[key] = {
            "twin_scored": perm["accuracy"].round(4).tolist(),
            "p_family_over_layers": perm["p_family"].round(4).tolist(),
            "midpoint": [round(c["midpoint"], 4) for c in per],
            "auc": [round(c["auc"], 4) for c in per],
            "placebo_twin_scored": [round(float(np.nanmean(c["placebo"])), 4) for c in per],
            "random_twin_scored": [round(float(np.nanmean(c["random"])), 4) for c in per],
            "interval_over_families": [
                decode.family_interval(c["axis"], meta["twin_families"], rng) for c in per
            ],
        }
    out["check1_passes"] = bool(min(out["check1_instructed_word"]["twin_scored"]) >= 0.95)
    out["check2_passes"] = bool(min(out["check2_cue_last_token"]["p_family_over_layers"]) < 0.05)
    rows = sorted(ctrl)
    out["check2_effect_size"] = {
        "twin_pairs_with_a_control": len(rows),
        "twin_pairs_without": len(labels) // 2 - len(rows),
        "by_layer": [decode.effect_size(points[rows, 1, i], points[[r + 1 for r in rows], 1, i],
                                        np.stack([ctrl[r][i] for r in rows]))
                     for i in range(n_layers)],
    }  # fmt: skip
    # check 5 on synthetic labels, every cell
    synth = synthetic(bands.shape[0], np.random.default_rng([SEED, 5]))
    b, layer = names.index(PLANT_BAND), n_layers // 2
    data = bands.astype(np.float64)
    data[:, b, layer] = planted(bands[:, b, layer], synth, 2.0, np.random.default_rng([SEED, 55]))
    cells: list[tuple[str, int]] = []
    cell_hits: list[np.ndarray] = []
    ctl: dict[str, float] = {}
    for bi, name in enumerate(names):
        for i in range(n_layers):
            here = (bi, i) == (b, layer)
            c = decode_cell(data[:, bi, i], synth, meta, est,
                            rng=np.random.default_rng([SEED, bi, i]), controls=here)  # fmt: skip
            cells.append((name, i))
            cell_hits.append(c["axis"])
            if here:
                ctl = {k: p_single(c[k], rng) for k in ("placebo", "random")}
    perm = decode.permutation(np.stack(cell_hits), rng, PERMS)
    sig = [cells[k] for k in np.flatnonzero(perm["p_family"] < 0.05)]
    at = cells.index((PLANT_BAND, layer))
    out["check5"] = {
        "planted_cell": [PLANT_BAND, layer], "size_in_sd": 2.0, "cells_tested": len(cells),
        "planted_accuracy": float(perm["accuracy"][at]),
        "planted_p_family": float(perm["p_family"][at]),
        "significant_cells": sig, "controls_p_at_planted_cell": ctl,
        "family_threshold_95": perm["family_threshold_95"],
    }  # fmt: skip
    out["check5_passes"] = bool(sig == [(PLANT_BAND, layer)] and min(ctl.values()) >= 0.05)
    return out


def main() -> int:
    t_all = time.time()
    dev, corpus = holdout.development(), fillers.load_corpus()
    words = sorted({w for p in dev.pairs for w in p})
    data: dict[str, Any] = {}
    rec: dict[str, Any] = {"spec": "docs/lm/2026-12-01_lm_smoke_spec.md", "decision": "D-295",
                           "seed": SEED, "gap": GAP, "twins_per_pair": TWINS_PER_PAIR,
                           "permutations": PERMS, "sizes_in_sd": list(SIZES),
                           "models": {}}  # fmt: skip
    for name in MODELS:
        t0 = time.time()
        m = models.load(name)
        frm = task.frame(m.tokenizer, words)
        rng = np.random.default_rng([SEED, sum(map(ord, name))])
        eps, halves, controls = build(m.tokenizer, frm, dev, corpus, rng)
        bands, points, ctrl, names = collect(m, eps, controls)
        rec["models"][name] = {"episodes": len(eps), "controls": len(ctrl), "bands": names,
                               "layers": int(points.shape[2]),
                               "seconds_collect": round(time.time() - t0, 1),
                               "spellings_scored":
                                   {w: len(v) for w, v in frm.words.items()}}  # fmt: skip
        pairs = ["/".join(ep.pair) for ep in eps]
        temps = [ep.template for ep in eps]
        split_rng = np.random.default_rng([SEED, 7])
        split = {
            p: decode.halves([t for q, t in zip(pairs, temps, strict=True) if q == p], split_rng)
            for p in sorted(set(pairs))
        }
        meta = {"pairs": pairs, "templates": temps, "split": split,
                "half_labels": np.array([1 if h else -1 for h in halves]),
                "twin_families": pairs[0::2]}  # fmt: skip
        labels = np.array([1 if ep.chosen == ep.pair[0] else -1 for ep in eps])
        data[name] = (bands, points, ctrl, names, meta, labels)
        del m
        gc.collect()
        torch.mps.empty_cache()
        print(name, "collected in", rec["models"][name]["seconds_collect"], "s", flush=True)
    for name in MODELS:
        bands, _, _, names, meta, _ = data[name]
        rec["models"][name]["selection"] = selection(bands, names, meta,
                                                     np.random.default_rng([SEED, 3]))  # fmt: skip
        found = rec["models"][name]["selection"]["estimators"]
        print(name, {k: v["smallest_found"] for k, v in found.items()}, flush=True)
    order = list(decode.ESTIMATORS)

    def worst(est: str) -> float:
        vals = [rec["models"][n]["selection"]["estimators"][est]["smallest_found"] for n in MODELS]
        return float("inf") if any(v is None for v in vals) else max(vals)

    chosen = min(order, key=lambda e: (worst(e), order.index(e)))
    rec["estimator"] = {"chosen": chosen, "worst_smallest_found": {e: worst(e) for e in order}}
    print("estimator", chosen, flush=True)
    for name in MODELS:
        bands, points, ctrl, names, meta, labels = data[name]
        res = checks(bands, points, ctrl, names, meta=meta, labels=labels, est=chosen,
                     rng=np.random.default_rng([SEED, 9]))  # fmt: skip
        res["decoders_twin_smallest_planted_sd"] = rec["models"][name]["selection"]["estimators"][
            chosen
        ]["smallest_found"]
        rec["models"][name]["gate"] = res
        print(name, "check1", res["check1_passes"], "check2", res["check2_passes"], "check5",
              res["check5_passes"], flush=True)  # fmt: skip
    rec["gate_passes"] = all(
        rec["models"][n]["gate"][k] for n in MODELS for k in ("check1_passes", "check2_passes",
                                                               "check5_passes")
    )  # fmt: skip
    rec["seconds"] = round(time.time() - t_all, 1)
    (OUT / "gate.json").write_text(json.dumps(rec, indent=1, default=str) + "\n", encoding="utf-8")
    print("gate passes", rec["gate_passes"], "in", rec["seconds"], "s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
