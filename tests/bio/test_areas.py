"""The test of ALM with other areas against ALM alone, on planted data."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio import areas


def planted(seed: int, units: int, noise: float = 3.0, trials: int = 160) -> areas.Rates:
    """A session whose units read one state with independent noise, the lick following the state."""
    rng = np.random.default_rng(seed)
    side = np.where(np.arange(trials) % 2 == 0, 1, -1).astype(np.int8)
    state = side + 0.9 * rng.standard_normal(trials)
    correct = side * state + 0.4 * rng.standard_normal(trials) > 0
    gain = rng.standard_normal(units)
    bins = 30
    rates = gain[:, None, None] * state[None, :, None] + noise * rng.standard_normal(
        (units, trials, bins)
    )
    train = np.zeros(trials, dtype=bool)
    for sign in (1, -1):
        good = np.flatnonzero(correct & (side == sign))
        train[good[: good.size // 2]] = True
    when = np.arange(bins)
    return areas.Rates(f"m{seed % 6}", f"s{seed}", rates, side, correct, train,
                       when >= 18, when >= 28, when >= 10)  # fmt: skip


def test_area_names_hold_the_four_areas_and_no_cortex():
    names = areas.area_names()
    assert set(names.values()) == set(areas.AREAS)
    assert names["Caudoputamen"] == "striatum"
    assert names["Midbrain reticular nucleus"] == "midbrain"
    assert names["Gigantocellular reticular nucleus"] == "medulla"
    assert names["Ventral medial nucleus of the thalamus"] == "thalamus"
    for outside in ("Secondary motor area", "Orbital area", "Pontine reticular nucleus"):
        assert not any(n.startswith(outside) for n in names)


def test_the_straight_line_is_exact_on_its_own_form():
    def strength(n: float) -> float:
        return 1.0 / (0.7 + 12.0 / n)

    assert areas.unlimited(strength(60), strength(30)) == pytest.approx(0.7)
    assert areas.foretold(strength(30), strength(15)) == pytest.approx(strength(60))


def test_parts_deal_every_unit_once():
    got = areas.parts(43, 4, np.random.default_rng(1))
    assert sorted(np.concatenate(got).tolist()) == list(range(43))
    assert {p.size for p in got} <= {10, 11}


def test_scatter_is_larger_for_fewer_units():
    s = planted(3, 80, noise=6.0)
    assert areas.scatter(s, np.arange(8), 1) > areas.scatter(s, np.arange(80), 1) > 0.0


def test_one_state_gives_the_same_unlimited_strength_from_few_and_many_units():
    sessions = [planted(i, 60) for i in range(24)]
    pool = areas.Pool.build(sessions)
    assert pool.mice == 6

    def limit(count: int) -> float:
        rng = np.random.default_rng(5)
        sets = [areas.parts(count, 2, rng) for _ in range(8)]

        def pooled(units: np.ndarray) -> np.ndarray:
            return np.concatenate([s.toward * areas.coordinate(s, units) for s in sessions])

        full = pool.strength(pooled(np.arange(count)))
        half = pool.mean_strength([pooled(u) for pair in sets for u in pair])
        assert half < full
        return 1.0 / areas.unlimited(full, half)

    assert limit(20) == pytest.approx(limit(60), rel=0.15)


def test_leaving_out_mice_gives_the_known_interval_of_a_mean():
    x = np.array([1.0, 2.0, 4.0, 7.0])

    def mean(m: int) -> np.ndarray:
        return np.array([x[np.arange(4) != m].mean()])

    mid, low, high = areas.over_mice(mean, 4)
    se = x.std(ddof=1) / 2.0
    assert mid[0] == pytest.approx(3.5)
    assert high[0] - mid[0] == pytest.approx(3.182446 * se, rel=1e-5)
    assert mid[0] - low[0] == pytest.approx(high[0] - mid[0])


@pytest.mark.parametrize(("a", "b", "start"), [
    ((0.3, 0.5), (0.3, 0.6), "the lick follows something"),
    ((0.3, 0.5), (0.9, 1.1), "the lick follows the other areas'"),
    ((0.3, 0.5), (0.7, 0.9), "the other areas hold something"),
    ((0.9, 1.1), (0.3, 0.5), "ALM already carries"),
    ((0.7, 0.9), (0.3, 0.5), "not settled"),
])  # fmt: skip
def test_readings_follow_the_table(a, b, start):
    assert areas.reading(a, b).startswith(start)
