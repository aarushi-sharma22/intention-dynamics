"""The toy at 40 cells under the real fit's instrument, a sensitivity analysis of section 10 run
after scoring (Amendment 1, item 17, #132), with Amendment 2's blur check on the same sessions.

The sessions are the small grid's, rebuilt from grid seed 0 with the toy's own seed tags: two_wells
and single_well at 200, 400 and 800 trials and sigma 0.15, 0.3 and 0.5, nine each. Each is fitted
as the real fit and the path test fit it: A-plus with the light off at the end of the ramp,
on the tuned decode rescaled so the training trials end at +1 and -1, with the multi-lag noise
(``ablation.dynamics`` on ``ablation.positions``, every step fitted). Per session the script
records whether the store has a ridge inside its binned range, and R, Var(z), k_blur, single_well's
k and k / k_blur, with Var(z) over the pairs the drift is fitted on (``blur.pairs``). It writes
reports/toy/ridge_40_cells.md and reports/toy/runs/ridge_40_cells.jsonl.gz.

    caffeinate -i uv run python scripts/bio/run_toy_ridge_40.py --jobs 3
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import blur
from intention.bio.toy import ablation, laser, score
from intention.bio.toy import cells as toy_cells
from intention.bio.toy.config import load_config
from intention.bio.toy.landscapes import NAMES, make
from intention.bio.toy.pipeline import Plan, fit_variant, silenced_halves
from intention.bio.toy.routes import tuned
from intention.bio.toy.routes.projection import Settings
from intention.bio.toy.seeds import seed_for
from intention.bio.toy.simulate import simulate

OUT = REPO_ROOT / "reports" / "toy"
LANDSCAPES = ("two_wells", "single_well")
CELLS = 40
GRID_SEED = 0
LIGHT_OFF = "off_s"  # decision 6, the end of the ramp


def session(job: tuple[str, int, float, str]) -> dict[str, Any]:
    landscape, trials, sigma, commit = job
    config = load_config()
    plan = Plan(cell_counts=tuple(config.grid.cells), sigmas=tuple(config.grid.sigma),
                settings=Settings())  # fmt: skip
    st = plan.settings
    tags = (NAMES.index(landscape), trials, plan.sigmas.index(sigma))
    seeds = {tag: seed_for(GRID_SEED, tag, *tags) for tag in ("session", "cells")}
    sim = simulate(config, landscape, trials, sigma, seed=seeds["session"], protocol=plan.protocol)
    drawn = toy_cells.draw_cells(config, seed=seeds["cells"])
    go = config.trial.sample_s + config.trial.delay_s
    z_true = score.binned_truth(sim.z, st.bin_s, config.dt_s)
    starts = np.arange(z_true.shape[1], dtype=float) * st.bin_s
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    silenced_rows = np.flatnonzero(sim.silenced)
    halves = silenced_halves(sim, seed_for(GRID_SEED, "silenced_split", *tags))
    default_noise, _ = laser.noise_models(config)
    light_seeds = [seed_for(GRID_SEED, "laser", *tags, int(r)) for r in silenced_rows]
    lights = laser.measured_lights(plan.laser_kind, sim.light, config, default_noise, light_seeds)
    fit_rows = set(halves["fit"])
    recovery_list = [
        (int(r), x[LIGHT_OFF])
        for r, x in zip(silenced_rows, lights, strict=True)
        if int(r) in fit_rows and not isinstance(x, str)
    ]
    recovery = dict(recovery_list)
    chosen = toy_cells.subsample(len(drawn), CELLS, seed_for(GRID_SEED, "subsample", *tags, CELLS))
    counts = toy_cells.base_counts(drawn, sim.z, chosen, config.dt_s)
    split_seed = seed_for(GRID_SEED, "split", *tags, CELLS)
    out: dict[str, Any] = {"landscape": landscape, "trials": trials, "sigma": sigma,
                           "cells": CELLS, "commit": commit}  # fmt: skip
    fit = fit_variant(config, sim, counts, lights, route="A-plus", light_off=LIGHT_OFF,
                      settings=st, split_seed=split_seed, fit_rows=halves["fit"])  # fmt: skip
    if not fit.ok:
        return out | {"failure": f"route: {fit.failure}"}
    decoded = tuned.decode(
        counts, fit.z, sim.side, settings=st, train=fit.train, drift_trials=fit.drift_trials,
        window=window, starts=starts, go=go, recovery=recovery, noise_estimator="multi_lag",
    )  # fmt: skip
    if decoded.filtered is None:
        return out | {"failure": "filter"}
    land = make(landscape, config)
    inp = ablation.Inputs(
        fit=fit, z_true=z_true, side=sim.side, window=window, starts=starts, go=go,
        dt=config.dt_s, z_bound=config.z_bound, sigma=sigma, gain=sim.g, light=sim.light,
        drift_true=lambda z, s: land.drift(z, go - st.window_s / 2), rows=np.zeros(0, np.int64),
        measured=[], recovery_rows=[r for r, _ in recovery_list],
        recovery_measured=[x for _, x in recovery_list], true_class=sim.outcome[:0],
        origin_true=np.zeros(0), settings=st, route="A-plus", light_off=LIGHT_OFF,
        read_s=plan.read_s, runs=plan.runs, rewind_within=config.outcome.rewind_within,
        pause_within=config.outcome.pause_within,
    )  # fmt: skip
    inp = replace(inp, decoded=decoded.ml, decoded_read=decoded.filtered,
                  noise_estimator="multi_lag")  # fmt: skip
    w = ablation.positions(inp, False, False)[0]
    dyn = ablation.dynamics(inp, w, true_light=False)
    if not dyn.ok:
        return out | {"failure": f"dynamics: {dyn.failure}"}
    starts_z, _ = blur.pairs(w, dyn, side=sim.side, window=window, starts=starts, go=go,
                             recovery=recovery, bin_s=st.bin_s)  # fmt: skip
    reading = float(dyn.noise_lags["intercept"]) / 2
    k_blur = blur.blur_slope(reading, starts_z, st.bin_s)
    return out | {
        "failure": "",
        "stable": list(dyn.stable),
        "ridges": list(dyn.ridges),
        "range": [dyn.lo, dyn.hi],
        "ridge_inside": bool(dyn.ridges),
        "R": reading,
        "var_z": float(np.var(starts_z, ddof=1)),
        "k_blur": k_blur,
        "k": float(dyn.single_k),
        "ratio": float(dyn.single_k) / k_blur,
        "sigma_fitted": dyn.noise_lags.get("sigma"),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    config = load_config()
    jobs = [(land, t, s, commit) for land, t, s in
            product(LANDSCAPES, config.grid.trials, config.grid.sigma)]  # fmt: skip
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(session, jobs))
    with gzip.open(OUT / "runs" / "ridge_40_cells.jsonl.gz", "wt", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps(r, default=float) + "\n")
    rows = []
    for r in records:
        if r["failure"]:
            rows.append(f"| {r['landscape']} | {r['trials']} | {r['sigma']:g} | failed: "
                        f"{r['failure']} | | | | | | |")  # fmt: skip
            continue
        rows.append(
            f"| {r['landscape']} | {r['trials']} | {r['sigma']:g} | "
            f"{'yes' if r['ridge_inside'] else 'no'} | {r['R']:.3g} | {r['var_z']:.3g} | "
            f"{r['k_blur']:.3g} | {r['k']:.3g} | {r['ratio']:.3g} | "
            f"{', '.join(f'{v:.2f}' for v in r['stable']) or 'none'} |"
        )
    summary = []
    for land in LANDSCAPES:
        mine = [r for r in records if r["landscape"] == land and not r["failure"]]
        ratios = [r["ratio"] for r in mine]
        summary.append(
            f"- {land}: a ridge inside the binned range in {sum(r['ridge_inside'] for r in mine)} "
            f"of {len(mine)} fitted sessions"
            + (
                f", k / k_blur from {min(ratios):.3g} to {max(ratios):.3g}, median "
                f"{np.median(ratios):.3g}"
                if ratios
                else ""
            )
            + f", {sum(1 for r in records if r['landscape'] == land and r['failure'])} failed."
        )
    text = "\n".join([
        "# The toy at 40 cells under the real fit's instrument",
        "",
        f"Run at commit {commit[:7]} by `scripts/bio/run_toy_ridge_40.py`, after the Inagaki "
        "scoring, as section 10 of the preregistration states it (Amendment 1, item 17, #132), "
        "with Amendment 2's blur check on the same sessions. The sessions are the small grid's "
        "two_wells and single_well sessions, grid seed 0, at 40 cells. Each is fitted with "
        "A-plus with the light off at the end of the ramp, on the tuned decode rescaled so the "
        "training trials end at +1 and -1, with the multi-lag noise, as the real fit is.",
        "",
        *summary,
        "",
        "| landscape | trials | sigma | ridge inside the data | R | Var(z) | k_blur | k | "
        "k / k_blur | stable |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *rows,
        "",
    ])  # fmt: skip
    (OUT / "ridge_40_cells.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
