"""Scout of Kim, Rouault, Druckmann and Jayaraman 2017 (Janelia figshare collection 3924055), step
4 under the D-273 spec approved at Aarushi's second reading
(`docs/bio/2026-11-26_d273_kim2017_scout_spec.md`).

Neural positions only: the bump's phase and amplitude per volume by population vector, the read
noise on unstimulated stretches, and each light's landing against its site and the bump's start,
read as the push's form and as the landscape. The panel's y position is read as the stimulus. The
wing channels enter only the authors' flight screen, reported as counts and never used to select a
light. No landscape and no store is fitted. Every file is read from inside its zip.

Writes reports/bio/kim2017_scout/step4.json, step4_lights.json.gz and step4_flies.json.

    python -I scripts/bio/scout_kim2017_step4.py PROCESSED_DIR
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import sys
import time
import warnings
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import scipy.io as sio
from scipy.stats import kendalltau

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2017_scout"
INVENTORY = OUT / "inventory.json"

ANG_DEG = 168.75 - 22.5 * np.arange(16)  # get_pva.m: ROI r at 168.75 less 22.5 times r less 1
ANG = np.deg2rad(ANG_DEG)
F0_FRAC, FLOOR_Q, LAGS, MIN_R_VOL, RESAMPLES = 0.05, 95.0, 8, 100, 1000
APART, ANTIPODE, BAND = 45.0, 157.5, (0.25, 0.75)
LEFT_OUT, LEFT_OUT_BESIDE = 2.0, 3.0
START_TRIAL_S, START_POWER_S, SETTLED_S, GRACE_S = 1.0, 0.5, 1.0, 0.5
AUTHORS_BOUND_DEG, HALF_WEDGE = 33.75, 11.25
TERTILES = {"two-site power": (6.0, 8.0), "three-site power": (7.8, 10.0)}
MW_PER_SETTING = 2.3
DIST_BINS = ((45.0, 90.0), (90.0, 135.0), (135.0, 180.0001))
TRIAL_PROTOCOLS = ("bump shifting", "control, no CsChrimson")
POWER_PROTOCOLS = ("two-site power", "three-site power")
VE = "visual environments"


def seed(*parts: object) -> int:
    key = "/".join(["kim2017", *map(str, parts)])
    return int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)


def wrap(a: Any) -> Any:
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def cmean(a: np.ndarray) -> float:
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    if not a.size:
        return float("nan")
    return float(np.rad2deg(np.angle(np.exp(1j * np.deg2rad(a)).mean())))


def csd(a: np.ndarray) -> float:
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    r = abs(np.exp(1j * np.deg2rad(a)).mean()) if a.size else 0.0
    return float(np.rad2deg(np.sqrt(-2 * np.log(r)))) if r > 0 else float("nan")


def dff(v: np.ndarray) -> np.ndarray:
    """Raw F with no dF/F0, the rule of the 2017 code for its own phase (D-273's second
    amendment, before the run). The first amendment's F0, the mean of each ROI's lowest 5% of
    positive volumes, failed its test against the code's phase in 41 of 44 flies, its run kept in
    reports/bio/kim2017_scout/run_f0_positives_check_failed/."""
    return np.asarray(v, dtype=float)


def zeros_in_lowest(v: np.ndarray) -> dict[str, int]:
    """How many ROIs had zeros in their lowest 5% of volumes, and how many had only zeros."""
    low = np.sort(v, axis=0)[: max(1, int(v.shape[0] * F0_FRAC))]
    return {
        "any_zero": int(np.any(low == 0, axis=0).sum()),
        "all_zero": int(np.all(low == 0, axis=0).sum()),
    }


def pva(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """D-266's normalised vector at the code's angles: each volume less its minimum, over its
    sum."""
    w = x - x.min(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        w = w / w.sum(axis=1, keepdims=True)
    z = (w * np.exp(1j * ANG)).sum(axis=1)
    return np.rad2deg(np.angle(z)), np.abs(z)


def moving_avg(s: np.ndarray, span: int) -> np.ndarray:
    """`my_moving_avg.m` for an odd span: the centred mean, clipped at the ends."""
    ns = span // 2
    n = s.shape[1]
    c = np.concatenate([np.zeros((s.shape[0], 1)), np.cumsum(s, axis=1)], axis=1)
    lo = np.clip(np.arange(n) - ns, 0, n)
    hi = np.clip(np.arange(n) + ns + 1, 0, n)
    return np.asarray((c[:, hi] - c[:, lo]) / (hi - lo))


def code_phase(s: np.ndarray) -> np.ndarray:
    """The code's own phase per frame: `get_pva` on the raw image lines after a 21-frame mean."""
    m = moving_avg(s, 21)
    z = (m * np.exp(1j * ANG)[:, None]).mean(axis=0)
    return np.asarray(np.rad2deg(np.angle(z)))


def floor_of(x: np.ndarray, rng: np.random.Generator) -> float:
    return float(np.nanpercentile(pva(rng.permuted(x, axis=1))[1], FLOOR_Q))


def vector_angle(w: np.ndarray) -> float:
    w = np.clip(np.asarray(w, dtype=float), 0, None)
    if not np.any(w > 0):
        return float("nan")
    return float(np.rad2deg(np.angle((w * np.exp(1j * ANG)).sum())))


def five_mean(phase: np.ndarray, ok: np.ndarray) -> np.ndarray:
    z = np.where(ok, np.exp(1j * np.deg2rad(np.where(ok, phase, 0.0))), 0)
    c = np.convolve(z, np.ones(5), mode="same")
    cnt = np.convolve(ok.astype(float), np.ones(5), mode="same")
    out = np.rad2deg(np.angle(c))
    out[cnt == 0] = np.nan
    return np.asarray(out)


def runs(mask: np.ndarray) -> list[np.ndarray]:
    idx = np.flatnonzero(mask)
    if not idx.size:
        return []
    return [r for r in np.split(idx, np.flatnonzero(np.diff(idx) != 1) + 1) if r.size]


def volumes(series: np.ndarray, fpv: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One frame a volume, the frame that closes it. Returns the values (volumes by 16) and each
    volume's first and last frame, numbered from 1 as the deposit numbers frames."""
    nv = series.shape[1] // fpv
    close = (np.arange(nv) + 1) * fpv - 1
    first = np.arange(nv) * fpv + 1
    return series[:, close].T.astype(float), first, first + fpv - 1


def frame_means(x: np.ndarray, nv: int, fpv: int) -> np.ndarray:
    return np.asarray(np.asarray(x, dtype=float)[: nv * fpv].reshape(nv, fpv).mean(axis=1))


def load(z: zipfile.ZipFile, member: str) -> Any:
    return sio.loadmat(io.BytesIO(z.read(member)), squeeze_me=True, struct_as_record=False)[
        "result"
    ]


def member_of(z: zipfile.ZipFile, file: str, suffix: str) -> str | None:
    stem = file.rsplit("/", maxsplit=1)[-1][: -len("_compact.mat")]
    for n in z.namelist():
        base = n.split("/")[-1]
        if not base.startswith("._") and base == stem + suffix:
            return n
    return None


def ser(roi_a: Any, key: str) -> np.ndarray:
    return np.vstack([np.asarray(getattr(a, key), dtype=float) for a in np.atleast_1d(roi_a)])


# The authors' `jump_vs_flow.m`, written in Python as the code runs it, its quirks kept.


def dist_per(x: float) -> float:
    k = x % (2 * np.pi)
    return float(min(k, 2 * np.pi - k))


def jump_vs_flow(  # noqa: PLR0917  # the arguments of the authors' function, in its order
    n_frames: int, b_idx: np.ndarray, b_pos: np.ndarray, start: int, pre: int, post: int
) -> dict[str, Any]:
    diffthr = 4 * np.pi / 16.0
    tp: list[list[float]] = [[] for _ in range(n_frames)]
    for i, p in zip(b_idx, b_pos, strict=True):
        tp[int(i)].append(float(p))

    def cell(m: int) -> list[float]:  # MATLAB's timepos{m}, numbered from 1
        return tp[m - 1] if 1 <= m <= n_frames else []

    def check_cons(ms: list[int]) -> bool:
        first = cell(ms[0])
        if len(first) != 1:
            return False
        pos = first[0]
        for m in ms:
            a = cell(m)
            if len(a) != 1 or dist_per(a[0] - pos) > diffthr:
                return False
            pos = a[0]
        return True

    def continuous(ms: list[int], pos_init: float) -> float:
        mindist, posup = 2 * np.pi, pos_init
        for m in ms:
            for p in cell(m):
                if dist_per(p - pos_init) < mindist:
                    mindist, posup = dist_per(p - pos_init), p
        return posup

    found, pos = False, 0.0
    for i in range(pre):
        ms = [start - i - k for k in range(5)]
        if check_cons(ms):
            pos, found = cell(start - i)[0], True
    jump: float = 0.0
    post_i = 0
    for i in range(post):
        up = continuous([start + i + k for k in range(5)], pos)
        if dist_per(up - pos) > diffthr:
            jump, pos = 1.0, up
            break
        pos, post_i = up, i
    if jump:
        for i in range(post):
            up = continuous([start + post_i - i - k for k in range(5)], pos)
            if dist_per(up - pos) > diffthr:
                jump = dist_per(up - pos)
                break
    return {
        "success": found,
        "jump_deg": float(np.rad2deg(jump)) if found else float("nan"),
        "n_bump": [len(c) for c in tp],
        "positions": tp,
    }


# Reading the sessions.


def trial_session(z: zipfile.ZipFile, file: str, protocol: str) -> dict[str, Any]:
    r = load(z, file)
    bm = member_of(z, file, "_Bayesian.mat")
    bayes = np.atleast_1d(load(z, bm).trials) if bm else None
    segs = []
    for k, t in enumerate(np.atleast_1d(r.trials)):
        ti = t.TP_info
        pb = np.atleast_1d(ti.powerBox)[0]
        odd, even = bool(pb.oddLines), bool(pb.evenLines)
        if odd == even:
            raise ValueError(f"{file} trial {k + 1}: light on both or neither set of lines")
        roi_a = np.atleast_1d(t.ROIs)[0].ROI_A
        img_s = ser(roi_a, "time_series_even" if odd else "time_series_odd")
        stm_s = ser(roi_a, "time_series_odd" if odd else "time_series_even")
        fpv = int(ti.n_frames_per_volume)
        img, vf, vl = volumes(img_s, fpv)
        stm = volumes(stm_s, fpv)[0]
        nv = img.shape[0]
        b = t.behavior_downsampled_to_TP
        tf = np.asarray(b.time, dtype=float)
        s, e = int(ti.powerBoxStartFrame), int(ti.powerBoxEndFrame)
        nonflight = (np.asarray(b.LWB, dtype=float) < 2) & (np.asarray(b.Freq, dtype=float) < 1)
        cp = code_phase(img_s)[(np.arange(nv) + 1) * fpv - 1]
        seg = {
            "img": img,
            "stm": stm,
            "stm_frames": stm_s,
            "vf": vf,
            "vl": vl,
            "t": frame_means(tf, nv, fpv),
            "t_frame": tf,
            "frame_dt": float(np.median(np.diff(tf))),
            "fpv": fpv,
            "bar": frame_means(np.asarray(b.Ypos, dtype=float) > 1.5, nv, fpv),
            "nonflight_frames": nonflight,
            "code_phase": cp,
            "lights": [
                {
                    "kind": "trial",
                    "trial": k + 1,
                    "s": s,
                    "e": e,
                    "next_on_frame": None,
                    "setting": float(np.atleast_1d(pb.powers)[0]),
                    "rect": np.round(np.asarray(pb.rect, dtype=float), 3).tolist(),
                }
            ],
        }
        if bayes is not None:
            seg["bayes_n_bump"] = np.asarray(bayes[k].Bayesian_bump_sampling.n_bump, dtype=float)
        segs.append(seg)
    return {"protocol": protocol, "segments": segs, "bayes": bm is not None}


def power_session(z: zipfile.ZipFile, file: str, protocol: str) -> dict[str, Any]:
    r = load(z, file)
    bm = member_of(z, file, "_Bayesian.mat")
    bayes = np.atleast_1d(load(z, bm).trials) if bm else None
    roi_a = np.atleast_1d(r.ROIs)[0].ROI_A
    img_s, stm_s = ser(roi_a, "time_series_even"), ser(roi_a, "time_series_odd")
    recs = np.atleast_1d(r.trials)
    fpv = int(recs[0].TP_info.n_frames_per_volume)
    idx = np.concatenate([np.asarray(t.tp_idx, dtype=float).ravel() for t in recs])
    tt = np.concatenate([np.asarray(t.tp_time, dtype=float).ravel() for t in recs])
    a, c = np.polyfit(idx, tt, 1)
    resid = float(np.max(np.abs(a * idx + c - tt)))
    nf = img_s.shape[1]
    tf = a * (np.arange(nf) + 1) + c
    img, vf, vl = volumes(img_s, fpv)
    stm = volumes(stm_s, fpv)[0]
    nv = img.shape[0]
    nonflight = np.zeros(nf, dtype=bool)
    lights = []
    for k, t in enumerate(recs):
        tpi = np.asarray(t.tp_idx, dtype=int).ravel()
        b = t.behavior_downsampled_to_TP
        nonflight[tpi - 1] = (np.asarray(b.LWB, dtype=float) < 2) & (
            np.asarray(b.Freq, dtype=float) < 1
        )
        s1, e1 = (int(x) for x in np.asarray(t.stm_1st_tw_idx).ravel()[[0, -1]])
        s2, e2 = (int(x) for x in np.asarray(t.stm_2nd_tw_idx).ravel()[[0, -1]])
        nxt = int(np.asarray(recs[k + 1].stm_1st_tw_idx).ravel()[0]) if k + 1 < recs.size else None
        li = {
            "kind": "power",
            "record": k + 1,
            "rec_first": int(tpi[0]),
            "s1": s1,
            "e1": e1,
            "s": s2,
            "e": e2,
            "next_on_frame": nxt,
            # 20160822c2 stores each reference setting twice, [25 25]: the first is taken.
            "setting_ref": float(np.atleast_1d(t.powerBox_stm_pwr_ref).ravel()[0]),
            "setting_ref_values_differ": bool(
                np.unique(np.atleast_1d(t.powerBox_stm_pwr_ref)).size > 1
            ),
            "setting": float(np.atleast_1d(t.powerBox_stm_pwr_2nd).ravel()[0]),
            # Three-site records carry one reference position a session and no index for it.
            "pos_ref": int(getattr(t, "powerBox_stm_pos_ref_idx", 1)),
            "pos_2nd": int(t.powerBox_stm_pos_2nd_idx),
            "roi_ref": int(t.roi_ind_1st_stm),
            "roi_2nd": int(t.roi_ind_2nd_stm),
        }
        if bayes is not None:
            bb = bayes[k].Bayesian_bump_sampling
            dt_tp = float(np.median(np.diff(np.asarray(t.tp_time, dtype=float))))
            li["authors"] = authors_power_record(t, bb, dt_tp)
        lights.append(li)
    seg = {
        "img": img,
        "stm": stm,
        "stm_frames": stm_s,
        "vf": vf,
        "vl": vl,
        "t": frame_means(tf, nv, fpv),
        "t_frame": tf,
        "frame_dt": float(a),
        "fpv": fpv,
        "bar": frame_means(np.zeros(nf), nv, fpv),
        "nonflight_frames": nonflight,
        "code_phase": code_phase(img_s)[(np.arange(nv) + 1) * fpv - 1],
        "lights": lights,
        "time_fit_max_residual_s": resid,
    }
    return {"protocol": protocol, "segments": [seg], "bayes": bm is not None}


def authors_power_record(t: Any, bb: Any, dt_tp: float) -> dict[str, Any]:
    """The authors' calls on one power record, as `da_MIO10_3.m` and `da_MIO10_2.m` make them."""
    n_frames = int(np.size(bb.n_bump))
    bi = bb.bump_info
    b_idx = np.atleast_1d(np.asarray(bi.idx, dtype=int))
    b_pos = np.atleast_1d(np.asarray(bi.pos, dtype=float))
    tp0 = int(np.asarray(t.tp_idx).ravel()[0])
    s2, e2 = (int(x) for x in np.asarray(t.stm_2nd_tw_idx).ravel()[[0, -1]])
    pre = round(0.5 / dt_tp)
    one = jump_vs_flow(n_frames, b_idx, b_pos, s2 - tp0, pre, e2 - s2 - pre)
    end = jump_vs_flow(n_frames, b_idx, b_pos, e2 - tp0, pre, round(1.5 / dt_tp))
    out: dict[str, Any] = {
        "success_1_to_2": bool(one["success"]),
        "jump_deg_1_to_2": one["jump_deg"],
        "success_end_of_2nd": bool(end["success"]),
        "jump_deg_end_of_2nd": end["jump_deg"],
    }
    # da_MIO10_3.m's screen: the last 0.5 s of the second light with one bump a frame, the
    # bump's mean position, converted as the code converts it (pos/pi*9), within 1.5 of the
    # second site's ROI. The frame numbers from `find` are compared with the fits' indices as
    # the code compares them.
    tw = np.asarray(t.stm_2nd_tw, dtype=float).ravel()
    tpt = np.asarray(t.tp_time, dtype=float).ravel()
    fr = np.flatnonzero((tpt > tw[1] - 0.5) & (tpt < tw[1])) + 1
    nb = np.asarray(bb.n_bump, dtype=float).ravel()
    screen = "passes"
    if np.any(nb[fr - 1] != 1):
        screen = "noisy"
    else:
        where = []
        for f in fr:
            hit = np.flatnonzero(b_idx == f)
            where.append(int(hit[0]) if hit.size else -1)
        if any(w < 0 for w in where):
            screen = "unmatched"
        else:
            bpos = float(np.mean(b_pos[where])) / np.pi * 9
            if abs((bpos - int(t.roi_ind_2nd_stm) + 8) % 16 - 8) > 1.5:
                screen = "far from the site"
    out["screen_mio10_3"] = screen
    bjs = one["jump_deg"]
    out["flow_0_jump_1"] = 0 if (not np.isfinite(bjs) or bjs == 0) else 1
    return out


def visual_session(z: zipfile.ZipFile, file: str) -> dict[str, Any]:
    r = load(z, file)
    f = np.asarray(r.FFF.F, dtype=float)
    ti = r.meta_data.TP_info
    fpv = round(int(ti.n_frames) / int(ti.n_volumes))
    v, vf, vl = volumes(f, fpv)
    keep = np.zeros(v.shape[0], dtype=bool)
    label = np.full(v.shape[0], -1)
    for k, d in enumerate(np.atleast_1d(r.dark_trials)):
        ix = np.asarray(d.TP.index, dtype=int).ravel()
        m = (vf >= ix[0]) & (vl <= ix[-1])
        keep |= m
        label[m] = k
    tt = np.asarray(r.event_idx.TP_frame_time, dtype=float).ravel()
    dt = float(np.median(np.diff(tt))) * fpv
    return {"v": v, "dark": keep, "label": label, "dt": dt, "fpv": fpv}


# Step 4 per session.


def phase_session(sess: dict[str, Any], key: str) -> None:
    """dF/F0, the population vector and the floor over the session's volumes together."""
    allv = np.vstack([g["img"] for g in sess["segments"]])
    sess["zeros_in_lowest_5pct"] = zeros_in_lowest(allv)
    x = dff(allv)
    ph, amp = pva(x)
    fl = floor_of(x, np.random.default_rng(seed("floor", key)))
    i = 0
    for g in sess["segments"]:
        n = g["img"].shape[0]
        g["phase"], g["amp"] = ph[i : i + n], amp[i : i + n]
        g["ok"] = (amp[i : i + n] >= fl) & np.isfinite(ph[i : i + n])
        i += n
    sess["floor"] = fl


def stretches(sess: dict[str, Any], left_out: float) -> list[tuple[int, np.ndarray]]:
    """The unstimulated volumes of each segment for the read noise."""
    out = []
    for gi, g in enumerate(sess["segments"]):
        vf, vl, t = g["vf"], g["vl"], g["t"]
        m = np.zeros(vf.size, dtype=bool)
        if sess["protocol"] in POWER_PROTOCOLS:
            tfr = g["t_frame"]
            for li in g["lights"]:
                nxt = li["next_on_frame"]
                hi = nxt if nxt is not None else vl[-1] + 1
                m |= (vf > li["e"]) & (t >= tfr[li["e"] - 1] + left_out) & (vl < hi)
        else:
            li = g["lights"][0]
            m |= (np.arange(vf.size) >= 1) & (vl < li["s"])
            if sess["protocol"] == "control, no CsChrimson":
                m |= (vf > li["e"]) & (t >= g["t_frame"][li["e"] - 1] + left_out)
        out.append((gi, m))
    return out


def multi_lag(phases: list[np.ndarray], dt: float) -> dict[str, Any]:
    lags = np.arange(1, LAGS + 1)
    ch: dict[int, list[np.ndarray]] = {int(k): [] for k in lags}
    n = 0
    for p in phases:
        n += p.size
        for k in lags:
            if p.size > k:
                ch[int(k)].append(wrap(p[k:] - p[:-k]))
    cat = {k: (np.concatenate(v) if v else np.array([])) for k, v in ch.items()}
    var = [float(cat[int(k)].var(ddof=1)) if cat[int(k)].size > 1 else float("nan") for k in lags]
    out: dict[str, Any] = {"volumes": n, "pairs_lag1": int(cat[1].size), "variances": var}
    if np.all(np.isfinite(var)):
        slope, intercept = np.polyfit(lags, var, 1)
        out |= {
            "slope": float(slope),
            "intercept": float(intercept),
            "R": float(intercept / 2),
            "sqrt_R": float(np.sqrt(intercept / 2)) if intercept > 0 else None,
            "sigma": float(np.sqrt(slope / dt)) if slope > 0 else None,
            "jitter_deg": csd(cat[1]),
        }
    return out


def read_noise(sess: dict[str, Any], left_out: float) -> dict[str, Any]:
    phases, amps = [], []
    for gi, m in stretches(sess, left_out):
        g = sess["segments"][gi]
        for r in runs(m & g["ok"]):
            phases.append(g["phase"][r])
        amps.append(g["amp"][m & g["ok"]])
    dt = float(np.median([g["frame_dt"] * g["fpv"] for g in sess["segments"]]))
    out = multi_lag(phases, dt)
    a = np.concatenate(amps) if amps else np.array([])
    out["volume_s"] = dt
    out["unstim_amp_2_5_97_5"] = np.percentile(a, [2.5, 97.5]).tolist() if a.size else None
    return out


def floor_shares(sess: dict[str, Any]) -> dict[str, Any]:
    st = dict(stretches(sess, LEFT_OUT))
    tot = {"unstimulated": [0, 0], "under a light": [0, 0], "after a light": [0, 0]}
    for gi, g in enumerate(sess["segments"]):
        vf, vl = g["vf"], g["vl"]
        under = np.zeros(vf.size, dtype=bool)
        after = np.zeros(vf.size, dtype=bool)
        for li in g["lights"]:
            lo = li.get("s1", li["s"])
            under |= (vl >= lo) & (vf <= li["e"])
            nxt = li["next_on_frame"] if li["next_on_frame"] is not None else vl[-1] + 1
            after |= (vf > li["e"]) & (vl < nxt)
        for name, m in (
            ("unstimulated", st[gi]),
            ("under a light", under),
            ("after a light", after),
        ):
            tot[name][0] += int((m & ~g["ok"]).sum())
            tot[name][1] += int(m.sum())
    return {k: (v[0] / v[1] if v[1] else None) for k, v in tot.items()} | {
        "amp_quartiles_all": np.percentile(
            np.concatenate([g["amp"] for g in sess["segments"]]), [25, 50, 75]
        ).tolist()
    }


def landing_class(s: float) -> str:
    if not np.isfinite(s):
        return "unreadable"
    if -0.25 <= s < BAND[0]:
        return "at the start"
    if BAND[0] <= s <= BAND[1]:
        return "between"
    if BAND[1] < s <= 1.25:
        return "at the site"
    return "elsewhere"


def dist_bin(apart: float) -> str:
    d = abs(apart)
    if not np.isfinite(d):
        return "unreadable"
    if d < APART:
        return "under 45"
    for lo, hi in DIST_BINS:
        if lo <= d < hi:
            return f"{lo:g} to {min(hi, 180):g}"
    return "unreadable"


def strength_bin(protocol: str, setting: float) -> str | None:
    if protocol not in TERTILES:
        return None
    a, b = TERTILES[protocol]
    if setting < a:
        return f"below {a:g}"
    if setting < b:
        return f"{a:g} to below {b:g}"
    return f"{b:g} and above"


def lights_of(  # noqa: PLR0912, PLR0915, PLR0917  # one light's readings in the spec's order
    sess: dict[str, Any], fly: str, rr: float, r_from: str, amp_ref: Any, sig: float, sig_from: str
) -> list[dict[str, Any]]:
    rows = []
    band = 1.96 * np.sqrt(rr)
    for g in sess["segments"]:
        ph, amp, ok, t, vf, vl = g["phase"], g["amp"], g["ok"], g["t"], g["vf"], g["vl"]
        tfr, fdt = g["t_frame"], g["frame_dt"]
        sm = five_mean(ph, ok)
        for li in g["lights"]:
            s, e = li["s"], li["e"]
            whole = (vf >= s) & (vl <= e)
            if li["kind"] == "trial":
                base = (np.arange(vf.size) >= 1) & (vl < s)
                start_m = base & ok & (t >= tfr[s - 1] - START_TRIAL_S)
                ref_site = float("nan")
            else:
                base = (vf >= li["rec_first"]) & (vl < li["s1"])
                start_m = (vf >= li["s1"]) & (vl < s) & ok & (t >= tfr[s - 1] - START_POWER_S)
                ref_whole = (vf >= li["s1"]) & (vl < s)
                ref_site = vector_angle(
                    g["stm"][ref_whole].mean(axis=0) - g["stm"][base].mean(axis=0)
                )
            site = vector_angle(g["stm"][whole].mean(axis=0) - g["stm"][base].mean(axis=0))
            if li["kind"] == "trial":
                fr = np.arange(s + g["fpv"], e + 1) - 1
                code_wedge = int(np.argmax(g["stm_frames"][:, fr].mean(axis=1))) + 1
            else:
                code_wedge = li["roi_2nd"]
            start = cmean(ph[start_m])
            nxt = li["next_on_frame"]
            hi = nxt if nxt is not None else vl[-1] + 1
            t_next = tfr[nxt - 1] if nxt is not None else tfr[-1] + fdt
            post = np.flatnonzero((vf > e) & (vl < hi))
            land_v = None
            if post.size:
                f0 = post[0]
                cand = post[(t[post] <= t[f0] + GRACE_S) & ok[post]]
                land_v = int(cand[0]) if cand.size else None
            land = float(ph[land_v]) if land_v is not None else float("nan")
            set_m = ok & (vf > e) & (vl < hi) & (t >= t_next - SETTLED_S)
            settled = cmean(ph[set_m])
            apart = float(wrap(site - start)) if np.isfinite(start + site) else float("nan")
            row: dict[str, Any] = {
                "fly": fly,
                "protocol": sess["protocol"],
                **{k: v for k, v in li.items() if k not in ("authors",)},
                "R": rr,
                "R_from": r_from,
                "sigma": sig,
                "sigma_from": sig_from,
                "site_deg": site,
                "code_wedge": code_wedge,
                "site_vs_code_wedge": float(wrap(site - ANG_DEG[code_wedge - 1])),
                "ref_site_deg": ref_site,
                "start_deg": start,
                "start_volumes": int(start_m.sum()),
                "start_bar_share": float(g["bar"][start_m].mean()) if start_m.any() else None,
                "start_vs_ref_site": float(wrap(start - ref_site))
                if np.isfinite(start + ref_site)
                else None,
                "landing_deg": land,
                "landing_volume_offset": int(land_v - post[0]) if land_v is not None else None,
                "landing_vs_site": float(wrap(land - site)),
                "landing_vs_start": float(wrap(land - start)),
                "settled_deg": settled,
                "settled_vs_site": float(wrap(settled - site)),
                "settled_vs_start": float(wrap(settled - start)),
                "apart_deg": apart,
                "distance_bin": dist_bin(apart),
                "strength_bin": strength_bin(sess["protocol"], li["setting"]),
                "nonflight_any": bool(
                    g["nonflight_frames"][s - 1 : min(hi - 1, g["nonflight_frames"].size)].any()
                ),
            }
            if land_v is not None:
                row["amp_landing"] = float(amp[land_v])
                row["amp_ratio_to_start"] = (
                    float(amp[land_v] / amp[start_m].mean()) if start_m.any() else None
                )
                row["confirmed"] = bool(
                    amp_ref is not None and amp_ref[0] <= amp[land_v] <= amp_ref[1]
                )
            settle = None
            if np.isfinite(settled) and post.size:
                hit = np.flatnonzero(np.abs(wrap(sm[post] - settled)) <= band)
                settle = int(hit[0]) if hit.size else None
            row["settle_volumes"] = settle
            row["settle_s"] = settle * g["fpv"] * fdt if settle is not None else None
            row["classed"] = bool(np.isfinite(apart) and abs(apart) >= APART)
            if row["classed"]:
                d = float(wrap(land - start))
                sh = d / apart
                lo_hi = sorted([(d - band) / apart, (d + band) / apart])
                row["share"] = sh
                row["share_interval"] = lo_hi
                row["in_band_point"] = bool(BAND[0] <= sh <= BAND[1])
                row["in_band_interval"] = bool(BAND[0] <= lo_hi[0] and lo_hi[1] <= BAND[1])
                row["landing_class"] = landing_class(sh)
                row["antipodal"] = bool(abs(apart) > ANTIPODE)
                if row["antipodal"] and np.isfinite(land):
                    sp = ((land - start) % 360) / ((site - start) % 360)
                    sn = ((start - land) % 360) / ((start - site) % 360)
                    row["share_positive_side"], row["share_negative_side"] = float(sp), float(sn)
                    row["class_positive_side"] = landing_class(sp)
                    row["class_negative_side"] = landing_class(sn)
                row["at_site_within_bound"] = bool(abs(wrap(land - site)) <= band)
                row["at_start_within_bound"] = bool(abs(wrap(land - start)) <= band)
                # The classes as the run seen by Aarushi made them, the bound fixed at 1.96 √R.
                if not np.isfinite(settled) or not post.size:
                    cls = "unreadable"
                elif bool(np.any(np.abs(wrap(sm[post] - start)) <= band)):
                    cls = "returns"
                elif abs(wrap(settled - site)) <= band:
                    cls = "holds"
                else:
                    cls = "neither"
                row["return_class_fixed_bound"] = cls
                row["held_where_landed_fixed_bound"] = bool(
                    cls == "neither" and np.isfinite(land) and abs(wrap(settled - land)) <= band
                )
                # D-273's third amendment, after the figures were seen: the bound carries the
                # drift, 1.96 √(R + sigma² t), t the time since the first clean volume.
                if not np.isfinite(settled) or not post.size:
                    cls2, t_set = "unreadable", float("nan")
                else:
                    t_post = t[post] - t[post[0]]
                    t_set = float(t[set_m].mean() - t[post[0]])
                    b_post = 1.96 * np.sqrt(rr + sig**2 * t_post)
                    b_set = 1.96 * np.sqrt(rr + sig**2 * t_set)
                    if bool(np.any(np.abs(wrap(sm[post] - start)) <= b_post)):
                        cls2 = "returns"
                    elif abs(wrap(settled - site)) <= b_set:
                        cls2 = "holds"
                    else:
                        cls2 = "neither"
                    row["bound_at_settled_deg"] = float(b_set)
                row["return_class"] = cls2
                row["held_where_landed"] = bool(
                    cls2 == "neither"
                    and np.isfinite(land)
                    and abs(wrap(settled - land)) <= 1.96 * np.sqrt(rr + sig**2 * t_set)
                )
                row["settled_s_after_first_clean"] = t_set
                row["settled_share"] = float(wrap(settled - start) / apart)
                # D-273's fourth amendment, after figure 4 was seen: the share at each volume from
                # the first clean volume to the next light, unsigned within 22.5° of 180° as in
                # figure 4. Kept apart from the light's row and aggregated in `timecourse`.
                ks, shares = [], []
                for v in post:
                    if ok[v] and np.isfinite(ph[v]):
                        s_v = float(wrap(ph[v] - start) / apart)
                        ks.append(int(v - post[0]))
                        shares.append(abs(s_v) if row["antipodal"] else s_v)
                row["_tc"] = (ks, shares)
            rows.append(row)
    return rows


def authors_trial(sess: dict[str, Any]) -> dict[str, int] | None:
    """`da_MIO05.m`'s classes from the Bayesian bump count over 1.5 s after the light."""
    if not sess["bayes"]:
        return None
    out: dict[str, int] = defaultdict(int)
    for g in sess["segments"]:
        nb = g["bayes_n_bump"]
        li = g["lights"][0]
        chunk = int(np.ceil(1.5 / (round(g["frame_dt"] * 100) / 100)))
        nbas = nb[li["e"] : li["e"] + chunk]
        if np.any(nbas[:10] >= 2):
            out["noisy"] += 1
        elif np.any(nbas >= 2):
            out["jump"] += 1
        elif np.any(nbas == 0):
            out["weak signal"] += 1
        else:
            out["one bump"] += 1
    return dict(out)


def authors_threshold(fly: str, lights: list[dict[str, Any]]) -> dict[str, Any]:
    """`da_MIO10_3.m`'s mean of the two lowest jump powers, in mW, at the close and far pairs."""
    pr: dict[tuple[int, int], list[float]] = defaultdict(list)
    for li in lights:
        a = li.get("authors")
        if not a or not a["success_1_to_2"] or a["screen_mio10_3"] != "passes":
            continue
        if li["pos_2nd"] not in (1, 2) or li["pos_ref"] not in (1, 2):
            continue
        if a["flow_0_jump_1"] == 1:
            pr[(li["pos_ref"], li["pos_2nd"])].append(li["setting"] * MW_PER_SETTING)

    def mean_min(v: list[float]) -> float | None:
        return float(np.mean(sorted(v)[:2])) if len(v) >= 3 else None

    out = {}
    for name, close, far in (("1", (1, 1), (2, 1)), ("2", (2, 2), (1, 2))):
        c, f = mean_min(pr[close]), mean_min(pr[far])
        if fly.startswith("20160816b") and name == "2":
            c = f = None
        out[name] = {"close": c, "far": f, "close_over_far": (c / f) if c and f else None}
    return out


def own_threshold(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The authors' threshold rule on these classes, per design pair, in settings."""
    pr: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        if r.get("landing_class") == "at the site" or (
            r.get("antipodal")
            and r.get("class_positive_side") == r.get("class_negative_side") == "at the site"
        ):
            pr[f"{r['pos_ref']}-{r['pos_2nd']}"].append(r["setting"])
    return {k: (float(np.mean(sorted(v)[:2])) if len(v) >= 3 else None) for k, v in pr.items()}


# Pooling over flies.


def pooled(rows: list[dict[str, Any]], pred: Any, rng: np.random.Generator) -> dict[str, Any]:
    by: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in rows:
        by[r["fly"]][1] += 1
        by[r["fly"]][0] += int(bool(pred(r)))
    flies = sorted(by)
    if not flies:
        return {"n": 0, "flies": 0}
    num = np.array([by[f][0] for f in flies])
    den = np.array([by[f][1] for f in flies])
    share = float(num.sum() / den.sum())
    bs = []
    for _ in range(RESAMPLES):
        k = rng.integers(0, len(flies), len(flies))
        bs.append(num[k].sum() / den[k].sum())
    return {
        "count": int(num.sum()),
        "n": int(den.sum()),
        "flies": len(flies),
        "share": share,
        "interval": np.percentile(bs, [2.5, 97.5]).tolist() if len(flies) > 1 else None,
    }


def boot_median(vals: list[float], rng: np.random.Generator) -> dict[str, Any]:
    v = np.array([x for x in vals if x is not None and np.isfinite(x)])
    if not v.size:
        return {"median": None, "interval": None, "flies": 0}
    meds = [np.median(v[rng.integers(0, v.size, v.size)]) for _ in range(RESAMPLES)]
    return {
        "median": float(np.median(v)),
        "interval": np.percentile(meds, [2.5, 97.5]).tolist() if v.size > 1 else None,
        "flies": int(v.size),
    }


def is_at(r: dict[str, Any], cls: str) -> bool:
    if r.get("antipodal"):
        return bool(r.get("class_positive_side") == r.get("class_negative_side") == cls)
    return bool(r.get("landing_class") == cls)


def cells(
    rows: list[dict[str, Any]], protocol: str, rng: np.random.Generator, rng2: np.random.Generator
) -> dict[str, Any]:
    classed = [r for r in rows if r["classed"]]
    keys: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in classed:
        keys[r["distance_bin"]].append(r)
        if r["strength_bin"]:
            keys[f"{r['distance_bin']} | {r['strength_bin']}"].append(r)
    out = {}
    for k, rs in sorted(keys.items()):
        nonanti = [r for r in rs if not r["antipodal"]]
        c: dict[str, Any] = {"lights": len(rs), "flies": len({r["fly"] for r in rs})}
        c["push_form"] = {
            "at the site": pooled(rs, lambda r: is_at(r, "at the site"), rng),
            "at the start": pooled(rs, lambda r: is_at(r, "at the start"), rng),
            "at the site within the bound": pooled(rs, lambda r: r["at_site_within_bound"], rng),
        }
        # The readings as the run seen by Aarushi made them, drawn from the same generator in the
        # same order so that every interval of that run is reproduced.
        readable = [r for r in rs if r["return_class_fixed_bound"] != "unreadable"]
        c["landscape_fixed_bound_as_seen"] = {
            "returns": pooled(readable, lambda r: r["return_class_fixed_bound"] == "returns", rng),
            "holds": pooled(readable, lambda r: r["return_class_fixed_bound"] == "holds", rng),
            "neither": pooled(readable, lambda r: r["return_class_fixed_bound"] == "neither", rng),
            "held where it landed, inside neither": sum(
                r["held_where_landed_fixed_bound"] for r in readable
            ),
            "return unreadable": len(rs) - len(readable),
            "between, not antipodal": pooled(
                nonanti, lambda r: r["landing_class"] == "between", rng
            ),
            "band by point, not antipodal": sum(r["in_band_point"] for r in nonanti),
            "band by interval, not antipodal": sum(r["in_band_interval"] for r in nonanti),
            "antipodal lights reported apart": len(rs) - len(nonanti),
        }
        cross: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for r in readable:
            land = r["landing_class"] if not r["antipodal"] else "antipodal"
            cross[land][r["return_class_fixed_bound"]] += 1
        c["return_by_landing_class_fixed_bound"] = {a: dict(b) for a, b in cross.items()}
        # D-273's third amendment, after the figures were seen, from its own generator.
        land_ok = [r for r in rs if np.isfinite(r["landing_deg"])]
        c["push_form_main"] = {
            "at the site, over readable landings": pooled(
                land_ok, lambda r: is_at(r, "at the site"), rng2
            ),
            "at the start, over readable landings": pooled(
                land_ok, lambda r: is_at(r, "at the start"), rng2
            ),
            "at the site, over all classed": c["push_form"]["at the site"],
            "unreadable landings": {
                "count": len(rs) - len(land_ok),
                "n": len(rs),
                "share": (len(rs) - len(land_ok)) / len(rs) if rs else None,
            },
        }
        moved = [r for r in land_ok if not is_at(r, "at the start")]
        unmoved = [r for r in land_ok if is_at(r, "at the start")]
        mr = [r for r in moved if r["return_class"] != "unreadable"]
        ur = [r for r in unmoved if r["return_class"] != "unreadable"]
        c["landscape"] = {
            "moved lights": len(moved),
            "returns": pooled(mr, lambda r: r["return_class"] == "returns", rng2),
            "holds": pooled(mr, lambda r: r["return_class"] == "holds", rng2),
            "neither": pooled(mr, lambda r: r["return_class"] == "neither", rng2),
            "held where it landed, inside neither": sum(r["held_where_landed"] for r in mr),
            "return unreadable": len(moved) - len(mr),
            "between, not antipodal": c["landscape_fixed_bound_as_seen"]["between, not antipodal"],
            "unmoved lights, the control's case": {
                "lights": len(unmoved),
                "returns": sum(r["return_class"] == "returns" for r in ur),
                "holds": sum(r["return_class"] == "holds" for r in ur),
                "neither": sum(r["return_class"] == "neither" for r in ur),
                "return unreadable": len(unmoved) - len(ur),
            },
        }
        cross2: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for r in mr:
            cross2[r["landing_class"] if not r["antipodal"] else "antipodal"][
                r["return_class"]
            ] += 1
        c["return_by_landing_class"] = {a: dict(b) for a, b in cross2.items()}
        out[k] = c
    return out


def timecourse(
    tcs: list[tuple[dict[str, Any], list[int], list[float]]],
    read_noise: dict[str, Any],
    rng: np.random.Generator,
) -> dict[str, Any]:
    """D-273's fourth amendment: the mean share of the moved lights at each volume since the first
    clean volume, per protocol and distance bin, with the 2.5th and 97.5th percentiles over
    resampled flies, the lights and flies behind each volume beside. No bound and no class."""
    out: dict[str, Any] = {}
    for prot in (*TRIAL_PROTOCOLS, *POWER_PROTOCOLS):
        out[prot] = {"volume_s": read_noise[prot]["volume_s"]}
        for lo, hi in DIST_BINS:
            db = f"{lo:g} to {min(hi, 180):g}"
            sel = [
                (r, ks, sh)
                for r, ks, sh in tcs
                if r["protocol"] == prot
                and r["distance_bin"] == db
                and np.isfinite(r["landing_deg"])
                and not is_at(r, "at the start")
            ]
            if not sel:
                continue
            kmax = max((max(ks) for _r, ks, _s in sel if ks), default=-1) + 1
            m = np.full((len(sel), kmax), np.nan)
            for i, (_r, ks, sh) in enumerate(sel):
                m[i, ks] = sh
            flies = sorted({r["fly"] for r, _k, _s in sel})
            fly_of = np.array([flies.index(r["fly"]) for r, _k, _s in sel])
            by_fly = [np.flatnonzero(fly_of == j) for j in range(len(flies))]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)
                mean = np.nanmean(m, axis=0)
                boots = np.empty((RESAMPLES, kmax))
                for b in range(RESAMPLES):
                    pick = rng.integers(0, len(flies), len(flies))
                    boots[b] = np.nanmean(m[np.concatenate([by_fly[j] for j in pick])], axis=0)
                lo_hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
            have = ~np.isnan(m)
            out[prot][db] = {
                "moved_lights": len(sel),
                "flies": len(flies),
                "mean": [float(x) for x in mean],
                "p2_5": [float(x) for x in lo_hi[0]],
                "p97_5": [float(x) for x in lo_hi[1]],
                "lights_at_volume": [int(x) for x in have.sum(axis=0)],
                "flies_at_volume": [len(set(fly_of[have[:, k]].tolist())) for k in range(kmax)],
            }
    return out


def antipodal_pairs(rows: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = defaultdict(int)
    for r in rows:
        if r.get("antipodal") and "class_positive_side" in r:
            out[f"{r['class_positive_side']} / {r['class_negative_side']}"] += 1
    return dict(out)


def kendall(rows: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    out = {}
    for db in sorted({r["distance_bin"] for r in rows if r["classed"]}):
        per = []
        for fly in sorted({r["fly"] for r in rows}):
            rs = [r for r in rows if r["fly"] == fly and r["classed"] and r["distance_bin"] == db]
            x = np.array([r["setting"] for r in rs])
            y = np.array([float(is_at(r, "at the site")) for r in rs])
            if x.size >= 3 and np.unique(x).size > 1 and np.unique(y).size > 1:
                per.append(float(kendalltau(x, y).statistic))
        out[db] = boot_median(per, rng)
    return out


def summary_of(
    rows: list[dict[str, Any]], protocol: str, rng: np.random.Generator, rng2: np.random.Generator
) -> dict[str, Any]:
    classed = [r for r in rows if r["classed"]]
    land = [r for r in rows if np.isfinite(r["landing_deg"])]
    out: dict[str, Any] = {
        "lights": len(rows),
        "flies": len({r["fly"] for r in rows}),
        "landing_readable": len(land),
        "landing_unreadable": len(rows) - len(land),
        "landing_not_first_clean": sum(1 for r in land if r["landing_volume_offset"]),
        "confirmed": sum(1 for r in land if r.get("confirmed")),
        "amp_ratio_quartiles": np.percentile(
            [r["amp_ratio_to_start"] for r in land if r.get("amp_ratio_to_start") is not None],
            [25, 50, 75],
        ).tolist()
        if land
        else None,
        "classed": len(classed),
        "nearer_than_45": sum(1 for r in rows if r["distance_bin"] == "under 45"),
        "site_within_half_wedge_of_code": sum(
            1 for r in rows if abs(r["site_vs_code_wedge"]) <= HALF_WEDGE
        ),
        "nonflight_any": sum(1 for r in rows if r["nonflight_any"]),
        "settle_s_quartiles": np.percentile(
            [r["settle_s"] for r in rows if r["settle_s"] is not None], [25, 50, 75]
        ).tolist()
        if any(r["settle_s"] is not None for r in rows)
        else None,
        "settle_later_than_2s": sum(1 for r in rows if (r["settle_s"] or 0) > LEFT_OUT),
        "settle_none": sum(1 for r in rows if r["settle_s"] is None),
        "landing_classes": dict(
            sorted(
                {
                    c: sum(1 for r in classed if r.get("landing_class") == c)
                    for c in ("at the start", "between", "at the site", "elsewhere", "unreadable")
                }.items()
            )
        ),
        "antipodal_pairs": antipodal_pairs(rows),
        "cells": cells(rows, protocol, rng, rng2),
    }
    if protocol in POWER_PROTOCOLS:
        sv = [r["start_vs_ref_site"] for r in rows if r["start_vs_ref_site"] is not None]
        out["start_vs_ref_site_abs_quartiles"] = (
            np.percentile(np.abs(sv), [25, 50, 75]).tolist() if sv else None
        )
        out["start_more_than_33_75_from_ref_site"] = int(np.sum(np.abs(sv) > AUTHORS_BOUND_DEG))
        out["start_unreadable"] = sum(1 for r in rows if not np.isfinite(r["start_deg"]))
        out["kendall_tau_setting_vs_at_site"] = kendall(rows, rng)
    return out


def control_vs_pushed(
    pushed: list[dict[str, Any]], control: list[dict[str, Any]], rng: np.random.Generator
) -> dict[str, Any]:
    out = {}
    for db in [f"{lo:g} to {min(hi, 180):g}" for lo, hi in DIST_BINS]:
        sides = {}
        for name, rows in (("bump shifting", pushed), ("control", control)):
            rs = [r for r in rows if r["classed"] and r["distance_bin"] == db]
            flies = sorted({r["fly"] for r in rs})
            med = {
                f: float(
                    np.median(
                        [
                            abs(r["landing_vs_start"])
                            for r in rs
                            if r["fly"] == f and np.isfinite(r["landing_vs_start"])
                        ]
                    )
                )
                for f in flies
                if any(r["fly"] == f and np.isfinite(r["landing_vs_start"]) for r in rs)
            }
            at = {
                f: float(np.mean([is_at(r, "at the site") for r in rs if r["fly"] == f]))
                for f in flies
            }
            sides[name] = (med, at)
        res: dict[str, Any] = {}
        for qi, q in enumerate(("abs landing vs start, median of flies", "at-site share")):
            a = np.array(list(sides["bump shifting"][qi].values()))
            b = np.array(list(sides["control"][qi].values()))
            if a.size and b.size:
                d = [
                    np.median(a[rng.integers(0, a.size, a.size)])
                    - np.median(b[rng.integers(0, b.size, b.size)])
                    for _ in range(RESAMPLES)
                ]
                res[q] = {
                    "bump shifting": float(np.median(a)),
                    "control": float(np.median(b)),
                    "difference": float(np.median(a) - np.median(b)),
                    "interval": np.percentile(d, [2.5, 97.5]).tolist(),
                    "flies": [int(a.size), int(b.size)],
                }
        out[db] = res
    return out


def main(argv: list[str]) -> int:  # noqa: PLR0912, PLR0915  # the run in the spec's order
    root = Path(argv[1])
    warnings.filterwarnings("ignore")
    t0 = time.time()
    inv = json.loads(INVENTORY.read_text())
    rng = np.random.default_rng(seed("resample"))
    rng2 = np.random.default_rng(seed("resample", "third amendment"))
    rng3 = np.random.default_rng(seed("resample", "fourth amendment"))
    tcs: list[tuple[dict[str, Any], list[int], list[float]]] = []
    zips: dict[str, zipfile.ZipFile] = {}
    per_fly: dict[str, Any] = {}
    lights: list[dict[str, Any]] = []
    authors: dict[str, Any] = {}
    sessions = [
        s for s in inv["sessions"] if s["protocol"] in (*TRIAL_PROTOCOLS, *POWER_PROTOCOLS, VE)
    ]
    for s in sorted(sessions, key=lambda x: (x["protocol"], x["session"])):
        z = zips.setdefault(s["zip"], zipfile.ZipFile(root / s["zip"]))
        member = next(
            n
            for n in z.namelist()
            if n.split("/")[-1] == s["file"] and not n.split("/")[-1].startswith("._")
        )
        fly, prot = s["fly_inferred"], s["protocol"]
        if prot == VE:
            vs = visual_session(z, member)
            x = dff(vs["v"])
            ph, amp = pva(x)
            fl = floor_of(x, np.random.default_rng(seed("floor", s["session"])))
            ok = (amp >= fl) & np.isfinite(ph)
            phases = []
            for k in np.unique(vs["label"][vs["dark"]]):
                for r in runs(vs["dark"] & ok & (vs["label"] == k)):
                    phases.append(ph[r])
            rn = multi_lag(phases, vs["dt"])
            rn["volume_s"] = vs["dt"]
            per_fly[f"{prot}|{fly}"] = {
                "protocol": prot,
                "fly": fly,
                "session": s["session"],
                "frames_per_volume": vs["fpv"],
                "zeros_in_lowest_5pct": zeros_in_lowest(vs["v"]),
                "read_noise": rn,
                "floor": fl,
                "dark_floor_share": float((vs["dark"] & ~ok).sum() / vs["dark"].sum()),
            }
            print(prot, fly, "R", rn.get("R"), flush=True)
            continue
        sess = (
            trial_session(z, member, prot)
            if prot in TRIAL_PROTOCOLS
            else power_session(z, member, prot)
        )
        phase_session(sess, s["session"])
        rn = read_noise(sess, LEFT_OUT)
        rn3 = read_noise(sess, LEFT_OUT_BESIDE) if prot != "bump shifting" else None
        fs = floor_shares(sess)
        cp = np.concatenate([g["code_phase"] for g in sess["segments"]])
        ph = np.concatenate([g["phase"] for g in sess["segments"]])
        ok = np.concatenate([g["ok"] for g in sess["segments"]])
        cpd = float(np.median(np.abs(wrap(cp[ok] - ph[ok]))))
        per_fly[f"{prot}|{fly}"] = {
            "protocol": prot,
            "fly": fly,
            "session": s["session"],
            "zeros_in_lowest_5pct": sess["zeros_in_lowest_5pct"],
            "floor": sess["floor"],
            "floor_shares": fs,
            "read_noise": rn,
            "read_noise_3s_left_out": rn3,
            "code_phase_median_abs_diff": cpd,
            "code_phase_over_half_wedge": bool(cpd > HALF_WEDGE),
            "time_fit_max_residual_s": sess["segments"][0].get("time_fit_max_residual_s"),
            "_sess": sess,
        }
        if prot in TRIAL_PROTOCOLS:
            authors[f"{prot}|{fly}"] = authors_trial(sess)
        print(prot, fly, "R", rn.get("R"), "floor", round(sess["floor"], 3), flush=True)

    # Each fly's R for the bounds: its own with at least 100 volumes, else its protocol's median.
    med_r = {}
    for prot in (*TRIAL_PROTOCOLS, *POWER_PROTOCOLS):
        good = [
            v["read_noise"]["R"]
            for v in per_fly.values()
            if v["protocol"] == prot
            and v["read_noise"].get("R", 0) > 0
            and v["read_noise"]["volumes"] >= MIN_R_VOL
        ]
        med_r[prot] = float(np.median(good))
    # Each fly's sigma for the drift-aware bound (D-273's third amendment): its own, from the
    # same line as its R, else its protocol's median, as R takes it.
    med_s = {}
    for prot in (*TRIAL_PROTOCOLS, *POWER_PROTOCOLS):
        med_s[prot] = float(
            np.median(
                [
                    v["read_noise"]["sigma"]
                    for v in per_fly.values()
                    if v["protocol"] == prot
                    and v["read_noise"].get("sigma") is not None
                    and v["read_noise"]["volumes"] >= MIN_R_VOL
                ]
            )
        )
    for key, v in per_fly.items():
        if v["protocol"] == VE:
            continue
        rn = v["read_noise"]
        own = rn.get("R", 0) > 0 and rn["volumes"] >= MIN_R_VOL
        rr, how = (rn["R"], "own") if own else (med_r[v["protocol"]], "protocol median")
        own_s = rn.get("sigma") is not None and rn["volumes"] >= MIN_R_VOL
        sg, sg_how = (rn["sigma"], "own") if own_s else (med_s[v["protocol"]], "protocol median")
        sess = v.pop("_sess")
        rows = lights_of(sess, v["fly"], rr, how, rn.get("unstim_amp_2_5_97_5"), sg, sg_how)
        for row in rows:
            if "_tc" in row:
                tcs.append((row, *row.pop("_tc")))
        lights.extend(rows)
        v["R_used"], v["R_from"] = rr, how
        v["sigma_used"], v["sigma_from"] = sg, sg_how
        if v["protocol"] in POWER_PROTOCOLS:
            authors[key] = {
                "calls": [g["authors"] for g in sess["segments"][0]["lights"] if "authors" in g],
                "threshold_mio10_3": authors_threshold(v["fly"], sess["segments"][0]["lights"])
                if v["protocol"] == "two-site power"
                else None,
            }
            v["own_threshold_rule"] = own_threshold(rows)

    out: dict[str, Any] = {"protocols": {}, "read_noise": {}, "authors": {}}
    for prot in (*TRIAL_PROTOCOLS, *POWER_PROTOCOLS, VE):
        recs = [v for v in per_fly.values() if v["protocol"] == prot]
        rn = {
            q: boot_median(
                [v["read_noise"].get(q) for v in recs if v["read_noise"].get(q) is not None], rng
            )
            for q in ("R", "sqrt_R", "sigma", "jitter_deg")
        }
        rn["flies"] = len(recs)
        rn["no_sigma"] = sum(1 for v in recs if v["read_noise"].get("sigma") is None)
        rn["volume_s"] = float(np.median([v["read_noise"]["volume_s"] for v in recs]))
        if prot != VE:
            rn["floor_shares_median"] = {
                k: float(
                    np.median(
                        [v["floor_shares"][k] for v in recs if v["floor_shares"][k] is not None]
                    )
                )
                for k in ("unstimulated", "under a light", "after a light")
            }
            rn["code_phase_median_abs_diff_median"] = float(
                np.median([v["code_phase_median_abs_diff"] for v in recs])
            )
            rn["code_phase_median_abs_diff_per_fly"] = {
                v["fly"]: round(v["code_phase_median_abs_diff"], 2) for v in recs
            }
            rn["code_phase_flies_over_half_wedge"] = [
                v["fly"] for v in recs if v["code_phase_over_half_wedge"]
            ]
            rn["code_phase_expected_residual"] = (
                "the code's 21-frame moving average, the only step between its phase and this"
                " one on raw F"
            )
            rn["zeros_in_lowest_5pct_per_session"] = {
                v["session"]: v["zeros_in_lowest_5pct"] for v in recs
            }
            rn["R_from_protocol_median"] = sum(1 for v in recs if v["R_from"] != "own")
            if prot != "bump shifting":
                rn["sqrt_R_3s_left_out"] = boot_median(
                    [v["read_noise_3s_left_out"].get("sqrt_R") for v in recs], rng
                )
            rn["sqrt_R_share_of_180"] = (
                rn["sqrt_R"]["median"] / 180.0 if rn["sqrt_R"]["median"] else None
            )
        out["read_noise"][prot] = rn
        if prot != VE:
            out["protocols"][prot] = summary_of(
                [r for r in lights if r["protocol"] == prot], prot, rng, rng2
            )
    out["control_vs_bump_shifting"] = control_vs_pushed(
        [r for r in lights if r["protocol"] == "bump shifting"],
        [r for r in lights if r["protocol"] == "control, no CsChrimson"],
        rng,
    )
    for prot in TRIAL_PROTOCOLS:
        tot: dict[str, int] = defaultdict(int)
        for k, v in authors.items():
            if k.startswith(prot + "|") and v:
                for c, n in v.items():
                    tot[c] += n
        out["authors"][prot] = {
            "classes_mio05": dict(tot),
            "per_fly": {k: v for k, v in authors.items() if k.startswith(prot + "|")},
        }
    for prot in POWER_PROTOCOLS:
        calls = [c for k, v in authors.items() if k.startswith(prot + "|") for c in v["calls"]]
        res = {
            "records": len(calls),
            "annotation_success_1_to_2": sum(c["success_1_to_2"] for c in calls),
            "jump_1_to_2": sum(
                1 for c in calls if c["success_1_to_2"] and c["jump_deg_1_to_2"] > 0
            ),
            "flow_1_to_2": sum(
                1 for c in calls if c["success_1_to_2"] and c["jump_deg_1_to_2"] == 0
            ),
        }
        if prot == "two-site power":
            sc: dict[str, int] = defaultdict(int)
            for c in calls:
                if c["success_1_to_2"]:
                    sc[c["screen_mio10_3"]] += 1
            res["screen_mio10_3_of_successes"] = dict(sc)
            res["passing_jump"] = sum(
                1
                for c in calls
                if c["success_1_to_2"] and c["screen_mio10_3"] == "passes" and c["flow_0_jump_1"]
            )
            res["passing_flow"] = sum(
                1
                for c in calls
                if c["success_1_to_2"]
                and c["screen_mio10_3"] == "passes"
                and not c["flow_0_jump_1"]
            )
            res["threshold_per_fly"] = {
                k.split("|")[1]: v["threshold_mio10_3"]
                for k, v in authors.items()
                if k.startswith(prot + "|")
            }
        out["authors"][prot] = res
    out["own_threshold_rule_per_fly"] = {
        k: v["own_threshold_rule"] for k, v in per_fly.items() if "own_threshold_rule" in v
    }
    out["timecourse_fourth_amendment"] = timecourse(tcs, out["read_noise"], rng3)
    out["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "step4.json").write_text(
        json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8"
    )
    # The lights' record is kept gzipped, under the repository's 1 MB limit.
    (OUT / "step4_lights.json.gz").write_bytes(
        gzip.compress((json.dumps(lights, indent=0, default=float) + "\n").encode(), 9, mtime=0)
    )
    (OUT / "step4_flies.json").write_text(
        json.dumps(per_fly, indent=1, default=float) + "\n", encoding="utf-8"
    )
    print("done in", out["seconds"], "s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
