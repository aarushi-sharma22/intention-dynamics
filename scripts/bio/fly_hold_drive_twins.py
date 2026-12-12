"""Planted twins for the fly hold and drive protocol (D-381, phase 3 of D-377).

Each arm plants a known truth in synthetic recordings shaped like the deposit's (frame rate,
jumps and lights per recording, recordings per fly, read noise, floor, drift) and reads it with
the protocol's own code in `fly_hold_drive.py`, 1,000 datasets an arm. Nulls are judged under
D-298 and D-300 (a false hit rate whose interval's upper end lies above 10% fails), power arms
against 80%. The arms are named in the protocol's threat table.

    python -I scripts/bio/fly_hold_drive_twins.py run [OUT_DIR] [DATASETS] [ARM ...]
    python -I scripts/bio/fly_hold_drive_twins.py estimate
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import scout_mussellspires2024_step4 as s4

OUT = hd.REPO / "reports" / "bio" / "fly_hold_drive" / "twins"
DATASETS = 1000
FALSE_HIT_MAX, POWER_MIN = 0.10, 0.80

# the deposit's shape, from the scout (D-266, D-267) and the draft numbers
JUMP_DT, LIGHT_DT, ABF_DT = 1 / 5.03, 0.297, 0.05  # the behaviour channel at 20 Hz
JUMP_PERIOD_S, JUMP_FIRST_S, OPEN_LOOP_S = 122.0, 60.0, 1.99
LIGHT_S, LIGHT_GAP_S, LIGHT_FIRST_S = 30.0, 60.0, 60.0
POP = {
    # read noise R in deg², share of frames under the floor, drift in degrees per root second,
    # flies and recordings, the per-fly spread of the follow share
    "EPG": {"R": 145.0, "unreadable": 0.06, "drift": 27.0, "flies": 9, "recs": 16, "sd": 0.38},
    "FC2": {"R": 49.0, "unreadable": 0.34, "drift": 11.5, "flies": 15, "recs": 27, "sd": 0.15},
    "CHR": {"R": 400.0, "unreadable": 0.87, "drift": 11.5, "flies": 16, "recs": 30, "sd": 0.0},
}
HEADING_SD, HEADING_TAU_S = 40.0, 3.0  # the heading's wander about its goal (scout 4b)
GOAL_CHANGES_PER_MIN = 4.4  # D-282
BUMP_KAPPA, WIDE_KAPPA, BUMP_PEAK, COLUMN_NOISE = 2.0, 0.5, 0.3, 0.1  # the column model
SITES = (100.0, -80.0)  # site A and site B in the column frame, alternating from A

wrap, cmean = s4.wrap, s4.cmean
_jumps = hd.jumps


def cached_jumps(r: dict[str, Any]) -> list[dict[str, Any]]:
    """The protocol's `jumps`, computed once per synthetic recording (the twins never change a
    recording after it is built, and the protocol's code reads the cached list unchanged)."""
    if "_jumps" not in r:
        r["_jumps"] = _jumps(r)
    return list(r["_jumps"])


hd.jumps = cached_jumps


def recordings_per_fly(flies: int, recs: int) -> list[str]:
    """Fly ids for `recs` recordings spread over `flies` flies as evenly as the deposit."""
    return [str(k % flies + 1) for k in range(recs)]


def ou(rng: np.random.Generator, n: int, dt: float, sd: float, tau: float) -> np.ndarray:
    """A wander about 0 with standard deviation `sd` and time constant `tau`."""
    a = float(np.exp(-dt / tau))
    noise = rng.normal(0, sd * np.sqrt(1 - a * a), n)
    noise[0] = rng.normal(0, sd)
    return np.asarray(lfilter([1.0], [1.0, -a], noise))


def first_order(x: np.ndarray, dt: float, tau: float) -> np.ndarray:
    """`x` seen through an indicator with time constant `tau`."""
    if tau <= 0:
        return x
    a = float(np.exp(-dt / tau))
    y, _ = lfilter([1 - a], [1.0, -a], x, zi=[a * x[0]])
    return np.asarray(y)


def columns_of(
    rng: np.random.Generator, phase: np.ndarray, peak: np.ndarray, kappa: np.ndarray
) -> np.ndarray:
    """Sixteen columns of fluorescence with a bump at `phase` of height `peak` and
    concentration `kappa`, both per frame."""
    ang = np.rad2deg(s4.ANG)
    d = np.deg2rad(wrap(ang[None, :] - phase[:, None]))
    bump = np.exp(kappa[:, None] * (np.cos(d) - 1))
    f = 1.0 + peak[:, None] * bump + rng.normal(0, COLUMN_NOISE, bump.shape)
    return np.asarray(f)


def read_columns(
    rng: np.random.Generator, f: np.ndarray, under_light: np.ndarray
) -> dict[str, Any]:
    """The scout's read of raw columns: dF/F0, the vector, the floor and readability."""
    x = s4.dff(f)
    phase, amp = s4.pva(x)
    perm = rng.permuted(np.tile(np.arange(16), (x.shape[0], 1)), axis=1)
    _, amp_null = s4.pva(np.take_along_axis(x, perm, axis=1))
    ok = ~under_light
    floor = float(np.percentile(amp_null[ok], s4.FLOOR_Q))
    return {
        "phase": phase, "amp": amp, "floor": floor, "readable": ok & (amp >= floor), "columns": x,
    }  # fmt: skip


def base_recording(
    fly: str, rec: str, t: np.ndarray, *, dt: float, phase: np.ndarray, bar: np.ndarray
) -> dict[str, Any]:
    n = t.size
    return {
        "fly": fly, "recording": rec, "t": t, "dt": dt, "phase": phase,
        "amp": np.full(n, 0.3), "readable": np.ones(n, dtype=bool),
        "under_light": np.zeros(n, dtype=bool), "bar": bar, "walking": np.full(n, 5.0),
        "walking_frames": np.ones(n, dtype=bool), "lights": [], "columns": np.ones((n, 16)),
        "light_share": np.zeros((n, 16)), "random_phase": phase, "random_amp": np.full(n, 0.3),
        "random_readable": np.ones(n, dtype=bool), "random_perm": np.arange(16), "floor": 0.1,
        "abf_t": t, "abf_xstim": bar, "abf_stimid": np.zeros(n),
    }  # fmt: skip


# the hold side: a recording of ten bar jumps


def jump_recording(
    rng: np.random.Generator,
    fly: str,
    rec: str,
    pop: dict[str, Any],
    *,
    share: float,
    tau: float = 0.3,
    kernel: float = 0.0,
    turn_deg: float = 0.0,
    dark_gain: float = 0.0,
    faint: bool = False,
    idle: str | None = None,
    pinned: bool = False,
    bump_peak: float = BUMP_PEAK,
) -> dict[str, Any]:
    """Ten 90° jumps of random sign, 122 s apart. The state follows `share` of each with time
    constant `tau` seconds, seen through an indicator of `kernel` seconds, and wanders with the
    population's drift between them. `turn_deg` is the fly's corrective turn against the jump
    inside the open loop, which a compass integrates at `dark_gain`. `faint` drops frames on
    which the state moves faster than 30° a frame below the floor. `idle` replaces the state by a
    constant or a 30 s low pass of the bar. `pinned` builds the state from columns with a static
    column pattern on top of the bump."""
    dt = JUMP_DT
    total = JUMP_FIRST_S + 10 * JUMP_PERIOD_S
    t = np.arange(0.0, total, dt)
    n = t.size
    ta = np.arange(0.0, total, ABF_DT)
    onsets = JUMP_FIRST_S + JUMP_PERIOD_S * np.arange(10) + rng.uniform(0, JUMP_DT, 10)
    signs = rng.choice([-1.0, 1.0], 10)
    # the bar on the behaviour channel: the fly's heading relative to its goal, a wander about a
    # per-recording centre drawn over the whole circle, as the flies' goals are, with the jump
    # added in open loop. The bar lands behind the fly (over BAR_FRONT_DEG) on about a quarter of
    # the jumps, as the deposit's flies show.
    bar_abf = rng.uniform(-180, 180) + ou(rng, ta.size, ABF_DT, HEADING_SD, HEADING_TAU_S)
    stim = np.zeros(ta.size)
    jump = np.zeros(n)
    turn = np.zeros(n)
    for o, sg in zip(onsets, signs, strict=True):
        ma = (ta >= o) & (ta < o + OPEN_LOOP_S)
        bar_abf[ma] += 90.0 * sg
        stim[ma] = 10.0 if sg > 0 else 6.7
        rel = t - o
        m = (rel >= 0) & (rel < OPEN_LOOP_S)
        jump[m] = share * 90.0 * sg * (1 - np.exp(-rel[m] / tau))
        after = (rel >= OPEN_LOOP_S) & (rel < OPEN_LOOP_S + 6)
        jump[after] = share * 90.0 * sg * np.exp(-(rel[after] - OPEN_LOOP_S) / 1.0)
        if turn_deg:
            turn[m] = -turn_deg * sg * (1 - np.exp(-rel[m] / 0.5))
            turn[after] = -turn_deg * sg * np.exp(-(rel[after] - OPEN_LOOP_S) / 1.0)
    drift = np.cumsum(rng.normal(0, pop["drift"] * np.sqrt(dt), n))
    goal = rng.uniform(-180, 180)
    true = goal + drift + first_order(jump + dark_gain * turn, dt, kernel)
    bar = s4.frame_means(ta, wrap(bar_abf), t, circular=True)
    if idle == "constant":
        true = np.full(n, goal)
    elif idle == "lowpass":
        true = goal + first_order(np.unwrap(bar, period=360.0), dt, 30.0)
    r = base_recording(fly, rec, t, dt=dt, phase=wrap(true), bar=bar)
    r["abf_t"], r["abf_xstim"], r["abf_stimid"] = ta, wrap(bar_abf), stim
    if pinned:
        f = columns_of(rng, wrap(true), np.full(n, bump_peak), np.full(n, BUMP_KAPPA))
        ang = np.rad2deg(s4.ANG)
        f += 0.3 * bump_peak * np.cos(np.deg2rad(ang - ang[3]))[None, :]
        f[:, 3] += 0.5 * bump_peak
        r |= read_columns(rng, f, r["under_light"])
    else:
        r["phase"] = wrap(true + rng.normal(0, np.sqrt(pop["R"]), n))
        ok = rng.random(n) >= pop["unreadable"]
        if faint:
            speed = np.abs(wrap(np.diff(true, prepend=true[0])))
            ok &= speed <= 30.0
        r["readable"] = ok
    return r


def hold_dataset(
    rng: np.random.Generator, pop: dict[str, Any], share: float, **kw: Any
) -> dict[str, Any]:
    """One population of flies read by the protocol: settle, follow, sham follow, admission."""
    recs = []
    flies = recordings_per_fly(int(pop["flies"]), int(pop["recs"]))
    fly_share = {f: float(np.clip(rng.normal(share, pop["sd"]), -0.2, 1.2)) for f in set(flies)}
    for k, f in enumerate(flies):
        recs.append(jump_recording(rng, f, f"r{k}", pop, share=fly_share[f], **kw))
    curves = [
        hd.displacement_curve(r, j, "state")
        for r in recs
        for j in hd.jumps(r)
        if j["half"] == "fit"
    ]
    st = hd.settle_time(curves)
    real = hd.hold_numbers(recs, "state", st["settle_s"], rng, sham=False)
    sham = hd.hold_numbers(recs, "state", st["settle_s"], rng, sham=True)
    adm = admission(real, sham, rng)
    return {
        "settle_s": st["settle_s"], "settled": st["settled"], "readable": real["readable"],
        "jumps": real["jumps"],
        "follow": hd.drop(real["follow"]), "sham_follow": hd.drop(sham["follow"]),
        "hold": real["hold"], "admission": adm, "per_fly_follow": real["follow"].get("per_fly", {}),
    }  # fmt: skip


def admission(
    real: dict[str, Any], sham: dict[str, Any], rng: np.random.Generator
) -> dict[str, Any]:
    """The admission test of T11: per fly the real follow less the sham follow, bootstrap over
    flies, admitted when the interval lies above 0."""
    a, b = real["follow"].get("per_fly", {}), sham["follow"].get("per_fly", {})
    diff = {f: a[f] - b[f] for f in a if f in b}
    out = hd.boot_mean(diff, rng)
    return {
        "mean": out["mean"], "interval": out["interval"], "flies": out["flies"],
        "admitted": bool(out["flies"] >= 3 and out["interval"][0] > 0),
    }  # fmt: skip


def ordering(
    goal: dict[str, Any], compass: dict[str, Any], rng: np.random.Generator
) -> dict[str, Any]:
    """The two ordering rules of T14: the difference of the follow shares over flies (compass
    less goal, lower end above 0) and non-overlap of the two hold intervals."""
    g = np.array(list(goal["per_fly_follow"].values()), dtype=float)
    c = np.array(list(compass["per_fly_follow"].values()), dtype=float)
    if g.size < 3 or c.size < 3:
        return {"difference_rule": False, "overlap_rule": False, "difference": None}
    draws = [
        float(np.mean(rng.choice(c, c.size)) - np.mean(rng.choice(g, g.size)))
        for _ in range(hd.RESAMPLES)
    ]
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "difference": {"mean": float(c.mean() - g.mean()), "interval": [float(lo), float(hi)]},
        "difference_rule": bool(lo > 0),
        "overlap_rule": bool(goal["hold"]["interval"][0] > compass["hold"]["interval"][1]),
    }


# the drive side: a recording of ten lights


def light_recording(  # noqa: PLR0912, PLR0915
    rng: np.random.Generator,
    fly: str,
    rec: str,
    *,
    took: bool,
    hold_s: float = 10.0,
    return_tau: float | None = None,
    heading_share: float = 0.0,
    goal_changes: bool = True,
    columns: bool = False,
    light_excess_tau_frames: float = 0.0,
    light_plateau: float = 3.0,
    bleach: float = 0.0,
    wide: bool = False,
    relax_tau: float | None = None,
    random_walk: bool = False,
    goal_step: bool = False,
) -> dict[str, Any]:
    """Ten 30 s lights 60 s apart at two alternating sites. The goal state sits at its goal,
    changing at the deposit's rate when `goal_changes`. A `took` push moves it to the site under
    the light and keeps it there `hold_s` seconds after, or returns it with `return_tau`. The
    heading wanders about the goal and, under the light after 5 s, moves `heading_share` of the
    way to the site's heading. With `columns` the state is built from fluorescence, the light
    adding a plateau on the lit columns that decays after the light with
    `light_excess_tau_frames`, and `bleach` dimming the lit columns after each light."""
    pop = POP["CHR"]
    dt = LIGHT_DT
    total = LIGHT_FIRST_S + 10 * (LIGHT_S + LIGHT_GAP_S)
    t = np.arange(0.0, total, dt)
    n = t.size
    offset0 = rng.uniform(-180, 180)
    # the goal, piecewise constant
    goal = np.full(n, rng.uniform(-180, 180))
    if goal_changes:
        rate = GOAL_CHANGES_PER_MIN / 60.0
        changes = np.flatnonzero(rng.random(n) < rate * dt)
        for c in changes:
            goal[c:] = rng.uniform(-180, 180)
    starts = LIGHT_FIRST_S + (LIGHT_S + LIGHT_GAP_S) * np.arange(10)
    lights = []
    under = np.zeros(n, dtype=bool)
    share = np.zeros((n, 16))
    ang = np.rad2deg(s4.ANG)
    true = goal.copy()
    heading = goal - offset0 + ou(rng, n, dt, HEADING_SD, HEADING_TAU_S)
    if random_walk:
        heading = goal[0] - offset0 + np.cumsum(rng.normal(0, 23.0 * np.sqrt(dt), n))
    excess = np.zeros((n, 16))
    dim = np.ones((n, 16))
    kappa = np.full(n, BUMP_KAPPA)
    for k, on in enumerate(starts):
        site = SITES[k % 2]
        s, e = int(np.searchsorted(t, on)), int(np.searchsorted(t, on + LIGHT_S))
        under[s:e] = True
        lit = np.abs(wrap(ang - site)) <= 50.0
        share[s:e, lit] = 1.0
        lights.append({"start": s, "end": e, "site": "AB"[k % 2], "site_deg": float(site)})
        if goal_step and k % 2 == 0:
            step_at = int(np.searchsorted(t, on - rng.uniform(0, hd.LIGHT_PRE_S)))
            true[step_at:] = wrap(true[step_at:] + 60.0)
            goal[step_at:] = wrap(goal[step_at:] + 60.0)
        if took:
            true[s:e] = site
            rel = t[e:] - t[e]
            if return_tau is None:
                held = rel < hold_s
                true[e:][held] = site
                if wide:
                    kappa[e:][held] = WIDE_KAPPA
                back = ~held
                true[e:][back] = site + wrap(goal[e:][back] - site) * (
                    1 - np.exp(-(rel[back] - hold_s) / 2.0)
                )
            else:
                true[e:] = site + wrap(goal[e:] - site) * (1 - np.exp(-rel / return_tau))
        if heading_share:
            act = (t >= on + hd.ACTION_SKIP_S) & (t < on + LIGHT_S)
            h0 = cmean(heading[(t >= on - hd.LIGHT_PRE_S) & (t < on)])
            heading[act] = (
                h0
                + heading_share * wrap(site - offset0 - h0)
                + (heading[act] - (goal[act] - offset0))
            )
        if relax_tau is not None:
            rel = t[e:] - t[e]
            heading[e:] = (
                goal[e:]
                - offset0
                + wrap(site - offset0 - (goal[e:] - offset0)) * (np.exp(-rel / relax_tau))
                + (heading[e:] - (goal[e:] - offset0))
            )
        if columns:
            under_t = t[s:e] - t[s]
            plateau = light_plateau * BUMP_PEAK * (1 - np.exp(-under_t / 1.0))
            excess[s:e][:, lit] += plateau[:, None]
            if light_excess_tau_frames > 0:
                tail = plateau[-1] * np.exp(-np.arange(n - e) / light_excess_tau_frames)
                excess[e:][:, lit] += tail[:, None]
            if bleach > 0:
                dim[e:, lit] *= 1 - bleach
    # the true state is only partly settled: in the light twins the goal state that did not take
    # is the goal itself, which the columns or the read noise carry
    r = base_recording(fly, rec, t, dt=dt, phase=wrap(true), bar=wrap(heading))
    r["under_light"] = under
    r["light_share"] = share
    r["lights"] = lights
    if columns:
        f = columns_of(rng, wrap(true), np.full(n, BUMP_PEAK), kappa)
        f = (f + excess) * dim
        r |= read_columns(rng, f, under)
    else:
        r["phase"] = wrap(true + rng.normal(0, np.sqrt(pop["R"]), n))
        r["amp"] = rng.lognormal(np.log(0.2), 0.3, n)
        r["readable"] = (rng.random(n) >= pop["unreadable"]) & ~under
    r["readable_share"] = float(r["readable"][~under].mean())
    return r


def drive_dataset(rng: np.random.Generator, **kw: Any) -> dict[str, Any]:
    """The CsChrimson population read by the protocol: decay, noise, offsets, took, drive."""
    pop = POP["CHR"]
    flies = recordings_per_fly(int(pop["flies"]), int(pop["recs"]))
    recs = [light_recording(rng, f, f"r{k}", **kw) for k, f in enumerate(flies)]
    if kw.get("columns"):
        curves = [
            hd.excess_curve(r, li) for r in recs for li in hd.lights(r) if li["half"] == "fit"
        ]
        dec = hd.decay_frames(curves) if any(curves) else {"decay_frames": 2}
    else:
        dec = {"decay_frames": 2}
    per_fly: dict[str, list[float]] = {}
    for r in recs:
        v = hd.read_noise(r, "state")
        if np.isfinite(v):
            per_fly.setdefault(r["fly"], []).append(v)
    noise = {f: float(np.mean(v)) for f, v in per_fly.items()}
    pop_r = float(np.median(list(noise.values()))) if noise else pop["R"]
    for r in recs:
        noise.setdefault(r["fly"], pop_r)
    offsets = {r["recording"]: hd.light_offset(r, "fit") for r in recs}
    kwn: dict[str, Any] = {
        "axis": "state", "decay": dec["decay_frames"], "noise": noise, "offsets": offsets,
        "rng": rng,
    }  # fmt: skip
    real = hd.drive_numbers(recs, sham=False, **kwn)
    sham = hd.drive_numbers(recs, sham=True, **kwn)
    chance = sham["heading_share_classed"]["mean"]
    rows = real["rows"]
    landing = [x for x in rows if "landing_vs_site" in x]
    return {
        "decay_frames": dec["decay_frames"],
        "readable_share": float(np.mean([r["readable_share"] for r in recs])),
        "lights": real["lights"], "classed": real["classed"],
        "landing_readable": real["landing_readable"], "took": real["took"],
        "took_with_action": real["took_with_action"], "push": real["push"],
        "landing_vs_site_median": float(np.median([abs(x["landing_vs_site"]) for x in landing]))
        if landing else None,
        "amp_in_pre_range_share": float(np.mean([x["amp_in_pre_range"] for x in landing]))
        if landing else None,
        "n_pre_median": float(np.median([x["n_pre"] for x in rows])),
        "heading_share_took": hd.drop(real["heading_share_took"]),
        "heading_share_classed": hd.drop(real["heading_share_classed"]),
        "chance": chance, "chance_interval": sham["heading_share_classed"]["interval"],
        "drive_share": hd.rescale(real["heading_share_took"], chance),
        "took_by_n_pre": took_by_n_pre(rows),
    }  # fmt: skip


def took_by_n_pre(rows: list[dict[str, Any]]) -> dict[str, list[int]]:
    """Took and readable-landing counts by the pre-light readable frame count, for T17."""
    out: dict[str, list[int]] = {}
    for x in rows:
        if "landing_vs_site" not in x:
            continue
        key = "2-3" if x["n_pre"] <= 3 else "4-7" if x["n_pre"] <= 7 else "8+"
        c = out.setdefault(key, [0, 0])
        c[0] += int(bool(x.get("took")))
        c[1] += 1
    return out


# the arms


def arms() -> dict[str, dict[str, Any]]:
    a: dict[str, dict[str, Any]] = {}
    a["full_follow"] = {"kind": "hold", "pop": "EPG", "share": 1.0, "tau": 1e-6}
    a["nothing_moves"] = {"kind": "hold", "pop": "FC2", "share": 0.0}
    a["idle_constant"] = {"kind": "hold", "pop": "FC2", "share": 0.0, "idle": "constant"}
    a["idle_lowpass"] = {"kind": "hold", "pop": "FC2", "share": 0.0, "idle": "lowpass"}
    for tau in (0.3, 0.6, 1.0, 1.5):
        for kern in (0.3, 0.6):
            a[f"settle_lag_{tau}_{kern}"] = {
                "kind": "hold", "pop": "EPG", "share": 1.0, "tau": tau, "kernel": kern,
            }  # fmt: skip
    for gain in (0.5, 1.0):
        a[f"turning_{gain}"] = {
            "kind": "hold", "pop": "EPG", "share": 1.0, "turn_deg": 30.0, "dark_gain": gain,
        }  # fmt: skip
    for share in (1.0, 0.0):
        a[f"pinned_{share}"] = {"kind": "hold", "pop": "FC2", "share": share, "pinned": True}
    for g, c in ((0.2, 0.5), (0.13, 0.49), (0.35, 0.35), (0.5, 0.5)):
        for ng, nc in ((15, 9), (15, 15), (30, 30)):
            a[f"order_{g}_{c}_{ng}_{nc}"] = {
                "kind": "order", "goal": g, "compass": c, "n_goal": ng, "n_compass": nc,
            }  # fmt: skip
    a["faint_when_moving"] = {
        "kind": "order", "goal": 0.5, "compass": 0.5, "n_goal": 15, "n_compass": 15, "faint": True,
    }  # fmt: skip
    a["took_power"] = {"kind": "drive", "took": True}
    for tau in (0.3, 0.6, 1.2, 2.4):
        for rate in (1.0, 1.5, 2.0):
            a[f"return_fast_{tau}_{rate}"] = {
                "kind": "drive", "took": True, "return_tau": tau, "columns": True,
                "light_excess_tau_frames": 1.0 / rate,
            }  # fmt: skip
    a["light_only"] = {
        "kind": "drive",
        "took": False,
        "columns": True,
        "light_excess_tau_frames": 1.0,
    }
    for b in (0.1, 0.2, 0.3):
        a[f"bleach_{b}"] = {
            "kind": "drive", "took": True, "columns": True, "light_excess_tau_frames": 1.0,
            "bleach": b,
        }  # fmt: skip
    a["wide_bump"] = {
        "kind": "drive", "took": True, "columns": True, "light_excess_tau_frames": 1.0,
        "wide": True,
    }  # fmt: skip
    a["natural_bump"] = {
        "kind": "drive",
        "took": True,
        "columns": True,
        "light_excess_tau_frames": 1.0,
    }
    for hs in (0.0, 0.3, 0.5):
        for gc in (True, False):
            a[f"drive_power_{hs}_{'changes' if gc else 'nochanges'}"] = {
                "kind": "drive", "took": True, "heading_share": hs, "goal_changes": gc,
            }  # fmt: skip
    a["relax"] = {"kind": "drive", "took": False, "relax_tau": 20.0}
    a["random_walk"] = {"kind": "drive", "took": False, "random_walk": True}
    a["goal_step"] = {"kind": "drive", "took": True, "goal_step": True}
    a["goal_nostep"] = {"kind": "drive", "took": True, "goal_step": False}
    return a


def one(name: str, spec: dict[str, Any], k: int) -> dict[str, Any]:
    rng = np.random.default_rng(hd.seed("twins", name, k))
    kind = spec["kind"]
    kw = {x: y for x, y in spec.items() if x not in ("kind", "pop", "share")}
    if kind == "hold":
        return hold_dataset(rng, POP[spec["pop"]] | {"sd": 0.0}, spec["share"], **kw)
    if kind == "order":
        faint = spec.get("faint", False)
        pg = POP["FC2"] | {"flies": spec["n_goal"], "recs": round(spec["n_goal"] * 27 / 15)}
        pc = POP["EPG"] | {"flies": spec["n_compass"], "recs": round(spec["n_compass"] * 16 / 9)}
        g = hold_dataset(rng, pg, spec["goal"], faint=faint)
        c = hold_dataset(rng, pc, spec["compass"])
        return {"goal": g, "compass": c, "ordering": ordering(g, c, rng)}
    return drive_dataset(rng, **kw)


def rate(hits: int, n: int) -> dict[str, Any]:
    """A share with its Wilson interval."""
    if n == 0:
        return {"share": None, "interval": [None, None], "n": 0}
    p, z = hits / n, 1.96
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"share": p, "interval": [float(c - h), float(c + h)], "n": n, "hits": hits}


def judge(  # noqa: PLR0912, PLR0915
    name: str, spec: dict[str, Any], out: list[dict[str, Any]]
) -> dict[str, Any]:
    """Each arm's rate and its verdict against the bar the threat table set."""
    n = len(out)
    j: dict[str, Any] = {"arm": name, "datasets": n, "spec": spec}
    if spec["kind"] == "hold":
        means = np.array([x["follow"]["mean"] for x in out], dtype=float)
        j["follow_mean"] = float(np.nanmean(means))
        j["follow_spread"] = float(np.nanstd(means))
        j["settle_s_median"] = float(np.median([x["settle_s"] for x in out]))
        j["admitted"] = rate(sum(x["admission"]["admitted"] for x in out), n)
        j["hold_above_0.8"] = rate(sum(x["hold"]["mean"] > 0.8 for x in out), n)
        if name == "full_follow":
            hit = sum(x["follow"]["interval"][0] <= 1.0 <= x["follow"]["interval"][1] for x in out)
            j["interval_covers_1"] = rate(hit, n)
            j["verdict"] = "pass" if hit / n >= POWER_MIN else "fail"
        elif name in ("nothing_moves", "idle_constant"):
            hit = sum(x["admission"]["admitted"] and x["hold"]["mean"] > 0.8 for x in out)
            j["false_hit"] = rate(hit, n)
            j["verdict"] = "pass" if j["false_hit"]["interval"][1] <= FALSE_HIT_MAX else "fail"
        elif name.startswith("turning"):
            j["follow_at_least_0.8"] = rate(sum(x["follow"]["mean"] >= 0.8 for x in out), n)
            j["verdict"] = "pass" if j["follow_at_least_0.8"]["share"] >= POWER_MIN else "fail"
        elif spec["share"] == 0:
            j["verdict"] = "reported"  # idle_lowpass is a planted 6% echo, read as one
        else:
            hit = sum(x["follow"]["mean"] >= 0.9 * spec["share"] for x in out)
            j["read_at_least_0.9_of_planted"] = rate(hit, n)
            j["flagged_not_settled"] = rate(sum(not x["settled"] for x in out), n)
            if name.startswith("settle_lag"):
                # a slow state reads low, and passes only when the recipe says so
                ok = sum(
                    x["follow"]["mean"] >= 0.9 * spec["share"] or not x["settled"] for x in out
                )
                j["read_or_flagged"] = rate(ok, n)
                j["verdict"] = "pass" if ok / n >= POWER_MIN else "fail"
            else:
                j["verdict"] = "pass" if hit / n >= POWER_MIN else "fail"
    elif spec["kind"] == "order":
        d = sum(x["ordering"]["difference_rule"] for x in out)
        o = sum(x["ordering"]["overlap_rule"] for x in out)
        j["ordered_difference_rule"] = rate(d, n)
        j["ordered_overlap_rule"] = rate(o, n)
        j["goal_admitted"] = rate(sum(x["goal"]["admission"]["admitted"] for x in out), n)
        j["compass_admitted"] = rate(sum(x["compass"]["admission"]["admitted"] for x in out), n)
        null = spec["goal"] == spec["compass"]
        j["null"] = null
        if null:
            j["verdict"] = (
                "pass" if j["ordered_difference_rule"]["interval"][1] <= FALSE_HIT_MAX else "fail"
            )
        else:
            j["verdict"] = "pass" if d / n >= POWER_MIN else "fail"
    else:
        took = np.array([x["took"] for x in out])
        j["took_median"] = float(np.median(took))
        j["took_at_least_10"] = rate(int((took >= 10).sum()), n)
        j["landing_readable_median"] = float(np.median([x["landing_readable"] for x in out]))
        j["classed_median"] = float(np.median([x["classed"] for x in out]))
        lr = [x["landing_readable"] for x in out]
        j["took_share_of_readable"] = float(np.sum(took) / max(np.sum(lr), 1))
        j["decay_frames_median"] = float(np.median([x["decay_frames"] for x in out]))
        j["readable_share_mean"] = float(np.mean([x["readable_share"] for x in out]))
        aip = [x["amp_in_pre_range_share"] for x in out if x["amp_in_pre_range_share"] is not None]
        j["amp_in_pre_range_mean"] = float(np.mean(aip)) if aip else None
        lvs = [x["landing_vs_site_median"] for x in out if x["landing_vs_site_median"] is not None]
        j["landing_vs_site_median"] = float(np.median(lvs)) if lvs else None
        j["push_admitted"] = rate(sum(x["push"]["admitted"] for x in out), n)
        j["took_share_mean"] = float(np.nanmean([x["push"]["took_share"] for x in out]))
        j["rotated_took_share_mean"] = float(
            np.nanmean([x["push"]["rotated_took_share"] for x in out])
        )
        drv = [x["drive_share"] for x in out]
        above = sum(1 for x in drv if np.isfinite(x["interval"][0]) and x["interval"][0] > 0)
        j["drive_interval_above_0"] = rate(above, n)
        j["drive_mean"] = float(np.nanmean([x["mean"] for x in drv]))
        j["chance_mean"] = float(np.nanmean([x["chance"] for x in out]))
        j["chance_interval_above_0"] = rate(
            sum(
                1
                for x in out
                if np.isfinite(x["chance_interval"][0]) and x["chance_interval"][0] > 0
            ),
            n,
        )
        by: dict[str, list[int]] = {}
        for x in out:
            for key, (tk, tot) in x["took_by_n_pre"].items():
                c = by.setdefault(key, [0, 0])
                c[0] += tk
                c[1] += tot
        j["took_by_n_pre"] = {key: rate(v[0], v[1]) for key, v in by.items()}
        if name == "took_power":
            j["verdict"] = "pass" if j["push_admitted"]["share"] >= POWER_MIN else "fail"
        elif name in ("light_only", "relax", "random_walk"):
            # no push was planted: the push admission is the null under test
            if name == "light_only":
                j["false_took"] = rate(int(took.sum()), int(np.sum(lr)))
            j["verdict"] = "pass" if j["push_admitted"]["interval"][1] <= FALSE_HIT_MAX else "fail"
        elif name.startswith("drive_power"):
            if spec["heading_share"] == 0:
                j["verdict"] = (
                    "pass"
                    if j["drive_interval_above_0"]["interval"][1] <= FALSE_HIT_MAX
                    else "fail"
                )
            else:
                j["verdict"] = "pass" if above / n >= POWER_MIN else "fail"
        else:
            j["verdict"] = "reported"
    return j


def run_arm(args: tuple[str, dict[str, Any], int, Path]) -> dict[str, Any]:
    name, spec, n, out_dir = args
    t0 = time.time()
    out = [one(name, spec, k) for k in range(n)]
    j = judge(name, spec, out) | {"seconds": time.time() - t0}
    hd.write(out_dir / f"{name}.json.gz", {"judge": j, "datasets": out})
    print(name, json.dumps({k: v for k, v in j.items() if k in ("verdict", "seconds")}), flush=True)
    return j


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("run", "estimate"):
        print(__doc__)
        return 2
    a = arms()
    if argv[0] == "estimate":
        est = {}
        for name, spec in a.items():
            t0 = time.time()
            for k in range(2):
                one(name, spec, k)
            est[name] = (time.time() - t0) / 2
        total = sum(est.values()) * DATASETS
        print(json.dumps({"per_dataset_s": est, "total_s_one_process": total}, indent=1))
        return 0
    out_dir = Path(argv[1]) if len(argv) > 1 else OUT
    n = int(argv[2]) if len(argv) > 2 else DATASETS
    names = argv[3:] or list(a)
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = [(name, a[name], n, out_dir) for name in names]
    with Pool(3) as pool:
        res = pool.map(run_arm, jobs, chunksize=1)
    (out_dir / "summary.json").write_text(
        json.dumps({"datasets": n, "arms": {r["arm"]: r for r in res}}, indent=1, default=float)
        + "\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
