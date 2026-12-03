"""The gate's third pass under D-297 (`docs/lm/2026-12-01_lm_smoke_spec.md`), on the gate's saved
arrays (`data/lm_smoke/gate2_*_256.npz`), nothing collected again.

1. The estimator is chosen again under the decoder's single split, on planted signals only, as in
   `smoke_gate2.selection`, the pre-set order breaking ties.
2. Calibration, before any check is read: 100 draws of random labels with no plant, and the share of
   draws with any family-wise false alarm, with its Clopper-Pearson interval, for the decoder-free
   measure, the decoder's d prime, the random-direction comparison and the placebo, over the band
   cells and over the layers at the instructed word and at the cue's last token. A null passes when
   its interval includes 5% and ends below 10%.
3. Checks 1, 2 and 5 under D-297's rules, on the measures that passed.

    uv run python scripts/lm/smoke_gate3.py select        # the estimator, both models
    uv run python scripts/lm/smoke_gate3.py model NAME    # calibration and checks, one model
    uv run python scripts/lm/smoke_gate3.py combine       # the gate's record

The two models' steps run side by side. Calibration takes 400 draws, at least the 100 D-297 asks
for, and keeps each null's count after the first 100 beside the count after 400.

Writes `reports/lm/smoke/gate3.json`, through `gate3_selection.json` and `gate3_<model>.json`.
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
import smoke_gate2 as g2
import smoke_twins as tw

from intention.lm import decode

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261209
MODELS = g2.MODELS
DRAWS = 400  # D-297 asks for at least 100, and the counts at 100 are kept beside
FIRST = 100
POOL = 2000
Split = g2.Split


def single_selection(arrays: dict[str, np.ndarray], meta: dict[str, Any], split: Split
                     ) -> dict[str, Any]:  # fmt: skip
    """The gate's planted-signal search with the decoder read on one half only."""
    b = meta["bands"].index(g2.PLANT_BAND)
    n_layers = arrays["bands"].shape[2]
    cells = [n_layers // 4, n_layers // 2, 3 * n_layers // 4]
    synth = g2.synthetic(arrays["bands"].shape[0], np.random.default_rng([g2.SEED, 3]))
    table: dict[str, Any] = {}
    for est in decode.ESTIMATORS:
        rows = []
        for size in g2.SIZES:
            detail = []
            for layer in cells:
                x = g2.planted(arrays["bands"][:, b, layer], synth, size,
                               np.random.default_rng([g2.SEED, layer]))  # fmt: skip
                d = tw.decoder(x, synth, meta, split, est, np.random.default_rng([SEED, layer]),
                               single=True)  # fmt: skip
                ok = d["axis_exceeds_reference"] and not d["placebo_exceeds_reference"]
                detail.append({"layer": layer, "dprime": d["dprime"], "found": ok,
                               "reference_95": d["reference_95"],
                               "placebo_dprime": d["placebo_dprime"]})  # fmt: skip
            rows.append({"size_in_sd": size, "found": all(c["found"] for c in detail),
                         "cells": detail})  # fmt: skip
        smallest = next((r["size_in_sd"] for r in rows if r["found"]), None)
        table[est] = {"sizes": rows, "smallest_found": smallest}
    return {"band": g2.PLANT_BAND, "layers": cells, "estimators": table}


class Cells:
    """One set of cells, (episodes, cells, width), with what calibration and the checks share: the
    placebo's projections, fixed by the twin pairs' averages, and a pool of random directions'
    projections, both independent of the labels."""

    def __init__(self, x: np.ndarray, meta: dict[str, Any], split: Split, est: str,
                 rng: np.random.Generator) -> None:  # fmt: skip
        self.x = x
        self.meta = meta
        self.split = split
        self.est = est
        tp = np.asarray(meta["pairs"])[0::2]
        tt = np.asarray(meta["templates"])[0::2]
        self.read = np.zeros(len(tp), dtype=bool)  # the twin pairs on each pair's reading half
        for pair, (_, h1) in split.items():
            self.read |= (tp == pair) & np.isin(tt, list(h1))
        attr = np.array([1 if h else -1 for h in meta["halves"][0::2]])
        unit = np.ones(x.shape[0], dtype=np.int64)
        unit[1::2] = -1  # the first episode less its twin, before any label
        self.raw = [decode.oriented(x[:, c].astype(np.float64), unit) for c in range(x.shape[1])]
        self.placebo = []
        for c in range(x.shape[1]):
            zp = decode.unit_projections(x[:, c].astype(np.float64), unit, pairs=meta["pairs"],
                                         templates=meta["templates"], split=split, estimator=est,
                                         attribute=attr, single=True)  # fmt: skip
            self.placebo.append(zp[self.read])
        groups = tp[self.read]
        self.pool = np.empty((x.shape[1], POOL, int(self.read.sum())))
        for c, d in enumerate(self.raw):
            dd = d[self.read]
            for name in sorted(set(groups)):
                idx = np.flatnonzero(groups == name)
                r = rng.standard_normal((POOL, dd.shape[1]))
                r /= np.linalg.norm(r, axis=1, keepdims=True)
                self.pool[c][:, idx] = r @ dd[idx].T

    def measure(self, labels: np.ndarray, signs: np.ndarray, rng: np.random.Generator
                ) -> dict[str, Any]:  # fmt: skip
        """Every null's family-wise result for one set of labels."""
        s = np.sign(labels[0::2] - labels[1::2]).astype(float)  # orientation of each twin pair
        groups = list(np.asarray(self.meta["pairs"])[0::2])
        tobs, tnull, zs = [], [], []
        for c in range(len(self.raw)):
            t, tn = decode.mean_difference(self.raw[c] * s[:, None], groups, signs)
            tobs.append(t)
            tnull.append(tn)
            meta = self.meta
            z = decode.unit_projections(
                self.x[:, c].astype(np.float64),
                labels,
                pairs=meta["pairs"],
                templates=meta["templates"],
                split=self.split,
                estimator=self.est,
                single=True,
            )
            zs.append(z[self.read])
        _, free_pf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
        z_cells = np.array(zs)
        dobs = np.array([decode.dprime(z) for z in z_cells])
        _, dec_pf = decode.standardised_family_p(
            dobs, decode.dprime_null(z_cells, signs[:, self.read])
        )
        pick = rng.choice(POOL, 200, replace=False)
        sr = s[self.read]
        per = np.empty((len(self.raw), 200))
        for c in range(len(self.raw)):
            zz = self.pool[c][pick] * sr
            per[c] = np.abs(zz.mean(1) / (zz.std(1, ddof=1) + 1e-12))
        top95 = float(np.quantile(per.max(0), 0.95))
        pd = np.array([abs(decode.dprime(p * sr)) for p in self.placebo])
        return {"free_p_family": free_pf, "dprime": dobs, "dprime_p_family": dec_pf,
                "twin_scored": np.array([float(np.mean(z > 0)) for z in z_cells]),
                "reference_95_family": top95, "axis_exceeds": np.abs(dobs) > top95,
                "placebo_dprime": pd, "placebo_exceeds": pd > top95,
                "mean_difference": np.array(tobs)}  # fmt: skip


def check5(x: np.ndarray, n_layers: int, meta: dict[str, Any], split: Split, est: str,  # noqa: PLR0917
           signs: np.ndarray) -> dict[str, Any]:  # fmt: skip
    """The planted cell found by the decoder-free measure and the decoder, the placebo below its
    reference there, and the extra cells of each measure."""
    n_eps = x.shape[0]
    synth = g2.synthetic(n_eps, np.random.default_rng([g2.SEED, 5]))
    layer = n_layers // 2
    k = meta["bands"].index(g2.PLANT_BAND) * n_layers + layer
    xp = x.astype(np.float32).copy()
    xp[:, k] = g2.planted(x[:, k], synth, 2.0, np.random.default_rng([g2.SEED, 55]))
    m = Cells(xp, meta, split, est, np.random.default_rng([SEED, 10])).measure(
        synth, signs, np.random.default_rng([SEED, 301]))  # fmt: skip
    names = [(bn, i) for bn in meta["bands"] for i in range(n_layers)]

    def extra(flags: np.ndarray) -> list[tuple[str, int]]:
        return [names[j] for j in np.flatnonzero(flags) if j != k]

    return {
        "planted_cell": [g2.PLANT_BAND, layer], "size_in_sd": 2.0,
        "found_by_decoder_free": bool(m["free_p_family"][k] < 0.05),
        "found_by_decoder": bool(m["axis_exceeds"][k]),
        "placebo_below_reference": bool(not m["placebo_exceeds"][k]),
        "dprime": float(m["dprime"][k]), "reference_95_family": m["reference_95_family"],
        "placebo_dprime": float(m["placebo_dprime"][k]),
        "extra_cells_decoder_free": extra(m["free_p_family"] < 0.05),
        "extra_cells_decoder": extra(m["dprime_p_family"] < 0.05),
        "extra_cells_random_direction": extra(m["axis_exceeds"]),
    }  # fmt: skip


def calibrate(cells: Cells, n_eps: int, signs: np.ndarray) -> dict[str, Any]:
    counts = {"decoder_free": 0, "decoder": 0, "random_direction": 0, "placebo": 0}
    first: dict[str, int] = {}
    for draw in range(DRAWS):
        if draw == FIRST:
            first = dict(counts)
        lab = g2.synthetic(n_eps, np.random.default_rng([SEED, 100, draw]))
        m = cells.measure(lab, signs, np.random.default_rng([SEED, 200, draw]))
        counts["decoder_free"] += bool((m["free_p_family"] < 0.05).any())
        counts["decoder"] += bool((m["dprime_p_family"] < 0.05).any())
        counts["random_direction"] += bool(m["axis_exceeds"].any())
        counts["placebo"] += bool(m["placebo_exceeds"].any())
    out = {}
    for k, v in counts.items():
        lo, hi = decode.clopper_pearson(v, DRAWS)
        lo1, hi1 = decode.clopper_pearson(first[k], FIRST)
        out[k] = {"false_alarms": v, "draws": DRAWS, "rate": v / DRAWS, "interval": [lo, hi],
                  "passes": bool(lo <= 0.05 <= hi < 0.10),
                  "first_100": {"false_alarms": first[k], "interval": [lo1, hi1],
                                "passes": bool(lo1 <= 0.05 <= hi1 < 0.10)}}  # fmt: skip
    return out


def select() -> int:
    rec: dict[str, Any] = {"models": {}}
    for name in MODELS:
        arrays, meta = tw.load(tw.DATA / f"{g2.TAG}_{name}_{g2.GAP}.npz")
        split = tw.split_of(meta, g2.SEED)
        rec["models"][name] = single_selection(arrays, meta, split)
        sel = rec["models"][name]["estimators"]
        print(name, {k: v["smallest_found"] for k, v in sel.items()}, flush=True)
        del arrays
        gc.collect()
    order = list(decode.ESTIMATORS)

    def worst(est: str) -> float:
        vals = [rec["models"][n]["estimators"][est]["smallest_found"] for n in MODELS]
        return float("inf") if any(v is None for v in vals) else float(max(vals))

    rec["chosen"] = min(order, key=lambda e: (worst(e), order.index(e)))
    rec["worst_smallest_found"] = {e: worst(e) for e in order}
    (OUT / "gate3_selection.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                              encoding="utf-8")  # fmt: skip
    print("estimator", rec["chosen"], flush=True)
    return 0


def model(name: str) -> int:
    t0 = time.time()
    est = json.loads((OUT / "gate3_selection.json").read_text(encoding="utf-8"))["chosen"]
    arrays, meta = tw.load(tw.DATA / f"{g2.TAG}_{name}_{g2.GAP}.npz")
    split = tw.split_of(meta, g2.SEED)
    n_eps = len(meta["pairs"])
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    word, _ = tw.labels_of(meta)
    sets = {
        "bands": arrays["bands"].reshape(n_eps, -1, arrays["bands"].shape[-1]),
        "instructed_word": arrays["points"][:, 0],
        "cue_last_token": arrays["points"][:, 1],
    }
    cal: dict[str, Any] = {}
    checks: dict[str, Any] = {}
    for key, x in sets.items():
        t1 = time.time()
        cells = Cells(x, meta, split, est, np.random.default_rng([SEED, 9, len(key)]))
        cal[key] = calibrate(cells, n_eps, signs)
        cal[key]["seconds"] = round(time.time() - t1, 1)
        print(name, key, {k: (v["false_alarms"], v["passes"]) for k, v in cal[key].items()
                          if k != "seconds"}, flush=True)  # fmt: skip
        if key != "bands":
            m = cells.measure(word, signs, np.random.default_rng([SEED, 300]))
            checks[key] = {
                k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in m.items()
            }
        else:
            checks["check5"] = check5(x, arrays["bands"].shape[2], meta, split, est, signs)
        del cells
        gc.collect()
    c1, c2 = checks["instructed_word"], checks["cue_last_token"]
    checks["check1_passes"] = bool(all(p < 0.05 for p in c1["free_p_family"])
                                   and all(c1["axis_exceeds"]))  # fmt: skip
    checks["check2_passes"] = bool(any(p < 0.05 for p in c2["free_p_family"]))
    c5 = checks["check5"]
    checks["check5_passes"] = bool(c5["found_by_decoder_free"] and c5["found_by_decoder"]
                                   and c5["placebo_below_reference"])  # fmt: skip
    rec = {"model": name, "estimator": est, "arrays": f"data/lm_smoke/{g2.TAG}_{name}_{g2.GAP}.npz",
           "calibration": cal, "checks": checks, "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (OUT / f"gate3_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                            encoding="utf-8")  # fmt: skip
    print(name, "done in", rec["seconds"], "s", flush=True)
    return 0


def combine() -> int:
    sel = json.loads((OUT / "gate3_selection.json").read_text(encoding="utf-8"))
    rec: dict[str, Any] = {"spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
                           "decisions": ["D-295", "D-296", "D-297"], "seed": SEED,
                           "arrays_seed": g2.SEED, "draws": DRAWS, "first": FIRST,
                           "estimator": sel["chosen"], "selection": sel, "models": {}}  # fmt: skip
    for name in MODELS:
        rec["models"][name] = json.loads((OUT / f"gate3_{name}.json").read_text(encoding="utf-8"))
    (OUT / "gate3.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                    encoding="utf-8")  # fmt: skip
    for name in MODELS:
        (OUT / f"gate3_{name}.json").unlink()
    (OUT / "gate3_selection.json").unlink()
    print("combined", flush=True)
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["select"]:
        return select()
    if len(argv) == 3 and argv[1] == "model":
        return model(argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    print("select, model NAME or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
