"""The simulation layer's readings of record (scripts/bio/sim_summary.py)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_networks as sn
import sim_readings as sr
import sim_summary as ss
import sim_twins as st

READ = {"n": 400, "deals": 5, "flat": 3, "recover": 3, "resamples": 10, "coarse": True,
        "n_fit": 128}  # fmt: skip
TWIN = {"n": 400, "twins": 10, "flat": 3, "planted": 3, "coarse": True, "n_fit": 128,
        "lean_twins": 2, "deals": 5}  # fmt: skip


def test_the_interval_needs_three_networks() -> None:
    assert ss.interval([0.1, 0.2])["interval"] is None
    got = ss.interval([0.1, 0.2, 0.3, float("nan"), 0.4])
    assert got["networks"] == 4 and got["interval"][0] < 0.25 < got["interval"][1]


def test_the_push_call_reads_the_interval_over_networks() -> None:
    def reads(shares: list[float]) -> list[dict[str, object]]:
        return [{"push": {"passing": 3, "d": {"share_left": s, "call": "x"},
                          "conditions": [{"f_size": 0.1}] * 3}} for s in shares]  # fmt: skip

    assert ss.push_record(reads([0.1, 0.12, 0.09, 0.11, 0.1]))["call"] == "returned"
    assert ss.push_record(reads([0.9, 0.95, 0.92, 0.91, 0.93]))["call"] == "carried"
    assert ss.push_record(reads([0.1, 0.9, 0.5, 0.2, 0.8]))["call"] == "cannot tell"


def test_a_summary_over_five_small_reads_of_one_network(tmp_path: Path) -> None:
    got = sn.train("mouse", 1, ckpt=tmp_path / "m.pt", units=16, max_steps=500, check_every=250,
                   test_trials=128, power=lambda: True)  # fmt: skip
    net = got["net"]
    assert isinstance(net, sn.LeakyRNN)
    reads = [sr.read_all(net, "mouse", s, **READ) for s in ss.SEEDS]
    twins = [st.power_all(net, "mouse", s, **TWIN) for s in ss.SEEDS]
    rec = ss.summary("mouse", reads, twins)
    assert set(rec["status"]) == {"line", "b", "push", "choice", "removal"}
    assert rec["line"]["passes"] and rec["line"]["by_network"] == [True] * 5
    assert "together" in rec["b"] and "together" in rec["b_2L"]
    assert rec["push"].get("call") in ("returned", "carried", "cannot tell", None)
    assert rec["removal"]["1.0 random"]["mean"] > 0.3
    assert set(rec["flip_description"]) == {"start", "middle", "end"}


def test_b_held_runs_nothing_of_b_and_the_record_says_held() -> None:
    net = sn.LeakyRNN(1, 8)
    reads = [sr.read_all(net, "monkey", s, hold_b=True, **READ) for s in ss.SEEDS]
    twins = [st.power_all(net, "monkey", s, hold_b=True, **TWIN) for s in ss.SEEDS]
    assert reads[0]["b"] == reads[0]["b_2L"] == twins[0]["b"] == {"held": sr.HELD_B}
    rec = ss.summary("monkey", reads, twins)
    assert rec["status"]["b"] == "held" and rec["b"] == rec["b_2L"] == {"held": sr.HELD_B}
    assert rec["status"]["line"] in ("test", "description, under 40% power")
