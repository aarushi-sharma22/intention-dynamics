"""D-415's refit on read data: the fly's goal from the bout before each stretch."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import dynamics_fit_eiv as refit


def _bouts(goals: list[float]) -> list[dict[str, float]]:
    return [{"start_s": 10.0 * k, "end_s": 10.0 * (k + 1), "goal_bar_deg": g}
            for k, g in enumerate(goals)]  # fmt: skip


def test_each_stretch_takes_the_goal_of_the_bout_before_and_never_its_own() -> None:
    t = np.arange(0.25, 30.0, 0.5)
    kept, dropped = refit._stretches(t, np.ones(t.size, dtype=bool), _bouts([10.0, 20.0, 30.0]))
    assert [goal for _, goal in kept] == [10.0, 20.0]  # bouts 1 and 2 take bouts 0 and 1's goals
    assert all(t[g[0]] > 10.0 for g, _ in kept)  # no stretch from the first bout is kept
    assert dropped == {"no bout before": 1}


def test_a_stretch_whose_bout_before_has_no_goal_is_excluded_and_counted() -> None:
    t = np.arange(0.25, 30.0, 0.5)
    ok = np.ones(t.size, dtype=bool)
    ok[(t > 14.0) & (t < 15.0)] = False  # a gap cuts bout 1 into two stretches
    kept, dropped = refit._stretches(t, ok, _bouts([10.0, float("nan"), 30.0]))
    assert [goal for _, goal in kept] == [10.0, 10.0]
    assert dropped == {"no bout before": 1, "bout before has no goal": 1}


def test_stretches_are_cut_where_the_bout_changes() -> None:
    t = np.arange(0.25, 30.0, 0.5)
    kept, _ = refit._stretches(t, np.ones(t.size, dtype=bool), _bouts([1.0, 2.0, 3.0]))
    for g, _ in kept:
        assert np.floor(t[g[0]] / 10.0) == np.floor(t[g[-1]] / 10.0)
