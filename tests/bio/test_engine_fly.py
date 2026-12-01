"""The engine's fly slot, fly v1: its rows and refusals, the ring's pieces, the channels, and the
composed gain from the scene to the goal (`docs/bio/2026-11-30_engine_fly_v1_spec.md`), with fly
v1.1's goal changes and the trained map's falloff
(`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`)."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import (
    SPECIES,
    FlyLight,
    FlyTrial,
    Jump,
    Parameters,
    Refusal,
    Training,
    run_trial,
)
from intention.bio.engine.fly import offset_at
from intention.bio.engine.fly_presets import maimon_light_read
from intention.bio.engine.params import Param
from intention.bio.engine.ring import (
    GRID,
    PeriodicSpline,
    forward_filter,
    transition,
    wrap,
)

JUMP_AT = 2.0


def _without(key: str) -> Parameters:
    p = Parameters.load()
    return Parameters({k: v for k, v in p.rows.items() if k != key}, p.source)


def _with(**rows: object) -> Parameters:
    """The table with the given rows replaced, keys written with dots as double underscores."""
    p = Parameters.load()
    more = {
        k.replace("__", "."): Param(k.replace("__", "."), v, "B", "test") for k, v in rows.items()
    }
    return Parameters(p.rows | more, p.source)


def _movement(read: np.ndarray, times: np.ndarray, at: float) -> np.ndarray:
    """D-266's movement on each run: the circular mean of the reads 1 s to 2 s after ``at`` less
    the mean over the 1 s before, NaN where either window has no read."""
    before, after = (times >= at - 1) & (times < at), (times >= at + 1) & (times <= at + 2)
    ok = np.isfinite(read)
    z = np.exp(1j * np.deg2rad(np.nan_to_num(read)))
    zb = np.where(ok & before, z, 0).sum(axis=1)
    za = np.where(ok & after, z, 0).sum(axis=1)
    have = (ok & before).any(axis=1) & (ok & after).any(axis=1)
    return np.where(have, np.rad2deg(np.angle(za * np.conj(zb))), np.nan)


def test_the_fly_slot_is_built_and_needs_a_fly_trial() -> None:
    assert SPECIES["fly"] and not SPECIES["monkey"]
    out = run_trial(FlyTrial("mussellspires2024", 1.0), 3)
    assert out.goal.shape == out.compass.shape == (3, out.times.size)
    assert out.used["fly.comparator"] == "E" and out.used["fly.compass.turning"] == "E"
    assert out.used["fly.gate"] == "B"


def test_a_missing_fly_row_is_refused() -> None:
    with pytest.raises(Refusal, match=r"no row for fly\.gate"):
        run_trial(FlyTrial("mussellspires2024", 1.0), 3, params=_without("fly.gate"))
    with pytest.raises(Refusal, match=r"no row for fly\.read\.nowhere"):
        run_trial(FlyTrial("nowhere", 1.0), 3)
    light = FlyLight("compass", 90.0, 0.2, 0.5, "no-such-cell")
    with pytest.raises(Refusal, match=r"no row for fly\.light\.compass\.kim2017_bump_shifting"):
        run_trial(FlyTrial("kim2017_bump_shifting", 1.0, scene=False, lights=(light,)), 3)
    with pytest.raises(Refusal, match=r"no row for fly\.light\.goal\.kim2017_bump_shifting"):
        run_trial(FlyTrial("kim2017_bump_shifting", 1.0, lights=(FlyLight("goal", 90, 0, 1),)), 3)
    with pytest.raises(Refusal, match="has no cells"):
        run_trial(FlyTrial("mussellspires2024", 1.0), 3, spike_units=4)


def test_the_periodic_spline_wraps_and_fits() -> None:
    sp = PeriodicSpline(12)
    theta = np.linspace(-180, 180, 721)
    b = sp.basis(theta)
    assert np.allclose(b.sum(axis=1), 1.0)
    assert np.allclose(b[0], b[-1])
    truth = 30 * np.sin(np.deg2rad(theta)) + 10 * np.cos(2 * np.deg2rad(theta))
    coef = sp.fit(theta[:-1], truth[:-1])
    assert abs(coef.mean()) < 1e-12
    assert np.max(np.abs(sp.value(coef, theta) - truth)) < 1.0
    # the drift and its slope join where the ends meet
    eps = 1e-4
    ends = sp.value(coef, np.array([-180 + eps, 180 - eps, -180 + 2 * eps, 180 - 2 * eps]))
    assert abs(ends[0] - ends[1]) < 1e-2
    assert abs((ends[2] - ends[0]) - (ends[1] - ends[3])) < 1e-4


def test_the_wrapped_transition_carries_mass_across_the_ends_and_the_filter_tracks() -> None:
    t = transition(lambda x: np.full_like(x, 40.0), sigma=5.0, dt=0.1)
    assert np.allclose(t.sum(axis=1), 1.0)
    start = np.zeros(GRID.size)
    start[np.argmin(np.abs(GRID - 179.0))] = 1.0
    moved = start @ t
    mean = np.rad2deg(np.angle((moved * np.exp(1j * np.deg2rad(GRID))).sum()))
    assert abs(wrap(mean - (179.0 + 4.0))) < 1.5

    rng = np.random.default_rng(4)
    frames, dt, sigma, r = 600, 0.2, 11.5, 7.0**2
    truth = np.asarray(wrap(np.cumsum(sigma * np.sqrt(dt) * rng.standard_normal(frames))))
    reads = np.asarray(wrap(truth + np.sqrt(r) * rng.standard_normal(frames)))
    readable = rng.random(frames) >= 0.34
    mean, length = forward_filter(reads, readable, r, transition(np.zeros_like, sigma, dt))
    err_filter = np.abs(wrap(mean - truth))[readable]
    err_read = np.abs(wrap(reads - truth))[readable]
    assert np.median(err_filter) < np.median(err_read)
    masked = np.flatnonzero(~readable[1:]) + 1
    assert np.all(length[masked] <= length[masked - 1] + 1e-12)


def test_the_goal_light_holds_the_bump_short_of_the_site_and_it_returns() -> None:
    """The light's strength is solved on the landing read at D-266's frame (D-276), so the bump
    sits short of the site under the light and, the valley having no rim within 180°, returns."""
    p = Parameters.load()
    assert p.get("fly.goal.width") == 180.0
    spec = FlyTrial("mussellspires2024_chr", 36.0, scene=False, noise=False,
                    lights=(FlyLight("goal", 150.0, 0.0, 30.0),))  # fmt: skip
    for stiffness in ("low", "middle", "high"):
        out = run_trial(replace(spec, stiffness=stiffness), 1)
        at = int(np.searchsorted(out.times, 30.0)) - 1  # the last frame under the light
        assert 0.5 * 150.0 < out.goal[0, at] < 150.0
        assert abs(out.goal[0, -1]) < abs(out.goal[0, at]) / 2


def test_the_goal_light_lands_at_the_measured_share_read_as_d266_read_it() -> None:
    p = Parameters.load()
    target = p.get("fly.light.goal.mussellspires2024_chr")["landing_share"]
    for stiffness in ("high",):  # the end where the bump starts back fastest after the light
        r = maimon_light_read(p, 300, 5, stiffness, gap_s=0.6)
        share = r["share"][np.isfinite(r["share"])]
        rng = np.random.default_rng(0)
        se = float(np.std([np.median(rng.choice(share, share.size)) for _ in range(300)]))
        assert abs(float(np.median(share)) - target) < 3 * se + 0.01, (stiffness, se)


def test_the_compass_returns_toward_its_pre_push_place_and_the_gate_carries_the_goal() -> None:
    p = Parameters.load()
    gain = p.get("fly.gate")["gain"]
    light = FlyLight("compass", 120.0, 0.5, 1.49, "90-135")
    out = run_trial(FlyTrial("kim2017_bump_shifting", 8.0, scene=False, noise=False,
                             lights=(light,)), 1)  # fmt: skip
    off = int(np.searchsorted(out.times, 1.49))
    assert out.compass[0, off] > 60.0
    assert abs(out.compass[0, -1]) < out.compass[0, off]
    assert np.allclose(out.anchor, 0.0)
    assert np.allclose(out.goal, gain * out.compass, atol=1e-6)
    assert np.allclose(out.goal, out.valley, atol=1e-6)


def test_closed_loop_turns_the_compass_onto_the_goal() -> None:
    out = run_trial(FlyTrial("mussellspires2024", 10.0, goal_deg=60.0, loop="closed",
                             noise=False), 1)  # fmt: skip
    assert abs(out.compass[0, 0]) < 1e-9
    assert abs(wrap(out.compass[0, -1] - out.goal[0, -1])) < 2.0
    assert abs(out.goal[0, -1] - 60.0) < 1.0
    assert abs(out.turning[0, -1]) < 2.0 < abs(out.turning[0, 0])


def test_training_shifts_the_offset_inside_its_span_and_less_by_the_falloff_outside() -> None:
    p = Parameters.load()
    share = p.get("fly.training.one_bar")["after"]
    half = p.get("fly.training.edge")["half_deg"]
    train = Training("one_bar", 90.0, span_deg=(-30.0, 30.0))
    for heading, expected in ((0.0, share * 90.0), (120.0, share * 90.0 * 2.0 ** (-90.0 / half))):
        spec = FlyTrial("kim2019_one_bar", 1.0, course=((0.0, heading), (1.0, heading)),
                        training=train, noise=False)  # fmt: skip
        out = run_trial(spec, 1)
        assert np.allclose(wrap(out.compass[0] - out.heading[0]), expected, atol=1e-6)
    late = Training("one_bar", 90.0, when="195 s")
    out = run_trial(FlyTrial("kim2019_one_bar", 1.0, training=late, noise=False), 1)
    assert np.allclose(out.compass[0], Parameters.load().get("fly.training.one_bar")["195 s"] * 90)
    with pytest.raises(Refusal, match="trained share"):
        run_trial(FlyTrial("kim2019_one_bar", 1.0, training=Training("one_bar", 90, when="1 h")), 1)


def test_the_falloff_halves_the_shift_at_its_half_distance_and_wraps_across_zero() -> None:
    span = (330.0, 30.0)
    angles = np.array([0.0, 30.0, 40.0, 50.0, 180.0, -50.0])
    got = offset_at(angles, 5.0, 80.0, span, 20.0)
    want = 5.0 + 80.0 * np.array([1.0, 1.0, 0.5**0.5, 0.5, 2.0 ** (-150.0 / 20.0), 0.5])
    assert np.allclose(got, want)
    assert np.allclose(offset_at(angles, 5.0, 80.0, span, None), 85.0)
    assert np.allclose(offset_at(angles, 5.0, 80.0, None, 20.0), 85.0)


def test_the_falloff_and_the_goal_changes_are_refused_without_their_rows() -> None:
    train = Training("one_bar", 90.0, span_deg=(-30.0, 30.0))
    with pytest.raises(Refusal, match=r"no row for fly\.training\.edge"):
        run_trial(FlyTrial("kim2019_one_bar", 1.0, training=train), 1,
                  params=_without("fly.training.edge"))  # fmt: skip
    with pytest.raises(Refusal, match=r"no row for fly\.goal\.changes"):
        run_trial(FlyTrial("mussellspires2024", 1.0), 1, params=_without("fly.goal.changes"))


def test_a_goal_change_moves_the_valley_and_the_bump_together_at_the_row_rate() -> None:
    """With no other noise, the goal and its valley's centre move only by the changes, together,
    and over 10 s at 60 a minute each run changes a Poisson number of times with mean 10."""
    p = _with(fly__goal__changes={"rate_per_min": 60.0, "sizes_quantiles_deg": [1.0] * 21},
              fly__goal__sigma=0.0, fly__compass__sigma__mussellspires2024=0.0)  # fmt: skip
    out = run_trial(FlyTrial("mussellspires2024", 10.0, scene=False), 400, seed=3, params=p)
    assert np.allclose(out.goal, out.valley, atol=1e-9)
    moved = out.valley[:, -1]
    assert np.allclose(moved, np.round(moved))
    assert abs(float(moved.mean()) - 10.0) < 4 * np.sqrt(10.0 / 400)
    assert abs(float(moved.var()) - 10.0) < 2.5


def test_the_goal_changes_leave_the_other_paths_alone_and_stop_with_the_noise() -> None:
    spec = FlyTrial("mussellspires2024", 20.0, jumps=(Jump(5.0, 90.0),))
    none = _with(fly__goal__changes={"rate_per_min": 0.0, "sizes_quantiles_deg": [0.0] * 21})
    a = run_trial(spec, 30, seed=4, params=none)
    b = run_trial(spec, 30, seed=4)
    assert np.array_equal(a.compass, b.compass) and np.array_equal(a.heading, b.heading)
    assert not np.array_equal(a.goal, b.goal)
    quiet = replace(spec, noise=False)
    assert np.array_equal(run_trial(quiet, 3, params=none).goal, run_trial(quiet, 3).goal)


def test_the_mask_is_random_at_the_row_share_and_an_unrecorded_ring_has_no_read() -> None:
    row = Parameters.load().get("fly.read.mussellspires2024")
    out = run_trial(FlyTrial("mussellspires2024", 40.0), 50, seed=2)
    for ring in ("goal", "compass"):
        share = 1 - out.readable[ring].mean()
        assert abs(share - row[ring]["unreadable"]) < 0.02
        assert np.array_equal(np.isnan(out.read[ring]), ~out.readable[ring])
    k17 = run_trial(FlyTrial("kim2017_bump_shifting", 2.0, scene=False), 5)
    assert not k17.readable["goal"].any() and k17.readable["compass"].any()


def test_the_same_seed_gives_the_same_fly_runs() -> None:
    spec = FlyTrial("mussellspires2024", 3.0, jumps=(Jump(1.0, 90.0),))
    a, b = run_trial(spec, 20, seed=5), run_trial(spec, 20, seed=5)
    assert np.array_equal(a.compass, b.compass)
    assert np.array_equal(a.read["goal"], b.read["goal"], equal_nan=True)


def test_the_composed_gain_from_the_scene_to_the_goal_comes_out_at_the_measured_one() -> None:
    """0.69 times 0.18 is 0.12 within sampling noise, on 90° jumps in open loop, read as D-266
    read the flies' jumps."""
    p = Parameters.load()
    target = p.get("fly.compass.scene")["share"] * p.get("fly.gate")["gain"]
    out = run_trial(FlyTrial("mussellspires2024", JUMP_AT + 2.5, jumps=(Jump(JUMP_AT, 90.0),)),
                    800, seed=11)  # fmt: skip
    for ring, want in (("compass", p.get("fly.compass.scene")["share"]), ("goal", target)):
        mv = _movement(out.read[ring], out.times, JUMP_AT)
        mv = mv[np.isfinite(mv)] / 90.0
        rng = np.random.default_rng(0)
        boots = [np.median(rng.choice(mv, mv.size)) for _ in range(400)]
        se = float(np.std(boots))
        assert abs(float(np.median(mv)) - want) < 3 * se + 0.005, (ring, np.median(mv), want, se)
    assert abs(target - 0.12) < 0.01


def test_the_toy_takes_its_simulator_from_the_engine() -> None:
    toy = (REPO_ROOT / "scripts" / "bio" / "fly_ring_toy.py").read_text(encoding="utf-8")
    assert "from intention.bio.engine import ring" in toy
    assert "ring.pull_step(" in toy and "ring.von_mises(" in toy and "ring.wrap(" in toy
