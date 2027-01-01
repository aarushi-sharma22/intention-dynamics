"""The pieces of (a) of the monkey rules (scripts/bio/monkey_tier1.py), on made-up numbers."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_tier1 as t1


def test_ridge_finds_a_planted_line() -> None:
    rng = np.random.default_rng(0)
    x = rng.standard_normal((400, 5))
    y = x @ np.array([1.0, -2.0, 0.0, 0.5, 0.0]) + 3.0
    w, b = t1.ridge(x, y, 1e-6)
    assert np.allclose(w, [1.0, -2.0, 0.0, 0.5, 0.0], atol=1e-6) and abs(b - 3.0) < 1e-6


def test_told_leaves_each_trial_out_of_its_own_midpoint() -> None:
    side = np.array([1.0, 1.0, -1.0, -1.0])
    assert t1.told(np.array([2.0, 1.0, -1.0, -2.0]), side).tolist() == [1, 1, 1, 1]
    assert t1.told(np.array([-2.0, 1.0, -1.0, 2.0]), side).tolist() == [0, 1, 1, 0]
    got = t1.told(np.array([1.0, np.nan, -1.0, -1.0, 2.0]), np.append(side, 1.0))
    assert got[0] == 1 and np.isnan(got[1])


def test_bin_edges() -> None:
    assert t1.edge(-0.5) == 6 and t1.edge(0.75) == 31 and t1.edge(1.05) == 37
