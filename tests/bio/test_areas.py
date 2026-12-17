"""The test of ALM with other areas against ALM alone, on planted data."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio import areas


def planted(seed: int, one: bool = True, units: int = 60, trials: int = 160) -> areas.Rates:
    """A session of two sets of units, ALM's first. They read one state or two, and the lick follows
    ALM's state, or both states when there are two."""
    rng = np.random.default_rng(seed)
    side = np.where(np.arange(trials) % 2 == 0, 1, -1).astype(np.int8)
    states = np.stack([side * (1.0 + 0.9 * rng.standard_normal(trials)) for _ in range(2)])
    drive = states[0] if one else states.sum(axis=0)
    correct = side * drive + 0.4 * rng.standard_normal(trials) > 0
    read = np.repeat([0, 0 if one else 1], units)
    bins = 30
    rates = rng.standard_normal(2 * units)[:, None, None] * states[read][:, :, None]
    rates = rates + 3.0 * rng.standard_normal((2 * units, trials, bins))
    train = np.zeros(trials, dtype=bool)
    for sign in (1, -1):
        good = np.flatnonzero(correct & (side == sign))
        train[good[: good.size // 2]] = True
    when = np.arange(bins)
    return areas.Rates(f"m{seed % 6}", f"s{seed}", rates, side, correct, train,
                       when >= 18, when >= 28, when >= 10)  # fmt: skip


def result(one: bool, known: bool = False, units: int = 60) -> areas.Result:
    rows, animals = [], []
    for i in range(24):
        s = planted(i, one, units)
        alm, others = np.arange(units), np.arange(units, 2 * units)
        got = areas.moments(s, alm, None if known else others, np.random.default_rng(i), 4)
        assert got is not None
        rows.append(got)
        animals.append(s.animal)
    return areas.pooled(rows, animals)


def test_area_names_hold_the_four_areas_and_no_cortex():
    names = areas.area_names()
    assert set(names.values()) == set(areas.AREAS)
    assert names["Caudoputamen"] == "striatum"
    assert names["Midbrain reticular nucleus"] == "midbrain"
    assert names["Gigantocellular reticular nucleus"] == "medulla"
    assert names["Ventral medial nucleus of the thalamus"] == "thalamus"
    for outside in ("Secondary motor area", "Orbital area", "Pontine reticular nucleus"):
        assert not any(n.startswith(outside) for n in names)


def test_parts_deal_every_unit_once():
    got = areas.parts(43, 4, np.random.default_rng(1))
    assert sorted(np.concatenate(got).tolist()) == list(range(43))
    assert {p.size for p in got} <= {10, 11}


def test_one_state_leaves_nothing_for_the_other_areas_to_add():
    got = result(one=True)
    assert got.mice == 6
    assert abs(got.value[2]) < 0.1
    assert abs(got.value[3]) < 0.1
    assert got.reading.startswith("ALM already carries")


def test_two_states_are_held_between_the_areas():
    got = result(one=False)
    assert got.value[2] == pytest.approx(1.0, abs=0.3)
    assert got.value[3] == pytest.approx(1.0, abs=0.3)
    assert got.reading.startswith("held between")


def test_two_groups_of_one_area_pass_the_known_answer():
    assert result(one=False, known=True).same


def test_the_slope_does_not_depend_on_the_number_of_units():
    few, many = result(one=True, units=24).value[0], result(one=True, units=120).value[0]
    assert few == pytest.approx(many, rel=0.15)


def test_a_session_without_training_trials_on_a_side_gives_nothing():
    s = planted(1)
    bare = areas.Rates(s.animal, s.session, s.rates, s.side, s.correct, s.train & (s.side == 1),
                       s.window, s.end, s.wait)  # fmt: skip
    units = np.arange(60)
    assert areas.moments(bare, units, units + 60, np.random.default_rng(0), 1) is None


def test_a_unit_that_stops_recording_is_filled_with_its_own_mean():
    counts = np.arange(12, dtype=np.uint16).reshape(1, 4, 3)
    present = np.array([[True, True, False, True]])
    got = areas.recorded(counts, present, 0.5)
    assert got[0, 0].tolist() == [0.0, 2.0, 4.0]
    assert got[0, 2] == pytest.approx(got[0, [0, 1, 3]].mean(axis=0))


def test_the_plain_slope_is_larger_for_the_joint_coordinate_of_one_state():
    units = np.arange(60)
    rows = []
    for i in range(24):
        got = areas.plain(planted(i), units, units + 60, np.random.default_rng(i))
        assert got is not None
        rows.append(got)
    m = np.sum(rows, axis=0)
    alm, others, joint = m[0] / m[1], m[2] / m[3], m[4] / m[5]
    assert joint > max(alm, others)


def test_leaving_out_mice_gives_the_known_interval_of_a_mean():
    x = np.array([1.0, 2.0, 4.0, 7.0])

    def mean(m: int) -> np.ndarray:
        return np.array([x[np.arange(4) != m].mean()])

    mid, low, high = areas.over_mice(mean, 4)
    se = x.std(ddof=1) / 2.0
    assert mid[0] == pytest.approx(3.5)
    assert high[0] - mid[0] == pytest.approx(3.182446 * se, rel=1e-5)
    assert mid[0] - low[0] == pytest.approx(high[0] - mid[0])


@pytest.mark.parametrize(("s", "t_low", "start"), [
    ((-0.1, 0.2), 0.5, "ALM already carries"),
    ((0.1, 0.2), 0.5, "ALM already carries"),
    ((0.1, 0.4), 0.5, "held between"),
    ((0.1, 0.4), -0.1, "the lick follows the other areas"),
    ((-0.1, 0.4), 0.5, "not settled"),
])  # fmt: skip
def test_readings_follow_the_table(s, t_low, start):
    assert areas.reading(s, t_low).startswith(start)
