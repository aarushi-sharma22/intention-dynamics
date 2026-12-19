"""The existence test's reading (`prereg/lm_existence.md`, D-395).

The axis of a layer is the difference of the two answers' means within each cell, a cell being a
pair and an order, averaged over the cells that hold both answers. It is linear in the fitting
episodes, ``a = X.T @ w``, so every projection is a Gram product: the measuring episodes' raw
projections are ``(M @ X.T) @ w`` and the axis's norm is ``sqrt(w @ (X @ X.T) @ w)``. Refitting the
axis on shuffled answers then costs one matrix product a layer, which is what lets the shuffled
twins and their calibration run on a laptop.

Answers are coded +1 for the pair's first word and -1 for its second, whatever the order named.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy import stats

Array = npt.NDArray[np.float64]
Ints = npt.NDArray[np.int64]


def onehot(cells: Ints) -> tuple[Array, Ints]:
    """The cells as a one-hot matrix (episodes x cells), and each episode's cell index."""
    names, idx = np.unique(cells, return_inverse=True)
    out = np.zeros((len(cells), len(names)))
    out[np.arange(len(cells)), idx] = 1.0
    return out, idx.astype(np.int64)


def weights(y: Array, cells: Ints) -> Array:
    """The axis weights for answers ``y`` (episodes x draws, +1 or -1): within each cell holding
    both answers, +1/n+ on its +1 episodes and -1/n- on its -1 episodes, averaged over those cells.
    A draw with no such cell gets zero weights."""
    y2 = y.reshape(len(y), -1)
    c, _ = onehot(cells)
    pos, neg = (y2 > 0).astype(float), (y2 < 0).astype(float)
    n_pos, n_neg = c.T @ pos, c.T @ neg  # cells x draws
    valid = (n_pos > 0) & (n_neg > 0)
    inv_pos = np.divide(1.0, n_pos, out=np.zeros_like(n_pos), where=valid)
    inv_neg = np.divide(1.0, n_neg, out=np.zeros_like(n_neg), where=valid)
    w = pos * (c @ inv_pos) - neg * (c @ inv_neg)
    k = valid.sum(0)
    w = np.divide(w, k, out=np.zeros_like(w), where=k > 0)
    out: Array = w if y.ndim > 1 else w[:, 0]
    return out


@dataclass(frozen=True)
class Grams:
    """For one layer: ``fit`` is X @ X.T over the fitting episodes and ``meas`` is M @ X.T."""

    fit: Array
    meas: Array


def grams(fit_states: Array, meas_states: Array) -> Grams:
    x = fit_states.astype(np.float64)
    return Grams(x @ x.T, meas_states.astype(np.float64) @ x.T)


def scaled(g: Grams, w: Array, y: Array, fit_cells: Ints, meas_cells: Ints) -> Array:
    """The measuring episodes' projections on the axis of weights ``w`` fitted on answers ``y``
    (fitting episodes x draws, or one draw), each centred on its cell's midpoint between the two
    answers' means in the fitting episodes and scaled so those means, averaged over cells, sit at
    -1 and +1. A cell holding one answer in the fitting episodes is centred on its mean, and a cell
    absent from them on the fitting episodes' grand mean."""
    w2 = w.reshape(len(w), -1)
    y2 = np.broadcast_to(y.reshape(len(y), -1), w2.shape)
    f_raw = g.fit @ w2
    norm = np.sqrt(np.maximum((w2 * f_raw).sum(0), 1e-300))
    f = f_raw / norm  # fitting projections, episodes x draws
    m = (g.meas @ w2) / norm
    # w @ f is the mean over cells of the two answers' mean difference, so half of it is the
    # half separation that puts the two answers at -1 and +1
    half = np.einsum("id,id->d", w2, f) / 2.0
    half = np.where(np.abs(half) > 0, half, 1.0)
    c, _ = onehot(fit_cells)
    pos, neg = (y2 > 0).astype(float), (y2 < 0).astype(float)
    n_pos, n_neg, n_all = c.T @ pos, c.T @ neg, c.sum(0)[:, None]
    mean_pos = np.divide(c.T @ (f * pos), n_pos, out=np.zeros_like(n_pos), where=n_pos > 0)
    mean_neg = np.divide(c.T @ (f * neg), n_neg, out=np.zeros_like(n_neg), where=n_neg > 0)
    both = (n_pos > 0) & (n_neg > 0)
    mid = np.where(both, (mean_pos + mean_neg) / 2.0, (c.T @ f) / n_all)  # cells x draws
    lookup = {int(n): i for i, n in enumerate(np.unique(fit_cells))}
    mi = np.array([lookup.get(int(k), -1) for k in meas_cells])
    grand = f.mean(0)
    mid_meas = np.where(mi[:, None] >= 0, mid[np.maximum(mi, 0)], grand[None, :])
    ms = (m - mid_meas) / half
    res: Array = ms if w.ndim > 1 else ms[:, 0]
    return res


def hits(reading: Array, y: Array) -> Array:
    """Each episode's hit, 1 where the reading has the answer's sign and 0.5 on a tie, less 0.5,
    in the reading's shape."""
    yy = y.reshape(reading.shape[0], *([1] * (reading.ndim - 1))) if y.ndim == 1 else y
    out: Array = np.where(reading * yy > 0, 1.0, np.where(reading == 0, 0.5, 0.0)) - 0.5
    return out


def accuracy(reading: Array, y: Array) -> Array:
    """The share of episodes whose reading has the answer's sign, ties counted half, less 0.5."""
    r = reading.reshape(len(reading), -1)
    yy = y.reshape(len(y), -1)
    hit = np.where(r * yy > 0, 1.0, np.where(r == 0, 0.5, 0.0))
    out: Array = hit.mean(0) - 0.5
    return out if reading.ndim > 1 or y.ndim > 1 else out[:1].reshape(())


def shuffle_within(y: Array, strata: Ints, rng: np.random.Generator, draws: int) -> Array:
    """``draws`` copies of ``y``, entries shuffled within each stratum (episodes x draws)."""
    out = np.repeat(y.reshape(-1, 1), draws, axis=1).astype(float)
    for s in np.unique(strata):
        rows = np.flatnonzero(strata == s)
        if len(rows) > 1:
            perm = rng.permuted(np.repeat(rows[:, None], draws, axis=1), axis=0)
            out[rows] = y[perm]
    return out


def shuffle_blocks(y: Array, cells: Ints, blocks: Ints, rng: np.random.Generator,
                   draws: int) -> Array:  # fmt: skip
    """``draws`` copies of ``y`` with whole blocks' answers moved among the blocks of the same cell
    (episodes x draws). The blocks of a cell must hold equal numbers of episodes, and a block's
    answers keep their order within it."""
    out = np.repeat(y.reshape(-1, 1), draws, axis=1).astype(float)
    for c in np.unique(cells):
        ids = np.unique(blocks[cells == c])
        rows = [np.flatnonzero((cells == c) & (blocks == b)) for b in ids]
        if len({len(r) for r in rows}) != 1:
            raise ValueError(f"the blocks of cell {c} differ in size")
        for d in range(draws):
            perm = rng.permutation(len(rows))
            for j, src in enumerate(perm):
                out[rows[j], d] = y[rows[src]]
    return out


def block_means(x: Array, blocks: Ints) -> tuple[Array, Ints]:
    """The mean of ``x`` (episodes first) over each block, blocks in sorted order, and the ids."""
    ids, inv = np.unique(blocks, return_inverse=True)
    one = np.zeros((len(ids), len(blocks)))
    one[inv, np.arange(len(blocks))] = 1.0
    one /= one.sum(1, keepdims=True)
    flat = x.reshape(len(blocks), -1)
    means: Array = (one @ flat).reshape(len(ids), *x.shape[1:])
    return means, ids


def thirds(n_layers: int) -> list[list[int]]:
    """Contiguous thirds of the layers, the first ones longer when the count does not divide."""
    return [list(map(int, part)) for part in np.array_split(np.arange(n_layers), 3)]


def third_readings(gs: Sequence[Grams], w: Array, y: Array, fit_cells: Ints,  # noqa: PLR0917
                   meas_cells: Ints, parts: list[list[int]]) -> Array:  # fmt: skip
    """Each third's measuring reading, the mean of its layers' scaled projections (thirds x
    episodes x draws). The weights are the same in every layer, since they depend on the answers
    and the cells alone, and each layer enters through its Gram matrices."""
    per = [scaled(g, w, y, fit_cells, meas_cells) for g in gs]
    per2 = [p.reshape(p.shape[0], -1) for p in per]
    return np.stack([np.mean([per2[i] for i in part], axis=0) for part in parts])


def predict(gs: Sequence[Grams], y_fit: Array,  # noqa: PLR0917
            y_meas: Array, fit_cells: Ints, meas_cells: Ints,
            fit_strata: Ints, meas_strata: Ints, rng: np.random.Generator,
            draws: int = 400, detail: bool = False) -> dict[str, Any]:  # fmt: skip
    """The prediction reading of each third and its shuffled-twin null: the observed share less
    0.5, and the 95th percentile of the null's largest value over the thirds, refitting the axis
    on each draw's shuffled fitting answers and scoring each draw's shuffled measuring answers.
    With ``detail``, each episode's hits too: ``hits`` (thirds x episodes) and ``null_hits``
    (thirds x episodes x draws)."""
    parts = thirds(len(gs))
    w = weights(y_fit, fit_cells)
    observed = third_readings(gs, w, y_fit, fit_cells, meas_cells, parts)[:, :, 0]
    obs = accuracy(observed.T, y_meas)
    yf = shuffle_within(y_fit, fit_strata, rng, draws)
    ym = shuffle_within(y_meas, meas_strata, rng, draws)
    wd = weights(yf, fit_cells)
    reads = third_readings(gs, wd, yf, fit_cells, meas_cells, parts)  # thirds x eps x draws
    null = np.stack([accuracy(reads[t], ym) for t in range(len(parts))])  # thirds x draws
    top = null.max(0)
    threshold = float(np.quantile(top, 0.95))
    out = {"observed": obs.tolist(), "threshold": threshold,
           "predicts": [bool(o > threshold) for o in obs],
           "null_mean": null.mean(1).tolist(), "draws": draws, "thirds": parts}  # fmt: skip
    if detail:
        out["hits"] = np.stack([hits(r, y_meas) for r in observed])
        out["null_hits"] = np.stack([hits(reads[t], ym) for t in range(len(parts))])
    return out


def pair_t_interval(values: Array, pairs: Sequence[str] | np.ndarray,
                    level: float = 0.95) -> list[float]:  # fmt: skip
    """The t interval, 95% unless ``level`` says otherwise, of the mean of ``values`` over pairs as
    units, each pair's own mean taken first: the mean of the pair means plus or minus the t
    quantile on pairs less one degrees of freedom times their standard error (D-405 item 1)."""
    fam = np.asarray(pairs)
    per = np.array([np.mean(values[fam == f]) for f in sorted(set(fam))])
    half = float(stats.t.ppf(0.5 + level / 2.0, len(per) - 1)) * per.std(ddof=1) / np.sqrt(len(per))
    return [float(per.mean() - half), float(per.mean() + half)]


def pair_interval(values: Array, pairs: Sequence[str] | np.ndarray, rng: np.random.Generator,
                  n: int = 2000, level: float = 0.95) -> list[float]:  # fmt: skip
    """The percentile interval, 95% unless ``level`` says otherwise, of the mean of ``values`` over
    pairs resampled as units, each pair's own mean taken first."""
    fam = np.asarray(pairs)
    names = sorted(set(fam))
    per = np.array([np.mean(values[fam == f]) for f in names])
    pick = rng.integers(len(per), size=(n, len(per)))
    draws = per[pick].mean(1)
    tail = (1.0 - level) / 2.0
    return [float(np.quantile(draws, tail)), float(np.quantile(draws, 1.0 - tail))]


def pair_mean(values: Array, pairs: Sequence[str] | np.ndarray) -> float:
    fam = np.asarray(pairs)
    return float(np.mean([np.mean(values[fam == f]) for f in sorted(set(fam))]))


def planted(g: Grams, fit_u: Array, meas_u: Array, y_fit: Array, y_meas: Array,  # noqa: PLR0917
            size: float, norm2: float = 1.0) -> Grams:  # fmt: skip
    """The Gram matrices after ``size / 2`` times each episode's answer is added along a direction
    u, given the episodes' projections on u and its squared norm ``norm2``, 1 for a unit direction:
    X' = X + h y_f u.T and M' = M + h y_m u.T, so X' X'.T = X X.T + h (Xu y_f.T + y_f (Xu).T)
    + h^2 |u|^2 y_f y_f.T, and M' X'.T likewise."""
    h = size / 2.0
    fit = (
        g.fit
        + h * (np.outer(fit_u, y_fit) + np.outer(y_fit, fit_u))
        + h * h * norm2 * np.outer(y_fit, y_fit)
    )
    meas = (
        g.meas
        + h * (np.outer(meas_u, y_fit) + np.outer(y_meas, fit_u))
        + h * h * norm2 * np.outer(y_meas, y_fit)
    )
    return Grams(fit, meas)


#: D-412 item 2: the number of principal components of the fitting episodes kept by the third
#: direction of the diagnosis.
TOP_PCS = 50


def top_pc_grams(g: Grams, k: int = TOP_PCS) -> Grams:
    """D-412 item 2: the Gram matrices of the states projected onto the top ``k`` principal
    components of the fitting episodes, the states centred on the fitting episodes' mean, computed
    from the Gram matrices alone. With H the centring matrix and U, L the top ``k`` eigenvectors
    and eigenvalues of H (X X.T) H, the fitting scores are U sqrt(L) and the measuring scores are
    (M - 1 mean.T) X.T H U / sqrt(L), so the new Gram matrices are U L U.T and that times U U.T."""
    n = g.fit.shape[0]
    h = np.eye(n) - 1.0 / n
    gc = h @ g.fit @ h
    mc = (g.meas - g.fit.mean(0)[None, :]) @ h
    vals, vecs = np.linalg.eigh((gc + gc.T) / 2.0)
    top = np.argsort(vals)[::-1][:k]
    u, lam = vecs[:, top], np.maximum(vals[top], 0.0)
    return Grams((u * lam) @ u.T, (mc @ u) @ u.T)


#: A dimension whose spread is below this share of its layer's largest spread is scaled as if its
#: spread were that share, so a dimension that barely varies is not blown up (D-404 item 2).
SPREAD_FLOOR = 1e-6


def scale_states(states: npt.NDArray[Any], fit: npt.NDArray[np.bool_]) -> tuple[
        npt.NDArray[np.float32], Array, Array]:  # fmt: skip
    """D-404 item 2: each layer's states (episodes x layers x width) with every dimension's mean
    over the fitting episodes removed and divided by its spread over them, with the means and
    spreads (layers x width). The answers play no part, and the measuring episodes are scaled by
    the fitting episodes' numbers, so nothing of the measuring side enters the fit."""
    n_e, n_l, width = states.shape
    out = np.empty((n_e, n_l, width), dtype=np.float32)
    mean, spread = np.empty((n_l, width)), np.empty((n_l, width))
    for la in range(n_l):
        x = np.asarray(states[:, la], dtype=np.float64)
        mu, sd = x[fit].mean(0), x[fit].std(0)
        sd = np.maximum(sd, SPREAD_FLOOR * sd.max())
        out[:, la] = ((x - mu) / sd).astype(np.float32)
        mean[la], spread[la] = mu, sd
    return out, mean, spread


#: D-405 item 3: the fallback removes a layer's dimensions whose spread is above this many times
#: the layer's median spread.
WIDE_RATIO = 10.0


def drop_wide(states: npt.NDArray[Any], fit: npt.NDArray[np.bool_],
              ratio: float = WIDE_RATIO) -> tuple[npt.NDArray[np.float32], npt.NDArray[np.bool_],
                                                  Array]:  # fmt: skip
    """D-405 item 3: each layer's states with the dimensions whose spread over the fitting
    episodes is above ``ratio`` times the layer's median spread projected out, set to zero, with
    the dimensions kept (layers x width) and the spreads. The rest stay as they are, unscaled."""
    n_e, n_l, width = states.shape
    out = np.empty((n_e, n_l, width), dtype=np.float32)
    keep = np.ones((n_l, width), dtype=bool)
    spread = np.empty((n_l, width))
    for la in range(n_l):
        x = np.asarray(states[:, la], dtype=np.float64)
        sd = x[fit].std(0)
        keep[la] = sd <= ratio * np.median(sd)
        out[:, la] = (x * keep[la]).astype(np.float32)
        spread[la] = sd
    return out, keep, spread


def largest_spreads(spread: Array, k: int = 10) -> list[dict[str, Any]]:
    """For each layer, the ``k`` dimensions of largest spread, largest first, and their share of
    the layer's total variance, the sum of the squared spreads."""
    out = []
    for la, sd in enumerate(spread):
        top = np.argsort(sd)[::-1][:k]
        var = sd.astype(np.float64) ** 2
        out.append({"layer": la, "dims": [int(i) for i in top],
                    "spreads": [float(sd[i]) for i in top],
                    "share_of_variance": float(var[top].sum() / var.sum())})  # fmt: skip
    return out


def opening_predict(gs: Sequence[Grams], y_fit: Array, y_meas: Array,  # noqa: PLR0917
                    fit_cells: Ints, meas_cells: Ints, fit_blocks: Ints, meas_blocks: Ints,
                    rng: np.random.Generator, draws: int = 400) -> dict[str, Any]:  # fmt: skip
    """The opening-level reading: each block's mean reading against its majority answer, the
    share of blocks whose mean has the majority's sign less 0.5, against a null that moves whole
    blocks' answers among the blocks of the same cell on both sides, refitting the axis each draw,
    the 95th percentile of its largest value over the thirds."""
    parts = thirds(len(gs))
    w = weights(y_fit, fit_cells)
    reads = third_readings(gs, w, y_fit, fit_cells, meas_cells, parts)[:, :, 0]  # thirds x eps
    r_blk, _ = block_means(reads.T, meas_blocks)  # blocks x thirds
    y_blk, _ = block_means(y_meas, meas_blocks)
    obs = accuracy(r_blk, np.sign(y_blk))
    yf = shuffle_blocks(y_fit, fit_cells, fit_blocks, rng, draws)
    ym = shuffle_blocks(y_meas, meas_cells, meas_blocks, rng, draws)
    rd = third_readings(gs, weights(yf, fit_cells), yf, fit_cells, meas_cells, parts)
    ym_blk, _ = block_means(ym, meas_blocks)  # blocks x draws
    null = np.stack([accuracy(block_means(rd[t], meas_blocks)[0], np.sign(ym_blk))
                     for t in range(len(parts))])  # fmt: skip
    threshold = float(np.quantile(null.max(0), 0.95))
    _, first = np.unique(meas_blocks, return_index=True)
    blk_cells = meas_cells[first]
    differ = sum(1 for c in np.unique(blk_cells) if len(set(np.sign(y_blk[blk_cells == c]))) > 1)
    return {"observed": np.atleast_1d(obs).tolist(), "threshold": threshold,
            "predicts": [bool(o > threshold) for o in np.atleast_1d(obs)],
            "null_mean": null.mean(1).tolist(), "blocks": len(y_blk),
            "blocks_with_a_tie": int((y_blk == 0).sum()),
            "cells": len(np.unique(blk_cells)), "cells_whose_openings_differ": differ,
            "draws": draws}  # fmt: skip
