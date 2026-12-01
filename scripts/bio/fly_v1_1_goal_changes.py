"""Fly v1.1, Measurement A (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281): the goal's
wandering over the whole recording, on D-266's 15 unlit FC2 flies, every file of which D-266's step
4 read (D-275).

Two readings, each by the spec's rule as written before any count.

1. The whole-recording noise: D-266's multi-lag line, lags of 1 to 8 frames, over every run of
   consecutive readable frames in each recording, the authors' stretches not selected, the bar
   jumps' spans left out. R and sigma per fly, D-123's rule for a negative slope, the median over
   flies with its interval over 1,000 resampled flies.
2. The goal changes: a candidate at each frame, B from t - 1 s to t and A from t + 1 s to t + 2 s,
   each with at least 3 readable frames, the movement m A's circular mean less B's, a change when
   |m| exceeds T = 41.0° and the circular mean over t + 2 s to t + 7 s, with at least 10 readable
   frames, lies within T of A's mean. After a change the next candidate is t + 2 s. A candidate
   counts only when t - 1 s to t + 7 s lies outside every bar jump, from 1 s before its onset to 5 s
   after its stimulus ends, and every sham onset's windows, 1 s before to 2 s after the onset 30 s
   before each jump. The rate per fly per minute over its counted candidates, and the signed sizes
   with their 21 quantiles.

    uv run python scripts/bio/fly_v1_1_goal_changes.py DATA_ROOT

DATA_ROOT is the folder holding `EPG_FC2_imaging`, as D-266's step 4 took it. Writes
`reports/bio/fly_v1_1/goal_changes.json`.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024 as inv
import scout_mussellspires2024_step4 as s4

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "fly_v1_1"
SEED, RESAMPLES = 20261201, 1000
#: The spec's numbers, fixed before any count.
T_DEG = 41.0
LAGS = np.arange(1, 9)
B_S, A_S, HOLD_S = (-1.0, 0.0), (1.0, 2.0), (2.0, 7.0)
MIN_BA, MIN_HOLD = 3, 10
JUMP_BEFORE_S, JUMP_AFTER_END_S = 1.0, 5.0
SHAM_S, SHAM_WINDOW = 30.0, (-1.0, 2.0)
NEXT_AFTER_CHANGE_S = 2.0


def jump_spans(r: dict[str, Any]) -> list[tuple[float, float]]:
    """Each bar jump's onset and the end of its stimulus, from the behaviour record."""
    ta, sid = r["abf_t"], r["abf_stimid"]
    out = []
    for lo, hi in inv.JUMPS.values():
        for s, e in inv.runs((sid > lo) & (sid < hi)):
            out.append((float(ta[s]), float(ta[e - 1])))
    return sorted(out)


def excluded_spans(
    r: dict[str, Any],
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    jumps = jump_spans(r)
    j = [(on - JUMP_BEFORE_S, end + JUMP_AFTER_END_S) for on, end in jumps]
    s = [(on - SHAM_S + SHAM_WINDOW[0], on - SHAM_S + SHAM_WINDOW[1]) for on, _ in jumps]
    return j, s


def in_any(t: np.ndarray, spans: list[tuple[float, float]]) -> np.ndarray:
    m: np.ndarray = np.zeros(t.size, dtype=bool)
    for lo, hi in spans:
        m |= (t >= lo) & (t <= hi)
    return m


def whole_noise(recs: list[dict[str, Any]]) -> dict[str, Any]:
    """D-266's multi-lag line over every run of consecutive readable frames outside the jumps."""
    ch: dict[int, list[np.ndarray]] = {int(k): [] for k in LAGS}
    frames = 0
    for r in recs:
        jumps, _ = excluded_spans(r)
        mask = r["readable"] & ~in_any(r["t"], jumps)
        frames += int(mask.sum())
        for s, e in inv.runs(mask):
            p = r["phase"][s:e]
            for k in LAGS:
                if p.size > k:
                    ch[int(k)].append(s4.wrap(p[k:] - p[:-k]))
    var = [
        float(np.concatenate(ch[int(k)]).var(ddof=1)) if ch[int(k)] else float("nan") for k in LAGS
    ]
    out: dict[str, Any] = {"frames": frames, "variances": var}
    if np.all(np.isfinite(var)):
        slope, intercept = np.polyfit(LAGS, var, 1)
        dt = float(np.median([r["dt"] for r in recs]))
        out |= {"slope": float(slope), "intercept": float(intercept), "R": float(intercept / 2),
                "sigma": float(np.sqrt(slope / dt)) if slope > 0 else None}  # fmt: skip
    return out


def scan(r: dict[str, Any]) -> dict[str, Any]:
    """The spec's scan through one recording."""
    t, ph, ok = r["t"], r["phase"], r["readable"]
    jumps, shams = excluded_spans(r)
    spans = jumps + shams
    starts = np.array([lo for lo, _ in spans]) if spans else np.array([])
    ends = np.array([hi for _, hi in spans]) if spans else np.array([])
    frame = float(r["dt"])

    def readable_in(t0: float, lo: float, hi: float, closed_lo: bool) -> np.ndarray:
        a = np.searchsorted(t, t0 + lo, side="left" if closed_lo else "right")
        b = np.searchsorted(t, t0 + hi, side="right")
        idx = np.arange(a, b)
        out: np.ndarray = idx[ok[idx]]
        return out

    changes, counted, i = [], 0, 0
    while i < t.size:
        tc = float(t[i])
        if tc + B_S[0] < t[0] or tc + HOLD_S[1] > t[-1]:
            i += 1
            continue
        if spans and np.any((starts <= tc + HOLD_S[1]) & (ends >= tc + B_S[0])):
            i += 1
            continue
        b = readable_in(tc, B_S[0], B_S[1] - 1e-9, True)
        a = readable_in(tc, A_S[0], A_S[1], True)
        h = readable_in(tc, HOLD_S[0], HOLD_S[1], False)
        if b.size < MIN_BA or a.size < MIN_BA or h.size < MIN_HOLD:
            i += 1
            continue
        counted += 1
        ma, mb, mh = s4.cmean(ph[a]), s4.cmean(ph[b]), s4.cmean(ph[h])
        m = float(s4.wrap(ma - mb))
        if abs(m) > T_DEG and abs(float(s4.wrap(mh - ma))) < T_DEG:
            changes.append({"t": tc, "size": m})
            i = int(np.searchsorted(t, tc + NEXT_AFTER_CHANGE_S, side="left"))
            continue
        i += 1
    return {"recording": r["recording"], "changes": changes, "counted": counted,
            "exposure_s": counted * frame, "frame_s": frame,
            "jumps": len(jumps)}  # fmt: skip


def boot(values: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    keys = [k for k, v in values.items() if v is not None and np.isfinite(v)]
    arr = np.array([values[k] for k in keys])
    meds = [np.median(arr[rng.integers(0, arr.size, arr.size)]) for _ in range(RESAMPLES)]
    return {"median": float(np.median(arr)), "interval": np.percentile(meds, [2.5, 97.5]).tolist(),
            "flies": len(keys)}  # fmt: skip


def main(argv: list[str]) -> int:
    t0 = time.time()
    root = Path(argv[1])
    rng = np.random.default_rng(SEED)
    inventory = json.loads((s4.OUT / "inventory.json").read_text())["recordings"]
    bouts = {r["recording"]: r["bouts"]
             for r in json.loads((s4.OUT / "bouts.json").read_text())["recordings"]}  # fmt: skip
    flies: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in inventory:
        if s4.SET.get(row["genotype"]) != "FC2":
            continue
        r = s4.recording(row, root, bouts[row["recording"]])
        r["dt"] = float(np.median(np.diff(r["t"])))
        flies[r["fly"]].append(r)
    flies = dict(sorted(flies.items(), key=lambda x: int(x[0])))

    noise = {f: whole_noise(recs) for f, recs in flies.items()}
    sigmas = {f: v.get("sigma") for f, v in noise.items()}
    rs = {f: v.get("R") for f, v in noise.items() if v.get("sigma") is not None}
    negative = [f for f, v in noise.items() if "slope" in v and v["slope"] <= 0]

    per_fly: dict[str, Any] = {}
    sizes: list[float] = []
    for f, recs in flies.items():
        sc = [scan(r) for r in recs]
        n = sum(len(x["changes"]) for x in sc)
        exp_s = sum(x["exposure_s"] for x in sc)
        per_fly[f] = {"recordings": sc, "changes": n, "exposure_min": exp_s / 60.0,
                      "rate_per_min": n / (exp_s / 60.0) if exp_s > 0 else None}  # fmt: skip
        sizes += [c["size"] for x in sc for c in x["changes"]]
    total_n = sum(v["changes"] for v in per_fly.values())
    total_min = sum(v["exposure_min"] for v in per_fly.values())
    sz = np.array(sizes)
    record: dict[str, Any] = {
        "spec": "docs/bio/2026-12-01_engine_fly_v1_1_spec.md",
        "decision": "D-281",
        "rule": {
            "T_deg": T_DEG,
            "B_s": B_S,
            "A_s": A_S,
            "hold_s": HOLD_S,
            "min_frames_B_A": MIN_BA,
            "min_frames_hold": MIN_HOLD,
            "jump_excluded_s": [-JUMP_BEFORE_S, "stimulus end + 5"],
            "sham_excluded_s": [SHAM_S, SHAM_WINDOW],
            "next_after_change_s": NEXT_AFTER_CHANGE_S,
            "lags_frames": LAGS.tolist(),
        },
        "flies": len(flies),
        "recordings": sum(len(v) for v in flies.values()),
        "whole_recording_noise": {
            "per_fly": noise,
            "sigma": boot(sigmas, rng),
            "R": boot(rs, rng),
            "flies_negative_slope": negative,
            "stable_stretch_row": {"fly.goal.sigma": 11.52, "interval": [9.43, 15.13]},
        },
        "goal_changes": {
            "per_fly": per_fly,
            "rate_per_min": boot({f: v["rate_per_min"] for f, v in per_fly.items()}, rng),
            "pooled_rate_per_min": total_n / total_min if total_min else None,
            "changes": total_n,
            "exposure_min": total_min,
            "sizes_quantiles_deg": np.quantile(sz, np.linspace(0, 1, 21)).tolist()
            if sz.size
            else [],
            "sizes_deg": sz.tolist(),
            "abs_size_median_deg": float(np.median(np.abs(sz))) if sz.size else None,
            "positive_share": float(np.mean(sz > 0)) if sz.size else None,
        },
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "goal_changes.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    w, g = record["whole_recording_noise"], record["goal_changes"]
    print(json.dumps({"sigma_whole": w["sigma"], "R_whole": w["R"], "negative": negative,
                      "rate": g["rate_per_min"], "pooled_rate": g["pooled_rate_per_min"],
                      "changes": total_n, "exposure_min": total_min,
                      "abs_size_median": g["abs_size_median_deg"],
                      "positive_share": g["positive_share"],
                      "quantiles": [round(q, 1) for q in g["sizes_quantiles_deg"]],
                      "seconds": record["seconds"]}, indent=1))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
