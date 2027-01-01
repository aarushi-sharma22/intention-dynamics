"""The pieces of (b) of the monkey rules (scripts/bio/monkey_tier2.py), on made-up numbers."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_tier2 as t2

from intention.bio import forward_fit as ff


def test_the_unit_at_the_end_is_chen_s() -> None:
    v0 = np.array([0.05, 0.3])
    mine = t2.curves(3.0, 0.8, v0, 10, 10)
    chen = ff.curves(3.0, 0.8, v0, 10, t2.BIN_S)
    assert np.allclose(mine[0], chen[0]) and np.allclose(mine[1], chen[1])


def test_the_unit_earlier_is_the_mean_then() -> None:
    v0 = np.array([0.2])
    early = t2.curves(2.0, 0.5, v0, 12, 8)
    short = t2.curves(2.0, 0.5, v0, 8, 8)
    # the grid of positions widens with the span, so the two agree to its fineness
    assert np.allclose(early[0][:, :8], short[0], rtol=1e-3)
    assert np.allclose(early[1], short[1], rtol=1e-3)


def test_a_part_weights_each_target_by_its_trials() -> None:
    z = np.array([[1.0, 1.2, np.nan], [0.8, 0.6, np.nan], [1.1, 1.0, 1.4]])
    g = t2.Group("x", 0, z, np.array([True, True, False]))
    p = t2.part_of("x", [g], {0: 0.1}, 3)
    assert p.weight[2] == 0 and np.isclose(p.weight[0], 2 / 1.1**2)
    assert np.isclose(p.total[0] / p.weight[0], np.var(z[:, 0], ddof=1) - 0.1)
