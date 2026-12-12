"""Tests of the fly hold and drive measure code (D-381)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import fly_hold_drive as hd

FRAME_S, ABF_S = 0.2, 0.02


def synthetic(
    phase: np.ndarray,
    bar_abf: np.ndarray,
    stimid: np.ndarray,
    *,
    lights: list[dict[str, Any]] | None = None,
    walking: bool = True,
) -> dict[str, Any]:
    """A recording with a given phase at FRAME_S, a bar and stimid at ABF_S, all readable."""
    n = phase.size
    t = np.arange(n) * FRAME_S
    ta = np.arange(bar_abf.size) * ABF_S
    bar = hd.s4.frame_means(ta, bar_abf, t, circular=True)
    cols = np.ones((n, 16))
    return {
        "fly": "1",
        "recording": "r1",
        "t": t,
        "dt": FRAME_S,
        "phase": phase,
        "amp": np.full(n, 0.5),
        "readable": np.ones(n, dtype=bool),
        "under_light": np.zeros(n, dtype=bool),
        "bar": bar,
        "walking": np.full(n, 5.0 if walking else 0.0),
        "walking_frames": np.full(n, walking),
        "abf_t": ta,
        "abf_xstim": bar_abf,
        "abf_stimid": stimid,
        "lights": lights or [],
        "columns": cols,
        "light_share": np.zeros((n, 16)),
        "random_phase": phase[::-1].copy(),
        "random_amp": np.full(n, 0.5),
        "random_readable": np.ones(n, dtype=bool),
        "random_perm": np.arange(16),
        "floor": 0.1,
    }


def jump_recording(share: float, sign: int = 1, n_jumps: int = 8) -> dict[str, Any]:
    """A bar that jumps 90° for 2 s every 122 s, as the deposit's do, a state moving ``share``
    of it after 0.6 s."""
    total_s = 122.0 * (n_jumps + 1)
    ta = np.arange(0, total_s, ABF_S)
    bar = np.zeros(ta.size)
    stimid = np.full(ta.size, 3.3)
    t = np.arange(0, total_s, FRAME_S)
    phase = np.zeros(t.size)
    for k in range(n_jumps):
        on = 122.0 * (k + 1)
        m = (ta >= on) & (ta < on + 1.99)
        bar[m] = 90.0 * sign
        stimid[m] = 10.0 if sign > 0 else 6.7
        mp = (t >= on + 0.6) & (t < on + 2.0)
        phase[mp] = 90.0 * sign * share
    return synthetic(phase, bar, stimid)


def test_follow_share_reads_a_planted_share_on_the_measure_half() -> None:
    r = jump_recording(0.7)
    js = hd.jumps(r)
    assert [j["half"] for j in js[:4]] == ["fit", "measure", "fit", "measure"]
    assert all(j["bar_moved"] > hd.BAR_JUMP_MIN_DEG and j["bar_in_front"] for j in js)
    row = hd.follow_of(r, js[1], "state", settle_s=0.8)
    assert row["readable"]
    assert abs(row["follow"] - 0.7) < 0.02
    rng = np.random.default_rng(0)
    out = hd.hold_numbers([r], "state", 0.8, rng, sham=False)
    assert out["readable"] == 4  # the measure half of 8 jumps, the fly's minimum
    assert abs(out["hold"]["mean"] - 0.3) < 0.02
    assert out["flies_dropped_under_min_jumps"] == []


def test_a_jump_whose_bar_did_not_move_is_not_readable() -> None:
    r = jump_recording(0.7)
    r["abf_xstim"][:] = 0.0
    js = hd.jumps(r)
    assert not hd.follow_of(r, js[1], "state", settle_s=0.8)["readable"]


def test_a_jump_that_puts_the_bar_behind_the_fly_is_not_readable() -> None:
    r = jump_recording(0.7)
    r["abf_xstim"][:] = np.where(r["abf_xstim"] != 0, 170.0, 80.0)  # moved 90°, lands behind
    js = hd.jumps(r)
    assert js[1]["bar_moved"] > hd.BAR_JUMP_MIN_DEG and not js[1]["bar_in_front"]
    assert not hd.follow_of(r, js[1], "state", settle_s=0.8)["readable"]


def test_a_fly_under_the_minimum_jumps_is_dropped_and_few_flies_give_no_interval() -> None:
    r = jump_recording(0.7, n_jumps=4)  # 2 measure jumps, under MIN_JUMPS_PER_FLY
    rng = np.random.default_rng(0)
    out = hd.hold_numbers([r], "state", 0.8, rng, sham=False)
    assert out["flies_dropped_under_min_jumps"] == ["1"]
    assert "not_measurable" in out["follow"]
    one = hd.boot_mean({"1": 0.5, "2": 0.6}, rng)
    assert "not_measurable" in one and np.isnan(one["interval"][0])


def test_settle_time_is_the_first_bin_at_ninety_percent_of_the_end() -> None:
    curve = [0.0, 10.0, 30.0, 50.0, 58.0, 60.0, 60.0, 60.0, 60.0, 60.0]
    st = hd.settle_time([curve, curve])
    assert st["settle_s"] == 0.8  # 58 is the first value at or above 0.9 times 60
    r = jump_recording(0.7)
    curves = [hd.displacement_curve(r, j, "state") for j in hd.jumps(r) if j["half"] == "fit"]
    assert hd.settle_time(curves)["settle_s"] <= 0.8


def test_shuffled_labels_read_no_following() -> None:
    r = jump_recording(0.7)
    rng = np.random.default_rng(0)
    out = hd.hold_numbers([r], "state", 0.8, rng, sham=True)
    assert out["readable"] == 4 * len(hd.SHAM_SHIFTS_S)  # every shift clear of a real jump
    assert out["flies_dropped_under_min_jumps"] == []
    assert abs(out["follow"]["mean"]) < 0.02
    assert all(j["sham"] and j["shift_s"] in hd.SHAM_SHIFTS_S for j in hd.sham_jumps(r))
    adm = hd.admission(hd.hold_numbers([r], "state", 0.8, rng, sham=False), out, rng)
    assert adm["flies"] == 1 and not adm["admitted"]  # one fly is under MIN_FLIES


def test_closed_loop_gain_recovers_a_planted_gain() -> None:
    rng = np.random.default_rng(1)
    ta = np.arange(0, 300, ABF_S)
    bar_abf = np.cumsum(rng.normal(0, 3.0, ta.size))  # a wandering heading, degrees
    t = np.arange(0, 300, FRAME_S)
    bar = hd.s4.frame_means(ta, bar_abf, t, circular=True)
    phase = hd.wrap(0.8 * np.unwrap(np.deg2rad(bar), period=2 * np.pi) * 180 / np.pi)
    r = synthetic(phase, bar_abf, np.full(ta.size, 3.3))
    g = hd.closed_loop_gain(r, "state")
    assert g["pairs"] > 20
    assert abs(g["gain"] - 0.8) < 0.1


def test_read_noise_is_half_the_lag_one_variance() -> None:
    rng = np.random.default_rng(2)
    n = 2000
    phase = rng.normal(0, 10.0, n)  # white, so lag-1 differences have variance 200
    r = synthetic(phase, np.zeros(n * 10), np.full(n * 10, 3.3))
    assert abs(hd.read_noise(r, "state") - 100.0) < 15.0


def test_decay_frames_is_the_first_frame_under_the_tolerance() -> None:
    assert hd.decay_frames([[0.8, 0.2, 0.05, 0.0], [0.9, 0.3, 0.08, 0.0]])["decay_frames"] == 2
    assert hd.decay_frames([[0.5, 0.5, 0.5, 0.5]])["decay_frames"] == 4


def light_recording(landing_at_site: bool, heading_follows: bool) -> dict[str, Any]:
    """One 30 s light at 60 s, site 120°, pre-light goal 0°, the heading in the bar frame."""
    total = 150.0
    ta = np.arange(0, total, ABF_S)
    t = np.arange(0, total, FRAME_S)
    bar_abf = np.zeros(ta.size)
    phase = np.zeros(t.size)
    s, e = int(60 / FRAME_S), int(90 / FRAME_S)
    if heading_follows:
        bar_abf[(ta >= 65) & (ta < 90)] = 120.0
    if landing_at_site:
        phase[e : e + 15] = 120.0
    r = synthetic(
        phase,
        bar_abf,
        np.zeros(ta.size),
        lights=[{"start": s, "end": e, "site": "A", "site_deg": 120.0}],
    )
    r["under_light"][s:e] = True
    r["readable"][s:e] = False
    return r


def test_drive_reads_a_took_light_whose_heading_followed() -> None:
    r = light_recording(landing_at_site=True, heading_follows=True)
    li = hd.lights(r)[0]
    row = hd.drive_of(r, li, axis="state", decay=2, rr=25.0, offset=0.0)
    assert row["classed"] and row["took"]
    assert abs(row["heading_share"] - 1.0) < 0.05
    r2 = light_recording(landing_at_site=False, heading_follows=True)
    row2 = hd.drive_of(r2, hd.lights(r2)[0], axis="state", decay=2, rr=25.0, offset=0.0)
    assert row2["classed"] and not row2["took"]
    sham = hd.drive_of(r, li, axis="state", decay=2, rr=25.0, offset=0.0, sham=True)
    assert sham["classed"] and not sham["took"]
    assert abs(sham["heading_share"]) < 0.05


def test_displacement_is_wrapped_about_half_the_jump() -> None:
    assert abs(hd.signed_displacement(200.0, 1) - 200.0) < 1e-9  # not -160
    assert abs(hd.signed_displacement(-100.0, 1) + 100.0) < 1e-9
    assert abs(hd.signed_displacement(-200.0, -1) - 200.0) < 1e-9
    assert abs(hd.signed_displacement(30.0, -1) + 30.0) < 1e-9
    r = jump_recording(2.2)  # a 198° displacement reads 2.2, not -1.8
    row = hd.follow_of(r, hd.jumps(r)[1], "state", settle_s=0.8)
    assert abs(row["follow"] - 2.2) < 0.02


def test_settle_flags_a_state_still_moving_at_the_end() -> None:
    bins = np.arange(0.0, hd.JUMP_S, hd.BIN_S)
    fast = [list(90.0 * (1 - np.exp(-bins / 0.3))) for _ in range(6)]
    slow = [list(90.0 * (1 - np.exp(-bins / 1.0))) for _ in range(6)]
    flat = [list(np.zeros(bins.size) + 1.0) for _ in range(6)]
    assert hd.settle_time(fast)["settled"]
    st = hd.settle_time(slow)
    assert not st["settled"] and st["last_rise_deg"] > 0.1 * st["final_deg"]
    assert hd.settle_time(flat)["settled"]  # moved under SETTLE_MIN_DEG, not judged


def test_push_admission_compares_the_site_with_rotated_sites() -> None:
    rng = np.random.default_rng(0)
    rows = [{"fly": f, "landing_vs_site": 0.0, "took": True} for f in "12345" for _ in range(4)]
    rotated = [
        {"fly": f, "landing_vs_site": 90.0, "took": False} for f in "12345" for _ in range(8)
    ]
    out = hd.push_admission(rows, rotated, rng)
    assert out["admitted"] and out["took_share"] == 1.0 and out["rotated_took_share"] == 0.0
    chance = [
        {"fly": f, "landing_vs_site": 0.0, "took": k % 4 == 0} for f in "12345" for k in range(8)
    ]
    same = hd.push_admission(chance, chance, rng)
    assert not same["admitted"] and abs(same["difference"]["mean"]) < 1e-9
    one = hd.push_admission(rows[:4], rotated[:8], rng)
    assert not one["admitted"] and one["flies"] == 1


def test_rescale_puts_chance_at_zero_and_clips_it() -> None:
    out = hd.rescale({"mean": 0.6, "interval": [0.4, 0.8]}, 0.2)
    assert abs(out["mean"] - 0.5) < 1e-9
    assert abs(out["interval"][0] - 0.25) < 1e-9
    below = hd.rescale({"mean": 0.6, "interval": [0.4, 0.8]}, -0.3)
    assert below["chance"] == 0.0 and abs(below["mean"] - 0.6) < 1e-9
    high = hd.rescale({"mean": 0.6, "interval": [0.4, 0.8]}, 0.9)
    assert "not_measurable" in high
    few = hd.rescale({"mean": 0.6, "interval": [0.4, 0.8], "not_measurable": "under 10"}, 0.2)
    assert "not_measurable" in few
    joint = hd.rescale(
        {
            "mean": 0.6,
            "interval": [0.4, 0.8],
            "per_fly": {"1": 0.5, "2": 0.6, "3": 0.7, "4": 0.55, "5": 0.65},
        },
        0.2,
        {"per_fly": {"1": 0.1, "2": 0.2, "3": 0.3, "4": 0.15, "5": 0.25}},
    )
    assert joint["joint_bootstrap_flies"] == 5 and joint["interval"][0] <= joint["mean"]


def test_ordering_is_the_difference_interval_over_flies() -> None:
    goal = {
        "follow": {"per_fly": {"1": 0.1, "2": 0.15, "3": 0.12, "4": 0.1, "5": 0.11}},
        "hold": {"interval": [0.8, 0.9]},
    }
    compass = {
        "follow": {"per_fly": {"1": 0.5, "2": 0.6, "3": 0.55, "4": 0.5, "5": 0.52}},
        "hold": {"interval": [0.4, 0.5]},
    }
    out = hd.ordering(goal, compass, "test")
    assert out["ordered"] and out["interval"][0] > 0 and out["hold_intervals_disjoint"]
    assert "not_measurable" in hd.ordering(
        {"follow": {"per_fly": {"1": 0.1}}, "hold": {}}, compass, "t"
    )


def test_design_lists_every_key() -> None:
    d = hd.design()
    assert d["JUMP_DEG"] == 90.0 and d["LAND_S"] == 2.0 and d["MIN_TOOK"] == 10
    assert d["SHAM_SITE_DEG"] == [90.0, -90.0] or d["SHAM_SITE_DEG"] == (90.0, -90.0)
    assert set(d) == set(hd.DESIGN_KEYS)
