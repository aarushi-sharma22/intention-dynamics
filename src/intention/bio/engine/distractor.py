"""The input channel's prediction of D-215, its pieces shared by Finkelstein's sessions and the
toy twins (`docs/bio/2026-10-30_d215_finkelstein_prediction_spec.md`).

A session enters as a ``Bundle``: its decode's grid, its read sigma, its Mini share, its first-lick
latency and the delay's emissions of three sets of trials, the plain lick-left drift trials for the
light-off gate, the fit half's distractor trials with their decoded displacement for the push, and
the score half's lick-left distractor trials for the prediction. The engine is one Euler step at
1 ms of dz = f(z) dt + F g(t) u(t) dt + sigma dW on a tabulated drift f, reflecting at the drift's
range, where u is 1 over a Full pulse and the session's Mini share over a Mini one, and g is the
input channel's gain, linear through the delay to ``GAIN_RATIO`` of its start with mean 1, read at
the pulse's middle (D-185, ``finkelstein.gain_at``). A run starts from draws of the trial's filter
posterior at the pulse's onset, the filter stepping through the delay's 50 ms bins with the same
drift and sigma, the first bin conditioned on. Nothing here reads a file or an outcome.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.toy.config import ToyConfig
from intention.bio.toy.routes import shared, tuned
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]
DT_S = 0.001
BIN_S = 0.05
DRAWS = 200  # starts per trial for the gate and the prediction, decision 18's number
FORCE_DRAWS = 50  # starts per trial for the push's fit, its cells pooling thousands of trials
GAIN_RATIO = 0.1  # the gain schedule as the toy located it (D-185)
LAG_S = 0.1  # D-206: the bin 100 ms after the light, here the pulse, ends
CLASSES = fp.CLASSES
#: The forces the push's fit is read on, per second on a Full pulse at gain 1, its sign free.
FORCES = np.concatenate([-np.geomspace(20.0, 0.005, 40), [0.0], np.geomspace(0.005, 20.0, 40)])
ZERO = 40  # the index of the zero force in ``FORCES``
RESAMPLES = 1000
#: The prediction's groups of trials: each onset, Full and Mini pooled, then each class.
GROUPS = ("early", "late", "early Full", "early Mini", "late Full", "late Mini")


@dataclass(frozen=True)
class Drift:
    """A drift tabulated on ``z``, held at its ends beyond them, the ball reflecting at ``lo`` and
    ``hi``, and the side read right of ``boundary``."""

    z: Array
    f: Array
    lo: float
    hi: float
    boundary: float

    @classmethod
    def tabulate(cls, fn: Callable[[Array], Array], lo: float, hi: float, boundary: float) -> Drift:
        z = np.linspace(lo, hi, 20001)
        return cls(z, np.asarray(fn(z), dtype=float), lo, hi, boundary)

    def __call__(self, x: Array) -> Array:
        out: Array = np.interp(x, self.z, self.f)
        return out


@dataclass
class Bundle:
    """One session's or twin's trials for D-215. Emissions are the delay's bins from its start,
    (trials, bins, points), on the ascending ``grid``."""

    name: str
    grid: Array
    sigma: float
    mini: float
    latency: float
    plain: npt.NDArray[np.float32]  # the plain lick-left drift trials
    plain_weight: Array  # each correct one standing for its side's correct trials (D-213)
    plain_right: int  # right licks among every plain lick-left trial with a response
    plain_total: int
    fit: npt.NDArray[np.float32]  # the fit half's distractor trials, both sides
    fit_codes: npt.NDArray[np.int8]
    fit_side: npt.NDArray[np.int8]
    fit_displacement: Array  # decoded, against the plain drift trials of its side, in its bin
    score: npt.NDArray[np.float32]  # the score half's lick-left distractor trials
    score_codes: npt.NDArray[np.int8]
    score_right: npt.NDArray[np.int8] | None = None  # the toy's true lick, never real data's


def onset_of(code: int) -> str:
    return CLASSES[code - 1][0]


def share_of(code: int, mini: float) -> float:
    return mini if CLASSES[code - 1][1] == "Mini" else 1.0


def bin_after(onset: str) -> float:
    """The start of D-206's bin, from the delay's start: 100 ms after the pulse ends."""
    return fk.ONSETS[onset] + fk.PULSE_S + LAG_S


def step(bundle: Bundle, drift: Drift) -> Array:
    """The filter's transition between consecutive 50 ms bins."""
    g = bundle.grid
    return tuned.transition(g, drift(g), np.full(g.shape, bundle.sigma), BIN_S)


def posterior_at(emissions: npt.NDArray[np.floating[Any]], chain: Array, upto: int) -> Array:
    """Each trial's filtered posterior after its first ``upto`` bins, the first conditioned on
    (``finkelstein.posterior_at`` with one transition)."""
    e = np.asarray(emissions[:, :upto], dtype=float)
    weight = np.exp(e - e.max(axis=2, keepdims=True))
    alpha = weight[:, 0] / weight[:, 0].sum(axis=1, keepdims=True)
    for t in range(1, upto):
        joint = (alpha @ chain) * weight[:, t]
        alpha = joint / np.maximum(joint.sum(axis=1, keepdims=True), 1e-300)
    out: Array = alpha
    return out


def starts(post: Array, grid: Array, n: int, drift: Drift, rng: np.random.Generator) -> Array:
    """``n`` draws per trial from its posterior on the grid, (trials, n), held inside the drift's
    range."""
    cdf = np.cumsum(post, axis=1)
    cdf /= cdf[:, -1:]
    u = rng.random((post.shape[0], n))
    idx = np.minimum((cdf[:, None, :] < u[:, :, None]).sum(axis=2), grid.size - 1)
    out: Array = np.clip(grid[idx], drift.lo, drift.hi)
    return out


def run(
    z0: Array,
    drift: Drift,
    sigma: float,
    velocity: Array,
    *,
    pulse_steps: int,
    steps: int,
    rng: np.random.Generator,
    window: tuple[int, int] | None = None,
    pull: Array | None = None,
) -> tuple[Array, Array | None]:
    """Euler at 1 ms from ``z0`` (m,) under each push ``velocity`` (K,) over the first
    ``pulse_steps``, with ``pull`` (K,), a rate toward the drift's ridge, over the same steps
    when given (D-218), the same noise for every input, for ``steps``. The end positions (K, m),
    and their mean over the steps ``window`` when given."""
    k = velocity.size
    z = np.broadcast_to(z0, (k, z0.size)).copy()
    v = velocity[:, None]
    toward = None if pull is None else pull[:, None]
    width = drift.hi - drift.lo
    total = np.zeros_like(z) if window is not None else None
    scale = sigma * np.sqrt(DT_S)
    for j in range(steps):
        kick = rng.standard_normal(z0.size) * scale
        z += drift(z.ravel()).reshape(z.shape) * DT_S + kick
        if j < pulse_steps:
            z += v * DT_S
            if toward is not None:
                z -= toward * (z - drift.boundary) * DT_S
        # reflect at the range's ends, a triangle wave of period twice the range
        z = drift.lo + width - np.abs(np.mod(z - drift.lo, 2 * width) - width)
        if total is not None and window is not None and window[0] <= j < window[1]:
            total += z
    mean = None if total is None or window is None else total / (window[1] - window[0])
    return z, mean


def force_table(bundle: Bundle, drift: Drift, rng: np.random.Generator) -> Array:
    """Each fit-half distractor trial's engine displacement in D-206's bin at every force of
    ``FORCES``, the mean over ``FORCE_DRAWS`` starts of the run with the pulse less the run
    without it, (trials, forces)."""
    out = np.full((bundle.fit_codes.size, FORCES.size), np.nan)
    chain = step(bundle, drift)
    pulse_steps = round(fk.PULSE_S / DT_S)
    lag = round(LAG_S / DT_S)
    width = round(BIN_S / DT_S)
    for code in range(1, len(CLASSES) + 1):
        mine = np.flatnonzero(bundle.fit_codes == code)
        if not mine.size:
            continue
        onset = onset_of(code)
        post = posterior_at(bundle.fit[mine], chain, round(fk.ONSETS[onset] / BIN_S))
        z0 = starts(post, bundle.grid, FORCE_DRAWS, drift, rng)
        velocity = FORCES * fk.gain_at(GAIN_RATIO, onset) * share_of(code, bundle.mini)
        _, mean = run(
            z0.ravel(),
            drift,
            bundle.sigma,
            velocity,
            pulse_steps=pulse_steps,
            steps=pulse_steps + lag + width,
            rng=rng,
            window=(pulse_steps + lag, pulse_steps + lag + width),
        )
        assert mean is not None
        moved = (mean - mean[ZERO]).reshape(FORCES.size, mine.size, FORCE_DRAWS).mean(axis=2)
        out[mine] = moved.T
    return out


def cells(codes: npt.NDArray[np.int8], side: npt.NDArray[np.int8]) -> npt.NDArray[np.int64]:
    """Each trial's cell of D-206's fit, class and instructed side, 0 to 7."""
    out: npt.NDArray[np.int64] = ((codes.astype(np.int64) - 1) * 2 + (side == 1)).astype(np.int64)
    return out


def best_force(
    real: Array, table: Array, cell: npt.NDArray[np.int64], weight: Array | None = None
) -> float:
    """The force whose engine displacement fits the cells' mean real displacement by least
    squares, every cell counted once (D-206), refined by a parabola through the best grid point
    and its neighbours."""
    w = np.ones(real.size) if weight is None else weight
    n = np.bincount(cell, weights=w, minlength=8)
    have = n > 0
    want = np.bincount(cell, weights=w * real, minlength=8)[have] / n[have]
    got = (
        np.stack(
            [
                np.bincount(cell, weights=w * table[:, j], minlength=8)[have]
                for j in range(FORCES.size)
            ]
        )
        / n[have]
    )
    sse = ((got - want) ** 2).sum(axis=1)
    j = int(np.argmin(sse))
    if j in (0, FORCES.size - 1):
        return float(FORCES[j])
    x, y = FORCES[j - 1 : j + 2], sse[j - 1 : j + 2]
    a, b, _ = np.polyfit(x, y, 2)
    if a <= 0:
        return float(FORCES[j])
    return float(np.clip(-b / (2 * a), x[0], x[2]))


def cell_means(
    real: Array, table: Array, cell: npt.NDArray[np.int64], force: float
) -> list[dict[str, Any]]:
    """Each cell's trials, mean real displacement and the engine's at ``force``."""
    out = []
    for c in range(8):
        mine = cell == c
        if not mine.any():
            continue
        eng = np.array([np.interp(force, FORCES, row) for row in table[mine]])
        onset, pulse = CLASSES[c // 2]
        out.append({
            "onset": onset, "pulse": pulse, "side": "right" if c % 2 else "left",
            "trials": int(mine.sum()), "real": float(real[mine].mean()),
            "engine": float(eng.mean()),
        })  # fmt: skip
    return out


def gate_table(bundle: Bundle, drift: Drift, rng: np.random.Generator) -> dict[str, Array]:
    """Each plain lick-left drift trial's predicted chance of a right lick with no pulse, its
    start drawn at each onset's time and the run going on to the go cue plus the latency."""
    chain = step(bundle, drift)
    out = {}
    for onset, at in fk.ONSETS.items():
        if not bundle.plain.shape[0]:
            out[onset] = np.zeros(0)
            continue
        post = posterior_at(bundle.plain, chain, round(at / BIN_S))
        z0 = starts(post, bundle.grid, DRAWS, drift, rng)
        end, _ = run(
            z0.ravel(),
            drift,
            bundle.sigma,
            np.zeros(1),
            pulse_steps=0,
            steps=round((fk.DELAY_S - at + bundle.latency) / DT_S),
            rng=rng,
        )
        out[onset] = (end[0] >= drift.boundary).reshape(-1, DRAWS).mean(axis=1)
    return out


def predict_table(
    bundle: Bundle, drift: Drift, forces: Array, ratio: float, rng: np.random.Generator
) -> Array:
    """Each score-half lick-left distractor trial's predicted chance of a right lick at each of
    ``forces``, under a gain falling to ``ratio`` of its start, (trials, forces). A ratio of 1 is
    the constant gain, neither."""
    out = np.full((bundle.score_codes.size, forces.size), np.nan)
    chain = step(bundle, drift)
    pulse_steps = round(fk.PULSE_S / DT_S)
    for code in range(1, len(CLASSES) + 1):
        mine = np.flatnonzero(bundle.score_codes == code)
        if not mine.size:
            continue
        onset = onset_of(code)
        at = fk.ONSETS[onset]
        post = posterior_at(bundle.score[mine], chain, round(at / BIN_S))
        z0 = starts(post, bundle.grid, DRAWS, drift, rng)
        velocity = forces * fk.gain_at(ratio, onset) * share_of(code, bundle.mini)
        end, _ = run(
            z0.ravel(),
            drift,
            bundle.sigma,
            velocity,
            pulse_steps=pulse_steps,
            steps=round((fk.DELAY_S - at + bundle.latency) / DT_S),
            rng=rng,
        )
        out[mine] = (end >= drift.boundary).reshape(forces.size, mine.size, DRAWS).mean(axis=2).T
    return out


def twin_bundle(
    twin: Twin,
    counts: dict[str, int],
    truth: fp.Truth,
    cfg: ToyConfig,
    *,
    lam: float,
    latency: float,
    mini: float,
) -> Bundle | str:
    """A Finkelstein toy twin as a bundle, simulated and decoded as ``finkelstein_path.build``
    builds it, with its seeds, so that the twin is the path test's, and with what that build
    drops: each trial's instructed side, its decoded positions and its true lick, the side the
    ball is on at the lick. A string names the step that failed."""
    seeds = {tag: ss.seed_of(twin.session, "finkelstein path", tag) for tag in ss.TAGS}
    side, code = fp.layout(twin, counts, seeds["layout"])
    z = fp.balls(
        twin, truth, side=side, code=code, cfg=cfg, latency=latency, seed=seeds["ball"], mini=mini
    )
    lick = fk.sides(truth.landscape, z[:, -1])
    z = z[:, : round(fk.TIMING.go / ss.DT_S) + 1]
    cells_ = ss.knob(ss.draw(cfg, twin.units, seeds["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    quiet = np.zeros(side.size, dtype=np.int8)
    base = ss.counts(cells_, z, left, quiet, fk.TIMING.light())
    dec = ss.decode(
        base, side, lick == side, code > 0, go=fk.TIMING.go, split_seed=seeds["training"],
        emissions=True,
    )  # fmt: skip
    if isinstance(dec, str):
        return dec
    lags = shared.noise(dec.z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    assert dec.loglik is not None and dec.grid is not None
    grid, loglik = fp.ascending(dec.grid, dec.loglik)
    usable = np.ones(side.size, dtype=bool)
    usable[dec.train] = False
    split = fp.halves(side, code, usable, seeds["halves"])
    cols = np.flatnonzero(
        (dec.starts >= fk.SAMPLE_S - 1e-9) & (dec.starts + BIN_S <= dec.go + 1e-9)
    )
    plain_left = (code == 0) & (side == -1)
    drift_left = dec.drift_trials[plain_left[dec.drift_trials]]
    right_ok = lick == side
    kept = int(right_ok[drift_left].sum())
    share = (right_ok & plain_left).sum() / kept if kept else 1.0
    fit_rows = split["fit"][code[split["fit"]] > 0]
    moved = np.full(fit_rows.size, np.nan)
    for onset in fk.ONSETS:
        col = int(np.flatnonzero(np.isclose(dec.starts, fk.SAMPLE_S + bin_after(onset)))[0])
        for sd in (1, -1):
            ref = dec.z[dec.drift_trials[side[dec.drift_trials] == sd], col].mean()
            mine = np.array([onset_of(int(c)) == onset for c in code[fit_rows]]) & (
                side[fit_rows] == sd
            )
            moved[mine] = dec.z[fit_rows[mine], col] - ref
    score_rows = split["score"][(code[split["score"]] > 0) & (side[split["score"]] == -1)]
    return Bundle(
        name=twin.session,
        grid=grid,
        sigma=float(lags["sigma"]),
        mini=mini,
        latency=latency,
        plain=loglik[np.ix_(drift_left, cols)],
        plain_weight=np.where(right_ok[drift_left], share, 1.0),
        plain_right=int((plain_left & (lick == 1)).sum()),
        plain_total=int(plain_left.sum()),
        fit=loglik[np.ix_(fit_rows, cols)],
        fit_codes=code[fit_rows],
        fit_side=side[fit_rows],
        fit_displacement=moved,
        score=loglik[np.ix_(score_rows, cols)],
        score_codes=code[score_rows],
        score_right=(lick[score_rows] == 1).astype(np.int8),
    )


# --- pooling over sessions or twins ------------------------------------------------------------


def _ci(x: Any) -> list[float]:
    lo, hi = np.percentile(np.asarray(x, dtype=float), [2.5, 97.5])
    return [float(lo), float(hi)]


def pool_push(got: list[dict[str, Any]], seed: int) -> dict[str, Any]:
    """F on the pooled fit-half trials of ``got``'s sessions, with its refits on resamples of
    those trials (D-169), and each cell's mean displacement, decoded and the engine's at F."""
    ok = [g for g in got if not g["failure"]]
    real = np.concatenate([np.asarray(g["real"], dtype=float) for g in ok])
    table = np.concatenate([np.asarray(g["table"], dtype=float).reshape(-1, FORCES.size)
                            for g in ok])  # fmt: skip
    cell = cells(np.concatenate([np.asarray(g["codes"], dtype=np.int8) for g in ok]),
                    np.concatenate([np.asarray(g["side"], dtype=np.int8) for g in ok]))  # fmt: skip
    keep = np.isfinite(real) & np.isfinite(table).all(axis=1)
    real, table, cell = real[keep], table[keep], cell[keep]
    force = best_force(real, table, cell)
    rng = np.random.default_rng(seed)
    n = real.size
    boot = [
        best_force(real, table, cell, np.bincount(rng.integers(0, n, n), minlength=n).astype(float))
        for _ in range(RESAMPLES)
    ]
    return {
        "sessions": len(ok), "trials": int(n), "force": force, "interval": _ci(boot),
        "boot": boot, "cells": cell_means(real, table, cell, force),
    }  # fmt: skip


def pool_gate(got: list[dict[str, Any]], seed: int) -> dict[str, Any]:
    """The predicted right-lick share of the plain lick-left trials at each onset's time, its
    interval over resamples of sessions, and whether it holds the observed share."""
    ok = [g for g in got if not g["failure"] and g["weight"]]
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
    observed = sum(g["right"] for g in ok) / sum(g["total"] for g in ok)
    out: dict[str, Any] = {"sessions": len(ok), "observed": observed,
                           "plain_trials": sum(g["total"] for g in ok)}  # fmt: skip
    for onset in ("early", "late"):
        num = np.array([np.dot(g["weight"], g[onset]) for g in ok])
        den = np.array([np.sum(g["weight"]) for g in ok])
        boot = [float(num[d].sum() / den[d].sum()) for d in draws]
        lo, hi = _ci(boot)
        out[onset] = {"predicted": float(num.sum() / den.sum()), "interval": [lo, hi],
                      "holds": bool(lo <= observed <= hi)}  # fmt: skip
    out["holds"] = bool(out["early"]["holds"] and out["late"]["holds"])
    return out


def pool_predict(
    got: list[dict[str, Any]], forces: Array, boot_f: Array, force: float, seed: int
) -> dict[str, Any]:
    """The predicted share by onset and class at ``force``, its interval over joint resamples of
    sessions and of the refitted force ``boot_f``, and the constant-gain engine's share."""
    ok = [g for g in got if not g["failure"] and g["codes"]]
    at = int(np.argmin(np.abs(forces - force)))
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
    groups = dict(zip(GROUPS, ((1, 2), (3, 4), (1,), (2,), (3,), (4,)), strict=True))
    tables = [(np.asarray(g["codes"]), np.asarray(g["gate"], dtype=float),
               np.asarray(g["neither"], dtype=float)) for g in ok]  # fmt: skip

    def share(picks: Any, f: float | None, group: tuple[int, ...]) -> float:
        num = den = 0.0
        for i in picks:
            codes, gate, _ = tables[i]
            mine = np.isin(codes, group)
            if not mine.any():
                continue
            rows = gate[mine]
            p = rows[:, at] if f is None else np.array([np.interp(f, forces, r) for r in rows])
            num, den = num + p.sum(), den + mine.sum()
        return num / den if den else float("nan")

    out: dict[str, Any] = {"sessions": len(ok), "forces": forces.tolist()}
    for name, group in groups.items():
        trials = int(sum(np.isin(c, group).sum() for c, _, _ in tables))
        neither = sum(n[np.isin(c, group)].sum() for c, _, n in tables) / max(trials, 1)
        boot = [share(d, float(boot_f[b]), group) for b, d in enumerate(draws)]
        out[name] = {"trials": trials, "predicted": share(range(len(ok)), None, group),
                     "interval": _ci(boot), "neither": float(neither)}  # fmt: skip
    fall = [share(d, float(boot_f[b]), (1, 2)) - share(d, float(boot_f[b]), (3, 4))
            for b, d in enumerate(draws)]  # fmt: skip
    out["fall"] = {"predicted": out["early"]["predicted"] - out["late"]["predicted"],
                   "interval": _ci(fall)}  # fmt: skip
    return out


# --- D-218: the input channel's two parameters, a signed push and a pull toward the ridge ------

#: The grids the two-parameter form is read on: the signed push per second on a Full pulse at gain
#: 1, and the pull's rate toward the ridge per second at gain 1, held at zero or above.
FORM_PUSHES = np.concatenate([-np.geomspace(8.0, 0.02, 12), [0.0], np.geomspace(0.02, 8.0, 12)])
FORM_PULLS = np.concatenate([[0.0], np.geomspace(0.05, 10.0, 11)])
FORM_DRAWS = 20  # starts per trial, each cell pooling hundreds of trials


def form_table(
    bundle: Bundle,
    drift: Drift,
    rng: np.random.Generator,
    stable: tuple[float, float] | None = None,
) -> Array:
    """Each fit-half distractor trial's engine displacement in D-206's bin at every push and
    pull of the grids, both scaled by the gain and the pulse's share, the mean over
    ``FORM_DRAWS`` starts of the run with the pulse less the run without it, (trials, pushes,
    pulls). With ``stable``, the left and right stable points, each trial starts at its
    instructed side's in place of its posterior (D-220)."""
    shape = (FORM_PUSHES.size, FORM_PULLS.size)
    out = np.full((bundle.fit_codes.size, *shape), np.nan)
    chain = step(bundle, drift)
    pulse_steps = round(fk.PULSE_S / DT_S)
    lag = round(LAG_S / DT_S)
    width = round(BIN_S / DT_S)
    push, pull = (g.ravel() for g in np.meshgrid(FORM_PUSHES, FORM_PULLS, indexing="ij"))
    none = int(np.flatnonzero((push == 0) & (pull == 0))[0])
    for code in range(1, len(CLASSES) + 1):
        mine = np.flatnonzero(bundle.fit_codes == code)
        if not mine.size:
            continue
        onset = onset_of(code)
        if stable is None:
            post = posterior_at(bundle.fit[mine], chain, round(fk.ONSETS[onset] / BIN_S))
            z0 = starts(post, bundle.grid, FORM_DRAWS, drift, rng)
        else:  # each trial at its instructed side's stable point (D-220)
            at = np.where(bundle.fit_side[mine] == 1, stable[1], stable[0])
            z0 = np.repeat(at[:, None], FORM_DRAWS, axis=1)
        scale = fk.gain_at(GAIN_RATIO, onset) * share_of(code, bundle.mini)
        _, mean = run(
            z0.ravel(), drift, bundle.sigma, push * scale, pulse_steps=pulse_steps,
            steps=pulse_steps + lag + width, rng=rng,
            window=(pulse_steps + lag, pulse_steps + lag + width), pull=pull * scale,
        )  # fmt: skip
        assert mean is not None
        moved = (mean - mean[none]).reshape(*shape, mine.size, FORM_DRAWS).mean(axis=3)
        out[mine] = np.moveaxis(moved, 2, 0)
    return out


def form_cells(table: Array, cell: npt.NDArray[np.int64], weight: Array) -> tuple[Array, Array]:
    """Each cell's weighted count and its weighted mean engine displacement on the grids."""
    onehot = np.eye(8)[cell] * weight[:, None]
    n = onehot.sum(axis=0)
    sums = np.einsum("tc,tij->cij", onehot, table)
    return n, sums / np.maximum(n, 1e-12)[:, None, None]


def best_form(
    real: Array, table: Array, cell: npt.NDArray[np.int64], weight: Array | None = None
) -> tuple[float, float]:
    """The push and pull whose engine displacement fits the cells' mean real displacement by
    least squares, every cell counted once (D-206), the engine's cell means interpolated between
    grid points and the pull held at zero or above."""
    from scipy.interpolate import RegularGridInterpolator  # noqa: PLC0415
    from scipy.optimize import minimize  # noqa: PLC0415

    w = np.ones(real.size) if weight is None else weight
    n, got = form_cells(table, cell, w)
    have = n > 0
    want = np.bincount(cell, weights=w * real, minlength=8)[have] / n[have]
    sse = ((got[have] - want[:, None, None]) ** 2).sum(axis=0)
    i, j = np.unravel_index(int(np.argmin(sse)), sse.shape)
    surface = RegularGridInterpolator((FORM_PUSHES, FORM_PULLS), np.moveaxis(got[have], 0, -1))

    def loss(x: Array) -> float:
        p = np.clip(x, [FORM_PUSHES[0], 0.0], [FORM_PUSHES[-1], FORM_PULLS[-1]])
        return float(((surface(p)[0] - want) ** 2).sum())

    res = minimize(loss, np.array([FORM_PUSHES[i], FORM_PULLS[j]]), method="Nelder-Mead",
                   options={"xatol": 1e-5, "fatol": 1e-9, "maxiter": 2000})  # fmt: skip
    x = np.clip(res.x, [FORM_PUSHES[0], 0.0], [FORM_PUSHES[-1], FORM_PULLS[-1]])
    return float(x[0]), float(x[1])


def form_cell_means(
    real: Array, table: Array, cell: npt.NDArray[np.int64], push: float, pull: float
) -> list[dict[str, Any]]:
    """Each cell's trials, mean real displacement and the engine's at ``push`` and ``pull``."""
    from scipy.interpolate import RegularGridInterpolator  # noqa: PLC0415

    n, got = form_cells(table, cell, np.ones(real.size))
    out = []
    for c in range(8):
        if not n[c]:
            continue
        at = RegularGridInterpolator((FORM_PUSHES, FORM_PULLS), got[c])(np.array([push, pull]))
        onset, pulse = CLASSES[c // 2]
        out.append({
            "onset": onset, "pulse": pulse, "side": "right" if c % 2 else "left",
            "trials": int(n[c]), "real": float(real[cell == c].mean()), "engine": float(at[0]),
        })  # fmt: skip
    return out
