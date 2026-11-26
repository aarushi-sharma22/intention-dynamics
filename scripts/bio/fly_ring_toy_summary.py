"""The ring toy's pooled grid read by the power rule (D-268, D-270, D-271): claim 2's band b set
on the gate's datasets and every cell's pass rate, and whether each claim is powered at the score
half's size, 80% under the claim and at most 5% under its rival at the setting nearest the scout's.

Reads reports/bio/fly_ring_toy/pooled_datasets.json and writes pooled_summary.json beside it.

    python -I scripts/bio/fly_ring_toy_summary.py [DATASETS_FILE]
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "fly_ring_toy"
POWER, FALSE = 0.80, 0.05
NEAREST = {"claim2": {"g": 0.1}, "claim3": {"truth": "valley", "tau": 4.0}}


def key(cell: dict[str, Any]) -> str:
    return json.dumps(cell, sort_keys=True)


def main(argv: list[str]) -> int:
    name = argv[1] if len(argv) > 1 else "pooled_datasets.json"
    rows = json.loads((OUT / name).read_text())
    by: dict[tuple[str, str, float], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by[(r["claim"], key(r["cell"]), r["scale"])].append(r)
    out: dict[str, Any] = {"source": name, "claim2": {}, "claim3": {}}
    for scale in sorted({r["scale"] for r in rows}):
        gate = by.get(("claim2", key({"g": 0.0}), scale), [])
        if gate:
            widths = [
                max(abs(r["interval"][0]), abs(r["interval"][1]))
                for r in gate
                if np.isfinite(r["interval"]).all()
            ]
            # the narrowest band in which the gate passes on 80% of its datasets
            b = float(np.percentile(widths, 100 * POWER)) if widths else float("nan")
            cells = {}
            for (claim, k, sc), rr in by.items():
                if claim != "claim2" or sc != scale:
                    continue
                passes = [
                    bool(
                        np.isfinite(r["interval"]).all()
                        and -b <= r["interval"][0]
                        and r["interval"][1] <= b
                    )
                    for r in rr
                ]
                cells[k] = {
                    "datasets": len(rr),
                    "pass_rate": float(np.mean(passes)),
                    "statistic_median": float(np.nanmedian([r["value"] for r in rr])),
                    "readable_intervals": int(sum(np.isfinite(r["interval"]).all() for r in rr)),
                }
            claim = cells[key({"g": 0.0})]["pass_rate"]
            rival = cells.get(key(NEAREST["claim2"]), {}).get("pass_rate", float("nan"))
            out["claim2"][str(scale)] = {
                "band_b_deg": b,
                "cells": cells,
                "powered": bool(claim >= POWER and rival <= FALSE),
                "pass_under_claim": claim,
                "pass_under_rival_nearest": rival,
            }
        cells3 = {}
        for (claim, k, sc), rr in by.items():
            if claim != "claim3" or sc != scale:
                continue
            taus = [r["unlit"]["tau"] for r in rr]
            cells3[k] = {
                "datasets": len(rr),
                "pass_rate": float(np.mean([r["passes"] for r in rr])),
                "tau_median": float(np.nanmedian(taus)) if np.isfinite(taus).any() else None,
                "tau_fitted": int(np.isfinite(taus).sum()),
                "flies_median": float(np.median([r["unlit"]["flies"] for r in rr])),
            }
        if cells3:
            claim = cells3.get(key(NEAREST["claim3"]), {}).get("pass_rate", float("nan"))
            rivals = {
                t: cells3.get(key({"truth": t}), {}).get("pass_rate", float("nan"))
                for t in ("flat", "selection")
            }
            out["claim3"][str(scale)] = {
                "cells": cells3,
                "powered": bool(claim >= POWER and all(v <= FALSE for v in rivals.values())),
                "pass_under_claim": claim,
                "pass_under_rivals": rivals,
            }
    target = OUT / (
        "pooled_summary.json"
        if name == "pooled_datasets.json"
        else name.replace("datasets", "summary")
    )
    target.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
