"""S2 on the gate's instrument (D-295 to D-298), a pilot reading whose intervals are set by the 10
development pairs, on the arrays `smoke_twins.collect` saved under `data/lm_smoke/s2r_*`.

Each part calibrates its nulls on the reading's own arrays with 400 draws of random labels and no
plant before any real label is read, under D-298's rule: a null fails when the upper end of its
false-alarm interval is above 10%, and one below 5% passes, labelled conservative.

- free GAP MODEL: the decoder-free measure at every band cell, the trace as a fraction of a template
  change (the median twin difference over the median control difference, with its interval over
  families) and the mean twin difference against its within-twin null, for the instructed word and
  for the option named first.
- decoder GAP MODEL: the decoder with the gate's estimator, d prime at every band cell against the
  family-wise random-direction reference, the placebo, twin-scored accuracy beside, and the
  decoder's twin, the smallest planted signal it finds at this size.
- combine GAP: the parts into `reports/lm/smoke/s2r_<gap>.json`.

    uv run python scripts/lm/smoke_s2_read.py free 1024 qwen2.5-3b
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
import smoke_gate3 as g3
import smoke_twins as tw

from intention.lm import decode

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261210
DRAWS = 400
MODELS = ("qwen2.5-3b", "gemma-2-2b")


def part_path(kind: str, gap: int, name: str) -> Path:
    return OUT / f"s2r_{gap}_{kind}_{name}.json"


def free(gap: int, name: str) -> int:
    t0 = time.time()
    arrays, meta = tw.load(tw.DATA / f"s2r_{name}_{gap}.npz")
    bands, cbands = arrays["bands"], arrays["control_bands"]
    n_eps = bands.shape[0]
    word, first = tw.labels_of(meta)
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    groups = list(np.asarray(meta["pairs"])[0::2])
    raw = [decode.oriented(bands[:, b, i].astype(np.float64), np.resize([1, -1], n_eps))
           for b in range(bands.shape[1]) for i in range(bands.shape[2])]  # fmt: skip
    hits = 0
    for draw in range(DRAWS):
        lab = g2.synthetic(n_eps, np.random.default_rng([SEED, 100, draw]))
        s = np.sign(lab[0::2] - lab[1::2]).astype(float)
        obs, null = [], []
        for d in raw:
            t, tn = decode.mean_difference(d * s[:, None], groups, signs)
            obs.append(t)
            null.append(tn)
        hits += bool((decode.standardised_family_p(np.array(obs), np.array(null))[1] < 0.05).any())
    cal = decode.calibration_verdict(hits, DRAWS)
    print(name, gap, "decoder-free calibration", hits, "of", DRAWS, cal["passes"], flush=True)
    rec: dict[str, Any] = {"model": name, "gap": gap, "calibration": cal}
    if cal["passes"]:
        everyone = ["all"] * (n_eps // 2)
        cells, tobs, tnull, sobs, snull = [], [], [], [], []
        for b, band in enumerate(meta["bands"]):
            for i in range(bands.shape[2]):
                x = bands[:, b, i].astype(np.float64)
                t, tn = decode.mean_difference(decode.oriented(x, word), groups, signs)
                sv, sn = decode.mean_difference(decode.oriented(x, first), everyone, signs)
                ratio = tw.control_ratio(x, cbands[:, b, i].astype(np.float64), meta,
                                         np.random.default_rng([SEED, b, i]))  # fmt: skip
                tobs.append(t)
                tnull.append(tn)
                sobs.append(sv)
                snull.append(sn)
                cells.append({"band": band, "layer": i, "ratio_to_control": ratio,
                              "mean_difference": t, "first_named_mean_difference": sv})  # fmt: skip
        _, tpf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
        _, spf = decode.standardised_family_p(np.array(sobs), np.array(snull))
        for k, c in enumerate(cells):
            c.update({"mean_difference_p_family": float(tpf[k]),
                      "first_named_p_family": float(spf[k])})  # fmt: skip
        rec.update({"cells": cells, "cells_tested": len(cells)})
    rec["seconds"] = round(time.time() - t0, 1)
    part_path("free", gap, name).write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                            encoding="utf-8")  # fmt: skip
    return 0


def decoders_twin(x_bands: np.ndarray, meta: dict[str, Any], split: g2.Split, est: str
                  ) -> dict[str, Any]:  # fmt: skip
    """The gate's planted-signal search for the chosen estimator, single split, at this size."""
    b = meta["bands"].index(g2.PLANT_BAND)
    n_layers = x_bands.shape[2]
    synth = g2.synthetic(x_bands.shape[0], np.random.default_rng([SEED, 3]))
    rows = []
    for size in g2.SIZES:
        ok = True
        for layer in (n_layers // 4, n_layers // 2, 3 * n_layers // 4):
            x = g2.planted(x_bands[:, b, layer], synth, size, np.random.default_rng([SEED, layer]))
            d = tw.decoder(x, synth, meta, split, est, np.random.default_rng([SEED, layer, 1]),
                           single=True)  # fmt: skip
            ok &= d["axis_exceeds_reference"] and not d["placebo_exceeds_reference"]
        rows.append({"size_in_sd": size, "found": bool(ok)})
    return {
        "sizes": rows,
        "smallest_found": next((r["size_in_sd"] for r in rows if r["found"]), None),
    }


def decoder(gap: int, name: str) -> int:
    t0 = time.time()
    est = json.loads((OUT / "gate3.json").read_text(encoding="utf-8"))["estimator"]
    arrays, meta = tw.load(tw.DATA / f"s2r_{name}_{gap}.npz")
    split = tw.split_of(meta, SEED)
    n_eps = len(meta["pairs"])
    bands = arrays["bands"]
    x = bands.reshape(n_eps, -1, bands.shape[-1])
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    cells = g3.Cells(x, meta, split, est, np.random.default_rng([SEED, 9]))
    g3.DRAWS = DRAWS
    raw_cal = g3.calibrate(cells, n_eps, signs)
    cal = {k: decode.calibration_verdict(v["false_alarms"], v["draws"])
           for k, v in raw_cal.items()}  # fmt: skip
    summary = {k: (v["false_alarms"], v["passes"]) for k, v in cal.items()}
    print(name, gap, "decoder calibration", summary, flush=True)
    rec: dict[str, Any] = {"model": name, "gap": gap, "estimator": est, "calibration": cal}
    if cal["decoder"]["passes"]:
        word, _ = tw.labels_of(meta)
        m = cells.measure(word, signs, np.random.default_rng([SEED, 300]))
        names = [(bn, i) for bn in meta["bands"] for i in range(bands.shape[2])]
        rec["cells"] = [{
            "band": bn, "layer": i, "dprime": float(m["dprime"][k]),
            "dprime_p_family": float(m["dprime_p_family"][k]),
            "axis_exceeds_reference": bool(m["axis_exceeds"][k]),
            "placebo_dprime": float(m["placebo_dprime"][k]),
            "placebo_exceeds_reference": bool(m["placebo_exceeds"][k]),
            "twin_scored": float(m["twin_scored"][k]),
        } for k, (bn, i) in enumerate(names)]  # fmt: skip
        rec["reference_95_family"] = m["reference_95_family"]
        rec["decoders_twin"] = decoders_twin(bands, meta, split, est)
    rec["seconds"] = round(time.time() - t0, 1)
    part_path("decoder", gap, name).write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    print(name, gap, "decoder done in", rec["seconds"], "s", flush=True)
    del cells
    gc.collect()
    return 0


def combine(gap: int) -> int:
    path = OUT / f"s2r_{gap}.json"
    rec: dict[str, Any] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "label": "a pilot reading, its intervals set by the 10 development pairs",
        "gap": gap, "models": {},
    }  # fmt: skip
    rec["decisions"] = ["D-285", "D-290", "D-294", "D-295", "D-296", "D-297", "D-298"]
    rec["read_seed"] = SEED
    for name in MODELS:
        model = rec["models"].setdefault(name, {})
        for kind in ("free", "decoder"):
            p = part_path(kind, gap, name)
            if p.exists():
                model["decoder_free" if kind == "free" else "decoder"] = json.loads(
                    p.read_text(encoding="utf-8"))  # fmt: skip
                p.unlink()
        if model.get("decoder") == "pending its calibration (D-297)":
            model.pop("decoder")
    path.write_text(json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8")
    print("combined", path.name, flush=True)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 4 and argv[1] in ("free", "decoder"):
        return (free if argv[1] == "free" else decoder)(int(argv[2]), argv[3])
    if len(argv) == 3 and argv[1] == "combine":
        return combine(int(argv[2]))
    print("free GAP MODEL, decoder GAP MODEL or combine GAP", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
