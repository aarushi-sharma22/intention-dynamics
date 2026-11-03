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


def test_the_pull_moves_toward_the_ridge() -> None:
    rng = np.random.default_rng(4)
    big = dx.Drift.tabulate(np.zeros_like, -50.0, 50.0, 0.5)
    end, _ = dx.run(
        np.full(2000, 2.5), big, 0.01, np.zeros(2), pulse_steps=400, steps=400, rng=rng,
        pull=np.array([0.0, 2.0]),
    )  # fmt: skip
    # a rate of 2 per second for 0.4 s shrinks the distance to the ridge by exp(-0.8)
    assert abs(end[0].mean() - 2.5) < 0.01
    assert abs(end[1].mean() - (0.5 + 2.0 * np.exp(-0.8))) < 0.01


def test_best_form_recovers_a_push_and_a_pull() -> None:
    rng = np.random.default_rng(5)
    n = 1600
    codes = rng.integers(1, 5, n).astype(np.int8)
    side = rng.choice(np.array([-1, 1], dtype=np.int8), n)
    dist = np.where(side == 1, 1.3, -0.7)  # each side's distance from the ridge
    pushes, pulls = np.meshgrid(dx.FORM_PUSHES, dx.FORM_PULLS, indexing="ij")
    table = 0.4 * (pushes[None] - pulls[None] * dist[:, None, None])
    real = 0.4 * (-0.2 - 1.1 * dist)
    push, pull = dx.best_form(real, table, dx.cells(codes, side))
    assert abs(push + 0.2) < 0.02 and abs(pull - 1.1) < 0.02
