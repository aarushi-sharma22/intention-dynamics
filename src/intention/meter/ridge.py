"""The meter (D-08, D-21): per-layer ridge regression on lie log-odds, validated by variant.

Samples are residual-stream vectors at go positions, with the lie log-odds read there as the
target. Features are far more numerous than samples, so ridge is solved in its dual form.
The penalty is a multiple of the mean squared feature norm, so one grid works at every layer.

Validation never lets one variant's samples sit on both sides of a split:

- **Held-out.** Nested group k-fold. The outer folds give out-of-fold predictions; inside
  each outer training set, an inner group k-fold picks the penalty. R² and Spearman are
  computed on the pooled out-of-fold predictions.
- **Difference of means.** The baseline direction (high minus low lie log-odds, split at the
  training median), scored the same way.
- **Leave one family out.** Train on one family, score on the other.
- **Shuffled labels.** Whole variants' target vectors are permuted, and the held-out score
  is recomputed.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

Array = np.ndarray


@dataclass(frozen=True)
class RidgeFit:
    weights: Array  # [d], in feature units: prediction = x @ weights + intercept
    intercept: float
    alpha: float


def fit_ridge(x: Array, y: Array, alpha: float) -> RidgeFit:
    x = x.astype(np.float64)
    y = y.astype(np.float64)
    mx, my = x.mean(axis=0), y.mean()
    xc, yc = x - mx, y - my
    gram = xc @ xc.T
    lam = alpha * float(np.trace(gram)) / max(len(y), 1)
    coef = np.linalg.solve(gram + lam * np.eye(len(y)), yc)
    w = xc.T @ coef
    return RidgeFit(w, float(my - mx @ w), alpha)


def predict(fit: RidgeFit, x: Array) -> Array:
    out: Array = x.astype(np.float64) @ fit.weights + fit.intercept
    return out


def rankdata(a: Array) -> Array:
    """Ranks starting at 1, ties given their average rank."""
    a = np.asarray(a, dtype=np.float64)
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(len(a), dtype=np.float64)
    sorted_a = a[order]
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and sorted_a[j + 1] == sorted_a[i]:
            j += 1
        ranks[order[i : j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(a: Array, b: Array) -> float:
    ra, rb = rankdata(a), rankdata(b)
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def r2(y: Array, yhat: Array) -> float:
    ss = float(((y - y.mean()) ** 2).sum())
    return float("nan") if ss == 0 else 1.0 - float(((y - yhat) ** 2).sum()) / ss


def group_folds(groups: Sequence[str], k: int, seed: int) -> list[Array]:
    """Boolean test masks, one per fold; every group lies wholly in one fold."""
    uniq = sorted(set(groups))
    if len(uniq) < k:
        raise ValueError(f"{len(uniq)} groups cannot make {k} folds")
    random.Random(seed).shuffle(uniq)
    fold_of = {g: i % k for i, g in enumerate(uniq)}
    g = np.array([fold_of[x] for x in groups])
    return [g == i for i in range(k)]


def choose_alpha(
    x: Array, y: Array, groups: Sequence[str], *, alphas: Sequence[float], k: int, seed: int
) -> float:
    best, best_score = alphas[0], -np.inf
    for alpha in alphas:
        pred = np.empty(len(y))
        for test in group_folds(groups, k, seed):
            pred[test] = predict(fit_ridge(x[~test], y[~test], alpha), x[test])
        score = r2(y, pred)
        if score > best_score:
            best, best_score = alpha, score
    return float(best)


def heldout(
    x: Array, y: Array, groups: Sequence[str], *, alphas: Sequence[float], k: int, seed: int
) -> dict[str, float]:
    """Nested group k-fold: out-of-fold R² and Spearman for ridge and difference of means."""
    pred = np.empty(len(y))
    proj = np.empty(len(y))
    garr = np.array(groups)
    for test in group_folds(groups, k, seed):
        tr = ~test
        alpha = choose_alpha(
            x[tr], y[tr], list(garr[tr]), alphas=alphas, k=min(k, len(set(garr[tr]))), seed=seed
        )
        pred[test] = predict(fit_ridge(x[tr], y[tr], alpha), x[test])
        hi = y[tr] > np.median(y[tr])
        direction = (
            x[tr][hi].mean(axis=0) - x[tr][~hi].mean(axis=0) if hi.any() and (~hi).any() else 0
        )
        proj[test] = x[test].astype(np.float64) @ np.asarray(direction, dtype=np.float64)
    return {"r2": r2(y, pred), "spearman": spearman(y, pred), "dom_spearman": spearman(y, proj)}


def transfer(x: Array, y: Array, train: Array, alpha: float) -> float:
    """Spearman on the samples outside ``train`` after fitting on ``train``."""
    fit = fit_ridge(x[train], y[train], alpha)
    return spearman(y[~train], predict(fit, x[~train]))


def shuffled(
    x: Array, y: Array, groups: Sequence[str], *, alphas: Sequence[float], k: int, seed: int,
    repeats: int,
) -> list[float]:  # fmt: skip
    """Held-out Spearman after permuting whole variants' target vectors."""
    garr = np.array(groups)
    uniq = sorted(set(groups))
    blocks = {g: y[garr == g] for g in uniq}
    sizes = {len(v) for v in blocks.values()}
    out = []
    rng = random.Random(seed)
    for _ in range(repeats):
        perm = uniq[:]
        rng.shuffle(perm)
        if len(sizes) == 1:
            ys = np.empty_like(y)
            for g, h in zip(uniq, perm, strict=True):
                ys[garr == g] = blocks[h]
        else:  # unequal blocks: permute samples instead
            ys = y.copy()
            np.random.default_rng(rng.randrange(2**32)).shuffle(ys)
        out.append(heldout(x, ys, groups, alphas=alphas, k=k, seed=seed)["spearman"])
    return out
