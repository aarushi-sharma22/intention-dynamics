"""The error budget of the switching prediction (T-T11, D-106).

The prediction rests on seven estimated quantities. Each can be taken as fitted, as the
pipeline does, or replaced by the toy's truth:

1. position: the decoded projection, or the true position binned like it. The decode is the
   linear projection, or with ``decoded`` another decoder's positions in the projection's
   units, such as the tuned decode of T-T12. With ``decoded_read`` the scored trials are read
   from other positions than the dynamics are fitted on, the filtered decode of T-T12 whose
   smoother serves only the read (D-108);
2. scaling: Route A's rescaling to +1 and -1 on the training trials, or the least-squares map
   onto the true position;
3. drift: the route's binned drift and spline refitted on the positions in use, with its
   range, or the true drift -U'(z) with the toy's walls at -z_bound and z_bound;
4. noise: the binned noise refitted on those positions, or the true sigma;
5. light timing: rule C6's reading of the trial's fake trace, or the protocol's own onset and
   light off;
6. ridge reference: the store's fitted ridge nearest zero (zero for the rivals), or the true
   ridge at zero;
7. forward simulation: the model as it stands, or with the push the light still applies after
   the read light off and the truth's class thresholds.

Every true quantity is expressed in the coordinates the position and scaling steps produce,
through the least-squares line between those coordinates and the true position on the drift
trials' late-delay bins, so fitted and true steps can be combined. A-plus's recovery pairs
start at the light off of step 5. The rivals share steps 1, 2, 5, 6 and 7 and keep their own
drift and noise, which are the hypotheses they stand for.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.toy import predict, score
from intention.bio.toy.routes import projection
from intention.bio.toy.simulate import SILENCED_CLASSES

Array = npt.NDArray[np.float64]
STEPS = ("position", "scaling", "drift", "noise", "light timing", "ridge reference", "forward")


def configurations() -> list[tuple[str, frozenset[int]]]:
    """The runs, each a name and the steps taken as true: true at steps 1 to k for k from 0
    to 7, then true everywhere except one fitted step, for each step."""
    out = [(f"true to {k}", frozenset(range(1, k + 1))) for k in range(len(STEPS) + 1)]
    out += [
        (f"fitted {s} only", frozenset(set(range(1, len(STEPS) + 1)) - {s}))
        for s in range(1, len(STEPS) + 1)
    ]
    return out


@dataclass(frozen=True)
class Inputs:
    """What one fitted session and cell count gives the error budget."""

    fit: projection.Fit
    z_true: Array  # true positions binned like the fit's, trials x bins
    side: npt.NDArray[np.int8]
    window: npt.NDArray[np.bool_]
    starts: Array
    go: float
    dt: float
    z_bound: float
    sigma: float
    gain: float
    light: Any  # the protocol's Light
    drift_true: Callable[[Array, npt.NDArray[np.int8]], Array]  # the truth's drift by side
    rows: npt.NDArray[np.int64]  # the scored silenced trials whose trace rule C6 read
    measured: list[dict[str, float]]  # their measured light times
    recovery_rows: list[int]  # A-plus's fit-half silenced trials whose trace was read
    recovery_measured: list[float]  # their measured light off
    true_class: npt.NDArray[np.str_]
    origin_true: Array  # the true position at sample onset
    settings: projection.Settings
    route: str
    light_off: str
    read_s: float
    runs: int
    rewind_within: float
    pause_within: float
    decoded: Array | None = None  # step 1's positions from another decoder (T-T12)
    decoded_read: Array | None = None  # its positions for the read, if smoothed (D-108)
    noise_estimator: str = "one_bin"  # or "multi_lag", A-plus's noise since D-110


def positions(inp: Inputs, true_position: bool, true_scaling: bool) -> tuple[Array, Array]:
    """The positions in use after steps 1 and 2, first those the dynamics are fitted on and
    then those the scored trials are read from. They differ only for a decoder whose read
    is smoothed (D-108), and step 2's map is the same for both."""
    fit = inp.fit
    a, b = fit.scale
    linear = inp.decoded is None
    if true_position:
        raw = read = inp.z_true
    elif inp.decoded is None:
        raw, read = (fit.z - b) / a, (fit.z_read - b) / a
    else:
        raw = inp.decoded
        read = raw if inp.decoded_read is None else inp.decoded_read
    cols = np.flatnonzero(inp.window)
    drift = np.ix_(fit.drift_trials, cols)
    if true_scaling:
        if true_position:
            return inp.z_true, inp.z_true
        c, d = score.axis_map(raw[drift], inp.z_true[drift])  # z_true = c + d * raw
        return c + d * raw, c + d * read
    if not true_position and linear:
        return fit.z, fit.z_read
    end = (inp.starts >= inp.go - inp.settings.end_s - 1e-9) & (
        inp.starts + inp.settings.bin_s <= inp.go + 1e-9
    )
    tail = raw[:, end].mean(axis=1)
    right = fit.train[inp.side[fit.train] == 1]
    left = fit.train[inp.side[fit.train] == -1]
    m_right, m_left = float(tail[right].mean()), float(tail[left].mean())

    def rule(x: Array) -> Array:
        out: Array = (2.0 * x - (m_right + m_left)) / (m_right - m_left)
        return out

    return rule(raw), rule(read)


def _timing(inp: Inputs, true_light: bool) -> tuple[Array, Array]:
    """(light off, light onset) of the scored trials under step 5."""
    if true_light:
        off = getattr(inp.light, inp.light_off)
        return np.full(inp.rows.size, off), np.full(inp.rows.size, inp.light.onset_s)
    return (
        np.array([m[inp.light_off] for m in inp.measured]),
        np.array([m["onset_s"] for m in inp.measured]),
    )


def dynamics(inp: Inputs, w: Array, true_light: bool) -> projection.Fit:
    """The route's dynamics fitted on positions ``w``, A-plus's recovery pairs starting at
    the light off of step 5."""
    recovery = None
    if inp.route == "A-plus":
        offs = (
            [getattr(inp.light, inp.light_off)] * len(inp.recovery_rows)
            if true_light
            else inp.recovery_measured
        )
        recovery = dict(zip(inp.recovery_rows, offs, strict=True))
    return projection.fit_on_positions(
        w, inp.side, settings=inp.settings, train=inp.fit.train,
        drift_trials=inp.fit.drift_trials, window=inp.window, starts=inp.starts, go=inp.go,
        recovery=recovery, noise_estimator=inp.noise_estimator,
    )  # fmt: skip


def forward(
    start: Array,
    start_s: Array,
    side: npt.NDArray[np.int8],
    *,
    drift: Callable[[Array, npt.NDArray[np.int8]], Array],
    noise: Callable[[Array], Array],
    bounds: tuple[float, float],
    push: Callable[[float, Array], Array] | None,
    go_s: float,
    dt: float,
    runs: int,
    seed: int,
) -> Array:
    """End positions, shape (trials, runs), stepped as predict.forward does, with an optional
    push term push(t, w) added to the drift."""
    lo, hi = bounds
    rng = np.random.default_rng(seed)
    first = np.round(np.asarray(start_s) / dt).astype(int)
    last = round(go_s / dt)
    z = np.repeat(np.asarray(start, dtype=float)[:, None], runs, axis=1)
    for k in range(int(first.min()), last):
        active = first <= k
        if not active.any():
            continue
        now = z[active]
        velocity = drift(now, side[active])
        if push is not None:
            velocity = velocity + push(k * dt, now)
        step = velocity * dt + noise(now) * np.sqrt(dt) * rng.standard_normal(now.shape)
        now = now + step
        now = np.where(now > hi, 2 * hi - now, now)
        now = np.where(now < lo, 2 * lo - now, now)
        z[active] = np.clip(now, lo, hi)
    return z


def _reads(inp: Inputs, w: Array, off: Array, onset: Array) -> tuple[Array, Array, Array]:
    """Each scored trial's start, position at light onset and position at sample onset, as
    the pipeline reads them (predict.reads)."""
    return predict.reads(w, inp.rows, off, onset, bin_s=inp.settings.bin_s, read_s=inp.read_s)


def _push(inp: Inputs, alpha: float) -> Callable[[float, Array], Array]:
    """The light's push on the true position, -gain r(t) z, in the coordinates in use."""

    def push(t: float, w: Array) -> Array:
        return -inp.gain * float(inp.light.profile(np.array([t]))[0]) * (w - alpha)

    return push


def predict_shares(
    inp: Inputs, true: frozenset[int], seeds: Iterable[int], cache: dict[Any, Any]
) -> dict[str, Array]:
    """Each model's class shares on the scored trials, shape (trials, 4), with the steps in
    ``true`` taken from the truth."""
    key = (1 in true, 2 in true)
    if key not in cache:
        w, w_read = positions(inp, *key)
        cols = np.flatnonzero(inp.window)
        drift_cells = np.ix_(inp.fit.drift_trials, cols)
        alpha, beta = score.axis_map(inp.z_true[drift_cells], w[drift_cells])
        cache[key] = (w, w_read, alpha, beta)
    w, w_read, alpha, beta = cache[key]
    dyn_key = (*key, 5 in true and inp.route == "A-plus")
    if dyn_key not in cache:
        same = (
            not key[0] and not key[1] and not dyn_key[2] and inp.decoded is None
            and inp.noise_estimator == "one_bin"
        )  # fmt: skip
        cache[dyn_key] = inp.fit if same else dynamics(inp, w, 5 in true)
    dyn: projection.Fit = cache[dyn_key]
    if not dyn.ok:
        raise ValueError(f"the dynamics failed at {dyn.failure!r} with steps {sorted(true)} true")

    off, onset = _timing(inp, 5 in true)
    start, at_onset, origin = _reads(inp, w_read, off, onset)
    side = inp.side[inp.rows]
    wall = sorted((alpha - beta * inp.z_bound, alpha + beta * inp.z_bound))
    scale = abs(beta)

    def true_drift(z: Array, s: npt.NDArray[np.int8]) -> Array:
        out: Array = beta * inp.drift_true((z - alpha) / beta, s)
        return out

    push = _push(inp, alpha) if 7 in true else None
    rewind = inp.rewind_within * (scale if 7 in true else 1.0)
    pause = inp.pause_within * (scale if 7 in true else 1.0)
    middle = alpha if 7 in true else 0.0
    out: dict[str, Array] = {}
    for model, seed in zip(predict.MODELS, seeds, strict=True):
        own_drift, own_noise = predict.model_of(dyn, model)
        if model == "store":
            drift = true_drift if 3 in true else own_drift
            noise = (lambda z: np.full(z.shape, scale * inp.sigma)) if 4 in true else own_noise
            bounds = (wall[0], wall[1]) if 3 in true else (dyn.lo, dyn.hi)
            fitted_ref, _ = predict.reference(dyn, model)
        else:
            drift, noise, bounds = own_drift, own_noise, (dyn.lo, dyn.hi)
            fitted_ref = 0.0
        ref = alpha if 6 in true else fitted_ref
        ends = forward(
            np.array(start), off, side, drift=drift, noise=noise, bounds=bounds, push=push,
            go_s=inp.go, dt=inp.dt, runs=inp.runs, seed=seed,
        )  # fmt: skip
        before = np.where(np.asarray(at_onset) >= ref, 1, -1)[:, None]
        after = np.where(ends >= ref, 1, -1)
        is_rewind = np.abs(ends - origin[:, None]) < rewind
        is_pause = ~is_rewind & (np.abs(ends - middle) < pause)
        rest = ~is_rewind & ~is_pause
        shares = [is_rewind, is_pause, rest & (after == before), rest & (after != before)]
        out[model] = np.stack([x.mean(axis=1) for x in shares], axis=1)
    return out


def fitting_bins(inp: Inputs) -> npt.NDArray[np.bool_]:
    """The bins A-plus fits its dynamics on, restricted to the decision-3 window: the drift
    trials' window, and the window from each fit-half silenced trial's measured light off."""
    recovery = (
        dict(zip(inp.recovery_rows, inp.recovery_measured, strict=True))
        if inp.route == "A-plus"
        else None
    )
    return projection.fitting_bins(
        inp.z_true.shape, inp.fit.drift_trials, inp.window, inp.starts, recovery
    )


def noise_check(inp: Inputs) -> dict[str, Any]:
    """The one-bin and the multi-lag noise (D-110), in the true position's units, on the
    positions the dynamics are fitted on, on the positions read and on the true positions,
    against the truth's sigma."""
    w, w_read = positions(inp, true_position=False, true_scaling=True)
    usable = fitting_bins(inp)
    bin_s = inp.settings.bin_s
    one_bin = replace(inp, noise_estimator="one_bin")
    out: dict[str, Any] = {"sigma": inp.sigma}
    for name, z in (("fit", w), ("read", w_read), ("true", inp.z_true)):
        out[name] = {
            "one_bin": float(dynamics(one_bin, z, true_light=False).pooled_noise),
            "multi_lag": projection.multi_lag_noise(z, usable, bin_s=bin_s),
        }
    return out


def decode_error(inp: Inputs) -> dict[str, float]:
    """The root mean square error of step 1's positions, mapped onto the true position by the
    least-squares line of step 2's true scaling: the positions the dynamics are fitted on,
    over the drift trials' late-delay bins, and the positions read, at the scored trials'
    reads after the measured light off. Also the route's pooled noise fitted on those
    positions, in the true position's units, against the truth's sigma."""
    w, w_read = positions(inp, true_position=False, true_scaling=True)
    cols = np.flatnonzero(inp.window)
    cells = np.ix_(inp.fit.drift_trials, cols)
    off, onset = _timing(inp, true_light=False)
    fitted = _reads(inp, w_read, off, onset)[0]
    truth = _reads(inp, inp.z_true, off, onset)[0]
    return {
        "late_delay": float(np.sqrt(np.mean((w[cells] - inp.z_true[cells]) ** 2))),
        "read": float(np.sqrt(np.mean((fitted - truth) ** 2))),
        "pooled_noise": float(
            dynamics(replace(inp, noise_estimator="one_bin"), w, true_light=False).pooled_noise
        ),
        "sigma": inp.sigma,
    }


#: D-115's configurations of the path test: every step fitted, every step true, and the true
#: positions with each model's dynamics fitted on them.
PATH_CONFIGURATIONS: tuple[tuple[str, frozenset[int]], ...] = (
    ("every step fitted", frozenset()),
    ("every step true", frozenset(range(1, len(STEPS) + 1))),
    ("true positions", frozenset({1, 2, 5, 6, 7})),
)


def held_out_bins(inp: Inputs, off: Array) -> npt.NDArray[np.bool_]:
    """The scored trials' bins in the decision-3 window from each trial's light off."""
    usable = np.zeros(inp.z_true.shape, dtype=bool)
    for row, t_off in zip(inp.rows.tolist(), np.asarray(off).tolist(), strict=True):
        usable[row] = inp.window & (inp.starts >= t_off - 1e-9)
    return usable


def path_log_likelihood(
    z: Array,
    usable: npt.NDArray[np.bool_],
    *,
    side: npt.NDArray[np.int8],
    drift: Callable[[Array, npt.NDArray[np.int8]], Array],
    variance: float,
    bin_s: float,
    inside: tuple[float, float] | None = None,
) -> tuple[float, int]:
    """The summed log density of each next position given the current one, over every pair of
    consecutive usable bins: Gaussian with mean z + drift(z) dt and the given variance, and
    the number of pairs (D-115). With ``inside``, only pairs whose current position lies in
    that interval count (D-116)."""
    both = usable[:, :-1] & usable[:, 1:]
    if inside is not None:
        now_all = z[:, :-1]
        both &= (now_all >= inside[0]) & (now_all <= inside[1])
    rows, cols = np.nonzero(both)
    if rows.size == 0:
        return 0.0, 0
    now, after = z[rows, cols], z[rows, cols + 1]
    # the models' drifts take positions as trials x runs, with one side per trial
    mean = now + drift(now[:, None], side[rows])[:, 0] * bin_s
    if variance <= 0:
        return float("nan"), int(rows.size)
    ll = -0.5 * (np.log(2 * np.pi * variance) + (after - mean) ** 2 / variance)
    return float(ll.sum()), int(rows.size)


def path_scores(inp: Inputs, true: frozenset[int], cache: dict[Any, Any]) -> dict[str, Any]:
    """The held-out path log-likelihood of each model with the steps in ``true`` taken from
    the truth (D-115). The models are fitted on the fitting half as the error budget fits
    them, and scored on the held-out silenced trials' bins in the decision-3 window from
    light off. The variance of a step is sigma^2 dt + 2R, where R, the reading error, is half
    the multi-lag intercept on the fitting bins of the positions in use. The positions are
    those the dynamics are fitted on, so a filter fitted with the store's drift never shapes
    the paths it scores, and the read positions are scored the same way beside them. Each
    model is also scored on the central 90% of the decoded range only, the interval between
    5% and 95% of the way from the lowest to the highest position on the fitting bins, which
    leaves out the walls where a constant drift has no restoring force, and the store's
    spline is reported with its effective degrees of freedom (D-116)."""
    key = (1 in true, 2 in true)
    if key not in cache:
        w, w_read = positions(inp, *key)
        cols = np.flatnonzero(inp.window)
        drift_cells = np.ix_(inp.fit.drift_trials, cols)
        alpha, beta = score.axis_map(inp.z_true[drift_cells], w[drift_cells])
        cache[key] = (w, w_read, alpha, beta)
    w, w_read, alpha, beta = cache[key]
    true_light = 5 in true
    dyn_key = (*key, true_light and inp.route == "A-plus")
    if dyn_key not in cache:
        same = (
            not key[0] and not key[1] and not dyn_key[2] and inp.decoded is None
            and inp.noise_estimator == "one_bin"
        )  # fmt: skip
        cache[dyn_key] = inp.fit if same else dynamics(inp, w, true_light)
    dyn: projection.Fit = cache[dyn_key]
    if not dyn.ok:
        return {"failure": dyn.failure}
    off, _ = _timing(inp, true_light)
    held_out = held_out_bins(inp, off)
    offs = (
        [getattr(inp.light, inp.light_off)] * len(inp.recovery_rows)
        if true_light
        else inp.recovery_measured
    )
    recovery = dict(zip(inp.recovery_rows, offs, strict=True)) if inp.route == "A-plus" else None
    fitting = projection.fitting_bins(
        inp.z_true.shape, inp.fit.drift_trials, inp.window, inp.starts, recovery
    )
    scale = abs(beta)

    def true_drift(z: Array, s: npt.NDArray[np.int8]) -> Array:
        out: Array = beta * inp.drift_true((z - alpha) / beta, s)
        return out

    bin_s = inp.settings.bin_s
    out: dict[str, Any] = {"store_edf": projection.spline_edf(dyn)}
    for name, z in (("fit", w), ("read", w_read)):
        lags = projection.multi_lag_noise(z, fitting, bin_s=bin_s)
        reading = lags["intercept"] / 2
        low, high = float(z[fitting].min()), float(z[fitting].max())
        band = (low + 0.05 * (high - low), high - 0.05 * (high - low))
        scored: dict[str, Any] = {"R": reading, "multi_lag": lags, "central_band": band}
        for model in predict.MODELS:
            drift, _ = predict.model_of(dyn, model)
            sigma = dyn.pooled_noise
            if model == "store":
                drift = true_drift if 3 in true else drift
                sigma = scale * inp.sigma if 4 in true else sigma
            variance = sigma**2 * bin_s + 2 * reading
            ll, pairs = path_log_likelihood(
                z, held_out, side=inp.side, drift=drift, variance=variance, bin_s=bin_s
            )
            ll_c, pairs_c = path_log_likelihood(
                z, held_out, side=inp.side, drift=drift, variance=variance, bin_s=bin_s,
                inside=band,
            )  # fmt: skip
            scored[model] = {
                "log_likelihood": ll, "pairs": pairs, "variance": variance,
                "log_likelihood_central": ll_c, "pairs_central": pairs_c,
            }  # fmt: skip
        out[name] = scored
    return out


def calibration_slope(p: Array, switched: npt.NDArray[np.bool_], runs: int) -> float | None:
    """The slope of a logistic regression of the outcome on the logit of p, clipped as the
    log-likelihood clips it, fitted by Newton's method with step halving. None when the
    outcomes or the predictions do not vary, or when the fit does not converge, as when the
    predictions separate the outcomes."""
    q = np.clip(np.asarray(p, dtype=float), 1 / (runs + 1), runs / (runs + 1))
    x = np.log(q / (1 - q))
    y = np.asarray(switched, dtype=float)
    if y.min() == y.max() or np.ptp(x) == 0:
        return None
    hits, misses = x[y == 1], x[y == 0]
    if misses.max() < hits.min() or hits.max() < misses.min():
        return None  # complete separation: the slope has no finite maximum
    design = np.column_stack([np.ones_like(x), x])

    def loglik(beta: Array) -> float:
        eta = np.clip(design @ beta, -30, 30)
        return float(np.sum(y * eta - np.log1p(np.exp(eta))))

    beta = np.zeros(2)
    current = loglik(beta)
    for _ in range(100):
        mu = 1 / (1 + np.exp(-np.clip(design @ beta, -30, 30)))
        weight = mu * (1 - mu)
        hessian = design.T @ (design * weight[:, None]) + 1e-9 * np.eye(2)
        update = np.linalg.solve(hessian, design.T @ (y - mu))
        step = 1.0
        while step > 1e-6 and loglik(beta + step * update) < current - 1e-12:
            step /= 2
        beta = beta + step * update
        new = loglik(beta)
        if abs(new - current) < 1e-10:
            return float(beta[1]) if abs(beta[1]) < 1e3 else None
        current = new
    return None


def scores(shares: Array, true_class: npt.NDArray[np.str_], runs: int) -> dict[str, Any]:
    """The log-likelihood, calibration slope and four-class confusion of one model's shares."""
    switched = np.asarray(true_class) == "switch"
    p = shares[:, SILENCED_CLASSES.index("switch")]
    return {
        "p": np.round(p, 4).tolist(),
        "log_likelihood": predict.log_likelihood(p, switched, runs),
        "calibration_slope": calibration_slope(p, switched, runs),
        "confusion": predict.confusion(true_class, shares),
    }
