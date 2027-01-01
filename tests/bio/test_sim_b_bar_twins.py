"""The twin check on the bar of the ruling numbered D-520 (scripts/bio/sim_b_bar_twins.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_b_bar as bb
import sim_b_bar_twins as bt
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff


def test_the_judge_gives_the_bar_s_own_fit_and_misfit() -> None:
    table = sr.table_for(17, coarse=True)
    lay = [ff.Layout(f"block{k}", 300, 300, 0.001) for k in range(6)]
    parts = ff.twin_sessions(lay, ff.Plant(3.0, 0.5, 0.2), 17, sr.BIN_S, np.random.default_rng(1))
    got, ref = bt.judge(table, parts), bb.judge(table, parts)
    assert abs(got["k"] - ref["k"]) < 1e-12 and abs(got["s"] - ref["s"]) < 1e-12
    assert abs(got["rms"] - ref["misfit_rms"]) < 1e-9
    assert abs(got["largest_bin"] - ref["misfit_largest_bin"]) < 1e-9
    assert np.isfinite(got["rms"])
    assert got["inside_grid"] == ref["inside_grid"]


def test_a_finer_chain_meets_the_simulation_where_the_usual_one_runs_high() -> None:
    rng = np.random.default_rng(2)
    sim = bt.simulated_var(6.1, 0.07, 0.04, 17, rng)
    coarse, fine = bt.chain_var(6.1, 0.07, 0.04, 17, 201), bt.chain_var(6.1, 0.07, 0.04, 17, 1601)
    assert coarse[10] / sim[10] > 1.5
    assert abs(fine[10] / sim[10] - 1.0) < 0.15


def test_the_check_runs_on_an_untrained_mouse_network() -> None:
    rec = bt.check_net(sn.LeakyRNN(1, 8), "mouse", 1, sr.table_for(17, coarse=True),
                       np.random.default_rng(3), twins=2, n=400)  # fmt: skip
    if "reading" in rec:
        return
    assert set(rec["planted"]) == {"1.47", "3.38", "6.1"}
    assert set(rec["twin_bar"]) == {"rms", "largest_bin"}
    assert "recovered" in rec["planted"]["3.38"]
    assert set(rec["chain_check"]) >= {"1.47", "bins_shown"}
