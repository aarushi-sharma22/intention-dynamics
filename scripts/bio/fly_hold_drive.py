"""The hold and drive law on the fly, Mussells Pires 2024's read data only (D-381).

Two numbers for each state, both in the waiting period, the closed-loop walking between jumps
or lights. The hold share is 1 minus the follow share, the state's displacement in the jump's
direction read after it has settled, over the jump's size. The goal's drive share, under light on
the goal cells, is the share of the heading that follows the written site, rescaled so chance is
0, read only on lights whose push took, the landing read after the light's fluorescence has
decayed. It is a lower bound: the compass is intact and may rewrite the goal from the heading.

Parameters that are fitted (the settling time, the decay time, the read noise, the closed-loop
gain, the phase-to-bar offset) come from the fit half: the odd-numbered jumps, and the lights by
pairs (lights 1, 2, 5, 6, 9 and 10) so that each half holds both sites. The numbers are read on
the other half. Every number here is exploratory and in sample, as D-381 labels the rehearsal.

After the threat audit (one round of fixes, D-381): the compass is read on the Fourier phase, the
hold share is read on the authors' bar-in-front jumps, a state is placed only when the admission
test passes (its real follow above its sham follow over five sham shifts), the ordering is the
difference interval over flies, intervals need 3 flies with 4 readable jumps each, the landing
is read over 2 s after the decay with the band capped at the classing distance, the pre-light
goal must be steady, chance is clipped at 0 under a joint bootstrap, and a drive share needs 10
took lights.

    python -I scripts/bio/fly_hold_drive.py numbers SHARED_DATA_ROOT [OUT_DIR]
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024 as inv
import scout_mussellspires2024_step4 as s4

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_hold_drive"
SEED = 20261211

JUMP_DEG = 90.0  # the deposit's bar jumps, each 1.99 s of open loop
PRE_S = 1.0  # the state's pre-jump read, the second before the onset
JUMP_S = 2.0  # the read ends with the open loop
SETTLE_SHARE = 0.9  # settled: the fit half's median displacement reaches this share of its
SETTLE_LAST_S = 0.4  # value over the jump's last SETTLE_LAST_S, read in bins of BIN_S
SETTLE_MIN_DEG = 9.0  # a state that moved under this by the open loop's end is not judged unsettled
READ_S = (
    0.8  # the follow is read over the open loop's last READ_S, or from the settling time if later
)
BIN_S = 0.2
MIN_FRAMES = 2  # readable frames needed in each window
BAR_JUMP_MIN_DEG = 60.0  # the bar must have moved at least this far the labelled way
BAR_FRONT_DEG = 135.0  # the authors' rule: the bar within this of the front during the jump
MIN_JUMPS_PER_FLY = 4  # a fly enters a hold number with at least this many readable jumps
MIN_FLIES = 5  # an interval needs at least this many flies
SHAM_SHIFTS_S = (20.0, 30.0, 40.0, 50.0, 60.0)  # the jump sham, averaged over these shifts
SHAM_CLEAR_S = 12.0  # a sham shift is skipped when it lands within this of a real jump
ORDER_RESAMPLES = 10_000  # the ordering's difference interval
GAIN_LAG_S = 1.0  # the closed-loop gain, phase change on bar change at this lag
GAIN_BAR_MIN_DEG, GAIN_BAR_MAX_DEG = 20.0, 120.0
LIGHT_PRE_S = 20.0  # the pre-light goal and heading, read over this before the onset
PRE_SPREAD_MAX_DEG = 45.0  # the pre-light goal is steady when its phases spread under this
DECAY_TOL = 0.1  # decayed: the lit columns' excess over their pre-light level, as a share of
LAND_S = 2.0  # the excess under the light, falls to this; the landing is the next LAND_S
APART_DEG = 45.0  # a light is classed when the site is at least this far from the pre-light goal
MIN_TOOK = 10  # a drive share needs at least this many took lights with an action read
SHAM_SITE_DEG = (90.0, -90.0)  # the push's chance: the took share with the site rotated by these
ACTION_SKIP_S = 5.0  # the action window: the light after its first ACTION_SKIP_S, walking samples
ACTION_MIN_S = 5.0  # at least this much walking in the window
WALK_MIN = 1.0  # mm/s, the code's walking threshold
SHAM_BEFORE_S = 35.0  # the shuffled light label: a sham window this long before each light
RESAMPLES = 1000
DESIGN_KEYS = (
    "JUMP_DEG", "PRE_S", "JUMP_S", "SETTLE_SHARE", "SETTLE_LAST_S", "SETTLE_MIN_DEG", "READ_S",
    "BIN_S", "MIN_FRAMES",
    "BAR_JUMP_MIN_DEG", "BAR_FRONT_DEG", "MIN_JUMPS_PER_FLY", "MIN_FLIES", "SHAM_SHIFTS_S",
    "SHAM_CLEAR_S", "ORDER_RESAMPLES", "GAIN_LAG_S", "GAIN_BAR_MIN_DEG", "GAIN_BAR_MAX_DEG",
    "LIGHT_PRE_S", "PRE_SPREAD_MAX_DEG", "DECAY_TOL", "LAND_S", "APART_DEG", "MIN_TOOK",
    "SHAM_SITE_DEG", "ACTION_SKIP_S", "ACTION_MIN_S", "WALK_MIN", "SHAM_BEFORE_S", "RESAMPLES",
    "SEED",
)  # fmt: skip
STATES = {"EPG": "60D05", "FC2": "VT065306-AD-VT029306-DBD"}
CHR, CONTROL = "VT065306-AD-VT029306-DBD-sytGC7f-Chr", "VT065306-AD-VT029306-DBD-sytGC7f"


def design() -> dict[str, Any]:
    g = globals()
    return {k: g[k] for k in DESIGN_KEYS}


def seed(*parts: object) -> int:
    key = "/".join(["fly_hold_drive", *map(str, parts)])
    return int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)


wrap, cmean = s4.wrap, s4.cmean


def rows_of(root: Path, folder: str) -> list[dict[str, str]]:
    with (root / folder / "summary.csv").open() as fh:
        return [
            {"genotype": r["genotype"], "recording": r["rec_name"], "fly": r["fly_id"]}
            for r in csv.DictReader(fh)
        ]


def load(root: Path, row: dict[str, str]) -> dict[str, Any]:
    """A recording with its phase, floor and behaviour, by the scout's reader, plus the raw
    dF/F columns and the light shares that the decay and the random axis need."""
    r = s4.recording(row, root, [])
    im = inv.table(
        root / s4.FOLDER[row["genotype"]] / row["genotype"] / f"{row['recording']}_im.h5"
    )
    if row["genotype"] == "60D05":
        cb = s4.dff(np.stack([im[f"pb_c1_roi_{j}_F"] for j in range(2, 18)], axis=1).astype(float))
        x = np.empty_like(cb)
        x[:, 0::2], x[:, 1::2] = cb[:, 8:], cb[:, :8]
    else:
        x = s4.dff(np.stack([im[f"fb_c1_roi_{j}_F"] for j in range(1, 17)], axis=1).astype(float))
    r["columns"] = x
    if row["genotype"] == "60D05":
        # the compass is read on the authors' Fourier phase (D-267), with the vector's amplitude,
        # floor and readability, and the vector phase kept beside for the consistency table
        r["vector_phase"] = r["phase"]
        r["phase"] = r["authors_phase"]
    if "stim_pos" in im:
        r["light_share"] = np.stack(
            [im[f"fb_roi_{j}_photostim"] for j in range(1, 17)], axis=1
        ).astype(float)
    # the random axis: the same columns in a fixed random order, one order per recording
    rng = np.random.default_rng(seed(row["recording"], "random axis"))
    r["random_perm"] = rng.permutation(16)
    r["random_phase"], r["random_amp"] = s4.pva(x[:, r["random_perm"]])
    r["random_readable"] = ~r["under_light"] & (r["random_amp"] >= r["floor"])
    # walking at each frame, the code's rule
    r["walking_frames"] = r["walking"] > WALK_MIN
    return r


def state_of(r: dict[str, Any], axis: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if axis == "random":
        return r["random_phase"], r["random_amp"], r["random_readable"]
    return r["phase"], r["amp"], r["readable"]


def jumps(r: dict[str, Any]) -> list[dict[str, Any]]:
    """Every jump with its 1-based index, its half, and whether the bar moved the labelled way."""
    out = []
    for k, j in enumerate(s4.jumps_of(r), start=1):
        sign = 1 if j["size"] == "+90" else -1
        ta, xs = r["abf_t"], r["abf_xstim"]
        rel = ta - j["onset"]
        before = (rel >= -PRE_S) & (rel < 0)
        during = (rel >= 0.2) & (rel < JUMP_S - 0.2)
        moved = float("nan")
        front = False
        if before.any() and during.any():
            moved = float(wrap(cmean(xs[during]) - cmean(xs[before])) * sign)
            pos = (rel >= 0) & (rel <= JUMP_S)
            front = bool(abs(cmean(xs[pos])) <= BAR_FRONT_DEG) if pos.any() else False
        half = "fit" if k % 2 else "measure"
        out.append(
            j | {"index": k, "half": half, "sign": sign, "bar_moved": moved, "bar_in_front": front}
        )
    return out


def sham_jumps(r: dict[str, Any]) -> list[dict[str, Any]]:
    """The shuffled jump labels: each jump's label moved to times with no jump, SHAM_SHIFTS_S
    earlier, inside the closed loop, a shift skipped when it lands within SHAM_CLEAR_S of a real
    jump. Each sham row carries its shift so the follow can be averaged over shifts per fly."""
    real = jumps(r)
    onsets = np.array([j["onset"] for j in real])
    out = []
    for j in real:
        for sh in SHAM_SHIFTS_S:
            t0 = j["onset"] - sh
            if np.min(np.abs(onsets - t0)) < SHAM_CLEAR_S:
                continue
            out.append(j | {"onset": t0, "sham": True, "shift_s": sh})
    return out


def displacement_curve(r: dict[str, Any], j: dict[str, Any], axis: str) -> list[float]:
    """The state's signed displacement from its pre-jump read, in bins of BIN_S over the jump."""
    ph, _, ok = state_of(r, axis)
    rel = r["t"] - j["onset"]
    b = ok & (rel >= -PRE_S) & (rel < 0)
    if b.sum() < MIN_FRAMES:
        return []
    pre = cmean(ph[b])
    out = []
    for lo in np.arange(0.0, JUMP_S, BIN_S):
        m = ok & (rel >= lo) & (rel < lo + BIN_S)
        out.append(signed_displacement(cmean(ph[m]) - pre, j["sign"]) if m.any() else float("nan"))
    return out


def settle_time(curves: list[list[float]]) -> dict[str, Any]:
    """The settling time from the fit half: the first bin whose median displacement reaches
    SETTLE_SHARE of the median over the jump's last SETTLE_LAST_S. A state is settled when that
    value exceeds the median over the SETTLE_LAST_S before by at most 1 - SETTLE_SHARE of itself,
    or when the state moved under SETTLE_MIN_DEG in all. An unsettled state's follow is a lower
    bound and its hold an upper bound, and the recipe says so (twin_settle_lag)."""
    arr = np.array([c for c in curves if c], dtype=float)
    bins = np.arange(0.0, JUMP_S, BIN_S)
    med = np.nanmedian(arr, axis=0)
    last = med[bins >= JUMP_S - SETTLE_LAST_S]
    final = float(np.nanmean(last))
    target = SETTLE_SHARE * final
    hit = np.flatnonzero(med >= target) if target > 0 else np.array([], dtype=int)
    settle = float(bins[hit[0]]) if hit.size else float(JUMP_S - SETTLE_LAST_S)
    before = med[(bins >= JUMP_S - 2 * SETTLE_LAST_S) & (bins < JUMP_S - SETTLE_LAST_S)]
    rise = float(final - np.nanmean(before)) if np.isfinite(before).any() else 0.0
    settled = not (final >= SETTLE_MIN_DEG and rise > (1 - SETTLE_SHARE) * final)
    return {
        "settle_s": settle,
        "settled": bool(settled),
        "last_rise_deg": rise,
        "final_deg": final,
        "bins_s": bins.tolist(),
        "median_by_bin": med.tolist(),
        "mean_by_bin": np.nanmean(arr, axis=0).tolist(),
        "jumps": int(arr.shape[0]),
        "target_deg": target,
    }


def read_noise(r: dict[str, Any], axis: str) -> float:
    """R, the read noise, from lag-1 differences on readable frames outside every jump window."""
    ph, _, ok = state_of(r, axis)
    t = r["t"]
    away = np.ones(t.size, dtype=bool)
    for j in jumps(r):
        away &= ~((t >= j["onset"] - 5) & (t < j["onset"] + 10))
    for li in r.get("lights", []):
        away &= ~((t >= t[li["start"]] - 5) & (t < t[min(li["end"], t.size - 1)] + 40))
    m = ok[:-1] & ok[1:] & away[:-1] & away[1:]
    d = wrap(ph[1:][m] - ph[:-1][m])
    return float(np.var(d) / 2) if d.size >= 20 else float("nan")


def closed_loop_gain(r: dict[str, Any], axis: str) -> dict[str, Any]:
    """The state's change per degree of bar change at GAIN_LAG_S in closed loop, fit frames
    outside the jumps, walking, bar changes between GAIN_BAR_MIN_DEG and GAIN_BAR_MAX_DEG."""
    ph, _, ok = state_of(r, axis)
    t, bar, walk = r["t"], r["bar"], r["walking_frames"]
    lag = max(1, round(GAIN_LAG_S / r["dt"]))
    away = np.ones(t.size, dtype=bool)
    for j in jumps(r):
        away &= ~((t >= j["onset"] - 5) & (t < j["onset"] + 10))
    i = np.arange(t.size - lag)
    m = ok[i] & ok[i + lag] & away[i] & away[i + lag] & walk[i] & np.isfinite(bar[i])
    m &= np.isfinite(bar[i + lag])
    db = wrap(bar[i + lag] - bar[i])
    dp = wrap(ph[i + lag] - ph[i])
    sel = m & (np.abs(db) >= GAIN_BAR_MIN_DEG) & (np.abs(db) <= GAIN_BAR_MAX_DEG)
    if sel.sum() < 20:
        return {"gain": float("nan"), "pairs": int(sel.sum())}
    g = float(np.sum(db[sel] * dp[sel]) / np.sum(db[sel] ** 2))
    return {"gain": g, "pairs": int(sel.sum())}


def follow_of(r: dict[str, Any], j: dict[str, Any], axis: str, settle_s: float) -> dict[str, Any]:
    """One jump's follow share: the state's settled displacement in the jump's direction over
    JUMP_DEG, read over the open loop's last READ_S or from the settling time if that is later,
    with the read windows' frame counts. The pre-jump read ends a frame before the onset, so the
    frame that holds the onset counts on neither side (twin_full_follow)."""
    ph, _, ok = state_of(r, axis)
    rel = r["t"] - j["onset"]
    dt = float(np.median(np.diff(r["t"])))
    b = ok & (rel >= -PRE_S) & (rel < -dt)
    a = ok & (rel >= max(settle_s, JUMP_S - READ_S)) & (rel < JUMP_S)
    row: dict[str, Any] = {
        "fly": r["fly"], "recording": r["recording"], "index": j["index"], "half": j["half"],
        "size": j["size"], "sham": bool(j.get("sham", False)), "bar_moved_deg": j["bar_moved"],
        "n_before": int(b.sum()), "n_after": int(a.sum()),
    }  # fmt: skip
    label_ok = j.get("sham", False) or (
        np.isfinite(j["bar_moved"]) and j["bar_moved"] >= BAR_JUMP_MIN_DEG and j["bar_in_front"]
    )
    row["readable"] = bool(b.sum() >= MIN_FRAMES and a.sum() >= MIN_FRAMES and label_ok)
    if row["readable"]:
        d = signed_displacement(cmean(ph[a]) - cmean(ph[b]), j["sign"])
        row |= {"displacement_deg": d, "follow": d / JUMP_DEG}
    return row


def signed_displacement(raw: float, sign: float) -> float:
    """A displacement in the jump's direction, wrapped about half the jump: the range is then
    -1.5 to 2.5 jumps, so a near-full follower and a non-follower are both read without the
    bias that wrapping about 0 gives a spread of displacements (twin_full_follow)."""
    return float(wrap(wrap(raw) * sign - JUMP_DEG / 2) + JUMP_DEG / 2)


def boot_mean(per_fly: dict[str, float], rng: np.random.Generator) -> dict[str, Any]:
    """The mean over flies of each fly's value, with a bootstrap interval over flies."""
    flies = sorted(per_fly)
    vals = np.array([per_fly[f] for f in flies], dtype=float)
    vals = vals[np.isfinite(vals)]
    if vals.size < MIN_FLIES:
        return {
            "mean": float(vals.mean()) if vals.size else float("nan"),
            "interval": [float("nan"), float("nan")], "flies": int(vals.size),
            "per_fly": {f: float(per_fly[f]) for f in flies},
            "not_measurable": f"under {MIN_FLIES} flies",
        }  # fmt: skip
    draws = [float(np.mean(rng.choice(vals, vals.size))) for _ in range(RESAMPLES)]
    return {
        "mean": float(vals.mean()),
        "interval": np.percentile(draws, [2.5, 97.5]).tolist(),
        "flies": int(vals.size),
        "per_fly": {f: float(per_fly[f]) for f in flies},
    }


def hold_numbers(
    recs: list[dict[str, Any]], axis: str, settle_s: float, rng: np.random.Generator, sham: bool
) -> dict[str, Any]:
    """The follow and hold shares on the measure half, pooled per fly then over flies."""
    rows = []
    for r in recs:
        for j in sham_jumps(r) if sham else jumps(r):
            if j["half"] == "measure":
                rows.append(follow_of(r, j, axis, settle_s))
    per_fly: dict[str, list[float]] = {}
    for x in rows:
        if x["readable"]:
            per_fly.setdefault(x["fly"], []).append(x["follow"])
    # a sham fly's value is its mean over shifts of the mean over jumps at that shift, and a
    # fly enters with at least MIN_JUMPS_PER_FLY readable jumps, sham rows counted alike so the
    # same flies tend to enter the real and the sham number (twin_nothing_moves)
    need = MIN_JUMPS_PER_FLY
    fly_means = {f: float(np.mean(v)) for f, v in per_fly.items() if len(v) >= need}
    follow = boot_mean(fly_means, rng)
    hold = {
        "mean": 1 - follow["mean"],
        "interval": [1 - follow["interval"][1], 1 - follow["interval"][0]],
    }
    return {
        "axis": axis, "sham": sham, "settle_s": settle_s, "jumps": len(rows),
        "readable": sum(x["readable"] for x in rows), "follow": follow, "hold": hold, "rows": rows,
        "flies_dropped_under_min_jumps": sorted(set(per_fly) - set(fly_means), key=int),
    }  # fmt: skip


def admission(
    real: dict[str, Any], sham: dict[str, Any], rng: np.random.Generator
) -> dict[str, Any]:
    """The admission test (T11): per fly the real follow less the sham follow, bootstrap over
    flies. A state is placed on the plot only when the interval lies above 0, that is, when the
    conflicting input moved it. A state nothing moved has no hold share."""
    a, b = real["follow"].get("per_fly", {}), sham["follow"].get("per_fly", {})
    out = boot_mean({f: a[f] - b[f] for f in a if f in b}, rng)
    return {
        "mean": out["mean"], "interval": out["interval"], "flies": out["flies"],
        "admitted": bool(out["flies"] >= MIN_FLIES and out["interval"][0] > 0),
    }  # fmt: skip


def ordering(goal: dict[str, Any], compass: dict[str, Any], name: str) -> dict[str, Any]:
    """The ordering rule (T14): the interval of the difference of the two follow shares over
    flies, the compass's less the goal's, resampling flies within each population at
    ORDER_RESAMPLES with its own seed. The goal sits above the compass on hold when the lower
    end lies above 0. Non-overlap of the two hold intervals is reported beside and decides
    nothing."""
    g = np.array(list(goal["follow"].get("per_fly", {}).values()), dtype=float)
    c = np.array(list(compass["follow"].get("per_fly", {}).values()), dtype=float)
    g, c = g[np.isfinite(g)], c[np.isfinite(c)]
    if g.size < MIN_FLIES or c.size < MIN_FLIES:
        return {"ordered": False, "not_measurable": f"under {MIN_FLIES} flies"}
    rng = np.random.default_rng(seed("ordering", name))
    draws = np.array(
        [
            np.mean(rng.choice(c, c.size)) - np.mean(rng.choice(g, g.size))
            for _ in range(ORDER_RESAMPLES)
        ]
    )
    lo, hi = np.percentile(draws, [2.5, 97.5])
    disjoint = goal["hold"]["interval"][0] > compass["hold"]["interval"][1]
    return {
        "difference": float(c.mean() - g.mean()), "interval": [float(lo), float(hi)],
        "ordered": bool(lo > 0), "hold_intervals_disjoint": bool(disjoint),
    }  # fmt: skip


def lights(r: dict[str, Any]) -> list[dict[str, Any]]:
    """Every light with its 1-based index and its half, by pairs so each half holds both sites:
    lights 1, 2, 5, 6, 9 and 10 fit, 3, 4, 7 and 8 measure."""
    return [
        li | {"index": k, "half": "fit" if (k - 1) % 4 < 2 else "measure"}
        for k, li in enumerate(r["lights"], start=1)
    ]


def excess_curve(r: dict[str, Any], li: dict[str, Any]) -> list[float]:
    """The lit columns' dF/F after the light's end, as a share of their excess under the light
    over their pre-light level, frame by frame."""
    x, share, t = r["columns"], r["light_share"], r["t"]
    s, e = li["start"], li["end"]
    lit = share[s:e].mean(axis=0) > 0
    pre_m = (t >= t[s] - LIGHT_PRE_S) & (t < t[s])
    if not pre_m.any() or not lit.any():
        return []
    pre = float(x[pre_m][:, lit].mean())
    under = float(x[e - 5 : e][:, lit].mean())
    if under - pre <= 0:
        return []
    return [
        float((x[e + i][lit].mean() - pre) / (under - pre)) for i in range(20) if e + i < t.size
    ]


def decay_frames(curves: list[list[float]]) -> dict[str, Any]:
    """The decay time from the fit half: the first frame after a light's end at which the median
    excess share is at or under DECAY_TOL."""
    n = min(len(c) for c in curves if c)
    arr = np.array([c[:n] for c in curves if c], dtype=float)
    med = np.nanmedian(arr, axis=0)
    hit = np.flatnonzero(med <= DECAY_TOL)
    return {
        "decay_frames": int(hit[0]) if hit.size else n,
        "median_by_frame": med.tolist(),
        "lights": int(arr.shape[0]),
    }


def light_offset(r: dict[str, Any], half: str) -> float:
    """The phase-to-bar offset, the code's rule, on walking frames of the given half's
    inter-light windows (the 20 s before each of that half's lights)."""
    t, ph, bar, ok = r["t"], r["phase"], r["bar"], r["readable"]
    m = np.zeros(t.size, dtype=bool)
    for li in lights(r):
        if li["half"] == half:
            m |= (t >= t[li["start"]] - LIGHT_PRE_S) & (t < t[li["start"]])
    m &= ok & r["walking_frames"] & (bar > -135) & (bar < 135)
    return cmean(wrap(ph[m] - bar[m])) if m.sum() >= 10 else float("nan")


def drive_of(
    r: dict[str, Any],
    li: dict[str, Any],
    *,
    axis: str,
    decay: int,
    rr: float,
    offset: float,
    sham: bool = False,
) -> dict[str, Any]:
    """One light's reading: the pre-light goal and heading, the landing after the decay, whether
    the push took, and the share of the heading that followed the written site."""
    ph, amp, ok = state_of(r, axis)
    t, dt, bar, walk = r["t"], r["dt"], r["bar"], r["walking_frames"]
    s, e = li["start"], li["end"]
    t_on, t_off = t[s], t[min(e, t.size - 1)]
    if sham:
        t_on, t_off = t_on - SHAM_BEFORE_S, t_on - SHAM_BEFORE_S + (t_off - t[s])
        s = int(np.searchsorted(t, t_on))
        e = int(np.searchsorted(t, t_off))
    band = min(1.96 * np.sqrt(rr), APART_DEG)
    pre_m = ok & (t >= t_on - LIGHT_PRE_S) & (t < t_on)
    pre_h = walk & (t >= t_on - LIGHT_PRE_S) & (t < t_on) & np.isfinite(bar)
    land_frames = max(MIN_FRAMES, round(LAND_S / dt))
    land_m = ok & (np.arange(t.size) >= e + decay) & (np.arange(t.size) < e + decay + land_frames)
    act = walk & (t >= t_on + ACTION_SKIP_S) & (t < t_off) & np.isfinite(bar)
    row: dict[str, Any] = {
        "fly": r["fly"], "recording": r["recording"], "index": li["index"], "half": li["half"],
        "site": li["site"], "site_deg": li["site_deg"], "sham": sham, "R": rr,
        "n_pre": int(pre_m.sum()), "n_land": int(land_m.sum()), "walk_s": float(act.sum() * dt),
    }  # fmt: skip
    if pre_m.sum() < MIN_FRAMES or pre_h.sum() < 10:
        return row | {"classed": False, "why": "no pre-light read"}
    pre = cmean(ph[pre_m])
    spread = s4.csd(ph[pre_m])
    h0 = cmean(bar[pre_h])
    apart = float(wrap(li["site_deg"] - pre))
    row |= {
        "pre_deg": pre, "pre_spread_deg": spread, "pre_to_site_deg": apart, "heading_pre_deg": h0,
    }  # fmt: skip
    if not np.isfinite(spread) or spread > PRE_SPREAD_MAX_DEG:
        return row | {"classed": False, "why": "pre-light goal not steady"}
    if abs(apart) < APART_DEG:
        return row | {"classed": False, "why": "site within APART_DEG of the pre-light goal"}
    row["classed"] = True
    if land_m.sum() >= MIN_FRAMES:
        land = cmean(ph[land_m])
        lo, hi = r.get("amp_range", (float("-inf"), float("inf")))
        row |= {
            "landing_deg": land,
            "landing_vs_site": float(wrap(land - li["site_deg"])),
            "landing_share": float(wrap(land - pre) / apart),
            "amp_land": float(amp[land_m].mean()),
            "amp_in_pre_range": bool(lo <= amp[land_m].mean() <= hi),
        }
        row["took"] = bool(abs(row["landing_vs_site"]) <= band and row["amp_in_pre_range"])
    else:
        row["took"] = False
        row["why"] = "landing unreadable"
    if act.sum() * dt >= ACTION_MIN_S and np.isfinite(offset):
        site_h = wrap(li["site_deg"] - offset)
        h1 = cmean(bar[act])
        denom = float(wrap(site_h - h0))
        row |= {
            "site_heading_deg": float(site_h),
            "heading_during_deg": h1,
            "heading_share": float(wrap(h1 - h0) / denom) if abs(denom) >= APART_DEG else None,
        }
    return row


def drive_numbers(
    recs: list[dict[str, Any]],
    *,
    axis: str,
    decay: int,
    noise: dict[str, float],
    offsets: dict[str, float],
    rng: np.random.Generator,
    sham: bool,
) -> dict[str, Any]:
    rows = []
    rotated = []
    for r in recs:
        amp_range(r)
        for li in lights(r):
            if li["half"] != "measure":
                continue
            kw: dict[str, Any] = {
                "axis": axis, "decay": decay, "rr": noise[r["fly"]],
                "offset": offsets[r["recording"]], "sham": sham,
            }  # fmt: skip
            rows.append(drive_of(r, li, **kw))
            for d in SHAM_SITE_DEG:
                rotated.append(
                    drive_of(r, li | {"site_deg": float(wrap(li["site_deg"] + d))}, **kw)
                )
    push = push_admission(rows, rotated, rng)
    took = [x for x in rows if x.get("took") and x.get("heading_share") is not None]
    per_fly: dict[str, list[float]] = {}
    for x in took:
        per_fly.setdefault(x["fly"], []).append(x["heading_share"])
    raw = boot_mean({f: float(np.mean(v)) for f, v in per_fly.items()}, rng)
    why = []
    if len(took) < MIN_TOOK:
        why.append(f"under {MIN_TOOK} took lights with an action read")
    if not push["admitted"]:
        why.append("the push did not take above the rotated sites")
    if why:
        raw = raw | {"not_measurable": ", ".join(why)}
    classed = [x for x in rows if x.get("classed") and x.get("heading_share") is not None]
    all_fly: dict[str, list[float]] = {}
    for x in classed:
        all_fly.setdefault(x["fly"], []).append(x["heading_share"])
    return {
        "axis": axis, "sham": sham, "decay_frames": decay, "lights": len(rows),
        "classed": sum(bool(x.get("classed")) for x in rows),
        "landing_readable": sum("landing_deg" in x for x in rows),
        "took": sum(bool(x.get("took")) for x in rows),
        "took_with_action": len(took),
        "push": push,
        "heading_share_took": raw,
        "heading_share_classed": boot_mean({f: float(np.mean(v)) for f, v in all_fly.items()}, rng),
        "rows": rows,
    }  # fmt: skip


def push_admission(
    rows: list[dict[str, Any]], rotated: list[dict[str, Any]], rng: np.random.Generator
) -> dict[str, Any]:
    """Whether the push took above chance (twin_light_only): per fly the share of readable
    landings within the band of the written site, less the same share with the site rotated by
    each SHAM_SITE_DEG, with a bootstrap interval over flies. A landing within the band of a
    rotated site is a chance landing, and the drive share reads only when the real share lies
    above it."""
    real: dict[str, list[float]] = {}
    for x in rows:
        if "landing_vs_site" in x:
            real.setdefault(x["fly"], []).append(float(bool(x.get("took"))))
    rot: dict[str, list[float]] = {}
    for x in rotated:
        if "landing_vs_site" in x:
            rot.setdefault(x["fly"], []).append(float(bool(x.get("took"))))
    flies = sorted(set(real) & set(rot))
    out = boot_mean({f: float(np.mean(real[f]) - np.mean(rot[f])) for f in flies}, rng)
    n_real = sum(len(v) for v in real.values())
    n_rot = sum(len(v) for v in rot.values())
    return {
        "took_share": float(sum(map(sum, real.values())) / n_real) if n_real else float("nan"),
        "rotated_took_share": float(sum(map(sum, rot.values())) / n_rot) if n_rot else float("nan"),
        "landings": n_real,
        "rotated_landings": n_rot,
        "difference": drop(out),
        "flies": len(flies),
        "admitted": bool(len(flies) >= MIN_FLIES and out["interval"][0] > 0),
    }


def amp_range(r: dict[str, Any]) -> tuple[float, float]:
    """The recording's amplitude range, the central 95% of its readable frames outside every
    light and its 30 s after, for the landing's amplitude check (T17)."""
    if "amp_range" not in r:
        t, ok = r["t"], r["readable"].copy()
        for li in r.get("lights", []):
            ok &= ~((t >= t[li["start"]] - 5) & (t < t[min(li["end"], t.size - 1)] + 30))
        a = r["amp"][ok]
        r["amp_range"] = (
            (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5)))
            if a.size >= 10
            else (float("-inf"), float("inf"))
        )
    return tuple(r["amp_range"])


def rescale(
    raw: dict[str, Any], chance: float, sham: dict[str, Any] | None = None
) -> dict[str, Any]:
    """The drive share: the heading share rescaled so chance is 0, chance clipped at 0 from
    below and not measurable at 0.8 or above. With `sham` given, the interval comes from a joint
    bootstrap over flies that resamples the same flies for the numerator and for chance."""
    chance = max(0.0, chance) if np.isfinite(chance) else chance
    if not np.isfinite(chance) or chance >= 0.8 or "not_measurable" in raw:
        why = raw.get("not_measurable", "chance at 0.8 or above, or no reading")
        return {
            "mean": float("nan"), "interval": [float("nan")] * 2, "chance": chance,
            "not_measurable": why,
        }  # fmt: skip

    def f(v: float, ch: float) -> float:
        return float((v - ch) / (1 - ch))

    out: dict[str, Any] = {"mean": f(raw["mean"], chance), "chance": chance}
    a, b = raw.get("per_fly", {}), (sham or {}).get("per_fly", {})
    flies = sorted(set(a) & set(b))
    if sham is not None and len(flies) >= MIN_FLIES:
        rng = np.random.default_rng(seed("drive share", "joint"))
        av = np.array([a[x] for x in flies])
        bv = np.array([b[x] for x in flies])
        draws = []
        for _ in range(RESAMPLES):
            idx = rng.integers(0, len(flies), len(flies))
            ch = max(0.0, float(bv[idx].mean()))
            draws.append(f(float(av[idx].mean()), ch) if ch < 1 else float("nan"))
        out["interval"] = np.nanpercentile(draws, [2.5, 97.5]).tolist()
        out["joint_bootstrap_flies"] = len(flies)
    else:
        out["interval"] = [f(raw["interval"][0], chance), f(raw["interval"][1], chance)]
    return out


def run(root: Path) -> dict[str, Any]:
    res: dict[str, Any] = {"design": design(), "states": {}, "drive": {}}
    # the jumps: EPG and FC2 flies, each state on its own recordings
    for name, g in STATES.items():
        recs = [load(root, row) for row in rows_of(root, "EPG_FC2_imaging") if row["genotype"] == g]
        out: dict[str, Any] = {
            "flies": sorted({r["fly"] for r in recs}, key=int),
            "recordings": len(recs),
        }
        for axis in ("state", "random"):
            rng = np.random.default_rng(seed("hold", name, axis))
            fit_curves = [
                displacement_curve(r, j, axis) for r in recs for j in jumps(r) if j["half"] == "fit"
            ]
            st = settle_time(fit_curves)
            per_rec_noise = {r["recording"]: read_noise(r, axis) for r in recs}
            gains = {r["recording"]: closed_loop_gain(r, axis) for r in recs}
            per_fly_gain: dict[str, list[float]] = {}
            for r in recs:
                if np.isfinite(gains[r["recording"]]["gain"]):
                    per_fly_gain.setdefault(r["fly"], []).append(gains[r["recording"]]["gain"])
            gain = boot_mean({f: float(np.mean(v)) for f, v in per_fly_gain.items()}, rng)
            measured = hold_numbers(recs, axis, st["settle_s"], rng, sham=False)
            shuffled = hold_numbers(recs, axis, st["settle_s"], rng, sham=True)
            if not st["settled"]:
                still = "the state was still moving at the open loop's end"
                measured["follow"]["bound"] = f"lower bound, {still}"
                measured["hold"]["bound"] = f"upper bound, {still}"
            # the alternative denominator, 90° times the closed-loop gain, reported for every
            # state and read on none: the law is tested on the 90° denominator, which measures
            # coupling to the scene, and the protocol says so (T2)
            fm = measured["follow"]
            alt: dict[str, Any] = {"reported_not_tested": True}
            if np.isfinite(gain["mean"]) and gain["mean"] > 0 and np.isfinite(fm["mean"]):
                alt |= {
                    "mean": fm["mean"] / gain["mean"],
                    "interval": [v / gain["mean"] for v in fm["interval"]],
                    "denominator_deg": JUMP_DEG * gain["mean"],
                }
            out[axis] = {
                "settle": st, "read_noise_per_recording": per_rec_noise, "closed_loop_gain": gain,
                "measured": measured, "shuffled_labels": shuffled,
                "admission": admission(measured, shuffled, rng),
                "follow_against_closed_loop_gain": alt,
            }  # fmt: skip
        res["states"][name] = out
    res["ordering_on_hold"] = ordering(
        res["states"]["FC2"]["state"]["measured"],
        res["states"]["EPG"]["state"]["measured"],
        "FC2 EPG",
    )
    # the lights: CsChrimson flies, with the control flies beside
    chr_recs = [
        load(root, row) for row in rows_of(root, "FC2_stimulation") if row["genotype"] == CHR
    ]
    ctl_recs = [
        load(root, row) for row in rows_of(root, "FC2_stimulation") if row["genotype"] == CONTROL
    ]
    dec = decay_frames(
        [excess_curve(r, li) for r in chr_recs for li in lights(r) if li["half"] == "fit"]
    )
    noise: dict[str, dict[str, float]] = {}
    for axis in ("state", "random"):
        per_fly: dict[str, list[float]] = {}
        for r in chr_recs + ctl_recs:
            v = read_noise(r, axis)
            if np.isfinite(v):
                per_fly.setdefault(r["fly"], []).append(v)
        noise[axis] = {f: float(np.mean(v)) for f, v in per_fly.items()}
        # a fly with no readable noise takes the population median, as the scout did
        pop = float(np.median(list(noise[axis].values())))
        for r in chr_recs + ctl_recs:
            noise[axis].setdefault(r["fly"], pop)
    offsets = {r["recording"]: light_offset(r, "fit") for r in chr_recs + ctl_recs}
    d: dict[str, Any] = {"decay": dec, "offsets": offsets, "read_noise_per_fly": noise}
    for axis in ("state", "random"):
        rng = np.random.default_rng(seed("drive", axis))
        kw: dict[str, Any] = {
            "axis": axis,
            "decay": dec["decay_frames"],
            "noise": noise[axis],
            "offsets": offsets,
            "rng": rng,
        }
        real = drive_numbers(chr_recs, sham=False, **kw)
        sham = drive_numbers(chr_recs, sham=True, **kw)
        ctl = drive_numbers(ctl_recs, sham=False, **kw)
        chance = sham["heading_share_classed"]["mean"]
        d[axis] = {
            "chr": real, "chr_sham": sham, "control": ctl,
            "drive_share": rescale(
                real["heading_share_took"], chance, sham["heading_share_classed"]
            ) | {"lower_bound": True},
            "drive_share_chance_from_controls": rescale(
                real["heading_share_took"], ctl["heading_share_classed"]["mean"]
            ),
            "clamped_heading_share_classed": rescale(
                real["heading_share_classed"], chance, sham["heading_share_classed"]
            ) | {"described_only": "the drive of clamped activity under the light, not the law's"},
        }  # fmt: skip
    res["drive"] = d
    res["flies"] = {
        "chr": sorted({r["fly"] for r in chr_recs}, key=int),
        "control": sorted({r["fly"] for r in ctl_recs}, key=int),
    }
    return res


def drop(d: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in d.items() if k != "per_fly"}


def summary(res: dict[str, Any]) -> dict[str, Any]:
    """The numbers alone, without the per-jump and per-light rows."""
    s: dict[str, Any] = {"design": res["design"], "states": {}, "drive": {}}
    for name, st in res["states"].items():
        s["states"][name] = {"flies": st["flies"], "recordings": st["recordings"]}
        for axis in ("state", "random"):
            a = st[axis]
            s["states"][name][axis] = {
                "settle_s": a["settle"]["settle_s"],
                "settled": a["settle"]["settled"],
                "settle_last_rise_deg": a["settle"]["last_rise_deg"],
                "settle_median_by_bin": a["settle"]["median_by_bin"],
                "closed_loop_gain": drop(a["closed_loop_gain"]),
                "jumps": a["measured"]["jumps"],
                "readable": a["measured"]["readable"],
                "follow": drop(a["measured"]["follow"]),
                "hold": a["measured"]["hold"],
                "shuffled_follow": drop(a["shuffled_labels"]["follow"]),
                "shuffled_hold": a["shuffled_labels"]["hold"],
                "admission": a["admission"],
                "follow_against_closed_loop_gain": a["follow_against_closed_loop_gain"],
                "flies_dropped_under_min_jumps": a["measured"]["flies_dropped_under_min_jumps"],
            }  # fmt: skip
    s["ordering_on_hold"] = res["ordering_on_hold"]
    d = res["drive"]
    s["drive"]["decay_frames"] = d["decay"]["decay_frames"]
    s["drive"]["decay_median_by_frame"] = d["decay"]["median_by_frame"]
    for axis in ("state", "random"):
        a = d[axis]
        s["drive"][axis] = {
            k: {kk: vv for kk, vv in a[k].items() if kk != "rows"}
            for k in ("chr", "chr_sham", "control")
        }
        for k in ("chr", "chr_sham", "control"):
            for kk in ("heading_share_took", "heading_share_classed"):
                s["drive"][axis][k][kk] = {x: y for x, y in a[k][kk].items() if x != "per_fly"}
        s["drive"][axis]["drive_share"] = a["drive_share"]
        s["drive"][axis]["drive_share_chance_from_controls"] = a["drive_share_chance_from_controls"]
        s["drive"][axis]["clamped_heading_share_classed"] = a["clamped_heading_share_classed"]
    return s


def write(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        gzip.compress((json.dumps(obj, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )


def figure(summary_path: Path, png: Path) -> None:
    """The law's plot for the fly: the hold share across, the drive share up, every state
    marked, the labelled goal named, intervals as bars, unreadable states in the margin."""
    s = json.loads(summary_path.read_text())
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    pts = []
    margin = []
    for name, label in (("FC2", "FC2 goal bump (the labelled goal)"), ("EPG", "EPG compass bump")):
        st = s["states"][name]["state"]
        if not st["admission"]["admitted"]:
            margin.append(f"{label}: not admitted, the jump did not move it beyond its sham")
            continue
        h = float(np.clip(st["hold"]["mean"], 0, 1))
        hi = [float(np.clip(v, 0, 1)) for v in st["hold"]["interval"]]
        d = s["drive"]["state"]["drive_share"] if name == "FC2" else None
        if d is not None and np.isfinite(d["mean"]):
            y, yi = d["mean"], d["interval"]
        else:
            y, yi = -0.15, [-0.15, -0.15]
        pts.append((name, label, h, hi, y, yi, d is not None and np.isfinite(d["mean"])))
    for k, note in enumerate(margin):
        ax.annotate(
            note, (0.02, 0.88 - 0.06 * k), xycoords="axes fraction", fontsize=8.5, color="gray"
        )
    for name, label, h, hi, y, yi, has in pts:
        ax.errorbar(
            [h], [y], xerr=[[h - hi[0]], [hi[1] - h]], yerr=[[y - yi[0]], [yi[1] - y]],
            fmt="o", ms=9, capsize=4, color="#1f5f8b" if name == "FC2" else "#b5651d",
        )  # fmt: skip
        why = (
            "no light on the compass in the deposit"
            if name == "EPG"
            else "drive share not readable"
        )
        note = label if has else f"{label},\n{why}"
        dy = 14 if name == "FC2" else -30
        ax.annotate(
            note, (h, y), xytext=(0, dy), textcoords="offset points", fontsize=8.5, ha="center"
        )
    ra = s["states"]["FC2"]["random"]
    ax.annotate(
        f"random axis: {ra['readable']} of {ra['jumps']} jumps readable, placed nowhere",
        (0.02, 0.95), xycoords="axes fraction", fontsize=9, color="gray",
    )  # fmt: skip
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.set_xlim(0, 1.05)
    ax.set_ylim(-0.4, 1.05)
    ax.set_xlabel("hold share, 1 minus the follow share under a 90° bar jump", fontsize=9)
    ax.set_ylabel("drive share under light on the goal cells, lower bound, chance at 0", fontsize=9)
    ax.set_title(
        "Mussells Pires 2024, read data, exploratory\nbelow the dotted line: no reading",
        fontsize=10,
    )
    ax.grid(alpha=0.3)
    fig.tight_layout()
    png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png, dpi=150)
    plt.close(fig)


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "figure":
        figure(Path(argv[1]), Path(argv[2]))
        return 0
    if len(argv) < 2 or argv[0] != "numbers":
        print(__doc__)
        return 2
    root = Path(argv[1])
    out = Path(argv[2]) if len(argv) > 2 else OUT
    res = run(root)
    write(out / "numbers.json.gz", res)
    s = summary(res)
    (out / "numbers_summary.json").write_text(json.dumps(s, indent=1, default=float) + "\n")
    print(json.dumps(s, indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
