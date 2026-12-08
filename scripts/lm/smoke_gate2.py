"""The gate rerun under D-295 and D-296 (`docs/lm/2026-12-01_lm_smoke_spec.md`): the fixed
instrument on both models at S2's size, 400 transcript episodes at a gap of 256 tokens.

1. The estimator is chosen on planted signals only. One member of each twin pair is drawn at random
   as the planted class and a random unit vector added to it at 1/16 to 2 standard deviations of
   the states along it, in the band 64 to 256 at the layers a quarter, a half and three quarters
   deep. A size is found when at all three cells the axis's absolute d prime exceeds the 95th
   percentile of 200 random unit directions' and the placebo's does not. The estimator with the
   smallest size found on both models is chosen, the difference of means, then shrinkage LDA, then
   logistic regression breaking ties.
2. Check 1, at the instructed word: in every layer the mean twin difference is significant by the
   max statistic over layers and the axis exceeds its random reference.
3. Check 2, at the cue's last token: in at least one layer the mean twin difference is significant
   by the max statistic over layers, reported with the twin difference's ratio to the control
   twin's and the decoder beside it.
4. Check 5, a vector of 2 standard deviations planted at the middle layer in the band 64 to 256: the
   axis's absolute d prime there exceeds its random reference, no other cell is significant by the
   decoder's max statistic over cells, and the placebo does not exceed its reference there. Extra
   cells are reported, with the decoder-free measure's significant cells beside them.

Real labels enter only at the cue, where the answer is known. Arrays are saved under
`data/lm_smoke/` and reused if present.

    uv run python scripts/lm/smoke_gate2.py

Writes `reports/lm/smoke/gate2.json`.
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_twins as tw

from intention.lm import decode

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261207
MODELS = ("qwen2.5-3b", "gemma-2-2b")
GAP = 256
TAG = "gate2"
SIZES = (1 / 16, 1 / 8, 1 / 4, 1 / 2, 1.0, 2.0)
PLANT_BAND = "cue end, 64 to 256"
Split = dict[str, tuple[set[int], set[int]]]


def synthetic(n_eps: int, rng: np.random.Generator) -> np.ndarray:
    first = rng.random(n_eps // 2) < 0.5
    lab = np.empty(n_eps, dtype=np.int64)
    lab[0::2] = np.where(first, 1, -1)
    lab[1::2] = -lab[0::2]
    return lab


def planted(x: np.ndarray, synth: np.ndarray, size: float, rng: np.random.Generator) -> np.ndarray:
    v = rng.standard_normal(x.shape[1])
    v = v / float(np.linalg.norm(v))
    out = x.astype(np.float64).copy()
    out[synth == 1] += size * float((out @ v).std()) * v
    return out


def selection(arrays: dict[str, np.ndarray], meta: dict[str, Any], split: Split) -> dict[str, Any]:
    b = meta["bands"].index(PLANT_BAND)
    n_layers = arrays["bands"].shape[2]
    cells = [n_layers // 4, n_layers // 2, 3 * n_layers // 4]
    synth = synthetic(arrays["bands"].shape[0], np.random.default_rng([SEED, 3]))
    table: dict[str, Any] = {}
    for est in decode.ESTIMATORS:
        rows = []
        for size in SIZES:
            detail = []
            for layer in cells:
                x = planted(arrays["bands"][:, b, layer], synth, size,
                            np.random.default_rng([SEED, layer]))  # fmt: skip
                d = tw.decoder(x, synth, meta, split, est, np.random.default_rng([SEED, layer, 1]))
                ok = d["axis_exceeds_reference"] and not d["placebo_exceeds_reference"]
                detail.append({"layer": layer, "dprime": d["dprime"],
                               "reference_95": d["reference_95"],
                               "placebo_dprime": d["placebo_dprime"], "found": ok,
                               "twin_scored": d["twin_scored"]})  # fmt: skip
            rows.append({"size_in_sd": size, "found": all(c["found"] for c in detail),
                         "cells": detail})  # fmt: skip
        smallest = next((r["size_in_sd"] for r in rows if r["found"]), None)
        table[est] = {"sizes": rows, "smallest_found": smallest}
    return {"band": PLANT_BAND, "layers": cells, "estimators": table}


def position_check(points: np.ndarray, cpoints: np.ndarray, labels: np.ndarray,
                   meta: dict[str, Any], split: Split, *, est: str, signs: np.ndarray
                   ) -> dict[str, Any]:  # fmt: skip
    """Every layer at one position: the mean twin difference and its null, the ratio to the control
    twin, and the decoder, with family-wise p over layers for both measures."""
    obs, null, zs, layers = [], [], [], []
    for i in range(points.shape[1]):
        x = points[:, i].astype(np.float64)
        t, tn = decode.mean_difference(decode.oriented(x, labels), meta["pairs"][0::2], signs)
        d = tw.decoder(x, labels, meta, split, est, np.random.default_rng([SEED, i, 2]))
        obs.append(t)
        null.append(tn)
        zs.append(d.pop("z"))
        ratio = tw.control_ratio(x, cpoints[:, i].astype(np.float64), meta,
                                 np.random.default_rng([SEED, i, 3]))  # fmt: skip
        layers.append({"mean_difference": t, "null_95": float(np.quantile(tn, 0.95)),
                       "ratio_to_control": ratio, **d})  # fmt: skip
    p, pf = decode.standardised_family_p(np.array(obs), np.array(null))
    dobs = np.array([layer["dprime"] for layer in layers])
    _, dpf = decode.standardised_family_p(dobs, decode.dprime_null(np.array(zs), signs))
    for i, layer in enumerate(layers):
        layer.update({"p": float(p[i]), "p_family": float(pf[i]), "dprime_p_family": float(dpf[i])})
    return {"layers": layers}


def check5(arrays: dict[str, np.ndarray], meta: dict[str, Any], split: Split, *, est: str,
           signs: np.ndarray) -> dict[str, Any]:  # fmt: skip
    bands = arrays["bands"]
    names = meta["bands"]
    synth = synthetic(bands.shape[0], np.random.default_rng([SEED, 5]))
    b, layer = names.index(PLANT_BAND), bands.shape[2] // 2
    cells, zs, tobs, tnull = [], [], [], []
    at_cell: dict[str, Any] = {}
    for bi, name in enumerate(names):
        for i in range(bands.shape[2]):
            here = (bi, i) == (b, layer)
            x = bands[:, bi, i].astype(np.float64)
            if here:
                x = planted(bands[:, b, layer], synth, 2.0, np.random.default_rng([SEED, 55]))
            d = tw.decoder(x, synth, meta, split, est, np.random.default_rng([SEED, bi, i]),
                           reference=here)  # fmt: skip
            t, tn = decode.mean_difference(decode.oriented(x, synth), meta["pairs"][0::2], signs)
            cells.append((name, i))
            zs.append(d.pop("z"))
            tobs.append(t)
            tnull.append(tn)
            if here:
                at_cell = d
    dobs = np.array([decode.dprime(z) for z in zs])
    _, dpf = decode.standardised_family_p(dobs, decode.dprime_null(np.array(zs), signs))
    _, tpf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
    k = cells.index((PLANT_BAND, layer))
    extra = [cells[j] for j in np.flatnonzero(dpf < 0.05) if j != k]
    extra_free = [cells[j] for j in np.flatnonzero(tpf < 0.05) if j != k]
    passes = bool(at_cell["axis_exceeds_reference"] and not extra
                  and not at_cell["placebo_exceeds_reference"])  # fmt: skip
    return {"planted_cell": [PLANT_BAND, layer], "size_in_sd": 2.0, "cells_tested": len(cells),
            "at_planted_cell": {**at_cell, "dprime_p_family": float(dpf[k]),
                                "mean_difference_p_family": float(tpf[k])},
            "extra_cells_decoder": extra, "extra_cells_decoder_free": extra_free,
            "passes": passes}  # fmt: skip


def worst(rec: dict[str, Any], est: str) -> float:
    vals = [rec["models"][n]["selection"]["estimators"][est]["smallest_found"] for n in MODELS]
    return float("inf") if any(v is None for v in vals) else float(max(vals))


def main() -> int:
    t0 = time.time()
    rec: dict[str, Any] = {"spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
                           "decisions": ["D-295", "D-296"], "seed": SEED, "gap": GAP,
                           "sizes_in_sd": list(SIZES), "permutations": tw.PERMS,
                           "random_directions": tw.RANDOM_DIRECTIONS, "models": {}}  # fmt: skip
    paths = {}
    for name in MODELS:
        path = tw.DATA / f"{TAG}_{name}_{GAP}.npz"
        rec["models"][name] = {"seconds_collect": None}
        if not path.exists():
            t1 = time.time()
            path = tw.collect(name, GAP, TAG, SEED)
            rec["models"][name]["seconds_collect"] = round(time.time() - t1, 1)
        paths[name] = path
        print(name, "collected", flush=True)
    for name in MODELS:
        arrays, meta = tw.load(paths[name])
        split = tw.split_of(meta, SEED)
        sel = selection(arrays, meta, split)
        rec["models"][name].update({"arrays": str(paths[name].relative_to(REPO)),
                                    "commit": meta["commit"], "episodes": len(meta["pairs"]),
                                    "controls": len(meta["control_rows"]),
                                    "spellings_scored": meta["spellings_scored"],
                                    "selection": sel})  # fmt: skip
        print(name, {k: v["smallest_found"] for k, v in sel["estimators"].items()}, flush=True)
        del arrays
        gc.collect()
    order = list(decode.ESTIMATORS)
    chosen = min(order, key=lambda e: (worst(rec, e), order.index(e)))
    rec["estimator"] = {"chosen": chosen, "worst_smallest_found": {e: worst(rec, e) for e in order},
                        "any_found": worst(rec, chosen) != float("inf")}  # fmt: skip
    print("estimator", chosen, flush=True)
    for name in MODELS:
        arrays, meta = tw.load(paths[name])
        split = tw.split_of(meta, SEED)
        word, _ = tw.labels_of(meta)
        signs = decode.flips(len(word) // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
        pts, cpts = arrays["points"], arrays["control_points"]
        c1 = position_check(pts[:, 0], cpts[:, 0], word, meta, split, est=chosen, signs=signs)
        c2 = position_check(pts[:, 1], cpts[:, 1], word, meta, split, est=chosen, signs=signs)
        c5 = check5(arrays, meta, split, est=chosen, signs=signs)
        g: dict[str, Any] = {"check1": c1, "check2": c2, "check5": c5}
        g["check1_passes"] = all(lay["p_family"] < 0.05 and lay["axis_exceeds_reference"]
                                 for lay in c1["layers"])  # fmt: skip
        g["check2_passes"] = any(lay["p_family"] < 0.05 for lay in c2["layers"])
        g["check5_passes"] = g["check5"]["passes"]
        g["decoders_twin_smallest_planted_sd"] = rec["models"][name]["selection"]["estimators"][
            chosen
        ]["smallest_found"]
        rec["models"][name]["gate"] = g
        print(name, "check1", g["check1_passes"], "check2", g["check2_passes"], "check5",
              g["check5_passes"], flush=True)  # fmt: skip
        del arrays
        gc.collect()
    rec["gate_passes"] = bool(rec["estimator"]["any_found"]) and all(
        rec["models"][n]["gate"][k] for n in MODELS
        for k in ("check1_passes", "check2_passes", "check5_passes")
    )  # fmt: skip
    rec["seconds"] = round(time.time() - t0, 1)
    (OUT / "gate2.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                    encoding="utf-8")  # fmt: skip
    print("gate passes", rec["gate_passes"], "in", rec["seconds"], "s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
