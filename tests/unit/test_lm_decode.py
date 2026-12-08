"""The smoke test's decoder after the audit (`src/intention/lm/decode.py`, D-295), on simulated
states with known answers: the bands, the Ledoit-Wolf inverse, each estimator's recovery of a
choice that has a different direction in each pair under template shifts that defeat a midpoint,
the within-twin null, the family interval and the effect size."""

from __future__ import annotations

import numpy as np
import pytest
from scipy.optimize import minimize

from intention.lm import decode

PAIRS = [f"pair{k}" for k in range(10)]


def simulate(
    rng: np.random.Generator, size: float, width: int = 64, twins_per_pair: int = 16
) -> tuple[np.ndarray, np.ndarray, list[str], list[int]]:
    """Twin pairs over 10 pairs and 8 templates: a large shift per template shared by both twins,
    and the instructed word's effect along a direction of the pair's own, of the given size."""
    temp_shift = rng.normal(0, 3.0, (8, width))
    pair_dir = rng.normal(0, 1, (len(PAIRS), width))
    pair_dir /= np.linalg.norm(pair_dir, axis=1, keepdims=True)
    x, lab, pairs, temps = [], [], [], []
    for p, name in enumerate(PAIRS):
        for k in range(twins_per_pair):
            t = k % 8
            base = temp_shift[t] + rng.normal(0, 1, width)
            for y in (1, -1):
                x.append(base + 0.5 * y * size * pair_dir[p] + rng.normal(0, 0.3, width))
                lab.append(y)
                pairs.append(name)
                temps.append(t)
    return np.array(x), np.array(lab), pairs, temps


def test_bands_drop_empty_ones_and_open_the_last_only_past_256() -> None:
    short = decode.bands(cue_end=10, gap_end=12, go_end=20, answer=25)
    assert list(short) == ["cue end, 0 to 4", "go, last token", "answer"]
    long = decode.bands(cue_end=10, gap_end=400, go_end=410, answer=415)
    assert "cue end, 256 to filler end" in long and long["cue end, 64 to 256"][-1] == 10 + 255
    edge = decode.bands(cue_end=10, gap_end=10 + 258, go_end=280, answer=285)
    assert "cue end, 256 to filler end" not in edge


def test_the_ledoit_wolf_inverse_matches_the_direct_one() -> None:
    rng = np.random.default_rng(1)
    xc = rng.normal(0, 1, (30, 20)) * np.linspace(0.5, 3, 20)
    xc -= xc.mean(0)
    v = rng.normal(0, 1, 20)
    n, p = xc.shape
    s = xc.T @ xc / n
    mu = np.trace(s) / p
    d2 = ((s - mu * np.eye(p)) ** 2).sum()
    b2 = min(sum(((np.outer(r, r) - s) ** 2).sum() for r in xc) / n**2, d2)
    shrunk = (1 - b2 / d2) * s + (b2 / d2) * mu * np.eye(p)
    assert np.allclose(decode._ledoit_wolf_inverse(xc, v), np.linalg.solve(shrunk, v))


@pytest.mark.parametrize("estimator", decode.ESTIMATORS)
def test_each_estimator_finds_a_pair_specific_choice_under_template_shifts(estimator: str) -> None:
    rng = np.random.default_rng(2)
    x, lab, pairs, temps = simulate(rng, size=2.0)
    split = {p: decode.halves([t for q, t in zip(pairs, temps, strict=True) if q == p], rng)
             for p in PAIRS}  # fmt: skip
    proj, _ = decode.crossfit(
        x, lab, pairs=pairs, templates=temps, split=split, estimator=estimator
    )
    hits = decode.twin_hits(proj, lab)
    assert np.nanmean(hits) > 0.95
    null = simulate(np.random.default_rng(3), size=0.0)
    proj0, _ = decode.crossfit(null[0], null[1], pairs=null[2], templates=null[3], split=split,
                               estimator=estimator)  # fmt: skip
    assert 0.3 < np.nanmean(decode.twin_hits(proj0, null[1])) < 0.7


def test_twin_hits_count_ties_as_half_and_skip_unread_pairs() -> None:
    proj = np.array([2.0, 1.0, 1.0, 1.0, np.nan, 0.0, 0.0, 3.0])
    lab = np.array([1, -1, 1, -1, 1, -1, 1, -1])
    assert np.array_equal(decode.twin_hits(proj, lab), [1.0, 0.5, np.nan, 0.0], equal_nan=True)


def test_the_within_twin_null_is_calibrated_and_the_family_threshold_is_higher() -> None:
    rng = np.random.default_rng(4)
    null = (rng.random((200, 100)) < 0.5).astype(float)
    res = decode.permutation(null, rng, n=1000)
    assert 0.01 < np.mean(res["p"] < 0.05) < 0.1
    assert np.all(res["p_family"] >= res["p"])
    assert np.mean(res["p_family"] < 0.05) <= 0.05
    sig = null.copy()
    sig[0] = (rng.random(100) < 0.85).astype(float)
    res2 = decode.permutation(sig, rng, n=1000)
    assert res2["p_family"][0] < 0.01
    assert res2["family_threshold_95"] > 0.5


def test_the_family_interval_holds_the_estimate() -> None:
    rng = np.random.default_rng(5)
    hits = (rng.random(200) < 0.7).astype(float)
    fams = [PAIRS[k % 10] for k in range(200)]
    lo, hi = decode.family_interval(hits, fams, rng)
    assert lo < hits.mean() < hi and hi - lo < 0.3


def test_the_effect_size_is_the_ratio_of_the_two_differences() -> None:
    a = np.zeros((4, 3))
    out = decode.effect_size(a, a + np.array([3.0, 4.0, 0.0]), a + np.array([0.0, 0.0, 10.0]))
    assert out["ratio_of_medians"] == pytest.approx(0.5) and out["rows"] == 4


def _split(
    pairs: list[str], temps: list[int], rng: np.random.Generator
) -> dict[str, tuple[set[int], set[int]]]:
    return {p: decode.halves([t for q, t in zip(pairs, temps, strict=True) if q == p], rng)
            for p in PAIRS}  # fmt: skip


def test_differences_are_oriented_by_label() -> None:
    x = np.array([[1.0], [3.0], [5.0], [2.0]])
    lab = np.array([-1, 1, 1, -1])
    assert np.array_equal(decode.oriented(x, lab), [[2.0], [3.0]])


def test_the_mean_difference_beats_its_null_only_when_the_word_leaves_a_trace() -> None:
    rng = np.random.default_rng(10)
    signs = decode.flips(160, rng, 1000)
    obs, nulls = [], []
    for size in (0.0, 0.0, 0.0, 1.0):
        x, lab, pairs, _ = simulate(rng, size=size)
        o, n = decode.mean_difference(decode.oriented(x, lab), pairs[0::2], signs)
        obs.append(o)
        nulls.append(n)
    single, family = decode.standardised_family_p(np.array(obs), np.array(nulls))
    assert family[3] < 0.01 and single[3] < 0.01
    assert np.all(single[:3] > 0.01) and np.all(family >= single)


def test_the_axis_beats_random_directions_and_the_placebo_does_not() -> None:
    rng = np.random.default_rng(11)
    x, lab, pairs, temps = simulate(rng, size=1.0)
    split = _split(pairs, temps, rng)
    attr = np.resize([1, -1], len(lab) // 2)  # an irrelevant attribute, balanced
    diffs = decode.oriented(x, lab)
    for est in decode.ESTIMATORS:
        z = decode.unit_projections(
            x, lab, pairs=pairs, templates=temps, split=split, estimator=est
        )
        ref = decode.random_reference(diffs, pairs[0::2], ~np.isnan(z), rng)
        assert abs(decode.dprime(z)) > np.quantile(ref, 0.95)
        zp = decode.unit_projections(x, lab, pairs=pairs, templates=temps, split=split,
                                     estimator=est, attribute=attr)  # fmt: skip
        assert abs(decode.dprime(zp)) <= np.quantile(ref, 0.95)
    null = simulate(np.random.default_rng(12), size=0.0)
    z0 = decode.unit_projections(null[0], null[1], pairs=null[2], templates=null[3], split=split,
                                 estimator="mean")  # fmt: skip
    signs = decode.flips(len(z0), rng, 1000)
    d0 = decode.dprime_null(z0[None, :], signs)[0]
    assert np.mean(d0 >= decode.dprime(z0)) > 0.01


def test_the_control_ratio_and_its_interval() -> None:
    rng = np.random.default_rng(13)
    fams = [PAIRS[k % 10] for k in range(100)]
    out = decode.control_ratio(
        np.full(100, 2.0) + rng.normal(0, 0.1, 100), np.full(100, 8.0), fams, rng
    )
    assert out["ratio"] == pytest.approx(0.25, abs=0.02)
    assert out["interval"][0] < 0.25 < out["interval"][1] and out["twin_pairs"] == 100


def test_the_single_split_reads_one_half_and_the_family_reference_tops_each_cell() -> None:
    rng = np.random.default_rng(14)
    x, lab, pairs, temps = simulate(rng, size=1.0)
    split = _split(pairs, temps, rng)
    z1 = decode.unit_projections(x, lab, pairs=pairs, templates=temps, split=split,
                                 estimator="lda", single=True)  # fmt: skip
    z2 = decode.unit_projections(x, lab, pairs=pairs, templates=temps, split=split, estimator="lda")
    assert 0 < np.isfinite(z1).sum() < np.isfinite(z2).sum()
    diffs = decode.oriented(x, lab)
    top, per = decode.random_max_reference(
        [diffs, diffs * 2], pairs[0::2], np.isfinite(z1), rng, 50
    )
    assert per.shape == (2, 50) and np.allclose(top, per.max(0))
    assert decode.clopper_pearson(5, 100)[1] == pytest.approx(0.1128, abs=1e-3)
    assert decode.clopper_pearson(0, 100)[0] == 0.0


def test_the_logistic_fit_over_the_rows_matches_the_fit_over_every_dimension() -> None:
    """D-297: the logistic axis fitted through the Gram matrix of the training rows is the same
    optimum as the one fitted over every dimension."""
    rng = np.random.default_rng(15)
    x = rng.normal(0, 1, (20, 300)) * rng.uniform(0.1, 20, 300)
    y = np.resize([1, -1], 20)
    x[y == 1, :5] += 3.0
    mu, sd = x.mean(0), x.std(0) + 1e-6
    z, t = (x - mu) / sd, (y + 1) / 2.0

    def primal(wb: np.ndarray) -> tuple[float, np.ndarray]:
        m = z @ wb[:-1] + wb[-1]
        g = 1.0 / (1.0 + np.exp(-m)) - t
        f = float((np.logaddexp(0.0, m) - t * m).sum() + 0.5 * wb[:-1] @ wb[:-1])
        return f, np.concatenate([z.T @ g + wb[:-1], [g.sum()]])

    res = minimize(primal, np.zeros(301), jac=True, method="L-BFGS-B",
                   options={"maxiter": 5000, "gtol": 1e-12, "ftol": 1e-15})  # fmt: skip
    w_primal = res.x[:-1] / sd
    w_dual = decode.fit(x, y, "logistic")
    cos = w_primal @ w_dual / np.linalg.norm(w_primal) / np.linalg.norm(w_dual)
    assert cos > 0.9999
    assert np.linalg.norm(w_dual) == pytest.approx(np.linalg.norm(w_primal), rel=1e-3)


def test_cells_without_variation_are_left_out_of_the_decoders_family() -> None:
    """D-300: a cell where both twins are the same has no d prime. Left in, its undefined value was
    scored as the most significant cell, so every draw raised an alarm. Left out, the other cells'
    family is the one they would have without it."""
    rng = np.random.default_rng(16)
    signs = decode.flips(40, rng, 500)
    live = rng.normal(0, 1, (3, 40))
    z = np.vstack([live, np.zeros((2, 40))])
    d, p, ok = decode.dprime_family(z, signs)
    assert ok.tolist() == [True, True, True, False, False]
    assert np.all(d[3:] == 0.0) and np.all(np.isnan(p[3:]))
    ref = decode.standardised_family_p(
        np.array([decode.dprime(x) for x in live]), decode.dprime_null(live, signs)
    )[1]
    assert np.allclose(p[:3], ref)
    before = decode.standardised_family_p(
        np.array([decode.dprime(x) for x in z]), decode.dprime_null(z, signs)
    )[1]
    assert before[3] < 0.05


def test_the_amended_calibration_rule_passes_conservative_nulls_and_fails_loose_ones() -> None:
    assert decode.calibration_verdict(20, 400)["passes"]
    assert not decode.calibration_verdict(20, 400)["conservative"]
    assert (
        decode.calibration_verdict(4, 400)["passes"]
        and decode.calibration_verdict(4, 400)["conservative"]
    )
    assert not decode.calibration_verdict(40, 400)["passes"]


def test_a_null_near_the_line_is_calibrated_again_and_the_larger_run_decides() -> None:
    """D-300: an upper end between 9% and 11% at 400 draws sends the null to 1,000 draws."""
    near = decode.calibrate_banded(lambda d: d % 40 < 3)  # 30 of 400, upper end near 10.5%
    assert near["recalibrated"] and near["draws"] == 1000 and near["false_alarms"] == 75
    assert not near["first"]["passes"] and near["passes"]
    clear = decode.calibrate_banded(lambda d: d % 100 < 2)  # 8 of 400
    assert not clear["recalibrated"] and clear["draws"] == 400 and clear["passes"]
    assert decode.in_band(decode.calibration_verdict(29, 400))
    assert not decode.in_band(decode.calibration_verdict(24, 400))
