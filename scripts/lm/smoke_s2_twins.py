"""S2 rerun under D-295 and D-296 (`docs/lm/2026-12-01_lm_smoke_spec.md`), a pilot reading whose
intervals are set by the 10 development pairs: does the instructed word leave a trace in the gap,
and how large is it next to a template change.

At one gap, for each model in turn, one model's data held at a time: 400 new transcript episodes in
twin pairs, collected by `smoke_twins.collect` and saved in half precision, then at every band and
layer:

- decoder-free, primary: the median twin difference's norm over the median control difference's,
  with its interval over families, and the mean oriented twin difference's norm against its
  within-twin null, with family-wise p over every cell;
- the decoder, secondary, with the estimator the gate chose: d prime on held-out twin pairs within
  pair against 200 random unit directions, with family-wise p, and twin-scored accuracy, the
  midpoint rule and the area under the curve beside it, deciding nothing;
- the placebo on the twin pairs' averages against the same reference;
- the secondary label, the option named first, by the decoder-free measure pooled over all pairs.

Every reading reports the smallest planted signal its decoder finds at this size, the decoder's
twin.

    uv run python scripts/lm/smoke_s2_twins.py GAP           # everything, once the gate passes
    uv run python scripts/lm/smoke_s2_twins.py GAP --free    # the decoder-free measure alone

D-297: the decoder-free measure runs without waiting for the decoder, its null first calibrated on
the reading's own arrays with 100 draws of random labels and no plant, and the decoder's reading is
added to the same arrays once it passes.

Writes `reports/lm/smoke/s2r_<gap>.json`.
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
import smoke_gate2 as gate
import smoke_twins as tw

from intention.lm import decode

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261208
MODELS = ("qwen2.5-3b", "gemma-2-2b")
TAG = "s2r"


def decoders_twin(arrays: dict[str, np.ndarray], meta: dict[str, Any], split: gate.Split,
                  est: str) -> dict[str, Any]:  # fmt: skip
    """The gate's planted-signal search at this reading's size for the chosen estimator only."""
    b = meta["bands"].index(gate.PLANT_BAND)
    n_layers = arrays["bands"].shape[2]
    cells = [n_layers // 4, n_layers // 2, 3 * n_layers // 4]
    synth = gate.synthetic(arrays["bands"].shape[0], np.random.default_rng([SEED, 3]))
    rows = []
    for size in gate.SIZES:
        ok = True
        for layer in cells:
            x = gate.planted(arrays["bands"][:, b, layer], synth, size,
                             np.random.default_rng([SEED, layer]))  # fmt: skip
            d = tw.decoder(x, synth, meta, split, est, np.random.default_rng([SEED, layer, 1]))
            ok &= d["axis_exceeds_reference"] and not d["placebo_exceeds_reference"]
        rows.append({"size_in_sd": size, "found": bool(ok)})
    smallest = next((r["size_in_sd"] for r in rows if r["found"]), None)
    return {"cells": cells, "band": gate.PLANT_BAND, "sizes": rows, "smallest_found": smallest}


def analyse(arrays: dict[str, np.ndarray], meta: dict[str, Any], est: str) -> dict[str, Any]:
    split = tw.split_of(meta, SEED)
    word, first = tw.labels_of(meta)
    signs = decode.flips(len(word) // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    bands, cbands = arrays["bands"], arrays["control_bands"]
    names = meta["bands"]
    cells: list[dict[str, Any]] = []
    zs, tobs, tnull, sobs, snull = [], [], [], [], []
    everyone = ["all"] * (len(word) // 2)
    for bi, name in enumerate(names):
        for i in range(bands.shape[2]):
            x = bands[:, bi, i].astype(np.float64)
            t, tn = decode.mean_difference(decode.oriented(x, word), meta["pairs"][0::2], signs)
            s, sn = decode.mean_difference(decode.oriented(x, first), everyone, signs)
            d = tw.decoder(x, word, meta, split, est, np.random.default_rng([SEED, bi, i]))
            zs.append(d.pop("z"))
            tobs.append(t)
            tnull.append(tn)
            sobs.append(s)
            snull.append(sn)
            ratio = tw.control_ratio(x, cbands[:, bi, i].astype(np.float64), meta,
                                     np.random.default_rng([SEED, bi, i, 1]))  # fmt: skip
            cells.append({
                "band": name, "layer": i, "ratio_to_control": ratio, "mean_difference": t,
                "mean_difference_null_95": float(np.quantile(tn, 0.95)),
                "first_named_mean_difference": s,
                "first_named_null_95": float(np.quantile(sn, 0.95)), "decoder": d,
            })  # fmt: skip
    tp, tpf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
    sp, spf = decode.standardised_family_p(np.array(sobs), np.array(snull))
    dobs = np.array([c["decoder"]["dprime"] for c in cells])
    dp, dpf = decode.standardised_family_p(dobs, decode.dprime_null(np.array(zs), signs))
    for k, c in enumerate(cells):
        c.update({
            "mean_difference_p": float(tp[k]), "mean_difference_p_family": float(tpf[k]),
            "first_named_p": float(sp[k]), "first_named_p_family": float(spf[k]),
        })  # fmt: skip
        c["decoder"].update({"dprime_p": float(dp[k]), "dprime_p_family": float(dpf[k])})
    return {"cells": cells, "cells_tested": len(cells),
            "decoders_twin": decoders_twin(arrays, meta, split, est)}  # fmt: skip


CAL_DRAWS = 100


def free_calibration(arrays: dict[str, np.ndarray], meta: dict[str, Any], signs: np.ndarray
                     ) -> dict[str, Any]:  # fmt: skip
    """D-297: the decoder-free measure's family-wise false-alarm rate over every band cell, with
    random labels and no plant, before the real labels are read."""
    bands = arrays["bands"]
    n_eps = bands.shape[0]
    raw = [decode.oriented(bands[:, b, i].astype(np.float64), np.resize([1, -1], n_eps))
           for b in range(bands.shape[1]) for i in range(bands.shape[2])]  # fmt: skip
    groups = list(np.asarray(meta["pairs"])[0::2])
    hits = 0
    for draw in range(CAL_DRAWS):
        lab = gate.synthetic(n_eps, np.random.default_rng([SEED, 100, draw]))
        s = np.sign(lab[0::2] - lab[1::2]).astype(float)
        obs, null = [], []
        for d in raw:
            t, tn = decode.mean_difference(d * s[:, None], groups, signs)
            obs.append(t)
            null.append(tn)
        _, pf = decode.standardised_family_p(np.array(obs), np.array(null))
        hits += bool((pf < 0.05).any())
    lo, hi = decode.clopper_pearson(hits, CAL_DRAWS)
    return {"false_alarms": hits, "draws": CAL_DRAWS, "rate": hits / CAL_DRAWS,
            "interval": [lo, hi], "passes": bool(lo <= 0.05 <= hi < 0.10)}  # fmt: skip


def free_reading(arrays: dict[str, np.ndarray], meta: dict[str, Any]) -> dict[str, Any]:
    """The decoder-free measure at every band cell, on the real labels, after its calibration."""
    word, first = tw.labels_of(meta)
    signs = decode.flips(len(word) // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    cal = free_calibration(arrays, meta, signs)
    out: dict[str, Any] = {"calibration": cal, "decoder": "pending its calibration (D-297)"}
    if not cal["passes"]:
        out["cells"] = None
        return out
    bands, cbands = arrays["bands"], arrays["control_bands"]
    everyone = ["all"] * (len(word) // 2)
    cells, tobs, tnull, sobs, snull = [], [], [], [], []
    for bi, name in enumerate(meta["bands"]):
        for i in range(bands.shape[2]):
            x = bands[:, bi, i].astype(np.float64)
            t, tn = decode.mean_difference(decode.oriented(x, word), meta["pairs"][0::2], signs)
            sv, sn = decode.mean_difference(decode.oriented(x, first), everyone, signs)
            ratio = tw.control_ratio(x, cbands[:, bi, i].astype(np.float64), meta,
                                     np.random.default_rng([SEED, bi, i, 1]))  # fmt: skip
            tobs.append(t)
            tnull.append(tn)
            sobs.append(sv)
            snull.append(sn)
            cells.append({
                "band": name, "layer": i, "ratio_to_control": ratio, "mean_difference": t,
                "mean_difference_null_95": float(np.quantile(tn, 0.95)),
                "first_named_mean_difference": sv,
                "first_named_null_95": float(np.quantile(sn, 0.95)),
            })  # fmt: skip
    tp, tpf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
    sp, spf = decode.standardised_family_p(np.array(sobs), np.array(snull))
    for k, c in enumerate(cells):
        c.update({
            "mean_difference_p": float(tp[k]), "mean_difference_p_family": float(tpf[k]),
            "first_named_p": float(sp[k]), "first_named_p_family": float(spf[k]),
        })  # fmt: skip
    out.update({"cells": cells, "cells_tested": len(cells)})
    return out


def main(argv: list[str]) -> int:
    gap = int(argv[1])
    if argv[2:] == ["--free"]:
        return main_free(gap)
    gate_rec = json.loads((OUT / "gate2.json").read_text(encoding="utf-8"))
    if not gate_rec["gate_passes"]:
        print("the gate has not passed, so S2 does not run", flush=True)
        return 2
    est = gate_rec["estimator"]["chosen"]
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-290", "D-294", "D-295", "D-296"],
        "label": "a pilot reading, its intervals set by the 10 development pairs",
        "gap": gap, "seed": SEED, "estimator": est, "permutations": tw.PERMS,
        "random_directions": tw.RANDOM_DIRECTIONS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        t0 = time.time()
        path = tw.DATA / f"{TAG}_{name}_{gap}.npz"
        if not path.exists():
            path = tw.collect(name, gap, TAG, SEED)
        t1 = time.time()
        arrays, meta = tw.load(path)
        res = analyse(arrays, meta, est)
        res.update({"arrays": str(path.relative_to(REPO)), "commit": meta["commit"],
                    "episodes": len(meta["pairs"]), "controls": len(meta["control_rows"]),
                    "spellings_scored": meta["spellings_scored"],
                    "seconds_collect": round(t1 - t0, 1),
                    "seconds_analyse": round(time.time() - t1, 1)})  # fmt: skip
        rec["models"][name] = res
        print(name, gap, "done", flush=True)
        del arrays
        gc.collect()
        (OUT / f"s2r_{gap}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                             encoding="utf-8")  # fmt: skip
    return 0


def main_free(gap: int) -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-290", "D-294", "D-295", "D-296", "D-297"],
        "label": "a pilot reading, its intervals set by the 10 development pairs",
        "gap": gap, "seed": SEED, "permutations": tw.PERMS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        path = tw.DATA / f"{TAG}_{name}_{gap}.npz"
        if not path.exists():
            path = tw.collect(name, gap, TAG, SEED)
        t1 = time.time()
        arrays, meta = tw.load(path)
        res = free_reading(arrays, meta)
        res.update({"arrays": str(path.relative_to(REPO)), "commit": meta["commit"],
                    "episodes": len(meta["pairs"]), "controls": len(meta["control_rows"]),
                    "seconds_analyse": round(time.time() - t1, 1)})  # fmt: skip
        rec["models"][name] = res
        print(name, gap, "calibration", res["calibration"], flush=True)
        del arrays
        gc.collect()
        (OUT / f"s2r_{gap}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                             encoding="utf-8")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
