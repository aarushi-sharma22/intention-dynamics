"""The simulation layer's twins (scripts/bio/sim_twins.py), on networks of a few units."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_networks as sn
import sim_readings as sr
import sim_twins as st

SMALL = {"n": 400, "twins": 20, "flat": 3, "planted": 3, "coarse": True, "n_fit": 128,
         "lean_twins": 3, "deals": 5}  # fmt: skip


def test_the_design_draws_the_angles_the_runs_draw() -> None:
    net = sn.LeakyRNN(2, 8)
    for task, kw in (("mouse", {"strength": 0.1}), ("monkey", {"wait": sr.L["monkey"]})):
        got = np.concatenate([r.b.angle for r in sr.runs(net, task, 1, 14, 700, **kw)])
        assert np.array_equal(st.design(task, 1, 14, 700, **kw), got)


def test_the_push_twins_call_a_stay_carried_and_a_fast_return_returned() -> None:
    fitted = sr.Fitted("mouse", [], [], [], [])
    rec = st.push_twins(fitted, 1, 4096, np.random.default_rng(0), 20)
    assert rec["stay"]["called_right"] >= 0.9
    assert rec["return at 6.1"]["called_right"] >= 0.9
    assert rec["stay"]["called_wrong"] == 0.0


def test_the_twins_run_on_a_small_trained_mouse_network(tmp_path: Path) -> None:
    got = sn.train("mouse", 1, ckpt=tmp_path / "m.pt", units=16, max_steps=500, check_every=250,
                   test_trials=128, power=lambda: True)  # fmt: skip
    net = got["net"]
    assert isinstance(net, sn.LeakyRNN)
    rec = st.power_all(net, "mouse", 1, **SMALL)
    line = rec["line"]["lines"][0]
    assert line["power"] == 1.0 and line["false_pass"] == 0.0
    assert set(rec["b"]["together"]["planted"]) == {"1.47", "3.38", "6.1"}
    assert set(rec["push"]) >= {"stay", "return at 1.47"}
    assert rec["choice"]["strengths"]
    assert rec["removal"]["0.05"] > rec["removal"]["0.0"]


def test_the_twins_run_on_an_untrained_monkey_network() -> None:
    rec = st.power_all(sn.LeakyRNN(1, 8), "monkey", 1, **SMALL)
    assert len(rec["line"]["lines"]) == 2
    assert set(rec["b"]) >= {"together", "45/225", "135/315"}
    assert set(rec["choice"]) == {"0.0", "0.1", "0.3"}
    assert set(rec["removal"]) == {"0.0", "5.0"}
