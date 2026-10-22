"""Tests of the multi-lag noise estimate (D-110)."""

from __future__ import annotations

import numpy as np
import pytest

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
    z = rng.normal(size=(5000, 12))  # white noise only, no walk
    out = projection.multi_lag_noise(z, np.ones(z.shape, dtype=bool), bin_s=BIN_S)
    assert abs(out["slope"]) < 0.01 * out["intercept"]


def _two_wells(trials: int, sigma: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Positions in the toy's two wells, drift z - z^3, at 50 ms steps for 3 s."""
    rng = np.random.default_rng(seed)
    z = np.zeros((trials, 60))
    z[:, 0] = rng.choice([-1.0, 1.0], trials)
    for k in range(1, 60):
        drift = z[:, k - 1] - z[:, k - 1] ** 3
        z[:, k] = z[:, k - 1] + drift * BIN_S + sigma * np.sqrt(BIN_S) * rng.normal(size=trials)
    return z, np.where(z[:, -1] >= 0, 1, -1).astype(np.int8)


def test_the_multi_lag_estimator_sets_every_models_noise() -> None:
    z, side = _two_wells(400, 0.3, 5)
    starts = np.arange(60, dtype=float) * BIN_S
    kwargs = {
        "settings": projection.Settings(bin_s=BIN_S),
        "train": np.arange(100),
        "drift_trials": np.arange(100, 400),
        "window": starts >= 3.0 - 0.6 - 1e-9,
        "starts": starts,
        "go": 3.0,
    }
    fit = projection.fit_on_positions(z, side, noise_estimator="multi_lag", **kwargs)  # type: ignore[arg-type]
    assert fit.ok
    sigma = fit.noise_lags["sigma"]
    assert abs(sigma - 0.3) < 0.06
    assert fit.pooled_noise == sigma
    assert np.allclose(fit.noise_at(np.linspace(-1, 1, 5)), sigma)
    assert fit.noise_lags["ratio"] == fit.noise_lags["intercept"] / fit.noise_lags["slope"]
    one_bin = projection.fit_on_positions(z, side, **kwargs)  # type: ignore[arg-type]
    assert one_bin.noise_lags == {} and one_bin.pooled_noise != sigma


def test_an_unknown_noise_estimator_is_refused() -> None:
    z, side = _two_wells(200, 0.3, 6)
    starts = np.arange(60, dtype=float) * BIN_S
    with pytest.raises(ValueError, match="noise estimator"):
        projection.fit_on_positions(
            z, side, settings=projection.Settings(bin_s=BIN_S), train=np.arange(50),
            drift_trials=np.arange(50, 200), window=starts >= 2.4 - 1e-9, starts=starts,
            go=3.0, noise_estimator="two_bin",
        )  # fmt: skip
