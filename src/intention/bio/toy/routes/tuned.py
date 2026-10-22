"""The tuned decode, A-plus's second position decoder (D-107, T-T12).

Route A's linear projection is the initial estimate. Per cell, the tuning curve is the mean
rate in a bin against the bin's projected position, over every bin of the training trials
from sample onset to the go cue, smoothed in position by a Gaussian kernel (a kernel
regression) whose standard deviation is ``bandwidth`` in the projection's units, where the
training trials' ends sit at +1 and -1. Rates are floored at ``floor_hz``. The positions
form a grid of ``points`` values spanning the 0.5th to 99.5th percentile of the training
bins' projected positions. Each bin's position is the grid value that maximises the
Poisson likelihood of that bin's raw counts, at the route's bin width and without the
projection's smoothing along time, under the curves.

The filter is the temporal smoother over the decoded likelihoods. It runs forward only, so
the position at each bin uses that bin and the bins before it and never a later one: the
position read at light off uses only bins up to the end of the read window, so that nothing
after the read can enter the prediction (D-108). The step from one bin to the next is
Gaussian, with mean x + d(x) dt and standard deviation n(x) sqrt(dt), integrated over each
grid point's cell, the mass beyond the grid's ends going to the end points. The drift d and
noise n are A-plus's, fitted on the unsmoothed tuned decode, and the filter serves only the
read, so the dynamics are never fitted on positions the filter has shaped (D-108). The first
bin's prior is flat, and the position is the posterior mean.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
from scipy.special import ndtr

from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]


@dataclass(frozen=True)
class Tuning:
    """Each cell's tuning curve on a grid of positions."""

    grid: Array  # positions, shape (points,)
    rate: Array  # Hz, shape (cells, points)
    bandwidth: float
    floor_hz: float


def tuning_curves(
    counts: npt.NDArray[np.integer],
    z: Array,
    rows: npt.NDArray[np.int64],
    cols: npt.NDArray[np.int64],
    *,
    bin_s: float,
    points: int = 401,
    bandwidth: float = 0.1,
    floor_hz: float = 0.1,
) -> Tuning:
    """Tuning curves from ``counts`` of shape (cells, trials, bins) at width ``bin_s`` and
    positions ``z`` of shape (trials, bins), over the bins ``cols`` of the trials ``rows``."""
    x = z[np.ix_(rows, cols)].ravel()
    y = counts[:, rows][:, :, cols].reshape(counts.shape[0], -1) / bin_s
    lo, hi = np.percentile(x, [0.5, 99.5])
    grid = np.linspace(lo, hi, points)
    weight = np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bandwidth) ** 2)  # points x bins
    total = weight.sum(axis=1)
    rate = (y @ weight.T) / np.maximum(total, 1e-300)
    return Tuning(grid, np.maximum(rate, floor_hz), bandwidth, floor_hz)


def log_likelihoods(tuning: Tuning, counts: npt.NDArray[np.integer], bin_s: float) -> Array:
    """The Poisson log-likelihood of each bin's counts at each grid position, up to a constant
    per bin, shape (trials, bins, points)."""
    cells, trials, bins = counts.shape
    mean = tuning.rate * bin_s  # cells x points
    flat = counts.reshape(cells, -1).astype(float)
    out = np.log(mean).T @ flat - mean.sum(axis=0)[:, None]  # points x (trials * bins)
    return np.ascontiguousarray(out.T.reshape(trials, bins, -1))


@dataclass(frozen=True)
class Decode:
    """The tuned decode of one session, in the linear projection's units."""

    tuning: Tuning
    ml: Array  # the maximum-likelihood positions, trials x bins, which the dynamics fit on
    dynamics: projection.Fit  # A-plus fitted on ml, whose drift and noise the filter uses
    filtered: Array | None  # the forward filter's positions, for the read only, or None


def decode(
    counts: npt.NDArray[np.int32],
    z: Array,
    side: npt.NDArray[np.int8],
    *,
    settings: projection.Settings,
    train: npt.NDArray[np.int64],
    drift_trials: npt.NDArray[np.int64],
    window: npt.NDArray[np.bool_],
    starts: Array,
    go: float,
    recovery: Mapping[int, float],
    noise_estimator: str = "one_bin",
) -> Decode:
    """The tuned decode from base-bin ``counts`` of shape (cells, trials, bins) and Route A's
    projection ``z`` at the route's bin width: tuning curves on the training trials' bins up
    to the go cue, the maximum-likelihood positions, A-plus's dynamics fitted on them with
    ``recovery`` as its silenced trials' light off and ``noise_estimator`` as its noise
    (D-110), and the filtered positions, None when those dynamics cannot be fitted."""
    st = settings
    binned = coarsen(counts, round(st.bin_s / BASE_BIN_S))
    cols = np.flatnonzero(starts + st.bin_s <= go + 1e-9)
    curves = tuning_curves(binned, z, train, cols, bin_s=st.bin_s)
    loglik = log_likelihoods(curves, binned, st.bin_s)
    ml = ml_decode(curves, loglik)
    own = projection.fit_on_positions(
        ml, side, settings=st, train=train, drift_trials=drift_trials, window=window,
        starts=starts, go=go, recovery=recovery, noise_estimator=noise_estimator,
    )  # fmt: skip
    filtered = (
        forward_filter(curves.grid, loglik, own.drift_at, own.noise_at, st.bin_s)
        if own.ok
        else None
    )
    return Decode(curves, ml, own, filtered)


def ml_decode(tuning: Tuning, loglik: Array) -> Array:
    """The maximum-likelihood position of each bin, shape (trials, bins)."""
    out: Array = tuning.grid[np.argmax(loglik, axis=2)]
    return out


def transition(grid: Array, drift: Array, noise: Array, dt: float) -> Array:
    """P(next = grid[j] | now = grid[i]) for a Gaussian step of mean drift dt and standard
    deviation noise sqrt(dt), each integrated over grid point j's cell, the mass beyond the
    grid's ends going to the end points. Rows sum to 1."""
    edges = np.concatenate([[-np.inf], (grid[1:] + grid[:-1]) / 2, [np.inf]])
    mean = grid + drift * dt
    sd = np.maximum(noise, 1e-12) * np.sqrt(dt)
    cdf = np.asarray(ndtr((edges[None, :] - mean[:, None]) / sd[:, None]), dtype=float)
    out: Array = np.diff(cdf, axis=1)
    out /= out.sum(axis=1, keepdims=True)
    return out


def forward_filter(
    grid: Array,
    loglik: Array,
    drift: Callable[[Array], Array],
    noise: Callable[[Array], Array],
    dt: float,
) -> Array:
    """The filtered posterior mean position of each bin, shape (trials, bins), from the
    likelihoods of shape (trials, bins, points), each bin using itself and earlier bins."""
    step = transition(grid, drift(grid), noise(grid), dt)
    trials, bins, _ = loglik.shape
    out = np.empty((trials, bins))
    posterior = np.full((trials, grid.size), 1.0 / grid.size)
    for k in range(bins):
        prior = posterior @ step if k else posterior
        log_post = np.log(np.maximum(prior, 1e-300)) + loglik[:, k]
        log_post -= log_post.max(axis=1, keepdims=True)
        posterior = np.exp(log_post)
        posterior /= posterior.sum(axis=1, keepdims=True)
        out[:, k] = posterior @ grid
    return out
