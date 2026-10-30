"""The D-215 engine's pieces on cases whose answer is known."""

from __future__ import annotations

import numpy as np

from intention.bio.engine import distractor as dx


def _flat() -> dx.Drift:
    return dx.Drift.tabulate(np.zeros_like, -1.0, 1.0, 0.0)


def test_run_reflects_inside_the_range() -> None:
    rng = np.random.default_rng(0)
    end, _ = dx.run(
        np.zeros(500), _flat(), 3.0, np.array([0.0, 50.0]), pulse_steps=200, steps=400, rng=rng
    )
    assert end.min() >= -1.0 and end.max() <= 1.0


def test_run_moves_by_the_push_on_a_flat_drift() -> None:
    rng = np.random.default_rng(1)
    big = dx.Drift.tabulate(np.zeros_like, -50.0, 50.0, 0.0)
    _, mean = dx.run(
        np.zeros(4000),
        big,
        0.5,
        np.array([0.0, 2.0]),
        pulse_steps=400,
        steps=450,
        rng=rng,
        window=(400, 450),
    )
    assert mean is not None
    assert abs((mean[1] - mean[0]).mean() - 0.8) < 1e-9  # 2 per second for 0.4 s, same noise


def test_best_force_recovers_a_linear_force() -> None:
    rng = np.random.default_rng(2)
    n = 800
    codes = rng.integers(1, 5, n).astype(np.int8)
    side = rng.choice(np.array([-1, 1], dtype=np.int8), n)
    slope = rng.uniform(0.2, 0.6, n)
    table = slope[:, None] * dx.FORCES[None, :]
    real = slope * 1.3
    force = dx.best_force(real, table, dx.cells(codes, side))
    assert abs(force - 1.3) < 0.02


def test_starts_stay_inside_the_drift_range() -> None:
    rng = np.random.default_rng(3)
    grid = np.linspace(-4.0, 4.0, 81)
    post = np.full((5, grid.size), 1.0 / grid.size)
    z = dx.starts(post, grid, 100, _flat(), rng)
    assert z.shape == (5, 100) and z.min() >= -1.0 and z.max() <= 1.0
