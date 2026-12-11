"""Tests of the dark holding prediction's code (D-371, D-372)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import fly_dark_holding as dh
import fly_dark_holding_twins as tw
import fly_prediction as fp


def ou(k: float, sigma: float, n: int, dt: float, rng: np.random.Generator) -> np.ndarray:
    keep = math.exp(-k * dt)
    sd = sigma * math.sqrt((1 - keep**2) / (2 * k)) if k > 0 else sigma * math.sqrt(dt)
    z = np.zeros(n)
    for j in range(1, n):
        z[j] = z[j - 1] * keep + sd * rng.standard_normal()
    return z


def test_block_variance_matches_the_simulated_engine() -> None:
    rng = np.random.default_rng(1)
    k, sigma, r, dt = 0.229, 12.0, 2.0, 0.126
    lag = 79
    ys = []
    for _ in range(400):
        z = ou(k, sigma, 708, dt, rng) + math.sqrt(r) * rng.standard_normal(708)
        y, t0 = dh.blocks(z, lag)
        ys.append(y[t0 >= 80])  # late pairs, where the start term has saturated
    v = float(np.mean(np.concatenate(ys) ** 2))
    pred = float(dh.block_var(k, sigma, r, lag * dt, np.array([50.0]))[0])
    assert abs(v - pred) / pred < 0.08


def test_pairs_skip_unreadable_ends_and_blocks_do_not_overlap(monkeypatch) -> None:
    r = np.arange(100, dtype=float)
    r[16] = np.nan
    y, t0 = dh.blocks(r, 16)
    assert y.size == 82 and 0.0 not in t0 and 16.0 not in t0  # every pair but the two at 16
    assert np.allclose(y, 16.0)
    monkeypatch.setattr(dh, "PAIRS", "blocks")
    y, t0 = dh.blocks(r, 16)
    assert list(t0) == [32.0, 48.0, 64.0, 80.0]  # the first two blocks touch the nan at 16


def test_flight_rule_needs_both_ends_and_half_the_interior_flying() -> None:
    r = np.arange(60, dtype=float)
    ok = np.ones(60, dtype=bool)
    ok[25:28] = False  # a 3-volume rest
    _, t0 = dh.blocks(r, 10, ok)
    assert 15.0 not in t0 and 25.0 not in t0  # an end at rest
    assert 20.0 in t0 and 19.0 in t0  # 6 of 9 interior volumes flying
    ok[25:30] = False  # a 5-volume rest
    _, t0 = dh.blocks(r, 10, ok)
    assert 20.0 not in t0 and 21.0 not in t0  # 4 of 9 interior volumes flying
    assert 14.0 in t0 and 30.0 in t0
    _, t_all = dh.blocks(r, 10, np.ones(60, dtype=bool))
    assert t_all.size == 50


def test_raw_floor_drops_dim_volumes_pinned_by_a_static_spike(monkeypatch) -> None:
    rng = np.random.default_rng(7)
    n = 400
    truth = np.cumsum(rng.standard_normal(n) * 8.0)  # a wandering bump
    height = np.where(np.arange(n) % 2 == 0, 2.0, 0.1)  # bright and dim volumes alternate
    img = height[:, None] * np.exp(tw.KAPPA * (np.cos(np.deg2rad(tw.ANG - truth[:, None])) - 1))
    img[:, 3] += 0.6  # a static spike at one wedge
    img = img + 0.02 * rng.standard_normal(img.shape)
    ph, _, _ = dh.phase_of(img, "test")
    dim = np.arange(n) % 2 == 1
    assert np.mean(np.isnan(ph[dim])) > 0.9 and np.mean(np.isnan(ph[~dim])) < 0.1
    monkeypatch.setattr(dh, "RAW_FLOOR_SHARE", 0.0)
    ph0, _, _ = dh.phase_of(img, "test")
    pinned = np.abs(fp.wrap(ph0[dim] - tw.ANG[3]))
    assert np.nanmean(np.isfinite(ph0[dim])) > 0.3 and np.nanmedian(pinned) < 30.0


def test_a_lag_longer_than_every_trial_is_not_read() -> None:
    rng = np.random.default_rng(9)
    darks = []
    for _ in range(10):
        z = ou(0.229, 12.0, 119, 0.126, rng)  # the positive control's 15 s trials
        darks.append(
            {
                "phase": z + rng.standard_normal(119),
                "head": np.zeros(119),
                "dt": 0.126,
                "flying": np.ones(119, dtype=bool),
            }
        )
    sc = dh.score_fly(darks, 0.126)
    assert sc["lags"]["20"]["not_read"] and sc["lags"]["30"]["not_read"]
    assert sc["lags"]["10"]["blocks"] > 20 and sc["scored"] and "D" in sc


def test_engine_form_fit_recovers_sigma_and_r_under_the_engine() -> None:
    rng = np.random.default_rng(13)
    sigma, r, dt, k = 12.0, 30.0, 0.126, 0.229
    reads = [
        ou(k, sigma, 3000, dt, rng) + math.sqrt(r) * rng.standard_normal(3000) for _ in range(8)
    ]
    eng = dh.engine_form_fit(reads, [dt] * 8, k)
    assert abs(eng["sigma"] - sigma) / sigma < 0.12
    assert abs(eng["R"] - r) < 15.0
    line = dh.line_fit(reads, [dt] * 8)
    assert line["sigma"] < 0.8 * sigma  # the line under-reads sigma under the engine (T32)


def test_line_fit_recovers_sigma_and_r_from_a_white_random_walk() -> None:
    rng = np.random.default_rng(11)
    sigma, r, dt = 12.0, 30.0, 0.126
    reads = [
        fp.wrap(
            np.cumsum(rng.standard_normal(2000) * sigma * math.sqrt(dt))
            + math.sqrt(r) * rng.standard_normal(2000)
        )
        for _ in range(8)
    ]
    line = dh.line_fit([np.asarray(x) for x in reads], [dt] * 8)
    assert abs(line["sigma"] - sigma) / sigma < 0.1
    assert abs(line["R"] - r) < 15.0
    assert math.isclose(line["lags_s"][0], 1.008) and len(line["lags_s"]) == 9


def test_wrapped_density_integrates_to_one() -> None:
    x = np.linspace(-180, 180, 7201)
    for v in (50.0, 2000.0, 20000.0):
        dens = np.exp(dh.wrapped_log_density(x, np.full(x.size, v)))
        assert abs(np.trapezoid(dens, x) - 1.0) < 1e-3


def test_sign_flip_sampled_agrees_with_exact_on_a_small_set() -> None:
    d = [0.3, 0.1, -0.05, 0.2, 0.15, 0.02, 0.4, -0.1, 0.05, 0.12]
    exact = fp.sign_flip_p(d)
    assert abs(dh.sampled_sign_flip_p(d) - exact) < 0.01


def test_test_not_run_under_six_flies_and_hits_on_a_clear_set() -> None:
    per = {i: {"scored": True, "D": 0.1} for i in range(5)}
    assert dh.test(per)["run"] is False
    per = {i: {"scored": True, "D": 0.1 + 0.01 * i} for i in range(11)}
    t = dh.test(per)
    assert t["hit"] and t["p"] <= 1 / 2048 + 1e-9


def test_shuffle_keeps_sizes_and_the_block_shuffle_keeps_runs() -> None:
    rng = np.random.default_rng(2)
    ph = np.cumsum(rng.normal(0, 4, 300))
    ph[40:50] = np.nan
    d = [{"phase": ph, "head": np.zeros(300), "dt": 0.126}]
    s1 = dh.shuffled_in_time(d, rng)[0]
    assert np.isnan(s1["phase"]).sum() == 10 and s1["dt"] == 0.126
    idx = np.flatnonzero(np.isfinite(ph))
    a = np.sort(np.round(np.abs(np.diff(ph[idx])), 6))
    b = np.sort(np.round(np.abs(np.asarray(dh.wrap_steps(s1["phase"][idx]))), 6))
    assert np.allclose(a, b)
    s8 = dh.shuffled_in_time(d, rng, 8)[0]
    assert np.isnan(s8["phase"]).sum() == 10


def test_twin_engine_arm_scores_the_engine_above_free_drift_at_the_ve_instrument() -> None:
    rng = np.random.default_rng(3)
    src = tw.source_flies("ve")
    hits = sum(
        1 for _ in range(12) if tw.dataset(tw.ARMS["power_k229_ve"], src, rng)["test"]["hit"]
    )
    nulls = sum(1 for _ in range(12) if tw.dataset(tw.ARMS["null_ve"], src, rng)["test"]["hit"])
    assert hits >= 6 and nulls <= 1


def test_every_arm_builds_one_dataset() -> None:
    rng = np.random.default_rng(4)
    srcs = {"power": tw.source_flies("power"), "ve": tw.source_flies("ve")}
    for name, arm in tw.ARMS.items():
        r = tw.dataset(arm, srcs[arm.get("source", "power")], rng)
        assert "test" in r, name


def test_layout_has_the_odd_session_and_19_trials() -> None:
    assert sum(len(f) for f in tw.LAYOUT) == 19
    assert any(t == tw.ODD for f in tw.LAYOUT for t in f)
