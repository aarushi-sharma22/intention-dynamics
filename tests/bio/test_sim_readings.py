"""The simulation layer's readings (scripts/bio/sim_readings.py), on networks of a few units, as
D-517 asks before any trained network is read."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_networks as sn
import sim_readings as sr

SMALL = {"n": 400, "deals": 5, "flat": 3, "recover": 3, "resamples": 10, "coarse": True,
         "n_fit": 128}  # fmt: skip


def test_sides_and_blocks() -> None:
    ang = np.deg2rad(np.array([45.0, 225.0, 135.0, 315.0]))
    s = sr.sides("monkey", ang)
    assert s[0].tolist() == [1.0, -1.0, 0.0, 0.0] and s[1].tolist() == [0.0, 0.0, 1.0, -1.0]
    blocks = sr.block_of(4096)
    assert set(np.bincount(blocks).tolist()) == {409, 410}


def test_a_chunk_is_the_same_trials_and_noise_each_time() -> None:
    net = sn.LeakyRNN(2, 8)
    a = sr.run_chunk(net, "mouse", 1, 11, c=0, m=16)
    b = sr.run_chunk(net, "mouse", 1, 11, c=0, m=16)
    c = sr.run_chunk(net, "mouse", 1, 11, c=1, m=16)
    assert np.array_equal(a.h, b.h) and not np.array_equal(a.h, c.h)


def test_silencing_zeroes_the_chosen_units_over_the_wait_only() -> None:
    net = sn.LeakyRNN(2, 8)
    units = np.array([1, 4])
    r = sr.run_chunk(net, "mouse", 1, 15, c=0, m=8, silence=sr.silence_fn("mouse", units, 8))
    start = sr.wait_start("mouse")
    for i, g in enumerate(r.b.go):
        assert np.all(r.h[start:g, i][:, units] == 0)
        assert np.all(r.h[start - 1, i][units] != 0)


def test_the_lean_reads_a_planted_link_and_not_its_absence() -> None:
    rng = np.random.default_rng(0)
    n = 4000
    cells = rng.integers(0, 4, size=n)
    blocks = sr.block_of(n)
    x = rng.standard_normal(n) + cells
    y_link = 0.3 * x + rng.standard_normal(n) + cells
    y_none = rng.standard_normal(n) + cells
    hit = sr.lean(x, y_link, cells, blocks, rng=np.random.default_rng(1), deals=50)
    miss = sr.lean(x, y_none, cells, blocks, rng=np.random.default_rng(2), deals=50)
    assert hit["passes"] and not miss["passes"]


def _trained(task: str, tmp: Path, steps: int) -> sn.LeakyRNN:
    got = sn.train(task, 1, ckpt=tmp / f"{task}.pt", units=16, max_steps=steps, check_every=250,
                   test_trials=128, power=lambda: True)  # fmt: skip
    net = got["net"]
    assert isinstance(net, sn.LeakyRNN)
    return net


def test_every_reading_runs_on_a_small_trained_mouse_network(tmp_path: Path) -> None:
    net = _trained("mouse", tmp_path, 500)
    rec = sr.read_all(net, "mouse", 1, **SMALL)
    assert rec["a_line"]["passes"]
    assert {"k", "flat_line", "readable"} <= set(rec["b"]["together"])
    assert rec["push"]["passing"] == 3 and rec["push"]["d"]["call"] in (
        "returned",
        "carried",
        "cannot tell",
    )
    assert set(rec["flip_description"]) >= {"start", "middle", "end"}
    assert rec["choice"]["strengths"]
    assert set(rec["removal"]) >= {"0.25", "0.5", "1.0"}
    assert rec["removal"]["1.0"]["random"]["cost"] > 0.3
    assert len(rec["ceiling"]["waits_steps"]) == 5


def test_a_push_moves_the_state_away_from_its_own_side(tmp_path: Path) -> None:
    net = _trained("mouse", tmp_path, 500)
    fitted = sr.fit_lines(net, "mouse", 1, 400)
    at = sr.pulse_start("mouse") + sr.PUSH_STEPS
    base = [
        sr.own_positions("mouse", fitted, r)[0][at]
        for r in sr.runs(net, "mouse", 1, sr.KEYS["push_fit"], 128, wait=sr.L["mouse"])
    ]
    small = sr.displacement("mouse", fitted, net, 1, amp=0.5, n=128, base=base)
    large = sr.displacement("mouse", fitted, net, 1, amp=2.0, n=128, base=base)
    assert 0 < small < large


def test_every_reading_runs_on_an_untrained_monkey_network() -> None:
    torch.manual_seed(0)
    rec = sr.read_all(sn.LeakyRNN(1, 8), "monkey", 1, **SMALL)
    assert len(rec["a_line"]["lines"]) == 2
    assert set(rec["b"]) >= {"together", "45/225", "135/315"}
    assert "slope" in rec["choice"]
    assert len(rec["ceiling"]["waits_steps"]) == 4
