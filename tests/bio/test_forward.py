"""The forward model: its forms, its generator, its operations and its two fits (D-436, D-437)."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio import forward as fw
from intention.bio import forward_fit as ff
from intention.bio import forward_ring as fr


@pytest.mark.parametrize("form", ["two", "eight", "four"])
def test_every_stable_point_holds_still_with_slope_minus_k(form: str) -> None:
    k, h = 1.7, 1e-5
    for at in fw.points(form):
        assert np.allclose(fw.drift(form, at[None, :], k), 0.0, atol=1e-12)
        ways = [at] if form == "two" else [at, np.array([-at[1], at[0]])]
        for way in ways:
            got = fw.drift(form, (at + h * way)[None, :], k)[0] @ way / h
            assert got == pytest.approx(-k, rel=1e-3)


def test_nothing_pulls_the_ring_along_its_angle() -> None:
    a = np.linspace(0, 6, 13)
    x = np.column_stack([np.cos(a), np.sin(a)])
    assert np.allclose(fw.drift("ring", x, 3.0), 0.0, atol=1e-12)


def test_the_portable_generator_is_mulberry32_and_normal() -> None:
    def reference(seed: int, n: int) -> list[float]:
        out, a = [], seed
        for _ in range(n):
            a = (a + 0x6D2B79F5) & fw.MASK
            t = ((a ^ (a >> 15)) * (a | 1)) & fw.MASK
            t = ((t + ((t ^ (t >> 7)) * (t | 61))) & fw.MASK) ^ t
            out.append((t ^ (t >> 14)) / 4294967296)
        return out

    assert fw.Portable(7)._uniform(0, 50).tolist() == reference(7, 50)
    one, two = fw.Portable(3), fw.Portable(3)
    assert np.array_equal(one.draw(30), np.concatenate([two.draw(10), two.draw(20)]))
    z = fw.Portable(11).draw(200_000)
    assert abs(z.mean()) < 0.01 and abs(z.var() - 1) < 0.02


def test_a_small_push_returns_half_way_in_ln2_over_k() -> None:
    p = fw.Params(2.0, 1e-6, 2.0)
    still = fw.simulate("two", p, 2, fw.Portable(1), every=1)
    moved = fw.simulate("two", p, 2, fw.Portable(1), push=fw.Push(0.01, 0.5), every=1)
    assert fw.return_time(still, moved, 0.5) == pytest.approx(np.log(2) / 2.0, rel=0.02)


def test_a_full_removal_takes_the_whole_choice_and_the_outside_share_gives_it_back() -> None:
    p = fw.Params(2.0, 0.4, 1.7, 0.05)
    got = fw.drive_curve("two", p, fw.Removal(0.0, 0.8), np.array([0.0, 0.5, 1.0]), 20_000, 1)
    none, half, all_ = got["drive_share"]
    assert none == pytest.approx(1.0, abs=0.04)
    assert none > half > all_


def test_one_side_holds_half_of_what_both_hold() -> None:
    assert fw.Removal(0, 1, q=0.2).left == pytest.approx(0.2)
    assert fw.Removal(0, 1, q=0.2, sides=1).left == pytest.approx(0.6)


def test_the_centre_version_loses_nothing_when_the_light_runs_to_the_cue() -> None:
    p = fw.Params(2.0, 0.1, 1.0)
    held = fw.simulate("two", p, 500, fw.Fast(1), removal=fw.Removal(0.2, 1.0, 0.1, held=True))
    noisy = fw.simulate("two", p, 5000, fw.Fast(1), removal=fw.Removal(0.2, 1.0, 0.0))
    assert fw.correct_share(held) == 1.0
    assert fw.correct_share(noisy) == pytest.approx(0.5, abs=0.03)


def test_own_choice_is_one_when_errors_sit_at_the_reported_option() -> None:
    end = np.array([[1.0], [1.0], [-1.0]])
    run = fw.Run("two", np.zeros(1), np.zeros((1, 1)), end, end)
    assert fw.own_choice(run) == (pytest.approx(1.0), 1)
    angle = 2 * np.pi * 3 / 8
    far = np.array([[1.0, 0.0], [np.cos(angle), np.sin(angle)]])
    assert fw.own_choice(fw.Run("eight", np.zeros(1), np.zeros((1, 2)), far, far))[0] == 1.0


def test_the_moments_match_a_simulation() -> None:
    k, s, v0, bins = 2.0, 0.9, 0.4, 20
    var, unit = ff.curves(k, s, np.array([v0]), bins, 1.0 / bins)
    rng = np.random.default_rng(0)
    n, per = 60_000, 20
    h = 1.0 / bins / per
    x = 1.0 + np.sqrt(v0) * rng.standard_normal(n)
    seen = []
    for b in range(bins):
        seen.append(x.copy())
        for _ in range(per if b < bins - 1 else per // 2):
            x += 0.5 * k * (x - x**3) * h + s * np.sqrt(h) * rng.standard_normal(n)
    assert np.allclose([v.var() for v in seen], var[0], rtol=0.03)
    assert np.mean(seen[-2:], axis=0)[x > 0].mean() == pytest.approx(unit[0], rel=0.01)


def test_the_weights_undo_the_training_trials_taken_from_the_correct_ones() -> None:
    rng = np.random.default_rng(1)
    n = 40_000
    right = rng.random(n) < 0.8
    z = np.where(right, 1.0, -1.0)[:, None] + 0.1 * rng.standard_normal((n, 12))
    side = np.ones(n, dtype=np.int8)
    side[: n // 2] = -1
    train = np.zeros(n, dtype=bool)
    train[rng.choice(np.flatnonzero(right), right.sum() // 2, replace=False)] = True
    part = ff.session_part("a", z, side, right, train)
    assert part is not None
    assert np.allclose(part.total / part.weight, 4 * 0.8 * 0.2, rtol=0.03)
    assert part.r2 == pytest.approx(0.01, rel=0.1)


def test_planted_k_and_s_come_back_on_the_line() -> None:
    bins, bin_s = 30, 0.05
    table = ff.Table.build(bins)
    rows = [ff.Layout(f"m{i // 4}", 100, 100, 0.2) for i in range(80)]
    for k, s in ((1.5, 0.8), (0.0, 0.8)):
        rng = np.random.default_rng(5)
        parts = ff.twin_sessions(rows, ff.Plant(k, s, 0.4), bins, bin_s, rng)
        got = ff.fit(table, parts, bin_s, 200, 1)
        assert got.s == pytest.approx(s, rel=0.2)
        assert got.k == pytest.approx(k, abs=0.4)
        assert got.k_ci[0] <= got.k <= got.k_ci[1] + 1e-9


def test_planted_k_and_s_come_back_on_the_ring() -> None:
    v0, dt, frames = (0.3, 0.03), 0.2, 15
    table = fr.table(v0, dt, frames, trials=1500)
    rows = [fr.Layout(f"f{i // 2}", [frames] * 30, (0.01, 0.005)) for i in range(40)]
    rng = np.random.default_rng(2)
    parts = fr.twin_parts(rows, 0.8, 0.25, v0, dt=dt, frames=frames, rng=rng)
    got = fr.fit(table, parts, dt, 200, 1)
    assert got.s == pytest.approx(0.25, rel=0.2)
    assert got.k == pytest.approx(0.8, rel=0.5)


def test_the_fixed_part_is_an_offsets_variance_when_nothing_else_lasts() -> None:
    rng = np.random.default_rng(0)
    side = np.where(rng.random(4000) < 0.5, 1, -1).astype(np.int8)
    z = side[:, None] + 0.6 * rng.standard_normal((4000, 1)) + rng.standard_normal((4000, 30))
    correct, train = np.ones(4000, dtype=bool), np.zeros(4000, dtype=bool)
    got = ff.session_part("a", z, side, correct, train, "offset")
    plain = ff.session_part("a", z, side, correct, train)
    assert got is not None and plain is not None
    assert got.fixed / got.weight == pytest.approx(0.36, abs=0.03)
    assert plain.fixed == 0.0
    assert (plain.total - got.total) / got.weight == pytest.approx(got.fixed / got.weight)
    assert np.abs(got.total / got.weight).max() < 0.1
