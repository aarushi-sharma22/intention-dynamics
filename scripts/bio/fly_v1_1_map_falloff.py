"""Fly v1.1, Measurement B (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281): the trained
map's falloff with distance from the span's edge, fitted on D-274's two 180° groups, OFFSET07 and
OFFSET07v5, from the probe offsets D-274's step 4 read (`reports/bio/kim2019_scout/
step4_flies.json.gz`).

A span is the shortest arc holding its half map's positions (the D-281 correction). In each half map
the inside change i is the circular mean of its inside probes' changes. Each outside probe gives its
distance d from the span's nearest edge, at 180/44 degrees a position, and its change o signed
along i, with |o| beside. The falloff f(d) = 2^(-d/w) is fitted by least squares of o on f(d) |i|
over every outside probe of both groups, its interval over 1,000 resampled flies within each group.

This script reads the 180° groups only. The 60° group's outside, the target of Test B, is read
after the engine's prediction is written, by the spec's order.

    uv run python scripts/bio/fly_v1_1_map_falloff.py

Writes `reports/bio/fly_v1_1/map_falloff.json`.
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parents[2]
FLIES = ROOT / "reports" / "bio" / "kim2019_scout" / "step4_flies.json.gz"
OUT = ROOT / "reports" / "bio" / "fly_v1_1"
GROUPS = ("OFFSET07: half ring remapping", "OFFSET07v5, 180d with natural scene")
N, DEG = 88, 180.0 / 44.0
SEED, RESAMPLES = 20261201, 1000
#: w's search runs from 1° to 100,000°, a w at the top read as no falloff.
W_LO, W_HI = 1.0, 1.0e5


def wrap(a: Any) -> Any:
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def cmean(a: list[float]) -> float:
    z = np.exp(1j * np.deg2rad(np.asarray(a, dtype=float))).mean()
    return float(np.rad2deg(np.angle(z)))


def arc(positions: list[int]) -> tuple[int, int]:
    """The shortest arc holding every position, as its start and its length in positions."""
    ps = sorted({p % N for p in positions})
    gaps = [((ps[(k + 1) % len(ps)] - ps[k]) % N or N, k) for k in range(len(ps))]
    g, k = max(gaps)
    return ps[(k + 1) % len(ps)], (N - g) % N


def distance(p: int, start: int, length: int) -> float:
    off = (p - start) % N
    return 0.0 if off <= length else min(off - length, N - off) * DEG


def pairs(fly: dict[str, Any]) -> list[dict[str, Any]]:
    """Each outside probe of the fly with its half map's inside change."""
    part = fly["partial"]
    by_half: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for c in part["changes"]:
        by_half[c["half_map_trial"]].append(c)
    out = []
    for h, cs in sorted(by_half.items()):
        start, length = arc([int(q) for q in part["probe_places"][str(h)]])
        inside = [c["change"] for c in cs if distance(c["x"], start, length) == 0.0]
        if not inside:
            continue
        i = cmean(inside)
        for c in cs:
            d = distance(c["x"], start, length)
            if d > 0.0:
                o = float(c["change"])
                out.append({"half_map_trial": h, "x": c["x"], "d": d, "i": i,
                            "o_signed": o * float(np.sign(i)), "o_abs": abs(o),
                            "inside_probes": len(inside)})  # fmt: skip
    return out


def fit(rows: list[dict[str, Any]]) -> float:
    d = np.array([r["d"] for r in rows])
    o = np.array([r["o_signed"] for r in rows])
    ai = np.abs(np.array([r["i"] for r in rows]))

    def loss(logw: float) -> float:
        return float(np.sum((o - ai * 2.0 ** (-d / np.exp(logw))) ** 2))

    res = minimize_scalar(loss, bounds=(np.log(W_LO), np.log(W_HI)), method="bounded",
                          options={"xatol": 1e-6})  # fmt: skip
    return float(np.exp(res.x))


def main() -> int:
    t0 = time.time()
    with gzip.open(FLIES) as fh:
        flies = json.loads(fh.read())
    data: dict[str, dict[str, list[dict[str, Any]]]] = {g: {} for g in GROUPS}
    for name, fly in flies.items():
        if fly["group"] in GROUPS and fly.get("partial"):
            rows = [r | {"fly": name} for r in pairs(fly)]
            if rows:
                data[fly["group"]][name] = rows
    allrows = [r for g in GROUPS for rows in data[g].values() for r in rows]
    w = fit(allrows)
    rng = np.random.default_rng(SEED)
    boots = []
    for _ in range(RESAMPLES):
        rows = []
        for g in GROUPS:
            names = list(data[g])
            for k in rng.integers(0, len(names), len(names)):
                rows += data[g][names[k]]
        boots.append(fit(rows))
    by_d: dict[float, list[dict[str, Any]]] = defaultdict(list)
    for r in allrows:
        by_d[round(r["d"])].append(r)
    per_distance = {
        str(d): {
            "probes": len(rs),
            "flies": len({x["fly"] for x in rs}),
            "share_slope_through_origin": float(
                np.sum([x["o_signed"] * abs(x["i"]) for x in rs])
                / np.sum([x["i"] ** 2 for x in rs])
            ),
            "o_abs_mean_deg": float(np.mean([x["o_abs"] for x in rs])),
            "i_abs_mean_deg": float(np.mean([abs(x["i"]) for x in rs])),
        }
        for d, rs in sorted(by_d.items())
    }
    record = {
        "spec": "docs/bio/2026-12-01_engine_fly_v1_1_spec.md",
        "decision": "D-281",
        "groups": {
            g: {"flies": len(data[g]), "outside_probes": sum(len(v) for v in data[g].values())}
            for g in GROUPS
        },
        "form": "f(d) = 2^(-d/w), f = 1 inside",
        "w_deg": w,
        "w_interval_deg": np.percentile(boots, [2.5, 97.5]).tolist(),
        "w_at_search_top": bool(w > 0.99 * W_HI),
        "w_boots_at_search_top": int(np.sum(np.array(boots) > 0.99 * W_HI)),
        "fitted_range_deg": [min(r["d"] for r in allrows), max(r["d"] for r in allrows)],
        "f_at_148_deg": float(2.0 ** (-148.0 / w)),
        "per_distance": per_distance,
        "rows": {g: data[g] for g in GROUPS},
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "map_falloff.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "rows"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
