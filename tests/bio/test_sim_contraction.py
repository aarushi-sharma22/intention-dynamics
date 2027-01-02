"""The contraction rate of the ruling numbered D-521, item 2 (scripts/bio/sim_contraction.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_contraction as sc
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff

LAY = [(f"block{k}", 400, 400) for k in range(10)]


def test_a_planted_return_comes_back_at_its_rate() -> None:
    rng = np.random.default_rng(1)
    for c in sc.CHEN_K:
        parts = sc.twin_parts(LAY, c=c, sigma2=0.002, v0=0.04, r2=0.0, bins=34, rng=rng)
        f = sc.fit_rate(parts, resamples=20)
        assert not f["at_end"]
        assert 1 / 1.2 <= f["c_per_s"] / c <= 1.2
        assert abs(f["c_per_step"] - f["c_per_s"] * sn.STEP_S) < 1e-12
        lo, hi = f["c_ci_per_s"]
        assert lo <= f["c_per_s"] <= hi and lo < hi


def test_the_rate_interval_is_the_resamples_own_refit() -> None:
    rng = np.random.default_rng(5)
    parts = sc.twin_parts(LAY, c=2.0, sigma2=0.002, v0=0.04, r2=0.0, bins=34, rng=rng)
    one = sc.fit_rate(parts[:1] * 10, resamples=20)
    lo, hi = one["c_ci_per_s"]
    assert lo == hi == one["c_per_s"]  # every resample of ten copies of a block is that block


def test_a_constant_taken_off_every_bin_leaves_the_rate() -> None:
    rng = np.random.default_rng(2)
    parts = sc.twin_parts(LAY, c=3.38, sigma2=0.002, v0=0.04, r2=0.0, bins=34, rng=rng)
    shifted = [ff.Session(p.animal, p.r2, p.weight, p.total - 0.001 * p.weight, p.raw)
               for p in parts]  # fmt: skip
    a, b = sc.fit_rate(parts, resamples=2), sc.fit_rate(shifted, resamples=2)
    assert abs(a["c_per_s"] / b["c_per_s"] - 1.0) < 0.05


def test_a_spread_that_does_not_change_sits_at_an_end() -> None:
    rng = np.random.default_rng(3)
    parts = sc.twin_parts(LAY, c=1e-6, sigma2=0.0, v0=0.04, r2=0.0, bins=34, rng=rng)
    assert sc.fit_rate(parts, resamples=2)["at_end"]


def test_the_twins_and_the_reading_run_on_an_untrained_monkey_network() -> None:
    net = sn.LeakyRNN(1, 8)
    rng = np.random.default_rng(4)
    tw = sc.twins_net(net, "monkey", 1, n=400, twins=2, rng=rng)
    assert "pass" in tw
    rd = sc.read_net(net, "monkey", 1, n=400, twins=2, rng=rng)
    assert set(rd) >= {"seed", "bins", "together", "45/225", "135/315"}
    assert rd["bins"] == sr.L["monkey"] // sr.BIN
