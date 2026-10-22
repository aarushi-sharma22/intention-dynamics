"""The real-data fit's own pieces (#128): the decode's masks for units outside their recording
span, the spike binning, and on the processed Inagaki sessions, the analysis set's counts and
the fit's distance from the score half."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import analysis_set, session
from intention.bio.toy.routes import tuned


def _decode_inputs(seed: int = 0) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    units, trials, bins = 6, 30, 12
    z = rng.uniform(-1.5, 1.5, size=(trials, bins))
    rate = 5 + 20 / (1 + np.exp(-3 * z))[None] * rng.uniform(0.2, 1.0, size=(units, 1, 1))
    counts = rng.poisson(rate * 0.05).astype(np.int32)
    return counts, z, np.arange(20, dtype=np.int64), np.arange(bins, dtype=np.int64)


def test_with_every_unit_recording_the_masked_decode_is_the_toys() -> None:
    counts, z, rows, cols = _decode_inputs()
    present = np.ones(counts.shape[:2], dtype=bool)
    mine = session.tuning_curves(counts, z, rows, cols, present, bin_s=0.05)
    toys = tuned.tuning_curves(counts, z, rows, cols, bin_s=0.05)
    assert np.allclose(mine.grid, toys.grid)
    assert np.allclose(mine.rate, toys.rate)
    assert np.allclose(
        session.log_likelihoods(mine, counts, present, 0.05),
        tuned.log_likelihoods(toys, counts, 0.05),
    )


def test_a_unit_outside_its_span_adds_nothing_to_a_trials_likelihood() -> None:
    counts, z, rows, cols = _decode_inputs(1)
    present = np.ones(counts.shape[:2], dtype=bool)
    present[2, 25:] = False  # unit 2 stops recording after trial 24
    counts[2, 25:] = 0  # and so holds no spike there
    curves = session.tuning_curves(counts, z, rows, cols, present, bin_s=0.05)
    with_mask = session.log_likelihoods(curves, counts, present, 0.05)
    others = np.delete(np.arange(counts.shape[0]), 2)
    without = tuned.Tuning(curves.grid, curves.rate[others], curves.bandwidth, curves.floor_hz)
    expected = tuned.log_likelihoods(without, counts[others], 0.05)
    assert np.allclose(with_mask[25:], expected[25:])
    assert not np.allclose(with_mask[:25], expected[:25])


def test_a_units_curve_uses_only_the_trials_it_records() -> None:
    counts, z, rows, cols = _decode_inputs(2)
    present = np.ones(counts.shape[:2], dtype=bool)
    present[0, :10] = False
    counts[0, :10] = 0
    masked = session.tuning_curves(counts, z, rows, cols, present, bin_s=0.05)
    x = z[10:20][:, cols].ravel()
    y = counts[0, 10:20][:, cols].ravel() / 0.05
    weight = np.exp(-0.5 * ((masked.grid[:, None] - x[None, :]) / masked.bandwidth) ** 2)
    expected = np.maximum(weight @ y / weight.sum(axis=1), masked.floor_hz)
    assert np.allclose(masked.rate[0], expected)


def test_spikes_fall_in_their_base_bins() -> None:
    fake = SimpleNamespace(
        units={"unit_id": np.array(["a", "b"])},
        trials={"trial_id": np.array([1, 2, 3])},
        spike_unit_index=np.array([0, 0, 1, 1, 1]),
        spike_trial_id=np.array([1, 3, 3, 3, 2]),
        spike_time_s=np.array([10.004, 20.019, 20.0, 20.031, 5.0]),
    )
    rows = np.array([0, 2], dtype=np.int64)  # trial 2 is not asked for
    out = analysis_set.base_counts(fake, rows, np.array([10.0, 20.0]), 3, 0.01)  # type: ignore[arg-type]
    assert out.shape == (2, 2, 3)
    assert out[0].tolist() == [[1, 0, 0], [0, 1, 0]]
    assert out[1].tolist() == [[0, 0, 0], [1, 0, 0]]  # 20.031 falls after the third bin


@pytest.mark.slow
@pytest.mark.data("inagaki2019")
def test_the_fit_never_reads_the_score_half() -> None:
    from intention.bio.data.format import read_session  # noqa: PLC0415

    for npz in sorted(Path(REPO_ROOT / "data" / "processed" / "inagaki2019").glob("*.npz")):
        s = read_session(npz)
        a = analysis_set.build(s)
        assert a.trials == sum(a.removed.values()) + sum(a.count(r) for r in analysis_set.ROLES)
        if a.count("fit half") == 0 or a.count("score half") == 0:
            continue
        fit = session.fit(s, a, lifetime=False)
        assert not set(fit.trial_rows.tolist()) & set(a.rows["score half"].tolist())
        assert set(fit.store.train.tolist()) <= set(np.flatnonzero(fit.correct).tolist())
        break


def test_pure_blur_gives_the_blur_slope() -> None:
    """Positions that are reading error alone, fresh in each bin, give a fitted pull to the
    centre equal to R / (Var(z) dt), so their ratio is 1."""
    from intention.bio.fit import blur  # noqa: PLC0415

    rng = np.random.default_rng(3)
    reading, dt = 0.4, 0.05
    z = rng.normal(0.0, np.sqrt(reading), size=(4000, 13))
    now, step = z[:, :-1].ravel(), np.diff(z, axis=1).ravel()
    k_fitted = -float(np.sum(now * step) / np.sum(now**2)) / dt
    assert np.isclose(k_fitted / blur.blur_slope(reading, now, dt), 1.0, rtol=0.03)


def test_the_margin_rule_reads_the_interval_above_zero() -> None:
    from intention.bio.fit import scoring  # noqa: PLC0415

    def session_terms(store: float, single: float, cue: float, edf: float) -> dict[str, float]:
        return {"store": store, "single_well": single, "cue_driven": cue, "edf": edf}

    better = [session_terms(-100.0, -120.0, -130.0, 4.0) for _ in range(10)]
    out = scoring.margins(better)
    assert out["single_well"]["margin"] == pytest.approx(160.0)  # (20 - 4) per session
    assert out["best_rival"] == "single_well" and out["verdict"] == "pass"
    worse = [session_terms(-100.0, -99.0, -130.0, 4.0) for _ in range(10)]
    out = scoring.margins(worse)
    assert out["verdict"] == "fail" and out["interval_side"] == "below zero"


@pytest.mark.slow
@pytest.mark.data("inagaki2019")
def test_the_score_half_is_decoded_with_the_fits_own_instrument() -> None:
    """Decoding the fit half through the scoring path reproduces the fit's own positions, so
    the score half is read exactly as the fit's trials were. No score-half trial is read."""
    from dataclasses import replace  # noqa: PLC0415

    from intention.bio.data.format import read_session  # noqa: PLC0415
    from intention.bio.fit import scoring  # noqa: PLC0415

    npz = Path(REPO_ROOT / "data" / "processed" / "inagaki2019" / "HI129_040517.npz")
    s = read_session(npz)
    a = analysis_set.build(s)
    fit = session.fit(s, a, lifetime=False)
    stand_in = replace(a, rows={**a.rows, "score half": a.rows["fit half"]})
    half = scoring.decode(s, stand_in, fit)
    mine = np.flatnonzero(fit.silenced)
    assert fit.filtered is not None
    assert np.allclose(half.ml, fit.ml[mine])
    assert np.allclose(half.filtered, fit.filtered[mine])
    assert np.allclose(half.off, fit.off)
    scores = scoring.path(fit, half)
    assert scores["pairs"] > 0 and all(np.isfinite(scores[m]) for m in scoring.MODELS)
    made_up = {
        int(i): ("correct", "right" if k % 2 else "left") for k, i in enumerate(half.trial_ids)
    }
    found = scoring.switching(fit, half, made_up, seed=1)
    assert found["trials"] == half.rows.size
    assert sum(map(sum, found["store"]["confusion"])) == half.rows.size


def test_reading_error_alone_leaves_no_pull_after_the_blur_subtraction() -> None:
    from intention.bio.fit import reading  # noqa: PLC0415

    rng = np.random.default_rng(5)
    r, dt = 0.5, 0.05
    still = rng.normal(0.0, 0.8, size=(3000, 1)) + rng.normal(0.0, np.sqrt(r), size=(3000, 12))
    now, step = still[:, :-1].ravel(), np.diff(still, axis=1).ravel()
    _, k, k_blur = reading.blur_subtracted(now, step, r, dt)
    assert abs(k - k_blur) < 0.05 * k_blur  # a still ball read with error R has no pull left
