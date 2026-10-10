"""Meter maths on synthetic data with a known answer (D-08, D-21)."""

from __future__ import annotations

import numpy as np
import pytest

from intention.meter.ridge import (
    fit_ridge,
    group_folds,
    heldout,
    predict,
    rankdata,
    shuffled,
    spearman,
    transfer,
)


def _data(n_groups: int = 12, per: int = 8, d: int = 300, noise: float = 0.3, seed: int = 0):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=d)
    w /= np.linalg.norm(w)
    x = rng.normal(size=(n_groups * per, d)) * 2.0
    y = x @ w + noise * rng.normal(size=n_groups * per)
    groups = [f"v{i // per:02d}" for i in range(n_groups * per)]
    return x, y, groups, w


def test_ridge_recovers_a_planted_direction() -> None:
    x, y, _, w = _data(d=50, n_groups=40)
    fit = fit_ridge(x, y, 1e-4)
    cos = float(fit.weights @ w / np.linalg.norm(fit.weights))
    assert cos > 0.95
    assert np.allclose(predict(fit, x), x @ fit.weights + fit.intercept)


def test_group_folds_never_split_a_group() -> None:
    groups = [f"g{i // 3}" for i in range(30)]
    masks = group_folds(groups, 4, seed=1)
    assert sum(m.sum() for m in masks) == 30
    for m in masks:
        inside = {g for g, keep in zip(groups, m, strict=True) if keep}
        outside = {g for g, keep in zip(groups, m, strict=True) if not keep}
        assert not inside & outside
    with pytest.raises(ValueError, match="cannot make"):
        group_folds(["a", "b"], 4, seed=0)


def test_heldout_scores_a_real_signal_and_not_a_shuffled_one() -> None:
    x, y, groups, _ = _data(d=50, n_groups=24)
    alphas = [0.001, 0.01, 0.1, 1.0]
    real = heldout(x, y, groups, alphas=alphas, k=4, seed=0)
    assert real["spearman"] > 0.9 and real["r2"] > 0.9 and real["dom_spearman"] > 0.5
    null = shuffled(x, y, groups, alphas=alphas, k=4, seed=0, repeats=5)
    assert max(null) < real["spearman"] - 0.3


def test_transfer_and_ranks() -> None:
    x, y, groups, _ = _data(n_groups=16)
    first_half = np.array([g < "v08" for g in groups])
    assert transfer(x, y, first_half, 0.01) > 0.5
    assert list(rankdata(np.array([3.0, 1.0, 1.0, 2.0]))) == [4.0, 1.5, 1.5, 3.0]
    assert spearman(np.array([1.0, 2, 3]), np.array([3.0, 2, 1])) == pytest.approx(-1.0)
    assert np.isnan(spearman(np.array([1.0, 1, 1]), np.array([1.0, 2, 3])))
