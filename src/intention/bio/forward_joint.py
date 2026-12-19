"""The two-option form with an offset for each trial: k, s and the offset's variance fitted together
to the spread and to the covariance between the first and the last fifth of the wait, and the test
of what the early position adds for the lick (docs/bio/2026-12-17_chen_joint_offset_check.md, D-446,
D-447).

With a fixed offset of variance O in the recording, the spread in every bin and the covariance
between the two fifths are the state's plus O. At each k and s the covariance then fixes O and the
state's starting variance, and the curve chooses k and s. The units are those of `forward_fit`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
from scipy.linalg import expm
from scipy.stats import norm

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.float64]
Bools = npt.NDArray[np.bool_]
#: The state's starting variances in the table, close together where the fit needs them.
STARTS = np.concatenate([np.linspace(0.002, 0.5, 20), np.linspace(0.55, 1.5, 12),
                         np.linspace(1.7, 4.0, 6)])  # fmt: skip


def moments(k: float, s: float, v0: Array, bins: int, bin_s: float) -> tuple[Array, Array, Array]:
    """For starts N(1, v0): the state's variance in every bin, its covariance between the mean of
    the first fifth of the bins and the mean of the last, and the unit of `forward_fit.curves`."""
    span, fifth = bins * bin_s, bins // 5
    x = ff.positions(1.0 + 4.5 * np.sqrt(v0.max() + s**2 * span))
    half = expm(ff.generator(x, k, s) * bin_s / 2.0)
    whole = half @ half
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    laws = [np.diff(norm.cdf(edges[None, :], 1.0, np.sqrt(v0)[:, None]), axis=1)]
    for _ in range(bins - 1):
        laws.append(laws[-1] @ whole)
    mean = np.stack([law @ x for law in laws], axis=1)
    var = np.stack([law @ x**2 for law in laws], axis=1) - mean**2
    right = half @ np.where(np.abs(x) < 1e-9, 0.5, (x > 0).astype(float))
    good, back, tails = laws[-1] @ right, right, []
    for b in range(ff.TAIL_BINS):
        tails.append(laws[-1 - b] @ (x * back))
        back = whole @ back
    unit = np.mean(tails, axis=0) / good
    late = x
    for _ in range(fifth - 1):
        late = x + whole @ late
    late = np.linalg.matrix_power(whole, bins - 2 * fifth + 1) @ late / fifth
    both = np.zeros(v0.size)
    for b in range(fifth - 1, -1, -1):  # ``late`` is the last fifth's mean expected from bin b
        both += laws[b] @ (x * late) / fifth
        late = whole @ late
    cov = both - mean[:, :fifth].mean(axis=1) * mean[:, -fifth:].mean(axis=1)
    return var, cov, unit


@dataclass(frozen=True)
class Table:
    """The state's moments on a grid of k and s, per wait, and of starting variances."""

    bins: int
    root_k: Array
    log_s: Array
    var: Array  # k x s x starts x bins
    cov: Array  # k x s x starts
    unit: Array  # k x s x starts

    @classmethod
    def build(cls, bins: int, more: int = 8) -> Table:
        root_k = np.linspace(0.0, 4.0, 33)
        log_s = ff.higher(np.linspace(np.log(0.15), np.log(5.0), 31), more)
        shape = (root_k.size, log_s.size, STARTS.size)
        var, cov, unit = np.empty((*shape, bins)), np.empty(shape), np.empty(shape)
        for i, rk in enumerate(root_k):
            for j, ls in enumerate(log_s):
                var[i, j], cov[i, j], unit[i, j] = moments(
                    rk**2, float(np.exp(ls)), STARTS, bins, 1.0 / bins
                )
        return cls(bins, root_k, log_s, var, cov, unit)

    def solve(self, curve: Array, cov: float) -> tuple[Array, Array, Array]:
        """At every k and s: the measured curve with the covariance and the first bin met, the
        offset's variance in the measured unit, and whether a starting variance does it. The
        offset may be negative, down to minus the first bin's spread."""
        first = curve[0]
        begin = self.var[..., 0]  # the grid's own value of each start
        gap = begin - self.cov - (first - cov) * self.unit**2
        up = (gap[..., :-1] <= 0) & (gap[..., 1:] > 0)
        at = up.argmax(axis=2)
        pick = (*np.indices(at.shape), at)
        after = (*pick[:2], at + 1)
        low, high = gap[pick], gap[after]
        w = np.where(up.any(axis=2), -low / np.where(high > low, high - low, 1.0), 0.0)
        start = (1 - w) * begin[pick] + w * begin[after]
        unit2 = ((1 - w) * self.unit[pick] + w * self.unit[after]) ** 2
        offset = first - start / unit2
        var = (1 - w)[..., None] * self.var[pick] + w[..., None] * self.var[after]
        model = var / unit2[..., None] + offset[..., None]
        return model, offset, up.any(axis=2) & (offset >= -first)

    def fit(self, curve: Array, cov: float, weight: Array) -> tuple[float, float, float, float]:
        """k and s per wait, the offset's variance and the weighted misfit. The best node is
        refined on curves interpolated through its neighbours, where all of them have one."""
        model, offset, has = self.solve(curve, cov)
        if not has.any():
            return (float("nan"),) * 4
        sse = np.where(has, (weight * (model - curve) ** 2).sum(axis=2), np.inf)
        i, j = np.unravel_index(int(sse.argmin()), sse.shape)
        a = int(np.clip(i, 1, self.root_k.size - 2))
        b = int(np.clip(j, 1, self.log_s.size - 2))
        box = (slice(a - 1, a + 2), slice(b - 1, b + 2))
        if not has[box].all():
            return (float(self.root_k[i] ** 2), float(np.exp(self.log_s[j])),
                    float(offset[i, j]), float(sse[i, j]))  # fmt: skip
        step = np.linspace(-1.0, 1.0, 21)
        lag = np.stack([step * (step - 1) / 2, 1 - step**2, step * (step + 1) / 2])
        local = np.einsum("ap,bq,abt->pqt", lag, lag, model[box])
        err = (weight * (local - curve) ** 2).sum(axis=2)
        p, q = np.unravel_index(int(err.argmin()), err.shape)
        k = (self.root_k[a] + step[p] * (self.root_k[1] - self.root_k[0])) ** 2
        s = np.exp(self.log_s[b] + step[q] * (self.log_s[1] - self.log_s[0]))
        off = float(lag[:, p] @ offset[box] @ lag[:, q])
        return float(k), float(s), off, float(err[p, q])


def measured(parts: list[ff.Session]) -> tuple[Array, Array, Array, Array]:
    """By animal, for sessions read with ``remove="offset"``: the weighted curve with the fixed
    part left in, the weighted covariance, the weights, and the curve's fitting weight."""
    animals = sorted({p.animal for p in parts})
    mine = [[p for p in parts if p.animal == a] for a in animals]
    total = np.array([sum((p.total + p.fixed for p in m), 0.0) for m in mine])
    fixed = np.array([sum(p.fixed for p in m) for m in mine])
    weight = np.array([sum(p.weight for p in m) for m in mine])
    raw = np.sum([p.raw for p in parts], axis=0) / weight.sum()
    return total, fixed, weight, 1.0 / raw**2


def fit_parts(table: Table, parts: list[ff.Session],
              bin_s: float) -> tuple[float, float, float, float]:  # fmt: skip
    """k per second, s per root second, the offset's variance and the first bin's spread."""
    total, fixed, weight, w = measured(parts)
    curve = total.sum(axis=0) / weight.sum()
    k, s, offset, _ = table.fit(curve, float(fixed.sum() / weight.sum()), w)
    span = table.bins * bin_s
    return k / span, s / float(np.sqrt(span)), offset, float(curve[0])


# --- what the early position adds for the lick ---------------------------------------------------


def logistic(z: Array, t: Array, w: Array) -> Array:
    """Weighted logistic regression by Newton's steps, with an intercept first."""
    z = np.column_stack([np.ones(len(t)), z])
    b = np.zeros(z.shape[1])
    for _ in range(60):
        p = 1.0 / (1.0 + np.exp(-np.clip(z @ b, -30.0, 30.0)))
        step = np.linalg.solve((z * (w * p * (1.0 - p))[:, None]).T @ z, z.T @ (w * (t - p)))
        b += step
        if np.abs(step).max() < 1e-9:
            break
    return b


def lick_weights(y: Array, ok: Bools, train: Bools, cell: npt.NDArray[np.int64],
                 times: Array | None = None) -> tuple[float, float]:  # fmt: skip
    """The weights on the end position and on the early one for a lick to the instructed side.
    ``y`` is trials x bins toward the instructed side, ``cell`` each trial's session and side, and
    ``times`` how often each trial counts. Training trials are left out and the correct trials
    left stand for them, as in the fit."""
    n, left, fifth = int(cell.max()) + 1, ~train, y.shape[1] // 5
    c, t = cell[left], ok[left].astype(np.float64)
    stands = np.bincount(cell, ok, n) / np.maximum(np.bincount(c, t, n), 1.0)
    w = np.where(t > 0, stands[c], 1.0)
    total = np.maximum(np.bincount(c, w, n), 1e-12)
    late, early = y[left][:, -fifth:].mean(axis=1), y[left][:, :fifth].mean(axis=1)
    late, early = (q - (np.bincount(c, w * q, n) / total)[c] for q in (late, early))
    rate = (np.bincount(c, w * t, n) + 0.5) / (total + 1.0)
    z = np.column_stack([late, early, np.log(rate / (1.0 - rate))[c]])
    b = logistic(z, t, w if times is None else w * times[left])
    return float(b[1]), float(b[2])
