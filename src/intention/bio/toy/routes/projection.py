"""Route A, the projection (Stage 1 brief, section 3.1, D-89).

Spike counts are binned at width dt and smoothed along time within each trial by a
Gaussian whose standard deviation is one bin. A training fraction of the undisturbed
correct trials, drawn at random and equal by side, builds the coding direction: per cell,
the mean rate on right trials minus left trials over the late-delay window, normalised to
unit length. Every trial is projected onto it, and the projection is rescaled by the
affine map that puts the training trials' mean over the last 100 ms of the delay at +1 on
right trials and -1 on left trials.

The fit uses that projection, smoothed on both sides. The silenced trials' positions are
read, for the switching prediction, from a one-sided version of the same smoothing: the
same Gaussian weights on the current and earlier bins only, renormalised, with the same
direction and rescaling, so that no bin after the read window enters the read (D-108,
T-T13).

The training trials are never reused for the drift fit. Drift and noise come from the
other undisturbed trials, correct and incorrect: the pairs (z_t, z_t+1 - z_t) inside the
late-delay window, binned by z_t into equal-width bins across the 1st to 99th percentile
of z_t. A bin with too few pairs is dropped. Drift is the mean step over dt and noise the
standard deviation of the step over sqrt(dt). A cubic smoothing spline gives the drift,
weighted by the inverse standard error of each bin's drift, sqrt(n) dt over the step's
standard deviation, with the smoothing factor equal to the number of bins kept. Its
zero crossings are stable points where its slope is negative and ridges where it is
positive, and the landscape is minus its integral.

A-plus, the variant of D-90, adds to those pairs the recovery phase of every silenced
trial: the pairs from the first bin that starts at or after the trial's measured light off
to the go cue. It takes positions only. No outcome of a silenced trial enters the fit, so
the drift estimate cannot change when those outcomes change, which a test checks.

The two rivals are fitted from the same pairs. single_well is a drift -k z through the
origin, by least squares weighted by n over the step variance in each bin. cue_driven is a
single well whose centre the cue sets, drift -k (z - c side), its two parameters fitted by
least squares of each pair's step over dt on its position and its trial's side (D-120).
Both use the noise of all pairs pooled.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import UnivariateSpline
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq

from intention.bio.toy.cells import BASE_BIN_S, coarsen

Array = npt.NDArray[np.float64]


@dataclass(frozen=True)
class Settings:
    """Route A's settings. The first three are candidates for prereg decisions 1 to 3."""

    bin_s: float = 0.05
    train_fraction: float = 0.5
    window_s: float = 0.6
    end_s: float = 0.1  # the end of the delay whose mean the rescaling sets to +-1
    bins: int = 25
    min_pairs: int = 20
    smooth_bins: float = 1.0
    grid: int = 4001  # points for finding the spline's zero crossings


@dataclass(frozen=True)
class Fit:
    """One Route A fit. ``failure`` names the step that failed, or is empty."""

    settings: Settings
    failure: str = ""
    train: npt.NDArray[np.int64] = field(default_factory=lambda: np.zeros(0, np.int64))
    drift_trials: npt.NDArray[np.int64] = field(default_factory=lambda: np.zeros(0, np.int64))
    direction: Array = field(default_factory=lambda: np.zeros(0))
    scale: tuple[float, float] = (np.nan, np.nan)  # z = a * projection + b
    z: Array = field(default_factory=lambda: np.zeros((0, 0)))  # trials x bins
    z_read: Array = field(default_factory=lambda: np.zeros((0, 0)))  # one-sided, D-108
    centres: Array = field(default_factory=lambda: np.zeros(0))
    drift: Array = field(default_factory=lambda: np.zeros(0))
    noise: Array = field(default_factory=lambda: np.zeros(0))
    pairs: npt.NDArray[np.int64] = field(default_factory=lambda: np.zeros(0, np.int64))
    spline: UnivariateSpline | None = None
    lo: float = np.nan
    hi: float = np.nan
    stable: tuple[float, ...] = ()
    ridges: tuple[float, ...] = ()
    wall_bowls: tuple[float, ...] = ()
    single_k: float = np.nan
    pooled_noise: float = np.nan
    side_drift: dict[int, float] = field(default_factory=dict)
    cue_k: float = np.nan  # the cue-driven rival's stiffness and centre, D-120
    cue_c: float = np.nan
    recovery_pairs: int = 0  # A-plus only: pairs from the silenced trials' recovery phases
    noise_lags: dict[str, Any] = field(default_factory=dict)  # the multi-lag estimate, D-110
    spline_weights: Array = field(default_factory=lambda: np.zeros(0))  # 1 / standard error

    @property
    def ok(self) -> bool:
        return not self.failure

    def drift_at(self, z: Array) -> Array:
        """The spline drift, held at its edge values outside [lo, hi]."""
        assert self.spline is not None
        return np.asarray(self.spline(np.clip(z, self.lo, self.hi)), dtype=float)

    def noise_at(self, z: Array) -> Array:
        """Noise interpolated between bin centres, held at the ends."""
        return np.interp(z, self.centres, self.noise)

    def landscape(self, z: Array) -> Array:
        """Minus the integral of the drift from lo, on sorted z inside [lo, hi]."""
        assert self.spline is not None
        return -np.array([self.spline.integral(self.lo, v) for v in z])


def split(
    side: npt.NDArray[np.int8],
    usable: npt.NDArray[np.bool_],
    fraction: float,
    seed: int,
) -> npt.NDArray[np.int64]:
    """Training rows: ``fraction`` of the usable trials of each side, drawn at random."""
    rng = np.random.default_rng(seed)
    rows = []
    for s in (1, -1):
        pool = np.flatnonzero(usable & (side == s))
        rows.append(rng.choice(pool, size=round(fraction * pool.size), replace=False))
    return np.sort(np.concatenate(rows)).astype(np.int64)


def _project(
    rates: Array,
    side: npt.NDArray[np.int8],
    train: npt.NDArray[np.int64],
    window: npt.NDArray[np.bool_],
    end: npt.NDArray[np.bool_],
) -> tuple[Array, Array, tuple[float, float]] | str:
    """The unit coding direction, the rescaled projection and its affine map, or the name
    of the step that failed."""
    late = rates[:, :, window].mean(axis=2)  # cells x trials
    right, left = train[side[train] == 1], train[side[train] == -1]
    direction = late[:, right].mean(axis=1) - late[:, left].mean(axis=1)
    norm = float(np.linalg.norm(direction))
    if not np.isfinite(norm) or norm == 0:
        return "coding direction"
    direction = direction / norm
    projection = np.einsum("c,ctb->tb", direction, rates)
    tail = projection[:, end].mean(axis=1)
    m_right, m_left = float(tail[right].mean()), float(tail[left].mean())
    if m_right == m_left:
        return "rescaling"
    a = 2.0 / (m_right - m_left)
    b = -(m_right + m_left) / (m_right - m_left)
    return direction, a * projection + b, (a, b)


def one_sided(x: Array, sd_bins: float) -> Array:
    """``x`` smoothed along its last axis by the Gaussian of standard deviation ``sd_bins``
    that gaussian_filter1d uses, truncated at four standard deviations, on the current and
    earlier bins only and renormalised, the first bin standing in for the bins before it."""
    radius = int(4.0 * sd_bins + 0.5)
    weights = np.exp(-0.5 * (np.arange(radius + 1) / sd_bins) ** 2)
    weights /= weights.sum()
    n = x.shape[-1]
    padded = np.concatenate([np.repeat(x[..., :1], radius, axis=-1), x], axis=-1)
    out: Array = sum(
        w * padded[..., radius - lag : radius - lag + n] for lag, w in enumerate(weights)
    )
    return out


def spline_edf(fit: Fit, step: float = 1e-6) -> float:
    """The effective degrees of freedom of the store's drift spline (D-116): the trace of the
    map from the binned drifts to the spline's values at the bin centres, by finite
    differences through the same smoothing fit, its knots chosen afresh each time."""
    if fit.spline is None:
        return float("nan")
    c, d, w = fit.centres, fit.drift, fit.spline_weights
    base = fit.spline(c)
    eps = step * max(1.0, float(np.max(np.abs(d))))
    trace = 0.0
    for i in range(c.size):
        moved = d.copy()
        moved[i] += eps
        again = UnivariateSpline(c, moved, w=w, k=3, s=float(c.size))
        trace += float(again(c[i]) - base[i]) / eps
    return trace


def fitting_bins(
    shape: tuple[int, ...],
    drift_trials: npt.NDArray[np.int64],
    window: npt.NDArray[np.bool_],
    starts: Array,
    recovery: Mapping[int, float] | None,
) -> npt.NDArray[np.bool_]:
    """The bins a route fits its dynamics on, within the decision-3 window: the drift trials'
    window, and for A-plus the window from each recovery trial's light off (D-110)."""
    usable = np.zeros(shape, dtype=bool)
    usable[np.ix_(drift_trials, np.flatnonzero(window))] = True
    for row, off in (recovery or {}).items():
        usable[row] = window & (starts >= off - 1e-9)
    return usable


def multi_lag_noise(
    z: Array, usable: npt.NDArray[np.bool_], *, bin_s: float, lags: int = 8
) -> dict[str, Any]:
    """The noise from position changes over several lags (D-110). For each lag k from 1 to
    ``lags`` bins, the variance of z[t + k] - z[t] over every pair whose two bins are
    usable, pooled over trials. A least-squares line through variance against k has slope
    sigma^2 dt under the toy's convention, dz = f dt + sigma dW, and an intercept that
    absorbs the decoder's per-bin error. ``sigma`` is None when the slope is not positive.
    The line is fitted on lags 1 to 8 (D-125, which reverses D-124 for the estimator). The
    bend above lag 4 belongs to the linear decode alone, whose smoothing correlates its error
    across bins, and a fit through lags 1 to 4 cost the tuned decode and the filtered read
    accuracy."""
    variances = []
    for k in range(1, lags + 1):
        both = usable[:, :-k] & usable[:, k:]
        change = (z[:, k:] - z[:, :-k])[both]
        variances.append(float(change.var(ddof=1)) if change.size > 1 else float("nan"))
    slope, intercept = np.polyfit(np.arange(1, lags + 1), variances, 1)
    return {
        "sigma": float(np.sqrt(slope / bin_s)) if slope > 0 else None,
        "slope": float(slope),
        "intercept": float(intercept),
        "variances": variances,
    }


def lag_variances(z: Array, usable: npt.NDArray[np.bool_], lags: int = 8) -> Array:
    """The variance of z[t + k] - z[t] for each lag k from 1 to ``lags`` bins over every pair
    whose two bins are usable, pooled over trials, as ``multi_lag_noise`` reads it."""
    out = []
    for k in range(1, lags + 1):
        both = usable[:, :-k] & usable[:, k:]
        change = (z[:, k:] - z[:, :-k])[both]
        out.append(float(change.var(ddof=1)) if change.size > 1 else float("nan"))
    return np.array(out)


def multi_lag_curvature(
    z: Array,
    usable: npt.NDArray[np.bool_],
    *,
    bin_s: float,
    seed: int,
    lags: int = 8,
    resamples: int = 1000,
) -> dict[str, Any]:
    """Exploratory, D-182: the variance against lag fitted as an intercept, a linear and a
    quadratic term, beside the straight line ``multi_lag_noise`` fits, which it leaves unchanged.
    A spread of ramps from trial to trial adds variance that grows as the square of the lag, so
    it shows as a positive quadratic term and inflates the straight line's slope. The quadratic
    term carries a 95% percentile interval over ``resamples`` resamples of the trials with a
    usable bin, and its share of the fitted variance at the last lag is given."""
    k = np.arange(1, lags + 1, dtype=float)
    v = lag_variances(z, usable, lags)
    quadratic, linear, intercept = np.polyfit(k, v, 2)
    slope, line_intercept = np.polyfit(k, v, 1)
    rows = np.flatnonzero(usable.any(axis=1))
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(resamples):
        pick = rows[rng.integers(0, rows.size, rows.size)]
        draws.append(np.polyfit(k, lag_variances(z[pick], usable[pick], lags), 2)[0])
    lo, hi = np.percentile(draws, [2.5, 97.5])
    last = intercept + linear * lags + quadratic * lags**2
    return {
        "quadratic": float(quadratic),
        "linear": float(linear),
        "intercept": float(intercept),
        "interval": [float(lo), float(hi)],
        "share_at_last_lag": float(quadratic * lags**2 / last) if last > 0 else None,
        "sigma_linear": float(np.sqrt(linear / bin_s)) if linear > 0 else None,
        "sigma_line": float(np.sqrt(slope / bin_s)) if slope > 0 else None,
        "line_slope": float(slope),
        "line_intercept": float(line_intercept),
        "variances": v.tolist(),
        "trials": int(rows.size),
    }


def _binned(now: Array, step: Array, st: Settings) -> tuple[Array, Array, Array, Array]:
    """Bin centres, drift, noise and pair counts of the bins with enough pairs."""
    lo_q, hi_q = np.percentile(now, [1, 99])
    edges = np.linspace(lo_q, hi_q, st.bins + 1)
    which = np.clip(np.digitize(now, edges) - 1, 0, st.bins - 1)
    inside = (now >= lo_q) & (now <= hi_q)
    rows = []
    for k in range(st.bins):
        mine = inside & (which == k)
        if mine.sum() >= st.min_pairs:
            rows.append(
                (
                    (edges[k] + edges[k + 1]) / 2,
                    float(step[mine].mean()) / st.bin_s,
                    float(step[mine].std(ddof=1)) / np.sqrt(st.bin_s),
                    int(mine.sum()),
                )
            )
    if not rows:
        return np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0)
    c, d, n, p = (np.asarray(v, dtype=float) for v in zip(*rows, strict=True))
    return c, d, n, p


def _recovery_pairs(
    z: Array,
    side: npt.NDArray[np.int8],
    recovery: Mapping[int, float],
    *,
    starts: Array,
    bin_s: float,
    go: float,
) -> tuple[Array, Array, npt.NDArray[np.int8]]:
    """(position, step, side) pairs of the silenced trials from the first bin that starts at
    or after each trial's light off to the last bin before the go cue."""
    now, step, owner = [], [], []
    inside = starts + bin_s <= go + 1e-9
    for row, off in sorted(recovery.items()):
        cols = np.flatnonzero(inside & (starts >= off - 1e-9))
        if cols.size < 2:  # a pair needs two bins
            continue
        now.append(z[row, cols[:-1]])
        step.append(z[row, cols[1:]] - z[row, cols[:-1]])
        owner.append(np.full(cols.size - 1, side[row], dtype=np.int8))
    if not now:
        return np.zeros(0), np.zeros(0), np.zeros(0, dtype=np.int8)
    return np.concatenate(now), np.concatenate(step), np.concatenate(owner)


def fit(
    counts: npt.NDArray[np.int32],
    side: npt.NDArray[np.int8],
    correct: npt.NDArray[np.bool_],
    silenced: npt.NDArray[np.bool_],
    *,
    sample_s: float,
    delay_s: float,
    settings: Settings,
    split_seed: int,
    recovery: Mapping[int, float] | None = None,
) -> Fit:
    """Fit Route A to base-bin counts of shape (cells, trials, bins), with each trial's
    side (+1 right, -1 left), whether it was correct and whether it was silenced.
    ``recovery`` maps silenced trial rows to their measured light off in seconds from
    sample onset, and turns the fit into A-plus."""
    st = settings
    per_bin = st.bin_s / BASE_BIN_S
    if abs(per_bin - round(per_bin)) > 1e-9:
        # coarsen sums whole base bins, so any other width would be silently rounded
        raise ValueError(f"bin_s {st.bin_s} is not a whole number of {BASE_BIN_S} s base bins")
    raw = coarsen(counts, round(per_bin)) / st.bin_s
    rates = gaussian_filter1d(raw.astype(float), st.smooth_bins, axis=2, mode="nearest")
    starts = np.arange(rates.shape[2]) * st.bin_s
    go = sample_s + delay_s
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)

    train = split(side, ~silenced & correct, st.train_fraction, split_seed)
    drift_trials = np.setdiff1d(np.flatnonzero(~silenced), train)
    projected = _project(rates, side, train, window, end)
    if isinstance(projected, str):
        return Fit(st, failure=projected, train=train, drift_trials=drift_trials)
    direction, z, scale = projected
    a, b = scale
    z_read = a * one_sided(np.einsum("c,ctb->tb", direction, raw), st.smooth_bins) + b
    return fit_on_positions(
        z, side, settings=st, train=train, drift_trials=drift_trials, window=window,
        starts=starts, go=go, recovery=recovery, direction=direction, scale=scale,
        z_read=z_read,
    )  # fmt: skip


def fit_on_positions(
    z: Array,
    side: npt.NDArray[np.int8],
    *,
    settings: Settings,
    train: npt.NDArray[np.int64],
    drift_trials: npt.NDArray[np.int64],
    window: npt.NDArray[np.bool_],
    starts: Array,
    go: float,
    recovery: Mapping[int, float] | None = None,
    direction: Array | None = None,
    scale: tuple[float, float] = (np.nan, np.nan),
    z_read: Array | None = None,
    noise_estimator: str = "one_bin",
) -> Fit:
    """The drift, noise, spline, crossings and rivals of Route A, or A-plus with
    ``recovery``, fitted on given positions, shape (trials, bins). Route A's own fit calls
    this on its rescaled projection, and the error budget calls it on other positions
    (T-T11). ``z_read`` holds the positions the silenced trials are read from, the given
    positions when it is None (D-108). With ``noise_estimator`` "multi_lag" the noise of every
    model is the multi-lag sigma over the fitting bins, constant in position, and the binned
    one-bin noise only weights the spline (D-110). The fit fails when that sigma has no
    positive slope."""
    st = settings
    direction = np.zeros(0) if direction is None else direction
    cols = np.flatnonzero(window)
    now = z[np.ix_(drift_trials, cols[:-1])].ravel()
    step = (z[np.ix_(drift_trials, cols[1:])] - z[np.ix_(drift_trials, cols[:-1])]).ravel()
    owner = np.repeat(side[drift_trials], cols.size - 1)
    recovery_pairs = 0
    if recovery:
        extra = _recovery_pairs(z, side, recovery, starts=starts, bin_s=st.bin_s, go=go)
        recovery_pairs = int(extra[0].size)
        now, step, owner = (
            np.concatenate([a, b]) for a, b in zip((now, step, owner), extra, strict=True)
        )
    if now.size < st.min_pairs:
        return Fit(st, failure="too few pairs", train=train, drift_trials=drift_trials)
    c, d, n, p = _binned(now, step, st)
    common = {
        "train": train,
        "drift_trials": drift_trials,
        "direction": direction,
        "scale": scale,
        "z": z,
        "z_read": z if z_read is None else z_read,
        "pooled_noise": float(step.std(ddof=1)) / np.sqrt(st.bin_s),
        "side_drift": {s: float(step[owner == s].mean()) / st.bin_s for s in (1, -1)},
        **_cue_well(now, step / st.bin_s, owner),
        "centres": c,
        "drift": d,
        "noise": n,
        "pairs": p.astype(np.int64),
        "recovery_pairs": recovery_pairs,
    }
    if c.size < 4 or np.any(n <= 0):  # a cubic spline needs four points
        return Fit(st, failure="too few bins", **common)
    standard_error = n * np.sqrt(st.bin_s) / np.sqrt(p) / st.bin_s
    if noise_estimator == "multi_lag":
        usable = fitting_bins(z.shape, drift_trials, window, starts, recovery)
        lags = multi_lag_noise(z, usable, bin_s=st.bin_s)
        sigma = lags["sigma"]
        lags["ratio"] = lags["intercept"] / lags["slope"] if lags["slope"] > 0 else None
        common["noise_lags"] = lags
        if sigma is None:
            return Fit(st, failure="noise", **common)
        common["noise"] = np.full(n.shape, sigma)
        common["pooled_noise"] = sigma
    elif noise_estimator != "one_bin":
        raise ValueError(f"unknown noise estimator {noise_estimator!r}")
    spline = UnivariateSpline(c, d, w=1.0 / standard_error, k=3, s=float(c.size))
    lo, hi = float(c[0]), float(c[-1])
    stable, ridges = _crossings(spline, lo, hi, st.grid)
    weights = 1.0 / standard_error**2
    edge = spline(np.array([lo, hi]))
    walls = tuple(w for w, v in ((lo, edge[0]), (hi, edge[1])) if (v < 0 if w == lo else v > 0))
    return Fit(
        st,
        spline=spline,
        spline_weights=1.0 / standard_error,
        lo=lo,
        hi=hi,
        stable=stable,
        ridges=ridges,
        wall_bowls=walls,
        single_k=-float(np.sum(weights * c * d) / np.sum(weights * c**2)),
        **common,
    )


def _cue_well(now: Array, velocity: Array, side: npt.NDArray[np.int8]) -> dict[str, float]:
    """The cue-driven rival's k and c, from the least-squares fit velocity = -k z + k c side."""
    design = np.column_stack([now, side.astype(float)])
    (a, b), *_ = np.linalg.lstsq(design, velocity, rcond=None)
    k = -float(a)
    return {"cue_k": k, "cue_c": float(b) / k if k != 0 else float("nan")}


def _crossings(
    spline: UnivariateSpline, lo: float, hi: float, points: int
) -> tuple[tuple[float, ...], tuple[float, ...]]:
    z = np.linspace(lo, hi, points)
    d = spline(z)
    stable: list[float] = []
    ridges: list[float] = []
    for i in np.flatnonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0):
        root = float(brentq(lambda x: float(spline(x)), z[i], z[i + 1]))
        (stable if d[i] > 0 else ridges).append(root)
    return tuple(stable), tuple(ridges)
