"""The ball, the trial, the cue and the push."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio.toy import landscapes
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.simulate import SILENCED_CLASSES, push_gain, simulate


def _reaches(config: ToyConfig, g: float) -> bool:
    land = landscapes.make("two_wells", config)
    z = 1.0
    for _ in range(round(config.push.window_s / config.dt_s)):
        z += (float(land.drift(np.array(z))) - g * z) * config.dt_s
        if abs(z) < config.push.target_abs_z:
            return True
    return False


def test_the_push_gain_is_the_smallest_that_reaches_the_middle(config: ToyConfig) -> None:
    g = push_gain(config)
    assert g == pytest.approx(4.7)
    assert _reaches(config, g) and not _reaches(config, g - config.push.g_step)


def test_sides_are_equal_and_a_quarter_of_each_is_silenced(config: ToyConfig) -> None:
    s = simulate(config, "two_wells", 200, 0.3, seed=0, g=4.7)
    assert (s.side == 1).sum() == (s.side == -1).sum() == 100
    assert s.silenced[s.side == 1].sum() == s.silenced[s.side == -1].sum() == 25


def test_endpoints_are_bimodal_on_two_wells_and_unimodal_on_one(config: ToyConfig) -> None:
    two = simulate(config, "two_wells", 400, 0.15, seed=1, g=4.7)
    end = two.z[~two.silenced, -1]
    assert np.mean(np.abs(end) < 0.3) <= 0.05
    assert np.mean(end > 0.3) >= 0.4 and np.mean(end < -0.3) >= 0.4
    one = simulate(config, "single_well", 400, 0.15, seed=1, g=4.7)
    assert np.mean(np.abs(one.z[~one.silenced, -1]) < 0.5) >= 0.95


def test_walls_reflect_and_the_walled_cue_ball_follows_the_cue(config: ToyConfig) -> None:
    s = simulate(config, "cue_driven_walls", 200, 0.5, seed=2, g=4.7)
    assert np.abs(s.z).max() <= config.z_bound
    und = ~s.silenced
    assert np.mean(s.lick[und] == s.side[und]) >= 0.95


def test_the_cue_driven_ball_settles_in_the_well_its_cue_sets(config: ToyConfig) -> None:
    """D-120: drift -k (z - c side), so undisturbed trials end near c times their side, and
    silenced trials return to their own side once the light is off."""
    s = simulate(config, "cue_driven", 400, 0.15, seed=4, g=4.7)
    und = ~s.silenced
    end = s.z[:, -1].astype(float)
    assert np.mean(np.abs(end[und] - 1.0 * s.side[und]) < 0.4) >= 0.9
    assert np.mean(s.lick[s.silenced] == s.side[s.silenced]) >= 0.9


def test_the_push_and_the_outcomes_are_recorded(config: ToyConfig) -> None:
    s = simulate(config, "two_wells", 400, 0.3, seed=3, g=4.7)
    r = s.light.profile(s.t)
    k = int(np.searchsorted(s.t, s.light.onset_s)) + 100
    assert s.push[s.silenced, k] == pytest.approx(-4.7 * r[k] * s.z[s.silenced, k], rel=1e-5)
    assert not s.push[~s.silenced].any()
    end, z0 = s.z[:, -1].astype(float), s.z0
    for i in np.flatnonzero(s.silenced):
        if abs(end[i] - z0[i]) < 0.2:
            want = "rewind"
        elif abs(end[i]) < 0.2:
            want = "pause"
        else:
            want = "recover" if (end[i] >= 0) == (s.side_at_onset[i] > 0) else "switch"
        assert s.outcome[i] == want
    assert set(s.outcome[s.silenced]) <= set(SILENCED_CLASSES)
    assert set(s.outcome[~s.silenced]) <= {"correct", "incorrect"}


def test_a_seed_gives_the_same_session(config: ToyConfig) -> None:
    a = simulate(config, "line", 100, 0.3, seed=5, g=4.7)
    b = simulate(config, "line", 100, 0.3, seed=5, g=4.7)
    assert np.array_equal(a.z, b.z) and np.array_equal(a.outcome, b.outcome)


@pytest.mark.parametrize(
    ("protocol", "window"),
    [
        ("half_delay", (1.0, 1.6, 2.0)),
        ("li_codes_4_5", (1.0, 1.8, 2.0)),
        ("late_delay", (2.0, 2.6, 3.0)),
    ],
)
def test_the_protocols_time_the_light(
    config: ToyConfig, protocol: str, window: tuple[float, float, float]
) -> None:
    s = simulate(config, "two_wells", 20, 0.3, seed=0, protocol=protocol, g=4.7)
    light = s.light
    assert (light.onset_s, light.full_end_s, light.off_s) == pytest.approx(window)
