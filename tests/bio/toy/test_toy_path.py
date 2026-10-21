"""Tests of the held-out path log-likelihood (D-115)."""

from __future__ import annotations

import numpy as np
from scipy.interpolate import UnivariateSpline

from intention.bio.toy import ablation
from intention.bio.toy.routes import projection

BIN_S = 0.02


def _walk(drift: float, sigma: float, error: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """A walk dz = -drift z dt + sigma dW seen through white per-bin error, 500 x 30 bins."""
    rng = np.random.default_rng(seed)
    z = np.zeros((500, 30))
    z[:, 0] = rng.normal(0, 0.5, 500)
    for k in range(1, 30):
        z[:, k] = (
            z[:, k - 1]
            - drift * z[:, k - 1] * BIN_S
            + sigma * np.sqrt(BIN_S) * (rng.normal(size=500))
        )
    return z + error * rng.normal(size=z.shape), np.ones(500, dtype=np.int8)


def _score(z: np.ndarray, side: np.ndarray, k: float, variance: float) -> float:
    usable = np.ones(z.shape, dtype=bool)
    ll, pairs = ablation.path_log_likelihood(
        z, usable, side=side, drift=lambda x, s: -k * x, variance=variance, bin_s=BIN_S
    )
    assert pairs == 500 * 29
    return ll


def test_the_true_drift_scores_above_a_wrong_one() -> None:
    z, side = _walk(5.0, 0.3, 0.0, 1)
    variance = 0.3**2 * BIN_S
    assert _score(z, side, 5.0, variance) > _score(z, side, 0.0, variance)
    assert _score(z, side, 5.0, variance) > _score(z, side, 15.0, variance)


def test_the_reading_error_belongs_in_the_variance() -> None:
    z, side = _walk(5.0, 0.3, 0.05, 2)
    walk_only = 0.3**2 * BIN_S
    with_reading = walk_only + 2 * 0.05**2
    assert _score(z, side, 5.0, with_reading) > _score(z, side, 5.0, walk_only)


def test_only_pairs_of_usable_bins_count() -> None:
    z, side = _walk(5.0, 0.3, 0.0, 3)
    usable = np.zeros(z.shape, dtype=bool)
    usable[:10, 5:9] = True  # 10 trials, 3 pairs each
    _, pairs = ablation.path_log_likelihood(
        z, usable, side=side, drift=lambda x, s: -5.0 * x, variance=0.01, bin_s=BIN_S
    )
    assert pairs == 30


def test_a_variance_that_is_not_positive_scores_nothing() -> None:
    z, side = _walk(5.0, 0.3, 0.0, 4)
    ll, _ = ablation.path_log_likelihood(
        z, np.ones(z.shape, dtype=bool), side=side, drift=lambda x, s: -x, variance=0.0,
        bin_s=BIN_S,
    )  # fmt: skip
    assert np.isnan(ll)


def test_a_side_dependent_drift_is_applied_per_trial() -> None:
    """The cue-driven rival's drift, as predict.model_of gives it, on flat pairs."""
    rng = np.random.default_rng(5)
    z = rng.normal(size=(6, 4))
    side = np.array([1, -1, 1, -1, 1, -1], dtype=np.int8)

    def drift(x: np.ndarray, s: np.ndarray) -> np.ndarray:
        out: np.ndarray = np.where(s[:, None] > 0, 2.0, -3.0) * np.ones_like(x)
        return out

    ll, pairs = ablation.path_log_likelihood(
        z, np.ones(z.shape, dtype=bool), side=side, drift=drift, variance=0.5, bin_s=BIN_S
    )
    mean = z[:, :-1] + np.where(side > 0, 2.0, -3.0)[:, None] * BIN_S
    expected = -0.5 * (np.log(2 * np.pi * 0.5) + (z[:, 1:] - mean) ** 2 / 0.5)
    assert pairs == 18 and np.isclose(ll, expected.sum())


def test_only_pairs_starting_inside_the_band_count() -> None:
    z = np.tile(np.linspace(-1, 1, 30), (4, 1))
    usable = np.ones(z.shape, dtype=bool)
    side = np.ones(4, dtype=np.int8)
    _, pairs = ablation.path_log_likelihood(
        z, usable, side=side, drift=lambda x, s: 0 * x, variance=0.01, bin_s=BIN_S,
        inside=(-0.5, 0.5),
    )  # fmt: skip
    starts = np.linspace(-1, 1, 30)[:-1]
    assert pairs == 4 * int(np.sum((starts >= -0.5) & (starts <= 0.5)))


def test_the_spline_edf_runs_from_a_cubic_to_interpolation() -> None:
    rng = np.random.default_rng(6)
    c = np.linspace(-1, 1, 25)
    d = c - c**3 + rng.normal(0, 0.3, c.size)

    def edf(weight: float) -> float:
        w = np.full(c.size, weight)
        spline = UnivariateSpline(c, d, w=w, k=3, s=float(c.size))
        fit = projection.Fit(
            projection.Settings(), centres=c, drift=d, spline=spline, spline_weights=w
        )
        return projection.spline_edf(fit)

    assert abs(edf(1e4) - c.size) < 0.5  # tight weights force interpolation
    assert abs(edf(1e-4) - 4) < 0.5  # loose weights leave one cubic
    assert 4 < edf(1 / 0.3) < c.size


def test_no_pair_inside_the_band_scores_zero() -> None:
    z = np.full((3, 10), 2.0)
    ll, pairs = ablation.path_log_likelihood(
        z, np.ones(z.shape, dtype=bool), side=np.ones(3, dtype=np.int8),
        drift=lambda x, s: np.asarray(x).ravel(), variance=0.1, bin_s=BIN_S,
        inside=(-1.0, 1.0),
    )  # fmt: skip
    assert (ll, pairs) == (0.0, 0)
