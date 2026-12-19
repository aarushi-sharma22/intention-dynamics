"""Parametric drift models fitted as a latent state seen through a noisy readout (D-421,
`prereg/bio_dynamics_law.md`, section "Parametric dynamics").

Three drifts, flat, one well and two wells, each with at most three parameters and a readout
noise R. The likelihood is the forward pass of a filter on a fixed grid of states: the step from a
grid point is normal (wrapped on the fly's circle) about the Euler step, with variance
sigma^2 dt plus a quarter of the grid step squared, and the reading about the state is normal with
variance R in the mouse and von Mises with concentration 1/R in the fly. A sequence's likelihood is
that of its readings after the first, given the first. Each model is fitted on a fit half by
maximum likelihood, with exact gradients through the filter, and compared on a test half by the
per-sequence difference in log likelihood, one model beating another when the 95% t interval
over sequences lies above zero.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import torch
from scipy.optimize import minimize
from scipy.stats import t as student_t

Array = npt.NDArray[np.float64]
Tensor = torch.Tensor
MODELS = ("flat", "one", "two")
LEVEL = 0.95
K_STARTS = (0.5, 2.0)
A_STARTS = (0.7, 1.2)
POSITIVE = {"k", "a", "sigma", "r", "g"}
CHUNK = 256  # sequences sorted by length and padded in groups of this many


@dataclass(frozen=True)
class Space:
    """Where the state lives: its grid, its period (None on the line, 360 on the fly's circle,
    in degrees) and the time step in seconds."""

    grid: Array
    period: float | None
    dt: float

    @property
    def step(self) -> float:
        return float(self.grid[1] - self.grid[0])


def mouse_space(dt: float = 0.05) -> Space:
    grid: Array = np.round(np.arange(-3.0, 3.0 + 1e-9, 0.03), 10).astype(np.float64)
    return Space(grid, None, dt)


def fly_space(dt: float) -> Space:
    grid: Array = (np.arange(120) * 3.0 - 180.0).astype(np.float64)
    return Space(grid, 360.0, dt)


def names(model: str, space: Space) -> tuple[str, ...]:
    """The model's parameters in order, the readout noise last."""
    if model == "flat":
        return ("sigma", "r")
    if model == "one" or space.period is not None:
        return ("k", "c", "sigma", "r")
    return ("k", "a", "sigma", "r")


def _wrap(d: Any, period: float | None) -> Any:
    if period is None:
        return d
    return (np.asarray(d) + period / 2) % period - period / 2


def drift(model: str, p: dict[str, float], x: Array, space: Space) -> Array:
    """The drift at ``x``, in the state's units per second."""
    with torch.no_grad():
        got = _drift_t(model, {k: _t(v) for k, v in p.items()}, _t(x), space)
    out: Array = got.numpy()
    return out


# --- the filter ---------------------------------------------------------------------------------


def _t(v: Any) -> Tensor:
    return torch.as_tensor(v, dtype=torch.float64)


def _drift_t(model: str, p: dict[str, Tensor], x: Tensor, space: Space) -> Tensor:
    if model == "flat":
        return torch.zeros_like(x)
    if space.period is None:
        if model == "one":
            return -p["k"] * (x - p["c"])
        return 0.5 * p["k"] * x * (1.0 - x**2 / p["a"] ** 2)
    rad = (x - p["c"]) * (np.pi / 180.0)
    deg = 180.0 / np.pi
    if model == "one":
        return -p["k"] * deg * torch.sin(rad)
    return -0.5 * p["k"] * deg * torch.sin(2.0 * rad)


def _transition_t(model: str, p: dict[str, Tensor], space: Space, x: Tensor) -> Tensor:
    mean = x + _drift_t(model, p, x, space) * space.dt
    var = p["sigma"] ** 2 * space.dt + space.step**2 / 4.0
    d = x[None, :] - mean[:, None]
    if space.period is not None:
        d = torch.remainder(d + space.period / 2, space.period) - space.period / 2
    return torch.softmax(-(d**2) / (2.0 * var), dim=1)


def transition(model: str, p: dict[str, float], space: Space) -> Array:
    """The step's probabilities from each grid point (rows) to each grid point (columns)."""
    tp = {k: _t(v) for k, v in p.items()}
    out: Array = _transition_t(model, tp, space, _t(space.grid)).numpy()
    return out


def _emission_t(y: Tensor, gain: Tensor, r: Tensor, space: Space, x: Tensor
                ) -> tuple[Tensor, Tensor]:  # fmt: skip
    """The readings' likelihood at every grid point over its largest value (n x grid), and the
    log of that largest value (n)."""
    if space.period is None:
        d = y[:, None] - gain * x[None, :]
        q = d**2 / (2.0 * r)
        qmin = q.min(dim=1).values
        return torch.exp(qmin[:, None] - q), -qmin - 0.5 * torch.log(2.0 * np.pi * r)
    kappa = 1.0 / r
    d = (y[:, None] - x[None, :]) * (np.pi / 180.0)
    # log I0(kappa) is log(i0e(kappa)) + kappa, and the largest cosine is close to 1
    log_norm = np.log(2.0 * np.pi) + torch.log(torch.special.i0e(kappa)) + kappa
    return torch.exp(kappa * (torch.cos(d) - 1.0)), (kappa - log_norm).expand(y.shape[0])


@dataclass(frozen=True)
class Seqs:
    """Sequences sorted by length and padded with NaN in chunks, with each sorted row's place in
    the original order."""

    chunks: tuple[Tensor, ...]
    order: npt.NDArray[np.int64]
    lengths: npt.NDArray[np.int64]

    @property
    def n(self) -> int:
        return int(self.order.size)


def batch(seqs: Sequence[Array], size: int = CHUNK) -> Seqs:
    lengths = np.array([s.size for s in seqs], dtype=np.int64)
    order = np.argsort(lengths, kind="stable").astype(np.int64)
    chunks = []
    for a in range(0, order.size, size):
        rows = order[a : a + size]
        m = int(lengths[rows].max())
        block = np.full((rows.size, m), np.nan)
        for i, r in enumerate(rows):
            block[i, : lengths[r]] = seqs[r]
        chunks.append(_t(block))
    return Seqs(tuple(chunks), order, lengths)


def _as_seqs(seqs: Seqs | Sequence[Array]) -> Seqs:
    return seqs if isinstance(seqs, Seqs) else batch(seqs)


def _forward(trans: Tensor, ys: Tensor, gain: Tensor, r: Tensor, *, space: Space, x: Tensor
             ) -> Tensor:  # fmt: skip
    n, m = ys.shape
    out = torch.zeros(n, dtype=torch.float64)
    if m < 2:
        return out
    live = torch.isfinite(ys)
    y = torch.nan_to_num(ys)
    e, _ = _emission_t(y[:, 0], gain, r, space, x)
    alpha = e / e.sum(dim=1, keepdim=True)
    for t in range(1, m):
        on = live[:, t]
        if not bool(on.any()):
            break
        pred = alpha @ trans
        e, top = _emission_t(y[:, t], gain, r, space, x)
        if not bool(on.all()):
            e = torch.where(on[:, None], e, torch.ones_like(e))
            top = torch.where(on, top, torch.zeros_like(top))
        joint = pred * e
        c = joint.sum(dim=1)
        out = out + torch.log(c) + top
        alpha = joint / c[:, None]
    return out


def loglik_t(model: str, p: dict[str, Tensor], seqs: Seqs, space: Space,
             gain: Tensor | float = 1.0) -> Tensor:  # fmt: skip
    """Each sequence's log likelihood of its readings after the first, given the first, in the
    original order, as a tensor that carries gradients to ``p`` and ``gain``."""
    g = gain if isinstance(gain, Tensor) else _t(gain)
    x = _t(space.grid)
    trans = _transition_t(model, p, space, x)
    got = torch.cat([_forward(trans, c, g, p["r"], space=space, x=x) for c in seqs.chunks])
    out = torch.empty_like(got)
    out[torch.as_tensor(seqs.order)] = got
    return out


def loglik(model: str, p: dict[str, float], seqs: Seqs | Sequence[Array], space: Space,
           gain: float = 1.0) -> Array:  # fmt: skip
    """Each sequence's log likelihood of its readings after the first, given the first."""
    with torch.no_grad():
        got = loglik_t(model, {k: _t(v) for k, v in p.items()}, _as_seqs(seqs), space, gain)
    out: Array = got.numpy()
    return out


Objective = Callable[[Array], tuple[float, Array]]


def _objective(loss_of: Callable[[dict[str, Tensor]], Tensor], keys: tuple[str, ...]
               ) -> Objective:  # fmt: skip
    """``loss_of`` over ``keys`` (on a log scale where positive) with its gradient, for scipy."""

    def f(theta: Array) -> tuple[float, Array]:
        th = torch.tensor(theta, dtype=torch.float64, requires_grad=True)
        p = {k: torch.exp(th[i]) if k in POSITIVE else th[i] for i, k in enumerate(keys)}
        loss = loss_of(p)
        if not bool(torch.isfinite(loss)):
            return 1e300, np.zeros_like(theta)
        loss.backward()  # type: ignore[no-untyped-call]
        assert th.grad is not None
        return float(loss.detach()), th.grad.numpy().astype(np.float64)

    return f


def _encode(p: dict[str, float], keys: tuple[str, ...]) -> Array:
    return np.array([np.log(p[k]) if k in POSITIVE else p[k] for k in keys], dtype=np.float64)


def _decode(theta: Array, keys: tuple[str, ...]) -> dict[str, float]:
    return {k: float(np.exp(v)) if k in POSITIVE else float(v)
            for k, v in zip(keys, theta, strict=True)}  # fmt: skip


def _maximise(f: Objective, x0: Array, maxiter: int = 200) -> tuple[Array, float, bool]:
    res = minimize(f, x0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter})
    return np.asarray(res.x, dtype=np.float64), -float(res.fun), bool(res.success)


# --- the fit and the call -----------------------------------------------------------------------


def _moments(seqs: Sequence[Array], space: Space) -> tuple[float, float]:
    """Starts for sigma and R from the one-step and two-step change variances."""
    d1 = np.concatenate([_wrap(np.diff(s), space.period) for s in seqs if s.size > 1])
    d2 = np.concatenate([_wrap(s[2:] - s[:-2], space.period) for s in seqs if s.size > 2])
    v1, v2 = float(np.var(d1)), float(np.var(d2))
    if space.period is not None:  # the readout noise in squared radians
        v1, v2 = v1 * (np.pi / 180) ** 2, v2 * (np.pi / 180) ** 2
    walk = max(v2 - v1, 0.1 * v1)
    r = max((2 * v1 - v2) / 2, 0.05 * v1)
    sigma = float(np.sqrt(walk / space.dt))
    if space.period is not None:
        sigma = float(np.rad2deg(sigma))
    return sigma, float(r)


def starts(model: str, seqs: Sequence[Array], space: Space) -> list[dict[str, float]]:
    """The prereg's fixed starts."""
    sigma, r = _moments(seqs, space)
    base = {"sigma": sigma, "r": r}
    if model == "flat":
        return [base]
    if space.period is None:
        if model == "one":
            return [base | {"k": k, "c": 0.0} for k in K_STARTS]
        return [base | {"k": k, "a": a} for k in K_STARTS for a in A_STARTS]
    rad = np.deg2rad(np.concatenate(list(seqs)))
    mean = float(np.rad2deg(np.arctan2(np.sin(rad).mean(), np.cos(rad).mean())))
    cs = [mean] if model == "one" else [mean, mean + 90.0]
    return [base | {"k": k, "c": c} for k in K_STARTS for c in cs]


@dataclass(frozen=True)
class Fit:
    model: str
    params: dict[str, float]
    loglik: float
    converged: bool


def fit(model: str, seqs: Sequence[Array], space: Space) -> Fit:
    """Maximum likelihood from the fixed starts, the best start kept."""
    keys = names(model, space)
    s = batch(seqs)
    f = _objective(lambda p: -loglik_t(model, p, s, space).sum(), keys)
    best: Fit | None = None
    for p0 in starts(model, seqs, space):
        theta, ll, ok = _maximise(f, _encode(p0, keys))
        got = Fit(model, _decode(theta, keys), ll, ok)
        if best is None or got.loglik > best.loglik:
            best = got
    assert best is not None
    return best


def beats(diff: Array, level: float = LEVEL) -> dict[str, Any]:
    """Whether the t interval over sequences of the per-sequence difference lies above zero."""
    v = diff[np.isfinite(diff)]
    if v.size < 2:
        return {"mean": float("nan"), "interval": [float("nan")] * 2, "beats": False,
                "n": int(v.size)}  # fmt: skip
    m, se = float(v.mean()), float(v.std(ddof=1)) / np.sqrt(v.size)
    half = float(student_t.ppf(0.5 + level / 2, v.size - 1)) * se
    return {"mean": m, "interval": [m - half, m + half], "beats": m - half > 0, "n": int(v.size)}


def call(test: dict[str, Array]) -> dict[str, Any]:
    """The prereg's call from each model's per-sequence test log likelihoods."""
    one_f = beats(test["one"] - test["flat"])
    two_f = beats(test["two"] - test["flat"])
    two_o = beats(test["two"] - test["one"])
    if two_f["beats"] and two_o["beats"]:
        verdict = "two"
    elif one_f["beats"] and not two_o["beats"]:
        verdict = "one"
    elif not one_f["beats"] and not two_f["beats"]:
        verdict = "flat"
    else:
        verdict = "undecided"
    return {"call": verdict, "one_over_flat": one_f, "two_over_flat": two_f,
            "two_over_one": two_o}  # fmt: skip


def stable(model: str, params: dict[str, float], space: Space) -> list[float]:
    """The fitted stable points."""
    if model == "flat":
        return []
    if model == "one":
        return [float(_wrap(params["c"], space.period))]
    if space.period is None:
        return [-params["a"], params["a"]]
    return sorted(float(_wrap(v, 360.0)) for v in (params["c"], params["c"] + 180.0))


def compare(fit_seqs: Sequence[Array], test_seqs: Sequence[Array], space: Space
            ) -> dict[str, Any]:  # fmt: skip
    """Every model fitted on ``fit_seqs`` and compared on ``test_seqs`` under the prereg's rule."""
    fits = {m: fit(m, fit_seqs, space) for m in MODELS}
    tb = batch(test_seqs)
    test = {m: loglik(m, fits[m].params, tb, space) for m in MODELS}
    out = call(test)
    out["fits"] = {m: {"params": f.params, "fit_loglik": f.loglik, "converged": f.converged,
                       "test_loglik": float(test[m].sum()),
                       "stable": stable(m, f.params, space),
                       "slope": -f.params["k"] if "k" in f.params else None}
                   for m, f in fits.items()}  # fmt: skip
    out["fit_sequences"], out["test_sequences"] = len(fit_seqs), len(test_seqs)
    out["fit_readings"] = int(sum(s.size for s in fit_seqs))
    out["test_readings"] = int(sum(s.size for s in test_seqs))
    return out


# --- the pooled fit over sessions (item 4) ------------------------------------------------------

SESSION_KEYS = ("g", "r")
SHARED_KEYS = {"flat": ("sigma",), "one": ("k", "c", "sigma"), "two": ("k", "a", "sigma")}


def fit_pooled(model: str, sessions: Sequence[Sequence[Array]], space: Space, *,
               rounds: int = 20, tol: float = 0.01) -> dict[str, Any]:  # fmt: skip
    """One drift shared by every session, each session read through its own gain and noise,
    by alternating between the sessions' (gain, noise) and the shared drift."""
    alone = [fit(model, s, space) for s in sessions]
    first = max(range(len(sessions)), key=lambda i: sum(x.size for x in sessions[i]))
    keys = SHARED_KEYS[model]
    shared = {k: alone[first].params[k] for k in keys}
    per = [{"g": 1.0, "r": f.params["r"]} for f in alone]
    bs = [batch(s) for s in sessions]
    total, history = -np.inf, []
    for _ in range(rounds):
        sh = {k: _t(v) for k, v in shared.items()}
        for i, b in enumerate(bs):

            def one(p: dict[str, Tensor], b: Seqs = b, sh: dict[str, Tensor] = sh) -> Tensor:
                return -loglik_t(model, sh | {"r": p["r"]}, b, space, p["g"]).sum()

            theta, _, _ = _maximise(_objective(one, SESSION_KEYS),
                                    _encode(per[i], SESSION_KEYS), 100)  # fmt: skip
            per[i] = _decode(theta, SESSION_KEYS)

        def every(p: dict[str, Tensor]) -> Tensor:
            loss = _t(0.0)
            for s_, b in zip(per, bs, strict=True):
                loss = loss - loglik_t(model, p | {"r": _t(s_["r"])}, b, space,
                                       _t(s_["g"])).sum()  # fmt: skip
            return loss

        theta, new, _ = _maximise(_objective(every, keys), _encode(shared, keys), 100)
        shared = _decode(theta, keys)
        history.append(new)
        done = new - total < tol * len(sessions)
        total = new
        if done:
            break
    return {"model": model, "shared": shared, "sessions": per, "loglik": total,
            "rounds": len(history), "alone_loglik": [f.loglik for f in alone]}  # fmt: skip


def compare_pooled(fit_sets: Sequence[Sequence[Array]], test_sets: Sequence[Sequence[Array]],
                   space: Space) -> dict[str, Any]:  # fmt: skip
    """The pooled fit of each model on the fit halves, compared on the test halves with the
    interval over sessions, each session's difference the sum over its test sequences."""
    fits = {m: fit_pooled(m, fit_sets, space) for m in MODELS}
    test = {
        m: np.array([float(loglik(m, fits[m]["shared"] | {"r": s["r"]}, ys, space, s["g"]).sum())
                     for s, ys in zip(fits[m]["sessions"], test_sets, strict=True)])
        for m in MODELS
    }  # fmt: skip
    out = call(test)
    out["fits"] = fits
    out["sessions"] = len(fit_sets)
    return out
