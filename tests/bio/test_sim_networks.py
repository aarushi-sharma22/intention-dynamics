"""The simulation layer's tasks and network (scripts/bio/sim_networks.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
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
