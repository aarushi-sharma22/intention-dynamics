"""Tests of the Finkelstein toy twins' depth scale and loader (D-173, #202)."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np

from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.realism import flat_wells


def test_the_scale_holds_through_the_sample_and_runs_linearly_over_the_delay() -> None:
    land = fk.wells("deepening")
    s0, s1 = fk.DEPTHS["deepening"]
    assert land.scale(0.0) == s0 and land.scale(fk.SAMPLE_S) == s0
    assert abs(land.scale(fk.SAMPLE_S + fk.DELAY_S / 2) - (s0 + s1) / 2) < 1e-12
    assert land.scale(fk.SAMPLE_S + fk.DELAY_S) == s1 and land.scale(9.0) == s1
    z = np.linspace(-1.4, 1.4, 29)
    flat = flat_wells(
        fk.FLAT_SHAPE["z_in"], fk.FLAT_SHAPE["z_out"], fk.FLAT_SHAPE["h"], fk.FLAT_WALL, fk.TIMING
    )
    np.testing.assert_allclose(land.drift(z, 1.85), land.scale(1.85) * flat.drift(z, 1.85))
    np.testing.assert_allclose(fk.wells("static").drift(z, 2.5), flat.drift(z, 2.5))


def test_a_session_without_a_sigma_gets_no_twin_and_counts_follow_the_types(
    tmp_path: Path,
) -> None:
    rows = [
        {"session": "a", "failure": "noise", "types": {}},
        {
            "session": "b",
            "failure": "",
            "units_recording": 41.0,
            "left_share": 1.0,
            "trials": 80,
            "R": 0.7,
            "sigma": 0.9,
            "training": 30,
            "k_net": 0.1,
            "types": {"l_-1.6Full": 7, "l_-0.8Mini": 3, "r_-1.6Full": 5, "r_NoAudCue": 4},
        },
    ]
    path = tmp_path / "n.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        json.dump({"sessions": rows}, fh)
    twins, counts, missing = fk.load(path)
    assert [t.session for t in twins] == ["b"] and "a" in missing
    assert twins[0].units == 41 and twins[0].silenced == {} and twins[0].delay_s == 2.0
    assert counts["b"]["l_early_Full"] == 7 and counts["b"]["l_late_Mini"] == 3
    assert counts["b"]["r_early_Full"] == 5 and counts["b"]["l_late_Full"] == 0


def test_each_ratio_keeps_the_mean_scale_and_three_is_the_first_runs_deepening() -> None:
    for ratio in fk.RATIOS:
        land = fk.wells_at(ratio)
        start, end = land.scale(fk.SAMPLE_S), land.scale(fk.SAMPLE_S + fk.DELAY_S)
        assert abs((start + end) / 2 - 1.0) < 1e-12 and abs(end / start - ratio) < 1e-12
    assert fk.wells_at(3.0).params["s_start"] == fk.DEPTHS["deepening"][0]
    run = fk.at_lick(fk.TIMING, 0.25)
    assert abs(run.go - (fk.TIMING.go + 0.25)) < 1e-12 and run.sample_s == fk.TIMING.sample_s


def test_the_gate_gain_falls_and_averages_one_and_the_quartic_scales_like_the_flat() -> None:
    for ratio in fk.GATE_RATIOS:
        early, late = fk.gain_at(ratio, "early"), fk.gain_at(ratio, "late")
        assert early >= late if ratio <= 1 else early < late
        start, end = 2 / (1 + ratio), 2 * ratio / (1 + ratio)
        assert abs((start + end) / 2 - 1.0) < 1e-12
    assert fk.gain_at(1.0, "early") == 1.0 == fk.gain_at(1.0, "late")
    q = fk.quartic_at(5.0)
    z = np.array([0.5, 1.0, 1.2])
    base = fk.QUARTIC_DEPTH * z - fk.QUARTIC_DEPTH * z**3
    np.testing.assert_allclose(q.drift(z, 2.85), q.scale(2.85) * base)
    assert abs(q.scale(2.85) / q.scale(0.85) - 5.0) < 1e-12


def test_chens_store_holds_its_wells_and_reads_the_side_at_its_hill() -> None:
    land = fk.store_at(1.0)
    assert land.left < land.boundary < 0 < land.right
    # the record finds its zeros on a grid of 4,001 points over the range, about 0.0023 apart
    np.testing.assert_allclose(land.drift(np.array([land.left, land.right]), 1.0), 0.0, atol=5e-3)
    deeper = fk.store_at(3.0)
    assert deeper.scale(fk.SAMPLE_S) == 0.5 and deeper.scale(fk.TIMING.go) == 1.5
    side = np.array([1, -1, 1, -1], dtype=np.int8)
    site = np.zeros(4, dtype=np.int8)
    z = fk.ball(land, fk.TIMING, side, site, 0.5, push=None, seed=3, config=fk.config())
    held = round(fk.SAMPLE_S / 0.001)
    assert z.shape[1] == round(fk.TIMING.go / 0.001) + 1
    wells = np.where(side == 1, land.right, land.left)[:, None]
    np.testing.assert_allclose(z[:, :held], np.broadcast_to(wells, (4, held)), atol=1e-6)
    assert np.all((z >= land.lo - 1e-6) & (z <= land.hi + 1e-6))
    assert list(fk.sides(land, np.array([land.boundary - 0.01, land.boundary]))) == [-1, 1]


def test_the_ball_wrapper_is_the_v2_ball_on_flat_wells() -> None:
    land = fk.wells_at(2.0)
    side = np.array([1, -1, 1], dtype=np.int8)
    site = np.zeros(3, dtype=np.int8)
    a = fk.ball(land, fk.TIMING, side, site, 0.7, push=None, seed=5, config=fk.config())
    b = ss.ball(land, fk.TIMING, side, site, 0.7, push=None, seed=5, config=fk.config())
    np.testing.assert_array_equal(a, b)
    assert list(fk.sides(land, np.array([-0.01, 0.0]))) == [-1, 1]
