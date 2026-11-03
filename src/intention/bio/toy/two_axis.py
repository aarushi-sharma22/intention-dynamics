"""The two-axis toy twins of Chen's 58 standard-task sessions (D-235, D-236, D-239). Nothing here is
a result about mice.

Each twin is the v2 twin of its session (``v2.twins``), its units, their split between the
hemispheres, its trials, R and read sigma, on Chen's fitted store as the two_wells truth, each run
held at its instructed side's stable point through the sample (D-183, ``fk.ball``). Its choice
coordinate c moves with a true sigma of the session's read sigma times D-239's shared factor
(`reports/toy/two_axis_sigma_factor.md`), so that the store at the pooled true sigma has the
lifetime Inagaki's within-session error slope implies.

Each hemisphere also carries an activity level a, a trial's offset plus a fluctuation within the
trial that relaxes with its own time constant, with the variances and the time constant of its
session's hemisphere on Chen's undisturbed trials (`reports/bio/chen_fit/exploratory_activity_
axis.md`), all scaled by one knob a twin. Each cell's rate is v1's tuning on c times 1 + k a, a of
its own hemisphere, with k drawn per cell around one (``GAIN_SPREAD``), toy settings marked as
such. The knob is calibrated so that a read from the twin's spikes, by step 1's estimator, has its
session's fluctuation variance, and the R knob so that the twin's one-line R is its session's.
"""

from __future__ import annotations

import gzip
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.optimize import curve_fit

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import cells as toy_cells
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.simulate import Light
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]
FACTOR = REPO_ROOT / "reports" / "toy" / "runs" / "two_axis_sigma_factor.json.gz"
ACTIVITY = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_activity_axis.json.gz"
HEMISPHERES = ("left", "right")
#: Each cell's gain on a is its mean, one unless calibrated, plus this times a standard normal
#: draw. Toy settings.
GAIN_SPREAD = 0.5
LAGS = np.arange(1, 13)
SALT = "two axis"


def _read(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def factor() -> float:
    return float(_read(FACTOR)["factor"])


@dataclass(frozen=True)
class Activity:
    """One session's a per hemisphere as step 1 read it: the fluctuation's variance and time
    constant, the trial offset's variance, and the white variance its counts add."""

    fluctuation: dict[str, float]
    tau_s: dict[str, float]
    offset: dict[str, float]
    white: dict[str, float]


def activities() -> dict[str, Activity]:
    out = {}
    for g in _read(ACTIVITY)["sessions"]:
        if g["failure"] or any(g[h]["failure"] or g[h]["process"]["failure"] for h in HEMISPHERES):
            continue
        p = {h: g[h]["process"] for h in HEMISPHERES}
        out[g["session"]] = Activity(
            fluctuation={h: float(p[h]["fluctuation"]) for h in HEMISPHERES},
            tau_s={h: float(p[h]["tau_s"]) for h in HEMISPHERES},
            offset={h: float(p[h]["offset"]) for h in HEMISPHERES},
            white={h: float(p[h]["white"]) for h in HEMISPHERES},
        )
    return out


def seed_of(twin: Twin, tag: str) -> int:
    return ss.seed_of(twin.session, SALT, tag)


def activity_paths(
    act: Activity, trials: int, steps: int, scale: float, seed: int
) -> dict[str, Array]:
    """Each hemisphere's a at every 1 ms step, shape (trials, steps): a trial's offset plus a
    fluctuation relaxing with its time constant from its stationary spread, both times ``scale``."""
    out = {}
    for i, h in enumerate(HEMISPHERES):
        rng = np.random.default_rng([seed, i])
        decay = np.exp(-ss.DT_S / act.tau_s[h])
        kick = np.sqrt(act.fluctuation[h] * (1 - decay**2))
        x = np.empty((trials, steps))
        x[:, 0] = rng.normal(0.0, np.sqrt(act.fluctuation[h]), trials)
        noise = rng.standard_normal((trials, steps - 1))
        for k in range(1, steps):
            x[:, k] = x[:, k - 1] * decay + kick * noise[:, k - 1]
        offset = rng.normal(0.0, np.sqrt(act.offset[h]), (trials, 1))
        out[h] = scale * (x + offset)
    return out


def gains(units: int, seed: int, mean: float = 1.0) -> Array:
    out: Array = mean + GAIN_SPREAD * np.random.default_rng(seed).standard_normal(units)
    return out


def counts(
    cells: toy_cells.Cells,
    z: npt.ArrayLike,
    left: npt.NDArray[np.bool_],
    *,
    a: dict[str, Array],
    k: Array,
    site: npt.NDArray[np.int8],
    light: Light,
) -> npt.NDArray[np.int32]:
    """``ss.counts`` with each cell's rate times 1 + k a of its hemisphere, kept at zero or
    above."""
    traj = np.asarray(z, dtype=float)[:, :-1]
    trials, steps = traj.shape
    per_bin = round(toy_cells.BASE_BIN_S / ss.DT_S)
    profile = 1.0 - ss.SUPPRESSION * light.profile(np.arange(steps, dtype=float) * ss.DT_S)
    quiet = site == 0
    out = np.empty((len(cells), trials, steps // per_bin), dtype=np.int32)
    for c in range(len(cells)):
        rate = cells.rates(traj, [c])[0] * np.maximum(
            1.0 + k[c] * a["left" if left[c] else "right"], 0.0
        )
        hit = (site == ss.SITE_CODES["both"]) | (
            site == ss.SITE_CODES["left" if left[c] else "right"]
        )
        rate[hit] *= profile
        mean = rate.reshape(trials, -1, per_bin).sum(axis=2) * ss.DT_S
        for stream, mine in ((1, quiet), (2, ~quiet)):
            if mine.any():
                out[c, mine] = np.random.default_rng([cells.seed, c, stream]).poisson(mean[mine])
    return out


def lag_model(k: Array, m: float, v: float, tau: float) -> Array:
    out: Array = 2 * m + 2 * v * (1 - np.exp(-k * ss.SETTINGS.bin_s / tau))
    return out


def process(r: Array) -> dict[str, float] | None:
    """Step 1's read of a's process from its residuals ``r``, trials by delay bins: the white and
    fluctuating variances, the time constant and the trial offset."""
    var = np.array([np.mean((r[:, k:] - r[:, :-k]) ** 2) for k in LAGS])
    try:
        (m, v, tau), _ = curve_fit(lag_model, LAGS.astype(float), var,
                                   p0=(var[0] / 2, var[-1], 0.3),
                                   bounds=([0, 0, 0.01], [np.inf, np.inf, 20.0]))  # fmt: skip
    except RuntimeError:
        return None
    n = r.shape[1]
    i = np.arange(n)
    shared = np.exp(-np.abs(i[:, None] - i[None, :]) * ss.SETTINGS.bin_s / tau).sum() / n**2
    observed = float(np.var(r.mean(axis=1), ddof=1))
    return {"white": float(m), "fluctuation": float(v), "tau_s": float(tau),
            "offset": float(max(observed - m / n - v * shared, 0.0))}  # fmt: skip


def activity_series(
    base: npt.NDArray[np.int32], left: npt.NDArray[np.bool_], dec: ss.Decoded, sample_s: float
) -> dict[str, Array | None]:
    """a read from the twin's 10 ms counts as step 1 reads it from Chen's: each cell's 50 ms count
    z-scored over the trials and the delay's bins, and a each hemisphere's mean, trials x bins."""
    binned = toy_cells.coarsen(base, round(ss.SETTINGS.bin_s / toy_cells.BASE_BIN_S)).astype(float)
    starts = dec.starts
    delay = (starts >= sample_s - 1e-9) & (starts + ss.SETTINGS.bin_s <= dec.go + 1e-9)
    out: dict[str, Array | None] = {}
    for h, mine in (("left", left), ("right", ~left)):
        x = binned[mine][:, :, : starts.size]
        mu = x[:, :, delay].mean(axis=(1, 2), keepdims=True)
        sd = x[:, :, delay].std(axis=(1, 2), keepdims=True)
        keep = sd[:, 0, 0] > 0
        out[h] = None if keep.sum() < 5 else ((x[keep] - mu[keep]) / sd[keep]).mean(axis=0)
    return out


def process_of(
    a: dict[str, Array | None], dec: ss.Decoded, side: npt.NDArray[np.int8], sample_s: float
) -> dict[str, dict[str, float] | None]:
    """a's process per hemisphere, read on the drift trials' delay bins after each side's mean
    course, as step 1 reads it."""
    starts = dec.starts
    delay = (starts >= sample_s - 1e-9) & (starts + ss.SETTINGS.bin_s <= dec.go + 1e-9)
    drift = dec.drift_trials
    out: dict[str, dict[str, float] | None] = {}
    for h, x in a.items():
        if x is None:
            out[h] = None
            continue
        course = {s: x[drift[side[drift] == s]].mean(axis=0) for s in (1, -1)}
        r = (x[drift] - np.where(side[drift][:, None] == 1, course[1], course[-1]))[:, delay]
        out[h] = process(r)
    return out


def _share(y: Array, x: Array) -> float:
    y, x = y - y.mean(), x - x.mean(axis=0)
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    return float(1 - (y - x @ beta).var() / y.var()) if y.var() > 0 else float("nan")


def loading_of(
    a: dict[str, Array | None], dec: ss.Decoded, side: npt.NDArray[np.int8]
) -> list[float] | None:
    """The share of the one-line decoded positions' steps at each lag of 1 to 8 bins that both
    hemispheres' a accounts for, within each side and bin in the delay's last 600 ms, as step 1
    reads it."""
    if any(x is None for x in a.values()):
        return None
    win = np.flatnonzero(dec.window)
    drift = dec.drift_trials
    out = []
    for k in range(1, 9):
        ys, xs = [], []
        for s in (1, -1):
            d = drift[side[drift] == s]
            y = dec.z[np.ix_(d, win)]
            x = np.stack([a[h][np.ix_(d, win)] for h in HEMISPHERES], axis=-1)  # type: ignore[index]
            ys.append((y[:, k:] - y[:, :-k]).ravel())
            xs.append((x[:, k:] - x[:, :-k]).reshape(-1, 2))
        out.append(_share(np.concatenate(ys), np.vstack(xs)))
    return out


@dataclass
class Session:
    """One twin's undisturbed session: its one-line reading, a's process as read from its spikes
    and the share of the one-line steps a accounts for at each lag."""

    reading: dict[str, Any]
    activity: dict[str, dict[str, float] | None]
    loading: list[float] | None
    drift_trials: int


def undisturbed(
    twin: Twin,
    act: Activity,
    cfg: ToyConfig,
    *,
    lam: float,
    scale: float,
    true_sigma: float,
    gain_mean: float = 1.0,
) -> Session | str:
    """The twin's undisturbed trials on Chen's store at true sigma ``true_sigma``, a at ``scale``
    and the R knob at ``lam``, decoded by the one-line instrument."""
    timing = ss.chen_timing(twin)
    side, site = ss.layout(twin, seed_of(twin, "layout"), {})
    land = fk.store_at(1.0)
    z = fk.ball(land, timing, side, site, true_sigma, push=None, seed=seed_of(twin, "ball"),
                config=cfg)  # fmt: skip
    steps = z.shape[1] - 1
    a = activity_paths(act, side.size, steps, scale, seed_of(twin, "activity"))
    cells = ss.knob(ss.draw(cfg, twin.units, seed_of(twin, "cells")), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    k = gains(twin.units, seed_of(twin, "gains"), gain_mean)
    base = counts(cells, z, left, a=a, k=k, site=site, light=timing.light())
    correct = fk.sides(land, z[:, -1]) == side
    dec = ss.decode(base, side, correct, np.zeros(side.size, dtype=bool), go=timing.go,
                    split_seed=seed_of(twin, "training"))  # fmt: skip
    if isinstance(dec, str):
        return dec
    series = activity_series(base, left, dec, timing.sample_s)
    return Session(ss.reading(dec), process_of(series, dec, side, timing.sample_s),
                   loading_of(series, dec, side), int(dec.drift_trials.size))  # fmt: skip
