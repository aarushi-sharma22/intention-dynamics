"""The path test on the Finkelstein toy twins (D-179, #202). Nothing here is a result about mice.

Four engine forms are fitted through the grid filter of D-144 on the twins' fit halves and scored
on their score halves. Each form's drift is the store's, a cubic B-spline on the decode's rescaled
axis shared over the twins, with the distractor's push added over its pulse, a constant force
toward the lick-right well on a Full trial and half of it on a Mini one (T-F03):

- neither: the landscape static and the push's gain constant;
- depth: the drift scaled linearly through the delay, its end-to-start ratio fitted and its mean
  held at 1, since the spline carries the scale, with the push's gain constant;
- gate: the landscape static and the push's gain falling linearly through the delay, its start
  and end fitted and read at each pulse's middle, as the gate truth applies it (D-177);
- both: the depth and the falling gain together.

The filter steps from each 50 ms bin of the delay to the next, the first bin conditioned on, with
the session's read sigma held fixed and each step's drift taken at the step's time, so that a
deepening landscape has a transition per step and a pulse one per pulse step and trial class. A
form's effective degrees of freedom are its parameters, the spline's coefficients and its depth
and gain parameters, and each form's margin over neither is reported raw and less the
difference, with a 95% percentile interval over 1,000 resamples of twins, the fit held fixed.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import splev
from scipy.optimize import minimize

from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.routes import filtered, shared, tuned
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]
BIN_S = ss.SETTINGS.bin_s
#: The distractor classes, each an onset and a pulse, in the order of their codes 1 to 4. Code 0
#: is a plain trial.
CLASSES = (("early", "Full"), ("early", "Mini"), ("late", "Full"), ("late", "Mini"))
FORMS = ("neither", "depth", "gate", "both")
COEFFICIENTS = 10  # the store's B-spline coefficients, as the v2 filter fits it
RESAMPLES = 1000
LEVEL = 0.95


@dataclass(frozen=True)
class Truth:
    """The landscape and push a twin's session is simulated under: the push ``strength`` times
    the instruction cue on a Full trial, its gain falling to ``gain_ratio`` of its start."""

    name: str
    landscape: Landscape
    strength: float
    gain_ratio: float


@dataclass
class Session:
    """One twin's trials for the filter: the decode's grid in rescaled units, the read sigma,
    and the delay's emissions (trials, bins, points) of each half, with each trial's class, and
    the share of a Full pulse's push a Mini one takes in the session (T-F03)."""

    name: str
    grid: Array
    sigma: float
    fit: tuple[npt.NDArray[np.float32], npt.NDArray[np.int8]]
    score: tuple[npt.NDArray[np.float32], npt.NDArray[np.int8]]
    reading: dict[str, Any]
    mini: float = fk.MINI


def layout(twin: Twin, counts: dict[str, int], seed: int) -> tuple[Any, Any]:
    """(side, class) of the twin's trials: its plain trials split by side as ``ss.layout`` splits
    them, then each distractor class's trials of each side as the session holds them."""
    side, _ = ss.layout(twin, seed, {})
    sides = side.tolist()
    code = [0] * len(sides)
    for c, (onset, pulse) in enumerate(CLASSES, start=1):
        for name, s in (("r", 1), ("l", -1)):
            n = counts[f"{name}_{onset}_{pulse}"]
            sides += [s] * n
            code += [c] * n
    return np.array(sides, dtype=np.int8), np.array(code, dtype=np.int8)


def balls(
    twin: Twin,
    truth: Truth,
    *,
    side: npt.NDArray[np.int8],
    code: npt.NDArray[np.int8],
    cfg: ToyConfig,
    latency: float,
    seed: int,
    mini: float = fk.MINI,
) -> npt.NDArray[np.float32]:
    """The ball of every trial run on to the lick (D-174): the plain trials undisturbed and each
    onset's distractor trials under its pulse, the gain read at the pulse's middle (D-177), a
    Mini pulse at ``mini`` of a Full one's push."""
    steps = round((fk.TIMING.go + latency) / ss.DT_S) + 1
    z = np.empty((side.size, steps), dtype=np.float32)
    plain = code == 0
    z[plain] = fk.ball(
        truth.landscape,
        fk.at_lick(fk.TIMING, latency),
        side[plain],
        np.zeros(int(plain.sum()), dtype=np.int8),
        twin.sigma,
        push=None,
        seed=ss.seed_of(seed, "plain"),
        config=cfg,
    )
    for onset, at in fk.ONSETS.items():
        mine = np.flatnonzero(
            np.isin(code, [c for c, (o, _) in enumerate(CLASSES, 1) if o == onset])
        )
        if not mine.size:
            continue
        full = truth.strength * cfg.trial.cue_c0 * fk.gain_at(truth.gain_ratio, onset)
        push = ss.Push(force={"left": mini * full, "right": 0.0, "both": full})
        site = np.where(np.isin(code[mine], [1, 3]), ss.SITE_CODES["both"], ss.SITE_CODES["left"])
        timing = fk.at_lick(ss.Timing(fk.SAMPLE_S, fk.DELAY_S, at, fk.PULSE_S, 0.0), latency)
        z[mine] = fk.ball(
            truth.landscape,
            timing,
            side[mine],
            site.astype(np.int8),
            twin.sigma,
            push=push,
            seed=ss.seed_of(seed, onset),
            config=cfg,
        )
    return z


def halves(
    side: npt.NDArray[np.int8], code: npt.NDArray[np.int8], usable: npt.NDArray[np.bool_], seed: int
) -> dict[str, npt.NDArray[np.int64]]:
    """The usable trials split into a fit half and a score half within each class and side, the
    fit half taking the smaller part of an odd count, as ``ss.halves`` splits silenced trials."""
    rng = np.random.default_rng(seed)
    fit_rows: list[int] = []
    score_rows: list[int] = []
    for c in range(len(CLASSES) + 1):
        for s in (1, -1):
            rows = rng.permutation(np.flatnonzero(usable & (code == c) & (side == s)))
            fit_rows += rows[: rows.size // 2].tolist()
            score_rows += rows[rows.size // 2 :].tolist()
    return {
        "fit": np.sort(np.array(fit_rows, dtype=np.int64)),
        "score": np.sort(np.array(score_rows, dtype=np.int64)),
    }


def ascending(
    grid: Array, loglik: npt.NDArray[np.float32]
) -> tuple[Array, npt.NDArray[np.float32]]:
    """The grid and the emissions' points in ascending order. The rescaled grid runs downward
    when a session's decode axis points against the rescaled one, and the filter's transition
    reads an ascending grid, so both are reversed together, which only re-indexes the points."""
    if grid[0] < grid[-1]:
        return grid, loglik
    return grid[::-1].copy(), np.ascontiguousarray(loglik[:, :, ::-1])


def build(
    twin: Twin,
    counts: dict[str, int],
    truth: Truth,
    cfg: ToyConfig,
    *,
    lam: float,
    latency: float,
    mini: float = fk.MINI,
) -> Session | str:
    """The twin's session under ``truth`` at knob ``lam``, decoded with emissions as the v2 toy
    decodes it, the distractor trials kept out of the decode's training as silenced ones are, and
    split into halves. The decode's training trials are in neither half. A string names the step
    that failed."""
    seeds = {tag: ss.seed_of(twin.session, "finkelstein path", tag) for tag in ss.TAGS}
    side, code = layout(twin, counts, seeds["layout"])
    z = balls(
        twin, truth, side=side, code=code, cfg=cfg, latency=latency, seed=seeds["ball"], mini=mini
    )
    correct = fk.sides(truth.landscape, z[:, -1]) == side
    z = z[:, : round(fk.TIMING.go / ss.DT_S) + 1]
    cells = ss.knob(ss.draw(cfg, twin.units, seeds["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    quiet = np.zeros(side.size, dtype=np.int8)  # the distractor does not silence the store
    base = ss.counts(cells, z, left, quiet, fk.TIMING.light())
    dec = ss.decode(
        base, side, correct, code > 0, go=fk.TIMING.go, split_seed=seeds["training"], emissions=True
    )
    if isinstance(dec, str):
        return dec
    lags = shared.noise(dec.z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    assert dec.loglik is not None and dec.grid is not None
    grid, loglik = ascending(dec.grid, dec.loglik)
    usable = np.ones(side.size, dtype=bool)
    usable[dec.train] = False
    split = halves(side, code, usable, seeds["halves"])
    cols = np.flatnonzero(
        (dec.starts >= fk.SAMPLE_S - 1e-9) & (dec.starts + BIN_S <= dec.go + 1e-9)
    )
    return Session(
        name=twin.session,
        grid=grid,
        sigma=float(lags["sigma"]),
        fit=(loglik[np.ix_(split["fit"], cols)], code[split["fit"]]),
        score=(loglik[np.ix_(split["score"], cols)], code[split["score"]]),
        reading=ss.reading(dec),
        mini=mini,
    )


# --- the forms -------------------------------------------------------------------------------


def size(form: str) -> int:
    """The form's parameters: the spline's coefficients, the depth's ratio when it deepens, and
    one gain, or two when the gain falls."""
    return COEFFICIENTS + (form in ("depth", "both")) + (2 if form in ("gate", "both") else 1)


@dataclass(frozen=True)
class Params:
    beta: Array
    log_ratio: float  # the depth's end over its start, 0 when static
    gain: tuple[float, float]  # the push's gain at the delay's start and end, rescaled units / s


def unpack(form: str, x: Array) -> Params:
    k = COEFFICIENTS
    rest = list(x[k:])
    log_ratio = rest.pop(0) if form in ("depth", "both") else 0.0
    gain = (rest[0], rest[1]) if form in ("gate", "both") else (rest[0], rest[0])
    return Params(
        np.asarray(x[:k], dtype=float), float(log_ratio), (float(gain[0]), float(gain[1]))
    )


def pack(form: str, p: Params) -> Array:
    out = list(p.beta)
    if form in ("depth", "both"):
        out.append(p.log_ratio)
    out += [p.gain[0], p.gain[1]] if form in ("gate", "both") else [float(np.mean(p.gain))]
    return np.array(out, dtype=float)


def steps(p: Params, bins: int) -> tuple[Array, Array]:
    """Each step's depth scale and each step's time from the delay's start, the step into bin
    ``b`` taken at the boundary of bins ``b - 1`` and ``b``, half way between their centres."""
    tau = np.arange(1, bins, dtype=float) * BIN_S
    ratio = float(np.exp(p.log_ratio))
    start = 2.0 / (1.0 + ratio)
    scale = start + (ratio * start - start) * tau / fk.DELAY_S
    return scale, tau


def pulse_force(p: Params, tau: Array, c: int, mini: float = fk.MINI) -> Array:
    """The push on a trial of class ``c`` at each step: its gain at the pulse's middle, times
    the Mini share ``mini`` on a Mini trial, inside the pulse, and zero outside it."""
    if c == 0:
        return np.zeros(tau.size)
    onset, pulse = CLASSES[c - 1]
    at = fk.ONSETS[onset]
    middle = at + fk.PULSE_S / 2
    gain = p.gain[0] + (p.gain[1] - p.gain[0]) * middle / fk.DELAY_S
    share = mini if pulse == "Mini" else 1.0
    inside = (tau >= at - 1e-9) & (tau < at + fk.PULSE_S - 1e-9)
    return np.where(inside, gain * share, 0.0)


def forward(loglik: npt.NDArray[np.floating[Any]], step: Sequence[Array]) -> Array:
    """``filtered.forward`` with a transition per step: ``step[t - 1]`` takes bin t - 1 to t."""
    e = np.asarray(loglik, dtype=float)
    top = e.max(axis=2, keepdims=True)
    weight = np.exp(e - top)
    alpha = weight[:, 0] / weight[:, 0].sum(axis=1, keepdims=True)
    out = np.zeros(e.shape[0])
    for t in range(1, e.shape[1]):
        joint = (alpha @ step[t - 1]) * weight[:, t]
        total = joint.sum(axis=1)
        out += np.log(np.maximum(total, 1e-300)) + top[:, t, 0]
        alpha = joint / np.maximum(total, 1e-300)[:, None]
    return out


def log_likelihood(
    form: str,
    x: Array,
    session: Session,
    half: str,
    *,
    lo: float,
    hi: float,
    classes: Sequence[int] | None = None,
) -> float:
    """The session's summed filter log-likelihood on ``half`` under the form at ``x``, over the
    trials of the classes ``classes`` when it is given, every class otherwise."""
    p = unpack(form, x)
    emissions, code = session.fit if half == "fit" else session.score
    bins = emissions.shape[1]
    scale, tau = steps(p, bins)
    grid = session.grid
    f = np.asarray(splev(np.clip(grid, lo, hi), filtered.spline_tck(p.beta, lo, hi)), dtype=float)
    noise = np.full(grid.shape, session.sigma)
    cache: dict[tuple[float, float], Array] = {}

    def matrix(s: float, push: float) -> Array:
        key = (round(s, 12), round(push, 12))
        if key not in cache:
            cache[key] = tuned.transition(grid, s * f + push, noise, BIN_S)
        return cache[key]

    total = 0.0
    for c in np.unique(code).tolist():
        if classes is not None and c not in classes:
            continue
        push = pulse_force(p, tau, c, session.mini)
        chain = [matrix(float(s), float(u)) for s, u in zip(scale, push, strict=True)]
        total += float(forward(emissions[code == c], chain).sum())
    return total


def pooled(
    form: str, x: Array, sessions: Sequence[Session], half: str, *, lo: float, hi: float
) -> float:
    return float(sum(log_likelihood(form, x, s, half, lo=lo, hi=hi) for s in sessions))


def span(sessions: Sequence[Session], share: float = 5.0) -> tuple[float, float]:
    """The spline's range: the ``share`` and 100 less ``share`` percentiles of the fit halves'
    most likely positions over the delay's bins, pooled over twins. The Finkelstein instrument
    takes the 5th and 95th (D-181), since a few twins of read sigma 7 to 17 stretch v2's 1st and
    99th far past the wells, and 1 gives v2's rule."""
    z = np.concatenate([s.grid[np.argmax(s.fit[0], axis=2)].ravel() for s in sessions])
    lo, hi = np.percentile(z, [share, 100 - share])
    return float(lo), float(hi)


def start(lo: float, hi: float, line_k: float = 2.0) -> Params:
    """The neither form's start: the spline nearest the line -k z on [lo, hi], no push."""
    beta = filtered._nearest(lambda z: -line_k * z, lo, hi, COEFFICIENTS)
    return Params(beta, 0.0, (0.0, 0.0))


def fit(
    form: str,
    sessions: Sequence[Session],
    x0: Params,
    *,
    lo: float,
    hi: float,
    deepening: bool = True,
    nonnegative_gain: bool = True,
    max_evaluations: int = 4000,
) -> tuple[Params, dict[str, Any]]:
    """The form maximising the pooled filter likelihood of the fit halves from ``x0``. With
    ``deepening``, D-186's constraint, a form that scales the landscape may only deepen it, its
    end-to-start ratio at least 1, since the model states deepening. D-185's run had no bound.
    With ``nonnegative_gain``, D-189's, a form whose gain falls holds it at zero or above at the
    delay's start and end, and so throughout, since the push is toward the lick-right well and a
    negative gain would turn it round."""

    def loss(x: Array) -> float:
        return -pooled(form, x, sessions, "fit", lo=lo, hi=hi)

    bounds: list[tuple[float | None, float | None]] = [(None, None)] * size(form)
    if deepening and form in ("depth", "both"):
        bounds[COEFFICIENTS] = (0.0, None)  # the log of the end-to-start ratio
    if nonnegative_gain and form in ("gate", "both"):
        first = COEFFICIENTS + (form == "both")
        bounds[first] = bounds[first + 1] = (0.0, None)  # the gain at the start and the end
    result = minimize(
        loss, pack(form, x0), method="L-BFGS-B", bounds=bounds, options={"maxfun": max_evaluations}
    )
    p = unpack(form, result.x)
    return p, {
        "form": form,
        "edf": size(form),
        "log_likelihood": -float(result.fun),
        "evaluations": int(result.nfev),
        "converged": bool(result.success),
        "message": str(result.message),
        "ratio": float(np.exp(p.log_ratio)),
        "gain": list(p.gain),
        "beta": p.beta.tolist(),
    }


def margins(scored: Sequence[dict[str, float]], seed: int) -> dict[str, Any]:
    """Each form's pooled score-half margin over neither, raw and less the difference in
    parameters, with its 95% percentile interval over 1,000 resamples of twins."""
    draws = np.random.default_rng(seed).integers(0, len(scored), size=(RESAMPLES, len(scored)))
    lo_q, hi_q = 100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2
    out: dict[str, Any] = {"twins": len(scored)}
    for form in FORMS[1:]:
        cost = float(size(form) - size("neither"))
        term = np.array([s[form] - s["neither"] for s in scored])
        sums = term[draws].sum(axis=1)
        raw = [float(v) for v in np.percentile(sums, [lo_q, hi_q])]
        out[form] = {
            "raw": float(term.sum()),
            "penalty": cost,
            "margin": float(term.sum() - cost),
            "interval": [raw[0] - cost, raw[1] - cost],
        }
    return out
