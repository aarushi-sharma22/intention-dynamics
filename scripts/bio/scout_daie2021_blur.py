"""D-265, step 4a's Chen and Inagaki rows: the single-bin read of their undisturbed trials, from
the production readout's filter positions and from the unfiltered decode beside them, as the
approved spec sets them (`docs/bio/2026-11-25_d265_daie2021_scout_spec.md`).

The sessions, sigmas and filter are the production readout's (D-213,
`scripts/bio/engine_production_readout.py`): each session's undisturbed drift trials, the trials
that did not train its decode, through the grid forward filter over every 50 ms bin from the
sample's start to the go cue with Chen's store as the drift. Each trial's posterior mean in each
bin is kept, which that record does not hold, and beside it the instrument's unfiltered decoded
position in the same bin. Both are read by the Daie rule, unweighted, every trial counted by its
instruction: the share of trials on their instructed side of 0, and the time the two sides' mean
positions first reach half their gap over the last 100 ms before the go cue.

Writes reports/bio/daie2021_scout/blur_chen_inagaki.json.

    caffeinate -i uv run python scripts/bio/scout_daie2021_blur.py
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_production_readout as pr

from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, crosslab, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.routes import tuned
from intention.bio.toy.v2 import finkelstein_path as fp

OUT = REPO_ROOT / "reports" / "bio" / "daie2021_scout"
GRID = np.round(np.arange(-1.2, 3.101, 0.05), 3)  # seconds from the delay's start, as Daie's
ENDS_S = 0.1


def reads(z: np.ndarray, side: np.ndarray, centres: np.ndarray, go: float) -> dict[str, Any]:
    """The single-bin read and the half-gap time of positions ``z``, trials by bins."""
    on_side = ((side[:, None] == 1) & (z > 0)) | ((side[:, None] == -1) & (z < 0))
    read = on_side.mean(axis=0)
    gap = z[side == 1].mean(axis=0) - z[side == -1].mean(axis=0)
    final = gap[centres >= go - ENDS_S].mean()
    up = np.flatnonzero(gap >= final / 2)
    return {
        "curve": [
            None if np.isnan(x) else float(x)
            for x in np.interp(GRID, centres, read, left=np.nan, right=np.nan)
        ],
        "read_at_cue": float(read[-1]),
        "half_gap_s": float(centres[up[0]]) if up.size else None,
        "final_gap": float(final),
    }


def one(job: tuple[str, str, float | None]) -> dict[str, Any]:
    dataset, sid, sigma = job
    fit = pr._gz(pr.FIT)
    _, ridge, _ = crosslab.ridge(fit)
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    rows, _ = reading.chen_rows(s) if dataset == chen.DATASET else reading.inagaki_rows(s)
    sample_s, span_s = pr.TIMING[dataset]
    if rows.size == 0:
        return {"dataset": dataset, "session": sid, "failure": "no undisturbed trials"}
    inst = reading.instrument(s, rows, dataset=dataset, span_s=span_s)
    if isinstance(inst, str):
        return {"dataset": dataset, "session": sid, "failure": inst}
    if sigma is None:
        lags = reading.noise(inst)
        if lags["sigma"] is None:
            return {"dataset": dataset, "session": sid, "failure": "noise"}
        sigma = float(lags["sigma"])
    cols = np.flatnonzero(inst.starts + pr.BIN_S <= span_s + 1e-9)
    grid, loglik = fp.ascending(
        inst.grid, inst.loglik[np.ix_(inst.others, cols)].astype(np.float32)
    )
    store = cs.models_from(fit["pooled"])["store"]
    step = tuned.transition(grid, store.drift(grid, 0), np.full(grid.shape, sigma), pr.BIN_S)
    filtered, _ = pr.posterior_paths(grid, np.asarray(loglik, dtype=float), step, ridge)
    unfiltered = np.asarray(inst.ml[np.ix_(inst.others, cols)], dtype=float)
    side = inst.side[inst.others]
    centres = inst.starts[cols] + pr.BIN_S / 2 - sample_s
    go = span_s - sample_s
    return {
        "dataset": dataset,
        "session": sid,
        "failure": "",
        "trials": int(side.size),
        "filtered": reads(filtered, side, centres, go),
        "unfiltered": reads(unfiltered, side, centres, go),
    }


def main() -> int:
    fit = pr._gz(pr.FIT)
    jobs: list[tuple[str, str, float | None]] = [
        (chen.DATASET, r["session"], float(r["sigma"])) for r in fit["sessions"] if not r["failure"]
    ]
    jobs += [
        (analysis_set.DATASET, r["session"], None)
        for r in pr._gz(pr.NUISANCE)["sessions"]
        if r.get("dataset") == analysis_set.DATASET and not r["failure"]
    ]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, jobs))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "blur_chen_inagaki.json").write_text(
        json.dumps({"grid_s": GRID.tolist(), "sessions": got}), encoding="utf-8"
    )
    print(f"{sum(not g['failure'] for g in got)} of {len(got)} sessions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
