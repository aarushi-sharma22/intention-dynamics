"""A dropped pair is replaced by the next spare one of the drawn order (Part 5b, D-500)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import wait_axes_part5b_data as data

ORDER = [(f"a{k}", f"b{k}") for k in range(183)]


def test_the_next_spare_takes_the_dropped_pairs_place() -> None:
    used, said = data.replace(ORDER, [ORDER[7], ORDER[160]])
    assert len(used) == 180
    assert (used[7], used[160]) == (ORDER[180], ORDER[181])
    assert [u for k, u in enumerate(used) if k not in (7, 160)] == [
        u for k, u in enumerate(ORDER[:180]) if k not in (7, 160)
    ]
    assert [(x["place"], x["replaced_by"]) for x in said] == [
        ("train", ["a180", "b180"]),
        ("stop", ["a181", "b181"]),
    ]


def test_a_replacement_can_be_dropped_and_a_dropped_spare_is_passed_over() -> None:
    used, _ = data.replace(ORDER, [ORDER[7], ORDER[180]])
    assert used[7] == ORDER[181]
    used, said = data.replace(ORDER, [ORDER[180], ORDER[7]])
    assert used[7] == ORDER[181]
    assert said[0] == {"pair": ["a180", "b180"], "place": "spare"}


def test_an_unknown_pair_or_no_spare_left_stops_it() -> None:
    with pytest.raises(SystemExit, match="not among"):
        data.replace(ORDER, [("x", "y")])
    with pytest.raises(SystemExit, match="no spare"):
        data.replace(ORDER, ORDER[:4])


def test_no_drop_changes_nothing() -> None:
    assert data.replace(ORDER, []) == (ORDER[:180], [])
