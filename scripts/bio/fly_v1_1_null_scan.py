"""Fly v1.1, a check outside the spec, kept in the record by Aarushi's ruling of 1 December 2026 as
D-266's checks outside its spec were kept: the spec's goal-change scan
(`scripts/bio/fly_v1_1_goal_changes.py`) run on the engine's own goal read, with no change process,
to see how many changes the stable-stretch noise, the valley and the read make by themselves.

Twenty engine flies of the `mussellspires2024` trial, 600 s each in the scene with no jump, at each
of the valley's three stiffness points, read with the row's read error and random mask, and scanned
by the same rule as the flies. The change process is set to a rate of zero, so the check reads the
same under fly v1's engine, which had none, and under v1.1's.

    uv run python scripts/bio/fly_v1_1_null_scan.py

Writes `reports/bio/fly_v1_1/null_scan.json`.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_v1_1_goal_changes as scan_rule

from intention.bio.engine.fly import STIFFNESS, FlyTrial, run_fly
from intention.bio.engine.params import Param, Parameters

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "fly_v1_1"
RUNS, SECONDS, SEED = 20, 600.0, 7
NO_CHANGES = {"rate_per_min": 0.0, "sizes_quantiles_deg": [0.0] * 21}


def main() -> int:
    t0 = time.time()
    p = Parameters.load()
    p = Parameters(
        p.rows | {"fly.goal.changes": Param("fly.goal.changes", NO_CHANGES, "B", "null scan")},
        p.source,
    )
    out = {}
    for stiff in STIFFNESS:
        o = run_fly(
            FlyTrial("mussellspires2024", SECONDS, stiffness=stiff), RUNS, seed=SEED, params=p
        )
        n, exposure_s, sizes = 0, 0.0, []
        for k in range(o.read["goal"].shape[0]):
            rd = o.read["goal"][k]
            r = {
                "recording": f"engine {k}",
                "t": o.times,
                "phase": np.where(np.isfinite(rd), rd, 0.0),
                "readable": np.isfinite(rd),
                "abf_t": np.array([0.0]),
                "abf_stimid": np.array([0.0]),
                "dt": float(np.median(np.diff(o.times))),
            }
            sc = scan_rule.scan(r)
            n += len(sc["changes"])
            exposure_s += sc["exposure_s"]
            sizes += [c["size"] for c in sc["changes"]]
        out[stiff] = {
            "changes": n,
            "exposure_min": exposure_s / 60.0,
            "rate_per_min": n / (exposure_s / 60.0),
            "abs_size_median_deg": float(np.median(np.abs(sizes))) if sizes else None,
        }
    flies = json.loads((OUT / "goal_changes.json").read_text())["goal_changes"]
    record = {
        "outside_the_spec": True,
        "ruling": "kept in the record by Aarushi, 1 December 2026, as D-266's checks were",
        "runs": RUNS,
        "seconds_each": SECONDS,
        "seed": SEED,
        "rule": "the spec's scan, scripts/bio/fly_v1_1_goal_changes.py",
        "engine": out,
        "flies_pooled_rate_per_min": flies["pooled_rate_per_min"],
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "null_scan.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
