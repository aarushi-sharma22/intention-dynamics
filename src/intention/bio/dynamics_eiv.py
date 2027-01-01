"""The drift curve fitted without the readout's own noise in both the position and the step
(D-415, `prereg/bio_dynamics_law.md`).

The field's fit takes the position and the step from one readout, so the readout's noise at one
bin enters both, and the curve tilts toward a false stable point at the mean. D-415 refits it two
ways on the twins of D-399 item b, the same states, readouts, training halves and fit and test
halves, drawn from the same seeds.

Split-half, registered. The units are split at random into two halves. Each half is projected
on its own coding direction from the training trials and rescaled so the wait's end sits at -1
and +1. The position comes from one half and the step from the other, whose noise is independent
of it. The binned drift and noise are averaged over 20 draws on common bins, and one spline is
fitted through the averages. In the fly, the columns are split the same way and each half's
population vector gives a phase.

Two steps back, reported beside it. The position is the whole readout's, but it enters the fit as
its prediction from the position two steps earlier, the binned mean two-step change added to the
earlier position, so the noise at the current step does not enter it. The step is the whole
readout's. Pairs count only where the earlier position also falls in the fitted span.

Each stable point's basin width is its own distance to the nearest ridge, or else to the nearer
edge of the fitted range, over the gap between the two stable points where there are two and
over the alternatives' gap otherwise, reported per basin in order of position.

The flat floor's null and the call (D-417 item 5, D-418 items 2 and 3), fixed before any read-data
fit under D-415. The flat floor is simulated with no drift anywhere and no reflecting bound. A
crossing of the fitted curve from positive to negative drift is called a stable point only when
the drift in the filled bin just below it is above zero and in the filled bin just above it is
below zero, each with its 95% t interval over trials excluding zero, each trial's drift in a bin
its mean step there, averaged over the draws. In the mouse only stable points between -1.2 and
+1.2 count, for every call. Every crossing is still recorded.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import UnivariateSpline
from scipy.stats import fisher_exact
from scipy.stats import t as student_t

from intention.bio import dynamics as dyn
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]
DRAWS = 20
LAG = 2
EIV_SALT = 415  # the split draws' own stream, so the twins' states and halves are D-399's
OPEN_FLOOR = True  # D-417 item 5: the flat floor without walls or a reflecting bound
CENTRAL = 1.2  # D-418 item 2: the mouse's calls count stable points between -1.2 and +1.2
LEVEL = 0.95  # D-418 item 3: each side's interval over trials


# --- the mouse ---------------------------------------------------------------------------------


def _pairs(
    pos: Array,
    nxt_src: Array,
    rows: npt.NDArray[np.int64],
    window: npt.NDArray[np.bool_],
    recovery: Mapping[int, float],
    *,
    starts: Array,
    bin_s: float,
    go: float,
    lag: int = 0,
) -> tuple[Array, Array, Array, npt.NDArray[np.int64]]:
    """(position, step, earlier position, trial) for the drift rows over ``window`` and the
    recovery rows from their start: the position from ``pos``, the step from ``nxt_src``. With
    ``lag`` the earlier position is ``pos`` ``lag`` bins before, and only pairs whose earlier bin
    is also in the span count."""
    nows, steps, earls, trials = [], [], [], []
    inside = starts + bin_s <= go + 1e-9
    spans = [(int(r), np.flatnonzero(window)) for r in rows]
    spans += [(r, np.flatnonzero(inside & (starts >= off - 1e-9))) for r, off in recovery.items()]
    for r, cols in spans:
        if cols.size < 2 + lag:
            continue
        a = cols[lag:-1]
        nows.append(pos[r, a])
        steps.append(nxt_src[r, a + 1] - nxt_src[r, a])
        earls.append(pos[r, a - lag])
        trials.append(np.full(a.size, r, dtype=np.int64))
    if not nows:
        return np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0, dtype=np.int64)
    return (
        np.concatenate(nows),
        np.concatenate(steps),
        np.concatenate(earls),
        np.concatenate(trials),
    )


def _bin(
    now: Array, step: Array, edges: Array, bin_s: float, min_pairs: int
) -> tuple[Array, Array, Array]:
    """Drift, noise and pair count in each bin of ``edges``, NaN where too few pairs."""
    k = edges.size - 1
    which = np.clip(np.digitize(now, edges) - 1, 0, k - 1)
    inside = (now >= edges[0]) & (now <= edges[-1])
    d, n, p = np.full(k, np.nan), np.full(k, np.nan), np.zeros(k)
    for b in range(k):
        mine = inside & (which == b)
        p[b] = mine.sum()
        if p[b] >= min_pairs:
            d[b] = step[mine].mean() / bin_s
            n[b] = step[mine].std(ddof=1) / np.sqrt(bin_s)
    return d, n, p


def widths(
    stable: list[float], ridges: list[float], lo: float, hi: float, gap0: float
) -> list[float]:
    """Each stable point's own basin width over the gap, in order of position (D-415 item 2)."""
    gap = abs(stable[1] - stable[0]) if len(stable) == 2 else gap0
    out = []
    for s in sorted(stable):
        near = min((abs(s - r) for r in ridges), default=min(s - lo, hi - s))
        out.append(near / gap)
    return out


Draw = tuple[Array, Array, npt.NDArray[np.int64]]  # position, step, trial


def trial_drift(draws: list[Draw], edges: Array, scale: float) -> Array:
    """Each trial's drift in each bin of ``edges`` (trials x bins): its mean step there over
    ``scale``, averaged over the draws in which it has a pair there, NaN where it has none."""
    trials = np.unique(np.concatenate([d[2] for d in draws]))
    k = edges.size - 1
    acc, cnt = np.zeros((trials.size, k)), np.zeros((trials.size, k))
    for now, step, tr in draws:
        which = np.clip(np.digitize(now, edges) - 1, 0, k - 1)
        inside = (now >= edges[0]) & (now <= edges[-1])
        ti = np.searchsorted(trials, tr)
        tot, n = np.zeros((trials.size, k)), np.zeros((trials.size, k))
        np.add.at(tot, (ti[inside], which[inside]), step[inside])
        np.add.at(n, (ti[inside], which[inside]), 1.0)
        mean = np.divide(tot, n, out=np.full_like(tot, np.nan), where=n > 0) / scale
        acc += np.nan_to_num(mean)
        cnt += np.isfinite(mean)
    out: Array = np.divide(acc, cnt, out=np.full_like(acc, np.nan), where=cnt > 0)
    return out


def signs(per_trial: Array, level: float = LEVEL) -> Array:
    """Each bin's drift sign where its t interval over trials excludes zero, else 0."""
    out = np.zeros(per_trial.shape[1])
    for b in range(per_trial.shape[1]):
        v = per_trial[:, b][np.isfinite(per_trial[:, b])]
        if v.size < 2:
            continue
        m, se = float(v.mean()), float(v.std(ddof=1)) / np.sqrt(v.size)
        half = float(student_t.ppf(0.5 + level / 2, v.size - 1)) * se
        out[b] = 1.0 if m - half > 0 else (-1.0 if m + half < 0 else 0.0)
    return out


def called(stable: list[float], centres: Array, sign: Array, period: float | None = None
           ) -> list[float]:  # fmt: skip
    """The stable crossings whose filled bin just below has drift above zero and whose filled
    bin just above has drift below zero, each interval excluding zero (D-418 item 3). With
    ``period`` the bins wrap around the circle."""
    out = []
    for x in stable:
        gap = centres - x if period is None else (centres - x + period / 2) % period - period / 2
        below, above = np.flatnonzero(gap < 0), np.flatnonzero(gap > 0)
        if below.size == 0 or above.size == 0:
            continue
        lo, hi = below[np.argmax(gap[below])], above[np.argmin(gap[above])]
        if sign[lo] > 0 and sign[hi] < 0:
            out.append(x)
    return out


def curve(draws: list[Draw], st: projection.Settings) -> dict[str, Any]:
    """One curve from one or more draws of (position, step, trial): common bins over the pooled
    positions' 1st to 99th percentiles, the drift and noise averaged over the draws that fill
    each bin, a spline and its crossings. ``stable`` holds the crossings called stable points
    under D-418 and lying between -1.2 and +1.2, with their slopes and per-basin widths, and
    ``crossings`` every stable crossing."""
    pooled = np.concatenate([d[0] for d in draws]) if draws else np.zeros(0)
    if pooled.size < st.min_pairs:
        return {"failure": "too few pairs"}
    lo_q, hi_q = np.percentile(pooled, [1, 99])
    edges = np.linspace(lo_q, hi_q, st.bins + 1)
    got = [_bin(now, step, edges, st.bin_s, st.min_pairs) for now, step, _ in draws]
    d = np.array([g[0] for g in got])
    n = np.array([g[1] for g in got])
    p = np.array([g[2] for g in got]).mean(axis=0)
    filled = np.isfinite(d).mean(axis=0) >= 0.5
    c = ((edges[:-1] + edges[1:]) / 2)[filled]
    d, n, p = np.nanmean(d[:, filled], axis=0), np.nanmean(n[:, filled], axis=0), p[filled]
    if c.size < 4 or np.any(n <= 0):
        return {"failure": "too few bins"}
    se = n * np.sqrt(st.bin_s) / np.sqrt(p) / st.bin_s
    spline = UnivariateSpline(c, d, w=1.0 / se, k=3, s=float(c.size))
    lo, hi = float(c[0]), float(c[-1])
    stable, ridges = projection._crossings(spline, lo, hi, st.grid)
    sign = signs(trial_drift(draws, edges, st.bin_s)[:, filled])
    kept = sorted(x for x in called(sorted(stable), c, sign) if abs(x) < CENTRAL)
    deriv = spline.derivative()
    return {
        "stable": kept,
        "crossings": sorted(stable),
        "ridges": list(ridges),
        "slope": [float(deriv(s)) for s in kept],
        "width_over_gap": widths(kept, list(ridges), lo, hi, dyn.GAP) if kept else [],
        "bin_signs": sign.astype(int).tolist(),
        "lo": lo,
        "hi": hi,
        "pairs": int(p.sum()),
    }


def _predicted(now: Array, earlier: Array, st: projection.Settings) -> Array:
    """The position predicted from the one two steps earlier: the earlier position plus the
    binned mean change over the two steps at it, linear between bin centres."""
    lo_q, hi_q = np.percentile(earlier, [1, 99])
    edges = np.linspace(lo_q, hi_q, st.bins + 1)
    move, _, _ = _bin(earlier, now - earlier, edges, 1.0, st.min_pairs)
    c = (edges[:-1] + edges[1:]) / 2
    ok = np.isfinite(move)
    if ok.sum() < 2:
        return earlier.copy()
    out: Array = earlier + np.interp(earlier, c[ok], move[ok])
    return out


def fit_twin(config: ToyConfig, s: dyn.Setting, seed: int, draws: int = DRAWS) -> dict[str, Any]:
    """One planted twin of D-399 item b, the same states, readout, training half and fit and
    test halves, fitted split-half and two steps back."""
    rng = np.random.default_rng(seed)
    cfg = dyn._config(config)
    tr = dyn.simulate(cfg, s, rng, open_floor=OPEN_FLOOR)
    rates = dyn.readout(cfg, tr, s.units, int(rng.integers(2**31)))
    st = projection.Settings()
    n_bins = rates.shape[2]
    starts: Array = np.arange(n_bins, dtype=np.float64) * st.bin_s
    go = cfg.trial.sample_s + cfg.trial.delay_s
    late = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    wait = (starts >= cfg.trial.sample_s + dyn.SETTLE_S - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    plain = ~tr.pushed & ~tr.removed
    train = projection.split(tr.side, plain, st.train_fraction, int(rng.integers(2**31)))
    out: dict[str, Any] = {"seed": seed}
    got = projection._project(rates, tr.side, train, late, end)
    if isinstance(got, str):
        return out | {"failure": got}
    _, zp, _ = got
    rest = np.setdiff1d(np.flatnonzero(plain), train)
    disturbed = np.flatnonzero(tr.pushed | tr.removed)
    order = rng.permutation(np.concatenate([rest, disturbed]))
    halves = {"fit": np.sort(order[::2]), "test": np.sort(order[1::2])}
    push_s = cfg.trial.sample_s + cfg.trial.delay_s / 2
    light_off = cfg.trial.sample_s + dyn.LIGHT_FULL_S + dyn.LIGHT_RAMP_S
    split_rng = np.random.default_rng([seed, EIV_SALT])
    projected = []
    for _ in range(draws):
        perm = split_rng.permutation(rates.shape[0])
        a, b = perm[: perm.size // 2], perm[perm.size // 2 :]
        pa = projection._project(rates[a], tr.side, train, late, end)
        pb = projection._project(rates[b], tr.side, train, late, end)
        if not isinstance(pa, str) and not isinstance(pb, str):
            projected.append((pa[1], pb[1]))
    out["split_draws"] = len(projected)
    for name, rows in halves.items():
        drift_rows = np.array([r for r in rows if plain[r]], dtype=np.int64)
        rec = {int(r): (push_s if tr.pushed[r] else light_off) for r in rows if not plain[r]}
        pairs: list[Draw] = []
        for za, zb in projected:
            pr = _pairs(za, zb, drift_rows, wait, rec, starts=starts, bin_s=st.bin_s, go=go)
            pairs.append((pr[0], pr[1], pr[3]))
        out[f"split_{name}"] = curve(pairs, st) if pairs else {"failure": "no split draw"}
        now, step, earlier, trial = _pairs(
            zp, zp, drift_rows, wait, rec, starts=starts, bin_s=st.bin_s, go=go, lag=LAG
        )
        lagged = (
            curve([(_predicted(now, earlier, st), step, trial)], st)
            if now.size >= st.min_pairs
            else {"failure": "too few pairs"}
        )
        out[f"lagged_{name}"] = lagged
    out["switch"] = dyn._switch(tr)
    return out


def switch_twin(config: ToyConfig, s: dyn.Setting, seed: int) -> dict[str, Any]:
    """A push-only twin of D-399 item b's cross settings, with D-417's flat floor."""
    tr = dyn.simulate(config, s, np.random.default_rng(seed), open_floor=OPEN_FLOOR)
    return {"seed": seed, "switch": dyn._switch(tr)}


# --- the fly -----------------------------------------------------------------------------------


def fly_curve(
    now: list[Array],
    step: list[Array],
    trial: list[npt.NDArray[np.int64]],
    dt: float,
    *,
    bins: int = 18,
    min_pairs: int = 20,
) -> dict[str, Any]:  # fmt: skip
    """The fly's drift against phase from one or more draws of (phase, step, stretch), in equal
    bins over the circle, averaged over the draws that fill each bin, a periodic cubic spline
    through them, and its stable points called under D-418 with the bins wrapping and the
    interval over stretches, every stable crossing, ridges, slopes and per-basin widths."""
    edges = np.linspace(-180.0, 180.0, bins + 1)
    d = np.full((len(now), bins), np.nan)
    sd = np.full((len(now), bins), np.nan)
    p = np.zeros((len(now), bins))
    for i, (x, s) in enumerate(zip(now, step, strict=True)):
        which = np.clip(np.digitize(x, edges) - 1, 0, bins - 1)
        for b in range(bins):
            mine = which == b
            p[i, b] = mine.sum()
            if p[i, b] >= min_pairs:
                d[i, b] = s[mine].mean() / dt
                sd[i, b] = s[mine].std(ddof=1) / dt
    filled = np.isfinite(d).mean(axis=0) >= 0.5
    if filled.sum() < 6:
        return {"failure": "too few bins"}
    cc = ((edges[:-1] + edges[1:]) / 2)[filled]
    dd = np.nanmean(d[:, filled], axis=0)
    ww = np.sqrt(p[:, filled].mean(axis=0)) / np.maximum(np.nanmean(sd[:, filled], axis=0), 1e-9)
    xs = np.concatenate([cc - 360, cc, cc + 360])
    spline = UnivariateSpline(xs, np.tile(dd, 3), w=np.tile(ww, 3), k=3, s=float(xs.size))
    grid = np.linspace(-180.0, 180.0, 3601)
    v = spline(grid)
    stable: list[float] = []
    ridges: list[float] = []
    for j in np.flatnonzero(np.sign(v[:-1]) * np.sign(v[1:]) < 0):
        root = float(grid[j] - v[j] * (grid[j + 1] - grid[j]) / (v[j + 1] - v[j]))
        (stable if v[j] > 0 else ridges).append(root)
    every = sorted(stable)
    sign = signs(trial_drift(list(zip(now, step, trial, strict=True)), edges, dt)[:, filled])
    stable = called(every, cc, sign, period=360.0)
    deriv = spline.derivative()
    order = sorted(stable, key=lambda x: abs(float(dyn._wrap(np.array(x)))))  # nearest 0 first
    gap = abs(float(dyn._wrap(np.array(stable[1] - stable[0])))) if len(stable) == 2 else 180.0
    basin = [
        min((abs(float(dyn._wrap(np.array(s - r)))) for r in ridges), default=180.0) / gap
        for s in order
    ]
    return {"stable": order, "crossings": every, "ridges": ridges,
            "slope": [float(deriv(s)) for s in order], "width_over_gap": basin,
            "bin_signs": sign.astype(int).tolist()}  # fmt: skip


def _phase(act: Array, cols: Array) -> Array:
    """The bump's phase from some of the columns, by the least-squares fit of a constant plus a
    cosine at the columns' angles, which is the population vector when the columns are evenly
    spaced and stays unbiased for any half of them."""
    rad = np.deg2rad(cols)
    design = np.column_stack([np.ones(cols.size), np.cos(rad), np.sin(rad)])
    coef = act.reshape(-1, cols.size) @ np.linalg.pinv(design).T
    out: Array = np.rad2deg(np.arctan2(coef[:, 2], coef[:, 1])).reshape(act.shape[:-1])
    return out


def fly_twin(s: dyn.FlySetting, seed: int, draws: int = DRAWS) -> dict[str, Any]:
    """One fly twin of D-399 item b, the same stretches, columns and halves, fitted split-half
    over the columns and two steps back."""
    rng = np.random.default_rng(seed)
    n, m, dt = s.trials, s.samples, dyn.FLY_DT_S
    phi = np.empty((n, m))
    now = rng.uniform(-180.0, 180.0, n)
    before = np.zeros(n)
    pushed = rng.random(n) < dyn.SHARE_PUSHED if s.push > 0 else np.zeros(n, dtype=bool)
    for j in range(m):
        if j == m // 2:
            before = now.copy()
            now = np.where(pushed, now + rng.choice([-1.0, 1.0], n) * s.push * dyn.FLY_GAP, now)
        phi[:, j] = dyn._wrap(now)
        drift = dyn.fly_drift(s.shape, s.k, now)
        now = now + drift * dt + rng.normal(0, s.sigma_deg * np.sqrt(dt), n)
    cols = np.arange(dyn.FLY_COLUMNS) * 360.0 / dyn.FLY_COLUMNS
    bump = np.exp(2.0 * (np.cos(np.deg2rad(phi[..., None] - cols)) - 1.0))
    act = bump + rng.normal(0.0, s.column_noise, bump.shape)
    read = _phase(act, cols)
    order = rng.permutation(n)
    split_rng = np.random.default_rng([seed, EIV_SALT])
    halves = []
    for _ in range(draws):
        perm = split_rng.permutation(cols.size)
        a, b = perm[: cols.size // 2], perm[cols.size // 2 :]
        halves.append((_phase(act[..., a], cols[a]), _phase(act[..., b], cols[b])))
    out: dict[str, Any] = {"seed": seed}
    for name, rows in (("fit", order[::2]), ("test", order[1::2])):
        nows = [pa[rows, :-1].ravel() for pa, _ in halves]
        steps = [dyn._wrap(pb[rows, 1:] - pb[rows, :-1]).ravel() for _, pb in halves]
        ids = np.repeat(rows.astype(np.int64), m - 1)
        out[f"split_{name}"] = fly_curve(nows, steps, [ids] * len(nows), dt)
        r = read[rows]
        earlier, cur = r[:, : -1 - LAG].ravel(), r[:, LAG:-1].ravel()
        step = dyn._wrap(r[:, LAG + 1 :] - r[:, LAG:-1]).ravel()
        lag_ids = np.repeat(rows.astype(np.int64), m - 1 - LAG)
        out[f"lagged_{name}"] = fly_curve([_fly_predicted(cur, earlier)], [step], [lag_ids], dt)
    end = np.sign(np.cos(np.deg2rad(phi[:, -1])))
    start = np.sign(np.cos(np.deg2rad(before)))
    switched = end != start
    a_, nn = int(switched[pushed].sum()), int(pushed.sum())
    b_, mm = int(switched[~pushed].sum()), int((~pushed).sum())
    p = float(fisher_exact([[a_, nn - a_], [b_, mm - b_]], alternative="greater")[1]) if nn else 1.0
    out["switch"] = {"pushed": [a_, nn], "undisturbed": [b_, mm], "p": p}
    return out


def _fly_predicted(cur: Array, earlier: Array, bins: int = 18) -> Array:
    """The phase predicted from the one two frames earlier, the binned mean wrapped change added
    to the earlier phase, linear between bin centres around the circle."""
    edges = np.linspace(-180.0, 180.0, bins + 1)
    which = np.clip(np.digitize(earlier, edges) - 1, 0, bins - 1)
    change = dyn._wrap(cur - earlier)
    c = (edges[:-1] + edges[1:]) / 2
    move = np.array([change[which == b].mean() if (which == b).any() else np.nan
                     for b in range(bins)])  # fmt: skip
    ok = np.isfinite(move)
    if ok.sum() < 2:
        return earlier.copy()
    cc, mv = c[ok], move[ok]
    shift = np.interp(earlier, np.concatenate([cc - 360, cc, cc + 360]), np.tile(mv, 3))
    out: Array = dyn._wrap(earlier + shift)
    return out
