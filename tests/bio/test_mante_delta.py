"""The Mante 2013 delta reading (scripts/bio/mante_delta.py), on made-up counts."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import mante_delta as md
import mante_twins as mt


def test_halves_split_each_side_in_two() -> None:
    plus = np.array([True] * 9 + [False] * 6)
    second = md.halves(plus, np.random.default_rng(0))
    assert second[plus].sum() == 4 and second[~plus].sum() == 3


def test_the_product_is_an_unbiased_square() -> None:
    rng = np.random.default_rng(1)
    plus = np.array([True] * 40 + [False] * 40)
    for d in (0.0, 0.3, 1.0):
        counts = rng.standard_normal((80, 4000)) + d * plus[:, None]
        second = md.halves(plus, np.random.default_rng(2))
        got = md.products(counts, plus, second)
        assert abs(np.mean(got) - d**2) < 0.03


def test_too_few_trials_or_a_silent_unit_give_no_value() -> None:
    plus = np.array([True] * 3 + [False] * 10)
    assert np.isnan(md.products(np.ones((13, 2)), plus, np.zeros(13, dtype=bool))).all()
    plus = np.array([True] * 6 + [False] * 6)
    counts = np.column_stack([np.zeros(12), np.arange(12.0)])
    got = md.products(counts, plus, md.halves(plus, np.random.default_rng(0)))
    assert np.isnan(got[0]) and np.isfinite(got[1])


def test_planted_size_is_read_off_the_curve() -> None:
    curve = [0.1 + 0.5 * g for g in md.GRID]
    assert md.planted_for(0.35, curve) == 0.5
    assert md.planted_for(0.0, curve) == md.GRID[0]
    assert md.planted_for(9.0, curve) == md.GRID[-1]


def _group(n: int, units: int) -> dict[str, Any]:
    rng = np.random.default_rng(0)
    ctx = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
    rank = rng.choice([-3, -2, -1, 1, 2, 3], size=n)
    motion = rng.choice([-0.5, -0.1, 0.1, 0.5], size=n)
    colour = rng.choice([-0.5, 0.5], size=n)
    cells = np.unique(np.column_stack([ctx, rank, motion, colour]), axis=0, return_inverse=True)[1]
    return {"block": "x", "units": units, "context": ctx, "rel_rank": rank, "motion": motion,
            "colour": colour, "cells": cells.ravel()}  # fmt: skip


def test_the_twins_statistic_grows_with_the_planted_size() -> None:
    mu = {(c, r): 0.6 * r for c in (1.0, -1.0) for r in (-3, -2, -1, 1, 2, 3)}
    g = _group(3000, 20)
    built = [(g, mt.Group(g, mu, 0))]
    low = md.twin_statistic(built, np.random.default_rng(4), delta=0.1)
    high = md.twin_statistic(built, np.random.default_rng(4), delta=1.0)
    assert high > 3 * low
