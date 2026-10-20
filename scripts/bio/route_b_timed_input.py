"""Build the input of a Route B fit from one toy session (Route B settings 2 and 5, D-91 to
D-93, D-99).

The session is one of the grid's sessions, by default two_wells at 400 trials, sigma 0.3 and
grid seed 0, simulated with the pipeline's own seeds. The cells are its subsample at the
chosen cell count (100 by default), and the trials are Route A's drift trials at that count:
the undisturbed trials outside the training split. Spike times at 1 ms are cut to the last
600 ms of the delay, so each trial ends at the go cue. The trials go into two halves by
alternating within each side, as NeuralFlow's population example does. Each half gets its
minibatch seed from the grid seed (T-T06). The true z of each trial in the window, the chosen
cells and the truth's points are kept for the report. The script refuses a tree with
uncommitted changes, so the input names the code that built it.

    uv run --group toy python scripts/bio/route_b_timed_input.py [--landscape two_wells]
        [--trials 400] [--sigma 0.3] [--seed 0] [--cells 100] [--out PATH]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import cells
from intention.bio.toy.config import load_config
from intention.bio.toy.landscapes import NAMES, make
from intention.bio.toy.pipeline import Plan
from intention.bio.toy.routes import projection
from intention.bio.toy.seeds import seed_for
from intention.bio.toy.simulate import simulate

OUT = REPO_ROOT / "outputs" / "toy" / "route_b_timed"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--landscape", default="two_wells")
    ap.add_argument("--trials", type=int, default=400)
    ap.add_argument("--sigma", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=0, help="grid seed")
    ap.add_argument("--cells", type=int, default=100)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    k = args.cells
    landscape, trials, sigma, grid_seed = args.landscape, args.trials, args.sigma, args.seed
    out = args.out or OUT / f"input_{landscape}_t{trials}_s{sigma:g}_g{grid_seed}_k{k}.npz"
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit first, so the input names the code")
        return 1

    config = load_config()
    plan = Plan(cell_counts=tuple(config.grid.cells), sigmas=tuple(config.grid.sigma))
    tags = (NAMES.index(landscape), trials, plan.sigmas.index(sigma))
    seeds = {tag: seed_for(grid_seed, tag, *tags) for tag in ("session", "cells")}
    session = simulate(
        config, landscape, trials, sigma, seed=seeds["session"], protocol=plan.protocol
    )
    drawn = cells.draw_cells(config, seed=seeds["cells"])
    subsample_seed = seed_for(grid_seed, "subsample", *tags, k)
    split_seed = seed_for(grid_seed, "split", *tags, k)
    minibatch = [seed_for(grid_seed, "minibatch", *tags, k, half) for half in (0, 1)]
    chosen = cells.subsample(len(drawn), k, subsample_seed)
    usable = ~session.silenced & (session.outcome == "correct")
    train = projection.split(session.side, usable, plan.settings.train_fraction, split_seed)
    drift = np.setdiff1d(np.flatnonzero(~session.silenced), train)

    go = config.trial.sample_s + config.trial.delay_s
    window = plan.settings.window_s
    spikes = cells.spikes(drawn, session.z[drift], chosen, config.dt_s)
    keep = (spikes.time_s >= go - window - 1e-9) & (spikes.time_s < go - 1e-9)

    half = np.zeros(drift.size, dtype=np.int8)
    for s in (1, -1):
        mine = np.flatnonzero(session.side[drift] == s)
        half[mine[1::2]] = 1

    steps = np.flatnonzero((session.t >= go - window - 1e-9) & (session.t <= go + 1e-9))
    truth = make(landscape, config).truth(go - window / 2)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out,
        unit=spikes.unit_index[keep].astype(np.int32),
        trial=spikes.trial[keep].astype(np.int32),
        time=spikes.time_s[keep] - (go - window),
        half=half,
        minibatch_seeds=np.array(minibatch, dtype=np.int64),
        drift_rows=drift,
        side=session.side[drift],
        z_window=session.z[np.ix_(drift, steps)],
        dt_s=config.dt_s,
        chosen=np.asarray(chosen, dtype=np.int64),
        cells_seed=seeds["cells"],
        k=k,
        window_s=window,
        stable=np.asarray(truth.stable, dtype=float),
        ridges=np.asarray(truth.ridges, dtype=float),
        meta=np.array(
            [
                f"landscape={landscape} trials={trials} sigma={sigma} grid_seed={grid_seed} k={k}",
                f"revision={commit} config_hash={config.config_hash()}",
                f"seeds session={seeds['session']} cells={seeds['cells']} "
                f"subsample={subsample_seed} split={split_seed} minibatch={minibatch}",
            ]
        ),
    )
    print(
        f"wrote {out}: drift trials {drift.size} (halves {np.sum(half == 0)} and "
        f"{np.sum(half == 1)}), spikes {int(keep.sum())}, minibatch seeds {minibatch}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
