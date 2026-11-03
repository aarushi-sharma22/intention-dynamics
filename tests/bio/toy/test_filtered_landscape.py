"""Tests of the plan landscape and the one-step session bootstrap of the filter module (D-231)."""

from __future__ import annotations

import numpy as np
from scipy.interpolate import splrep

from intention.bio.toy.routes import filtered


def _cubic(lo: float = -2.0, hi: float = 2.0) -> filtered.Model:
    z = np.linspace(lo, hi, 401)
    return filtered.Model("store", splrep(z, z - z**3), lo, hi)


def test_the_landscape_of_z_less_z_cubed_has_its_wells_at_one_and_its_depths_at_a_quarter() -> None:
    got = filtered.plan_landscape(_cubic(), -2.0, 2.0, near=(-1.5, 1.5))
    assert got is not None
    np.testing.assert_allclose([got["left"], got["hill"], got["right"]], [-1, 0, 1], atol=2e-3)
    np.testing.assert_allclose([got["depth_left"], got["depth_right"]], [0.25, 0.25], atol=1e-4)


def test_a_drift_with_one_well_has_no_plan_landscape() -> None:
    z = np.linspace(-2.0, 2.0, 401)
    line = filtered.Model("store", splrep(z, -z), -2.0, 2.0)
    assert filtered.plan_landscape(line, -2.0, 2.0, near=(-1.0, 1.0)) is None


def test_the_one_step_resample_is_the_resampled_mean_for_quadratic_sessions() -> None:
    rng = np.random.default_rng(0)
    means = rng.normal(size=(12, 3))  # each session's log-likelihood is -|beta - its mean|^2 / 2
    beta = means.mean(axis=0)
    gradients = means - beta
    hessian = -np.eye(3) * means.shape[0]
    counts = rng.multinomial(12, np.full(12, 1 / 12), size=50)
    got = filtered.one_step_resamples(beta, gradients, hessian, counts)
    np.testing.assert_allclose(got, counts @ means / 12, atol=1e-12)
