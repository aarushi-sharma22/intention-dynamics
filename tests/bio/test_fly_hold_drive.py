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


def jump_recording(share: float, sign: int = 1, n_jumps: int = 4) -> dict[str, Any]:
    """A bar that jumps 90° for 2 s every 60 s, a state moving ``share`` of it after 0.6 s."""
    total_s = 60.0 * (n_jumps + 1)
    ta = np.arange(0, total_s, ABF_S)
    bar = np.zeros(ta.size)
    stimid = np.full(ta.size, 3.3)
    t = np.arange(0, total_s, FRAME_S)
    phase = np.zeros(t.size)
    for k in range(n_jumps):
        on = 60.0 * (k + 1)
        m = (ta >= on) & (ta < on + 1.99)
        bar[m] = 90.0 * sign
        stimid[m] = 10.0 if sign > 0 else 6.7
        mp = (t >= on + 0.6) & (t < on + 2.0)
        phase[mp] = 90.0 * sign * share
    return synthetic(phase, bar, stimid)


def test_follow_share_reads_a_planted_share_on_the_measure_half() -> None:
    r = jump_recording(0.7)
    js = hd.jumps(r)
    assert [j["half"] for j in js] == ["fit", "measure", "fit", "measure"]
    assert all(j["bar_moved"] > hd.BAR_JUMP_MIN_DEG for j in js)
    row = hd.follow_of(r, js[1], "state", settle_s=0.8)
    assert row["readable"]
    assert abs(row["follow"] - 0.7) < 0.02
    rng = np.random.default_rng(0)
    out = hd.hold_numbers([r], "state", 0.8, rng, sham=False)
    assert out["readable"] == 2
    assert abs(out["hold"]["mean"] - 0.3) < 0.02


def test_a_jump_whose_bar_did_not_move_is_not_readable() -> None:
    r = jump_recording(0.7)
    r["abf_xstim"][:] = 0.0
    js = hd.jumps(r)
    assert not hd.follow_of(r, js[1], "state", settle_s=0.8)["readable"]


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
    assert out["readable"] == 2
    assert abs(out["follow"]["mean"]) < 0.02
    assert all(j["onset"] < 0 or j["sham"] for j in hd.sham_jumps(r))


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
        phase[e : e + 10] = 120.0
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


def test_rescale_puts_chance_at_zero() -> None:
    out = hd.rescale({"mean": 0.6, "interval": [0.4, 0.8]}, 0.2)
    assert abs(out["mean"] - 0.5) < 1e-9
    assert abs(out["interval"][0] - 0.25) < 1e-9


def test_design_lists_every_key() -> None:
    d = hd.design()
    assert d["JUMP_DEG"] == 90.0 and d["LAND_FRAMES"] == 3
    assert set(d) == set(hd.DESIGN_KEYS)
