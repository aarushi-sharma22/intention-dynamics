"""The forward model's fit on the ring, and its planted twins (docs/forward_model_spec.md, D-437).

Nothing pulls the angle, so the growth of its variance across trials gives s. The radius is the
bump's amplitude over its mean. It is pulled to 1 with the same s, so its variance settles, and with
s known the level and the rate give k. Near radius 1 these are s^2 t and s^2 / 2k. Where the noise
carries the state near the centre both fail, the angle spreading faster and the radius less, so the
curves the fit uses are simulated from the model, on one set of random draws, over a grid of both.

Each recording's reading noise is half the multi-lag intercept of its own coordinate (D-125). Trials
may end at different times, so each frame is pooled over the trials that reach it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio import forward
from intention.bio import forward_fit as ff
from intention.bio.forward_fit import LAGS

Array = npt.NDArray[np.float64]
#: The state variances assumed in a recording's weights, radians squared and amplitude squared.
REF = (0.3, 0.05)
MIN_TRIALS = 3


def wrapped(a: Array) -> Array:
    out: Array = np.mod(a + np.pi, 2 * np.pi) - np.pi
    return out


def lag_noise(x: Array, circular: bool) -> float:
    """r^2 of trials x frames with nan where a trial has ended or cannot be read."""
    v = []
    for h in range(1, LAGS + 1):
        d = x[:, h:] - x[:, :-h]
        d = d[np.isfinite(d)]
        v.append(float((wrapped(d) if circular else d).var(ddof=1)))
    return float(np.polyfit(np.arange(1, LAGS + 1), v, 1)[1]) / 2.0


@dataclass(frozen=True)
class Part:
    """One recording's part: for the angle and the radius, r^2, and by frame the weight and the
    weighted variance less r^2."""

    animal: str
    r2: tuple[float, float]
    weight: Array  # 2 x frames
    total: Array
    raw: Array


def part(animal: str, angle: Array, radius: Array) -> Part | None:
    """A recording's part from its angles in radians and its amplitudes, trials x frames. The
    angle's spread is read about the recording's circular mean in the frame."""
    if angle.shape[0] < MIN_TRIALS:
        return None
    u = radius / np.nanmean(radius)
    r2 = (lag_noise(angle, True), lag_noise(u, False))
    shape = (2, angle.shape[1])
    weight, total, raw = np.zeros(shape), np.zeros(shape), np.zeros(shape)
    for c, x in enumerate((angle, u)):
        for f in range(angle.shape[1]):
            y = x[np.isfinite(x[:, f]), f]
            if y.size < MIN_TRIALS:
                continue
            if c == 0:
                centre = np.arctan2(np.sin(y).mean(), np.cos(y).mean())
                y = wrapped(y - centre)
            var = float(y.var(ddof=1))
            w = (y.size - 1) / (REF[c] + max(r2[c], 0.0)) ** 2
            weight[c, f], total[c, f], raw[c, f] = w, w * (var - r2[c]), w * var
    return Part(animal, r2, weight, total, raw)


@dataclass(frozen=True)
class Fit:
    k: float
    s: float
    k_ci: tuple[float, float]
    s_ci: tuple[float, float]
    v0: tuple[float, float]
    curve: Array  # 2 x frames


def spread(angle: Array, radius: Array) -> Array:
    """The two variances over trials in each frame as the data's are read: the angle about its
    circular mean, and the radius over its mean in all frames."""
    centre = np.arctan2(np.sin(angle).mean(axis=0), np.cos(angle).mean(axis=0))
    return np.stack([wrapped(angle - centre).var(axis=0), (radius / radius.mean()).var(axis=0)])


def paths(
    k: float, s: float, v0: tuple[float, float], *, dt: float, frames: int, n: int,
    rng: np.random.Generator,
) -> tuple[Array, Array]:  # fmt: skip
    """``n`` trials' angles and radii at each frame, from a start spread ``v0`` about angle 0."""
    per = int(np.ceil(dt / (min(0.02, 0.05 / k) if k else 0.02)))
    h = dt / per
    a0 = np.sqrt(max(v0[0], 0.0)) * rng.standard_normal(n)
    u0 = np.maximum(1.0 + np.sqrt(max(v0[1], 0.0)) * rng.standard_normal(n), 0.05)
    x = np.column_stack([u0 * np.cos(a0), u0 * np.sin(a0)])
    angle, radius = np.empty((n, frames)), np.empty((n, frames))
    for f in range(frames):
        angle[:, f], radius[:, f] = np.arctan2(x[:, 1], x[:, 0]), np.hypot(x[:, 0], x[:, 1])
        for _ in range(per if f < frames - 1 else 0):
            x = x + forward.drift("ring", x, k) * h + s * np.sqrt(h) * rng.standard_normal(x.shape)
    return angle, radius


START_SHARES = (0.4, 1.0, 1.6, 2.2)  # the radius's start variance, as shares of the data's


def table(
    v0: tuple[float, float], dt: float, frames: int, trials: int = 4000, more: int = 0
) -> ff.Table:
    """The two curves over k, s and the radius's start, for one dataset's starts and frames. The
    angle's curve is kept as its growth from the first frame. ``more`` adds steps of s on top."""
    span = frames * dt
    root_k = np.linspace(0.0, 4.0, 17)
    log_s = ff.higher(np.linspace(np.log(0.08), np.log(2.5), 18), more)
    starts = np.array(START_SHARES) * v0[1]
    grid = np.empty((root_k.size, log_s.size, starts.size, 2 * frames))
    for i, rk in enumerate(root_k):
        for j, ls in enumerate(log_s):
            for m, v in enumerate(starts):
                rng = np.random.default_rng(0)
                k, s = rk**2 / span, float(np.exp(ls)) / np.sqrt(span)
                got = spread(
                    *paths(k, s, (v0[0], float(v)), dt=dt, frames=frames, n=trials, rng=rng)
                )
                got[0] -= got[0, 0]
                grid[i, j, m] = got.ravel()
    v = np.linspace(starts[0], starts[-1], 40)
    fine = np.apply_along_axis(lambda y: np.interp(v, starts, y), 2, grid)
    return ff.Table(2 * frames, root_k, log_s, v, fine)


def fit(tab: ff.Table, parts: list[Part], dt: float, resamples: int, seed: int) -> Fit:
    """k and s from both curves together, with the bootstrap over animals."""
    animals = sorted({p.animal for p in parts})
    total = np.array([sum(p.total for p in parts if p.animal == a) for a in animals])
    weight = np.array([sum(p.weight for p in parts if p.animal == a) for a in animals])
    raw = sum(p.raw for p in parts) / weight.sum(axis=0)
    curve = total.sum(axis=0) / weight.sum(axis=0)
    n = len(animals)
    rng = np.random.default_rng(seed)
    draws = rng.multinomial(n, np.full(n, 1.0 / n), size=resamples).astype(float)
    below = np.einsum("ra,acf->rcf", draws, weight)
    boot = np.einsum("ra,acf->rcf", draws, total) / np.where(below > 0, below, 1.0)
    boot = np.where(below > 0, boot, curve)
    every = np.concatenate([curve[None], boot])
    starts = np.clip(every[:, 1, 0], tab.v[0], tab.v[-1])
    seen = every.copy()
    seen[:, 0] -= seen[:, 0, :1]
    reach = weight.sum(axis=0) / weight.sum(axis=0).max(axis=1)[:, None]
    ks, ss, _ = tab.fit(seen.reshape(len(seen), -1), (reach / raw**2).ravel(), starts)
    span = curve.shape[1] * dt
    k, s = ks / span, ss / np.sqrt(span)
    kc, sc = np.percentile(k[1:], [2.5, 97.5]), np.percentile(s[1:], [2.5, 97.5])
    return Fit(float(k[0]), float(s[0]), (float(kc[0]), float(kc[1])), (float(sc[0]), float(sc[1])),
               (float(curve[0, 0]), float(curve[1, 0])), curve)  # fmt: skip


@dataclass(frozen=True)
class Layout:
    """What a twin takes from a recording: its animal, each trial's count of frames and r^2."""

    animal: str
    frames: list[int]
    r2: tuple[float, float]


def twin_parts(
    layout: list[Layout], k: float, s: float, v0: tuple[float, float], *, dt: float,
    frames: int, rng: np.random.Generator,
) -> list[Part]:  # fmt: skip
    """One twin dataset of recordings, simulated on the ring and read as data are."""
    n = sum(len(a.frames) for a in layout)
    angle, radius = paths(k, s, v0, dt=dt, frames=frames, n=n, rng=rng)
    out, at = [], 0
    for a in layout:
        m = len(a.frames)
        here = slice(at, at + m)
        at += m
        noise = [np.sqrt(max(v, 0.0)) * rng.standard_normal((m, frames)) for v in a.r2]
        ended = np.arange(frames)[None, :] >= np.array(a.frames)[:, None]
        got = part(
            a.animal,
            np.where(ended, np.nan, wrapped(angle[here] + noise[0])),
            np.where(ended, np.nan, radius[here] + noise[1]),
        )
        if got is not None:
            out.append(got)
    return out


def layout_row(animal: str, recording: str, angle: Array, radius: Array) -> dict[str, Any] | None:
    """What the layout file keeps of a recording, with no growth read."""
    got = part(animal, angle, radius)
    if got is None:
        return None
    last = [int(np.flatnonzero(np.isfinite(a)).max()) + 1 for a in angle]
    return {"animal": animal, "recording": recording, "r2": list(got.r2), "frames": last,
            "first": [got.weight[:, 0].tolist(), got.total[:, 0].tolist()]}  # fmt: skip
