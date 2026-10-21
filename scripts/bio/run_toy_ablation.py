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
forward runs. With --noise multi_lag, A-plus's noise, in the error budget and in the filter,
is the multi-lag sigma of D-110, and every file name gains the suffix _multi_lag.

    uv run python scripts/bio/run_toy_ablation.py --jobs 2 --decoders tuned_filter --noise multi_lag
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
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
from intention.bio.toy.routes.projection import Settings
from intention.bio.toy.seeds import seed_for
from intention.bio.toy.simulate import simulate

OUT = REPO_ROOT / "reports" / "toy" / "runs"
LANDSCAPE, GRID_SEED = "two_wells", 0
CELLS = (100, 400)
ROUTES = ("A", "A-plus")
LIGHT_OFFS = ("full_end_s", "off_s")
DECODERS = ("linear", "tuned", "tuned_filter")


@dataclass(frozen=True)
class Job:
    """One session of an error-budget run. The defaults are the small grid's two_wells
    sessions at grid seed 0 with every configuration (T-T11)."""

    trials: int
    sigma: float
    commit: str
    decoders: tuple[str, ...] = ("linear",)
    errors_only: bool = False
    noise: str = "one_bin"
    grid_seed: int = GRID_SEED
    cells: tuple[int, ...] = CELLS
    light_offs: tuple[str, ...] = LIGHT_OFFS
    bin_s: float | None = None  # the route's bin width, the default setting when None
    configurations: tuple[str, ...] | None = None  # every configuration when None
    landscape: str = LANDSCAPE  # the generating landscape
    measure: str = "budget"  # or "path", D-115's held-out path log-likelihood


def _decoded(
    inp: ablation.Inputs,
    counts: np.ndarray,
    recovery: list[tuple[int, Any]],
    light_off: str,
    noise: str,
) -> tuple[dict[str, tuple[np.ndarray | None, np.ndarray | None] | None], dict[str, Any]]:
    """Step 1's positions under each decoder, in the linear projection's units, as the
    positions the dynamics are fitted on and those the scored trials are read from (D-108):
    (None, None) for the linear projection itself, and None for a filter whose dynamics
    could not be fitted. Also the multi-lag diagnostics of the filter's own dynamics."""
    fit = inp.fit
    out = tuned.decode(
        counts, fit.z, inp.side, settings=inp.settings, train=fit.train,
        drift_trials=fit.drift_trials, window=inp.window, starts=inp.starts, go=inp.go,
        recovery={r: x[light_off] for r, x in recovery}, noise_estimator=noise,
    )  # fmt: skip
    positions: dict[str, tuple[np.ndarray | None, np.ndarray | None] | None] = {
        "linear": (None, None),
        "tuned": (out.ml, None),
        "tuned_filter": None if out.filtered is None else (out.ml, out.filtered),
    }
    return positions, out.dynamics.noise_lags


def _budget_runs(
    inp_d: ablation.Inputs,
    decoder: str,
    noise: str,
    filter_lags: dict[str, Any],
    *,
    outcome: np.ndarray,
    seeds: list[int],
    runs: int,
    base: dict[str, Any],
    configurations: tuple[str, ...] | None,
) -> list[dict[str, Any]]:
    """The error budget's fifteen runs for one decoder, as records."""
    cache: dict[Any, Any] = {}
    lags = (
        ablation.dynamics(
            inp_d, ablation.positions(inp_d, False, False)[0], true_light=False
        ).noise_lags
        if noise == "multi_lag"
        else {}
    )
    config = base.pop("config")
    grid_seed = base.pop("grid_seed")
    out = []
    for name, true in ablation.configurations():
        if configurations is not None and name not in configurations:
            continue
        shares = ablation.predict_shares(inp_d, true, seeds, cache)
        record = run_record(
            config, grid_seed, part="error_budget", decoder=decoder,
            configuration=name, true_steps=sorted(true), noise_estimator=noise,
            settings=asdict(inp_d.settings), read_s=inp_d.read_s, **base,
        )  # fmt: skip
        record["true_class"] = outcome[inp_d.rows].tolist()
        record["models"] = {
            m: ablation.scores(shares[m], outcome[inp_d.rows], runs) for m in predict.MODELS
        }
        if noise == "multi_lag":
            record["noise_lags"] = lags
            if decoder == "tuned_filter":
                record["filter_noise_lags"] = filter_lags
        out.append(record)
    return out


def _session(job: Job) -> list[dict[str, Any]]:
    trials, sigma, commit, decoders = job.trials, job.sigma, job.commit, job.decoders
    errors_only, noise, grid_seed = job.errors_only, job.noise, job.grid_seed
    config = load_config()
    plan = Plan(
        cell_counts=tuple(config.grid.cells),
        sigmas=tuple(config.grid.sigma),
        settings=Settings() if job.bin_s is None else Settings(bin_s=job.bin_s),
    )
    st = plan.settings
    landscape = job.landscape
    tags = (NAMES.index(landscape), trials, plan.sigmas.index(sigma))
    seeds = {tag: seed_for(grid_seed, tag, *tags) for tag in ("session", "cells")}
    session = simulate(
        config, landscape, trials, sigma, seed=seeds["session"], protocol=plan.protocol
    )
    drawn = toy_cells.draw_cells(config, seed=seeds["cells"])
    go = config.trial.sample_s + config.trial.delay_s
    z_true = score.binned_truth(session.z, st.bin_s, config.dt_s)
    starts = np.arange(z_true.shape[1], dtype=float) * st.bin_s
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    silenced_rows = np.flatnonzero(session.silenced)
    halves = silenced_halves(session, seed_for(grid_seed, "silenced_split", *tags))
    default_noise, _ = laser.noise_models(config)
    light_seeds = [seed_for(grid_seed, "laser", *tags, int(r)) for r in silenced_rows]
    lights = laser.measured_lights(
        plan.laser_kind, session.light, config, default_noise, light_seeds
    )
    land = make(landscape, config)
    truth_at = go - st.window_s / 2

    drift_true = _true_drift(land, truth_at, config.trial.cue_c0 if land.keeps_cue else 0.0)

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
    for k in job.cells:
        chosen = toy_cells.subsample(len(drawn), k, seed_for(grid_seed, "subsample", *tags, k))
        counts = toy_cells.base_counts(drawn, session.z, chosen, config.dt_s)
        split_seed = seed_for(grid_seed, "split", *tags, k)
        forward_seeds = [seed_for(grid_seed, "forward", *tags, k, m) for m in range(3)]
        for route, light_off in product(routes, job.light_offs):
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
            decoded, filter_lags = (
                ({"linear": (None, None)}, {})
                if decoders == ("linear",)
                else _decoded(inp, counts, recovery, light_off, noise)
            )
            variants = {
                d: replace(inp, decoded=pair[0], decoded_read=pair[1], noise_estimator=noise)
                for d, pair in decoded.items()
                if pair is not None
            }
            if decoders != ("linear",):
                records.append(
                    run_record(
                        config, grid_seed, commit=commit, part="decode_error",
                        landscape=landscape, trials=trials, sigma=sigma, cells=k, route=route,
                        light_off=light_off, noise_estimator=noise,
                        errors={d: ablation.decode_error(v) for d, v in variants.items()},
                        noise={d: ablation.noise_check(v) for d, v in variants.items()},
                    )
                )  # fmt: skip
            for decoder in () if errors_only or job.measure == "path" else decoders:
                if decoder in variants:
                    records += _budget_runs(
                        variants[decoder], decoder, noise, filter_lags, outcome=session.outcome,
                        seeds=forward_seeds, runs=plan.runs, base=dict(
                            config=config, grid_seed=grid_seed, commit=commit, trials=trials,
                            sigma=sigma, cells=k, route=route, light_off=light_off,
                            landscape=landscape,
                        ), configurations=job.configurations,
                    )  # fmt: skip
            if job.measure == "path":
                records += _path_runs(
                    variants, decoders, run_record(
                        config, grid_seed, commit=commit, part="path", landscape=landscape,
                        trials=trials, sigma=sigma, cells=k, route=route, light_off=light_off,
                        noise_estimator=noise, settings=asdict(st), read_s=plan.read_s,
                    ),
                )  # fmt: skip
    return records


def _true_drift(land: Any, at: float, cue: float) -> Any:
    """The truth's drift at time ``at`` with the cue a cue-driven landscape keeps, by side."""

    def drift(z: np.ndarray, s: np.ndarray) -> np.ndarray:
        s = np.asarray(s, dtype=float)
        if z.ndim == 2 and s.ndim == 1:
            s = s[:, None]
        out: np.ndarray = land.drift(z, at, s) + cue * s
        return out

    return drift


def _path_runs(
    variants: dict[str, ablation.Inputs], decoders: tuple[str, ...], base: dict[str, Any]
) -> list[dict[str, Any]]:
    """D-115's held-out path log-likelihood for each decoder and path configuration, with a
    record of the failure when the decoder's filter could not be fitted."""
    out: list[dict[str, Any]] = []
    for decoder in decoders:
        if decoder not in variants:
            out.append(base | {"decoder": decoder, "configuration": None, "failure": "filter"})
            continue
        cache: dict[Any, Any] = {}
        for name, true in ablation.PATH_CONFIGURATIONS:
            scores = ablation.path_scores(variants[decoder], true, cache)
            out.append(
                base
                | {"decoder": decoder, "configuration": name, "true_steps": sorted(true), **scores}
            )
    return out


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
    ap.add_argument("--noise", choices=("one_bin", "multi_lag"), default="one_bin")
    ap.add_argument("--tag", default="small", help="names the output files")
    ap.add_argument("--grid-seeds", type=int, nargs="+", default=[GRID_SEED])
    ap.add_argument("--trials", type=int, nargs="+")
    ap.add_argument("--sigmas", type=float, nargs="+")
    ap.add_argument("--cells", type=int, nargs="+", default=list(CELLS))
    ap.add_argument("--light-offs", nargs="+", choices=LIGHT_OFFS, default=list(LIGHT_OFFS))
    ap.add_argument("--bin-s", type=float)
    ap.add_argument("--landscapes", nargs="+", choices=NAMES, default=[LANDSCAPE])
    ap.add_argument("--measure", choices=("budget", "path"), default="budget")
    ap.add_argument(
        "--configurations", nargs="+", choices=[n for n, _ in ablation.configurations()]
    )
    args = ap.parse_args(argv)
    decoders = DECODERS if args.errors_only else tuple(d for d in DECODERS if d in args.decoders)
    config = load_config()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit first, so the records name the code")
        return 1
    jobs = [
        Job(
            t, s, commit, decoders, errors_only=args.errors_only, noise=args.noise,
            grid_seed=g, cells=tuple(args.cells), light_offs=tuple(args.light_offs),
            bin_s=args.bin_s,
            configurations=None if args.configurations is None else tuple(args.configurations),
            landscape=land, measure=args.measure,
        )
        for land, g, t, s in product(
            args.landscapes, args.grid_seeds, args.trials or config.grid.trials,
            args.sigmas or config.grid.sigma,
        )
    ]  # fmt: skip
    started = time.time()
    records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(args.jobs) as pool:
        for done, rows in enumerate(pool.map(_session, jobs), start=1):
            records += rows
            print(f"{done}/{len(jobs)} sessions, {time.time() - started:.0f} s", flush=True)
    default = (
        args.tag == "small" and args.bin_s is None and args.configurations is None
        and args.landscapes == [LANDSCAPE] and args.measure == "budget"
    )  # fmt: skip
    checked = "linear" in decoders and not args.errors_only and default
    bad = check_against_pipeline(records) if checked else 0
    print(f"all-fitted runs that differ from the pipeline's prediction: {bad}")
    args.out.mkdir(parents=True, exist_ok=True)
    groups: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        if r["part"] == "decode_error":
            name = f"decode_error_{args.tag}"
        elif r["part"] == "path":
            name = f"path_{args.tag}_{r['route']}_{r['decoder']}"
        elif r["decoder"] == "linear":
            name = f"ablation_{args.tag}_{r['route']}"
        else:
            name = f"ablation_{args.tag}_{r['route']}_{r['decoder']}"
        if args.noise != "one_bin":
            name += f"_{args.noise}"
        groups.setdefault(name, []).append(r)
    for name, rows in groups.items():
        with gzip.open(args.out / f"{name}.jsonl.gz", "wt", encoding="utf-8") as out:
            for r in rows:
                out.write(json.dumps(r) + "\n")
    print(f"wrote {len(records)} records in {time.time() - started:.0f} s")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
