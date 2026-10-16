"""The fake laser and rule C6 on it."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio import laser_rule
from intention.bio.toy import laser
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.simulate import light_of

SAMPLE = 1e-4  # one sample at 10 kHz


def test_rule_c6_on_a_noiseless_step_gives_the_protocol(config: ToyConfig) -> None:
    light = light_of(config.protocols["half_delay"], config)
    t, p = laser.clean_trace("step", light, config)
    got = laser.measure(t, p, laser_rule.DEFAULTS)
    assert not isinstance(got, str)
    ramp = light.off_s - light.full_end_s
    # The 90% and 10% lines cross a linear ramp a tenth of the way down and up.
    assert got["onset_s"] == pytest.approx(light.onset_s, abs=1e-12)
    assert got["full_end_s"] == pytest.approx(light.full_end_s + 0.1 * ramp, abs=SAMPLE * 1.01)
    assert got["off_s"] == pytest.approx(light.off_s - 0.1 * ramp, abs=SAMPLE * 1.01)
    assert got["peak_mw"] == 12.0 and got["rises"] == 1.0


def test_rule_c6_counts_every_cycle_of_a_noiseless_sinusoid(config: ToyConfig) -> None:
    light = light_of(config.protocols["half_delay"], config)
    t, p = laser.clean_trace("sinusoid", light, config)
    got = laser.measure(t, p, laser_rule.DEFAULTS)
    assert not isinstance(got, str)
    truth = laser.true_values("sinusoid", light, config, 0.1)
    assert got["rises"] == truth["rises"] and got["peak_mw"] == pytest.approx(4.0)
    # A raised cosine takes about 2.6 ms to reach 10% of its peak.
    assert 0.0025 <= got["onset_s"] - light.onset_s <= 0.0027


def test_noise_grows_with_power_to_the_plateau_level(config: ToyConfig) -> None:
    default, stress = laser.noise_models(config)
    # kappa = (plateau - sigma0) / 12 mW, with the synthetic lookup's 0.001, 0.061, 0.241.
    assert default == laser.Noise(0.001, pytest.approx(0.005))
    assert stress == laser.Noise(0.001, pytest.approx(0.02))
    assert default.sd(np.array([0.0, 12.0])) == pytest.approx([0.001, 0.061])
    light = light_of(config.protocols["half_delay"], config)
    t, p = laser.fake_trace("step", light, config, default, np.random.default_rng(0))
    clean = laser.clean_trace("step", light, config)[1]
    plateau = (t > light.onset_s + 0.05) & (t < light.full_end_s - 0.05)
    before = t < light.onset_s - 0.01
    assert np.std((p - clean)[plateau]) == pytest.approx(0.061, rel=0.05)
    assert np.std((p - clean)[before]) == pytest.approx(0.001, rel=0.05)


def test_the_sweep_scores_each_threshold_on_the_same_traces(config: ToyConfig) -> None:
    light = light_of(config.protocols["half_delay"], config)
    grid = [laser_rule.DEFAULTS, laser_rule.Thresholds(min_dip_s=0.008)]
    rows = laser.sweep(config, light, noise=laser.Noise(0.0, 0.0), traces=2, seed=0, grid=grid)
    assert [(r["kind"], r["min_dip_s"]) for r in rows] == [
        ("step", 0.002), ("step", 0.008), ("sinusoid", 0.002), ("sinusoid", 0.008),
    ]  # fmt: skip
    assert rows[2]["rises_max_abs_error"] == 0.0
    # At full power a raised cosine dips about 5.1 ms below 10%, so an 8 ms wait merges
    # the 24 full-power cycles into one rise. Fading cycles in the ramp dip for longer and
    # still count.
    assert 23 <= rows[3]["rises_median_abs_error"] < 38
    assert len(laser.threshold_grid(config)) == 3 * 3 * 3 * 8
