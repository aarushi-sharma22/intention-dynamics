"""The Mante 2013 deal (scripts/bio/mante_card.py), on made-up sessions."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import mante_card as mc


def test_each_cell_splits_in_half_and_odd_cells_swap() -> None:
    for n in (4, 5, 7):
        for c in (0, 1):
            got = mc.deal(n, 0, 3, c)
            assert abs(int(got.sum()) - n / 2) <= 0.5
            if n % 2 == 1:
                assert int(got.sum()) == (n // 2 if c % 2 == 1 else n // 2 + 1)


def test_a_session_is_dealt_by_trial_number_within_sorted_cells() -> None:
    trials = {t: ((1.0, 0.2, -0.1) if t % 2 else (-1.0, -0.2, 0.1)) for t in range(1, 11)}
    got = mc.deal_session(trials, 1, 2)
    # sorted cells: (-1.0, ...) first with trials 2, 4, ..., 10, then (1.0, ...) with 1, 3, ..., 9
    want = {t for t, r in zip([2, 4, 6, 8, 10], mc.deal(5, 1, 2, 0), strict=True) if r}
    want |= {t for t, r in zip([1, 3, 5, 7, 9], mc.deal(5, 1, 2, 1), strict=True) if r}
    assert got == want


def test_ranks_are_signed_levels_within_a_session() -> None:
    got = mc.ranks(np.array([-0.5, -0.1, 0.05, 0.3, -0.1, 0.05]))
    assert got.tolist() == [-2, -1, 1, 2, -1, 1]
