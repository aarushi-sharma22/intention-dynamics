"""Tuning, baselines from the card, the FS variant, Poisson spikes and subsampling."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio.toy import cells
from intention.bio.toy.config import ToyConfig, repo_path


def test_the_card_gives_the_log_normal(config: ToyConfig) -> None:
    median, q1, q3 = cells.card_rates(repo_path(config.cells.baseline_card))
    assert (median, q1, q3) == (4.0, 2.0, 8.0)
    mu, sigma = cells.lognormal(median, q1, q3)
    assert mu == pytest.approx(np.log(4.0)) and sigma == pytest.approx(np.log(4.0) / 1.349)


def test_the_mix_is_applied_by_count(config: ToyConfig) -> None:
    c = cells.draw_cells(config, seed=0)
    assert len(c) == 400 and not c.fs.any()
    assert {s: int((c.shape == s).sum()) for s in cells.SHAPES} == {
        "sigmoid": 160, "bump": 120, "flat": 120,
    }  # fmt: skip


def test_fs_cells_take_the_sign_against_the_majority(config: ToyConfig) -> None:
    c = cells.draw_cells(config, seed=1, mixed=True)
    assert int(c.fs.sum()) == 40 and set(c.shape[c.fs]) == {"sigmoid"}
    others = c.sign[(c.shape == "sigmoid") & ~c.fs]
    majority = 1.0 if (others > 0).sum() >= (others < 0).sum() else -1.0
    assert set(c.sign[c.fs]) == {-majority}
    shapes = c.shape[~c.fs]
    assert {s: int((shapes == s).sum()) for s in cells.SHAPES} == {
        "sigmoid": 144, "bump": 108, "flat": 108,
    }  # fmt: skip


def test_rates_follow_the_shapes_and_the_cap(config: ToyConfig) -> None:
    c = cells.draw_cells(config, seed=2)
    z = np.linspace(-1.5, 1.5, 61)
    rates = c.rates(z)
    assert rates.max() <= config.cells.cap_hz and rates.min() >= 0
    flat = np.flatnonzero(c.shape == "flat")
    assert np.allclose(rates[flat], np.minimum(c.baseline_hz[flat], 80.0)[:, None])


def test_spike_counts_match_the_rate(config: ToyConfig) -> None:
    c = cells.draw_cells(config, seed=3)
    flat = int(np.flatnonzero(c.shape == "flat")[0])
    z = np.zeros((200, 3001))
    s = cells.spikes(c, z, [flat], dt=0.001)
    expected = min(c.baseline_hz[flat], 80.0) * 3.0 * 200
    assert abs(s.time_s.size - expected) < 5 * np.sqrt(expected) + 1


def test_a_cell_fires_the_same_in_every_subsample(config: ToyConfig) -> None:
    c = cells.draw_cells(config, seed=4)
    z = np.random.default_rng(0).uniform(-1, 1, (20, 501))
    a = cells.spikes(c, z, [7, 30], dt=0.001)
    b = cells.spikes(c, z, [30], dt=0.001)
    mine = a.unit_index == 1
    assert np.array_equal(a.trial[mine], b.trial) and np.array_equal(a.time_s[mine], b.time_s)


def test_subsamples_are_distinct_cells(config: ToyConfig) -> None:
    pick = cells.subsample(400, 20, seed=0)
    assert pick.size == 20 and np.unique(pick).size == 20 and np.all(np.diff(pick) > 0)
