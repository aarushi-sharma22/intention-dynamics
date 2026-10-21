"""Scoring against the truth, forward runs and seeds."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio.toy import predict, score
from intention.bio.toy.landscapes import Truth
from intention.bio.toy.routes.projection import Fit, Settings
from intention.bio.toy.seeds import seed_for


def test_matching_finds_each_true_point_once() -> None:
    assert score.match((-1.0, 0.9, 1.1), (-1.0, 1.0), 0.25)[:3] == (2, 1, 0)
    assert score.match((0.5,), (0.0,), 0.25)[:3] == (0, 1, 1)
    found = score.match((-0.9,), (-1.0, 1.0), 0.25)
    assert found[:3] == (1, 0, 1) and found[3] == pytest.approx([0.1])


def test_recovery_maps_the_truth_onto_the_fit_axis() -> None:
    truth = Truth(stable=(-1.0, 1.0), ridges=(0.0,))
    out = score.recovery((-0.5, 1.5), (0.5,), truth, (0.5, 1.0), (0.15, 0.25))
    assert out["true_stable_mapped"] == [-0.5, 1.5] and out["right_number"]
    assert out["tol_0.25"]["stable_found"] == 2 and out["tol_0.25"]["ridges_found"] == 1


def test_margins_split_the_distance_between_the_bottoms() -> None:
    assert score.margins((-1.0, 1.0), (0.0,)) == (0.5, 0.5)
    assert score.margins((-1.0, 1.0), (0.5,)) == (0.75, 0.25)
    assert all(np.isnan(score.margins((0.0,), ())))


def test_log_likelihood_clips_certain_predictions() -> None:
    switched = np.array([True, False])
    ll = predict.log_likelihood(np.array([0.0, 1.0]), switched, runs=1000)
    assert ll == pytest.approx(2 * np.log(1 / 1001))


def test_a_pure_drift_reaches_its_target_on_time() -> None:
    times, capped = predict.first_passage(
        lambda z: np.full(z.shape, 2.0), lambda z: np.zeros(z.shape), -1.0, 1.0,
        lo=-1.5, hi=1.5, dt=0.001, runs=5, cap_s=5.0, seed=0,
    )  # fmt: skip
    assert capped == 0 and times == pytest.approx(np.full(5, 1.0), abs=0.0015)


def test_seeds_are_reproducible_and_differ_by_part() -> None:
    assert seed_for(3, "session", 1, 200, 0) == seed_for(3, "session", 1, 200, 0)
    assert seed_for(3, "session", 1, 200, 0) != seed_for(3, "cells", 1, 200, 0)
    assert seed_for(3, "session", 1, 200, 0) != seed_for(4, "session", 1, 200, 0)


def test_each_run_takes_the_truth_s_class() -> None:
    # No drift and no noise, so every run ends where it starts.
    still = Fit(Settings(), lo=-1.5, hi=1.5, pooled_noise=0.0, side_drift={1: 0.0, -1: 0.0})
    start = np.array([0.05, 0.1, 0.9, -0.9])
    shares, ridge = predict.class_probabilities(
        still, "cue_driven", start, start_s=np.full(4, 2.0), onset=np.array([0.5, 0.5, 0.5, 0.5]),
        origin=np.array([0.0, 1.0, 0.0, 0.0]), side=np.array([1, 1, 1, 1], dtype=np.int8),
        go_s=2.1, dt=0.001, runs=5, seed=0, rewind_within=0.2, pause_within=0.2,
    )  # fmt: skip
    assert not ridge
    assert shares.tolist() == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    counts = predict.confusion(["rewind", "pause", "recover", "recover"], shares)
    assert counts == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1], [0, 0, 0, 0]]
