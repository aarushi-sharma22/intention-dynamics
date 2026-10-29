"""Tests of D-182's exploratory curvature fit beside the multi-lag line (#202)."""

from __future__ import annotations

import numpy as np

from intention.bio.toy.routes import projection

BIN_S = 0.05


def _walks(sigma: float, ramp_sd: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    trials, bins = 4000, 12
    steps = rng.normal(0.0, sigma * np.sqrt(BIN_S), (trials, bins))
    ramp = rng.normal(0.0, ramp_sd, (trials, 1)) * BIN_S * np.arange(bins)[None, :]
    z = np.cumsum(steps, axis=1) + ramp
    return z, np.ones(z.shape, dtype=bool)


def test_the_straight_line_and_its_sigma_are_the_registered_estimators() -> None:
    z, usable = _walks(0.8, 0.0, 0)
    got = projection.multi_lag_curvature(z, usable, bin_s=BIN_S, seed=1, resamples=50)
    line = projection.multi_lag_noise(z, usable, bin_s=BIN_S)
    assert got["sigma_line"] == line["sigma"]
    np.testing.assert_allclose(got["variances"], line["variances"])


def test_a_walk_has_no_curvature_and_a_ramp_spread_shows_as_its_square() -> None:
    z, usable = _walks(0.8, 0.0, 2)
    plain = projection.multi_lag_curvature(z, usable, bin_s=BIN_S, seed=3, resamples=200)
    assert plain["interval"][0] < 0 < plain["interval"][1]
    assert abs(plain["sigma_linear"] - 0.8) < 0.08
    z, usable = _walks(0.8, 2.0, 4)
    ramp = projection.multi_lag_curvature(z, usable, bin_s=BIN_S, seed=5, resamples=200)
    assert ramp["interval"][0] > 0
    assert abs(ramp["quadratic"] - (2.0 * BIN_S) ** 2) < 0.2 * (2.0 * BIN_S) ** 2
    assert abs(ramp["sigma_linear"] - 0.8) < 0.1
    assert ramp["sigma_line"] > 1.2
