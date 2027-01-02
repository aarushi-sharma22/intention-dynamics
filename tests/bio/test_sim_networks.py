"""The simulation layer's tasks and network (scripts/bio/sim_networks.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_networks as sn


def test_the_mouse_trial_has_its_sample_wait_go_and_graced_response() -> None:
    b = sn.make_batch("mouse", np.random.default_rng(0), 3, waits=np.array([34, 50, 68]),
                      strength=np.ones(3), angle_deg=np.array([0.0, 180.0, 0.0]))  # fmt: skip
    assert list(b.go) == [sn.FIX + sn.SAMPLE + w for w in (34, 50, 68)]
    g = int(b.go[1])
    assert b.y[g - 1, 1, 0] == 1 and b.y[g, 1, 0] == 0
    assert float(b.y[g + 5, 1, 2]) == -1.0
    assert float(b.w[g + 1, 1, 1]) == 0 and float(b.w[g + sn.GRACE, 1, 1]) == 5
    assert float(b.w[g + sn.RESPONSE, 1, 1]) == 0
    assert float(b.w[5, 1, 0]) == 2


def test_the_monkey_trial_uses_the_four_targets_and_two_waits() -> None:
    b = sn.make_batch("monkey", np.random.default_rng(1), 200)
    assert set(np.rad2deg(b.angle).round().tolist()) <= {45.0, 135.0, 225.0, 315.0}
    assert set((b.go - sn.FIX - sn.TARGET).tolist()) == {50, 62}


def test_a_perfect_response_is_correct_and_a_wrong_one_is_not() -> None:
    b = sn.make_batch("monkey", np.random.default_rng(2), 8)
    z = b.y.clone()
    assert sn.correct("monkey", z, b).all()
    z[:, :, 1:] = -z[:, :, 1:]
    assert not sn.correct("monkey", z, b).any()


def test_silencing_every_unit_holds_the_state_at_zero() -> None:
    net = sn.LeakyRNN(3)
    b = sn.make_batch("monkey", np.random.default_rng(3), 2)
    noise = torch.zeros((*b.u.shape[:2], sn.N_UNITS))
    silence = torch.zeros_like(noise)
    _, h = net(b.u, noise, silence=silence)
    assert float(h.detach().abs().max()) == 0.0
    assert math.isclose(sn.GAMMA, 0.2)


def _tiny(tmp: Path, **kw: object) -> dict[str, object]:
    args: dict[str, object] = {"ckpt": tmp / "ck.pt", "units": 8, "max_steps": 20,
                               "check_every": 5, "test_trials": 16,
                               "power": lambda: True}  # fmt: skip
    args.update(kw)
    return sn.train("monkey", 1, **args)  # type: ignore[arg-type]


def test_a_resumed_network_matches_one_trained_without_a_break(tmp_path: Path) -> None:
    whole = _tiny(tmp_path / "a")
    assert whole["status"] == "cap" and whole["steps"] == 20
    first = _tiny(tmp_path / "b", block_s=0.0)
    assert first["status"] == "block" and first["step"] == 5
    for _ in range(3):
        last = _tiny(tmp_path / "b", block_s=0.0)
    again = _tiny(tmp_path / "b", block_s=0.0)
    assert last["status"] == "cap" and again["status"] == "cap"
    a = whole["net"].state_dict()  # type: ignore[attr-defined]
    b = last["net"].state_dict()  # type: ignore[attr-defined]
    assert all(torch.equal(a[k], b[k]) for k in a)
    assert [h["share"] for h in whole["history"]] == [h["share"] for h in last["history"]]  # type: ignore[attr-defined]


def test_training_stops_when_the_bar_is_met_at_two_checks_in_a_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sn, "TRAINED_SHARE", 0.0)
    rec = _tiny(tmp_path)
    assert rec["status"] == "trained" and rec["steps"] == 10


def test_training_waits_while_the_mac_is_on_battery(tmp_path: Path) -> None:
    rec = _tiny(tmp_path, power=lambda: False)
    assert rec["status"] == "battery" and rec["step"] == 0
    assert not (tmp_path / "ck.pt").exists()


def test_the_battery_mode_runs_above_the_floor_and_pauses_below_it() -> None:
    assert sn.charge_ok("Now drawing from 'AC Power'\n -InternalBattery-0 5%; charging")
    assert sn.charge_ok("Now drawing from 'Battery Power'\n -InternalBattery-0 47%; discharging")
    assert not sn.charge_ok(
        "Now drawing from 'Battery Power'\n -InternalBattery-0 19%; discharging"
    )
