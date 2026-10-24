"""The shared-landscape instrument of D-132 (ruling 1 on #138), the v2 route (#145).

One drift is fitted across sessions, in rescaled units where each session's training trials end
at -1 and +1, and each session keeps its own sigma and reading error R from the multi-lag line
through lags 1 to 8 on its undisturbed drift trials' bins in the last 600 ms of the delay (D-125).
The pairs are the recovery phases of every session's fit-half silenced trials, from the first bin
that starts at or after light off to the go cue, and, at weight w, the undisturbed drift trials'
consecutive bins in the last 600 ms of the delay (D-133). Each pair also carries the inverse of
its session's step variance, sigma^2 dt + 2R, the variance the path score gives it, so that the
fit and the score weigh a session alike.

The pairs are binned by start position into 25 equal-width bins across the 1st to 99th
percentile, a bin with fewer than 20 pairs being dropped, and each bin's drift is the weighted
mean step over dt, with its standard error from the same weights and variances. A cubic smoothing
spline through the bins' drifts, weighted by the inverse standard errors with the smoothing factor
equal to the number of bins, is the store, as in v1 (``routes.projection``), and its effective
degrees of freedom are the one penalty of the nested comparison (D-116). single_well is one drift
-k z and cue_driven one drift -k (z - c side), each by weighted least squares on the same pairs.

The score is v1's: on each session's score-half silenced trials, the bins in the last 600 ms of
the delay from light off, every pair of consecutive bins scored by its Gaussian density with mean
z + f(z) dt and the session's variance (D-115, D-120). The margin over single_well is the summed
log-likelihood difference less the store's effective degrees of freedom, paid once, and over
cue_driven the plain difference. Intervals are 95% percentile intervals over 1,000 resamples of
sessions, the fit held fixed, as v1's were.

With ``blur``, each session's blur pull, the pull reading error alone gives, (R / Var z) (z - mean
z) per bin with Var z and mean z over the session's own fitting pairs (Amendment 2), is added back
to every fitting step and given to every model when scoring, so that no model can win by
absorbing it. It is a check on the instrument, not the instrument (T-T22).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import UnivariateSpline

from intention.bio.toy import ablation, predict
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]
SETTINGS = projection.Settings()
RESAMPLES = 1000
LEVEL = 0.95


@dataclass(frozen=True)
class Paths:
    """One session's positions and what the shared fit and its score read of them."""

    name: str
    z: Array  # trials x bins, in rescaled units
    side: npt.NDArray[np.int8]
    drift_trials: npt.NDArray[np.int64]
    fit_rows: npt.NDArray[np.int64]
    score_rows: npt.NDArray[np.int64]
    off: float  # light off, from sample onset
    starts: Array
    window: npt.NDArray[np.bool_]
    go: float
    sigma: float
    R: float
    offs: dict[int, float] | None = None  # light off per fit row, from sample onset, for real data

    @property
    def variance(self) -> float:
        return self.sigma**2 * SETTINGS.bin_s + 2 * self.R


def noise(
    z: Array, drift_trials: npt.NDArray[np.int64], window: npt.NDArray[np.bool_], starts: Array
) -> dict[str, Any]:
    """The multi-lag line on the undisturbed drift trials' bins in the last 600 ms."""
    usable = projection.fitting_bins(z.shape, drift_trials, window, starts, None)
    return projection.multi_lag_noise(z, usable, bin_s=SETTINGS.bin_s)


def pairs(
    p: Paths, w: float, blur: tuple[float, float] | None = None
) -> tuple[Array, Array, npt.NDArray[np.int8], Array, Array]:
    """(start, step, side, weight, variance) of every pair the session gives the fit: the
    recovery pairs at weight one and the undisturbed pairs at weight ``w``, each over the
    session's step variance. With ``blur``, the session's (pull, mean), the blur pull is added
    back to each step."""
    bin_s = SETTINGS.bin_s
    offs = p.offs if p.offs is not None else {int(r): p.off for r in p.fit_rows}
    now, step, owner = projection._recovery_pairs(
        p.z, p.side, offs, starts=p.starts, bin_s=bin_s, go=p.go
    )
    weight = np.ones(now.size)
    if w > 0:
        cols = np.flatnonzero(p.window)
        rows = np.ix_(p.drift_trials, cols[:-1])
        after = np.ix_(p.drift_trials, cols[1:])
        extra = p.z[rows].ravel()
        now = np.concatenate([now, extra])
        step = np.concatenate([step, (p.z[after] - p.z[rows]).ravel()])
        owner = np.concatenate([owner, np.repeat(p.side[p.drift_trials], cols.size - 1)])
        weight = np.concatenate([weight, np.full(extra.size, w)])
    variance = np.full(now.size, p.variance)
    if blur is not None:
        pull, middle = blur
        step = step + pull * (now - middle)
    return now, step, owner.astype(np.int8), weight / variance, variance


def blur_pull(p: Paths, w: float) -> tuple[float, float]:
    """The session's blur pull per bin, R / Var z, and the mean start position, over its own
    fitting pairs."""
    now, *_ = pairs(p, w)
    return p.R / float(np.var(now, ddof=1)), float(np.mean(now))


def fit(sessions: Sequence[Paths], w: float, blur: bool = False) -> projection.Fit:
    """The shared store and both rivals on every session's pairs, with each session's blur pull
    added back when ``blur``."""
    st = SETTINGS
    parts = [pairs(p, w, blur_pull(p, w) if blur else None) for p in sessions]
    now, step, side, weight, variance = (np.concatenate(x) for x in zip(*parts, strict=True))
    if now.size < st.min_pairs:
        return projection.Fit(st, failure="too few pairs")
    velocity = step / st.bin_s
    lo_q, hi_q = np.percentile(now, [1, 99])
    edges = np.linspace(lo_q, hi_q, st.bins + 1)
    which = np.clip(np.digitize(now, edges) - 1, 0, st.bins - 1)
    inside = (now >= lo_q) & (now <= hi_q)
    rows = []
    for k in range(st.bins):
        mine = inside & (which == k)
        if mine.sum() < st.min_pairs:
            continue
        wk, total = weight[mine], weight[mine].sum()
        drift = float(np.sum(wk * velocity[mine]) / total)
        error = float(np.sqrt(np.sum(wk**2 * variance[mine])) / total) / st.bin_s
        rows.append(((edges[k] + edges[k + 1]) / 2, drift, error, int(mine.sum())))
    common: dict[str, Any] = {
        "single_k": -float(np.sum(weight * now * velocity) / np.sum(weight * now**2)),
        **_cue_well(now, velocity, side, weight),
        "recovery_pairs": int(sum(p[0].size for p in parts)),
    }
    if len(rows) < 4:
        return projection.Fit(st, failure="too few bins", **common)
    c, d, e, n = (np.asarray(v, dtype=float) for v in zip(*rows, strict=True))
    spline = UnivariateSpline(c, d, w=1.0 / e, k=3, s=float(c.size))
    lo, hi = float(c[0]), float(c[-1])
    stable, ridges = projection._crossings(spline, lo, hi, st.grid)
    edge = spline(np.array([lo, hi]))
    walls = tuple(v for v, f in ((lo, edge[0]), (hi, edge[1])) if (f < 0 if v == lo else f > 0))
    return projection.Fit(
        st, spline=spline, spline_weights=1.0 / e, centres=c, drift=d, noise=e,
        pairs=n.astype(np.int64), lo=lo, hi=hi, stable=stable, ridges=ridges, wall_bowls=walls,
        **common,
    )  # fmt: skip


def _cue_well(
    now: Array, velocity: Array, side: npt.NDArray[np.int8], weight: Array
) -> dict[str, float]:
    """cue_driven's k and c by weighted least squares, velocity = -k z + k c side."""
    root = np.sqrt(weight)
    design = np.column_stack([now, side.astype(float)]) * root[:, None]
    (a, b), *_ = np.linalg.lstsq(design, velocity * root, rcond=None)
    k = -float(a)
    return {"cue_k": k, "cue_c": float(b) / k if k != 0 else float("nan")}


def score(
    store: projection.Fit, p: Paths, blur: tuple[float, float] | None = None
) -> dict[str, Any]:
    """Each model's path log-likelihood on the session's score half, every model given the
    session's blur pull when ``blur`` holds it."""
    rows = p.score_rows
    usable = p.window[None, :] & (p.starts[None, :] >= p.off - 1e-9)
    usable = np.repeat(usable, rows.size, axis=0)
    out: dict[str, Any] = {"session": p.name, "sigma": p.sigma, "R": p.R, "trials": int(rows.size)}
    for model in predict.MODELS:
        drift, _ = predict.model_of(store, model)
        if blur is not None:
            drift = _blurred(drift, *blur)
        ll, n = ablation.path_log_likelihood(
            p.z[rows], usable, side=p.side[rows], drift=drift, variance=p.variance,
            bin_s=SETTINGS.bin_s,
        )  # fmt: skip
        out[model] = ll
        out["pairs"] = n
    return out


def _blurred(drift: predict.Drift, pull: float, middle: float) -> predict.Drift:
    def out(z: Array, side: npt.NDArray[np.int8]) -> Array:
        moved: Array = drift(z, side) - pull / SETTINGS.bin_s * (z - middle)
        return moved

    return out


def margins(scored: Sequence[dict[str, Any]], edf: float, seed: int) -> dict[str, Any]:
    """The pooled margins over each rival with their intervals, the likelihood ratio over
    single_well and the penalty apart, and the best rival, the one with the smaller margin."""
    terms = {
        "single_well": np.array([s["store"] - s["single_well"] for s in scored]),
        "cue_driven": np.array([s["store"] - s["cue_driven"] for s in scored]),
    }
    penalty = {"single_well": edf, "cue_driven": 0.0}
    draws = np.random.default_rng(seed).integers(0, len(scored), size=(RESAMPLES, len(scored)))
    lo_q, hi_q = 100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2
    out: dict[str, Any] = {
        "sessions": len(scored),
        "trials": int(sum(s["trials"] for s in scored)),
        "likelihood_ratio_single_well": float(terms["single_well"].sum()),
        "penalty": float(edf),
    }
    for rival, term in terms.items():
        sums = term[draws].sum(axis=1) - penalty[rival]
        lo, hi = np.percentile(sums, [lo_q, hi_q])
        out[rival] = {"margin": float(term.sum() - penalty[rival]),
                      "interval": [float(lo), float(hi)]}  # fmt: skip
    best = min(terms, key=lambda r: out[r]["margin"])
    out["best_rival"] = best
    out["clear_of_zero"] = out[best]["interval"][0] > 0
    return out


def run(sessions: Sequence[Paths], w: float, seed: int, blur: bool = False) -> dict[str, Any]:
    """The shared fit on ``sessions`` at weight ``w``, each session scored, and the margins, with
    every session's blur pull given to every model when ``blur``."""
    store = fit(sessions, w, blur)
    if not store.ok:
        return {"failure": store.failure, "sessions": len(sessions)}
    edf = float(projection.spline_edf(store))
    scored = [score(store, p, blur_pull(p, w) if blur else None) for p in sessions]
    return {
        "w": w,
        "blur": blur,
        "edf": edf,
        "range": [store.lo, store.hi],
        "stable": list(store.stable),
        "ridges": list(store.ridges),
        "wall_bowls": list(store.wall_bowls),
        "single_k": store.single_k,
        "cue_k": store.cue_k,
        "cue_c": store.cue_c,
        "recovery_pairs": store.recovery_pairs,
        "bins": {"centres": store.centres.tolist(), "drift": store.drift.tolist()},
        "margins": margins(scored, edf, seed),
        "scored": scored,
    }


def entry_curve(
    sessions: Sequence[Paths], w: float, seed: int, first: int = 5
) -> list[dict[str, Any]]:
    """The pooled margin as sessions enter in order of R, sharpest first, refitted at each count
    from ``first`` on (ruling 5, D-136)."""
    ordered = sorted(sessions, key=lambda p: p.R)
    out = []
    for n in range(first, len(ordered) + 1):
        result = run(ordered[:n], w, seed)
        m = result.get("margins", {})
        out.append({
            "sessions": n,
            "R": ordered[n - 1].R,
            "added": ordered[n - 1].name,
            "failure": result.get("failure", ""),
            "trials": m.get("trials"),
            "best_rival": m.get("best_rival"),
            **{r: m.get(r) for r in ("single_well", "cue_driven")},
        })  # fmt: skip
    return out


def entry_value(curve: Sequence[dict[str, Any]]) -> dict[str, Any] | None:
    """The R above which adding sessions lowers the best rival's lower bound: the R of the session
    whose entry gives the highest lower bound."""
    good = [c for c in curve if not c["failure"]]
    if not good:
        return None
    best = max(good, key=lambda c: c[c["best_rival"]]["interval"][0])
    return {"R": best["R"], "sessions": best["sessions"],
            "lower_bound": best[best["best_rival"]]["interval"][0]}  # fmt: skip
