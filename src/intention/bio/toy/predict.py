"""Forward runs of a fitted model: the toy switching prediction and lifetimes (Stage 1
brief, sections 3.3 and 5, D-89).

A forward run is Euler at ``dt`` from a start position and time to the go cue, under the
model's drift and noise, reflecting at the edges of the fit's binned range. The store
model uses the fitted spline drift, held at its edge values outside the range, and the
noise interpolated between bins. The single-well rival uses drift -k z, and the
cue-driven rival one constant drift per trial side, both with the pooled noise.

For a silenced trial, each run is classified by the truth's rule into rewind, pause,
recover or switch, and the switch probability is the share of runs classified switch
(D-91). Recover and switch compare the run's side of the reference with the trial's side
at light onset. The reference is the fitted ridge nearest zero for the store, or zero for
the rivals and for a store fit without a ridge. Runs start at the measured light off with
the mean position over the read window that follows it. Every position of a silenced trial
that the prediction reads comes from bins up to the end of that read window (D-108).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

from intention.bio.toy.routes.projection import Fit
from intention.bio.toy.simulate import SILENCED_CLASSES

Array = npt.NDArray[np.float64]
MODELS = ("store", "single_well", "cue_driven")
Drift = Callable[[Array, npt.NDArray[np.int8]], Array]


def read_window(t_off: float, *, bin_s: float, read_s: float, n_bins: int) -> tuple[int, int]:
    """The first and last bin of the read after light off at ``t_off``: from the bin holding
    light off to the bin holding light off plus read_s."""
    first = _bin_of(t_off, bin_s, n_bins)
    return first, (_bin_of(t_off + read_s - 1e-9, bin_s, n_bins) if read_s else first)


def _bin_of(t: float, bin_s: float, n_bins: int) -> int:
    return int(min(max(np.floor(t / bin_s + 1e-9), 0), n_bins - 1))


def reads(
    w: Array, rows: npt.NDArray[np.int64], off: Array, onset: Array, *, bin_s: float, read_s: float
) -> tuple[Array, Array, Array]:
    """Each silenced trial's start, the mean position over its read window, its position at
    light onset and its position at sample onset, from positions ``w`` of shape (trials,
    bins) whose bins use no later bin, such as Route A's one-sided read (D-108)."""
    n_bins = w.shape[1]
    start, at_onset = [], []
    for row, t_off, t_on in zip(rows.tolist(), off.tolist(), onset.tolist(), strict=True):
        first, last = read_window(t_off, bin_s=bin_s, read_s=read_s, n_bins=n_bins)
        start.append(float(w[row, first : last + 1].mean()))
        at_onset.append(float(w[row, _bin_of(t_on, bin_s, n_bins)]))
    return np.array(start), np.array(at_onset), w[rows, 0].astype(float)


def model_of(fit: Fit, model: str) -> tuple[Drift, Callable[[Array], Array]]:
    """(drift, noise) of a fitted model, each taking positions, the drift also sides."""
    if model == "store":
        return (lambda z, side: fit.drift_at(z)), fit.noise_at
    pooled = fit.pooled_noise
    if model == "single_well":
        return (lambda z, side: -fit.single_k * z), (lambda z: np.full(z.shape, pooled))
    if model == "cue_driven":
        table = {s: fit.side_drift[s] for s in (1, -1)}
        return (
            lambda z, side: np.where(side[:, None] > 0, table[1], table[-1]) * np.ones_like(z)
        ), (lambda z: np.full(z.shape, pooled))
    raise ValueError(f"unknown model {model!r}")


def reference(fit: Fit, model: str) -> tuple[float, bool]:
    """The point that separates the two sides, and whether it is a fitted ridge."""
    if model == "store" and fit.ridges:
        return float(min(fit.ridges, key=abs)), True
    return 0.0, False


def forward(
    fit: Fit,
    model: str,
    start: Array,
    *,
    start_s: Array,
    side: npt.NDArray[np.int8],
    go_s: float,
    dt: float,
    runs: int,
    seed: int,
) -> Array:
    """End positions, shape (trials, runs), of runs from ``start`` at ``start_s`` to go."""
    drift, noise = model_of(fit, model)
    rng = np.random.default_rng(seed)
    first = np.round(np.asarray(start_s) / dt).astype(int)
    last = round(go_s / dt)
    z = np.repeat(np.asarray(start, dtype=float)[:, None], runs, axis=1)
    for k in range(int(first.min()), last):
        active = first <= k
        if not active.any():
            continue
        now = z[active]
        step = drift(now, side[active]) * dt
        step += noise(now) * np.sqrt(dt) * rng.standard_normal(now.shape)
        now = now + step
        now = np.where(now > fit.hi, 2 * fit.hi - now, now)
        now = np.where(now < fit.lo, 2 * fit.lo - now, now)
        z[active] = np.clip(now, fit.lo, fit.hi)
    return z


def class_probabilities(
    fit: Fit,
    model: str,
    start: Array,
    *,
    start_s: Array,
    onset: Array,
    origin: Array,
    side: npt.NDArray[np.int8],
    go_s: float,
    dt: float,
    runs: int,
    seed: int,
    rewind_within: float,
    pause_within: float,
) -> tuple[Array, bool]:
    """Each trial's share of runs in each class of ``SILENCED_CLASSES``, shape (trials, 4),
    and whether a fitted ridge was the reference (D-91).

    Every run is classified by the truth's rule in the fit's own coordinates: rewind when
    it ends within ``rewind_within`` of ``origin``, the trial's fitted position at sample
    onset, otherwise pause when it ends within ``pause_within`` of zero, otherwise recover
    or switch by its side of the reference against the trial's side at light onset.
    """
    ref, ridge = reference(fit, model)
    ends = forward(
        fit, model, start, start_s=start_s, side=side, go_s=go_s, dt=dt, runs=runs, seed=seed
    )
    before = np.where(np.asarray(onset) >= ref, 1, -1)[:, None]
    after = np.where(ends >= ref, 1, -1)
    rewind = np.abs(ends - np.asarray(origin)[:, None]) < rewind_within
    pause = ~rewind & (np.abs(ends) < pause_within)
    rest = ~rewind & ~pause
    shares = [rewind, pause, rest & (after == before), rest & (after != before)]
    return np.stack([s.mean(axis=1) for s in shares], axis=1), ridge


def confusion(true: npt.ArrayLike, probabilities: Array) -> list[list[int]]:
    """Counts of true class (rows) against predicted class (columns), each in the order of
    ``SILENCED_CLASSES``. A trial's predicted class is the one with most runs, the earlier
    class on a tie."""
    true_index = [SILENCED_CLASSES.index(str(t)) for t in np.asarray(true)]
    predicted = np.argmax(probabilities, axis=1)
    out = [[0] * len(SILENCED_CLASSES) for _ in SILENCED_CLASSES]
    for t, p in zip(true_index, predicted.tolist(), strict=True):
        out[t][p] += 1
    return out


def log_likelihood(p: Array, switched: npt.NDArray[np.bool_], runs: int) -> float:
    """Sum of log P(observed) with p clipped to [1 / (runs + 1), runs / (runs + 1)]."""
    q = np.clip(np.asarray(p, dtype=float), 1 / (runs + 1), runs / (runs + 1))
    return float(np.sum(np.where(switched, np.log(q), np.log(1 - q))))


def first_passage(
    drift: Callable[[Array], Array],
    noise: Callable[[Array], Array],
    start: float,
    target: float,
    *,
    lo: float,
    hi: float,
    dt: float,
    runs: int,
    cap_s: float,
    seed: int,
) -> tuple[Array, int]:
    """Times, in seconds, at which runs from ``start`` first reach ``target``, reflecting
    at lo and hi, and how many runs reached the cap. Capped runs get the cap."""
    rng = np.random.default_rng(seed)
    z = np.full(runs, float(start))
    times = np.full(runs, cap_s)
    alive = np.ones(runs, dtype=bool)
    sign = 1.0 if target > start else -1.0
    for k in range(1, round(cap_s / dt) + 1):
        now = z[alive]
        now = now + drift(now) * dt + noise(now) * np.sqrt(dt) * rng.standard_normal(now.size)
        now = np.where(now > hi, 2 * hi - now, now)
        now = np.where(now < lo, 2 * lo - now, now)
        z[alive] = now
        reached = alive.copy()
        reached[alive] = sign * (now - target) >= 0
        times[reached] = k * dt
        alive &= ~reached
        if not alive.any():
            break
    return times, int(alive.sum())


def lifetime(
    drift: Callable[[Array], Array],
    noise: Callable[[Array], Array],
    bottoms: tuple[float, float],
    *,
    lo: float,
    hi: float,
    dt: float,
    runs: int,
    cap_s: float,
    seed: int,
) -> tuple[float, int]:
    """Median first-passage time between the two bottoms, over ``runs`` runs from each
    bottom to the other, and the count of runs that reached the cap."""
    left, right = sorted(bottoms)
    a, capped_a = first_passage(
        drift, noise, right, left, lo=lo, hi=hi, dt=dt, runs=runs, cap_s=cap_s, seed=seed
    )
    b, capped_b = first_passage(
        drift, noise, left, right, lo=lo, hi=hi, dt=dt, runs=runs, cap_s=cap_s, seed=seed + 1
    )
    return float(np.median(np.concatenate([a, b]))), capped_a + capped_b
