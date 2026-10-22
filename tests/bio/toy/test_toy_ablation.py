"""Tests of the error budget's configurations and calibration slope (T-T11)."""

from __future__ import annotations

import numpy as np

from intention.bio.toy import ablation


def test_the_configurations_cover_every_cumulative_and_single_step_run() -> None:
    runs = ablation.configurations()
    assert len(runs) == 15
    assert runs[0] == ("true to 0", frozenset())
    assert runs[7] == ("true to 7", frozenset(range(1, 8)))
    assert runs[8][1] == frozenset({2, 3, 4, 5, 6, 7})  # only step 1 fitted
    assert all(len(true) == 6 for _, true in runs[8:])


def test_a_calibrated_prediction_has_a_slope_near_one() -> None:
    rng = np.random.default_rng(3)
    p = rng.uniform(0.05, 0.95, 20000)
    switched = rng.uniform(size=p.size) < p
    slope = ablation.calibration_slope(p, switched, runs=1000)
    assert slope is not None and abs(slope - 1.0) < 0.05


def test_an_overconfident_prediction_has_a_slope_below_one() -> None:
    rng = np.random.default_rng(4)
    p = rng.uniform(0.05, 0.95, 20000)
    switched = rng.uniform(size=p.size) < p
    sharp = 1 / (1 + np.exp(-3 * np.log(p / (1 - p))))  # three times too confident
    slope = ablation.calibration_slope(sharp, switched, runs=1000)
    assert slope is not None and abs(slope - 1 / 3) < 0.03


def test_no_slope_when_the_outcome_never_varies() -> None:
    assert ablation.calibration_slope(np.array([0.2, 0.7]), np.array([False, False]), 1000) is None


def test_no_slope_when_the_predictions_separate_the_outcomes() -> None:
    p = np.array([0.1, 0.2, 0.8, 0.9])
    assert ablation.calibration_slope(p, np.array([False, False, True, True]), 1000) is None
