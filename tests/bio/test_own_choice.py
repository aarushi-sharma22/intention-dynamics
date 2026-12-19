"""The own-choice share (D-387): its arithmetic on planted projections, the separation test, the
shuffled-label null, the fixed calls and the fly's angle ratio. No data file is read."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("own_choice", SCRIPTS / "own_choice.py")
assert spec is not None and spec.loader is not None
oc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oc)


def test_shares_place_a_trial_between_the_two_values() -> None:
    v = {"v_left": -1.0, "v_right": 1.0}
    x = np.array([1.0, -1.0, 0.0, 0.5])
    instructed = np.array(["left", "right", "left", "right"])
    actual = np.array(["right", "left", "right", "left"])
    got = oc.shares_of(x, instructed, actual, v)
    # instructed left, licked right, state at the right value: 1. At the left value: 0.
    assert got[0] == pytest.approx(1.0)
    assert got[1] == pytest.approx(1.0)
    assert got[2] == pytest.approx(0.5)
    # instructed right, licked left, state at 0.5: a quarter of the way from +1 toward -1
    assert got[3] == pytest.approx(0.25)


def test_separation_test_needs_distance_and_counts() -> None:
    rng = np.random.default_rng(0)
    left = rng.normal(-1.0, 1.0, 40)
    right = rng.normal(1.0, 1.0, 40)
    v = oc.separation(left, right)
    assert v["present"] and v["d"] > 1.5
    assert not oc.separation(left[:5], right)["present"]
    weak = oc.separation(rng.normal(0.0, 1.0, 40), rng.normal(0.1, 1.0, 40))
    assert not weak["present"]
    flipped = oc.separation(right, left)
    assert flipped["d"] < 0 and not flipped["present"]


def test_shuffled_null_sits_at_zero() -> None:
    rng = np.random.default_rng(1)
    read = {"left": rng.normal(-1.0, 0.5, 60), "right": rng.normal(1.0, 0.5, 60)}
    v = oc.separation(read["left"], read["right"])
    null = oc.shuffled_null(read, 10, v, np.random.default_rng(2))
    assert len(null) == oc.NULL_DRAWS
    assert abs(float(np.mean(null))) < 0.1


def test_calls_follow_the_fixed_thresholds() -> None:
    assert oc.call({"share": 0.7, "over_mice": [0.55, 0.85]}) == "high"
    assert oc.call({"share": 0.2, "over_mice": [0.05, 0.4]}) == "low"
    assert oc.call({"share": 0.5, "over_mice": [0.3, 0.7]}) == "undecided"
    assert oc.call({"share": None, "over_mice": None}) == "no number"


def test_pool_takes_the_mean_of_the_two_sides_and_resamples_mice() -> None:
    def row(mouse: str, sides: dict[str, tuple[float, int]]) -> dict:  # type: ignore[type-arg]
        n = sum(k for _, k in sides.values())
        return {
            "mouse": mouse,
            "session": f"{mouse}-s",
            "state": {
                "late": {
                    "shares": {
                        "mean": sum(m * k for m, k in sides.values()) / n,
                        "n": n,
                        "by_instruction": {s: m for s, (m, _) in sides.items()},
                        "by_instruction_n": {s: k for s, (_, k) in sides.items()},
                    },
                    "separation": {"present": True},
                    "null": [0.0] * oc.NULL_DRAWS,
                }
            },
        }

    rows = [
        row("a", {"left": (1.0, 10)}),
        row("b", {"right": (0.0, 10)}),
        row("c", {"left": (0.5, 10), "right": (0.5, 10)}),
        row("d", {"left": (0.75, 10), "right": (0.25, 10)}),
        row("e", {"left": (0.75, 10), "right": (0.25, 10)}),
    ]
    got = oc.pool(rows, "state", "late", "t")
    # left (10 + 5 + 7.5 + 7.5) / 40 = 0.75, right (0 + 5 + 2.5 + 2.5) / 40 = 0.25
    assert got["by_side"]["left"] == pytest.approx(0.75)
    assert got["by_side"]["right"] == pytest.approx(0.25)
    assert got["share"] == pytest.approx(0.5)
    assert got["error_weighted"] == pytest.approx(0.5)
    assert got["over_mice"][0] <= 0.5 <= got["over_mice"][1]
    # the t interval over five mice is at least as wide as the percentile one
    lo, hi = got["over_mice_percentile"]
    assert got["over_mice"][1] - got["over_mice"][0] >= hi - lo
    assert got["null"]["interval"] == [0.0, 0.0]
    assert not got["null"]["fails"]


def test_fly_numerator_wraps_about_half_the_denominator() -> None:
    # bar at 0, goal at 170: a phase 15 degrees past the goal reads near 1, not near -1
    bar, goal, phase = 0.0, 170.0, 185.0
    den = -oc.s4.wrap(bar - goal)
    num = oc.s4.wrap(phase - bar - den / 2) + den / 2
    assert float(num / den) == pytest.approx(185.0 / 170.0)


def test_fly_angle_ratio() -> None:
    # bar at 0, goal at 90, offset 0: a phase at 90 sides with the goal, at 0 with the bar
    bar = np.zeros(10)
    goal = 90.0
    for phase, want in ((90.0, 1.0), (0.0, 0.0), (45.0, 0.5), (-45.0, -0.5)):
        num = oc.s4.wrap(np.full(10, phase) - bar - 0.0)
        den = -oc.s4.wrap(bar - goal)
        assert float((num / den).mean()) == pytest.approx(want)


def test_runs_finds_contiguous_frames() -> None:
    m = np.array([0, 1, 1, 0, 1, 0, 1, 1, 1], dtype=bool)
    assert oc._runs(m) == [(1, 3), (4, 5), (6, 9)]


def test_slim_drops_only_the_session_draws() -> None:
    res = {
        "design": {},
        "numbers": [{"null": {"interval": [-0.02, 0.02]}}],
        "sessions": [
            {
                "states": [
                    {
                        "name": "ALM",
                        "state": {"late": {"shares": {"n": 5}, "null": [0.1, -0.1]}, "early": {}},
                        "random": {"late": {"null": [0.0]}},
                        "mean": {},
                    }
                ]
            }
        ],
    }
    got = oc.slim(res)
    late = got["sessions"][0]["states"][0]["state"]["late"]
    assert "null" not in late and late["shares"] == {"n": 5}
    assert "null" not in got["sessions"][0]["states"][0]["random"]["late"]
    assert got["numbers"] == res["numbers"]
    assert res["sessions"][0]["states"][0]["state"]["late"]["null"] == [0.1, -0.1]
