"""One toy session from simulation to scored records, one record per cell count (Stage 1
brief, sections 2 and 3, D-84 to D-89).

A session is simulated once and its 400 cells drawn once. Each cell count draws its own
subsample, fits Route A, and is scored against the ground truth. On the landscapes named
for it, the switching prediction runs for the store and both rivals, and the margins and
lifetimes are compared with the truth. Every record carries the grid seed, the commit,
the configuration's hash, the seeds of its parts and the training split.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from intention.bio.toy import cells as toy_cells
from intention.bio.toy import laser, predict, score
from intention.bio.toy.config import ToyConfig, run_record
from intention.bio.toy.landscapes import NAMES, Truth, make
from intention.bio.toy.routes import projection
from intention.bio.toy.seeds import seed_for
from intention.bio.toy.simulate import SILENCED_CLASSES, Session, simulate

TOLERANCES = (0.15, 0.25, 0.35)


@dataclass(frozen=True)
class Plan:
    """What a run of sessions does beyond the configuration."""

    cell_counts: tuple[int, ...]
    sigmas: tuple[float, ...]
    settings: projection.Settings = field(default_factory=projection.Settings)
    tolerances: tuple[float, ...] = TOLERANCES
    protocol: str = "half_delay"
    predict_on: tuple[str, ...] = ("two_wells",)
    lifetime_on: tuple[str, ...] = ("two_wells", "two_wells_deepening")
    light_off: str = "full_end_s"  # or "off_s": the candidates of decision 6
    read_s: float = 0.05  # a candidate of decision 8
    laser_kind: str = "sinusoid"
    runs: int = 1000
    cap_s: float = 60.0
    commit: str | None = None  # read once at the start of a long run


def _outcomes(session: Session) -> dict[str, int]:
    out = {c: int(np.sum(session.outcome[session.silenced] == c)) for c in SILENCED_CLASSES}
    undisturbed = ~session.silenced
    out["undisturbed"] = int(undisturbed.sum())
    out["undisturbed_correct"] = int(np.sum(session.outcome[undisturbed] == "correct"))
    return out


def _bins(time_s: float, bin_s: float, n_bins: int) -> int:
    return int(min(max(np.floor(time_s / bin_s + 1e-9), 0), n_bins - 1))


@dataclass
class _Context:
    """What every cell count of one session shares."""

    config: ToyConfig
    plan: Plan
    session: Session
    grid_seed: int
    tags: tuple[int, int, int]
    truth_at: float
    z_true: np.ndarray
    window: np.ndarray
    lights: list[dict[str, float] | str]
    silenced_rows: np.ndarray
    true_life: tuple[float, int] | None = None

    @property
    def landscape(self) -> str:
        return self.session.landscape

    def truth(self) -> Truth:
        return make(self.landscape, self.config).truth(self.truth_at)


def _cap(drawn: toy_cells.Cells, bound: float) -> dict[str, int]:
    """How many cells the 80 Hz cap touches: by baseline, and anywhere on [-bound, bound]."""
    peak = drawn.rates(np.linspace(-bound, bound, 301)).max(axis=1)
    return {
        "cells": len(drawn),
        "baseline_above_cap": int(np.sum(drawn.baseline_hz > drawn.cap_hz)),
        "rate_reaches_cap": int(np.sum(peak >= drawn.cap_hz)),
    }


def run_session(
    config: ToyConfig,
    plan: Plan,
    landscape: str,
    *,
    trials: int,
    sigma: float,
    grid_seed: int,
) -> list[dict[str, Any]]:
    """Simulate one session and return one scored record per cell count."""
    tags = (NAMES.index(landscape), trials, plan.sigmas.index(sigma))
    seeds = {tag: seed_for(grid_seed, tag, *tags) for tag in ("session", "cells")}
    session = simulate(
        config, landscape, trials, sigma, seed=seeds["session"], protocol=plan.protocol
    )
    drawn = toy_cells.draw_cells(config, seed=seeds["cells"])
    chosen = {
        k: toy_cells.subsample(len(drawn), k, seed_for(grid_seed, "subsample", *tags, k))
        for k in plan.cell_counts
    }
    union = np.unique(np.concatenate(list(chosen.values())))
    counts = toy_cells.base_counts(drawn, session.z, union, config.dt_s)
    row_of = {int(c): i for i, c in enumerate(union.tolist())}

    st = plan.settings
    go = config.trial.sample_s + config.trial.delay_s
    z_true = score.binned_truth(session.z, st.bin_s, config.dt_s)
    starts = np.arange(z_true.shape[1]) * st.bin_s
    window = np.flatnonzero((starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9))
    silenced_rows = np.flatnonzero(session.silenced)
    lights: list[dict[str, float] | str] = []
    if landscape in plan.predict_on:
        default_noise, _ = laser.noise_models(config)
        light_seeds = [seed_for(grid_seed, "laser", *tags, int(r)) for r in silenced_rows]
        lights = laser.measured_lights(
            plan.laser_kind, session.light, config, default_noise, light_seeds
        )
    # The truth of a changing landscape is taken at the middle of the fit's window.
    ctx = _Context(
        config, plan, session, grid_seed, tags, go - st.window_s / 2, z_true, window,
        lights, silenced_rows,
    )  # fmt: skip
    truth = ctx.truth()
    shared = {
        "route": "A",
        "landscape": landscape,
        "trials": trials,
        "sigma": sigma,
        "protocol": plan.protocol,
        "settings": asdict(st),
        "g": session.g,
        "outcomes": _outcomes(session),
        "cap": _cap(drawn, config.z_bound),
        "truth": {
            "at_s": ctx.truth_at,
            "stable": list(truth.stable),
            "ridges": list(truth.ridges),
            "wall_bowls": list(truth.wall_bowls),
            "neutral": [list(n) for n in truth.neutral],
        },
    }
    records = []
    for k in plan.cell_counts:
        split_seed = seed_for(grid_seed, "split", *tags, k)
        fit = projection.fit(
            counts[[row_of[int(c)] for c in chosen[k]]],
            session.side,
            session.outcome == "correct",
            session.silenced,
            sample_s=config.trial.sample_s,
            delay_s=config.trial.delay_s,
            settings=st,
            split_seed=split_seed,
        )
        part_seeds = {
            **seeds,
            "subsample": seed_for(grid_seed, "subsample", *tags, k),
            "split": split_seed,
        }
        record = run_record(
            config, grid_seed, commit=plan.commit, cells=k, part_seeds=part_seeds,
            train=fit.train.tolist(), failure=fit.failure, **shared,
        )  # fmt: skip
        if fit.ok:
            record |= _scored(ctx, fit, k)
        records.append(record)
    return records


def _scored(ctx: _Context, fit: projection.Fit, k: int) -> dict[str, Any]:
    """The fit, its recovery, and where they apply its margins, lifetimes and switching."""
    truth = ctx.truth()
    rows, cols = fit.drift_trials, ctx.window
    mapping = score.axis_map(ctx.z_true[np.ix_(rows, cols)], fit.z[np.ix_(rows, cols)])
    out: dict[str, Any] = {
        "fit": {
            "stable": list(fit.stable),
            "ridges": list(fit.ridges),
            "wall_bowls": list(fit.wall_bowls),
            "range": [fit.lo, fit.hi],
            "single_k": fit.single_k,
            "side_drift": {str(s): v for s, v in fit.side_drift.items()},
            "pooled_noise": fit.pooled_noise,
            "axis_map": list(mapping),
            "bins": {
                "centres": fit.centres.tolist(),
                "drift": fit.drift.tolist(),
                "noise": fit.noise.tolist(),
                "pairs": fit.pairs.tolist(),
            },
        },
        "recovery": score.recovery(fit.stable, fit.ridges, truth, mapping, ctx.plan.tolerances),
    }
    if ctx.landscape in ctx.plan.lifetime_on:
        out |= _lifetimes(ctx, fit, k)
    if ctx.lights:
        out["switching"] = _switching(ctx, fit, k)
    return out


def _lifetimes(ctx: _Context, fit: projection.Fit, k: int) -> dict[str, Any]:
    cfg, plan, truth = ctx.config, ctx.plan, ctx.truth()
    if ctx.true_life is None:
        land, at, sigma = make(ctx.landscape, cfg), ctx.truth_at, ctx.session.sigma
        ctx.true_life = predict.lifetime(
            lambda z: land.drift(z, at),
            lambda z: np.full(z.shape, sigma),
            (truth.stable[0], truth.stable[-1]),
            lo=-cfg.z_bound,
            hi=cfg.z_bound,
            dt=cfg.dt_s,
            runs=plan.runs,
            cap_s=plan.cap_s,
            seed=seed_for(ctx.grid_seed, "lifetime", *ctx.tags, 0),
        )
    life: dict[str, Any] = {"true_median_s": ctx.true_life[0], "true_capped": ctx.true_life[1]}
    if len(fit.stable) == 2:  # a lifetime needs two bottoms
        fitted = predict.lifetime(
            fit.drift_at,
            fit.noise_at,
            (fit.stable[0], fit.stable[1]),
            lo=fit.lo,
            hi=fit.hi,
            dt=cfg.dt_s,
            runs=plan.runs,
            cap_s=plan.cap_s,
            seed=seed_for(ctx.grid_seed, "lifetime", *ctx.tags, k),
        )
        life |= {"fitted_median_s": fitted[0], "fitted_capped": fitted[1]}
    return {
        "margins": {
            "true": list(score.margins(truth.stable, truth.ridges)),
            "fitted": list(score.margins(fit.stable, fit.ridges)),
        },
        "lifetime": life,
    }


def _switching(ctx: _Context, fit: projection.Fit, k: int) -> dict[str, Any]:
    """Predicted switch probabilities of the store and both rivals on the silenced trials
    whose fake trace rule C6 read, scored against whether each trial switched."""
    plan, st = ctx.plan, ctx.plan.settings
    n_bins = fit.z.shape[1]
    read = [(int(r), x) for r, x in zip(ctx.silenced_rows, ctx.lights, strict=True)]
    read = [(r, x) for r, x in read if not isinstance(x, str)]
    rows = np.array([r for r, _ in read], dtype=np.int64)
    off = np.array([x[plan.light_off] for _, x in read if not isinstance(x, str)])
    onset = np.array([x["onset_s"] for _, x in read if not isinstance(x, str)])
    start, at_onset = [], []
    for row, t_off, t_on in zip(rows.tolist(), off.tolist(), onset.tolist(), strict=True):
        first = _bins(t_off, st.bin_s, n_bins)
        last = _bins(t_off + plan.read_s - 1e-9, st.bin_s, n_bins) if plan.read_s else first
        start.append(float(fit.z[row, first : last + 1].mean()))
        at_onset.append(float(fit.z[row, _bins(t_on, st.bin_s, n_bins)]))
    switched = ctx.session.outcome[rows] == "switch"
    cfg = ctx.config
    out: dict[str, Any] = {
        "light_off": plan.light_off,
        "read_s": plan.read_s,
        "trials": int(rows.size),
        "unread": len(ctx.lights) - len(read),
        "switched": switched.astype(int).tolist(),
    }
    for m, model in enumerate(predict.MODELS):
        p, ridge = predict.switch_probability(
            fit,
            model,
            np.array(start),
            start_s=off,
            onset=np.array(at_onset),
            side=ctx.session.side[rows],
            go_s=cfg.trial.sample_s + cfg.trial.delay_s,
            dt=cfg.dt_s,
            runs=plan.runs,
            seed=seed_for(ctx.grid_seed, "forward", *ctx.tags, k, m),
        )
        out[model] = {
            "p": p.tolist(),
            "log_likelihood": predict.log_likelihood(p, switched, plan.runs),
            "ridge_reference": ridge,
        }
    return out
