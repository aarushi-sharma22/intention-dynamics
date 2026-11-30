"""The ring's pieces, for the engine's fly slot (`docs/bio/2026-11-30_engine_fly_v1_spec.md`) and
the fly ring toy, which imports them rather than keep its own (`docs/bio/fly_instrument_design.md`).

Angles are in degrees, wrapped to plus or minus 180°. The bump is drawn into the ring's 16 columns
as a von Mises profile. A pull toward a centre steps exactly on the circle. The landscape's drift
can be held as a periodic cubic spline, K basis functions on K knots evenly spaced around the
circle, each wrapping past 180° into -180°, so that the drift and its first two derivatives join
where the ends meet, held to a mean of zero over the circle. The grid forward filter runs on 180
points of 2°, its transition a Gaussian step of mean f dt and standard deviation sigma √dt
integrated over each cell with its images at plus and minus 360° summed, so that every row sums to
one with no ends, and a frame that cannot be read carries a flat likelihood.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.special import ndtr

Array = npt.NDArray[np.float64]
COLUMNS = 16
COLUMN_DEG: Array = np.asarray(np.arange(COLUMNS) * 22.5 + 11.25, dtype=np.float64)
GRID_STEP_DEG = 2.0
GRID: Array = np.arange(-180.0, 180.0, GRID_STEP_DEG) + GRID_STEP_DEG / 2


def wrap(a: Any) -> Any:
    """An angle or array of angles wrapped to plus or minus 180°."""
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def von_mises(theta: Array, kappa: float) -> Array:
    """The bump's profile over the 16 columns at each position in ``theta``, positions by
    columns, peak 1."""
    d = np.deg2rad(COLUMN_DEG - np.asarray(theta, dtype=float)[..., None])
    return np.asarray(np.exp(kappa * (np.cos(d) - 1.0)))


def pull_step(
    x: Array, centre: Array, tau: float, sigma: float, dt: float, *, rng: np.random.Generator
) -> Array:
    """One exact step of a pull toward ``centre`` at time constant ``tau`` on the circle, at the
    noise ``sigma`` per √s, or a free step when ``tau`` is infinite."""
    n = rng.standard_normal(np.shape(x))
    if not np.isfinite(tau):
        return np.asarray(wrap(x + sigma * np.sqrt(dt) * n))
    e = np.exp(-dt / tau)
    sd = sigma * np.sqrt(tau / 2 * (1 - e * e))
    return np.asarray(wrap(centre + wrap(x - centre) * e + sd * n))


def _b3(u: Array) -> Array:
    """The uniform cubic B-spline on knots spaced 1 apart, centred at 0, support |u| < 2."""
    a = np.abs(u)
    out = np.zeros_like(a)
    inner = a < 1
    outer = (a >= 1) & (a < 2)
    out[inner] = 2 / 3 - a[inner] ** 2 + a[inner] ** 3 / 2
    out[outer] = (2 - a[outer]) ** 3 / 6
    return out


@dataclass(frozen=True)
class PeriodicSpline:
    """K cubic basis functions on K knots evenly spaced around the circle."""

    knots: int

    @property
    def spacing(self) -> float:
        return 360.0 / self.knots

    def basis(self, theta: Array) -> Array:
        """The (positions, K) basis matrix, each column wrapping past 180°."""
        centres = -180.0 + self.spacing * np.arange(self.knots)
        u = wrap(np.asarray(theta, dtype=float)[:, None] - centres[None, :]) / self.spacing
        return _b3(u)

    def value(self, coef: Array, theta: Array) -> Array:
        return np.asarray(self.basis(theta) @ np.asarray(coef, dtype=float))

    def fit(self, theta: Array, y: Array) -> Array:
        """Least squares coefficients for samples ``y`` at ``theta``, held to a mean of zero over
        the circle, which for evenly spaced knots is the coefficients' mean."""
        b = self.basis(theta)
        coef, *_ = np.linalg.lstsq(b, np.asarray(y, dtype=float), rcond=None)
        return np.asarray(coef - coef.mean())


def transition(
    drift: Callable[[Array], Array], sigma: float, dt: float, grid: Array = GRID
) -> Array:
    """The grid filter's transition on the circle: from each cell a Gaussian step of mean
    ``drift(cell) * dt`` and standard deviation ``sigma * sqrt(dt)``, integrated over each target
    cell with its images at plus and minus 360° summed. Every row sums to one."""
    step = float(grid[1] - grid[0])
    mean = grid + np.asarray(drift(grid), dtype=float) * dt
    sd = max(sigma * np.sqrt(dt), 1e-9)
    lo = grid - step / 2
    hi = grid + step / 2
    t = np.zeros((grid.size, grid.size))
    for image in (-360.0, 0.0, 360.0):
        a = (lo[None, :] + image - mean[:, None]) / sd
        b = (hi[None, :] + image - mean[:, None]) / sd
        t += ndtr(b) - ndtr(a)
    return np.asarray(t / t.sum(axis=1, keepdims=True))


def forward_filter(
    reads: Array, readable: npt.NDArray[np.bool_], r_deg2: float, trans: Array, grid: Array = GRID
) -> tuple[Array, Array]:
    """The posterior's circular mean and resultant length at each frame, from reads of the bump's
    phase with reading error ``r_deg2`` as a von Mises likelihood over the grid, a frame that
    cannot be read carrying a flat likelihood. The prior is flat."""
    kappa = 1.0 / np.deg2rad(np.sqrt(r_deg2)) ** 2
    alpha = np.full(grid.size, 1.0 / grid.size)
    mean = np.empty(reads.size)
    length = np.empty(reads.size)
    unit = np.exp(1j * np.deg2rad(grid))
    for k in range(reads.size):
        if k:
            alpha = alpha @ trans
        if readable[k] and np.isfinite(reads[k]):
            lik = np.exp(kappa * (np.cos(np.deg2rad(grid - reads[k])) - 1.0))
            alpha = alpha * lik
        alpha = alpha / alpha.sum()
        z = (alpha * unit).sum()
        mean[k] = np.rad2deg(np.angle(z))
        length[k] = abs(z)
    return mean, length
