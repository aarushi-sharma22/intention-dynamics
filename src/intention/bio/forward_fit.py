"""The forward model's fit of k and s from the growth of the spread, and its planted twins
(docs/forward_model_spec.md sections 3 and 6, D-437).

Two options. Each session's reading noise r^2 is half the multi-lag intercept over lags of 1 to 8
bins. In each bin the variance across the trials of one instructed side, less r^2, is the variance
of the state. The curves of all sessions are pooled, each session weighted by the precision its
trials and its r^2 give, and the model's curve is fitted to the pooled one by weighted least
squares. The first bin gives V0, a measured input.

The recording's unit is the correct trials' mean at the end of the wait, set to 1. The model's state
has its stable point at 1, and noise moves the correct trials' mean away from there, so the model's
curve is divided by the square of its own value of that mean before it meets the measured one.

The trials that train the coordinate are correct trials and are left out, so the trials left hold
too many errors. Each correct trial left is weighted to stand for the ones removed.

The model's moments come from the chain that the state's equation gives on a grid of positions,
propagated forward from every start.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
from scipy.linalg import expm
from scipy.stats import norm

Array = npt.NDArray[np.float64]
LAGS = 8
CHAIN = 201  # positions on the chain, the count every fit through D-521 used
FACTOR = 1.5
TAIL_BINS = 2  # the 100 ms whose mean sets the unit
V_REF = 1.0  # the state variance assumed in a session's weight


def generator(x: Array, k: float, s: float) -> Array:
    """The chain on the positions ``x`` whose steps have the drift and the noise of the two-option
    form, by exponential fitting, which keeps every rate positive."""
    d = s**2 / 2.0
    gap = np.diff(x)
    mid = (x[1:] + x[:-1]) / 2.0
    z = 0.5 * k * (mid - mid**3) * gap / d
    small = np.abs(z) < 1e-8
    safe = np.where(small, 1.0, z)
    down = np.where(small, 1.0 - z / 2, safe / np.expm1(np.clip(safe, -700, 700)))
    up = down + z
    width = np.empty(x.size)
    width[1:-1] = (gap[1:] + gap[:-1]) / 2.0
    width[0], width[-1] = gap[0] / 2.0, gap[-1] / 2.0
    out = np.zeros((x.size, x.size))
    i = np.arange(x.size - 1)
    out[i, i + 1] = d * up / gap / width[:-1]
    out[i + 1, i] = d * down / gap / width[1:]
    out[np.arange(x.size), np.arange(x.size)] = -out.sum(axis=1)
    return out


def positions(far: float, n: int = 201) -> Array:
    """A grid from -far to far, fine near the options and coarse outside."""
    a = 1.5
    top = np.arcsinh(far / a)
    return a * np.sinh(np.linspace(-top, top, n))


def curves(  # noqa: PLR0917
    k: float, s: float, v0: Array, bins: int, bin_s: float, chain: int = CHAIN
) -> tuple[Array, Array]:
    """For starts N(1, v0) at the first bin's centre: the state's variance at every bin's centre,
    and the correct trials' mean over the last 100 ms. ``v0`` by bins, and ``v0``. ``chain`` is
    the number of positions on the chain."""
    span = bins * bin_s
    x = positions(1.0 + 4.5 * np.sqrt(v0.max() + s**2 * span), chain)
    half = expm(generator(x, k, s) * bin_s / 2.0)
    whole = half @ half
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    start = np.diff(norm.cdf(edges[None, :], 1.0, np.sqrt(v0)[:, None]), axis=1)
    var = np.empty((v0.size, bins))
    law = start
    for b in range(bins):
        if b:
            law = law @ whole
        mean = law @ x
        var[:, b] = law @ x**2 - mean**2
    right = half @ np.where(np.abs(x) < 1e-9, 0.5, (x > 0).astype(float))  # at the last centre
    good = law @ right
    tails = [law @ (x * right)]
    back, law_at = right, law
    for b in range(1, TAIL_BINS):
        back = whole @ back
        law_at = start @ np.linalg.matrix_power(whole, bins - 1 - b)
        tails.append(law_at @ (x * back))
    unit = np.mean(tails, axis=0) / good
    return var, unit


def higher(grid: Array, more: int) -> Array:
    """An even grid with ``more`` steps added above its top."""
    step = grid[1] - grid[0]
    return np.concatenate([grid, grid[-1] + step * np.arange(1, more + 1)])


STATE = np.concatenate([np.linspace(0.01, 1.0, 18), np.linspace(1.15, 4.0, 16)])


def table_row(rk: float, log_s: Array, v: Array, bins: int, chain: int = CHAIN) -> Array:
    """One root k's part of the table, s x v x bins."""
    out = np.empty((log_s.size, v.size, bins))
    for j, ls in enumerate(log_s):
        var, unit = curves(rk**2, float(np.exp(ls)), STATE, bins, 1.0 / bins, chain)
        seen = var / unit[:, None] ** 2
        for b in range(bins):
            out[j, :, b] = np.interp(v, seen[:, 0], seen[:, b])
    return out


@dataclass(frozen=True)
class Table:
    """The measured curve for every k and s on a grid and every measured V0 on another. ``k`` and
    ``s`` are per wait, k times the span and s times its root, the span being the bins'."""

    bins: int
    root_k: Array
    log_s: Array
    v: Array
    grid: Array  # k x s x v x bins
    chain: int = CHAIN  # positions on the chain the grid and the model's curve are drawn on

    @staticmethod
    def axes(fine: int = 1, more: int = 0) -> tuple[Array, Array, Array]:
        """The grid's root k, log s and V0."""
        root_k = np.linspace(0.0, 4.0, 32 * fine + 1)
        log_s = higher(np.linspace(np.log(0.15), np.log(5.0), 30 * fine + 1), more)
        return root_k, log_s, np.linspace(0.01, 1.2, 60)

    @classmethod
    def build(cls, bins: int, fine: int = 1, more: int = 0, chain: int = CHAIN) -> Table:
        """``more`` adds that many steps of s above the usual top, for twins with more noise."""
        root_k, log_s, v = cls.axes(fine, more)
        grid = np.stack([table_row(float(rk), log_s, v, bins, chain) for rk in root_k])
        return cls(bins, root_k, log_s, v, grid, chain)

    def at(self, v0: Array) -> Array:
        """The curves at measured starts ``v0``: starts x k x s x bins."""
        pos = np.clip((v0 - self.v[0]) / (self.v[1] - self.v[0]), 0, self.v.size - 1.000001)
        i = pos.astype(int)
        w = (pos - i)[:, None, None, None]
        g = np.moveaxis(self.grid, 2, 0)
        out: Array = (1.0 - w) * g[i] + w * g[i + 1]
        return out

    def fit(
        self, seen: Array, weight: Array, v0: Array | None = None
    ) -> tuple[Array, Array, Array]:
        """k and s, per wait, and the weighted misfit for each row of ``seen``, curves x bins. The
        start ``v0`` is each row's first bin unless given. The best grid node is refined on curves
        interpolated through its neighbours."""
        starts = seen[:, 0] if v0 is None else v0
        n = seen.shape[0]
        ks, ss, miss = np.empty(n), np.empty(n), np.empty(n)
        flat = self.grid.shape[0] * self.grid.shape[1]
        step = np.linspace(-1.0, 1.0, 21)
        for a in range(0, n, 100):
            part = slice(a, min(a + 100, n))
            y = seen[part]
            g = self.at(starts[part])
            sse = (weight * (g - y[:, None, None, :]) ** 2).sum(axis=3)
            best = sse.reshape(len(y), flat).argmin(axis=1)
            i = np.clip(best // self.log_s.size, 1, self.root_k.size - 2)
            j = np.clip(best % self.log_s.size, 1, self.log_s.size - 2)
            for m in range(len(y)):
                box = g[m, i[m] - 1 : i[m] + 2, j[m] - 1 : j[m] + 2]
                lag = np.stack([step * (step - 1) / 2, 1 - step**2, step * (step + 1) / 2])
                local = np.einsum("ap,bq,abt->pqt", lag, lag, box)
                err = (weight * (local - y[m]) ** 2).sum(axis=2)
                p, q = np.unravel_index(err.argmin(), err.shape)
                dk, ds = self.root_k[1] - self.root_k[0], self.log_s[1] - self.log_s[0]
                ks[a + m] = (self.root_k[i[m]] + step[p] * dk) ** 2
                ss[a + m] = np.exp(self.log_s[j[m]] + step[q] * ds)
                miss[a + m] = err[p, q]
        return ks, ss, miss


@dataclass(frozen=True)
class Session:
    """One session's part of the pooled curve: the variance less r^2 in each bin, summed over the
    two sides with its weight."""

    animal: str
    r2: float
    weight: float
    total: Array  # weight times the state's variance, by bin
    raw: Array  # weight times the variance read, by bin
    fixed: float = 0.0  # weight times the fixed part taken out (D-445 item 2)


def reading_noise(z: Array) -> float:
    """r^2, half the multi-lag intercept over lags of 1 to 8 bins (D-125), z being trials x bins."""
    lags = np.arange(1, LAGS + 1)
    v = [float((z[:, h:] - z[:, :-h]).var(ddof=1)) for h in lags]
    return float(np.polyfit(lags, v, 1)[1]) / 2.0


def without_mean(
    z: Array, side: npt.NDArray[np.int8], left: npt.NDArray[np.bool_], remove: str
) -> Array:
    """The positions less the session's mean trajectory over the trials ``left``: one for each
    instructed side with ``remove`` "side", or one for the whole session with "session"."""
    out = z.copy()
    for mine in [side == 1, side == -1] if remove == "side" else [np.ones(side.size, dtype=bool)]:
        if (mine & left).any():
            out[mine] -= z[mine & left].mean(axis=0)
    return out


def fixed_part(y: Array, w: Array, mean: Array, size: float) -> float:
    """The covariance across one side's trials between the deviation from ``mean`` in the first
    fifth of the wait and in the last, with the weights and the correction of the variance."""
    fifth = y.shape[1] // 5
    away = y - mean
    first, last = away[:, :fifth].mean(axis=1), away[:, -fifth:].mean(axis=1)
    return float(w @ (first * last) / w.sum() * size / (size - 1.0))


def session_part(  # noqa: PLR0917
    animal: str, z: Array, side: npt.NDArray[np.int8], correct: npt.NDArray[np.bool_],
    train: npt.NDArray[np.bool_], remove: str = "",
) -> Session | None:  # fmt: skip
    """A session's part from its positions over the wait, trials x bins, its training trials
    marked. None when a side has fewer than 3 trials left. ``remove`` takes the session's mean
    trajectory out first with "side" or "session" (D-444 item 3), or each side's fixed part out
    of its variance with "offset" (D-445 item 2)."""
    left = ~train
    if remove in ("side", "session"):
        z = without_mean(z, side, left, remove)
    r2 = reading_noise(z[left])
    total, raw, weight, fixed = np.zeros(z.shape[1]), np.zeros(z.shape[1]), 0.0, 0.0
    for sign in (1, -1):
        mine = side == sign
        rest = mine & left
        if rest.sum() < 3 or not (rest & correct).any():
            return None
        stands_for = (mine & correct).sum() / (rest & correct).sum()
        w = np.where(correct[rest], stands_for, 1.0)
        y = z[rest]
        mean = w @ y / w.sum()
        size = w.sum() ** 2 / (w**2).sum()
        var = (w @ (y - mean) ** 2 / w.sum()) * size / (size - 1.0)
        precision = (size - 1.0) / (V_REF + max(r2, 0.0)) ** 2
        taken = fixed_part(y, w, mean, size) if remove == "offset" else 0.0
        fixed += precision * taken
        total += precision * (var - r2 - taken)
        raw += precision * var
        weight += precision
    return Session(animal, r2, weight, total, raw, fixed)


@dataclass(frozen=True)
class Fit:
    """k per second, s per root second and their 95% intervals over animals."""

    k: float
    s: float
    k_ci: tuple[float, float]
    s_ci: tuple[float, float]
    v0: float
    curve: Array
    model: Array
    misfit: float  # the root mean squared misfit in the pooled curve's own standard errors
    draws: Array  # resamples x (k, s)


def pool(parts: list[Session]) -> tuple[Array, Array, Array]:
    """The pooled curve, the resampling matrices' parts by animal: totals and weights."""
    animals = sorted({p.animal for p in parts})
    total = np.array([sum((p.total for p in parts if p.animal == a), 0.0) for a in animals])
    weight = np.array([sum(p.weight for p in parts if p.animal == a) for a in animals])
    return total.sum(axis=0) / weight.sum(), total, weight


def fit(table: Table, parts: list[Session], bin_s: float, resamples: int, seed: int) -> Fit:
    """k and s for one dataset, with the bootstrap over animals."""
    curve, total, weight = pool(parts)
    raw = sum((p.raw for p in parts), np.zeros(curve.size)) / weight.sum()
    w = 1.0 / raw**2
    rng = np.random.default_rng(seed)
    n = weight.size
    draws = rng.multinomial(n, np.full(n, 1.0 / n), size=resamples).astype(float)
    boot = (draws @ total) / (draws @ weight)[:, None]
    ks, ss, _ = table.fit(np.vstack([curve[None, :], boot]), w)
    span = table.bins * bin_s
    k, s = ks / span, ss / np.sqrt(span)
    model = table_curve(ks[0], ss[0], curve[0], table.bins, table.chain)
    se = np.maximum(boot.std(axis=0), 1e-9)
    misfit = float(np.sqrt((((model - curve) / se)[1:] ** 2).mean()))
    lo, hi = np.percentile(k[1:], [2.5, 97.5]), np.percentile(s[1:], [2.5, 97.5])
    return Fit(float(k[0]), float(s[0]), (float(lo[0]), float(lo[1])),
               (float(hi[0]), float(hi[1])), float(curve[0]), curve, model, misfit,
               np.column_stack([k[1:], s[1:]]))  # fmt: skip


def table_curve(k: float, s: float, v0: float, bins: int, chain: int = CHAIN) -> Array:
    """The measured curve at one k and s, per wait, from a measured V0."""
    state = np.linspace(0.005, 4.0, 80)
    var, unit = curves(k, s, state, bins, 1.0 / bins, chain)
    seen = var / unit[:, None] ** 2
    return np.array([np.interp(v0, seen[:, 0], seen[:, b]) for b in range(bins)])


def state_v0(k: float, s: float, v0: float, bins: int) -> tuple[float, float]:
    """The state's own V0 and unit that give a measured V0, for planting, per wait."""
    state = np.linspace(0.005, 4.0, 400)
    var, unit = curves(k, s, state, bins, 1.0 / bins)
    seen = var[:, 0] / unit**2
    return float(np.interp(v0, seen, state)), float(np.interp(v0, seen, unit))


# --- twins -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Layout:
    """What a twin takes from a session: its animal, its trials a side and its r^2."""

    animal: str
    right: int
    left: int
    r2: float


@dataclass(frozen=True)
class Plant:
    """What is planted: k per second, s per root second, the measured V0, and the variance of a
    fixed offset of each trial in the same measured unit."""

    k: float
    s: float
    v0: float
    offset: float = 0.0


def twin_sessions(  # noqa: PLR0917
    layout: list[Layout], plant: Plant, bins: int, bin_s: float, rng: np.random.Generator,
    remove: str = "",
) -> list[Session]:  # fmt: skip
    """One twin dataset: every session of ``layout`` simulated, read and rescaled as data are."""
    span = bins * bin_s
    start, unit = state_v0(plant.k * span, plant.s * np.sqrt(span), plant.v0, bins)
    n = np.array([[a.right, a.left] for a in layout])
    total = int(n.sum())
    per = max(1, int(np.ceil(bin_s / (min(0.002, 0.01 / plant.k) if plant.k else 0.002))))
    if plant.k == 0:
        per = 1  # with no drift one step of the noise is exact
    dt = bin_s / per
    x = 1.0 + np.sqrt(start) * rng.standard_normal(total)
    z = np.empty((total, bins))
    for b in range(bins):
        z[:, b] = x
        steps = per if b < bins - 1 else max(1, per // 2)
        h = dt if b < bins - 1 else bin_s / 2 / steps
        for _ in range(steps):
            x += 0.5 * plant.k * (x - x**3) * h + plant.s * np.sqrt(h) * rng.standard_normal(total)
    good = x > 0
    out = []
    at = 0
    for a, (right, left) in zip(layout, n, strict=True):
        m = int(right + left)
        here, ok = z[at : at + m], good[at : at + m]
        at += m
        side = np.concatenate([np.ones(right), -np.ones(left)]).astype(np.int8)
        r = np.sqrt(max(a.r2, 0.0)) * unit
        y = side[:, None] * here + r * rng.standard_normal(here.shape)
        if plant.offset > 0:
            y += np.sqrt(plant.offset) * unit * rng.standard_normal((m, 1))
        train = np.zeros(m, dtype=bool)
        for sign in (1, -1):
            can = np.flatnonzero(ok & (side == sign))
            train[rng.choice(can, size=round(0.5 * can.size), replace=False)] = True
        if any((train & (side == sign)).sum() < 2 for sign in (1, -1)):
            continue
        tail = y[:, -TAIL_BINS:].mean(axis=1)
        hi, lo = tail[train & (side == 1)].mean(), tail[train & (side == -1)].mean()
        part = session_part(a.animal, (2 * y - hi - lo) / (hi - lo), side, ok, train, remove)
        if part is not None:
            out.append(part)
    return out
