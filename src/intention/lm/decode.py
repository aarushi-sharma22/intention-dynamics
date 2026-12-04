"""The smoke test's decoder after the audit (D-295, `docs/lm/2026-12-01_lm_smoke_spec.md`).

- Each pair has its own axis, fitted on half its templates and read on the other half, then the
  halves swapped, so every twin pair is read once by an axis that never saw it (cross-fitting).
- The decode is scored by twins: a twin pair is a hit when the sign of the first episode's
  projection less its twin's matches the sign of their labels' difference. The midpoint rule, a
  threshold halfway between the training classes' mean projections, and the area under the curve
  are read beside it.
- Three estimators of the axis: the difference of class means, shrinkage LDA with the Ledoit and
  Wolf weight, and L2 logistic regression on dimensions standardised on the training half.
- The null swaps the held-out labels within twin pairs, which turns each twin pair's hit into a miss
  and back, the same swaps applied to every cell, so the largest accuracy over cells gives a
  family-wise threshold.
- Intervals resample families only, a family being a pair, with every twin pair of a drawn family
  kept as it is.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import beta

Array = npt.NDArray[np.float64]
EDGES = (0, 4, 16, 64, 256)
ESTIMATORS = ("mean", "lda", "logistic")
PENALTY = 1.0


def bands(cue_end: int, gap_end: int, go_end: int, answer: int) -> dict[str, npt.NDArray[np.int64]]:
    """S2's bands from the cue's end, the open one only where the gap leaves at least 4 positions
    past 256, and no empty band (D-295), then the go line's last token and the answer."""
    out: dict[str, npt.NDArray[np.int64]] = {}
    for lo, hi in itertools.pairwise(EDGES):
        idx = np.arange(cue_end + lo, min(cue_end + hi, gap_end))
        if idx.size:
            out[f"cue end, {lo} to {hi}"] = idx
    if gap_end - (cue_end + EDGES[-1]) >= 4:
        out[f"cue end, {EDGES[-1]} to filler end"] = np.arange(cue_end + EDGES[-1], gap_end)
    out["go, last token"] = np.array([go_end - 1])
    out["answer"] = np.array([answer])
    return out


def _ledoit_wolf_inverse(xc: Array, v: Array) -> Array:
    """Apply the inverse of the Ledoit-Wolf shrunk covariance of the centred rows ``xc`` to ``v``,
    through the n by n Gram matrix, so the p by p matrix is never formed."""
    n, p = xc.shape
    gram = xc @ xc.T
    tr = np.trace(gram) / n  # trace of S
    mu = tr / p
    s_fro2 = float((gram**2).sum()) / n**2  # squared Frobenius norm of S
    d2 = s_fro2 - p * mu**2  # of S less mu I
    row4 = np.diag(gram) ** 2
    quad = (gram**2).sum(1) / n  # x_k' S x_k
    b2bar = float((row4 - 2 * quad).sum() + n * s_fro2) / n**2
    delta = min(b2bar, d2) / d2 if d2 > 0 else 1.0
    a = delta * mu
    b = (1 - delta) / n
    if a <= 0:
        a = 1e-12
    inner = np.linalg.solve(a * np.eye(n) + b * gram, xc @ v)
    out: Array = (v - b * (xc.T @ inner)) / a
    return out


def _logistic_dual(gram: Array, t: Array) -> Array:
    """L2 logistic regression with penalty PENALTY and a free intercept, solved over the training
    rows: the optimal weights lie in the span of the rows, w = z' a, so the problem is fitted on a
    through the Gram matrix z z', the same optimum as over every dimension. Newton's method on the
    n + 1 unknowns with a backtracking line search, a few steps where the rows are few (D-297)."""
    n = len(t)
    ab = np.zeros(n + 1)

    def value(v: Array) -> float:
        ka = gram @ v[:-1]
        m = ka + v[-1]
        return float((np.logaddexp(0.0, m) - t * m).sum() + 0.5 * PENALTY * v[:-1] @ ka)

    f = value(ab)
    for _ in range(100):
        a, b0 = ab[:-1], ab[-1]
        m = gram @ a + b0
        p = 1.0 / (1.0 + np.exp(-m))
        w = p * (1.0 - p)
        g = np.concatenate([gram @ (p - t + PENALTY * a), [(p - t).sum()]])
        h = np.empty((n + 1, n + 1))
        h[:n, :n] = gram @ (w[:, None] * gram) + PENALTY * gram
        h[:n, n] = h[n, :n] = gram @ w
        h[n, n] = w.sum()
        step = np.linalg.lstsq(h + 1e-10 * np.eye(n + 1), g, rcond=None)[0]
        k = 1.0
        while k > 1e-8:
            new = ab - k * step
            fn = value(new)
            if fn <= f - 1e-4 * k * float(g @ step):
                break
            k /= 2
        ab, done = new, abs(f - fn) < 1e-12 * max(1.0, abs(f))
        f = fn
        if done:
            break
    out: Array = ab[:-1]
    return out


def fit(x: Array, y: npt.NDArray[np.int64], estimator: str) -> Array:
    """The axis's direction from training rows ``x`` and labels ``y`` in {-1, +1}."""
    pos, neg = x[y == 1], x[y == -1]
    if estimator == "mean":
        d: Array = pos.mean(0) - neg.mean(0)
        return d
    if estimator == "lda":
        xc = np.concatenate([pos - pos.mean(0), neg - neg.mean(0)])
        return _ledoit_wolf_inverse(xc, pos.mean(0) - neg.mean(0))
    if estimator == "logistic":
        mu, sd = x.mean(0), x.std(0) + 1e-6
        z = (x - mu) / sd
        out: Array = (z.T @ _logistic_dual(z @ z.T, (y + 1) / 2.0)) / sd
        return out
    raise ValueError(f"no estimator {estimator!r}")


def halves(templates: Sequence[int], rng: np.random.Generator) -> tuple[set[int], set[int]]:
    t = sorted(set(templates))
    perm = [t[i] for i in rng.permutation(len(t))]
    return set(perm[: len(t) // 2]), set(perm[len(t) // 2 :])


def crossfit(
    x: Array,
    labels: npt.NDArray[np.int64],
    *,
    pairs: Sequence[str],
    templates: Sequence[int],
    split: dict[str, tuple[set[int], set[int]]],
    estimator: str,
    train_labels: npt.NDArray[np.int64] | None = None,
    single: bool = False,
) -> tuple[Array, Array]:  # fmt: skip
    """Every episode's held-out projection and the midpoint threshold that went with it. Within each
    pair, the axis fitted on one half of its templates reads the other half. ``train_labels``, when
    given, are the labels the axis is fitted on, as for a placebo, and ``labels`` are ignored."""
    fit_lab = labels if train_labels is None else train_labels
    proj = np.full(len(labels), np.nan)
    mid = np.full(len(labels), np.nan)
    pairs_a, temps = np.asarray(pairs), np.asarray(templates)
    for pair, (h0, h1) in split.items():
        in_pair = pairs_a == pair
        folds = ((h0, h1),) if single else ((h0, h1), (h1, h0))
        for train_t, test_t in folds:
            tr = in_pair & np.isin(temps, list(train_t))
            te = in_pair & np.isin(temps, list(test_t))
            if not te.any() or (fit_lab[tr] == 1).sum() < 2 or (fit_lab[tr] == -1).sum() < 2:
                continue
            w = fit(x[tr], fit_lab[tr], estimator)
            ptr = x[tr] @ w
            proj[te] = x[te] @ w
            mid[te] = 0.5 * (ptr[fit_lab[tr] == 1].mean() + ptr[fit_lab[tr] == -1].mean())
    return proj, mid


def twin_hits(proj: Array, labels: npt.NDArray[np.int64]) -> Array:
    """One value per twin pair, the episodes at 2k and 2k + 1: 1 when the projection's difference
    has the labels' sign, 0 when it has the other, 0.5 on a tie, NaN when either is unread."""
    a, b = proj[0::2], proj[1::2]
    s = np.sign(a - b) * np.sign(labels[0::2] - labels[1::2])
    out: Array = np.where(np.isnan(s), np.nan, np.where(s > 0, 1.0, np.where(s < 0, 0.0, 0.5)))
    return out


def midpoint_accuracy(proj: Array, mid: Array, labels: npt.NDArray[np.int64]) -> float:
    ok = ~np.isnan(proj)
    return float(np.mean(np.sign(proj[ok] - mid[ok]) == labels[ok]))


def auc(proj: Array, labels: npt.NDArray[np.int64]) -> float:
    ok = ~np.isnan(proj)
    pos, neg = proj[ok & (labels == 1)], proj[ok & (labels == -1)]
    if not len(pos) or not len(neg):
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).mean()
    eq = (pos[:, None] == neg[None, :]).mean()
    return float(gt + 0.5 * eq)


def permutation(hits: Array, rng: np.random.Generator, n: int = 2000) -> dict[str, Any]:
    """The within-twin swap null for cells by twin pairs ``hits``, (cells, twin pairs), NaN where
    unread. Returns each cell's accuracy, its own permutation p, and its family-wise p from the
    largest accuracy over cells under the same swaps."""
    h = np.asarray(hits, dtype=float)
    ok = ~np.isnan(h)
    filled = np.where(ok, h, 0.0)
    count = ok.sum(1)
    acc = filled.sum(1) / count
    flips = (rng.random((n, h.shape[1])) < 0.5).astype(float)  # (n, twin pairs)
    # swapping a twin pair's labels turns h into 1 - h
    perm = (filled @ (1.0 - flips).T + np.where(ok, 1.0 - h, 0.0) @ flips.T) / count[:, None]
    single = ((perm >= acc[:, None] - 1e-12).sum(1) + 1) / (n + 1)
    top = perm.max(0)
    family = ((top[None, :] >= acc[:, None] - 1e-12).sum(1) + 1) / (n + 1)
    return {"accuracy": acc, "p": single, "p_family": family,
            "family_threshold_95": float(np.quantile(top, 0.95))}  # fmt: skip


def family_interval(hits: Array, families: Sequence[str], rng: np.random.Generator,
                    n: int = 1000) -> list[float]:  # fmt: skip
    """The 95% interval of the twin-scored accuracy over resampled families, every twin pair of a
    drawn family kept. ``families`` has one entry per twin pair."""
    fam = np.asarray(families)
    names = sorted(set(fam[~np.isnan(hits)]))
    groups = [hits[(fam == f) & ~np.isnan(hits)] for f in names]
    draws = np.empty(n)
    for k in range(n):
        pick = rng.integers(len(groups), size=len(groups))
        draws[k] = np.concatenate([groups[i] for i in pick]).mean()
    return [float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))]


def effect_size(ep_states: Array, twin_states: Array, control_states: Array) -> dict[str, float]:
    """The twin difference's norm against a control twin's, (rows, width) each, the control having
    the same word on another template of equal cue length."""
    t = np.linalg.norm(ep_states - twin_states, axis=-1)
    c = np.linalg.norm(ep_states - control_states, axis=-1)
    return {"twin_norm_median": float(np.median(t)), "control_norm_median": float(np.median(c)),
            "ratio_of_medians": float(np.median(t) / np.median(c)), "rows": len(t)}  # fmt: skip


# D-296: the decoder-free measures and the decoder's d prime


def oriented(x: Array, labels: npt.NDArray[np.int64]) -> Array:
    """Each twin pair's difference, the episode labelled +1 less its twin, (twin pairs, width), for
    rows of episodes in twin pairs at 2k and 2k + 1."""
    sign = np.sign(labels[0::2] - labels[1::2]).astype(float)
    out: Array = (x[0::2] - x[1::2]) * sign[:, None]
    return out


def flips(n_twins: int, rng: np.random.Generator, n: int = 2000) -> Array:
    """Sign flips for the within-twin swap null, one per twin pair, shared by every cell."""
    out: Array = np.where(rng.random((n, n_twins)) < 0.5, -1.0, 1.0)
    return out


def mean_difference(diffs: Array, groups: Sequence[str], signs: Array) -> tuple[float, Array]:
    """The mean over groups of the norm of each group's mean oriented difference, and the same
    under each row of ``signs``, through each group's Gram matrix."""
    g = np.asarray(groups)
    obs, null = 0.0, np.zeros(signs.shape[0])
    names = sorted(set(g))
    for name in names:
        idx = np.flatnonzero(g == name)
        gram = diffs[idx] @ diffs[idx].T
        n = len(idx)
        obs += float(np.sqrt(max(gram.sum(), 0.0))) / n
        s = signs[:, idx]
        null += np.sqrt(np.maximum(np.einsum("pi,ij,pj->p", s, gram, s), 0.0)) / n
    return obs / len(names), null / len(names)


def standardised_family_p(obs: Array, null: Array) -> tuple[Array, Array]:
    """Each cell's own p and its family-wise p from the max over cells of the statistic
    standardised by its own null, ``obs`` (cells,) and ``null`` (cells, permutations)."""
    mu, sd = null.mean(1), null.std(1) + 1e-12
    z_obs = (obs - mu) / sd
    z_null = (null - mu[:, None]) / sd[:, None]
    n = null.shape[1]
    single = ((null >= obs[:, None] - 1e-12).sum(1) + 1) / (n + 1)
    top = z_null.max(0)
    family = ((top[None, :] >= z_obs[:, None] - 1e-12).sum(1) + 1) / (n + 1)
    return single, family


def dprime(z: Array) -> float:
    z = z[~np.isnan(z)]
    if len(z) < 3 or z.std(ddof=1) == 0:
        return float("nan")
    return float(z.mean() / z.std(ddof=1))


def unit_projections(x: Array, labels: npt.NDArray[np.int64], *, pairs: Sequence[str],
                     templates: Sequence[int], split: dict[str, tuple[set[int], set[int]]],
                     estimator: str, attribute: npt.NDArray[np.int64] | None = None,
                     single: bool = False) -> Array:  # fmt: skip
    """Each twin pair's oriented difference projected on its own pair's unit axis, fitted on the
    other half of the pair's templates, NaN where unread. With ``attribute``, one label per twin
    pair, the axis is the placebo's, fitted on the twin pairs' averages."""
    diffs = oriented(x, labels)
    tp = np.asarray(pairs)[0::2]
    tt = np.asarray(templates)[0::2]
    out = np.full(len(diffs), np.nan)
    for pair, (h0, h1) in split.items():
        in_pair = tp == pair
        folds = ((h0, h1),) if single else ((h0, h1), (h1, h0))  # D-297: the decoder's single split
        for train_t, test_t in folds:
            tr = in_pair & np.isin(tt, list(train_t))
            te = in_pair & np.isin(tt, list(test_t))
            if not te.any():
                continue
            if attribute is None:
                rows = np.flatnonzero(np.repeat(tr, 2))
                lab = labels[rows]
                if (lab == 1).sum() < 2 or (lab == -1).sum() < 2:
                    continue
                w = fit(x[rows], lab, estimator)
            else:
                avg = 0.5 * (x[0::2][tr] + x[1::2][tr])
                lab = attribute[tr]
                if (lab == 1).sum() < 2 or (lab == -1).sum() < 2:
                    continue
                w = fit(avg, lab, estimator)
            norm = float(np.linalg.norm(w))
            if norm > 0:
                out[te] = diffs[te] @ (w / norm)
    return out


def random_reference(diffs: Array, groups: Sequence[str], keep: npt.NDArray[np.bool_],
                     rng: np.random.Generator, n: int = 200) -> Array:  # fmt: skip
    """The absolute d prime of ``n`` draws of one random unit direction per group, over the twin
    pairs in ``keep``."""
    g = np.asarray(groups)
    out = np.empty(n)
    names = sorted(set(g[keep]))
    for k in range(n):
        z = np.full(len(diffs), np.nan)
        for name in names:
            idx = np.flatnonzero((g == name) & keep)
            r = rng.standard_normal(diffs.shape[1])
            z[idx] = diffs[idx] @ (r / np.linalg.norm(r))
        out[k] = abs(dprime(z))
    return out


def dprime_null(z_cells: Array, signs: Array) -> Array:
    """d prime under each row of ``signs`` for every cell, (cells, permutations), unread twin pairs
    left out."""
    out = np.empty((z_cells.shape[0], signs.shape[0]))
    for c, z in enumerate(z_cells):
        ok = ~np.isnan(z)
        zz = signs[:, ok] * z[ok]
        out[c] = zz.mean(1) / (zz.std(1, ddof=1) + 1e-12)
    return out


def dprime_family(z_cells: Array, signs: Array) -> tuple[Array, Array, npt.NDArray[np.bool_]]:
    """d prime at every cell and its family-wise p, with the cells whose projections have no
    variation left out of the family (D-300). Such a cell, as where a mask leaves both twins the
    same, has no d prime to test: it is recorded as 0 with no p, where before its undefined value
    was scored as the most significant cell. Returns d prime, the family-wise p and which cells
    were in the family."""
    d = np.array([dprime(z) for z in z_cells])
    live = np.isfinite(d)
    p = np.full(len(d), np.nan)
    if live.any():
        _, p[live] = standardised_family_p(d[live], dprime_null(z_cells[live], signs))
    return np.where(live, d, 0.0), p, live


def control_ratio(twin_norms: Array, control_norms: Array, families: Sequence[str],
                  rng: np.random.Generator, n: int = 1000) -> dict[str, Any]:  # fmt: skip
    """The median twin difference over the median control difference, with its 95% interval over
    resampled families, every twin pair of a drawn family kept."""
    fam = np.asarray(families)
    names = sorted(set(fam))
    groups = [np.flatnonzero(fam == f) for f in names]
    draws = np.empty(n)
    for k in range(n):
        idx = np.concatenate([groups[i] for i in rng.integers(len(groups), size=len(groups))])
        draws[k] = np.median(twin_norms[idx]) / np.median(control_norms[idx])
    return {"ratio": float(np.median(twin_norms) / np.median(control_norms)),
            "interval": [float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))],
            "twin_pairs": len(fam)}  # fmt: skip


def random_max_reference(diff_cells: Sequence[Array], groups: Sequence[str],
                         keep: npt.NDArray[np.bool_], rng: np.random.Generator, n: int = 200
                         ) -> tuple[Array, Array]:  # fmt: skip
    """D-297's family-wise reference: for each of ``n`` draws, one random unit direction per group
    and cell, the absolute d prime in every cell over the twin pairs in ``keep``. Returns the draws'
    largest absolute d prime over cells, (n,), and every cell's, (cells, n)."""
    g = np.asarray(groups)
    names = sorted(set(g[keep]))
    per_cell = np.empty((len(diff_cells), n))
    for c, diffs in enumerate(diff_cells):
        z = np.full((n, len(diffs)), np.nan)
        for name in names:
            idx = np.flatnonzero((g == name) & keep)
            r = rng.standard_normal((n, diffs.shape[1]))
            r /= np.linalg.norm(r, axis=1, keepdims=True)
            z[:, idx] = r @ diffs[idx].T
        zz = z[:, keep]
        per_cell[c] = np.abs(zz.mean(1) / (zz.std(1, ddof=1) + 1e-12))
    return per_cell.max(0), per_cell


def clopper_pearson(k: int, n: int) -> list[float]:
    """The 95% interval of a proportion of ``k`` in ``n``."""
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [lo, hi]


def calibration_verdict(false_alarms: int, draws: int) -> dict[str, Any]:
    """D-298: a null fails when the upper end of its false-alarm interval is above 10%, and one
    whose interval lies below 5% passes, labelled conservative."""
    lo, hi = clopper_pearson(false_alarms, draws)
    return {"false_alarms": false_alarms, "draws": draws, "rate": false_alarms / draws,
            "interval": [lo, hi], "passes": hi <= 0.10, "conservative": hi < 0.05}  # fmt: skip


BAND = (0.09, 0.11)  # D-300's amendment to D-298
EXTENDED = 1000


def in_band(verdict: dict[str, Any]) -> bool:
    """Whether a null's upper end falls between 9% and 11%, the band D-300 recalibrates."""
    return bool(BAND[0] <= verdict["interval"][1] <= BAND[1])


def calibrate_banded(
    hit: Callable[[int], bool], draws: int = 400, extended: int = EXTENDED
) -> dict[str, Any]:
    """D-298's rule with D-300's amendment, standing from S3b on: a null whose upper end at
    ``draws`` falls between 9% and 11% is calibrated again at ``extended`` draws, its first draws
    kept and the rest added, and the larger run decides. ``hit(draw)`` says whether that draw of
    random labels raised a family-wise false alarm."""
    hits = sum(bool(hit(d)) for d in range(draws))
    first = calibration_verdict(hits, draws)
    if not in_band(first):
        return {**first, "recalibrated": False}
    hits += sum(bool(hit(d)) for d in range(draws, extended))
    return {**calibration_verdict(hits, extended), "recalibrated": True, "first": first}
