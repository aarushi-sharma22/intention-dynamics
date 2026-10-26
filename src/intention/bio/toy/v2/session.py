"""One toy twin's session, from the ball to the decoded positions (#145).

The ball moves as in the v1 toy, dz = [-U'(z, t) + c(t) + p(t)] dt + sigma dW, by Euler steps of
1 ms with reflecting walls at -1.5 and +1.5, from sample onset to the go cue. Sigma is the twin's
own Chen sigma. A twin's undisturbed trials and its silenced trials of each site are split equal
by side.

The light acts in one of two variants, on the same trials and the same noise:

- A, push and suppression. The ball is pushed, p(t) = r(t) (-g z + f), where r(t) is the light's
  profile as rule C6 reads it, one at full power and falling linearly to zero over the ramp, and
  the pull g toward zero and the constant force f, positive toward the right lick, are set per
  site (``Push``). The recorded cells on the silenced side or sides are suppressed.
- B, suppression only. The cells are suppressed and the ball never moves.

Suppression scales each such cell's rate by 1 - 0.9 r(t) (#145). The cells are v1's, drawn with
the twin's units recording, every cell recording every trial, each labelled with a hemisphere in
the twin's split. The R knob lam scales every baseline rate by lam when lam is above one and every
tuning depth by lam when it is below, so that one number moves the cells' information both ways.
Each cell's undisturbed trials draw their spikes from one stream and its silenced trials from
another, so A and B, and the knob's calibration, see the same undisturbed spikes.

The decode is the nuisance table's (``intention.bio.fit.reading``): Route A's projection built on
half of the undisturbed correct trials drawn equal by side, the tuned decode's maximum-likelihood
positions at 50 ms, rescaled so that the training trials' mean over the last 100 ms of the delay
is +1 on right trials and -1 on left. R and sigma come from the multi-lag line through lags 1 to 8
on the other undisturbed trials' bins in the last 600 ms of the delay, and the pull after blur
from the same bins (``reading.blur_subtracted``).
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.ndimage import gaussian_filter1d

from intention.bio.toy import cells as toy_cells
from intention.bio.toy import score
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.routes import projection, shared, tuned
from intention.bio.toy.simulate import Light
from intention.bio.toy.v2.twins import SITES, Twin

Array = npt.NDArray[np.float64]
#: Route A's settings at decisions 1 to 3's values, as the real fit takes them.
SETTINGS = projection.Settings()
#: Site codes on the trials: 0 undisturbed, then left, right and both.
SITE_CODES = {"left": 1, "right": 2, "both": 3}
SUPPRESSION = 0.9
DT_S = 0.001
BOUND = 1.5


def seed_of(*parts: object) -> int:
    """A seed from the first 8 bytes of the SHA-256 of the parts joined by slashes."""
    digest = hashlib.sha256("/".join(["toy_v2", *map(str, parts)]).encode()).digest()
    return int.from_bytes(digest[:8], "big") % 2**63


@dataclass(frozen=True)
class Timing:
    """A trial's epochs and its light, in seconds. The light's onset is from the delay's start."""

    sample_s: float
    delay_s: float
    onset_s: float
    full_s: float
    ramp_s: float

    @property
    def go(self) -> float:
        return self.sample_s + self.delay_s

    def light(self) -> Light:
        onset = self.sample_s + self.onset_s
        return Light(onset, onset + self.full_s, onset + self.full_s + self.ramp_s)


def chen_timing(twin: Twin) -> Timing:
    return Timing(twin.sample_s, twin.delay_s, twin.onset_s, twin.full_s, twin.ramp_s)


#: Inagaki's trial and light: the 1.15 s sample epoch and 2 s delay of the analysis set, and the
#: light from the delay's start, 0.6 s at full power and a 0.4 s ramp (D-38). They are restated
#: here, as are the two helpers below, since the toy imports no real-data module.
INAGAKI = Timing(1.15, 2.0, 0.0, 0.6, 0.4)


@dataclass(frozen=True)
class Push:
    """The light's force on the ball under variant A, by site: the pull ``collapse`` toward zero
    and the constant force ``force``, positive toward the right lick."""

    collapse: dict[str, float] = field(default_factory=lambda: {s: 0.0 for s in SITES})
    force: dict[str, float] = field(default_factory=lambda: {s: 0.0 for s in SITES})

    def per_trial(self, site: npt.NDArray[np.int8]) -> tuple[Array, Array]:
        g, f = np.zeros(site.size), np.zeros(site.size)
        for name, code in SITE_CODES.items():
            g[site == code] = self.collapse[name]
            f[site == code] = self.force[name]
        return g, f


def layout(twin: Twin, seed: int, sites: dict[str, int] | None = None) -> tuple[Any, Any]:
    """(side, site) of the twin's trials: its undisturbed trials, then each site's silenced
    trials, each group split equal by side, the odd trial going to a side drawn at random."""
    rng = np.random.default_rng(seed)
    counts = {"none": twin.undisturbed, **(twin.silenced if sites is None else sites)}
    side, site = [], []
    for name, n in counts.items():
        right = n // 2 + (int(rng.integers(2)) if n % 2 else 0)
        side += [1] * right + [-1] * (n - right)
        site += [SITE_CODES.get(name, 0)] * n
    return np.array(side, dtype=np.int8), np.array(site, dtype=np.int8)


def ball(
    landscape: Landscape,
    timing: Timing,
    side: npt.NDArray[np.int8],
    site: npt.NDArray[np.int8],
    sigma: float,
    *,
    push: Push | None,
    seed: int,
    config: ToyConfig,
    start: npt.ArrayLike | None = None,
    edges: tuple[float, float] | None = None,
) -> npt.NDArray[np.float32]:
    """The ball's trajectories, shape (trials, steps + 1), under variant A with ``push`` or
    variant B with None. The noise is drawn the same way for both, and each trial's draws do not
    depend on how many trials follow it, so the undisturbed trials, which come first, are the
    same whatever silenced trials the session holds. ``start`` gives each trial's first position
    in place of the drawn one, and ``edges`` the reflecting ends in place of the bound, as the
    exploratory cross-lab prediction needs them (#184)."""
    trials = side.size
    steps = round(timing.go / DT_S)
    t: Array = np.arange(steps + 1, dtype=float) * DT_S
    r = timing.light().profile(t)
    g, f = (np.zeros(trials), np.zeros(trials)) if push is None else push.per_trial(site)
    lit = site > 0
    g, f = np.where(lit, g, 0.0), np.where(lit, f, 0.0)
    if start is None:
        now = np.random.default_rng([seed, 0]).normal(0.0, config.trial.z0_sd, trials)
    else:
        now = np.array(start, dtype=float).reshape(trials)
    lo, hi = (-BOUND, BOUND) if edges is None else edges
    noise = np.random.default_rng([seed, 1]).standard_normal((trials, steps))
    kicks = noise.T * sigma * np.sqrt(DT_S)
    c0 = config.trial.cue_c0 * side
    z = np.empty((trials, steps + 1), dtype=np.float32)
    z[:, 0] = now
    for k in range(steps):
        cue = c0 if (t[k] < timing.sample_s or landscape.keeps_cue) else 0.0
        p = r[k] * (f - g * now)
        now = now + (landscape.drift(now, t[k], side) + cue + p) * DT_S + kicks[k]
        now = np.where(now > hi, 2 * hi - now, now)
        now = np.where(now < lo, 2 * lo - now, now)
        z[:, k + 1] = now
    return z


def draw(config: ToyConfig, units: int, seed: int) -> toy_cells.Cells:
    """The twin's cells, v1's draw at its units recording."""
    cells_cfg = config.cells.model_copy(update={"per_session": units})
    return toy_cells.draw_cells(config.model_copy(update={"cells": cells_cfg}), seed=seed)


def knob(cells: toy_cells.Cells, lam: float) -> toy_cells.Cells:
    """The cells with the R knob applied: baselines times lam above one, depths times lam
    below one."""
    return replace(
        cells, baseline_hz=cells.baseline_hz * max(lam, 1.0), depth=cells.depth * min(lam, 1.0)
    )


def hemispheres(units: int, left_share: float) -> npt.NDArray[np.bool_]:
    """True for a cell in the left hemisphere. The draw already orders the cells at random."""
    out = np.zeros(units, dtype=bool)
    out[: round(units * left_share)] = True
    return out


def counts(
    cells: toy_cells.Cells,
    z: npt.ArrayLike,
    left: npt.NDArray[np.bool_],
    site: npt.NDArray[np.int8],
    light: Light,
    *,
    rows: npt.NDArray[np.int64] | None = None,
) -> npt.NDArray[np.int32]:
    """Spike counts in 10 ms base bins, shape (cells, trials, bins), of the trials ``rows`` (all
    when None). A silenced trial's cells on its silenced side or sides fire at 1 - 0.9 r(t) of
    their rate. Undisturbed and silenced trials draw from separate streams per cell."""
    traj = np.asarray(z, dtype=float)
    rows = np.arange(traj.shape[0]) if rows is None else np.asarray(rows)
    traj, site = traj[rows, :-1], site[rows]
    trials, steps = traj.shape
    per_bin = round(toy_cells.BASE_BIN_S / DT_S)
    profile = 1.0 - SUPPRESSION * light.profile(np.arange(steps, dtype=float) * DT_S)
    quiet = site == 0
    out = np.empty((len(cells), trials, steps // per_bin), dtype=np.int32)
    for c in range(len(cells)):
        rate = cells.rates(traj, [c])[0]
        hit = (site == SITE_CODES["both"]) | (site == SITE_CODES["left" if left[c] else "right"])
        rate[hit] *= profile
        mean = rate.reshape(trials, -1, per_bin).sum(axis=2) * DT_S
        for stream, mine in ((1, quiet), (2, ~quiet)):
            if mine.any():
                out[c, mine] = np.random.default_rng([cells.seed, c, stream]).poisson(mean[mine])
    return out


@dataclass(frozen=True)
class Decoded:
    """The rescaled maximum-likelihood decode of one session and its bins."""

    z: Array  # trials x bins
    train: npt.NDArray[np.int64]
    drift_trials: npt.NDArray[np.int64]  # the undisturbed trials not used for training
    starts: Array
    window: npt.NDArray[np.bool_]
    end: npt.NDArray[np.bool_]
    go: float
    scale: tuple[float, float]
    grid: Array | None = None  # the decode's grid in rescaled units, with ``emissions``
    loglik: npt.NDArray[np.float32] | None = None  # trials x bins x grid points
    kept: npt.NDArray[np.bool_] | None = None  # the cells that build the coordinate, by rule
    tuning: tuned.Tuning | None = None  # the tuning curves on the grid, with ``emissions``


def _rescale(
    x: Array,
    tail_cols: npt.NDArray[np.bool_],
    side: npt.NDArray[np.int8],
    train: npt.NDArray[np.int64],
) -> tuple[Array, tuple[float, float]]:
    """The real fit's rescaling (``intention.bio.fit.session._rescale``): the training trials'
    mean over the last 100 ms is +1 on right trials and -1 on left."""
    tail = x[:, tail_cols].mean(axis=1)
    m_right = float(tail[train[side[train] == 1]].mean())
    m_left = float(tail[train[side[train] == -1]].mean())
    return (2.0 * x - (m_right + m_left)) / (m_right - m_left), (m_right, m_left)


def blur_subtracted(
    now: Array, step: Array, reading: float, bin_s: float
) -> tuple[float, float, float]:
    """The nuisance table's pull after blur (``intention.bio.fit.reading.blur_subtracted``):
    Var(z), the pull k from the least-squares slope with an intercept of each step over dt on its
    start position, and k_blur = R / (Var(z) dt)."""
    var_z = float(np.var(now, ddof=1))
    k = -float(np.cov(now, step)[0, 1]) / (var_z * bin_s)
    return var_z, k, reading / (var_z * bin_s)


def reversal(rate: Array) -> tuple[Array, Array]:
    """Each tuning curve's direction along the grid, the sign of its last value less its first,
    and its largest reversal against that direction as a share of its range, rows of ``rate``
    being cells. A curve with no range has no reversal."""
    direction = np.sign(rate[:, -1] - rate[:, 0])
    rising = rate * np.where(direction < 0, -1.0, 1.0)[:, None]
    drawdown = (np.maximum.accumulate(rising, axis=1) - rising).max(axis=1)
    span = rate.max(axis=1) - rate.min(axis=1)
    share: Array = np.divide(drawdown, span, out=np.zeros_like(span), where=span > 0)
    return direction, share


def monotone_cells(
    curves: tuned.Tuning, weights: Array, threshold: float
) -> tuple[npt.NDArray[np.bool_], Array, Array]:
    """The monotone rule (#145, the ruling on the fold): a cell builds the coordinate when its
    tuning along the projection reverses by no more than ``threshold`` of its range and its
    coding-direction weight has the sign of its direction. A sign-matched sum of monotone
    functions is monotone, so the coordinate those cells build cannot fold. Written for the
    ruling on the fold and not adopted, since the monotone toy failed as the first did (D-147)."""
    direction, share = reversal(curves.rate)
    keep = (share <= threshold) & (direction * weights > 0)
    return keep, direction, share


def decode(
    base: npt.NDArray[np.int32],
    side: npt.NDArray[np.int8],
    correct: npt.NDArray[np.bool_],
    silenced: npt.NDArray[np.bool_],
    *,
    go: float,
    split_seed: int,
    emissions: bool = False,
    threshold: float | None = None,
) -> Decoded | str:
    """The nuisance table's decode of base-bin counts, or the name of the step that failed. With
    ``emissions`` it keeps each bin's Poisson log-likelihood on the decode's grid and the grid in
    rescaled units, which the grid filter of D-144 reads."""
    st = SETTINGS
    binned = toy_cells.coarsen(base, round(st.bin_s / toy_cells.BASE_BIN_S))
    rates = gaussian_filter1d(binned.astype(float) / st.bin_s, st.smooth_bins, axis=2,
                              mode="nearest")  # fmt: skip
    starts: Array = np.arange(binned.shape[2], dtype=float) * st.bin_s
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    train = projection.split(side, ~silenced & correct, st.train_fraction, split_seed)
    drift_trials = np.setdiff1d(np.flatnonzero(~silenced), train)
    projected = projection._project(rates, side, train, window, end)
    if isinstance(projected, str):
        return projected
    weights, z_proj, _ = projected
    cols = np.flatnonzero(starts + st.bin_s <= go + 1e-9)
    curves = tuned.tuning_curves(binned, z_proj, train, cols, bin_s=st.bin_s)
    kept: npt.NDArray[np.bool_] | None = None
    if threshold is not None:
        kept, _, _ = monotone_cells(curves, weights, threshold)
        if not kept.any():
            return "no monotone cell"
        rebuilt = projection._project(rates[kept], side, train, window, end)
        if isinstance(rebuilt, str):
            return rebuilt
        _, z_proj, _ = rebuilt
        curves = tuned.tuning_curves(binned, z_proj, train, cols, bin_s=st.bin_s)
    loglik = tuned.log_likelihoods(curves, binned, st.bin_s)
    ml = tuned.ml_decode(curves, loglik)
    z, scale = _rescale(ml, end, side, train)
    if not np.all(np.isfinite(z)):
        return "rescaling"
    if not emissions:
        return Decoded(z, train, drift_trials, starts, window, end, go, scale, kept=kept)
    m_right, m_left = scale
    grid = (2.0 * curves.grid - (m_right + m_left)) / (m_right - m_left)
    return Decoded(z, train, drift_trials, starts, window, end, go, scale, grid,
                   loglik.astype(np.float32), kept, curves)  # fmt: skip


def reading(dec: Decoded) -> dict[str, Any]:
    """R, sigma, the multi-lag line and the pull after blur on the drift trials' bins in the
    last 600 ms of the delay, as the nuisance table reads them."""
    st = SETTINGS
    usable = projection.fitting_bins(dec.z.shape, dec.drift_trials, dec.window, dec.starts, None)
    lags = projection.multi_lag_noise(dec.z, usable, bin_s=st.bin_s)
    error = lags["intercept"] / 2
    cols = np.flatnonzero(dec.window)
    now = dec.z[np.ix_(dec.drift_trials, cols[:-1])].ravel()
    step = dec.z[np.ix_(dec.drift_trials, cols[1:])] - dec.z[np.ix_(dec.drift_trials, cols[:-1])]
    var_z, k, k_blur = blur_subtracted(now, step.ravel(), error, st.bin_s)
    return {
        "R": error,
        "sigma": lags["sigma"],
        "slope": lags["slope"],
        "intercept": lags["intercept"],
        "var_z": var_z,
        "k": k,
        "k_blur": k_blur,
        "k_net": k - k_blur,
        "still_ball": (lags["sigma"] ** 2 / (2 * var_z)) if lags["sigma"] is not None else None,
    }


def calibrate(
    measure: Callable[[float], float | None],
    target: float,
    *,
    low: float = 0.08,
    high: float = 8.0,
    tolerance: float = 0.1,
    steps: int = 10,
) -> tuple[float, float | None, list[tuple[float, float | None]]]:
    """The knob whose measured R comes nearest ``target``, by bisection on log lam, R falling as
    lam rises, stopping within ``tolerance`` of the target as a share of it. Returns lam, its R
    and every (lam, R) tried."""
    tried: list[tuple[float, float | None]] = []
    lo, hi = np.log(low), np.log(high)
    guess = 0.0
    for _ in range(steps):
        lam = float(np.exp(guess))
        got = measure(lam)
        tried.append((lam, got))
        if got is not None and abs(got - target) <= tolerance * target:
            break
        if got is None or got > target:
            lo = guess  # too blurry, or failed: more information
        else:
            hi = guess
        guess = (lo + hi) / 2
    good = [(lam, got) for lam, got in tried if got is not None]
    if not good:
        return tried[-1][0], None, tried
    lam, got = min(good, key=lambda x: abs(np.log(x[1] / target)) if x[1] > 0 else np.inf)
    return lam, got, tried


@dataclass
class Built:
    """One twin's session under one landscape, both variants."""

    twin: str
    landscape: str
    timing: Timing
    side: npt.NDArray[np.int8]
    site: npt.NDArray[np.int8]
    lam: float
    tried: list[tuple[float, float | None]]
    seeds: dict[str, int]
    z_true: dict[str, Array]  # by variant, the ball binned like the decode
    lick: dict[str, npt.NDArray[np.int8]]  # by variant, the side the ball ends on
    decoded: dict[str, Decoded | str]
    reading: dict[str, Any]  # of the undisturbed trials, the same under both variants
    halves: dict[str, npt.NDArray[np.int64]]  # silenced rows, fit and score
    extra: dict[str, Any] = field(default_factory=dict)


def halves(
    side: npt.NDArray[np.int8], site: npt.NDArray[np.int8], seed: int
) -> dict[str, npt.NDArray[np.int64]]:
    """The silenced trials split into a fit half and a score half within each site and side, the
    fit half taking the smaller part of an odd count, as v1's split does by side (D-91)."""
    rng = np.random.default_rng(seed)
    fit_rows: list[int] = []
    score_rows: list[int] = []
    for code in SITE_CODES.values():
        for s in (1, -1):
            rows = rng.permutation(np.flatnonzero((site == code) & (side == s)))
            fit_rows += rows[: rows.size // 2].tolist()
            score_rows += rows[rows.size // 2 :].tolist()
    return {"fit": np.sort(np.array(fit_rows, dtype=np.int64)),
            "score": np.sort(np.array(score_rows, dtype=np.int64))}  # fmt: skip


TAGS = ("layout", "ball", "cells", "training", "halves")


def undisturbed(
    twin: Twin, landscape: Landscape, config: ToyConfig, timing: Timing | None = None
) -> tuple[Callable[[float], dict[str, Any] | None], dict[str, Any]]:
    """A reader of the twin's undisturbed trials at a given knob, which decodes them alone and
    returns their reading with the training count and the share correct, and what the reader
    shares with ``build``. The silenced trials do not change these trials' decode, since the
    direction, the tuning curves and the rescaling come from training trials only."""
    timing = chen_timing(twin) if timing is None else timing
    seeds = {tag: seed_of(twin.session, tag) for tag in TAGS}
    side, site = layout(twin, seeds["layout"], {})
    z = ball(landscape, timing, side, site, twin.sigma, push=None, seed=seeds["ball"],
             config=config)  # fmt: skip
    cells = draw(config, twin.units, seeds["cells"])
    left = hemispheres(twin.units, twin.left_share)
    correct = np.where(z[:, -1] >= 0, 1, -1) == side

    def read(value: float) -> dict[str, Any] | None:
        base = counts(knob(cells, value), z, left, site, timing.light())
        dec = decode(base, side, correct, np.zeros(side.size, dtype=bool), go=timing.go,
                     split_seed=seeds["training"])  # fmt: skip
        if isinstance(dec, str):
            return None
        out = reading(dec)
        if not (np.isfinite(out["R"]) and out["R"] > 0):
            return None
        return out | {"training": int(dec.train.size), "correct": float(correct.mean())}

    return read, {"seeds": seeds}


def knob_for(
    twin: Twin, landscape: Landscape, config: ToyConfig, timing: Timing | None = None
) -> dict[str, Any]:
    """The knob that brings the twin's undisturbed R nearest its Chen R, with every value
    tried and the reading at the chosen knob."""
    read, _ = undisturbed(twin, landscape, config, timing)
    readings: dict[float, dict[str, Any] | None] = {}

    def measure(value: float) -> float | None:
        readings[value] = read(value)
        got = readings[value]
        return None if got is None else float(got["R"])

    lam, reached, tried = calibrate(measure, twin.R)
    return {"lam": lam, "R": reached, "tried": tried, "reading": readings.get(lam)}


def build(
    twin: Twin,
    landscape: Landscape,
    config: ToyConfig,
    push: Push,
    *,
    lam: float,
    timing: Timing | None = None,
    sites: dict[str, int] | None = None,
    variants: tuple[str, ...] = ("A", "B"),
    emissions: bool = False,
    threshold: float | None = None,
) -> Built:
    """The twin's session on ``landscape`` under each variant at knob ``lam``. ``timing`` and
    ``sites`` replace Chen's light and the twin's silenced trials, as the recovery check does
    with Inagaki's."""
    timing = chen_timing(twin) if timing is None else timing
    seeds = {tag: seed_of(twin.session, tag) for tag in TAGS}
    side, site = layout(twin, seeds["layout"], sites)
    light = timing.light()
    z = {
        v: ball(landscape, timing, side, site, twin.sigma, push=push if v == "A" else None,
                seed=seeds["ball"], config=config)
        for v in variants
    }  # fmt: skip
    cells = draw(config, twin.units, seeds["cells"])
    left = hemispheres(twin.units, twin.left_share)
    lick = {v: np.where(z[v][:, -1] >= 0, 1, -1).astype(np.int8) for v in variants}
    correct = lick[variants[0]] == side  # the undisturbed outcomes, the same in both variants
    tried: list[tuple[float, float | None]] = []
    tuned_cells = knob(cells, lam)
    decoded: dict[str, Decoded | str] = {}
    for v in variants:
        base = counts(tuned_cells, z[v], left, site, light)
        decoded[v] = decode(base, side, correct, site > 0, go=timing.go,
                            split_seed=seeds["training"], emissions=emissions,
                            threshold=threshold)  # fmt: skip
    ok = [d for d in decoded.values() if not isinstance(d, str)]
    return Built(
        twin=twin.session,
        landscape=landscape.name,
        timing=timing,
        side=side,
        site=site,
        lam=float(lam),
        tried=tried,
        seeds=seeds,
        z_true={v: score.binned_truth(z[v], SETTINGS.bin_s, DT_S) for v in variants},
        lick=lick,
        decoded=decoded,
        reading=reading(ok[0]) if ok else {},
        halves=halves(side, site, seeds["halves"]),
    )


def paths(b: Built, variant: str, true: bool = False) -> shared.Paths | str:
    """The shared fit's view of one variant of a built session, on its decode or, with
    ``true``, on the ball binned like it, with sigma and R from the multi-lag line on the
    undisturbed drift trials of those positions. A string names what failed."""
    dec = b.decoded[variant]
    if isinstance(dec, str):
        return dec
    z = b.z_true[variant] if true else dec.z
    lags = shared.noise(z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    return shared.Paths(
        name=b.twin, z=z, side=b.side, drift_trials=dec.drift_trials, fit_rows=b.halves["fit"],
        score_rows=b.halves["score"], off=b.timing.light().off_s, starts=dec.starts,
        window=dec.window, go=dec.go, sigma=float(lags["sigma"]), R=float(lags["intercept"]) / 2,
    )  # fmt: skip
