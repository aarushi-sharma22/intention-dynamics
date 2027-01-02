"""The Mante 2013 drift control (scripts/bio/mante_drift.py), on made-up positions and choices."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import mante_drift as mdr


def test_deals_stay_inside_each_window() -> None:
    x = np.arange(45.0)
    got = mdr.deal_in_windows(x, np.random.default_rng(0))
    for start in (0, 20, 40):
        assert sorted(got[start : start + 20]) == sorted(x[start : start + 20])


def test_a_drift_alone_stays_in_the_dealt_slopes_and_a_trial_link_does_not() -> None:
    rng = np.random.default_rng(1)
    n = 4000
    drift = np.repeat(rng.standard_normal(n // 200), 200)
    x_drift = drift + 0.3 * rng.standard_normal(n)
    y_drift = 0.2 * drift + rng.standard_normal(n)
    slope, dealt = mdr.group_slopes(x_drift, y_drift, np.random.default_rng(2))
    assert np.percentile(dealt, 95) > slope * 0.8
    x_link = rng.standard_normal(n)
    y_link = 0.2 * x_link + rng.standard_normal(n)
    slope, dealt = mdr.group_slopes(x_link, y_link, np.random.default_rng(3))
    assert slope > np.percentile(dealt, 99)
