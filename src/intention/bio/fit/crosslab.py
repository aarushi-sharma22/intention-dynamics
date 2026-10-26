"""Exploratory: the pieces of the cross-lab prediction under its spec's version 2 (#186, D-169).

The spec is `docs/bio/2026-10-24_crosslab_prediction_spec.md`. Version 1 ran from
`scripts/bio/crosslab_prediction_exploratory.py`, which keeps its own copies of the helpers here
as the record of that run (#185).

- ``Fitted``, one of Chen's fitted shapes as the toy engine's landscape.
- ``levels``, the light's mean level over each step between consecutive 50 ms bins.
- ``push_steps``, the grid filter's transitions under the light (D-144), the pull toward zero
  integrated exactly within each step, a factor exp(-g r dt) on the position.
- ``prefix_posterior``, the forward filter's posterior after the last bin before the light, from
  a flat prior at the trial's first bin.
- ``light_loglik``, each trial's log-likelihood of the bins under the light from a given state at
  the light's onset.
- ``best_g`` and ``bootstrap_g``, the maximum of g on a grid of per-trial log-likelihoods, for
  every trial and for resamples of trials with replacement.
- ``table_two`` and ``ridge``, the target and the store's dividing point.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from itertools import pairwise
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import inagaki2019, registry
from intention.bio.data.registry import RAW_ROOT
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.routes import filtered, tuned
from intention.bio.toy.simulate import Light
from intention.bio.toy.v2 import session as ss

Array = npt.NDArray[np.float64]
BIN_S = filtered.BIN_S
POWER = 0.3
#: The engine's Inagaki light and delay, run from the light's onset at the delay's start.
TIMING = replace(ss.INAGAKI, sample_s=0.0)
TABLE = f"{inagaki2019.SOURCE_DIR}/{inagaki2019.SI_TABLES['FixedDelayTask']}"


@dataclass(frozen=True)
class Fitted(Landscape):
    """One of Chen's fitted shapes as the engine's landscape."""

    model: filtered.Model | None = None

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        m = self.model
        assert m is not None
        z = np.asarray(z, dtype=float)
        if not m.sided:
            return m.drift(z, 0)
        return np.where(np.asarray(side) == 1, m.drift(z, 1), m.drift(z, -1))


def levels(bin_starts: Array, onset: float) -> Array:
    """The light's mean level over each step between consecutive bin centres."""
    light = Light(onset, onset + TIMING.full_s, onset + TIMING.full_s + TIMING.ramp_s)
    centres = bin_starts + BIN_S / 2
    return np.array([light.profile(np.linspace(a, b, 201)).mean() for a, b in pairwise(centres)])


def push_steps(grid: Array, drift: Array, sigma: float, g: float, light: Array) -> list[Array]:
    """The filter's transition into each bin under the light, at the light's levels ``light``."""
    noise = np.full(grid.shape, sigma)
    return [
        tuned.transition(grid, drift + grid * np.expm1(-g * r * BIN_S) / BIN_S, noise, BIN_S)
        for r in light
    ]


def _weights(loglik: npt.NDArray[np.floating[Any]]) -> tuple[Array, Array]:
    e = np.asarray(loglik, dtype=float)
    top = e.max(axis=2, keepdims=True)
    return np.exp(e - top), top[:, :, 0]


def prefix_posterior(loglik: npt.NDArray[np.floating[Any]], step: Array) -> Array:
    """Each trial's posterior over the grid after its last bin, shape (trials, points), from a
    flat prior at its first bin and the transition ``step`` between bins."""
    weight, _ = _weights(loglik)
    alpha = weight[:, 0] / weight[:, 0].sum(axis=1, keepdims=True)
    for k in range(1, weight.shape[1]):
        joint = (alpha @ step) * weight[:, k]
        alpha = joint / np.maximum(joint.sum(axis=1, keepdims=True), 1e-300)
    out: Array = alpha
    return out


def light_loglik(state: Array, loglik: npt.NDArray[np.floating[Any]], steps: list[Array]) -> Array:
    """Each trial's log-likelihood of its bins ``loglik`` (trials, bins, points), the bins under
    the light, from its state ``state`` (trials, points) at the light's onset, with the transition
    ``steps[k]`` into bin k."""
    weight, top = _weights(loglik)
    alpha = state
    out = np.zeros(weight.shape[0])
    for k in range(weight.shape[1]):
        joint = (alpha @ steps[k]) * weight[:, k]
        total = joint.sum(axis=1)
        out += np.log(np.maximum(total, 1e-300)) + top[:, k]
        alpha = joint / np.maximum(total, 1e-300)[:, None]
    return out


def best_g(table: Array, grid: Array, weights: Array | None = None) -> float:
    """The g that maximises the summed per-trial log-likelihoods ``table`` (trials, len(grid)),
    each trial counted ``weights`` times, refined by a parabola through the best grid point and
    its neighbours."""
    total = table.sum(axis=0) if weights is None else weights @ table
    j = int(np.argmax(total))
    if j == 0 or j == grid.size - 1:
        return float(grid[j])
    a, b, _ = np.polyfit(grid[j - 1 : j + 2], total[j - 1 : j + 2], 2)
    if a >= 0:
        return float(grid[j])
    return float(np.clip(-b / (2 * a), grid[j - 1], grid[j + 1]))


def bootstrap_g(table: Array, grid: Array, resamples: int, seed: int) -> Array:
    """``best_g`` on ``resamples`` resamples of the trials with replacement."""
    rng = np.random.default_rng(seed)
    n = table.shape[0]
    out = np.empty(resamples)
    for b in range(resamples):
        weights = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        out[b] = best_g(table, grid, weights)
    return out


def ridge(fit: dict[str, Any]) -> tuple[float, float, float]:
    """The store's stable points on either side of zero and the unstable point between them."""
    points = fit["pooled"]["shapes"]["fixed_points"]["store"]
    stable = sorted(points["both stable"])
    left = max(p for p in stable if p < 0)
    right = min(p for p in stable if p > 0)
    between = [p for p in points["both unstable"] if left < p < right]
    if len(between) != 1:
        raise RuntimeError("the store has no single unstable point between its two wells")
    return float(left), float(between[0]), float(right)


def table_two() -> list[dict[str, Any]]:
    """Supplementary Table 2's percent correct per session, unperturbed and at 0.3 mW, from the
    repository's copy, verified against the manifest before it is read."""
    registry.require_verified([TABLE])
    rows = inagaki2019.read_xlsx(RAW_ROOT / TABLE)
    heads = (rows[1].get("N"), rows[2].get("N"), rows[2].get("O"))
    if heads != ("Peformance", "Unperturbed trials", "0.3mW trials"):
        raise RuntimeError("Supplementary Table 2's performance columns are not where expected")
    out = []
    for row in rows:
        name = row.get("A", "")
        if not re.fullmatch(r"[A-Z]+\d+_\d{6}", name):
            continue
        control, silenced = float(row["N"]), float(row["O"])
        if np.isfinite(control) and np.isfinite(silenced):
            out.append({"session": name, "unperturbed": control, "0.3 mW": silenced})
    return out
