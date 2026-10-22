"""The landscapes of the toy mouse and their ground truth (Stage 1 brief, D-84, D-120).

A landscape is a potential U(z, t) on [-z_bound, z_bound], and the ball's drift is
-U'(z, t). The cue-driven landscape of D-120 is a single well whose centre the cue sets,
drift -k (z - c side), so its potential and drift take the trial's side, and its truth is one
stable point per side. ``cue_driven_walls`` is the earlier cue-driven landscape, a constant
cue drift through the delay against reflecting walls. Its behaviour came from the walls, not
from the rival it was meant to stand for, and it is no longer used (D-120).

A landscape's ground truth has four parts. Stable points and ridges are the interior zero
crossings of the drift, stable where its slope is negative and a ridge where it is
positive. A wall bowl is a wall the drift pushes into. A neutral interval is where the
drift is zero over a stretch. Each landscape states its truth analytically, and
``numeric_truth`` finds the same truth from U alone, which the tests compare.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import pairwise
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.optimize import brentq

from intention.bio.toy.config import ToyConfig

Array = npt.NDArray[np.float64]
NAMES = (
    "two_wells",
    "single_well",
    "cue_driven",
    "slope_barrier",
    "line",
    "two_wells_deepening",
    "cue_driven_walls",
)


@dataclass(frozen=True)
class Truth:
    """Stable points, ridges, wall bowls and neutral intervals, each sorted."""

    stable: tuple[float, ...] = ()
    ridges: tuple[float, ...] = ()
    wall_bowls: tuple[float, ...] = ()
    neutral: tuple[tuple[float, float], ...] = ()


@dataclass(frozen=True)
class Landscape:
    """One landscape. ``keeps_cue`` is true for ``cue_driven_walls``, whose cue stays on
    through the delay."""

    name: str
    params: dict[str, float]
    bound: float
    sample_s: float
    delay_s: float
    keeps_cue: bool = False
    _extra: dict[str, Any] = field(default_factory=dict, repr=False)

    def depth(self, t: float) -> float:
        """The two_wells_deepening ``a`` at time t from sample onset: a_start through the
        sample period, rising linearly to a_end over the delay, a_end after it."""
        p = self.params
        frac = min(max((t - self.sample_s) / self.delay_s, 0.0), 1.0)
        return p["a_start"] + (p["a_end"] - p["a_start"]) * frac

    def _side(self, side: npt.ArrayLike | None) -> Array:
        if side is None:
            raise ValueError(f"{self.name}'s drift depends on the trial's side")
        return np.asarray(side, dtype=float)

    def potential(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        p, z = self.params, np.asarray(z, dtype=float)
        if self.name == "two_wells":
            return -p["a"] * z**2 / 2 + p["b"] * z**4 / 4
        if self.name == "two_wells_deepening":
            return -self.depth(t) * z**2 / 2 + p["b"] * z**4 / 4
        if self.name == "single_well":
            return p["k"] * z**2 / 2
        if self.name.startswith("cue_driven"):
            walls = self.name == "cue_driven_walls"
            return np.zeros_like(z) if walls else p["k"] * (z - p["c"] * self._side(side)) ** 2 / 2
        if self.name == "slope_barrier":
            return -p["s"] * z + p["h"] * np.exp(-(z**2) / (2 * p["w"] ** 2))
        if self.name == "line":
            beyond = np.maximum(np.abs(z) - p["flat_half_width"], 0.0)
            return beyond**2 / 2
        raise ValueError(f"unknown landscape {self.name!r}")

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        """-U'(z, t), in closed form. ``side`` is the trial's side, which only the cue-driven
        landscape reads, broadcast against z."""
        p, z = self.params, np.asarray(z, dtype=float)
        if self.name == "two_wells":
            return p["a"] * z - p["b"] * z**3
        if self.name == "two_wells_deepening":
            return self.depth(t) * z - p["b"] * z**3
        if self.name == "single_well":
            return -p["k"] * z
        if self.name.startswith("cue_driven"):
            walls = self.name == "cue_driven_walls"
            out: Array = np.zeros_like(z) if walls else -p["k"] * (z - p["c"] * self._side(side))
            return out
        if self.name == "slope_barrier":
            w2 = p["w"] ** 2
            return p["s"] + p["h"] * z / w2 * np.exp(-(z**2) / (2 * w2))
        if self.name == "line":
            beyond = np.maximum(np.abs(z) - p["flat_half_width"], 0.0)
            return -np.sign(z) * beyond
        raise ValueError(f"unknown landscape {self.name!r}")

    def truth(self, t: float = 0.0) -> Truth:
        """The ground truth at time t, stated analytically where a closed form exists."""
        p, b = self.params, self.bound
        if self.name in ("two_wells", "two_wells_deepening"):
            a = p["a"] if self.name == "two_wells" else self.depth(t)
            bottom = float(np.sqrt(a / p["b"]))
            return Truth(stable=(-bottom, bottom), ridges=(0.0,))
        if self.name == "single_well":
            return Truth(stable=(0.0,))
        if self.name == "cue_driven":
            return Truth(stable=(-p["c"], p["c"]))  # one per side
        if self.name == "cue_driven_walls":
            return Truth(neutral=((-b, b),))
        if self.name == "line":
            half = p["flat_half_width"]
            return Truth(neutral=((-half, half),))
        if self.name == "slope_barrier":
            # No closed form: the zero crossings of the closed-form drift, by bracketing.
            stable, ridges = _crossings(lambda z: self.drift(z, t), b)
            return Truth(stable=stable, ridges=ridges, wall_bowls=_walls(self, t))
        raise ValueError(f"unknown landscape {self.name!r}")


def make(name: str, config: ToyConfig) -> Landscape:
    if name not in NAMES:
        raise ValueError(f"unknown landscape {name!r}, expected one of {NAMES}")
    return Landscape(
        name=name,
        params=dict(config.landscapes[name]),
        bound=config.z_bound,
        sample_s=config.trial.sample_s,
        delay_s=config.trial.delay_s,
        keeps_cue=name == "cue_driven_walls",
    )


def _crossings(
    drift: Any, bound: float, points: int = 30001
) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Interior zero crossings of ``drift``, split by the sign of its slope."""
    z = np.linspace(-bound, bound, points)
    d = drift(z)
    stable: list[float] = []
    ridges: list[float] = []
    for i in np.flatnonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0):
        root = float(brentq(lambda x: float(drift(np.array(x))), z[i], z[i + 1]))
        (stable if d[i] > 0 else ridges).append(root)
    return tuple(stable), tuple(ridges)


def _walls(landscape: Landscape, t: float) -> tuple[float, ...]:
    """The walls the drift pushes into."""
    b = landscape.bound
    edges = landscape.drift(np.array([-b, b]), t)
    return tuple(w for w, d in ((-b, edges[0]), (b, edges[1])) if (d < 0 if w < 0 else d > 0))


def numeric_truth(
    landscape: Landscape, t: float = 0.0, points: int = 30001, flat: float = 1e-9
) -> Truth:
    """The ground truth found from U alone. For the cue-driven landscape, whose U depends
    on the trial's side, the truths of the two sides are merged."""
    if landscape.name != "cue_driven":
        return _numeric_truth(landscape, t, points, flat)
    sides = [_numeric_truth(landscape, t, points, flat, side) for side in (-1, 1)]
    return Truth(
        stable=tuple(sorted(x for one in sides for x in one.stable)),
        ridges=tuple(sorted(x for one in sides for x in one.ridges)),
        wall_bowls=tuple(sorted({x for one in sides for x in one.wall_bowls})),
    )


def _numeric_truth(
    landscape: Landscape,
    t: float = 0.0,
    points: int = 30001,
    flat: float = 1e-9,
    side: float | None = None,
) -> Truth:
    """The ground truth found from U alone: the drift is minus U's numerical derivative,
    and a stretch where it stays within ``flat`` of zero is neutral."""
    b = landscape.bound
    z = np.linspace(-b, b, points)
    d = -np.gradient(landscape.potential(z, t, side), z)
    still = np.abs(d) <= flat
    neutral = []
    if still.any():
        edges = np.flatnonzero(np.diff(np.concatenate([[0], still.astype(np.int8), [0]])))
        for start, stop in zip(edges[::2], edges[1::2], strict=True):
            if stop - start > 1:
                neutral.append((float(z[start]), float(z[stop - 1])))
    # A crossing lies between two consecutive moving samples of opposite sign, unless a
    # neutral stretch of two or more still samples separates them. A single still sample
    # between them is the crossing itself.
    moving = np.flatnonzero(~still)
    stable: list[float] = []
    ridges: list[float] = []
    for i, j in pairwise(moving):
        if np.sign(d[i]) == np.sign(d[j]) or j - i > 2:
            continue
        between = z[i] + d[i] / (d[i] - d[j]) * (z[j] - z[i])
        root = float(z[i + 1] if j - i == 2 else between)
        (stable if d[i] > 0 else ridges).append(root)
    walls = tuple(
        w for w, dv in ((-b, d[0]), (b, d[-1])) if abs(dv) > flat and (dv < 0 if w < 0 else dv > 0)
    )
    return Truth(
        stable=tuple(stable), ridges=tuple(ridges), wall_bowls=walls, neutral=tuple(neutral)
    )
