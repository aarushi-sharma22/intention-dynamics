"""Build Route B inputs on v2 toy twins at Chen's sizes, the check before Route B's Chen run
resumes (#173). D-150's comparison was read on v1's toy sessions only (T-T32), so Route B's count
of stable points against the truth is read here on the realistic toy's two_wells and single_well,
on the twins of three of the ten Chen sessions, at the Chen run's settings.

The twins are those of the three Chen sessions in the middle of the ten by the spikes Route B reads
(`reports/bio/route_b_chen_estimate.md`). Each twin's undisturbed trials are simulated as the v2
toy's stage 4 simulated them (``intention.bio.toy.v2.session``), with the realistic toy's cue and
landscape and the twin's calibrated knob, and its drift trials are those outside the decode's
seeded training split. Spike times of every cell, all of which record every trial, are drawn at
1 ms from the knobbed cells and cut to the last 600 ms of the delay. The trials go into two halves
by alternating within each side, as the Chen inputs do. The true positions in the window are kept,
so the fit's mirror decision runs, and the truth's count of wells is stored.

    uv run python scripts/bio/route_b_toy_twin_input.py [--out outputs/route_b_toy_twins]
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import cells as toy_cells
from intention.bio.toy.v2 import session as ss

TWINS = ("BAYLORGC86_2019_07_26", "BAYLORGC86_2019_07_25", "BAYLORGC86_2019_07_31")
LANDSCAPES = {"two_wells": 2, "single_well": 1}  # the truth's count of wells
WINDOW_S = 0.6


def _toy() -> Any:
    os.environ["TOY_V2"] = "realistic"
    spec = importlib.util.spec_from_file_location(
        "run_toy_v2", REPO_ROOT / "scripts" / "bio" / "run_toy_v2.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build(toy: Any, sid: str, name: str, out: Path, commit: str) -> str:
    twin = next(t for t in toy.standard() if t.session == sid)
    cfg = toy.config()
    timing = ss.chen_timing(twin)
    land = toy.landscapes(toy.a_start(), timing, cfg)[name]
    lam = toy.knobs()[(sid, name)]
    seeds = {tag: ss.seed_of(twin.session, tag) for tag in ss.TAGS}
    side, site = ss.layout(twin, seeds["layout"], {})
    z = ss.ball(land, timing, side, site, twin.sigma, push=None, seed=seeds["ball"], config=cfg)
    drawn = ss.knob(ss.draw(cfg, twin.units, seeds["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    correct = np.where(z[:, -1] >= 0, 1, -1) == side
    base = ss.counts(drawn, z, left, site, timing.light())
    dec = ss.decode(base, side, correct, np.zeros(side.size, dtype=bool), go=timing.go,
                    split_seed=seeds["training"])  # fmt: skip
    if isinstance(dec, str):
        raise ValueError(f"{sid} {name}: {dec}")
    drift = dec.drift_trials
    chosen = np.arange(twin.units, dtype=np.int64)
    spikes = toy_cells.spikes(drawn, z[drift], chosen, ss.DT_S)
    start = timing.go - WINDOW_S
    time = spikes.time_s - start
    keep = (time >= 0.0) & (time < WINDOW_S)
    half = np.zeros(drift.size, dtype=np.int8)
    for value in (1, -1):
        mine = np.flatnonzero(side[drift] == value)
        half[mine[1::2]] = 1
    t = np.arange(z.shape[1], dtype=float) * ss.DT_S
    steps = np.flatnonzero((t >= start - 1e-9) & (t <= timing.go + 1e-9))
    minibatch = [ss.seed_of(twin.session, name, f"route_b/minibatch/{h}") % 2**32 for h in (0, 1)]
    path = out / f"input_{name}_{sid}.npz"
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        unit=spikes.unit_index[keep].astype(np.int32),
        trial=spikes.trial[keep].astype(np.int32),
        time=time[keep],
        half=half,
        minibatch_seeds=np.array(minibatch, dtype=np.int64),
        drift_rows=drift,
        side=side[drift],
        z_window=z[np.ix_(drift, steps)],
        dt_s=ss.DT_S,
        k=twin.units,
        chosen=chosen,
        window_s=WINDOW_S,
        wells=LANDSCAPES[name],
        stable=np.zeros(0),
        ridges=np.zeros(0),
        meta=np.array(
            [
                f"toy=realistic landscape={name} twin={sid} drift_trials={drift.size} "
                f"cells={twin.units} lam={lam}",
                f"revision={commit} issue=#173",
                f"minibatch={minibatch}",
            ]
        ),
    )
    return (
        f"{name} {sid}: drift trials {drift.size} (halves {int(np.sum(half == 0))} and "
        f"{int(np.sum(half == 1))}), cells {twin.units}, spikes {int(keep.sum())}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build Route B inputs on v2 toy twins.")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "outputs" / "route_b_toy_twins")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit}), so the inputs would name no code")
        return 1
    toy = _toy()
    for name in LANDSCAPES:
        for sid in TWINS:
            print(build(toy, sid, name, args.out, commit), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
