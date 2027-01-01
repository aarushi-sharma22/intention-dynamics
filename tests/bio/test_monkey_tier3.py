"""The pieces of (e) of the monkey rules (scripts/bio/monkey_tier3.py), on made-up numbers."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_tier3 as t3


def test_calibration_gives_back_an_affine_map() -> None:
    gx, gy = np.meshgrid([-250.0, 0, 250], [250.0, 0, -250])
    px, py = gx.ravel(), gy.ravel()
    true = np.array([[1.6, 0.1, 30.0], [-0.05, 1.4, -12.0]])
    volts = np.linalg.solve(true[:, :2], np.vstack([px, py]) - true[:, 2:])
    got = t3.calibration(px, py, volts[0], volts[1])
    assert np.allclose(got, true)


def test_the_axis_puts_the_means_at_one_half() -> None:
    rng = np.random.default_rng(0)
    first = np.repeat([True, False], 20)
    pts = np.where(first[:, None], [100.0, 100.0], [-110.0, -95.0]) + rng.normal(0, 5, (40, 2))
    pos, gap = t3.along(pts, first)
    assert np.isclose(pos[first].mean(), 0.5) and np.isclose(pos[~first].mean(), -0.5)
    assert 250 < gap < 310


def test_a_planted_lean_clears_its_dealt_line_and_none_does_not() -> None:
    rng = np.random.default_rng(1)
    groups = np.repeat(np.arange(4), 25)
    x = t3.centred(rng.normal(0, 0.3, 100), groups)
    lean = t3.centred(0.5 * x + rng.normal(0, 0.05, 100), groups)
    flat = t3.centred(rng.normal(0, 0.05, 100), groups)
    for y, clears in ((lean, True), (flat, False)):
        line = float(np.percentile(t3.dealt(x, y, groups, si=0), 95))
        assert (t3.slope(x, y) > line) is clears
