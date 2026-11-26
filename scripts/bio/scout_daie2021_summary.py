"""Scout of Daie, Svoboda and Druckmann 2021, the inventory's summary for the scouting note.
Counts and positions only, from reports/bio/daie2021_scout/inventory.json.

Writes reports/bio/daie2021_scout/summary.json and prints it.

    uv run python -I scripts/bio/scout_daie2021_summary.py
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "daie2021_scout"


def spread(x: list[float]) -> dict[str, float]:
    a = np.asarray(x, dtype=float)
    return (
        {
            "n": int(a.size),
            "median": float(np.median(a)),
            "min": float(a.min()),
            "max": float(a.max()),
        }
        if a.size
        else {"n": 0}
    )


def main() -> int:
    rows: list[dict[str, Any]] = json.loads((OUT / "inventory.json").read_text())["sessions"]
    mice = collections.Counter(r["mouse"] for r in rows)
    dts = collections.Counter(round(r["dt_s"], 4) for r in rows)
    frames = collections.Counter(r["frames"] for r in rows)
    delay = [r["epochs"]["cue"] - r["epochs"]["sample"][-1] for r in rows]
    sample = [r["epochs"]["sample"][-1] - r["epochs"]["sample"][0] for r in rows]
    groups = [g for r in rows for g in r["groups"]]
    groups_used = [g for g in groups if g["trials"]["right"] + g["trials"]["left"] > 0]
    onset, dur = [], []
    for r in rows:
        for g in r["groups"]:
            st = g["stim_time_s"]
            if st and len(st) >= 2:
                onset.append(st[0] - r["epochs"]["sample"][-1])
                dur.append(st[1] - st[0])
    near_share = [g["cells_within_30um"] / r["neurons"] for r in rows for g in r["groups"]]
    pooled = {k: [0, 0] for k in ("control right", "control left", "stim right", "stim left")}
    for r in rows:
        for side in ("right", "left"):
            for j in (0, 1):
                pooled[f"control {side}"][j] += r["control_outcomes"][side][j]
            for g in r["groups"]:
                for j in (0, 1):
                    pooled[f"stim {side}"][j] += g["outcomes"][side][j]
    # the targeted cells' own selectivity on control trials, as the rule they were chosen by
    sel = [
        np.asarray(g["targeted_selectivity_inferred"])
        for g in groups_used
        if g["targeted_selectivity_inferred"]
    ]
    group_mean = [float(np.nanmean(s)) for s in sel]
    agree = [float(max(np.mean(s > 0), np.mean(s < 0))) for s in sel]
    # do the same targets recur, by session within a mouse
    recur = 0
    seen: dict[tuple[str, tuple[float, ...]], int] = {}
    for r in rows:
        for xy in r["stim_xy"]:
            key = (r["mouse"], tuple(np.round(np.ravel(xy), 0)))
            if key in seen:
                recur += 1
            seen[key] = seen.get(key, 0) + 1
    out = {
        "sessions": len(rows),
        "mice": dict(sorted(mice.items())),
        "neurons": spread([r["neurons"] for r in rows]),
        "dt_s": dict(dts),
        "frames": dict(frames),
        "sample_s": spread(sample),
        "delay_s": spread(delay),
        "groups_per_session": dict(collections.Counter(len(r["groups"]) for r in rows)),
        "groups": len(groups),
        "groups_with_trials": len(groups_used),
        "targets_per_group": dict(collections.Counter(g["targets"] for g in groups)),
        "cells_within_10um": spread([g["cells_within_10um"] for g in groups]),
        "share_within_30um": spread(near_share),
        "stim_onset_after_delay_start_s": spread(onset),
        "stim_duration_s": spread(dur),
        "control_trials": spread(
            [r["control_trials"]["right"] + r["control_trials"]["left"] for r in rows]
        ),
        "trials_per_group": spread(
            [g["trials"]["right"] + g["trials"]["left"] for g in groups_used]
        ),
        "outcomes_pooled_correct_incorrect": pooled,
        "signal_min": spread([r["signal"]["min"] for r in rows]),
        "signal_median": spread([r["signal"]["median"] for r in rows]),
        "signal_p99": spread([r["signal"]["p99"] for r in rows]),
        "signal_zero_share": spread([r["signal"]["zero_share"] for r in rows]),
        "nan_share_control": spread([r["signal"]["nan_share"] for r in rows]),
        "nan_share_stim": spread(
            [g["nan_share"] for g in groups_used if g["nan_share"] is not None]
        ),
        "targeted_group_mean_selectivity": spread(group_mean),
        "groups_right_preferring": int(sum(m > 0 for m in group_mean)),
        "groups_left_preferring": int(sum(m < 0 for m in group_mean)),
        "targets_agreeing_in_sign": spread(agree),
        "target_sets_repeated_within_a_mouse": recur,
        "sessions_without_stim_times": [
            r["session"] for r in rows if not any(g["stim_time_s"] for g in r["groups"])
        ],
    }
    (OUT / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
