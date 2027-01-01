"""The Mante 2013 deal (scripts/bio/mante_card.py), on made-up sessions."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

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


def _group(
    trials: list[int], ctx: list[float], dirs: list[float], cols: list[float]
) -> dict[str, Any]:
    return {
        "stim_trial": np.array(trials, dtype=float),
        "context": np.array(ctx),
        "stim_dir": np.array(dirs),
        "stim_col": np.array(cols),
    }


def test_a_shorter_group_takes_the_longest_groups_halves_trial_by_trial() -> None:
    n = 12
    ctx = [1.0 if i % 3 else -1.0 for i in range(n)]
    dirs = [0.1 * ((i % 4) - 1.5) for i in range(n)]
    cols = [0.2 * ((i % 2) - 0.5) for i in range(n)]
    f = {
        "a": _group(list(range(1, n + 1)), ctx, dirs, cols),
        "b": _group(list(range(1, n + 1)), ctx, [-d for d in dirs], cols),  # other preferred side
        "c": _group(list(range(1, 6)), ctx[4:9], dirs[4:9], cols[4:9]),  # inside, renumbered
        "d": _group(list(range(1, 4)), [5.0, 5.0, 5.0], [9.0] * 3, [9.0] * 3),  # nowhere
    }
    kept, left, longest, read = mc.deal_block(f, ["d", "c", "b", "a"], m=0, s=4)
    assert longest == ["a", "b"] and left == ["d"]
    assert kept["a"] == kept["b"] == read
    assert kept["c"] == {k for k in range(1, 6) if k + 4 in read}


def test_a_tie_for_longest_goes_to_the_first_file_by_name() -> None:
    f = {
        "x": _group([1, 2, 3, 4], [1.0] * 4, [0.1, 0.2, 0.1, 0.2], [0.0] * 4),
        "w": _group([1, 2, 3, 4], [-1.0] * 4, [0.3, 0.3, 0.1, 0.1], [0.5] * 4),
    }
    _, left, longest, _ = mc.deal_block(f, ["x", "w"], m=1, s=0)
    assert longest == ["w"] and left == ["x"]
