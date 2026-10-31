"""The grid forward filter of D-144, the v2 instrument after the toy's stage 3 (#145, T-T22).

The measurement is modelled, not subtracted. For each trial the path likelihood is the forward
algorithm on the tuned decode's grid of 401 positions, rescaled so that the training trials end
at -1 and +1 (``routes.tuned``). The emission of a bin is the Poisson log-likelihood of its spike
counts at each grid position under the per-cell tuning curves, exactly as the decode computes it,
and is the same for every model. The transition from one 50 ms bin to the next is the Gaussian
step of the equation dz = f(z) dt + sigma dW with the drift f under test and the session's
multi-lag sigma held fixed, as in v1, integrated over each grid cell, the mass beyond the grid's
ends going to its end points (``tuned.transition``). A trial's score is the log-likelihood of its
later bins given its first, the sum over bins of the log of the predicted emission, which is the
filter's analogue of v1's pairs of consecutive bins, the first bin conditioned on.

The drift forms are v1's: the store's spline, shared across sessions and held at its range's
edges, single_well's -k z and cue_driven's -k (z - c side). In the cheap version all three are
fitted on the decoded pairs as the shared fit fits them (``routes.shared``) and only scored here.
In the full version each is fitted by maximising the pooled filter likelihood of the fitting
trials, the rivals over their one and two parameters and then the store over the coefficients of
a cubic B-spline on the decoded pairs' range, whose count is its penalty, started from the fitted
single_well's line.

After the monotone toy (T-T26) the comparison is of the number and kind of stable points, not of
drift formulas (D-148). All three models are cubic B-splines on the same knots, unpenalised and
fitted the same way, held to their shape class: the store free, single_well with coefficients that
never rise, so a drift that only decreases and has one stable point, and cue_driven one such drift
per cue side (``fit_shapes``). A model's effective degrees of freedom are its distinct coefficient
values, as for an isotonic fit, and the margin is reported raw and less the difference between
the store's and the rival's. The store holds single_well as a special case but not cue_driven,
whose drift differs by side.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.integrate import quad
from scipy.interpolate import splev
from scipy.optimize import minimize, minimize_scalar

from intention.bio.toy.routes import projection, tuned

Array = npt.NDArray[np.float64]
BIN_S = projection.Settings().bin_s


@dataclass(frozen=True)
class Model:
    """A drift form under test, evaluable on any grid."""

    name: str  # "store", "single_well" or "cue_driven"
    tck: tuple[Array, Array, int] | None = None  # a spline drift, the same for both sides
    lo: float = float("nan")
    hi: float = float("nan")
    k: float = float("nan")
    c: float = float("nan")
    by_side: tuple[tuple[Array, Array, int], tuple[Array, Array, int]] | None = None  # right, left

    @property
    def sided(self) -> bool:
        return self.name == "cue_driven"

    def drift(self, grid: Array, side: int) -> Array:
        tck = self.tck
        if self.by_side is not None:
            tck = self.by_side[0] if side == 1 else self.by_side[1]
        if tck is not None:
            out: Array = np.asarray(splev(np.clip(grid, self.lo, self.hi), tck), dtype=float)
            return out
        if self.name == "single_well":
            return -self.k * grid
        return -self.k * (grid - self.c * side)


def models_of(fit: projection.Fit) -> dict[str, Model]:
    """The three models of a shared fit on decoded pairs, the cheap version."""
    assert fit.spline is not None
    t, c, k = fit.spline._eval_args
    return {
        "store": Model("store", (np.asarray(t), np.asarray(c), int(k)), fit.lo, fit.hi),
        "single_well": Model("single_well", k=fit.single_k),
        "cue_driven": Model("cue_driven", k=fit.cue_k, c=fit.cue_c),
    }


def forward(loglik: npt.NDArray[np.floating[Any]], step: Array) -> Array:
    """Each trial's log-likelihood of its bins after the first given the first, shape (trials,),
    from emissions of shape (trials, bins, points) and the transition matrix ``step``."""
    e = np.asarray(loglik, dtype=float)
    top = e.max(axis=2, keepdims=True)
    weight = np.exp(e - top)
    alpha = weight[:, 0] / weight[:, 0].sum(axis=1, keepdims=True)
    out = np.zeros(e.shape[0])
    for t in range(1, e.shape[1]):
        joint = (alpha @ step) * weight[:, t]
        total = joint.sum(axis=1)
        out += np.log(np.maximum(total, 1e-300)) + top[:, t, 0]
        alpha = joint / np.maximum(total, 1e-300)[:, None]
    return out


@dataclass
class Trials:
    """One session's trials for the filter: the grid in rescaled units, the session's sigma, and
    groups of trials sharing their bins, each as emissions (trials, bins, points) and sides."""

    name: str
    grid: Array
    sigma: float
    groups: list[tuple[npt.NDArray[np.float32], npt.NDArray[np.int8]]] = field(default_factory=list)

    @property
    def pairs(self) -> int:
        return int(sum(e.shape[0] * (e.shape[1] - 1) for e, _ in self.groups))


def log_likelihood(model: Model, trials: Trials, only: int | None = None) -> float:
    """The session's summed filter log-likelihood under ``model``, over the trials of the cue
    side ``only`` when it is given."""
    total = 0.0
    sides = (1, -1) if model.sided or only is not None else (0,)
    if only is not None:
        sides = (only,)
    noise = np.full(trials.grid.shape, trials.sigma)
    for side in sides:
        step = tuned.transition(trials.grid, model.drift(trials.grid, side), noise, BIN_S)
        for emissions, owner in trials.groups:
            split = model.sided or only is not None
            mine = owner == side if split else np.ones(owner.size, dtype=bool)
            if mine.any():
                total += float(forward(emissions[mine], step).sum())
    return total


def score(models: dict[str, Model], trials: Trials) -> dict[str, Any]:
    """Each model's filter log-likelihood on the session's scored trials."""
    return {"session": trials.name, "sigma": trials.sigma, "pairs": trials.pairs,
            "trials": int(sum(o.size for _, o in trials.groups)),
            **{name: log_likelihood(m, trials) for name, m in models.items()}}  # fmt: skip


def pooled(model: Model, sessions: Sequence[Trials], only: int | None = None) -> float:
    return float(sum(log_likelihood(model, t, only) for t in sessions))


def spline_tck(beta: Array, lo: float, hi: float) -> tuple[Array, Array, int]:
    """A cubic B-spline with coefficients ``beta`` on equally spaced knots over [lo, hi]."""
    inner = np.linspace(lo, hi, beta.size - 2)
    knots = np.concatenate([[lo] * 3, inner, [hi] * 3])
    return knots, np.concatenate([beta, np.zeros(4)]), 3


def spline_model(beta: Array, lo: float, hi: float, name: str = "store") -> Model:
    """A drift that is the cubic B-spline with coefficients ``beta`` on equally spaced knots
    over [lo, hi], held at its edges outside."""
    return Model(name, spline_tck(beta, lo, hi), lo, hi)


def fit_store(
    sessions: Sequence[Trials],
    start: Model,
    coefficients: int,
    *,
    lo: float,
    hi: float,
    max_evaluations: int = 4000,
) -> tuple[Model, dict[str, Any]]:
    """The store maximising the pooled filter likelihood over ``coefficients`` B-spline
    coefficients on [lo, hi], started from the least-squares fit of ``start``'s drift there.
    Started from the fitted single_well, whose line the spline holds exactly, the store begins
    no worse than that rival."""
    probe = np.linspace(lo, hi, 200)
    design = np.column_stack([
        np.asarray(splev(probe, spline_model(np.eye(coefficients)[j], lo, hi).tck), dtype=float)
        for j in range(coefficients)
    ])  # fmt: skip
    beta0, *_ = np.linalg.lstsq(design, start.drift(probe, 0), rcond=None)
    evaluations = 0

    def loss(beta: Array) -> float:
        nonlocal evaluations
        evaluations += 1
        return -pooled(spline_model(beta, lo, hi), sessions)

    result = minimize(loss, beta0, method="L-BFGS-B",
                      options={"maxfun": max_evaluations})  # fmt: skip
    return spline_model(result.x, lo, hi), {
        "coefficients": coefficients, "log_likelihood": -float(result.fun),
        "evaluations": evaluations, "converged": bool(result.success),
        "message": str(result.message),
    }  # fmt: skip


def fit_rivals(
    sessions: Sequence[Trials], start: dict[str, Model]
) -> tuple[dict[str, Model], dict[str, Any]]:
    """single_well's k and cue_driven's k and c maximising the pooled filter likelihood."""
    k0 = start["single_well"].k
    bounds = (min(0.0, k0) - 1.0, max(k0, 1.0) * 3)
    one = minimize_scalar(lambda k: -pooled(Model("single_well", k=k), sessions),
                          bounds=bounds, method="bounded")  # fmt: skip
    cue = start["cue_driven"]
    two = minimize(lambda x: -pooled(Model("cue_driven", k=x[0], c=x[1]), sessions),
                   np.array([cue.k, cue.c]), method="Nelder-Mead")  # fmt: skip
    models = {"single_well": Model("single_well", k=float(one.x)),
              "cue_driven": Model("cue_driven", k=float(two.x[0]), c=float(two.x[1]))}  # fmt: skip
    return models, {"single_well": {"k": float(one.x), "log_likelihood": -float(one.fun)},
                    "cue_driven": {"k": float(two.x[0]), "c": float(two.x[1]),
                                   "log_likelihood": -float(two.fun)}}  # fmt: skip


# --- the shape classes of D-148 ------------------------------------------------------------

RESAMPLES = 1000
LEVEL = 0.95


def _nearest(drift: Any, lo: float, hi: float, coefficients: int) -> Array:
    """The B-spline coefficients whose curve is nearest ``drift`` on [lo, hi], by least squares."""
    probe = np.linspace(lo, hi, 200)
    design = np.column_stack([
        np.asarray(splev(probe, spline_tck(np.eye(coefficients)[j], lo, hi)), dtype=float)
        for j in range(coefficients)
    ])  # fmt: skip
    beta, *_ = np.linalg.lstsq(design, drift(probe), rcond=None)
    out: Array = beta
    return out


def falling(x: Array) -> Array:
    """Coefficients that never rise: the first, then each the last less a step of at least zero.
    A B-spline whose coefficients never rise only decreases, so it has at most one zero."""
    out: Array = x[0] - np.concatenate([[0.0], np.cumsum(x[1:])])
    return out


def blocks(x: Array) -> int:
    """The effective degrees of freedom of a falling fit: its distinct coefficient values, one
    plus the steps not held at zero, as for an isotonic fit (Meyer and Woodroofe 2000)."""
    scale = max(1.0, float(np.abs(falling(x)).max()))
    return 1 + int(np.sum(x[1:] > 1e-8 * scale))


def fit_shapes(
    sessions: Sequence[Trials],
    coefficients: int,
    *,
    lo: float,
    hi: float,
    line_k: float,
    max_evaluations: int = 4000,
) -> tuple[dict[str, Model], dict[str, Any]]:
    """D-148's three models on the same knots, each maximising the pooled filter likelihood of
    the fitting trials: single_well with coefficients that never rise, started from the fitted
    line -k z, cue_driven one such spline per cue side, each fitted on its side's trials from
    single_well's, and the store free, started from single_well's, which it holds as a special
    case, so that the store begins no worse."""
    k = coefficients
    bounds = [(None, None)] + [(0.0, None)] * (k - 1)
    options = {"maxfun": max_evaluations}
    start = _nearest(lambda z: -line_k * z, lo, hi, k)
    x0 = np.concatenate([[start[0]], np.maximum(-np.diff(start), 0.0)])

    def single(x: Array) -> float:
        return -pooled(spline_model(falling(x), lo, hi, "single_well"), sessions)

    one = minimize(single, x0, method="L-BFGS-B", bounds=bounds, options=options)
    sides = []
    for side in (1, -1):

        def mine(x: Array, side: int = side) -> float:
            return -pooled(spline_model(falling(x), lo, hi, "single_well"), sessions, only=side)

        sides.append(minimize(mine, one.x, method="L-BFGS-B", bounds=bounds, options=options))

    def free(beta: Array) -> float:
        return -pooled(spline_model(beta, lo, hi), sessions)

    store = minimize(free, falling(one.x), method="L-BFGS-B", options=options)
    models = {
        "store": spline_model(store.x, lo, hi),
        "single_well": spline_model(falling(one.x), lo, hi, "single_well"),
        "cue_driven": Model("cue_driven", lo=lo, hi=hi,
                            by_side=(spline_tck(falling(sides[0].x), lo, hi),
                                     spline_tck(falling(sides[1].x), lo, hi))),
    }  # fmt: skip
    info = {
        "edf": {"store": k, "single_well": blocks(one.x),
                "cue_driven": blocks(sides[0].x) + blocks(sides[1].x)},
        "log_likelihood": {"store": -float(store.fun), "single_well": -float(one.fun),
                           "cue_driven": -float(sides[0].fun + sides[1].fun)},
        "evaluations": {"store": int(store.nfev), "single_well": int(one.nfev),
                        "cue_driven": int(sides[0].nfev + sides[1].nfev)},
        "converged": {"store": bool(store.success), "single_well": bool(one.success),
                      "cue_driven": bool(sides[0].success and sides[1].success)},
        "coefficients": {"store": store.x.tolist(), "single_well": falling(one.x).tolist(),
                         "cue_driven right": falling(sides[0].x).tolist(),
                         "cue_driven left": falling(sides[1].x).tolist()},
        "fixed_points": {name: fixed_points(m, lo, hi) for name, m in models.items()},
        "store_slope_turns": slope_turns(models["store"], lo, hi),
    }  # fmt: skip
    return models, info


def fixed_points(model: Model, lo: float, hi: float) -> dict[str, list[float]]:
    """The fitted drift's zeros on [lo, hi]: stable where it falls through zero and unstable
    where it rises, for each cue side when the model has one drift per side."""
    z = np.linspace(lo, hi, 4001)
    out: dict[str, list[float]] = {}
    for label, side in (("right", 1), ("left", -1)) if model.sided else (("both", 1),):
        d = model.drift(z, side)
        cross = np.flatnonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0)
        out[f"{label} stable"] = [float(z[i]) for i in cross if d[i] > 0]
        out[f"{label} unstable"] = [float(z[i]) for i in cross if d[i] < 0]
    return out


def margins(
    scored: Sequence[dict[str, Any]], penalty: dict[str, float], seed: int
) -> dict[str, Any]:
    """The store's pooled margin over each rival less ``penalty`` for that rival, with its 95%
    percentile interval over 1,000 resamples of sessions, the fit held fixed."""
    draws = np.random.default_rng(seed).integers(0, len(scored), size=(RESAMPLES, len(scored)))
    lo_q, hi_q = 100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2
    out: dict[str, Any] = {"sessions": len(scored), "penalty": dict(penalty)}
    for rival, cost in penalty.items():
        term = np.array([s["store"] - s[rival] for s in scored])
        sums = term[draws].sum(axis=1) - cost
        lo, hi = np.percentile(sums, [lo_q, hi_q])
        out[rival] = {"margin": float(term.sum() - cost), "interval": [float(lo), float(hi)]}
    best = min(penalty, key=lambda r: out[r]["margin"])
    out["best_rival"] = best
    out["clear_of_zero"] = out[best]["interval"][0] > 0
    return out


# --- the pass rule (D-152) -----------------------------------------------------------------


def slope_turns(model: Model, lo: float, hi: float) -> int:
    """How often the spline's slope changes sign inside [lo, hi], a diagnostic for the report
    and not for the rule: a plateau or a bend that adds no well shows as turns with no new
    stable point."""
    if model.tck is None:
        return 0
    z = np.linspace(lo, hi, 4001)
    slope = np.asarray(splev(z, model.tck, der=1), dtype=float)
    signs = np.sign(slope[np.abs(slope) > 1e-9 * max(1.0, float(np.abs(slope).max()))])
    return int(np.sum(signs[1:] != signs[:-1]))


def two_wells(points: dict[str, list[float]]) -> bool:
    """Whether a side-blind fit holds exactly two stable points with one unstable point between
    them, all inside its binned range, where ``fixed_points`` searches."""
    stable, unstable = sorted(points["both stable"]), points["both unstable"]
    return len(stable) == 2 and len(unstable) == 1 and stable[0] < unstable[0] < stable[1]


def data_both_sides(
    points: dict[str, list[float]], bins: tuple[npt.ArrayLike, npt.ArrayLike], min_pairs: int = 20
) -> bool:
    """D-155: each stable point has binned data on both sides within the range, a populated bin,
    of at least ``min_pairs`` pairs as the binned fit keeps, centred below it and one above. A
    well has data on both sides, and a wall at the edge of the range on one side only."""
    centres, pairs = (np.asarray(x, dtype=float) for x in bins)
    kept = centres[pairs >= min_pairs]
    return all(bool(np.any(kept < s) and np.any(kept > s)) for s in points["both stable"])


def store_passes(
    margins: dict[str, Any],
    points: dict[str, list[float]],
    bins: tuple[npt.ArrayLike, npt.ArrayLike] | None = None,
) -> dict[str, bool]:
    """The store passes only on both counts (D-152): its penalised margin clear of zero against
    every rival (D-153), and its fit holding two stable points with one unstable point between,
    each stable point with binned data on both sides when ``bins`` are given (D-155)."""
    rivals = [r for r in ("single_well", "cue_driven") if r in margins]
    clear = all(margins[r]["interval"][0] > 0 for r in rivals)
    wells = two_wells(points)
    sides = True if bins is None else data_both_sides(points, bins)
    return {"clear_of_zero": clear, "two_wells": wells, "data_both_sides": sides,
            "passes": clear and wells and sides}  # fmt: skip


def plan_landscape(
    model: Model, lo: float, hi: float, near: tuple[float, float]
) -> dict[str, float] | None:
    """The plan's two wells, the stable points nearest ``near``, the one unstable point between
    them, and each well's depth, the rise of U = -integral of the drift from the well to that
    point. None when the fit holds no such pair with a single unstable point between."""
    points = fixed_points(model, lo, hi)
    stable, unstable = points["both stable"], points["both unstable"]
    if len(stable) < 2:
        return None
    left = min(stable, key=lambda s: abs(s - near[0]))
    right = min(stable, key=lambda s: abs(s - near[1]))
    between = [u for u in unstable if left < u < right]
    if not left < right or len(between) != 1:
        return None
    hill = between[0]

    def rise(start: float) -> float:
        value, _ = quad(lambda z: -float(model.drift(np.array([z]), 0)[0]), start, hill, limit=200)
        return float(value)

    return {"left": left, "right": right, "hill": hill,
            "depth_left": rise(left), "depth_right": rise(right)}  # fmt: skip


def session_log_likelihoods(beta: Array, sessions: Sequence[Trials], lo: float, hi: float) -> Array:
    """Each session's filter log-likelihood under the store with coefficients ``beta``."""
    model = spline_model(beta, lo, hi)
    return np.array([log_likelihood(model, t) for t in sessions])


def session_gradients(
    beta: Array, sessions: Sequence[Trials], lo: float, hi: float, step: float = 1e-3
) -> Array:
    """Each session's gradient of its log-likelihood in the store's coefficients at ``beta``, by
    central differences, one row per session."""
    k = beta.size
    out = np.empty((len(sessions), k))
    for j in range(k):
        e = np.eye(k)[j] * step
        up = session_log_likelihoods(beta + e, sessions, lo, hi)
        down = session_log_likelihoods(beta - e, sessions, lo, hi)
        out[:, j] = (up - down) / (2 * step)
    return out


def pooled_hessian(
    beta: Array, sessions: Sequence[Trials], lo: float, hi: float, step: float = 1e-3
) -> Array:
    """The pooled log-likelihood's second derivatives in the store's coefficients at ``beta``,
    by central differences of its values."""
    k = beta.size

    def f(x: Array) -> float:
        return float(session_log_likelihoods(x, sessions, lo, hi).sum())

    e = np.eye(k) * step
    centre = f(beta)
    h = np.empty((k, k))
    for i in range(k):
        h[i, i] = (f(beta + 2 * e[i]) - 2 * centre + f(beta - 2 * e[i])) / (4 * step**2)
        for j in range(i):
            h[i, j] = h[j, i] = (
                f(beta + e[i] + e[j]) - f(beta + e[i] - e[j])
                - f(beta - e[i] + e[j]) + f(beta - e[i] - e[j])
            ) / (4 * step**2)  # fmt: skip
    return h


def one_step_resamples(
    beta: Array, gradients: Array, hessian: Array, counts: npt.ArrayLike
) -> Array:
    """A session bootstrap with each resample's refit replaced by one Newton step from the fit:
    for each row of ``counts``, how many times each session is drawn, the coefficients
    beta - H^-1 sum over sessions of (count - 1) times the session's gradient."""
    weights = np.asarray(counts, dtype=float) - 1.0
    steps = np.linalg.solve(hessian, (weights @ gradients).T).T
    out: Array = beta[None, :] - steps
    return out
