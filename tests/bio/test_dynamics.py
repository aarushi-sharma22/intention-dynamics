"""The planted wait-period dynamics (`intention.bio.dynamics`, D-399 item b): the push and the
removal do what they say, a well-sampled two-well twin is fitted with two stable points, and the
fly's ring readout finds its planted stable points."""

from __future__ import annotations

import numpy as np

from intention.bio import dynamics as dyn
from intention.bio.toy.config import load_config


def test_the_push_moves_the_state_toward_the_other_side_by_its_share_of_the_gap() -> None:
    config = load_config()
    s = dyn.Setting("flat", 40, 10, 0.5, 0.0, sigma=0.0)
    tr = dyn.simulate(config, s, np.random.default_rng(0))
    assert tr.pushed.sum() == 10 and not tr.removed.any()
    k = round((config.trial.sample_s + config.trial.delay_s / 2) / dyn.DT_S)
    moved = tr.z[:, k + 1].astype(float) - tr.before_push
    assert np.allclose(moved[tr.pushed], -np.sign(tr.before_push[tr.pushed]) * 1.0, atol=1e-3)
    assert np.allclose(moved[~tr.pushed], 0.0, atol=1e-3)  # one step of the floor's edge


def test_the_removal_draws_the_state_toward_the_centre_by_its_fraction() -> None:
    config = load_config()
    s = dyn.Setting("one", 40, 10, 0.0, 0.5, sigma=0.0)  # the single well's own pull is linear
    tr = dyn.simulate(config, s, np.random.default_rng(1))
    k0 = round(config.trial.sample_s / dyn.DT_S)
    k1 = round((config.trial.sample_s + dyn.LIGHT_FULL_S) / dyn.DT_S)
    kept = tr.z[:, k1].astype(float) / tr.z[:, k0].astype(float)
    assert tr.removed.sum() == 10
    assert abs(kept[tr.removed].mean() / kept[~tr.removed].mean() - 0.5) < 0.01


def test_a_well_sampled_two_well_twin_is_fitted_with_two_stable_points() -> None:
    config = load_config()
    found = []
    for seed in range(4):
        rec = dyn.fit_twin(config, dyn.Setting("two", 400, 160, 0.5, 0.75), seed)
        assert "failure" not in rec["fit"], rec
        found.append(len(rec["fit"]["stable"]))
    assert found.count(2) >= 3, found


def test_the_fly_readout_finds_the_planted_stable_points() -> None:
    two = [len(dyn.fly_twin(dyn.FlySetting("two", 64, push=0.3), s)["fit"]["stable"])
           for s in range(4)]  # fmt: skip
    one = [len(dyn.fly_twin(dyn.FlySetting("one", 64, push=0.3), s)["fit"]["stable"])
           for s in range(4)]  # fmt: skip
    assert two.count(2) >= 3 and one.count(1) >= 3, (two, one)
