"""Fly v1.1, Test B's read (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281, amended by
D-282): the 60° group's signed outside, read only after the engine's two predictions are committed
in `reports/bio/fly_v1_1/tests.json`.

On OFFSET07v2's probe offsets from D-274's step 4, spans on the shortest arc, each outside probe's
change is signed along its half map's inside change, the circular mean of the inside probes'
changes, as Measurement B read the 180° groups. Per fly the mean signed outside, the median over
flies with its interval over 1,000 resampled flies. A hit if the falloff row's prediction lies
within that interval. Beside it, the far-side share, the slope through the origin of the signed
outside on the inside change's size, named as a share at about 148° and never as a width, and the
absolute change per fly as D-274 read it.

    uv run python scripts/bio/fly_v1_1_test_b_read.py

Writes `reports/bio/fly_v1_1/test_b_read.json`.
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_v1_1_map_falloff as falloff

from intention.bio.data.format import git_commit

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_v1_1"
GROUP = "OFFSET07v2: 60d span only"
SEED, RESAMPLES = 20261201, 1000


def main() -> int:
    t0 = time.time()
    tests = json.loads((OUT / "tests.json").read_text(encoding="utf-8"))
    pred = tests["test_b"]
    with gzip.open(falloff.FLIES) as fh:
        flies = json.loads(fh.read())
    rows: dict[str, list[dict[str, Any]]] = {}
    for name, fly in flies.items():
        if GROUP in fly["group"] and fly.get("partial"):
            got = falloff.pairs(fly)
            if got:
                rows[name] = got
    names = list(rows)
    signed = np.array([np.mean([r["o_signed"] for r in rows[n]]) for n in names])
    absolute = np.array([np.mean([r["o_abs"] for r in rows[n]]) for n in names])
    rng = np.random.default_rng(SEED)

    def share(sel: list[str]) -> float:
        rs = [r for n in sel for r in rows[n]]
        return float(sum(r["o_signed"] * abs(r["i"]) for r in rs) / sum(r["i"] ** 2 for r in rs))

    med_s, med_a, shares = [], [], []
    for _ in range(RESAMPLES):
        k = rng.integers(0, len(names), len(names))
        med_s.append(np.median(signed[k]))
        med_a.append(np.median(absolute[k]))
        shares.append(share([names[j] for j in k]))
    lo, hi = np.percentile(med_s, [2.5, 97.5]).tolist()
    p = float(pred["signed_predicted_deg"])
    record = {
        "commit": git_commit(REPO)[:7],
        "predictions_commit": tests["commit"],
        "group": GROUP,
        "flies": len(names),
        "outside_probes": sum(len(v) for v in rows.values()),
        "distances_deg": sorted({round(r["d"]) for v in rows.values() for r in v}),
        "signed_deg": {"median": float(np.median(signed)), "interval": [lo, hi]},
        "signed_predicted_deg": p,
        "signed_range_deg": pred["signed_range_deg"],
        "hit": bool(lo <= p <= hi),
        "by_deg": 0.0 if lo <= p <= hi else (p - hi if p > hi else p - lo),
        "far_side_share": {
            "value": share(names),
            "interval": np.percentile(shares, [2.5, 97.5]).tolist(),
        },
        "absolute_deg": {
            "median": float(np.median(absolute)),
            "interval": np.percentile(med_a, [2.5, 97.5]).tolist(),
        },
        "per_fly": {
            n: {"signed": float(s), "absolute": float(a)}
            for n, s, a in zip(names, signed, absolute, strict=True)
        },
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "test_b_read.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "per_fly"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
