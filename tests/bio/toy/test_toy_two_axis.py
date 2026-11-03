"""Tests of the two-axis toy's activity level (D-235, D-236)."""

from __future__ import annotations

import numpy as np

from intention.bio.toy import two_axis as ta
from intention.bio.toy.v2 import session as ss

ACT = ta.Activity(
    fluctuation={"left": 0.006, "right": 0.004},
    tau_s={"left": 0.4, "right": 0.3},
    offset={"left": 0.001, "right": 0.0},
    white={"left": 0.0, "right": 0.0},
)


def test_the_activity_keeps_its_variance_and_relaxes_with_its_time_constant() -> None:
    a = ta.activity_paths(ACT, 400, 3000, 1.0, seed=1)
    right = a["right"]
    assert abs(right.var() / ACT.fluctuation["right"] - 1) < 0.1
    lag = round(ACT.tau_s["right"] / ss.DT_S)
    r = np.corrcoef(right[:, :-lag].ravel(), right[:, lag:].ravel())[0, 1]
    assert abs(r - np.exp(-1)) < 0.05
    # a trial's mean carries the offset and the fluctuation's share of it over the trial
    span, tau = 3000 * ss.DT_S, ACT.tau_s["left"]
    shared = (2 * tau / span) * (1 - tau / span * (1 - np.exp(-span / tau)))
    expected = ACT.offset["left"] + ACT.fluctuation["left"] * shared
    assert abs(a["left"].mean(axis=1).var() / expected - 1) < 0.25


def test_the_process_read_recovers_a_relaxing_fluctuation_under_white_noise() -> None:
    rng = np.random.default_rng(2)
    bins = 34
    decay = np.exp(-ss.SETTINGS.bin_s / 0.4)
    x = np.empty((3000, bins))
    x[:, 0] = rng.normal(0, np.sqrt(0.006), 3000)
    for k in range(1, bins):
        x[:, k] = x[:, k - 1] * decay + np.sqrt(0.006 * (1 - decay**2)) * rng.standard_normal(3000)
    got = ta.process(x + rng.normal(0, np.sqrt(0.014), x.shape))
    assert got is not None
    assert abs(got["white"] / 0.014 - 1) < 0.1
    assert abs(got["fluctuation"] / 0.006 - 1) < 0.25
    assert abs(got["tau_s"] / 0.4 - 1) < 0.3


def test_a_scale_of_zero_gives_no_activity() -> None:
    a = ta.activity_paths(ACT, 5, 100, 0.0, seed=3)
    assert all(np.all(v == 0) for v in a.values())
