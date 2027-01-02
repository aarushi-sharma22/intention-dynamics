"""The Mante 2013 twins (scripts/bio/mante_twins.py), on made-up groups."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import mante_twins as mt


def _group(n: int, units: int) -> dict[str, Any]:
    rng = np.random.default_rng(0)
    ctx = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
    rank = rng.choice([-3, -2, -1, 1, 2, 3], size=n)
    motion = rng.choice([-0.5, -0.1, 0.1, 0.5], size=n)
    colour = rng.choice([-0.5, 0.5], size=n)
    cells = np.unique(np.column_stack([ctx, rank, motion, colour]), axis=0, return_inverse=True)[1]
    return {
        "block": "x",
        "units": units,
        "context": ctx,
        "rel_rank": rank,
        "motion": motion,
        "colour": colour,
        "cells": cells.ravel(),
    }


MU = {(c, r): 0.6 * r for c in (1.0, -1.0) for r in (-3, -2, -1, 1, 2, 3)}


def test_centring_removes_each_cells_mean() -> None:
    v = np.array([1.0, 3.0, 10.0, 20.0, 30.0])
    got = mt.centre(v, np.array([0, 0, 1, 1, 1]))
    assert np.allclose(got, [-1.0, 1.0, -10.0, 0.0, 10.0])


def test_deals_move_choices_only_within_cells() -> None:
    grp = mt.Group(_group(600, 4), MU, 0)
    cells = grp.test_cells
    for row in grp.deal_idx[:20]:
        assert np.array_equal(cells[row], cells)
        assert np.array_equal(np.sort(row), np.arange(cells.size))


def test_a_state_that_carries_the_choice_gives_a_positive_slope() -> None:
    grp = mt.Group(_group(3000, 8), MU, 1)
    rng = np.random.default_rng(3)
    share_hi, e_hi = grp.run(rng, delta=0.5, phi=1.0)
    share_0, e_0 = grp.run(rng, delta=0.5, phi=0.0)
    assert share_hi > 0.2 and share_0 > 0.2
    assert e_hi[0] > np.percentile(e_hi[1:], 99)
    assert abs(e_0[0]) < np.percentile(np.abs(e_0[1:]), 99.9)
