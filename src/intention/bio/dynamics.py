"""Planted wait-period dynamics and their fit the field's way (D-399 item b,
`prereg/bio_dynamics_law.md`).

A twin is one session. In the mouse twin, the state z moves under one of three drifts of known
shape from the toy mouse (`intention.bio.toy.landscapes`): two stable points (``two_wells``, at -1
and +1 with a ridge at 0), one stable point (``single_well``, at 0) and a flat floor (``line``, no
drift over |z| < 0.8), with noise, a cue that sets the side in the sample period and nothing in the
wait. A share of trials is pushed: at the wait's middle the state moves toward the other side by a
share of the gap between the two alternatives, which is 2 in every shape. Another share has a
removal: over a light period at the wait's start the state is drawn toward the centre at a rate
that, alone, removes the removal fraction of its distance from the centre by the end of the
light's full strength, as light silencing does. The readout is the toy mouse's spiking units,
matched in count to a species.

The fit is the field's way, Route A of the toy mouse: the coding direction from a training half of
undisturbed trials, the projection at 50 ms rescaled so the wait's end sits at -1 and +1, and the
drift per step against position in bins with a cubic spline (`projection.fit_on_positions`), over
the wait after the cue, with the pushed and removed trials' pairs from the end of their
disturbance. The other trials are split at random by side into a fit half and a test half, and the
curve is fitted on each.

In the fly twin the state is the bump's phase less the goal, in degrees, on the circle: two stable
points (at 0 and 180), one (at 0) or a flat floor. It is read from 16 columns with a bump and
noise by the population vector, at the imaging rate, and its drift is fitted against phase the
same way, with no axis to fit since the phase is the axis.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import UnivariateSpline
from scipy.stats import fisher_exact

from intention.bio.toy import cells as toy_cells
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import make
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]
Side = npt.NDArray[np.int8]

#: The three planted shapes, by the toy mouse's landscape names, and their truth: the stable
#: points, the ridges between them and each stable point's slope in 1/s.
MOUSE_SHAPES = {"two": "two_wells", "one": "single_well", "flat": "line"}
TRUTH: dict[str, dict[str, Any]] = {
    "two": {"stable": (-1.0, 1.0), "ridges": (0.0,), "slope": -2.0, "width_over_gap": 0.5},
    "one": {"stable": (0.0,), "ridges": (), "slope": -1.0, "width_over_gap": None},
    "flat": {"stable": (), "ridges": (), "slope": None, "width_over_gap": None},
}
GAP = 2.0  # the two alternatives sit at -1 and +1 in every mouse shape
DT_S = 0.002  # the Euler step, a whole fraction of the 10 ms base bin
LIGHT_FULL_S, LIGHT_RAMP_S = 0.6, 0.4  # the removal's light, as the toy's half-delay protocol
REMOVAL_CAP = 0.99
SETTLE_S = 0.2  # the drift is fitted from this long after the cue ends
SHARE_PUSHED, SHARE_REMOVED = 0.25, 0.25


@dataclass(frozen=True)
class Setting:
    """One setting of the planted twins."""

    shape: str
    trials: int
    units: int
    push: float  # share of the gap
    removal: float  # share of the distance from the centre removed by the light
    sigma: float = 0.3


@dataclass(frozen=True)
class Trials:
    """A simulated mouse session, positions at the Euler step (trials x steps + 1)."""

    z: npt.NDArray[np.float32]
    side: Side
    pushed: npt.NDArray[np.bool_]
    removed: npt.NDArray[np.bool_]
    before_push: Array  # each trial's state just before the push time, pushed or not
    t: Array


def _config(config: ToyConfig) -> ToyConfig:
    return config.model_copy(update={"dt_s": DT_S})


def simulate(
    config: ToyConfig, s: Setting, rng: np.random.Generator, *, open_floor: bool = False
) -> Trials:
    """One session of the setting, half the trials right and half left, a disjoint share of each
    side pushed and another removed. With ``open_floor`` the flat floor has no drift anywhere and
    no reflecting bound (D-417 item 5), and the random draws are the same."""
    cfg = _config(config)
    free = open_floor and s.shape == "flat"
    land = None if free else make(MOUSE_SHAPES[s.shape], cfg)
    steps, dt, bound = cfg.steps, cfg.dt_s, cfg.z_bound
    t: Array = np.arange(steps + 1, dtype=np.float64) * dt
    half = s.trials // 2
    side = np.repeat(np.array([1, -1], dtype=np.int8), [half, s.trials - half])
    pushed = np.zeros(s.trials, dtype=bool)
    removed = np.zeros(s.trials, dtype=bool)
    for v in (1, -1):
        rows = rng.permutation(np.flatnonzero(side == v))
        n_p, n_r = round(SHARE_PUSHED * rows.size), round(SHARE_REMOVED * rows.size)
        pushed[rows[:n_p]] = s.push > 0
        removed[rows[n_p : n_p + n_r]] = s.removal > 0
    sample = cfg.trial.sample_s
    push_k = round((sample + cfg.trial.delay_s / 2) / dt)
    gain = -np.log(1.0 - min(s.removal, REMOVAL_CAP)) / LIGHT_FULL_S if s.removal > 0 else 0.0
    rel = t - sample
    light = np.where(
        rel < 0,
        0.0,
        np.where(rel <= LIGHT_FULL_S, 1.0, np.clip(1 - (rel - LIGHT_FULL_S) / LIGHT_RAMP_S, 0, 1)),
    )
    z = np.empty((s.trials, steps + 1), dtype=np.float32)
    now = rng.normal(0.0, cfg.trial.z0_sd, s.trials)
    z[:, 0] = now
    cue = cfg.trial.cue_c0 * side
    kicks = rng.standard_normal((steps, s.trials)) * s.sigma * np.sqrt(dt)
    before = np.zeros(s.trials)
    for k in range(steps):
        if k == push_k:
            before = now.copy()
            now = np.where(pushed, now - np.sign(now) * s.push * GAP, now)
        drift = 0.0 if land is None else land.drift(now, t[k])
        drive = drift + (cue if t[k] < sample else 0.0)
        drive = drive - np.where(removed, gain * light[k] * now, 0.0)
        now = now + drive * dt + kicks[k]
        if not free:
            now = np.where(now > bound, 2 * bound - now, now)
            now = np.where(now < -bound, -2 * bound - now, now)
        z[:, k + 1] = now
    return Trials(z, side, pushed, removed, before, t)


def readout(config: ToyConfig, tr: Trials, units: int, seed: int) -> Array:
    """The units' rates in 50 ms bins (units x trials x bins), Poisson counts over the toy
    mouse's tuning shapes."""
    cfg = _config(config)
    drawn = toy_cells.draw_cells(cfg, seed=seed)
    chosen = toy_cells.subsample(len(drawn), units, seed + 1)
    counts = toy_cells.base_counts(drawn, tr.z, chosen, cfg.dt_s)
    return toy_cells.coarsen(counts, 5).astype(float) / 0.05


def _width_and_slope(fit: projection.Fit) -> dict[str, Any]:
    """Each stable point's basin width, the distance to the nearest ridge or else to the
    nearer edge of the fitted range, and the spline's slope there, distances over the gap: the
    distance between the two stable points where there are two, else the alternatives' 2."""
    stable, ridges = list(fit.stable), list(fit.ridges)
    gap = abs(stable[1] - stable[0]) if len(stable) == 2 else GAP
    widths, slopes = [], []
    deriv = fit.spline.derivative() if fit.spline is not None else None
    for s in stable:
        near = min((abs(s - r) for r in ridges), default=min(s - fit.lo, fit.hi - s))
        widths.append(near / gap)
        slopes.append(float(deriv(s)) if deriv is not None else float("nan"))
    return {"stable": stable, "ridges": ridges, "gap": gap, "width_over_gap": widths,
            "slope": slopes}  # fmt: skip


def fit_twin(config: ToyConfig, s: Setting, seed: int) -> dict[str, Any]:
    """One planted twin: simulate, read out, fit on the fit half and the test half, and the
    push's switch against the undisturbed trials' own switching."""
    rng = np.random.default_rng(seed)
    cfg = _config(config)
    tr = simulate(cfg, s, rng)
    rates = readout(cfg, tr, s.units, int(rng.integers(2**31)))
    st = projection.Settings()
    n_bins = rates.shape[2]
    starts: Array = np.arange(n_bins, dtype=np.float64) * st.bin_s
    go = cfg.trial.sample_s + cfg.trial.delay_s
    late = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    wait = (starts >= cfg.trial.sample_s + SETTLE_S - 1e-9) & (starts + st.bin_s <= go + 1e-9)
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
    light_off = cfg.trial.sample_s + LIGHT_FULL_S + LIGHT_RAMP_S
    for name, rows in halves.items():
        drift_rows = np.array([r for r in rows if plain[r]], dtype=np.int64)
        recovery = {int(r): (push_s if tr.pushed[r] else light_off) for r in rows if not plain[r]}
        fit = projection.fit_on_positions(
            zp, tr.side, settings=st, train=train, drift_trials=drift_rows, window=wait,
            starts=starts, go=go, recovery=recovery,
        )  # fmt: skip
        out[name] = {"failure": fit.failure} if not fit.ok else _width_and_slope(fit)
    out["switch"] = _switch(tr)
    return out


def _switch(tr: Trials) -> dict[str, Any]:
    """The pushed trials' switches, the end of the wait on the other side from the state just
    before the push, against the same count on the undisturbed trials, one-sided Fisher."""
    end = np.sign(tr.z[:, -1].astype(float))
    switched = end != np.sign(tr.before_push)
    plain = ~tr.pushed & ~tr.removed
    a, n = int(switched[tr.pushed].sum()), int(tr.pushed.sum())
    b, m = int(switched[plain].sum()), int(plain.sum())
    p = float(fisher_exact([[a, n - a], [b, m - b]], alternative="greater")[1]) if n else 1.0
    return {"pushed": [a, n], "undisturbed": [b, m], "p": p}


# --- the fly ---------------------------------------------------------------------------------

FLY_COLUMNS = 16
FLY_DT_S = 0.2  # about the imaging rate without light, 5.03 Hz
#: The fly shapes' truth. Both shapes with stable points have slope -k there, in 1/s.
FLY_TRUTH: dict[str, dict[str, Any]] = {
    "two": {"stable": (0.0, 180.0), "ridges": (-90.0, 90.0), "width_over_gap": 0.5},
    "one": {"stable": (0.0,), "ridges": (180.0,), "width_over_gap": 1.0},
    "flat": {"stable": (), "ridges": (), "width_over_gap": None},
}
FLY_GAP = 180.0


@dataclass(frozen=True)
class FlySetting:
    """One setting of the fly twins: ``trials`` stretches of ``samples`` frames, the pull
    ``k`` in 1/s, the phase noise in degrees per root second, the column noise as a share of the
    bump's height, and the push in shares of the 180 degree gap at each stretch's middle."""

    shape: str
    trials: int
    samples: int = 100
    push: float = 0.0
    k: float = 0.5
    sigma_deg: float = 20.0
    column_noise: float = 0.5


def _wrap(d: Array) -> Array:
    out: Array = (np.asarray(d) + 180.0) % 360.0 - 180.0
    return out


def fly_drift(shape: str, k: float, phi: Array) -> Array:
    """The planted drift in degrees per second at phase ``phi``."""
    rad = np.deg2rad(phi)
    if shape == "two":
        return np.asarray(-k * np.rad2deg(np.sin(2 * rad)) / 2)
    if shape == "one":
        return np.asarray(-k * np.rad2deg(np.sin(rad)))
    return np.zeros_like(np.asarray(phi, dtype=float))


def fly_twin(s: FlySetting, seed: int) -> dict[str, Any]:
    """One fly twin: the phase's stretches, the columns, the population-vector phase, and the
    drift against phase fitted on a fit half and a test half of the stretches."""
    rng = np.random.default_rng(seed)
    n, m, dt = s.trials, s.samples, FLY_DT_S
    phi = np.empty((n, m))
    now = rng.uniform(-180.0, 180.0, n)
    before = np.zeros(n)
    pushed = rng.random(n) < SHARE_PUSHED if s.push > 0 else np.zeros(n, dtype=bool)
    for j in range(m):
        if j == m // 2:
            before = now.copy()
            now = np.where(pushed, now + rng.choice([-1.0, 1.0], n) * s.push * FLY_GAP, now)
        phi[:, j] = _wrap(now)
        now = now + fly_drift(s.shape, s.k, now) * dt + rng.normal(0, s.sigma_deg * np.sqrt(dt), n)
    cols = np.arange(FLY_COLUMNS) * 360.0 / FLY_COLUMNS
    bump = np.exp(2.0 * (np.cos(np.deg2rad(phi[..., None] - cols)) - 1.0))
    act = bump + rng.normal(0.0, s.column_noise, bump.shape)
    vec = (act * np.exp(1j * np.deg2rad(cols))).sum(-1)
    read = np.rad2deg(np.angle(vec))
    order = rng.permutation(n)
    out: dict[str, Any] = {"seed": seed}
    for name, rows in (("fit", order[::2]), ("test", order[1::2])):
        out[name] = _fly_fit(read[rows], dt)
    # a switch ends the stretch on the other half of the circle from the phase before the push
    end = np.sign(np.cos(np.deg2rad(phi[:, -1])))
    start = np.sign(np.cos(np.deg2rad(before)))
    switched = end != start
    a, nn = int(switched[pushed].sum()), int(pushed.sum())
    b, mm = int(switched[~pushed].sum()), int((~pushed).sum())
    p = float(fisher_exact([[a, nn - a], [b, mm - b]], alternative="greater")[1]) if nn else 1.0
    out["switch"] = {"pushed": [a, nn], "undisturbed": [b, mm], "p": p}
    return out


def _fly_fit(read: Array, dt: float) -> dict[str, Any]:
    return fly_pairs_fit(read[:, :-1].ravel(), read[:, 1:].ravel(), dt)


def fly_pairs_fit(
    now: Array, nxt: Array, dt: float, bins: int = 18, min_pairs: int = 20
) -> dict[str, Any]:
    """The drift of the phase per second against phase, from pairs of consecutive frames, in
    equal bins over the circle, a periodic cubic spline through the bins with enough pairs, and
    its stable points, ridges, widths over the gap and slopes."""
    step = _wrap(nxt - now)
    edges = np.linspace(-180.0, 180.0, bins + 1)
    which = np.clip(np.digitize(now, edges) - 1, 0, bins - 1)
    c, d, w = [], [], []
    for b in range(bins):
        mine = which == b
        if mine.sum() >= min_pairs:
            c.append((edges[b] + edges[b + 1]) / 2)
            d.append(step[mine].mean() / dt)
            w.append(np.sqrt(mine.sum()) / max(step[mine].std(ddof=1) / dt, 1e-9))
    if len(c) < 6:
        return {"failure": "too few bins"}
    cc, dd, ww = (np.asarray(v) for v in (c, d, w))
    # three turns of the circle so the spline is smooth across +-180
    xs = np.concatenate([cc - 360, cc, cc + 360])
    spline = UnivariateSpline(xs, np.tile(dd, 3), w=np.tile(ww, 3), k=3, s=float(xs.size))
    grid = np.linspace(-180.0, 180.0, 3601)
    v = spline(grid)
    stable: list[float] = []
    ridges: list[float] = []
    for i in np.flatnonzero(np.sign(v[:-1]) * np.sign(v[1:]) < 0):
        root = float(grid[i] - v[i] * (grid[i + 1] - grid[i]) / (v[i + 1] - v[i]))
        (stable if v[i] > 0 else ridges).append(root)
    deriv = spline.derivative()
    gap = abs(_wrap(np.array(stable[1] - stable[0]))) if len(stable) == 2 else FLY_GAP
    widths = [min((abs(float(_wrap(np.array(s - r)))) for r in ridges), default=180.0) / gap
              for s in stable]  # fmt: skip
    return {"stable": stable, "ridges": ridges, "gap": float(gap), "width_over_gap": widths,
            "slope": [float(deriv(s)) for s in stable]}  # fmt: skip
