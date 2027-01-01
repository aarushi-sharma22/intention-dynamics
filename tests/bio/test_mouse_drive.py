"""The mouse drive share from behaviour, Part 1b (D-385): its arithmetic, its resampling and
its refusal to decode when a declared list differs from D-131's record. No data file is read."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("mouse_drive", SCRIPTS / "mouse_drive.py")
assert spec is not None and spec.loader is not None
md = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md)


def counts(correct: int, incorrect: int, no_response: int = 0, early_lick: int = 0) -> Any:
    return {
        "correct": correct,
        "incorrect": incorrect,
        "no_response": no_response,
        "early_lick": early_lick,
    }


def session(name: str, mouse: str, c: tuple[int, int], s: tuple[int, int]) -> dict[str, Any]:
    return {
        "session": name,
        "mouse": mouse,
        "control": {"left": counts(*c), "right": counts(*c)},
        "silenced": {"left": counts(*s), "right": counts(*s)},
    }


def test_share_and_drive_arithmetic() -> None:
    assert md.share(counts(80, 20)) == pytest.approx(0.8)
    assert md.no_response_rate(counts(80, 20, no_response=100)) == pytest.approx(0.5)
    assert md.share(counts(0, 0)) is None
    # control 0.8, silenced 0.65: the fall 0.15 over 0.3 above chance
    assert md.drive(0.8, 0.65) == pytest.approx(0.5)
    assert md.drive(0.8, 0.8) == pytest.approx(0.0)
    assert md.drive(0.5, 0.4) is None
    assert md.drive(None, 0.4) is None


def test_point_pools_sessions_and_averages_sides() -> None:
    sessions = [session("a", "m1", (80, 20), (65, 35)), session("b", "m2", (80, 20), (65, 35))]
    assert md.point(sessions) == pytest.approx(0.5)
    assert md.point(sessions, ("left",)) == pytest.approx(0.5)
    # one side untouched, the other at chance: the mean of the sides gives half the fall
    lop = {
        "session": "c",
        "mouse": "m3",
        "control": {"left": counts(80, 20), "right": counts(80, 20)},
        "silenced": {"left": counts(50, 50), "right": counts(80, 20)},
    }
    assert md.point([lop]) == pytest.approx(0.5)
    assert md.point([lop], ("left",)) == pytest.approx(1.0)


def test_interval_covers_a_planted_drive_share() -> None:
    rng = np.random.default_rng(3)
    sessions = []
    for i in range(20):
        c = int(rng.binomial(100, 0.8))
        s = int(rng.binomial(60, 0.65))
        sessions.append(session(f"s{i}", f"m{i % 5}", (c, 100 - c), (s, 60 - s)))
    lo, hi = md.interval(sessions, "sessions", 1)
    assert lo < 0.5 < hi
    lo_m, hi_m = md.interval(sessions, "mice", 1)
    assert lo_m < 0.5 < hi_m
    assert md.interval(sessions, "sessions", 1) == md.interval(sessions, "sessions", 1)


def test_resample_over_mice_keeps_whole_mice() -> None:
    sessions = [session(f"s{i}", f"m{i // 2}", (80, 20), (65, 35)) for i in range(6)]
    drawn = md.resample(sessions, "mice", np.random.default_rng(0))
    by_mouse: dict[str, int] = {}
    for s in drawn:
        by_mouse[s["mouse"]] = by_mouse.get(s["mouse"], 0) + 1
    assert all(n % 2 == 0 for n in by_mouse.values())


def test_difference_of_two_groups() -> None:
    a = [session(f"a{i}", "m1", (80, 20), (65, 35)) for i in range(10)]
    b = [session(f"b{i}", "m2", (80, 20), (74, 26)) for i in range(10)]
    got = md.difference(a, b, 5)
    assert got["point"] == pytest.approx(0.3)
    assert got["interval"][0] <= got["point"] + 1e-9
    assert got["interval"][1] >= got["point"] - 1e-9


def test_summarise_reports_every_row() -> None:
    sessions = [session(f"s{i}", f"m{i % 3}", (80, 20, 10, 5), (65, 35, 20, 5)) for i in range(9)]
    got = md.summarise("t", sessions, "drive share")
    assert got["sessions"] == 9 and got["mice"] == 3
    assert got["drive"] == pytest.approx(0.5)
    assert set(got["by_side"]) == {"left", "right"}
    assert got["no_response_rate"]["control"] == pytest.approx(10 / 110)
    assert got["early_lick_share"]["control"] == pytest.approx(5 / 115)


def test_t_interval_is_centred_on_the_point_and_wider_with_few_mice() -> None:
    rng = np.random.default_rng(3)
    sessions = [
        session(f"s{i}", f"m{i % 4}", (80, 20), (int(rng.integers(55, 75)), 35)) for i in range(12)
    ]
    lo, hi = md.t_interval(sessions, 7)
    centre = md.point(sessions)
    assert (lo + hi) / 2 == pytest.approx(centre)
    plo, phi = md.interval(sessions, "mice", 7)
    assert hi - lo >= phi - plo
    assert md.t_interval(sessions[:1], 7) is None


def test_difference_has_a_t_interval_centred_on_its_point_and_narrower_with_more_mice() -> None:
    rng = np.random.default_rng(11)
    xs, ys = rng.normal(0.5, 0.1, 1000), rng.normal(0.2, 0.05, 1000)
    lo, hi = md.difference_t(0.3, xs, ys, 4, 4)
    assert (lo + hi) / 2 == pytest.approx(0.3)
    wide = hi - lo
    lo, hi = md.difference_t(0.3, xs, ys, 30, 30)
    assert hi - lo < wide
    # the spread of draws, scaled up, and t above the normal quantile
    assert hi - lo > 2 * 1.96 * np.sqrt(np.var(xs, ddof=1) + np.var(ys, ddof=1))
    a = [session(f"a{i}", f"m{i % 4}", (80, 20), (60 + i, 40 - i)) for i in range(12)]
    b = [session(f"b{i}", f"n{i % 5}", (80, 20), (70 + i % 3, 30 - i % 3)) for i in range(15)]
    got = md.difference(a, b, 5)
    assert got["mice"] == [4, 5]
    assert sum(got["interval_t"]) / 2 == pytest.approx(got["point"])


def test_spread_between_mice_is_zero_for_alike_mice_and_found_for_unlike_ones() -> None:
    alike = [session(f"s{i}", f"m{i % 6}", (8000, 2000), (6500, 3500)) for i in range(12)]
    got = md.between_mouse_spread(alike, 1)
    assert got["mice"] == 6 and got["left_out"] == []
    assert got["spread_weighted"] == pytest.approx(0.0, abs=0.02)
    assert got["spread_unweighted"] == pytest.approx(0.0, abs=0.02)
    # each mouse its own drive share, 0 to 1 in steps of 0.2, with counts large enough that the
    # sampling variance is small: the spread found is near the planted shares' own spread
    unlike = [
        session(f"u{k}", f"m{k}", (8000, 2000), (8000 - 3000 * k // 5, 2000 + 3000 * k // 5))
        for k in range(6)
    ]
    got = md.between_mouse_spread(unlike, 1)
    planted = np.std([k / 5 for k in range(6)], ddof=1)
    assert got["spread_weighted"] == pytest.approx(planted, rel=0.1)
    assert got["spread_unweighted"] == pytest.approx(planted, rel=0.1)
    # a mouse with no responded silenced trial on one side has no share and is left out
    lone = {
        "session": "z",
        "mouse": "mz",
        "control": {"left": counts(80, 20), "right": counts(80, 20)},
        "silenced": {"left": counts(0, 0), "right": counts(5, 5)},
    }
    assert md.between_mouse_spread([*alike, lone], 1)["left_out"] == ["mz"]


def test_a_declared_list_of_another_size_is_refused_before_any_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = SimpleNamespace(
        sidecar=SimpleNamespace(session_id="x"), trials={"trial_id": np.arange(5)}
    )
    aset = SimpleNamespace(rows={"score half": SimpleNamespace(size=4)})
    monkeypatch.setattr(md.analysis_set, "build", lambda _s: aset)
    with pytest.raises(md.DeclaredMismatchError):
        md.inagaki_declared(session, 5)


def test_counter_writes_counts_and_nothing_per_trial() -> None:
    labels = {1: (0.2, "left"), 2: (0.2, "left"), 3: (0.3, "right")}
    count = md.counter(labels)
    got = count({1: ("correct", "left"), 2: ("incorrect", "right"), 3: ("no_response", "")})
    assert got["0.2"]["left"] == counts(1, 1)
    assert got["0.3"]["right"] == counts(0, 0, no_response=1)
    assert "1" not in str(got.keys())


def test_paired_difference_is_narrower_than_the_unpaired_one_on_shared_mice() -> None:
    """Statistics review S2: a two sided cell and its one sided cell share mice and controls, so
    the paired interval draws the mice of both together and is the narrower of the two."""
    rng = np.random.default_rng(3)
    both, one = [], []
    for i in range(24):
        mouse, cut = f"m{i % 8}", int(rng.integers(0, 12))
        both.append(session(f"s{i}", mouse, (80, 20), (60 - cut, 40 + cut)))
        one.append(session(f"s{i}", mouse, (80, 20), (66 - cut, 34 + cut)))
    paired = md.paired_difference(both, one, 7)
    unpaired = md.difference(both, one, 7)
    assert paired["point"] == pytest.approx(unpaired["point"])
    assert paired["mice"] == 8
    lo, hi = paired["interval_t"]
    assert lo <= paired["point"] <= hi
    width = unpaired["interval_t"][1] - unpaired["interval_t"][0]
    assert hi - lo < width
