"""M5's estimator, scripts/bio/measure_m5.py, on simulated states of known E and kurtosis."""

from __future__ import annotations

import importlib.util
import sys
from types import ModuleType

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT

DT, SIGMA, SQRT_R = 0.1, 10.0, 2.0


@pytest.fixture(scope="module")
def m5() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "measure_m5.py"
    spec = importlib.util.spec_from_file_location("measure_m5", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["measure_m5"] = module  # its dataclass resolves the module by name
    spec.loader.exec_module(module)
    return module


def walk(rng: np.random.Generator, n: int, frames: int, pull: float = 0.0) -> np.ndarray:
    """n stretches of a state diffusing at SIGMA, free or in a valley of the given pull, read with
    noise of variance SQRT_R squared."""
    steps = rng.normal(0.0, SIGMA * np.sqrt(DT), (n, frames))
    if pull == 0.0:
        x = np.cumsum(steps, axis=1)
    else:
        a = np.exp(-pull * DT)
        scale = np.sqrt((1 - a**2) / (2 * pull * DT))
        x = np.empty((n, frames))
        x[:, 0] = rng.normal(0.0, SIGMA / np.sqrt(2 * pull), n)
        for j in range(1, frames):
            x[:, j] = x[:, j - 1] * a + steps[:, j] * scale
    out: np.ndarray = x + rng.normal(0.0, SQRT_R, x.shape)
    return out


def animals(m5: ModuleType, rng: np.random.Generator, pull: float = 0.0, max_lag: int = 30) -> list:
    return [
        m5.stretch_sums(list(walk(rng, 40, 120, pull)), max_lag, circular=False) for _ in range(12)
    ]


def test_free_diffusion_gives_e_of_1_at_every_lag(m5: ModuleType) -> None:
    rng = np.random.default_rng(1)
    e, pairs = m5.dataset_ratio(animals(m5, rng), DT)
    assert np.allclose(e[4:], 1.0, atol=0.06)
    assert pairs[0] == 40 * 119


def test_a_valley_gives_the_e_its_variance_implies(m5: ModuleType) -> None:
    pull = 1.0
    rng = np.random.default_rng(2)
    e, _ = m5.dataset_ratio(animals(m5, rng, pull), DT)
    lag = np.arange(1, 31) * DT
    v = 2 * SQRT_R**2 + SIGMA**2 / pull * (1 - np.exp(-pull * lag))
    slope, intercept = np.polyfit(lag[:4], v[:4], 1)
    expected = v / (intercept + slope * lag)
    assert expected[19] < 0.8
    assert np.allclose(e[4:], expected[4:], atol=0.06)


def test_the_interval_holds_the_value_and_has_one_pair_of_ends_a_lag(m5: ModuleType) -> None:
    rng = np.random.default_rng(3)
    sims = animals(m5, rng)
    e, _ = m5.dataset_ratio(sims, DT)
    ci = m5.interval(sims, DT, rng, resamples=300)
    assert ci.shape == (2, 30)
    assert np.all(ci[0, 4:] <= e[4:]) and np.all(e[4:] <= ci[1, 4:])
    assert np.all(ci[1, 4:] - ci[0, 4:] < 0.4)


def test_gaussian_changes_give_kurtosis_3_and_laplace_steps_6(m5: ModuleType) -> None:
    rng = np.random.default_rng(4)
    gauss = [
        m5.stretch_sums(list(rng.normal(0, 1, (200, 200)).cumsum(1)), 2, False) for _ in range(5)
    ]
    k, ci = m5.dataset_kurtosis(gauss, rng, resamples=300)
    assert k[0] == pytest.approx(3.0, abs=0.1)
    assert ci[0, 0] < 3.0 < ci[1, 0]
    lap = [
        m5.stretch_sums(list(rng.laplace(0, 1, (200, 200)).cumsum(1)), 2, False) for _ in range(5)
    ]
    k, _ = m5.dataset_kurtosis(lap, rng, resamples=300)
    assert k[0] == pytest.approx(6.0, abs=0.4)


def test_a_ring_state_crossing_180_degrees_reads_as_one_that_does_not(m5: ModuleType) -> None:
    rng = np.random.default_rng(5)
    x = walk(rng, 30, 100) * 0.5
    away = m5.stretch_sums(list(x), 10, circular=True)
    across = m5.stretch_sums(list((x + 180.0 + 180.0) % 360.0 - 180.0), 10, circular=True)
    assert np.allclose(away.s2, across.s2) and np.allclose(away.s4, across.s4)
    e_away = m5.ratio(away.n.sum(0), away.s1.sum(0), away.s2.sum(0), DT)
    e_across = m5.ratio(across.n.sum(0), across.s1.sum(0), across.s2.sum(0), DT)
    assert np.allclose(e_away, e_across)
