"""The Mante 2013 read-half reading (scripts/bio/mante_read.py), on made-up groups."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import mante_read as mr
import mante_twins as mt

MU = {(c, r): 0.6 * r for c in (1.0, -1.0) for r in (-3, -2, -1, 1, 2, 3)}


def _group(n: int, units: int) -> dict[str, Any]:
    rng = np.random.default_rng(0)
    ctx = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
    rank = rng.choice([-3, -2, -1, 1, 2, 3], size=n)
    motion = rng.choice([-0.5, -0.1, 0.1, 0.5], size=n)
    colour = rng.choice([-0.5, 0.5], size=n)
    cells = np.unique(np.column_stack([ctx, rank, motion, colour]), axis=0, return_inverse=True)[1]
    return {"block": "x", "units": units, "context": ctx, "rel_rank": rank, "motion": motion,
            "colour": colour, "cells": cells.ravel()}  # fmt: skip


def test_deals_keep_each_contexts_choices() -> None:
    y = np.array([True, True, False, False, True, False])
    ctx = np.array([1.0, 1.0, 1.0, -1.0, -1.0, -1.0])
    yd = mr.deal_within(y, ctx, np.random.default_rng(0))
    for c in (1.0, -1.0):
        assert yd[ctx == c].sum() == y[ctx == c].sum()


def _planted(phi: float, seed: int) -> dict[str, Any] | None:
    g = _group(1500, 8)
    grp = mt.Group(g, MU, 0)
    r, chose = grp.draw(np.random.default_rng(seed), delta=1.0, phi=phi)
    g["chose_pref"] = chose.astype(float)
    return mr.read_group(grp, g, r, np.random.default_rng(1))


def test_a_planted_state_is_read_and_a_state_apart_from_the_choice_is_not() -> None:
    hi = _planted(1.0, 2)
    no = _planted(0.0, 3)
    assert hi is not None and no is not None
    assert hi["share"] > np.percentile(hi["dealt_a"], 99)
    assert hi["slope"] > np.percentile(hi["dealt_e"], 99)
    assert abs(no["slope"]) < np.percentile(np.abs(no["dealt_e"]), 99.9)


def test_the_verdict_takes_block_means() -> None:
    rows = [
        {"block": b, "share": s, "dealt_a": np.zeros(4), "slope": e, "dealt_e": np.zeros(4),
         "fit_trials": 10, "test_trials": 5}
        for b, s, e in [("a", 0.3, 0.1), ("a", 0.1, 0.3), ("b", 0.2, 0.2), ("c", 0.25, 0.15)]
    ]  # fmt: skip
    v = mr.verdict(rows)
    assert v["blocks"] == 3 and np.isclose(v["a_share_less_half"], 0.2166666)
    assert np.isclose(v["e_slope"], 0.1833333)
