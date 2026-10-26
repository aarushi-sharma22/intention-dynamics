"""Tests of the v2 toy's twins, sessions, push, recovery and shared instrument (#145)."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from intention.bio.data import inagaki2019
from intention.bio.fit import analysis_set, reading
from intention.bio.fit import session as fit_session
from intention.bio.reproduction.inagaki import RECOVERED_SHARE
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import make
from intention.bio.toy.routes import filtered, shared, tuned
from intention.bio.toy.v2 import push, recovery, twins
from intention.bio.toy.v2 import session as ss

TWIN = twins.Twin(
    session="toy", task=twins.STANDARD, units=12, left_share=0.5, undisturbed=40,
    silenced={"left": 10, "right": 10, "both": 10}, R=0.5, sigma=0.5, onset_s=0.004,
    full_s=0.61, ramp_s=0.153, training=10, k_net=0.1,
)  # fmt: skip


def test_every_chen_session_with_a_sigma_has_a_twin() -> None:
    made, missing = twins.load()
    assert len(made) + len(missing) == 135
    assert set(missing) == {"BAYLORGC12_2018_04_03", "BAYLORGC80_2019_07_11"}
    assert sum(t.standard for t in made) == 58
    assert all(t.sigma > 0 and t.units >= 40 and min(t.silenced.values()) > 0 for t in made)


def test_the_undisturbed_trials_do_not_depend_on_the_silenced_ones(config: ToyConfig) -> None:
    land = make("two_wells", config)
    side, site = ss.layout(TWIN, 1)
    quiet_side, quiet_site = ss.layout(TWIN, 1, {})
    timing = ss.chen_timing(TWIN)
    full = ss.ball(land, timing, side, site, 0.5, push=None, seed=2, config=config)
    alone = ss.ball(land, timing, quiet_side, quiet_site, 0.5, push=None, seed=2, config=config)
    np.testing.assert_array_equal(full[: TWIN.undisturbed], alone)


def test_only_variant_a_moves_the_ball_and_only_on_silenced_trials(config: ToyConfig) -> None:
    land = make("two_wells", config)
    side, site = ss.layout(TWIN, 1)
    timing = ss.chen_timing(TWIN)
    strong = ss.Push(collapse={"left": 5.0, "right": 5.0, "both": 5.0})
    a = ss.ball(land, timing, side, site, 0.5, push=strong, seed=2, config=config)
    b = ss.ball(land, timing, side, site, 0.5, push=None, seed=2, config=config)
    np.testing.assert_array_equal(a[site == 0], b[site == 0])
    assert np.all(np.abs(a[site > 0, -1] - b[site > 0, -1]).max() > 0)


def test_a_given_start_and_edges_replace_the_drawn_start_and_the_bound(config: ToyConfig) -> None:
    """The engine's two options for the exploratory cross-lab prediction (#184)."""
    land = make("two_wells", config)
    side, site = ss.layout(TWIN, 1)
    timing = ss.chen_timing(TWIN)
    plain = ss.ball(land, timing, side, site, 0.5, push=None, seed=2, config=config)
    same = ss.ball(land, timing, side, site, 0.5, push=None, seed=2, config=config,
                   start=plain[:, 0], edges=(-ss.BOUND, ss.BOUND))  # fmt: skip
    np.testing.assert_allclose(same, plain, atol=1e-6)
    start = np.linspace(-0.4, 0.4, side.size)
    narrow = ss.ball(land, timing, side, site, 2.0, push=None, seed=2, config=config,
                     start=start, edges=(-0.5, 0.5))  # fmt: skip
    np.testing.assert_allclose(narrow[:, 0], start, atol=1e-6)
    assert np.abs(narrow).max() <= 0.5 + 1e-6


def test_suppression_reaches_only_the_silenced_side_during_the_light(config: ToyConfig) -> None:
    cells = ss.draw(config, TWIN.units, 3)
    left = ss.hemispheres(TWIN.units, 0.5)
    side, site = ss.layout(TWIN, 1)
    light = ss.chen_timing(TWIN).light()
    z = np.zeros((side.size, 3001), dtype=np.float32)
    base = ss.counts(ss.knob(cells, 20.0), z, left, site, light)
    lit = slice(round(light.onset_s / 0.01) + 1, round(light.full_end_s / 0.01) - 1)
    on_left = base[:, site == ss.SITE_CODES["left"], lit].mean(axis=(1, 2))
    quiet = base[:, site == 0, lit].mean(axis=(1, 2))
    ratio = on_left / quiet
    assert np.all(ratio[left] < 0.25)  # 90% suppression on the left cells
    assert np.all(ratio[~left] > 0.75)  # and none on the right
    after = ss.counts(ss.knob(cells, 20.0), z, left, np.zeros_like(site), light)
    np.testing.assert_array_equal(base[:, site == 0], after[:, site == 0])


def test_the_knob_moves_r_both_ways_and_calibration_finds_the_target() -> None:
    lam, got, tried = ss.calibrate(lambda lam: 1.0 / lam, 0.25)
    assert got is not None
    assert abs(got - 0.25) <= 0.025 and abs(lam - 4.0) < 0.5
    assert tried[0][0] == 1.0


def test_an_ipsilateral_force_costs_contralateral_trials(config: ToyConfig) -> None:
    land = make("two_wells", config)
    force = ss.Push(force={"left": -3.0, "right": 3.0, "both": 0.0})
    out = push.behaviour([TWIN], land, config, force)
    assert out["contralateral"]["correct"] < out["ipsilateral"]["correct"]


def test_recovery_by_magnitude_counts_a_ball_that_fell_into_the_other_well() -> None:
    starts = np.arange(20, dtype=float) * 0.05
    side = np.array([1, -1] * 10, dtype=np.int8)
    control = np.tile(np.where(side[:, None] == 1, 1.0, -1.0), (1, 20))
    silenced = control.copy()
    silenced[:, 10:] *= np.where(np.arange(20) % 4 < 2, 1.0, -1.0)[:, None]  # half switch
    z = np.concatenate([control, silenced])
    all_side = np.concatenate([side, side])
    out = recovery.times(z, all_side, np.arange(20, 40), np.arange(20), starts=starts,
                         full_end=0.5)  # fmt: skip
    assert out["signed"] is None
    assert np.isclose(out["magnitude"], 0.025)
    assert np.isclose(out["per_trial_median"], 0.025)


def _paths(k: float, seed: int, name: str) -> shared.Paths:
    """A session whose decoded positions follow dz = -k z dt + 0.5 dW with no reading error."""
    rng = np.random.default_rng(seed)
    trials, bins = 120, 60
    z = np.zeros((trials, bins))
    z[:, 0] = rng.normal(0, 0.8, trials)
    for j in range(1, bins):
        z[:, j] = z[:, j - 1] * (1 - k * 0.05) + 0.5 * np.sqrt(0.05) * rng.normal(size=trials)
    starts = np.arange(bins, dtype=float) * 0.05
    return shared.Paths(
        name=name, z=z, side=np.where(np.arange(trials) % 2, 1, -1).astype(np.int8),
        drift_trials=np.arange(0, 40), fit_rows=np.arange(40, 80), score_rows=np.arange(80, 120),
        off=2.0, starts=starts, window=starts >= 2.4 - 1e-9, go=3.0, sigma=0.5, R=0.0,
    )  # fmt: skip


def test_the_shared_fit_recovers_a_single_well_and_pays_its_penalty_once() -> None:
    sessions = [_paths(2.0, s, f"s{s}") for s in range(6)]
    out = shared.run(sessions, 0.0, seed=1)
    assert abs(out["single_k"] - 2.0) < 0.4
    m = out["margins"]
    total = sum(s["store"] - s["single_well"] for s in out["scored"])
    assert np.isclose(m["single_well"]["margin"], total - out["edf"])
    assert m["penalty"] == out["edf"]


def test_weight_zero_leaves_out_the_undisturbed_pairs() -> None:
    p = _paths(1.0, 0, "s")
    none, *_ = shared.pairs(p, 0.0)
    some, *_ = shared.pairs(p, 0.3)
    assert some.size == none.size + 40 * (int(p.window.sum()) - 1)


def test_the_blur_check_gives_every_model_its_session_s_pull() -> None:
    p = replace(_paths(1.0, 0, "s"), R=0.05)
    pull, middle = shared.blur_pull(p, 0.3)
    now, *_ = shared.pairs(p, 0.3)
    assert np.isclose(pull, 0.05 / np.var(now, ddof=1)) and np.isclose(middle, now.mean())
    out = shared.run([p, replace(_paths(1.0, 1, "t"), R=0.05)], 0.3, seed=1, blur=True)
    assert out["blur"] and out["margins"]["penalty"] == out["edf"]


def test_the_filter_scores_flat_emissions_at_zero() -> None:
    grid = np.linspace(-2, 2, 41)
    step = tuned.transition(grid, -grid, np.full(41, 0.5), 0.05)
    assert np.allclose(filtered.forward(np.zeros((3, 6, 41)), step), 0.0)


def test_the_filter_prefers_the_drift_that_moved_the_ball() -> None:
    rng = np.random.default_rng(0)
    grid = np.linspace(-3, 3, 121)
    z = np.zeros((200, 12))
    z[:, 0] = rng.normal(0, 1.0, 200)
    for j in range(1, 12):
        z[:, j] = z[:, j - 1] * (1 - 3.0 * 0.05) + 0.5 * np.sqrt(0.05) * rng.normal(size=200)
    seen = z + rng.normal(0, 0.3, z.shape)
    emissions = -0.5 * ((grid[None, None, :] - seen[:, :, None]) / 0.3) ** 2
    trials = filtered.Trials(
        "s", grid, 0.5, [(emissions.astype(np.float32), np.ones(200, np.int8))]
    )
    right = filtered.log_likelihood(filtered.Model("single_well", k=3.0), trials)
    wrong = filtered.log_likelihood(filtered.Model("single_well", k=0.0), trials)
    assert right > wrong


def test_the_monotone_test_passes_a_sigmoid_and_fails_a_bump() -> None:
    x = np.linspace(-1.5, 1.5, 401)
    rate = np.vstack(
        [5 + 4 * np.tanh(3 * x), 5 - 4 * np.tanh(2 * x), 2 + 6 * np.exp(-(x**2) / 0.1)]
    )
    direction, share = ss.reversal(rate)
    assert list(direction[:2]) == [1.0, -1.0]
    assert share[0] < 1e-9 and share[1] < 1e-9 and share[2] > 0.9


def test_the_store_passes_only_with_a_clear_margin_and_two_wells() -> None:
    clear = {"best_rival": "single_well", "single_well": {"interval": [5.0, 9.0]}}
    across = {"best_rival": "single_well", "single_well": {"interval": [-5.0, 9.0]}}
    wells = {"both stable": [-1.0, 1.0], "both unstable": [0.0]}
    one = {"both stable": [0.1], "both unstable": []}
    assert filtered.store_passes(clear, wells)["passes"]
    assert not filtered.store_passes(clear, one)["passes"]
    assert not filtered.store_passes(across, wells)["passes"]


def test_slope_turns_count_a_bend_that_adds_no_well() -> None:
    beta = np.array([3.0, 2.0, 1.0, 1.5, 1.0, 0.0, -1.0, -2.0, -3.0, -4.0])
    model = filtered.spline_model(beta, -1.5, 1.5)
    assert filtered.slope_turns(model, -1.5, 1.5) == 2
    points = filtered.fixed_points(model, -1.5, 1.5)
    assert len(points["both stable"]) == 1  # the rise adds no well
    line = filtered.spline_model(np.linspace(2, -2, 10), -1.5, 1.5)
    assert filtered.slope_turns(line, -1.5, 1.5) == 0


def test_the_toy_s_restated_constants_match_the_real_fit() -> None:
    real = ss.Timing(analysis_set.SAMPLE_S, analysis_set.DELAY_S, 0.0, inagaki2019.FULL_POWER_S,
                     inagaki2019.RAMP_S)  # fmt: skip
    assert real == ss.INAGAKI
    assert (twins.CHEN_SAMPLE_S, twins.CHEN_DELAY_S) == (reading.CHEN_SAMPLE_S,
                                                         reading.CHEN_DELAY_S)  # fmt: skip
    assert recovery.RECOVERED_SHARE == RECOVERED_SHARE
    assert ss.SETTINGS == fit_session.SETTINGS
    rng = np.random.default_rng(0)
    x, side = rng.normal(size=(40, 12)), np.where(np.arange(40) % 2, 1, -1).astype(np.int8)
    tail, train = np.arange(12) >= 10, np.arange(0, 40, 2)
    np.testing.assert_allclose(ss._rescale(x, tail, side, train)[0],
                               fit_session._rescale(x, tail, side, train)[0])  # fmt: skip
    now, step = rng.normal(size=200), rng.normal(size=200)
    assert ss.blur_subtracted(now, step, 0.3, 0.05) == reading.blur_subtracted(now, step, 0.3, 0.05)


def test_the_margin_must_be_clear_against_every_rival() -> None:
    wells = {"both stable": [-1.0, 1.0], "both unstable": [0.0]}
    margins = {"best_rival": "cue_driven", "single_well": {"interval": [-2.0, 30.0]},
               "cue_driven": {"interval": [3.0, 20.0]}}  # fmt: skip
    assert not filtered.store_passes(margins, wells)["passes"]


def test_a_stable_point_with_data_on_one_side_is_not_a_well() -> None:
    clear = {"single_well": {"interval": [5.0, 9.0]}, "cue_driven": {"interval": [5.0, 9.0]}}
    wells = {"both stable": [-1.4, 1.0], "both unstable": [0.0]}
    centres = np.linspace(-1.3, 1.5, 15)
    full = (centres, np.full(15, 100))
    assert not filtered.store_passes(clear, wells, full)["passes"]  # nothing below -1.4
    inside = {"both stable": [-1.0, 1.0], "both unstable": [0.0]}
    assert filtered.store_passes(clear, inside, full)["passes"]
    thin = (centres, np.where(centres < -0.9, 5, 100))  # bins below -1 too thin to count
    assert not filtered.store_passes(clear, inside, thin)["passes"]
