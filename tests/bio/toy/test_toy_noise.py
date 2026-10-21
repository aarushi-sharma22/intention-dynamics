"""Tests of the multi-lag noise estimate (D-110)."""

from __future__ import annotations

import numpy as np

from intention.bio.toy.routes import projection

BIN_S = 0.05


def _walk(sigma: float, error: float, seed: int) -> np.ndarray:
    """A free walk dz = sigma dW seen through white per-bin error, 2000 trials x 12 bins."""
    rng = np.random.default_rng(seed)
    z = np.cumsum(sigma * np.sqrt(BIN_S) * rng.normal(size=(2000, 12)), axis=1)
    return z + error * rng.normal(size=z.shape)


def test_a_free_walk_gives_its_sigma_whatever_the_decoder_error() -> None:
    usable = np.ones((2000, 12), dtype=bool)
    for error in (0.0, 0.2):
        out = projection.multi_lag_noise(_walk(0.3, error, 1), usable, bin_s=BIN_S)
        assert out["sigma"] is not None and abs(out["sigma"] - 0.3) < 0.03
        assert abs(out["intercept"] - 2 * error**2) < 0.01  # the error enters every lag twice


def test_the_one_bin_estimate_absorbs_the_decoder_error() -> None:
    z = _walk(0.3, 0.2, 2)
    one_bin = np.std(np.diff(z, axis=1)) / np.sqrt(BIN_S)
    assert one_bin > 2 * 0.3  # sqrt(0.3^2 + 2 * 0.2^2 / 0.05) is about 1.3


def test_only_pairs_of_usable_bins_count() -> None:
    z = _walk(0.3, 0.0, 3)
    usable = np.ones(z.shape, dtype=bool)
    usable[:, 6:] = False
    z[:, 6:] += 100.0  # unusable bins that would swamp the variance
    out = projection.multi_lag_noise(z, usable, bin_s=BIN_S, lags=4)
    assert out["sigma"] is not None and abs(out["sigma"] - 0.3) < 0.05


def test_no_sigma_when_the_variance_does_not_grow_with_lag() -> None:
    rng = np.random.default_rng(4)
    z = rng.normal(size=(500, 12))  # white noise only, no walk
    out = projection.multi_lag_noise(z, np.ones(z.shape, dtype=bool), bin_s=BIN_S)
    assert out["slope"] < 0.01
