"""M5's readers (`prereg/bio_measure_m5_v2.md`, D-338): the held state each fly dataset gives M5's
estimator, written from the scouts' own functions and M5's record before any declared file is read.

The held state is the compass's offset to the scene, read once a volume, with unreadable volumes
kept as NaN in place. Each reader returns its stretches, the reads between which M5 forms pairs, and
stops with a `FormatError` before it computes anything when a field or a count differs from what
the authors' code and M5's record set.

Kim 2017 visual shifting, M1: each session's `*_compact.mat`, written by the authors'
`da_BUMP05_preprocess_20160522.m`. Volumes, phase, amplitude and floor are D-273's, as the scout
read the visual-environment sessions of the same zip (`scout_kim2017_step4.visual_session`): one
frame a volume, the frame that closes it, D-266's normalised vector on raw F, and the floor at the
95th percentile of the vector's length over the session's volumes with each volume's ROIs shuffled.
The bar is the authors' `Bar_pos_estimate` at the code's 88 positions to 360 degrees, its circular
mean over the behaviour samples that a volume's frames span. The offset is the bump's angle less
the bar's, the bump's angle being the vector's angle with its sign flipped, as Kim 2019's authors
flip it, a sign checked on read flies (`m5_reader_checks.py`). A stretch is the volumes that lie
wholly inside a jump trial, end before the jump's first frame and start no more than 5 s before it.

Kim 2019 OFFSET10, M3: each session's `*_for_R.mat`, read by the scout's `load` and `volumes`, the
offset as the scout reads it, phase less the scene's angle. A stretch is one of the eight showings
of a scene, the volumes whose frames all lie between its 2nd s and its end, the single bar's
showing left out.

    from m5_readers import k17_shifting, k19_offset10
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_kim2017_step4 as k17
import scout_kim2019_step4 as k19

#: M1, M5's record: the 5 s of closed loop before each of a fly's 64 jumps, 80 trials in all.
K17_STRETCH_S, K17_JUMPS, K17_TRIALS = 5.0, 64, 80
#: The pattern's x positions, which the authors' code maps to 360 degrees.
K17_POSITIONS = 88
#: M3, M5's record: 18 trials, eight showings of a scene read from each one's 2nd s, a single bar.
K19_TRIALS, K19_SHOWINGS, K19_FROM_S, K19_BAR = 18, 8, 1.0, "one_bar"
#: The held-offset check (v2): a stretch's mean needs this many readable volumes.
MIN_READABLE = 10


class FormatError(ValueError):
    """A field the reader names is missing, or a count differs from the record. The reader stops
    before it computes anything."""


def need(obj: Any, *fields: str) -> None:
    missing = [f for f in fields if not hasattr(obj, f)]
    if missing:
        raise FormatError(f"missing {', '.join(missing)}")


def bar_deg(pos: np.ndarray) -> np.ndarray:
    """The authors' bar position in the pattern's pixels, wrapped to +-44, in degrees."""
    p = np.mod(np.asarray(pos, dtype=float), K17_POSITIONS)
    p[p > K17_POSITIONS / 2] -= K17_POSITIONS
    return np.asarray(p / K17_POSITIONS * 360.0)


def span_mean(bt: np.ndarray, ang: np.ndarray, t0: np.ndarray, t1: np.ndarray) -> np.ndarray:
    """The circular mean of an angle sampled at times bt over each span from t0 to t1."""
    a = np.deg2rad(ang)
    cs = np.concatenate([[0.0], np.cumsum(np.cos(a))])
    sn = np.concatenate([[0.0], np.cumsum(np.sin(a))])
    lo, hi = np.searchsorted(bt, t0), np.searchsorted(bt, t1)
    out = np.rad2deg(np.arctan2(sn[hi] - sn[lo], cs[hi] - cs[lo]))
    out[hi <= lo] = np.nan
    return np.asarray(out)


# Kim 2017.


def k17_volumes(r: Any, key: str) -> dict[str, Any]:
    """D-273's read of a whole-session compact file: phase, amplitude and floor per volume."""
    need(r, "FFF", "meta_data", "event_idx")
    need(r.FFF, "F")
    need(r.meta_data, "TP_info")
    need(r.meta_data.TP_info, "n_frames", "n_volumes")
    need(r.event_idx, "TP_frame_time")
    f = np.asarray(r.FFF.F, dtype=float)
    if f.ndim != 2 or f.shape[0] != len(k17.ANG):
        raise FormatError(f"F is {f.shape}, not {len(k17.ANG)} ROIs by frames")
    ti = r.meta_data.TP_info
    fpv = round(int(ti.n_frames) / int(ti.n_volumes))
    v, vf, vl = k17.volumes(f, fpv)
    x = k17.dff(v)
    ph, amp = k17.pva(x)
    fl = k17.floor_of(x, np.random.default_rng(k17.seed("floor", key)))
    tt = np.asarray(r.event_idx.TP_frame_time, dtype=float).ravel()
    return {
        "phase": ph,
        "amp": amp,
        "floor": fl,
        "ok": (amp >= fl) & np.isfinite(ph),
        "vf": vf,
        "vl": vl,
        "fpv": fpv,
        "dt": float(np.median(np.diff(tt))) * fpv,
    }


def k17_trial(vol: dict[str, Any], trial: Any, bar: np.ndarray) -> dict[str, Any]:
    """The volumes lying wholly inside one trial, their frame times, the bar's angle over each and
    the offset, NaN where the volume is unreadable."""
    need(trial, "TP", "time")
    need(trial.TP, "t", "index")
    ix = np.asarray(trial.TP.index, dtype=int).ravel()
    tt = np.asarray(trial.TP.t, dtype=float).ravel()
    if ix.size != tt.size or ix.size < 2 or np.any(np.diff(ix) != 1):
        raise FormatError("a trial's frames are not one contiguous run with a time each")
    inside = np.flatnonzero((vol["vf"] >= ix[0]) & (vol["vl"] <= ix[-1]))
    fdt = float(np.median(np.diff(tt)))
    t0 = tt[vol["vf"][inside] - ix[0]]
    t1 = tt[vol["vl"][inside] - ix[0]] + fdt
    b = span_mean(np.asarray(trial.time, dtype=float).ravel(), bar, t0, t1)
    off = k17.wrap(-vol["phase"][inside] - b)
    off[~vol["ok"][inside]] = np.nan
    return {"vol": inside, "t0": t0, "t1": t1, "bar": b, "offset": np.asarray(off), "ix": ix,
            "tt": tt}  # fmt: skip


def k17_shifting(r: Any, key: str) -> dict[str, Any]:
    """M1's stretches from one visual-shifting session: the offset over the volumes in the 5 s
    before each jump."""
    need(r, "shift_jump_trials")
    trials = np.atleast_1d(r.shift_jump_trials)
    if trials.size != K17_TRIALS:
        raise FormatError(f"{trials.size} shift and jump trials, not {K17_TRIALS}")
    for t in trials:
        need(t, "trial_type", "time", "Bar_pos_estimate", "TP")
        need(t.TP, "t", "index", "jump_ind_in_this_trial")
    jumps = [
        t for t in trials if str(t.trial_type) == "jump" and np.size(t.TP.jump_ind_in_this_trial)
    ]
    if len(jumps) != K17_JUMPS:
        raise FormatError(f"{len(jumps)} jump trials with a jump frame, not {K17_JUMPS}")
    vol = k17_volumes(r, key)
    stretches, kept = [], []
    for t in jumps:
        tr = k17_trial(vol, t, bar_deg(np.asarray(t.Bar_pos_estimate, dtype=float).ravel()))
        j = int(np.asarray(t.TP.jump_ind_in_this_trial).ravel()[0]) - 1  # MATLAB counts from 1
        t_jump, f_jump = tr["tt"][j], tr["ix"][j]
        m = (vol["vl"][tr["vol"]] < f_jump) & (tr["t0"] >= t_jump - K17_STRETCH_S)
        stretches.append(tr["offset"][m])
        kept.append(int(m.sum()))
    return {
        "stretches": stretches,
        "dt": vol["dt"],
        "floor": vol["floor"],
        "volumes_a_stretch": kept,
        "unreadable": float(np.mean(np.isnan(np.concatenate(stretches)))),
    }


def k17_environments(r: Any, key: str, kind: str, last_s: float = K17_STRETCH_S) -> dict[str, Any]:
    """The check's basis on a read visual-environment session: the offset over the last 5 s of
    each trial of a kind, the bar being the pattern's x position alone, its y choosing the
    pattern."""
    need(r, kind)
    vol = k17_volumes(r, key)
    stretches = []
    for t in np.atleast_1d(getattr(r, kind)):
        need(t, "Xpos")
        tr = k17_trial(vol, t, bar_deg(np.asarray(t.Xpos, dtype=float).ravel() - 1))
        m = tr["t0"] >= tr["tt"][-1] - last_s
        stretches.append(tr["offset"][m])
    return {"stretches": stretches, "dt": vol["dt"], "floor": vol["floor"]}


def k17_dark_read(r: Any, key: str) -> dict[str, Any]:
    """D-273's read noise on a visual-environment session's dark trials, through this module's
    volumes, to set against the scout's record."""
    need(r, "dark_trials")
    vol = k17_volumes(r, key)
    phases = []
    for t in np.atleast_1d(r.dark_trials):
        need(t, "TP")
        ix = np.asarray(t.TP.index, dtype=int).ravel()
        m = (vol["vf"] >= ix[0]) & (vol["vl"] <= ix[-1])
        phases += [vol["phase"][g] for g in k17.runs(m & vol["ok"])]
    out = k17.multi_lag(phases, vol["dt"])
    out["floor"] = vol["floor"]
    return out


# Kim 2019.


def k19_offset10(s: dict[str, Any]) -> dict[str, Any]:
    """M3's stretches from one OFFSET10 session loaded by the scout's `load`: the offset over each
    of the eight showings from its 2nd s."""
    nt = s["ts"].size
    if nt != K19_TRIALS or len(s["desc"]) < nt:
        raise FormatError(f"{nt} trials and {len(s['desc'])} descriptions, not {K19_TRIALS}")
    desc = s["desc"][:nt]
    shows = [k for k in range(nt) if desc[k] not in ("dark", K19_BAR)]
    bars = [k for k in range(nt) if desc[k] == K19_BAR]
    if len(shows) != K19_SHOWINGS or len(bars) != 1:
        raise FormatError(f"{len(shows)} showings and {len(bars)} single bars, not 8 and 1")
    vol = k19.volumes(s)
    # a volume's frames are consecutive, so its first and last frames lie half its span either
    # side of its mean time, and a volume is kept only when all its frames lie in the stretch
    half = (k19.PLANES - 1) / 2 * float(np.median(np.diff(s["t"])))
    stretches = []
    for k in shows:
        m = (vol["t"] - half >= s["ts"][k] + K19_FROM_S) & (vol["t"] + half <= s["te"][k])
        off = np.where(vol["ok"][m], vol["offset"][m], np.nan)
        stretches.append(np.asarray(off, dtype=float))
    return {
        "stretches": stretches,
        "dt": vol["dt"],
        "floor": vol["floor"],
        "showings": [k + 1 for k in shows],
        "descriptions": [desc[k] for k in shows],
        "volumes_a_stretch": [int(x.size) for x in stretches],
        "unreadable": float(np.mean(np.isnan(np.concatenate(stretches)))),
    }


# The held-offset check (v2).


def rayleigh_p(n: int, r: float) -> float:
    """Rayleigh's test of uniformity for n angles of mean resultant length r, Zar's form."""
    if n < 2:
        return float("nan")
    rn = n * r
    return float(np.exp(np.sqrt(1 + 4 * n + 4 * (n**2 - rn**2)) - (1 + 2 * n)))


def held_offset(stretches: list[np.ndarray]) -> dict[str, Any]:
    """Each stretch's circular mean offset over its readable volumes, at least `MIN_READABLE` of
    them, and Rayleigh's test on those means."""
    means = []
    for x in stretches:
        good = x[np.isfinite(x)]
        if good.size >= MIN_READABLE:
            means.append(float(np.rad2deg(np.angle(np.exp(1j * np.deg2rad(good)).mean()))))
    a = np.deg2rad(np.asarray(means))
    z = np.exp(1j * a).mean() if a.size else complex("nan")
    r = float(abs(z))
    return {
        "stretches_used": len(means),
        "own_offset": float(np.rad2deg(np.angle(z))) if a.size else float("nan"),
        "resultant": r,
        "rayleigh_p": rayleigh_p(len(means), r),
    }
