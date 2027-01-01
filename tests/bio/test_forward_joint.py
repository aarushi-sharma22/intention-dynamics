"""The joint fit of k, s and an offset for each trial, and the lick test (D-446, D-447)."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio import forward_fit as ff
from intention.bio import forward_joint as fj

BINS, BIN_S = 10, 0.1


@pytest.fixture(scope="module")
def table() -> fj.Table:
    return fj.Table.build(BINS, more=0)


def _paths(k: float, s: float, v0: float, n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x, out = 1 + np.sqrt(v0) * rng.standard_normal(n), []
    for _ in range(BINS):
        out.append(x)
        for _ in range(20):
            x = x + 0.5 * k * (x - x**3) / 200 + s * rng.standard_normal(n) / np.sqrt(200)
    return np.stack(out, axis=1)


def test_the_moments_are_the_fits_and_the_simulations() -> None:
    v0 = np.array([0.1, 0.4])
    var, cov, unit = fj.moments(3.0, 1.0, v0, BINS, BIN_S)
    want, scale = ff.curves(3.0, 1.0, v0, BINS, BIN_S)
    assert var == pytest.approx(want, abs=1e-9) and unit == pytest.approx(scale, abs=1e-9)
    y = _paths(3.0, 1.0, 0.4, 100_000, 0)
    assert var[1] == pytest.approx(y.var(axis=0), rel=0.03)
    assert cov[1] == pytest.approx(np.cov(y[:, :2].mean(1), y[:, -2:].mean(1))[0, 1], abs=0.01)


@pytest.mark.parametrize("offset", [-0.05, 0.0, 0.15])
def test_an_exact_curve_gives_its_values_back(table: fj.Table, offset: float) -> None:
    i, j, v = 18, 20, 8
    unit2 = table.unit[i, j, v] ** 2
    curve = table.var[i, j, v] / unit2 + offset
    k, s, off, miss = table.fit(curve, float(table.cov[i, j, v] / unit2 + offset), np.ones(BINS))
    assert k == pytest.approx(table.root_k[i] ** 2, rel=1e-6)
    assert s == pytest.approx(np.exp(table.log_s[j]), rel=1e-6)
    assert off == pytest.approx(offset, abs=1e-6) and miss == pytest.approx(0.0, abs=1e-9)


def test_twins_give_the_offset_back(table: fj.Table) -> None:
    rows = [ff.Layout(f"m{i % 5}", 400, 400, 0.3) for i in range(20)]
    for offset in (0.0, 0.2):
        plant = ff.Plant(5.0, 1.1, 0.35 - offset, offset)
        parts = ff.twin_sessions(rows, plant, BINS, BIN_S, np.random.default_rng(1), "offset")
        k, s, off, first = fj.fit_parts(table, parts, BIN_S)
        assert off == pytest.approx(offset, abs=0.08)
        assert s == pytest.approx(1.1, rel=0.25) and first == pytest.approx(0.35, abs=0.05)
        assert 1 / 1.7 < k / 5.0 < 1.7


def test_the_lick_test_signs_tell_the_recording_from_the_state() -> None:
    x = _paths(3.4, 1.1, 0.2, 40_000, 3)
    rng = np.random.default_rng(4)
    o = np.sqrt(0.2) * rng.standard_normal(len(x))
    y = x + o[:, None] + 0.5 * rng.standard_normal(x.shape)
    cell = np.repeat(np.arange(40), 1000)
    got = {}
    for name, ok in (("recording", x[:, -1] > 0), ("state", x[:, -1] + o > 0)):
        train = ok & (rng.random(len(x)) < 0.5)
        end, got[name] = fj.lick_weights(y, ok, train, cell)
        assert end > 1.0
        twice = fj.lick_weights(y, ok, train, cell, np.full(len(x), 2.0))
        assert twice == pytest.approx((end, got[name]), rel=1e-6)
    assert got["recording"] < -0.8 and abs(got["state"]) < 0.3
