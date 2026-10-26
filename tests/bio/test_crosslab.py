"""Tests of the exploratory cross-lab prediction's pieces under the spec's version 2 (#186)."""

from __future__ import annotations

import numpy as np

from intention.bio.fit import crosslab
from intention.bio.toy.routes import filtered, tuned

GRID = np.linspace(-3.0, 3.0, 61)


def _loglik(centres: list[float], width: float = 0.4) -> np.ndarray:
    """One trial's emissions peaked at each bin's centre, shape (1, bins, points)."""
    return np.array([[-((GRID - c) ** 2) / (2 * width**2) for c in centres]])


def test_the_light_loglik_from_the_first_bin_is_the_filters_forward_pass() -> None:
    step = tuned.transition(GRID, -0.5 * GRID, np.full(GRID.shape, 0.6), 0.05)
    loglik = np.concatenate([_loglik([1.0, 0.8, 0.5, 0.1]), _loglik([-1.0, -1.2, -0.9, -1.1])])
    weight = np.exp(loglik[:, 0] - loglik[:, 0].max(axis=1, keepdims=True))
    state = weight / weight.sum(axis=1, keepdims=True)
    got = crosslab.light_loglik(state, loglik[:, 1:], [step] * 3)
    np.testing.assert_allclose(got, filtered.forward(loglik, step), rtol=1e-10)


def test_the_prefix_posterior_follows_the_emissions_and_sums_to_one() -> None:
    step = tuned.transition(GRID, np.zeros(GRID.shape), np.full(GRID.shape, 0.3), 0.05)
    post = crosslab.prefix_posterior(_loglik([1.5, 1.5, 1.4, 1.5]), step)
    np.testing.assert_allclose(post.sum(axis=1), 1.0)
    assert abs(GRID[int(np.argmax(post[0]))] - 1.5) <= 0.1


def test_no_push_leaves_the_drifts_transition_and_a_pull_moves_mass_toward_zero() -> None:
    drift = -0.2 * GRID
    plain = tuned.transition(GRID, drift, np.full(GRID.shape, 0.5), 0.05)
    np.testing.assert_allclose(crosslab.push_steps(GRID, drift, 0.5, 0.0, np.ones(2))[0], plain)
    pulled = crosslab.push_steps(GRID, drift, 0.5, 20.0, np.ones(1))[0]
    start = int(np.argmin(np.abs(GRID - 2.0)))
    assert pulled[start] @ np.abs(GRID) < plain[start] @ np.abs(GRID)


def test_best_g_finds_the_peak_and_the_bootstrap_spreads_around_it() -> None:
    grid = np.linspace(0.0, 10.0, 101)
    peaks = np.random.default_rng(0).normal(4.0, 1.0, 50)
    table = -((grid[None, :] - peaks[:, None]) ** 2)
    assert abs(crosslab.best_g(table, grid) - peaks.mean()) < 1e-6
    boot = crosslab.bootstrap_g(table, grid, 200, seed=1)
    assert boot.min() < peaks.mean() < boot.max()
    assert abs(boot.std() - peaks.std() / np.sqrt(peaks.size)) < 0.05
