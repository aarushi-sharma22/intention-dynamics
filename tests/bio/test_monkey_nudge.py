"""The pieces of (c) of the monkey rules (scripts/bio/monkey_nudge.py), on made-up numbers."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_nudge as nu


def test_halves_split_in_two() -> None:
    got = nu.halves(7, np.random.default_rng(0))
    assert got.sum() == 3 and got.size == 7


def test_the_slope_with_no_noise_is_the_share_left() -> None:
    rng = np.random.default_rng(1)
    early = rng.standard_normal((4, 12, 1)).repeat(2, axis=2)
    sess = np.repeat(np.arange(4), 3)
    est, half = nu.read_d(early, 0.3 * early, sess)
    assert np.allclose(est, 0.3) and np.allclose(half, 0.0)
    _, none = nu.read_d(early, early, np.zeros(12, dtype=np.int64))
    assert np.isnan(none).all()


def test_twins_call_a_large_return_returned() -> None:
    cells = [{"angle": a, "wait": 1.25, "short": True, "current": 20, "control": 20}
             for a in (45, 135, 225, 315)]  # fmt: skip
    lay = [{"session": f"W{i}", "size": 3.0, "cells": cells} for i in range(6)]
    spread = {"early_sd_noise_units": 1.0, "correlation": 0.5}
    ret = nu.calls(nu.sets(lay, spread, k=6.0, sizes="measured", seed=0))
    stay = nu.calls(nu.sets(lay, spread, k=None, sizes="measured", seed=1))
    assert ret["returned"] > 0.9 and stay["carried"] > 0.5 and ret["carried"] < 0.05
