"""Scout of Kim, Hermundstad, Romani, Abbott and Jayaraman 2019 (Janelia figshare 12106824), step
4 under the D-274 spec approved at Aarushi's second reading
(`docs/bio/2026-11-26_d274_kim2019_scout_spec.md`).

First the instrument check: the authors' per-trial offsets and probe offsets are recomputed from
the flattened files by their own rule and set against the deposited ones. If any lies more than 1°
from its deposited value, the script writes the check and stops. Then, positions only, the scene
read as the input as the bar was in D-266: the read noise of the phase in darkness and of the
offset in the scene, the mapping before, during and after each training, how long the new mapping
holds, the controls, and partial mapping angle by angle. The authors' flight rule selects volumes
after the check and is not a test, with the read on all volumes above the floor beside.

Writes reports/bio/kim2019_scout/step4_check.json, then step4.json and step4_flies.json.gz.

    python -I scripts/bio/scout_kim2019_step4.py EXTRACTED_PLASTICITY_PUB
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import scipy.io as sio

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2019_scout"
INVENTORY = OUT / "inventory.json"
ANG = np.pi - np.pi / 16 - np.arange(16) * 2 * np.pi / 16  # get_pva.m
PLANES, DISCARD_S, PROBE_LAST_S, FLIGHT_RWB = 6, 15.0, 5.0, 0.3
CHECK_DEG, LAGS, RESAMPLES, FLOOR_Q, DARK_LEFT_OUT, WINDOW_S = 1.0, 8, 1000, 95.0, 2.0, 10.0
EXPERIMENTS = ("CsChrimson", "partial mapping")
TRAINING = ("090 offset", "270 offset")


def seed(*parts: object) -> int:
    key = "/".join(["kim2019", *map(str, parts)])
    return int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)


def wrap(a: Any) -> Any:
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def mround(x: float) -> int:
    """MATLAB's round, half away from zero."""
    return int(np.floor(x + 0.5)) if x >= 0 else -int(np.floor(-x + 0.5))


def cmean_deg(a: np.ndarray) -> tuple[float, float]:
    """The mean direction in degrees and the resultant length, as circularMean returns them."""
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    if not a.size:
        return float("nan"), float("nan")
    z = np.exp(1j * np.deg2rad(a)).mean()
    return float(np.rad2deg(np.angle(z))), float(abs(z))


def norm_img(img: np.ndarray) -> np.ndarray:
    """`da_OFFSET_common_offset_calculator.m`'s dF/F per ROI: negatives to zero, F the mean of
    the lowest 10% of the positive values, values above the 97.5th percentile clipped there."""
    out = np.empty_like(img, dtype=float)
    for r in range(img.shape[0]):
        a = np.asarray(img[r], dtype=float).copy()
        a[a < 0] = 0
        b = np.sort(a)
        b = b[b > 0]
        n = b.size
        f = b[: mround(n / 100 * 10)].mean()
        fmax = b[mround(n / 100 * 97.5) - 1]
        a[a > fmax] = fmax
        out[r] = (a - f) / f
    return out


def moving_avg6(a: np.ndarray, sel: np.ndarray) -> np.ndarray:
    """`my_moving_avg.m` with span 6 at the 1-based indices ``sel``, its even-span rule kept."""
    n = a.shape[1]
    c = np.concatenate([np.zeros((a.shape[0], 1)), np.cumsum(a, axis=1)], axis=1)
    lo = np.maximum(1, sel - 3)
    hi = np.minimum(n, sel + 3)
    s = c[:, hi] - c[:, lo - 1]
    cnt = hi - lo + 1
    seven = cnt == 7
    s7 = s[:, seven] - 0.5 * (a[:, lo[seven] - 1] + a[:, hi[seven] - 1])
    out = s / cnt
    out[:, seven] = s7 / 6
    return np.asarray(out)


def get_pva_th(data: np.ndarray) -> np.ndarray:
    """`get_pva.m`, then the authors' sign flip to degrees."""
    x = (data * np.cos(ANG)[:, None]).mean(axis=0)
    y = (data * np.sin(ANG)[:, None]).mean(axis=0)
    th = (np.arctan2(y, x) + np.pi) % (2 * np.pi) - np.pi
    return np.asarray(-np.rad2deg(th))


def pva_norm(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """D-266's normalised vector (volumes by 16), the phase with the authors' sign."""
    w = x - x.min(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        w = w / w.sum(axis=1, keepdims=True)
    z = (w * np.exp(1j * ANG)).sum(axis=1)
    return -np.rad2deg(np.angle(z)), np.abs(z)


def load(path: Path) -> dict[str, Any]:
    d = sio.loadmat(path, squeeze_me=True, struct_as_record=False)
    beh = np.asarray(d["behavior_data"], dtype=float)
    return {
        "img": np.asarray(d["TP_data"], dtype=float),
        "z": np.asarray(d["TP_z"], dtype=float).ravel(),
        "t": np.asarray(d["TP_time"], dtype=float).ravel(),
        "beh": beh,
        "ts": beh[0, np.asarray(d["trials_start_ind"], dtype=int).ravel() - 1],
        "te": beh[0, np.asarray(d["trials_end_ind"], dtype=int).ravel() - 1],
        "desc": [str(x) for x in np.atleast_1d(d["trials_description"])],
    }


def beh_index(s: dict[str, Any]) -> tuple[np.ndarray, int]:
    tb = s["beh"][0]
    i = np.clip(np.searchsorted(tb, s["t"]), 0, tb.size - 1)
    j = np.clip(i - 1, 0, tb.size - 1)
    pick = np.where(np.abs(tb[j] - s["t"]) < np.abs(tb[i] - s["t"]), j, i)
    inexact = int(np.sum(np.abs(tb[pick] - s["t"]) > 1e-9))
    return pick, inexact


# The authors' offsets, per frame, as their code computes them.


def authors_trial(
    s: dict[str, Any], img_n: np.ndarray, bi: np.ndarray, k: int, probe: bool
) -> dict[str, Any]:
    ts, te = s["ts"][k], s["te"][k]
    if probe:
        tw = [ts + 1, te - 1]
    else:
        tw = [max(ts, min(te - DISCARD_S, ts + DISCARD_S)), te]
        if s["desc"][k][:3] == "pro":
            tw = [te - PROBE_LAST_S, te]
    fr = np.flatnonzero((s["t"] >= tw[0]) & (s["t"] <= tw[1])) + 1
    sel = fr - 3
    sel[sel < 1] = 1
    sel = sel[sel <= img_n.shape[1]]
    th = get_pva_th(moving_avg6(img_n, sel))
    tt = bi[fr - 1]
    x_raw = s["beh"][2, tt]
    y_raw = s["beh"][3, tt]
    x = (x_raw / 44 * 180 + 180) % 360 - 180
    rwb = s["beh"][5, tt]
    m = min(th.size, x.size)
    th, x, x_raw, y_raw, rwb, tb = th[:m], x[:m], x_raw[:m], y_raw[:m], rwb[:m], s["beh"][0, tt][:m]
    valid = (rwb > FLIGHT_RWB) & np.isfinite(th - x)
    d = (th[valid] - x[valid]) % 360
    mean, _ = cmean_deg(d)
    out = {"offset": float(wrap(mean)), "window": tw}
    _, r = cmean_deg(x[valid] - th[valid])
    out["circular_variance"] = 1 - r
    if probe:
        keep = y_raw != 1
        xa, tba = x_raw[keep], tb[keep]
        tv, dv = tb[valid], d
        offs: dict[int, list[float]] = defaultdict(list)
        if xa.size:
            cur, init = xa[0], 0
            for ii in range(1, xa.size):
                if xa[ii] == cur:
                    continue
                w0, w1 = tba[init] + 1, tba[ii - 1]
                idx = (tv >= w0) & (tv <= w1)
                if idx.any():
                    offs[int(cur)].append(float(wrap(cmean_deg(dv[idx])[0])))
                init, cur = ii, xa[ii]
        out["probe_offsets"] = {int(k2): v for k2, v in sorted(offs.items())}
    return out


def authors_session(s: dict[str, Any]) -> dict[str, Any]:
    img_n = norm_img(s["img"])
    bi, inexact = beh_index(s)
    trials = [authors_trial(s, img_n, bi, k, probe=False) for k in range(s["ts"].size)]
    probes = {}
    for k in range(s["ts"].size):
        if s["desc"][k][:3] in ("pro", "hal"):
            probes[k + 1] = authors_trial(s, img_n, bi, k, probe=True)["probe_offsets"]
    return {"trials": trials, "probes": probes, "inexact_time_matches": inexact}


def deposited(root: Path) -> dict[str, Any]:
    out = {}
    for name in ("OFFSET04_data.mat", "OFFSET07_data.mat"):
        d = sio.loadmat(root / name, squeeze_me=True, struct_as_record=False)
        for r in np.atleast_1d(d["all_results"]):
            rec: dict[str, Any] = {
                "file": name,
                "bump_offsets": np.asarray(r.bump_offsets, dtype=float).ravel().tolist(),
            }
            if hasattr(r, "probes"):
                pr = {}
                for k, p in enumerate(np.atleast_1d(r.probes)):
                    if hasattr(p, "probe_xpos_list") and np.size(p.probe_xpos_list):
                        pos = np.atleast_1d(p.probe_xpos_list).astype(int)
                        offs = np.atleast_1d(p.offsets)
                        pr[k + 1] = {
                            int(x): np.atleast_1d(o).astype(float).tolist()
                            for x, o in zip(pos, offs, strict=True)
                        }
                rec["probes"] = pr
            out[str(r.fly_id).replace(".mat", "_for_R.mat")] = rec
    return out


def check(root: Path, data_dir: Path) -> dict[str, Any]:
    dep = deposited(root)
    rows, worst, n, bad = {}, 0.0, 0, 0
    for f, rec in dep.items():
        s = load(data_dir / f)
        a = authors_session(s)
        diffs = []
        for k, v in enumerate(rec["bump_offsets"]):
            if k < len(a["trials"]) and np.isfinite(v):
                diffs.append(abs(float(wrap(a["trials"][k]["offset"] - v))))
        pd = []
        for tri, per in rec.get("probes", {}).items():
            mine = a["probes"].get(tri, {})
            for pos, vals in per.items():
                mv = mine.get(pos, [])
                if len(mv) != len(vals):
                    pd.append(float("inf"))
                    continue
                pd.extend(abs(float(wrap(x - y))) for x, y in zip(mv, vals, strict=True))
        allv = np.array(diffs + pd)
        n += allv.size
        bad += int(np.sum(~(allv <= CHECK_DEG)))
        worst = max(worst, float(np.max(allv)) if allv.size else 0.0)
        rows[f] = {
            "deposit": rec["file"],
            "trial_offsets_compared": len(diffs),
            "trial_offsets_max_diff_deg": max(diffs) if diffs else None,
            "probe_offsets_compared": len(pd),
            "probe_offsets_max_diff_deg": max(pd) if pd else None,
            "inexact_time_matches": a["inexact_time_matches"],
        }
        print(
            "check",
            f,
            rows[f]["trial_offsets_max_diff_deg"],
            rows[f]["probe_offsets_max_diff_deg"],
            flush=True,
        )
    return {
        "passes": bad == 0,
        "compared": n,
        "over_1_deg": bad,
        "max_diff_deg": worst,
        "per_fly": rows,
    }


# The scout's own reads, per volume.


def volumes(s: dict[str, Any]) -> dict[str, Any]:
    nf = s["t"].size
    # A volume is every complete cycle of the six planes, wherever it starts: frames whose plane
    # is the first and whose next five frames are the other five in order.
    cyc = np.unique(s["z"])  # the session's six plane depths, in µm, shallow to deep
    if cyc.size != PLANES:
        raise ValueError(f"{cyc.size} plane depths, not {PLANES}")
    starts = np.flatnonzero(s["z"][: nf - PLANES + 1] == cyc[0])
    starts = np.array([i for i in starts if np.all(s["z"][i : i + PLANES] == cyc)], dtype=int)
    fr = starts[:, None] + np.arange(PLANES)[None, :]
    nv = starts.size
    img_n = norm_img(s["img"])
    v = img_n[:, fr].mean(axis=2).T
    t = s["t"][fr].mean(axis=1)
    bi, _ = beh_index(s)
    rwb = s["beh"][5, bi][fr]
    tb = s["beh"][0]
    dt = float(np.median(np.diff(s["t"])))
    t0 = s["t"][fr][:, 0]
    t1 = s["t"][fr][:, -1] + dt
    lo, hi = np.searchsorted(tb, t0), np.searchsorted(tb, t1)
    xang = np.deg2rad((s["beh"][2] / 44 * 180 + 180) % 360 - 180)
    cs = np.concatenate([[0.0], np.cumsum(np.cos(xang))])
    sn = np.concatenate([[0.0], np.cumsum(np.sin(xang))])
    scene = np.rad2deg(np.arctan2(sn[hi] - sn[lo], cs[hi] - cs[lo]))
    ph, amp = pva_norm(v)
    trial = np.full(nv, -1)
    for k in range(s["ts"].size):
        trial[(t >= s["ts"][k]) & (t <= s["te"][k])] = k
    # D-274 as amended after the first run: the floor from the volumes outside the training
    # trials, whose light drives the CsChrimson flies' values far above the rest, applied to
    # every volume.
    # The training trials: the CsChrimson experiment's two offset trials, and partial mapping's
    # half-map trials, whose values in these CsChrimson flies run as high as under the light.
    training = np.isin(
        trial,
        [k for k in range(s["ts"].size) if s["desc"][k] in TRAINING or s["desc"][k][:3] == "hal"],
    )
    fl = float(
        np.nanpercentile(
            pva_norm(
                np.random.default_rng(seed("floor", s["t"][0], nf)).permuted(v[~training], axis=1)
            )[1],
            FLOOR_Q,
        )
    )
    return {
        "t": t,
        "phase": ph,
        "amp": amp,
        "ok": (amp >= fl) & np.isfinite(ph),
        "floor": fl,
        "floor_from": "volumes outside the training trials",
        "training_share": float(training.mean()),
        "flight": np.all(rwb > FLIGHT_RWB, axis=1),
        "scene": scene,
        "offset": wrap(ph - scene),
        "trial": trial,
        "dt": dt * PLANES,
    }


def multi_lag(series: list[np.ndarray], dt: float) -> dict[str, Any]:
    lags = np.arange(1, LAGS + 1)
    ch: dict[int, list[np.ndarray]] = {int(k): [] for k in lags}
    n = 0
    for p in series:
        n += p.size
        for k in lags:
            if p.size > k:
                ch[int(k)].append(wrap(p[k:] - p[:-k]))
    cat = {k: (np.concatenate(v) if v else np.array([])) for k, v in ch.items()}
    var = [float(cat[int(k)].var(ddof=1)) if cat[int(k)].size > 1 else float("nan") for k in lags]
    out: dict[str, Any] = {"volumes": n, "variances": var}
    if np.all(np.isfinite(var)):
        slope, intercept = np.polyfit(lags, var, 1)
        out |= {
            "R": float(intercept / 2),
            "sqrt_R": float(np.sqrt(intercept / 2)) if intercept > 0 else None,
            "sigma": float(np.sqrt(slope / dt)) if slope > 0 else None,
        }
    return out


def runs(mask: np.ndarray) -> list[np.ndarray]:
    idx = np.flatnonzero(mask)
    if not idx.size:
        return []
    return [r for r in np.split(idx, np.flatnonzero(np.diff(idx) != 1) + 1) if r.size]


def place(vol: dict[str, Any], m: np.ndarray) -> dict[str, Any]:
    mean, r = cmean_deg(vol["offset"][m])
    return {"place": mean, "width": 1 - r if np.isfinite(r) else None, "volumes": int(m.sum())}


def trial_mask(vol: dict[str, Any], s: dict[str, Any], k: int, rule: str) -> np.ndarray:
    ts, te = s["ts"][k], s["te"][k]
    lo = max(ts, min(te - DISCARD_S, ts + DISCARD_S))
    m = (vol["trial"] == k) & (vol["t"] >= lo) & vol["ok"]
    if rule == "authors":
        m &= vol["flight"]
    return np.asarray(m)


def scene_trials_before(s: dict[str, Any], first_train: int) -> list[int]:
    bad = ("dark", "random_dots", "090 offset", "270 offset", "two_bar")
    return [
        k
        for k in range(first_train)
        if s["desc"][k] not in bad and s["desc"][k][:3] not in ("pro", "hal")
    ]


def session_reads(s: dict[str, Any], vol: dict[str, Any], exp: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    dark = [
        k for k in range(s["ts"].size) if s["desc"][k] == "dark" and s["te"][k] - s["ts"][k] >= 10
    ]
    ser = []
    for k in dark:
        m = (vol["trial"] == k) & (vol["t"] >= s["ts"][k] + DARK_LEFT_OUT) & vol["ok"]
        ser += [vol["phase"][r] for r in runs(m)]
    out["read_noise_dark"] = multi_lag(ser, vol["dt"])
    if exp == "CsChrimson":
        first = 9
    else:
        hm = [k for k in range(s["ts"].size) if s["desc"][k][:3] == "hal"]
        first = hm[0] if hm else s["ts"].size
    before = scene_trials_before(s, first)
    ser, fl_n, n = [], 0, 0
    for k in before:
        m = trial_mask(vol, s, k, "all")
        ser += [vol["offset"][r] for r in runs(m)]
        fl_n += int((m & vol["flight"]).sum())
        n += int(m.sum())
    out["read_noise_offset_scene"] = multi_lag(ser, vol["dt"])
    out["read_noise_offset_scene"]["trials"] = [k + 1 for k in before]
    out["read_noise_offset_scene"]["flight_share"] = fl_n / n if n else None
    out["floor"] = vol["floor"]
    out["floor_share_dark"] = float(
        1 - np.mean(vol["ok"][np.isin(vol["trial"], dark)]) if dark else np.nan
    )
    return out


def cschrimson_reads(s: dict[str, Any], vol: dict[str, Any]) -> dict[str, Any]:
    nt = s["ts"].size
    places = {}
    for rule in ("authors", "all"):
        places[rule] = {
            k + 1: place(vol, trial_mask(vol, s, k, rule))
            for k in range(nt)
            if s["desc"][k] != "dark"
        }
    out: dict[str, Any] = {"places": places, "descriptions": s["desc"][:nt]}

    def p(rule: str, k: int) -> float:
        return float(places[rule].get(k, {}).get("place", float("nan")))

    for rule in ("authors", "all"):
        tr = {}
        for name, (pre, train, post, bb, ba, later) in {
            "first": (8, 10, 12, 6, 14, (12, 14, 16)),
            "second": (16, 18, 20, 14, 22, (20, 22)),
        }.items():
            if train > nt:
                continue
            att = float(wrap(p(rule, train) - p(rule, pre)))
            act = float(wrap(p(rule, post) - p(rule, pre)))
            b_before = float(wrap(p(rule, pre) - p(rule, bb)))
            b_after = float(wrap(p(rule, ba) - p(rule, post))) if ba <= nt else float("nan")
            spread = np.nanmax(np.abs([b_before, b_after]))
            shifted = bool(np.isfinite(act) and np.isfinite(spread) and abs(act) > spread)
            te_train = s["te"][train - 1]
            ret = {}
            for k in later:
                if k > nt:
                    continue
                shift_k = float(wrap(p(rule, k) - p(rule, pre)))
                mid = (s["ts"][k - 1] + s["te"][k - 1]) / 2 - te_train
                wins = []
                lo = s["ts"][k - 1] + DISCARD_S
                while lo < s["te"][k - 1]:
                    m = (
                        (vol["trial"] == k - 1)
                        & (vol["t"] >= lo)
                        & (vol["t"] < lo + WINDOW_S)
                        & vol["ok"]
                    )
                    if rule == "authors":
                        m &= vol["flight"]
                    pw = place(vol, m)
                    sw = float(wrap(pw["place"] - p(rule, pre)))
                    wins.append(
                        {
                            "from_training_end_s": float(lo + WINDOW_S / 2 - te_train),
                            "shift_deg": sw,
                            "share": sw / act if shifted else None,
                            "volumes": pw["volumes"],
                        }
                    )
                    lo += WINDOW_S
                ret[k] = {
                    "from_training_end_s": float(mid),
                    "shift_deg": shift_k,
                    "share": shift_k / act if shifted else None,
                    "windows": wins,
                }
            during = []
            k0 = train - 1
            m_tr = vol["trial"] == k0
            if m_tr.any():
                tb = s["beh"][0]
                bm = (tb >= s["ts"][k0]) & (tb <= s["te"][k0])
                xs, tbs = s["beh"][2][bm], tb[bm]
                cuts = np.flatnonzero(np.diff(xs) != 0) + 1
                for seg in np.split(np.arange(xs.size), cuts):
                    if not seg.size:
                        continue
                    a0, a1 = tbs[seg[0]] + 1, tbs[seg[-1]]
                    m = m_tr & (vol["t"] >= a0) & (vol["t"] <= a1) & vol["ok"]
                    if rule == "authors":
                        m &= vol["flight"]
                    pw = place(vol, m)
                    during.append(
                        {"x": int(xs[seg[0]]), "place": pw["place"], "volumes": pw["volumes"]}
                    )
            tr[name] = {
                "attempted_read_under_training_light": att,
                "actual": act,
                "share_of_attempted_read_under_training_light": act / att if att else None,
                "baseline_before": b_before,
                "baseline_after": b_after,
                "outside_baselines": shifted,
                "retained": ret,
                "during_read_under_training_light_by_scene_position": during,
                "width_before": places[rule].get(pre, {}).get("width"),
                "width_after": places[rule].get(post, {}).get("width"),
            }
        out[rule] = tr
    return out


def partial_reads(s: dict[str, Any], probes: dict[int, dict[int, list[float]]]) -> dict[str, Any]:
    per = {
        k: {pos: cmean_deg(np.array(v))[0] for pos, v in d.items() if v} for k, d in probes.items()
    }
    kinds = {k: s["desc"][k - 1] for k in per}
    halfs = [k for k in sorted(per) if kinds[k][:3] == "hal"]
    probe_tr = [k for k in sorted(per) if kinds[k][:3] == "pro"]
    out = []
    for h in halfs:
        span = sorted(per[h])
        lo, hi = (span[0], span[-1]) if span else (None, None)
        nxt = min([k for k in halfs if k > h], default=10**9)
        for pos in sorted({p for k in probe_tr for p in per[k]}):
            bef = [k for k in probe_tr if k < h and pos in per[k]]
            aft = [k for k in probe_tr if h < k < nxt and pos in per[k]]
            if not bef or not aft:
                continue
            b = per[bef[-1]][pos]
            a1 = per[aft[0]][pos]
            row = {
                "half_map_trial": h,
                "half_map_kind": kinds[h],
                "span_x": [lo, hi],
                "x": pos,
                "inside": bool(lo is not None and hi is not None and lo <= pos <= hi),
                "before_trial": bef[-1],
                "after_trial": aft[0],
                "change": float(wrap(a1 - b)),
            }
            if len(aft) > 1:
                a2 = per[aft[1]][pos]
                row["second_after_trial"] = aft[1]
                row["change_second_after"] = float(wrap(a2 - b))
                row["first_to_second_after"] = float(wrap(a2 - a1))
            out.append(row)
    return {
        "probe_places": {k: {str(p): v for p, v in d.items()} for k, d in per.items()},
        "changes": out,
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


def summarise(flies: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:  # noqa: PLR0912
    out: dict[str, Any] = {}
    groups = sorted({(v["experiment"], v["group"]) for v in flies.values()})
    for exp, g in groups:
        fl = [v for v in flies.values() if v["experiment"] == exp and v["group"] == g]
        res: dict[str, Any] = {"flies": len(fl)}
        for q in ("read_noise_dark", "read_noise_offset_scene"):
            res[q] = {
                k: boot_median([v["reads"][q].get(k) for v in fl], rng)
                for k in ("R", "sqrt_R", "sigma")
            }
        res["floor_share_dark"] = boot_median([v["reads"]["floor_share_dark"] for v in fl], rng)
        if exp == "CsChrimson":
            for rule in ("authors", "all"):
                rr: dict[str, Any] = {}
                for tn in ("first", "second"):
                    t = [v["cs"][rule][tn] for v in fl if tn in v["cs"][rule]]
                    if not t:
                        continue
                    later: dict[str, Any] = {}
                    for k in sorted({k for x in t for k in x["retained"]}):
                        sh = [x["retained"][k]["share"] for x in t if k in x["retained"]]
                        dg = [x["retained"][k]["shift_deg"] for x in t if k in x["retained"]]
                        tm = [
                            x["retained"][k]["from_training_end_s"] for x in t if k in x["retained"]
                        ]
                        later[str(k)] = {
                            "from_training_end_s": float(np.median(tm)),
                            "share": boot_median(sh, rng),
                            "shift_deg": boot_median(dg, rng),
                        }
                    rr[tn] = {
                        "attempted_read_under_training_light": boot_median(
                            [x["attempted_read_under_training_light"] for x in t], rng
                        ),
                        "actual": boot_median([x["actual"] for x in t], rng),
                        "abs_actual": boot_median([abs(x["actual"]) for x in t], rng),
                        "share_of_attempted_read_under_training_light": boot_median(
                            [x["share_of_attempted_read_under_training_light"] for x in t], rng
                        ),
                        "outside_baselines": sum(x["outside_baselines"] for x in t),
                        "of_flies": len(t),
                        "width_before": boot_median([x["width_before"] for x in t], rng),
                        "width_after": boot_median([x["width_after"] for x in t], rng),
                        "retained": later,
                    }
                res[rule] = rr
        else:
            ch = [c for v in fl for c in v["partial"]["changes"]]
            for side in (True, False):
                name = "inside" if side else "outside"
                per_fly: dict[str, list[float]] = defaultdict(list)
                per_fly2: dict[str, list[float]] = defaultdict(list)
                for v in fl:
                    for c in v["partial"]["changes"]:
                        if c["inside"] == side:
                            per_fly[v["session"]].append(abs(c["change"]))
                            if "first_to_second_after" in c:
                                per_fly2[v["session"]].append(abs(c["first_to_second_after"]))
                res[name] = {
                    "changes": sum(1 for c in ch if c["inside"] == side),
                    "abs_change_per_fly_mean": boot_median(
                        [float(np.mean(x)) for x in per_fly.values()], rng
                    ),
                    "abs_first_to_second_after": boot_median(
                        [float(np.mean(x)) for x in per_fly2.values()], rng
                    ),
                }
        out[f"{exp} | {g}"] = res
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[1])
    data_dir = root / "data" / "plasticity_pub" / "processed_data_sImageTimeStack"
    warnings.filterwarnings("ignore")
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    ck = check(root, data_dir)
    (OUT / "step4_check.json").write_text(
        json.dumps(ck, indent=1, default=float) + "\n", encoding="utf-8"
    )
    print(
        "instrument check passes:",
        ck["passes"],
        "max",
        ck["max_diff_deg"],
        "over 1 deg",
        ck["over_1_deg"],
        "of",
        ck["compared"],
        flush=True,
    )
    if not ck["passes"]:
        print("step 4 stops at the instrument check, as the spec sets")
        return 0
    inv = json.loads(INVENTORY.read_text())
    flies: dict[str, Any] = {}
    for row in sorted(
        inv["sessions"], key=lambda r: (r["experiment"], r.get("group", ""), r["session"])
    ):
        if row["experiment"] not in EXPERIMENTS:
            continue
        s = load(data_dir / row["file"])
        vol = volumes(s)
        rec: dict[str, Any] = {
            "experiment": row["experiment"],
            "group": row.get("group", ""),
            "session": row["session"],
            "reads": session_reads(s, vol, row["experiment"]),
        }
        if row["experiment"] == "CsChrimson":
            rec["cs"] = cschrimson_reads(s, vol)
        else:
            a = authors_session(s)
            rec["partial"] = partial_reads(s, a["probes"])
        flies[row["session"]] = rec
        print(row["experiment"], row.get("group", "")[:30], row["session"], flush=True)
    rng = np.random.default_rng(seed("resample"))
    out: dict[str, Any] = {
        "check": {k: v for k, v in ck.items() if k != "per_fly"},
        "groups": summarise(flies, rng),
    }
    out["seconds"] = round(time.time() - t0, 1)
    (OUT / "step4.json").write_text(
        json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8"
    )
    # The flies' record is kept gzipped, under the repository's 1 MB limit.
    (OUT / "step4_flies.json.gz").write_bytes(
        gzip.compress((json.dumps(flies, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print("done in", out["seconds"], "s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
