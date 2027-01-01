"""The matched twins of the Li 2016 test (D-510): the twin undisturbed reads match a session's real
mean and variance, the mouse interval, a calibration that never touches a silenced trial, and one
twin set end to end. No data file is read."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"
TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))


def load(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mt = load("li_matched", SCRIPTS / "li2016_recovery_twins_matched.py")
fakes = load("li_read_tests", TESTS / "test_li2016_recovery_read.py")
K, S, V0 = 3.375, 1.1155, 0.2


def test_matched_reads_carry_the_real_mean_and_variance() -> None:
    rng = np.random.default_rng(1)
    state = np.stack(list(mt.tw.paths((20000, 0), K, S, V0, rng)), axis=1)
    last = state[:, -mt.LAST :].mean(axis=1)
    mu, var_x = float(last.mean()), float(last.var(ddof=1))
    for target_mean, target_var in ((0.46, 0.9), (-0.2, 0.5), (0.8, 0.05)):
        (row,) = mt.matched([{"mean": target_mean, "variance": target_var}], mu, var_x)
        got = mt.reads(last, np.full(last.size, row["gain"]), np.full(last.size, row["noise_sd"]),
                       rng)  # fmt: skip
        assert got.mean() == pytest.approx(target_mean, abs=0.02)
        if not row["floored"]:
            assert got.var(ddof=1) == pytest.approx(target_var, rel=0.05)
    (row,) = mt.matched([{"mean": 1.0, "variance": 0.0}], mu, var_x)
    assert row["floored"] and row["noise_sd"] == 0.0


def test_the_mouse_interval_pools_sessions_within_a_mouse() -> None:
    sums = np.array([6.0, 2.0, 3.0, 5.0])
    den = np.array([10.0, 10.0, 10.0, 10.0])
    mouse_of = np.array([0, 0, 1, 1])
    lo, hi = mt.mouse_interval(sums, den, mouse_of, 12.706)
    # both mice at 0.4, so no spread and a zero-width interval
    assert lo == pytest.approx(0.4) and hi == pytest.approx(0.4)
    lo, hi = mt.mouse_interval(np.array([6.0, 2.0, 3.0, 1.0]), den, mouse_of, 12.706)
    each = np.array([0.4, 0.2])
    half = 12.706 * each.std(ddof=1) / math.sqrt(2)
    assert (lo, hi) == pytest.approx((0.3 - half, 0.3 + half))


def test_calibration_reads_undisturbed_trials_only(monkeypatch: pytest.MonkeyPatch) -> None:
    def closed(*_: Any, **__: Any) -> None:
        raise AssertionError("a silenced trial was read")

    monkeypatch.setattr(mt.rd, "lit_part", closed)
    session, _ = fakes.fake_session("m1", 0)
    got = mt.calibrate_one(session)
    part = mt.rd.still_part(session)
    per_trial = part["still"][:, -mt.LAST :].mean(axis=1)
    assert got["still"] == per_trial.size == part["undisturbed"]
    assert got["mean"] == pytest.approx(per_trial.mean())
    assert got["variance"] == pytest.approx(per_trial.var(ddof=1))
    assert got["mean"] > 0.5


def test_one_set_gives_an_interval_for_every_arm_and_spread() -> None:
    rows = [{"mouse": m, "still": 40, "lit": 12, "gain": g, "noise_sd": 0.3}
            for m, g in (("a", 0.5), ("a", 0.4), ("b", 0.6), ("c", -0.1), ("c", 0.5))]  # fmt: skip
    got = mt.one_set(
        rows, K, S, V0, rng=np.random.default_rng(2), mouse_rng=np.random.default_rng(3)
    )
    assert set(got) == set(mt.tw.ARMS)
    for arm in got.values():
        assert set(arm) == set(mt.SPREADS)
        for lo, hi in arm.values():
            assert lo <= hi
