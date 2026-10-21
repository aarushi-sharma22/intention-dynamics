"""Run the error budget of the switching prediction on two_wells (T-T11, D-106).

For the small grid's nine two_wells sessions (grid seed 0), at 100 and 400 cells, for Route A
and A-plus and both light-off readings of decision 6, the switching prediction runs with the
true quantity at steps 1 to k and the fitted one at steps k + 1 to 7, for k from 0 to 7, and
with the truth everywhere except one fitted step, for each step (intention.bio.toy.ablation).
Each session is prepared exactly as run_session prepares it, so the run with every step fitted
reproduces the pipeline's own prediction, which the script checks against the small grid's
records. Records go to reports/toy/runs/ablation_small_{route}.jsonl.gz.

With --decoders, step 1's position comes from other decoders as well, for A-plus only (T-T12,
D-107): "tuned", the maximum-likelihood decode under each cell's tuning curve, and
"tuned_filter", the same decode whose read comes from its likelihoods filtered forward with
the drift and noise of A-plus fitted on the unsmoothed tuned decode, the dynamics being
fitted on the unsmoothed decode as well (intention.bio.toy.routes.tuned, D-108). Their records go to
ablation_small_A-plus_{decoder}.jsonl.gz, and every decoder's position error to
decode_error_small.jsonl.gz.

    uv run python scripts/bio/run_toy_ablation.py --jobs 4
    uv run python scripts/bio/run_toy_ablation.py --jobs 2 --decoders tuned tuned_filter

With --errors-only, only every decoder's position error is computed and written, without the
forward runs.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import ablation, laser, predict, score
from intention.bio.toy import cells as toy_cells
from intention.bio.toy.config import load_config, run_record
from intention.bio.toy.landscapes import NAMES, make
from intention.bio.toy.pipeline import Plan, fit_variant, silenced_halves
from intention.bio.toy.routes import tuned
from intention.bio.toy.seeds import seed_for
from intention.bio.toy.simulate import simulate

OUT = REPO_ROOT / "reports" / "toy" / "runs"
LANDSCAPE, GRID_SEED = "two_wells", 0
CELLS = (100, 400)
ROUTES = ("A", "A-plus")
LIGHT_OFFS = ("full_end_s", "off_s")
DECODERS = ("linear", "tuned", "tuned_filter")


def _decoded(
    inp: ablation.Inputs, counts: np.ndarray, recovery: list[tuple[int, Any]], light_off: str
) -> dict[str, tuple[np.ndarray | None, np.ndarray | None] | None]:
    """Step 1's positions under each decoder, in the linear projection's units, as the
    positions the dynamics are fitted on and those the scored trials are read from (D-108):
    (None, None) for the linear projection itself, and None for a filter whose dynamics
    could not be fitted."""
    fit = inp.fit
    out = tuned.decode(
        counts, fit.z, inp.side, settings=inp.settings, train=fit.train,
        drift_trials=fit.drift_trials, window=inp.window, starts=inp.starts, go=inp.go,
        recovery={r: x[light_off] for r, x in recovery},
    )  # fmt: skip
    return {
        "linear": (None, None),
        "tuned": (out.ml, None),
        "tuned_filter": None if out.filtered is None else (out.ml, out.filtered),
    }


def _session(job: tuple[int, float, str, tuple[str, ...], bool]) -> list[dict[str, Any]]:
    trials, sigma, commit, decoders, errors_only = job
    config = load_config()
    plan = Plan(cell_counts=tuple(config.grid.cells), sigmas=tuple(config.grid.sigma))
    st = plan.settings
    tags = (NAMES.index(LANDSCAPE), trials, plan.sigmas.index(sigma))
    seeds = {tag: seed_for(GRID_SEED, tag, *tags) for tag in ("session", "cells")}
    session = simulate(
        config, LANDSCAPE, trials, sigma, seed=seeds["session"], protocol=plan.protocol
    )
    drawn = toy_cells.draw_cells(config, seed=seeds["cells"])
    go = config.trial.sample_s + config.trial.delay_s
    z_true = score.binned_truth(session.z, st.bin_s, config.dt_s)
    starts = np.arange(z_true.shape[1], dtype=float) * st.bin_s
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    silenced_rows = np.flatnonzero(session.silenced)
    halves = silenced_halves(session, seed_for(GRID_SEED, "silenced_split", *tags))
    default_noise, _ = laser.noise_models(config)
    light_seeds = [seed_for(GRID_SEED, "laser", *tags, int(r)) for r in silenced_rows]
    lights = laser.measured_lights(
        plan.laser_kind, session.light, config, default_noise, light_seeds
    )
    land = make(LANDSCAPE, config)
    truth_at = go - st.window_s / 2

    def drift_true(z: np.ndarray) -> np.ndarray:
        return land.drift(z, truth_at)

    score_rows = set(halves["score"])
    read = [
        (int(r), x)
        for r, x in zip(silenced_rows, lights, strict=True)
        if int(r) in score_rows and not isinstance(x, str)
    ]
    fit_rows = set(halves["fit"])
    recovery = [
        (int(r), x)
        for r, x in zip(silenced_rows, lights, strict=True)
        if int(r) in fit_rows and not isinstance(x, str)
    ]
    rows = np.array([r for r, _ in read], dtype=np.int64)
    routes = ROUTES if decoders == ("linear",) else ("A-plus",)
    records = []
    for k in CELLS:
        chosen = toy_cells.subsample(len(drawn), k, seed_for(GRID_SEED, "subsample", *tags, k))
        counts = toy_cells.base_counts(drawn, session.z, chosen, config.dt_s)
        split_seed = seed_for(GRID_SEED, "split", *tags, k)
        forward_seeds = [seed_for(GRID_SEED, "forward", *tags, k, m) for m in range(3)]
        for route, light_off in product(routes, LIGHT_OFFS):
            fit = fit_variant(
                config, session, counts, lights, route=route, light_off=light_off,
                settings=st, split_seed=split_seed, fit_rows=halves["fit"],
            )  # fmt: skip
            if not fit.ok:
                continue
            inp = ablation.Inputs(
                fit=fit, z_true=z_true, side=session.side, window=window, starts=starts, go=go,
                dt=config.dt_s, z_bound=config.z_bound, sigma=sigma, gain=session.g,
                light=session.light, drift_true=drift_true, rows=rows,
                measured=[x for _, x in read], recovery_rows=[r for r, _ in recovery],
                recovery_measured=[x[light_off] for _, x in recovery],
                true_class=session.outcome[rows], origin_true=session.z0[rows].astype(float),
                settings=st, route=route, light_off=light_off, read_s=plan.read_s,
                runs=plan.runs, rewind_within=config.outcome.rewind_within,
                pause_within=config.outcome.pause_within,
            )  # fmt: skip
            decoded = (
                {"linear": (None, None)}
                if decoders == ("linear",)
                else _decoded(inp, counts, recovery, light_off)
            )
            variants = {
                d: replace(inp, decoded=pair[0], decoded_read=pair[1])
                for d, pair in decoded.items()
                if pair is not None
            }
            if decoders != ("linear",):
                errors = {d: ablation.decode_error(v) for d, v in variants.items()}
                noise = {d: ablation.noise_check(v) for d, v in variants.items()}
                records.append(
                    run_record(
                        config, GRID_SEED, commit=commit, part="decode_error",
                        landscape=LANDSCAPE, trials=trials, sigma=sigma, cells=k, route=route,
                        light_off=light_off, errors=errors, noise=noise,
                    )
                )  # fmt: skip
            for decoder in () if errors_only else decoders:
                if decoder not in variants:
                    continue
                inp_d = variants[decoder]
                cache: dict[Any, Any] = {}
                for name, true in ablation.configurations():
                    shares = ablation.predict_shares(inp_d, true, forward_seeds, cache)
                    record = run_record(
                        config, GRID_SEED, commit=commit, part="error_budget",
                        landscape=LANDSCAPE, trials=trials, sigma=sigma, cells=k, route=route,
                        light_off=light_off, decoder=decoder, configuration=name,
                        true_steps=sorted(true),
                    )  # fmt: skip
                    record["true_class"] = session.outcome[rows].tolist()
                    record["models"] = {
                        m: ablation.scores(shares[m], session.outcome[rows], plan.runs)
                        for m in predict.MODELS
                    }
                    records.append(record)
    return records


def check_against_pipeline(records: list[dict[str, Any]]) -> int:
    """How many all-fitted runs differ from the small grid's own predictions."""
    stored = {}
    for route, light_off in product(ROUTES, LIGHT_OFFS):
        path = OUT / f"grid_small_{route}_{light_off}.jsonl.gz"
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r["landscape"] == LANDSCAPE and r["cells"] in CELLS and "switching" in r:
                    key = (r["trials"], r["sigma"], r["cells"], route, light_off)
                    stored[key] = r["switching"]
    bad = 0
    for r in records:
        if r["configuration"] != "true to 0" or r["decoder"] != "linear":
            continue
        key = (r["trials"], r["sigma"], r["cells"], r["route"], r["light_off"])
        for m in predict.MODELS:
            if not np.allclose(r["models"][m]["p"], stored[key][m]["p"], atol=1e-4):
                bad += 1
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--decoders", nargs="+", choices=DECODERS, default=["linear"])
    ap.add_argument("--errors-only", action="store_true")
    args = ap.parse_args(argv)
    decoders = DECODERS if args.errors_only else tuple(d for d in DECODERS if d in args.decoders)
    config = load_config()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit first, so the records name the code")
        return 1
    jobs = [
        (t, s, commit, decoders, args.errors_only)
        for t, s in product(config.grid.trials, config.grid.sigma)
    ]
    started = time.time()
    records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(args.jobs) as pool:
        for done, rows in enumerate(pool.map(_session, jobs), start=1):
            records += rows
            print(f"{done}/{len(jobs)} sessions, {time.time() - started:.0f} s", flush=True)
    bad = check_against_pipeline(records) if "linear" in decoders and not args.errors_only else 0
    print(f"all-fitted runs that differ from the pipeline's prediction: {bad}")
    args.out.mkdir(parents=True, exist_ok=True)
    groups: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        if r["part"] == "decode_error":
            name = "decode_error_small"
        elif r["decoder"] == "linear":
            name = f"ablation_small_{r['route']}"
        else:
            name = f"ablation_small_{r['route']}_{r['decoder']}"
        groups.setdefault(name, []).append(r)
    for name, rows in groups.items():
        with gzip.open(args.out / f"{name}.jsonl.gz", "wt", encoding="utf-8") as out:
            for r in rows:
                out.write(json.dumps(r) + "\n")
    print(f"wrote {len(records)} records in {time.time() - started:.0f} s")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
