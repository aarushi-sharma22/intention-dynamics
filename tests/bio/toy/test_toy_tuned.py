"""Tests of the tuned decode and its forward filter (T-T12, D-107)."""

from __future__ import annotations

import numpy as np

from intention.bio.toy import ablation
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection, tuned

BIN_S = 0.05


def _rates(z: np.ndarray, slopes: np.ndarray, mids: np.ndarray) -> np.ndarray:
    """Sigmoid cells, 20 Hz at the midpoint, shape (cells, *z.shape)."""
    shape = (-1,) + (1,) * z.ndim
    out: np.ndarray = 20.0 * (
        1 + 0.8 * np.tanh(slopes.reshape(shape) * (z[None] - mids.reshape(shape)))
    )
    return out


def _cells(n: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    return rng.choice([-1, 1], n) * rng.uniform(1, 5, n), rng.uniform(-0.5, 0.5, n)


def _walk(trials: int, bins: int, seed: int) -> np.ndarray:
    """A mean-reverting walk on about [-1.5, 1.5], shape (trials, bins)."""
    rng = np.random.default_rng(seed)
    z = np.zeros((trials, bins))
    z[:, 0] = rng.uniform(-1.2, 1.2, trials)
    for k in range(1, bins):
        z[:, k] = (
            z[:, k - 1]
            - 0.5 * z[:, k - 1] * BIN_S
            + 0.4 * np.sqrt(BIN_S) * (rng.standard_normal(trials))
        )
    return np.clip(z, -1.5, 1.5)


def test_the_tuning_curves_recover_a_known_sigmoid() -> None:
    slopes, mids = _cells(5, 0)
    z = _walk(200, 60, 1)
    counts = np.random.default_rng(2).poisson(_rates(z, slopes, mids) * BIN_S)
    rows, cols = np.arange(200), np.arange(60)
    curves = tuned.tuning_curves(counts, z, rows, cols, bin_s=BIN_S, bandwidth=0.05)
    inner = (curves.grid > -1.0) & (curves.grid < 1.0)
    truth = _rates(curves.grid, slopes, mids)[:, inner]
    error = np.abs(curves.rate[:, inner] - truth)
    # about 1 Hz of Poisson error per point on curves from 4 to 36 Hz
    assert np.median(error / truth) < 0.05 and error.max() < 4.0


def test_the_rates_are_floored() -> None:
    counts = np.zeros((2, 10, 20), dtype=np.int32)
    z = np.random.default_rng(0).uniform(-1, 1, (10, 20))
    curves = tuned.tuning_curves(counts, z, np.arange(10), np.arange(20), bin_s=BIN_S)
    assert np.all(curves.rate == curves.floor_hz)


def test_many_cells_decode_the_position_closely() -> None:
    slopes, mids = _cells(300, 3)
    z = _walk(60, 40, 4)
    counts = np.random.default_rng(5).poisson(_rates(z, slopes, mids) * BIN_S)
    curves = tuned.Tuning(
        np.linspace(-1.5, 1.5, 401), _rates(np.linspace(-1.5, 1.5, 401), slopes, mids), 0.1, 0.1
    )
    decoded = tuned.ml_decode(curves, tuned.log_likelihoods(curves, counts, BIN_S))
    assert np.sqrt(np.mean((decoded - z) ** 2)) < 0.1


def test_each_transition_row_sums_to_one_and_moves_by_the_drift() -> None:
    grid = np.linspace(-2, 2, 801)
    step = tuned.transition(grid, -grid, np.full(grid.size, 0.3), BIN_S)
    assert np.allclose(step.sum(axis=1), 1)
    middle = np.flatnonzero(np.abs(grid) < 1)
    mean = step[middle] @ grid
    assert np.allclose(mean, grid[middle] - grid[middle] * BIN_S, atol=1e-3)


def test_the_filter_never_uses_a_later_bin() -> None:
    grid = np.linspace(-1.5, 1.5, 101)
    rng = np.random.default_rng(6)
    loglik = rng.normal(size=(4, 30, grid.size))
    changed = loglik.copy()
    changed[:, 20:] = rng.normal(size=(4, 10, grid.size)) * 5

    def drift(x: np.ndarray) -> np.ndarray:
        return -x

    def noise(x: np.ndarray) -> np.ndarray:
        return np.full(x.shape, 0.4)

    before = tuned.forward_filter(grid, loglik, drift, noise, BIN_S)
    after = tuned.forward_filter(grid, changed, drift, noise, BIN_S)
    assert np.array_equal(before[:, :20], after[:, :20])
    assert not np.allclose(before[:, 20:], after[:, 20:])


def test_the_filter_beats_the_single_bin_decode_with_few_cells() -> None:
    slopes, mids = _cells(15, 7)
    z = _walk(80, 60, 8)
    counts = np.random.default_rng(9).poisson(_rates(z, slopes, mids) * BIN_S)
    grid = np.linspace(-1.5, 1.5, 301)
    curves = tuned.Tuning(grid, _rates(grid, slopes, mids), 0.1, 0.1)
    loglik = tuned.log_likelihoods(curves, counts, BIN_S)
    ml = tuned.ml_decode(curves, loglik)

    def drift(x: np.ndarray) -> np.ndarray:
        return -0.5 * x

    def noise(x: np.ndarray) -> np.ndarray:
        return np.full(x.shape, 0.4)

    filtered = tuned.forward_filter(grid, loglik, drift, noise, BIN_S)
    error = {name: np.sqrt(np.mean((d - z) ** 2)) for name, d in (("ml", ml), ("f", filtered))}
    assert error["f"] < 0.7 * error["ml"]


def test_no_bin_after_the_read_window_moves_the_read_position() -> None:
    """D-108: the position read at light off uses only bins up to the end of the read window.
    Shifting any one later bin of a scored trial leaves its read unchanged, under the tuned
    decode and under its filter."""
    rng = np.random.default_rng(10)
    trials, bins, per = 200, 40, round(BIN_S / BASE_BIN_S)  # 2 s up to the go cue
    slopes, mids = _cells(40, 11)
    z = _walk(trials, bins, 12)
    counts = rng.poisson(_rates(np.repeat(z, per, axis=1), slopes, mids) * BASE_BIN_S)
    side = np.where(z[:, -1] >= 0, 1, -1).astype(np.int8)
    starts = np.arange(bins, dtype=float) * BIN_S
    go = bins * BIN_S
    projected = z + rng.normal(0, 0.3, z.shape)  # a stand-in for Route A's projection
    row, off = 195, 1.23  # a scored trial, outside the training, drift and recovery trials
    first, last = ablation.read_window(off, bin_s=BIN_S, read_s=0.05, n_bins=bins)
    assert (first, last) == (24, 25)

    def decode(c: np.ndarray) -> tuned.Decode:
        return tuned.decode(
            c, projected, side, settings=projection.Settings(bin_s=BIN_S),
            train=np.arange(60), drift_trials=np.arange(60, 180),
            window=starts >= go - 0.6 - 1e-9, starts=starts, go=go,
            recovery=dict.fromkeys(range(180, 190), 1.0),
        )  # fmt: skip

    base = decode(counts)
    assert base.filtered is not None
    for later in range(last + 1, bins):
        shifted = counts.copy()
        shifted[:, row, later * per : (later + 1) * per] += 3
        out = decode(shifted)
        assert out.filtered is not None
        for before, after in ((base.ml, out.ml), (base.filtered, out.filtered)):
            assert np.array_equal(before[row, : last + 1], after[row, : last + 1])
        assert not np.array_equal(base.filtered[row, later:], out.filtered[row, later:])
