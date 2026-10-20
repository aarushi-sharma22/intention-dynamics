"""Scoring a fit against the toy's ground truth (Stage 1 brief, section 5, D-89).

The true points live in z and the fitted ones on the rescaled projection. The true points
are mapped onto the projection's axis by a linear fit of the projection on the true z,
both averaged per bin, over the drift trials in the late-delay window. The toy's truth is
used for scoring only, never for fitting.

A fitted stable point or ridge is found when it lies within the match tolerance of a
true one of the same kind, each true point matched once, nearest first. Fitted points left
over are invented, and true points left over are missed. Wall bowls and neutral
stretches are reported apart and not counted.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.toy.landscapes import Truth

Array = npt.NDArray[np.float64]


def binned_truth(z: npt.ArrayLike, bin_s: float, dt: float) -> Array:
    """The true trajectories averaged over each bin, shape (trials, bins)."""
    traj = np.asarray(z, dtype=float)[:, :-1]
    per = round(bin_s / dt)
    means: Array = traj.reshape(traj.shape[0], -1, per).mean(axis=2)
    return means


def axis_map(z_true: Array, z_fit: Array) -> tuple[float, float]:
    """(alpha, beta) of the least-squares line z_fit = alpha + beta z_true."""
    x, y = np.ravel(z_true), np.ravel(z_fit)
    beta, alpha = np.polyfit(x, y, 1)
    return float(alpha), float(beta)


def match(
    fitted: tuple[float, ...], true: tuple[float, ...], tolerance: float
) -> tuple[int, int, int, list[float]]:
    """(found, invented, missed, absolute errors of the found pairs)."""
    pairs = sorted((abs(f - t), i, j) for i, f in enumerate(fitted) for j, t in enumerate(true))
    used_f, used_t, errors = set(), set(), []
    for err, i, j in pairs:
        if err <= tolerance and i not in used_f and j not in used_t:
            used_f.add(i)
            used_t.add(j)
            errors.append(err)
    found = len(errors)
    return found, len(fitted) - found, len(true) - found, errors


def recovery(
    stable: tuple[float, ...],
    ridges: tuple[float, ...],
    truth: Truth,
    mapping: tuple[float, float],
    tolerances: tuple[float, ...],
) -> dict[str, Any]:
    """Per tolerance: whether the number of stable points is right, whether any stable
    point was invented or missed, and the errors of the found bottoms and ridges."""
    alpha, beta = mapping
    true_stable = tuple(alpha + beta * t for t in truth.stable)
    true_ridges = tuple(alpha + beta * t for t in truth.ridges)
    out: dict[str, Any] = {
        "true_stable_mapped": list(true_stable),
        "true_ridges_mapped": list(true_ridges),
        "right_number": len(stable) == len(truth.stable),
    }
    for tol in tolerances:
        f, inv, miss, err = match(stable, true_stable, tol)
        rf, rinv, rmiss, rerr = match(ridges, true_ridges, tol)
        out[f"tol_{tol:g}"] = {
            "stable_found": f,
            "stable_invented": inv,
            "stable_missed": miss,
            "ridges_found": rf,
            "ridges_invented": rinv,
            "ridges_missed": rmiss,
            "bottom_errors": err,
            "ridge_errors": rerr,
        }
    return out


def margins(stable: tuple[float, ...], ridges: tuple[float, ...]) -> tuple[float, float]:
    """(left, right) margins: each bottom's distance to the ridge between the two bottoms,
    over the bottom-to-bottom distance. With more than one ridge between them, the one
    nearest their midpoint. NaN for both unless there are two bottoms and a ridge between."""
    nan = (float("nan"), float("nan"))
    if len(stable) != 2:  # two bottoms by definition
        return nan
    left, right = sorted(stable)
    between = [r for r in ridges if left < r < right]
    if not between:
        return nan
    ridge = min(between, key=lambda r: abs(r - (left + right) / 2))
    return float((ridge - left) / (right - left)), float((right - ridge) / (right - left))
