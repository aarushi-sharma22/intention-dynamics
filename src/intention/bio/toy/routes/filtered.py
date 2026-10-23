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
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import splev
from scipy.optimize import minimize, minimize_scalar

from intention.bio.toy.routes import projection, tuned

Array = npt.NDArray[np.float64]
BIN_S = projection.Settings().bin_s


@dataclass(frozen=True)
class Model:
    """A drift form under test, evaluable on any grid."""

    name: str  # "store", "single_well" or "cue_driven"
    tck: tuple[Array, Array, int] | None = None  # the store's spline
    lo: float = float("nan")
    hi: float = float("nan")
    k: float = float("nan")
    c: float = float("nan")

    @property
    def sided(self) -> bool:
        return self.name == "cue_driven"

    def drift(self, grid: Array, side: int) -> Array:
        if self.name == "store":
            assert self.tck is not None
            out: Array = np.asarray(splev(np.clip(grid, self.lo, self.hi), self.tck), dtype=float)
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


def log_likelihood(model: Model, trials: Trials) -> float:
    """The session's summed filter log-likelihood under ``model``."""
    total = 0.0
    sides = (1, -1) if model.sided else (0,)
    noise = np.full(trials.grid.shape, trials.sigma)
    for side in sides:
        step = tuned.transition(trials.grid, model.drift(trials.grid, side), noise, BIN_S)
        for emissions, owner in trials.groups:
            mine = owner == side if model.sided else np.ones(owner.size, dtype=bool)
            if mine.any():
                total += float(forward(emissions[mine], step).sum())
    return total


def score(models: dict[str, Model], trials: Trials) -> dict[str, Any]:
    """Each model's filter log-likelihood on the session's scored trials."""
    return {"session": trials.name, "sigma": trials.sigma, "pairs": trials.pairs,
            "trials": int(sum(o.size for _, o in trials.groups)),
            **{name: log_likelihood(m, trials) for name, m in models.items()}}  # fmt: skip


def pooled(model: Model, sessions: Sequence[Trials]) -> float:
    return float(sum(log_likelihood(model, t) for t in sessions))


def spline_model(beta: Array, lo: float, hi: float) -> Model:
    """The store as a cubic B-spline with coefficients ``beta`` on equally spaced knots over
    [lo, hi], held at its edges outside."""
    inner = np.linspace(lo, hi, beta.size - 2)
    knots = np.concatenate([[lo] * 3, inner, [hi] * 3])
    return Model("store", (knots, np.concatenate([beta, np.zeros(4)]), 3), lo, hi)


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
