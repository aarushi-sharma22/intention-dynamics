"""Build the inputs of Route B's fits on the ten lowest-R Chen sessions, section 10 of
prereg-bio1-v2 (D-159, D-162, D-166, #173).

Each input holds one session's undisturbed drift trials, the undisturbed trials outside the
training split of the session's instrument (``reading.instrument``), with spike times cut to the
last 600 ms of the delay, so each trial ends at the go cue, as Route B's toy inputs were cut
(``route_b_timed_input.py`` on #115's branch). The units are those whose recording span covers
every drift trial, since NeuralFlow counts a unit on every trial and a unit outside its span is
missing, not silent (D-72). The trials go into two halves by alternating within each side, as the
toy's inputs did, and each half's minibatch seed comes from the session's id. No true position
exists, so the input holds none, and the fit skips the diagnostics that read one. Only spike
times of undisturbed trials are read, and no outcome of a silenced trial.

    uv run python scripts/bio/route_b_chen_input.py [--out outputs/route_b_chen]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading

#: The ten standard-task sessions with the lowest R, as section 10 names them.
SESSIONS = (
    "BAYLORGC50_2018_12_07",
    "BAYLORGC95_2019_12_19",
    "BAYLORGC50_2018_12_13",
    "BAYLORGC87_2019_09_13",
    "BAYLORGC4_2018_03_21",
    "BAYLORGC86_2019_08_01",
    "BAYLORGC86_2019_07_31",
    "BAYLORGC86_2019_07_25",
    "BAYLORGC95_2019_12_16",
    "BAYLORGC86_2019_07_26",
)
WINDOW_S = 0.6  # the last 600 ms of the delay, decision 3


def build(sid: str, out: Path, commit: str) -> str:
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    t = s.trials
    rows, _ = reading.chen_rows(s)
    inst = reading.instrument(s, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        raise ValueError(f"{sid}: {inst}")
    drift = rows[inst.others]
    side = inst.side[inst.others]
    present = analysis_set.recording(s, drift)
    units = np.flatnonzero(present.all(axis=1))
    start = t["t_go"][drift] - WINDOW_S
    trial_of = {int(i): k for k, i in enumerate(t["trial_id"][drift].tolist())}
    unit_of = {int(u): k for k, u in enumerate(units.tolist())}
    rows_spk = np.array([trial_of.get(int(i), -1) for i in s.spike_trial_id], dtype=np.int64)
    cols_spk = np.array([unit_of.get(int(u), -1) for u in s.spike_unit_index], dtype=np.int64)
    use = (rows_spk >= 0) & (cols_spk >= 0)
    time = s.spike_time_s[use] - start[rows_spk[use]]
    keep = (time >= 0.0) & (time < WINDOW_S)  # NeuralFlow refuses a spike before the start
    half = np.zeros(drift.size, dtype=np.int8)
    for side_value in (1, -1):
        mine = np.flatnonzero(side == side_value)
        half[mine[1::2]] = 1
    minibatch = [
        reading.seed_of(chen.DATASET, sid, f"route_b/minibatch/{h}") % 2**32 for h in (0, 1)
    ]
    path = out / f"input_{sid}.npz"
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        unit=cols_spk[use][keep].astype(np.int32),
        trial=rows_spk[use][keep].astype(np.int32),
        time=time[keep],
        half=half,
        minibatch_seeds=np.array(minibatch, dtype=np.int64),
        drift_trial_ids=t["trial_id"][drift].astype(np.int64),
        side=side,
        k=units.size,
        chosen=units.astype(np.int64),
        window_s=WINDOW_S,
        meta=np.array(
            [
                f"dataset=chen2021 session={sid} drift_trials={drift.size} units={units.size} "
                f"of={len(s.units)}",
                f"revision={commit} sections=D-159,D-162,D-166 issue=#173",
                f"minibatch={minibatch}",
            ]
        ),
    )
    return (
        f"{sid}: drift trials {drift.size} (halves {int(np.sum(half == 0))} and "
        f"{int(np.sum(half == 1))}), units {units.size} of {len(s.units)}, spikes {int(keep.sum())}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build Route B's inputs on the ten Chen sessions.")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "outputs" / "route_b_chen")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit}), so the inputs would name no code")
        return 1
    for sid in SESSIONS:
        print(build(sid, args.out, commit), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
