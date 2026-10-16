"""The Li laser-noise measures of scripts/bio/measure_li2016_laser_noise.py, on synthetic
traces sampled at 10 kHz like the CRCNS files."""

from __future__ import annotations

import importlib.util
from types import ModuleType

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT


@pytest.fixture
def noise() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "measure_li2016_laser_noise.py"
    spec = importlib.util.spec_from_file_location("measure_li2016_laser_noise", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


T = np.arange(0, 3, 0.0001)


def test_a_step_gives_its_pre_onset_and_plateau_noise(noise: ModuleType) -> None:
    power = np.where((T >= 1.0) & (T < 1.6), 4.0, 0.0)
    ramp = (T >= 1.6) & (T < 2.0)
    power[ramp] = 4.0 * (2.0 - T[ramp]) / 0.4
    power += np.random.default_rng(0).normal(0, 0.03, T.size)
    out = noise.trial_noise(T, power)
    assert out["pre_sd"] == pytest.approx(0.03, rel=0.1)
    assert out["plateau_sd"] == pytest.approx(0.03, rel=0.1)
    assert out["plateau_share"] == pytest.approx(0.03 / 4.0, rel=0.1)


def test_a_sinusoids_rise_stays_out_of_the_window_and_it_has_no_plateau(
    noise: ModuleType,
) -> None:
    on = (T >= 1.0) & (T < 1.6)
    power = np.where(on, 4.0 * (0.5 - 0.5 * np.cos(2 * np.pi * 40 * (T - 1.0))), 0.0)
    out = noise.trial_noise(T, power)
    assert set(out) == {"pre_sd"} and out["pre_sd"] == pytest.approx(0.0)


def test_no_light_or_a_cut_trace_gives_nothing(noise: ModuleType) -> None:
    assert noise.trial_noise(T, np.zeros(T.size)) is None
    assert noise.trial_noise(T, np.where(T >= 2.5, 4.0, 0.0)) is None
