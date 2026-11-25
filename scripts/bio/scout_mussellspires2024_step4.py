"""D-266, step 4 of the Mussells Pires 2024 scout: reading the goal (4a), drift (4b), landings
after the direct push and the uniformity of goals (4c), and the input push (4d), as the approved
spec sets them (`docs/bio/2026-11-25_d266_mussellspires2024_scout_spec.md`). Neural positions
only: no position is set against behaviour on any light, jump or bout. Behaviour enters as the
authors' stable-stretch rule, as the heading's own drift curve beside the bump's, as the 4a
replication of the authors' phase-to-bar correlation, as the bar-frame alignment of the
secondary pooled test, and as the authors' jump classes counted beside 4d.

Writes reports/bio/mussellspires2024_scout/step4.json.

    python -I scripts/bio/scout_mussellspires2024_step4.py EXTRACTED_SHARED_DATA SOURCE_DATA_XLSX
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import special

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024 as inv
import scout_mussellspires2024_bouts as bt

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mussellspires2024_scout"
FOLDER = {
    "VT065306-AD-VT029306-DBD": "EPG_FC2_imaging",
    "60D05": "EPG_FC2_imaging",
    "VT065306-AD-VT029306-DBD-sytGC7f-Chr": "FC2_stimulation",
    "VT065306-AD-VT029306-DBD-sytGC7f": "FC2_stimulation",
}
SET = {
    "VT065306-AD-VT029306-DBD": "FC2",
    "60D05": "EPG",
    "VT065306-AD-VT029306-DBD-sytGC7f-Chr": "Chr",
    "VT065306-AD-VT029306-DBD-sytGC7f": "control",
}
ANG = np.arange(16) * 2 * np.pi / 16 + np.pi / 16
F0_FRAC, FLOOR_Q, AUTHORS_AMP = 0.05, 95.0, 0.3
LAGS_MULTI, MAX_LAG_S, MIN_FLIES = 8, 60.0, 5
AFTER_LIGHT_S, PRE_S, SETTLED_S, APART_DEG, BAND = 30.0, 20.0, 20.0, 45.0, (0.25, 0.75)
MIN_R_FRAMES, RESAMPLES, NULL_DRAWS, KERNEL_SD_DEG = 100, 1000, 10000, 22.5
SEED = 20261125


def seed(*parts: object) -> int:
    key = "/".join(["mussellspires2024", *map(str, parts)])
    return int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)


def wrap(a: Any) -> Any:
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def cmean(a: np.ndarray) -> float:
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    if not a.size:
        return float("nan")
    z = np.exp(1j * np.deg2rad(a)).mean()
    return float(np.rad2deg(np.angle(z)))


def csd(a: np.ndarray) -> float:
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    r = abs(np.exp(1j * np.deg2rad(a)).mean())
    return float(np.rad2deg(np.sqrt(-2 * np.log(r)))) if a.size and r > 0 else float("nan")


def dff(f: np.ndarray) -> np.ndarray:
    """The code's dF/F0: F0 the mean of each ROI's lowest 5% of frames over the recording."""
    k = int(f.shape[0] * F0_FRAC)
    f0 = np.sort(f, axis=0)[:k].mean(axis=0)
    return np.asarray((f - f0) / f0)


def pva(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The code's `get_pva`: each frame less its minimum, over its sum, weights the columns."""
    w = x - x.min(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        w = w / w.sum(axis=1, keepdims=True)
    z = (w * np.exp(1j * ANG)).sum(axis=1)
    return np.rad2deg(np.angle(z)), np.abs(z)


def fft_phase(cb: np.ndarray) -> np.ndarray:
    """The code's EPG phase: the bridge's Fourier phase at a period of 8.5 glomeruli."""
    d = cb - cb.mean(axis=0)
    n = cb.shape[1] * 100
    four = np.fft.fft(d, n, axis=1)
    with np.errstate(divide="ignore"):
        period = 1.0 / (np.fft.fftfreq(n, 1.0 / 100) / 100)
    idx = int(np.flatnonzero(period <= 8.5)[0])
    return np.asarray(-np.rad2deg(np.angle(four[:, idx])))


def corrcc(a: np.ndarray, b: np.ndarray) -> float:
    """pycircstat's `corrcc`, the circular correlation the authors' `circcorr` calls."""
    a, b = np.deg2rad(a), np.deg2rad(b)
    am, bm = np.angle(np.exp(1j * a).mean()), np.angle(np.exp(1j * b).mean())
    sa, sb = np.sin(a - am), np.sin(b - bm)
    return float(np.sum(sa * sb) / np.sqrt(np.sum(sa**2) * np.sum(sb**2)))


def frame_means(t_abf: np.ndarray, x: np.ndarray, t_im: np.ndarray, circular: bool) -> np.ndarray:
    """A behaviour channel at each frame, the mean of its samples within half a frame period."""
    half = float(np.median(np.diff(t_im))) / 2
    lo = np.searchsorted(t_abf, t_im - half, side="left")
    hi = np.searchsorted(t_abf, t_im + half, side="left")
    if circular:
        c = np.concatenate([[0.0], np.cumsum(np.cos(np.deg2rad(x)))])
        s = np.concatenate([[0.0], np.cumsum(np.sin(np.deg2rad(x)))])
        out = np.rad2deg(np.arctan2(s[hi] - s[lo], c[hi] - c[lo]))
    else:
        c = np.concatenate([[0.0], np.cumsum(x)])
        with np.errstate(invalid="ignore", divide="ignore"):
            out = (c[hi] - c[lo]) / (hi - lo)
    out = np.asarray(out, dtype=float)
    out[hi <= lo] = np.nan
    return out


def runs_of(mask: np.ndarray, label: np.ndarray) -> list[np.ndarray]:
    """Index arrays of consecutive frames where ``mask`` holds and ``label`` stays the same."""
    out = []
    for s, e in inv.runs(mask):
        lab = label[s:e]
        cuts = np.flatnonzero(np.diff(lab) != 0) + 1
        for seg in np.split(np.arange(s, e), cuts):
            if seg.size:
                out.append(seg)
    return out


def recording(row: dict[str, Any], root: Path, bouts: list[dict[str, Any]]) -> dict[str, Any]:
    g, rec = row["genotype"], row["recording"]
    folder = root / FOLDER[g] / g
    im, abf = inv.table(folder / f"{rec}_im.h5"), inv.table(folder / f"{rec}_abf.h5")
    t = im["t"].astype(float)
    n = t.size
    dt = float(np.median(np.diff(t)))
    if g == "60D05":
        cb = dff(np.stack([im[f"pb_c1_roi_{j}_F"] for j in range(2, 18)], axis=1).astype(float))
        x = np.empty_like(cb)
        x[:, 0::2], x[:, 1::2] = cb[:, 8:], cb[:, :8]
        authors_phase = fft_phase(cb)
    else:
        x = dff(np.stack([im[f"fb_c1_roi_{j}_F"] for j in range(1, 17)], axis=1).astype(float))
        authors_phase = None
    phase, amp = pva(x)
    under_light = np.zeros(n, dtype=bool)
    lights = []
    if "stim_pos" in im:
        pos = im["stim_pos"]
        under_light = pos != "inter-trial"
        share = np.stack([im[f"fb_roi_{j}_photostim"] for j in range(1, 17)], axis=1).astype(float)
        site_phase, _ = pva(share)
        for s, e in inv.runs(under_light):
            lights.append(
                {
                    "start": int(s),
                    "end": int(e),
                    "site": str(pos[s]),
                    "site_deg": cmean(site_phase[s:e]),
                }
            )
    # the floor, from each frame's own values in a random column order
    rng = np.random.default_rng(seed(rec, "floor"))
    perm = rng.permuted(np.tile(np.arange(16), (n, 1)), axis=1)
    _, amp_null = pva(np.take_along_axis(x, perm, axis=1))
    ok = ~under_light
    floor = float(np.percentile(amp_null[ok], FLOOR_Q))
    readable = ok & (amp >= floor)
    # the stable frames and their stretch, within the imaging span
    stretch = np.full(n, -1)
    for k, b in enumerate(bouts):
        stretch[(t > b["start_s"]) & (t < b["end_s"])] = k
    stable = stretch >= 0
    # the frames the read noise leaves out in the stimulation set: under a light and 30 s after
    excluded = under_light.copy()
    for li in lights:
        end_t = t[li["end"] - 1] + dt
        excluded |= (t >= t[li["start"]]) & (t < end_t + AFTER_LIGHT_S)
    # behaviour at each frame
    ta = abf["t"].astype(float)
    _, _, dforw, rate = bt.path(abf)
    walk = bt.boxcar(dforw, rate, bt.BOXCAR_S)
    bar = frame_means(ta, abf["xstim"].astype(float), t, circular=True)
    walking = frame_means(ta, walk, t, circular=False)
    # the authors' phase-to-bar offset per recording (`subtract_offset`), for the bar frame only
    oi = (bar > -135) & (bar < 135) & (walking > 1)
    if lights:
        oi &= ~under_light
    offset = cmean(wrap(phase[oi] - bar[oi]))
    return {
        "genotype": g,
        "set": SET[g],
        "recording": rec,
        "fly": row["fly"],
        "t": t,
        "dt": dt,
        "phase": phase,
        "amp": amp,
        "authors_phase": authors_phase,
        "floor": floor,
        "readable": readable,
        "under_light": under_light,
        "stable": stable,
        "stretch": stretch,
        "excluded": excluded,
        "bar": bar,
        "walking": walking,
        "offset": offset,
        "lights": lights,
        "abf_t": ta,
        "abf_xstim": abf["xstim"].astype(float),
        "abf_stimid": abf["stimid"].astype(float),
        "bouts": bouts,
    }


def lag_changes(
    recs: list[dict[str, Any]], key: str, lags: np.ndarray, unwrap: bool, use: str
) -> dict[int, np.ndarray]:
    """Changes over each lag within runs of readable stable frames, pooled over recordings."""
    out: dict[int, list[np.ndarray]] = {int(k): [] for k in lags}
    for r in recs:
        mask = r["readable"] & r["stable"]
        if use == "outside":
            mask &= ~r["excluded"]
        sig = r[key]
        for run in runs_of(mask, r["stretch"]):
            if run.size < 2:
                continue
            p = sig[run]
            if unwrap:
                p = p[0] + np.concatenate([[0.0], np.cumsum(wrap(np.diff(p)))])
            for k in lags:
                if run.size > k:
                    d = p[k:] - p[:-k]
                    out[int(k)].append(d if unwrap else wrap(d))
    return {k: (np.concatenate(v) if v else np.array([])) for k, v in out.items()}


def multi_lag(recs: list[dict[str, Any]], use: str = "all") -> dict[str, Any]:
    lags = np.arange(1, LAGS_MULTI + 1)
    ch = lag_changes(recs, "phase", lags, unwrap=False, use=use)
    var = [float(ch[k].var(ddof=1)) if ch[k].size > 1 else float("nan") for k in lags]
    one = ch[1]
    frames = 0
    for r in recs:
        m = r["readable"] & r["stable"]
        if use == "outside":
            m &= ~r["excluded"]
        frames += int(m.sum())
    out: dict[str, Any] = {"frames": frames, "pairs_lag1": int(one.size), "variances": var}
    if np.all(np.isfinite(var)):
        slope, intercept = np.polyfit(lags, var, 1)
        dt = float(np.median([r["dt"] for r in recs]))
        out |= {
            "slope": float(slope),
            "intercept": float(intercept),
            "R": float(intercept / 2),
            "sigma": float(np.sqrt(slope / dt)) if slope > 0 else None,
            "jitter_deg": csd(one),
        }
    return out


def boot_median(values: dict[str, float], rng: np.random.Generator) -> list[float]:
    keys = [k for k, v in values.items() if v is not None and np.isfinite(v)]
    if len(keys) < 2:
        return [float("nan"), float("nan")]
    arr = np.array([values[k] for k in keys])
    meds = [np.median(arr[rng.integers(0, arr.size, arr.size)]) for _ in range(RESAMPLES)]
    return np.percentile(meds, [2.5, 97.5]).tolist()


def by_fly(recs: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in recs:
        out[r["fly"]].append(r)
    return dict(sorted(out.items(), key=lambda x: int(x[0])))


def step_4a(sets: dict[str, list[dict[str, Any]]], rng: np.random.Generator) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, recs in sets.items():
        use = "outside" if name in ("Chr", "control") else "all"
        flies = {}
        for fly, rr in by_fly(recs).items():
            m = multi_lag(rr, use)
            amp_all = np.concatenate([r["amp"][~r["under_light"]] for r in rr])
            amp_st = np.concatenate([r["amp"][r["stable"] & ~r["under_light"]] for r in rr])
            m |= {
                "recordings": [r["recording"] for r in rr],
                "floor": [r["floor"] for r in rr],
                "amp_quartiles_all": np.percentile(amp_all, [25, 50, 75]).tolist(),
                "amp_quartiles_stable": np.percentile(amp_st, [25, 50, 75]).tolist()
                if amp_st.size
                else None,
            }
            flies[fly] = m
        per_rec = {}
        for r in recs:
            n = r["t"].size
            light = r["under_light"]
            below = (~r["readable"]) & ~light
            st = r["stable"] & ~light
            per_rec[r["recording"]] = {
                "fly": r["fly"],
                "floor": r["floor"],
                "under_light_share": float(light.mean()),
                "below_floor_share_of_lightless": float(below.sum() / max((~light).sum(), 1)),
                "below_floor_share_of_stable": float((below & st).sum() / st.sum())
                if st.any()
                else None,
                "unreadable_share_all": float((light | below).sum() / n),
                "below_authors_0.3_share": float(
                    ((r["amp"] < AUTHORS_AMP) & ~light).sum() / max((~light).sum(), 1)
                ),
                "stable_frames": int(st.sum()),
            }
        ok = {f: v for f, v in flies.items() if "R" in v}
        r_vals = {f: v["R"] for f, v in ok.items()}
        s_vals = {f: v["sigma"] for f, v in ok.items() if v.get("sigma") is not None}
        j_vals = {f: v["jitter_deg"] for f, v in ok.items()}
        sq = {f: float(np.sqrt(v)) if v > 0 else float("nan") for f, v in r_vals.items()}
        out[name] = {
            "flies": flies,
            "recordings": per_rec,
            "flies_with_R": len(r_vals),
            "flies_without_stretch": [f for f, v in flies.items() if "R" not in v],
            "flies_R_not_positive": [f for f, v in r_vals.items() if v <= 0],
            "flies_no_sigma": [f for f, v in ok.items() if v.get("sigma") is None],
            "R_median": float(np.median(list(r_vals.values()))) if r_vals else None,
            "R_interval": boot_median(r_vals, rng),
            "sqrtR_median": float(np.nanmedian(list(sq.values()))) if sq else None,
            "sqrtR_interval": boot_median(sq, rng),
            "sigma_median": float(np.median(list(s_vals.values()))) if s_vals else None,
            "sigma_interval": boot_median(s_vals, rng),
            "jitter_median": float(np.median(list(j_vals.values()))) if j_vals else None,
            "jitter_interval": boot_median(j_vals, rng),
            "floor_median": float(np.median([r["floor"] for r in recs])),
            "floor_range": [
                float(min(r["floor"] for r in recs)),
                float(max(r["floor"] for r in recs)),
            ],
            "unreadable_share_median": float(
                np.median([v["unreadable_share_all"] for v in per_rec.values()])
            ),
            "below_floor_median": float(
                np.median([v["below_floor_share_of_lightless"] for v in per_rec.values()])
            ),
            "below_floor_range": [
                float(min(v["below_floor_share_of_lightless"] for v in per_rec.values())),
                float(max(v["below_floor_share_of_lightless"] for v in per_rec.values())),
            ],
            "below_floor_stable_median": float(
                np.median(
                    [
                        v["below_floor_share_of_stable"]
                        for v in per_rec.values()
                        if v["below_floor_share_of_stable"] is not None
                    ]
                )
            ),
            "below_authors_median": float(
                np.median([v["below_authors_0.3_share"] for v in per_rec.values()])
            ),
            "frame_s": float(np.median([r["dt"] for r in recs])),
        }
    return out


def fly_r(
    a4: dict[str, Any], name: str, fly: str, fallback: str | None = None
) -> tuple[float, str]:
    """The fly's R, or its population's median: for a fly with no stretch, R not positive, or, in
    the stimulation set, fewer than 100 frames outside the lights and the 30 s after them."""
    v = a4[name]["flies"].get(fly, {})
    pool = a4[fallback or name]
    if "R" in v and v["R"] > 0 and (name not in ("Chr", "control") or v["frames"] >= MIN_R_FRAMES):
        return float(v["R"]), "own"
    med = float(
        np.median(
            [
                x["R"]
                for x in pool["flies"].values()
                if "R" in x and x["R"] > 0 and x["frames"] >= MIN_R_FRAMES
            ]
        )
    )
    return med, "population median"


def replication(
    sets: dict[str, list[dict[str, Any]]], deposited: dict[str, float]
) -> dict[str, Any]:
    out = {}
    for name in ("FC2", "EPG"):
        for fly, rr in by_fly(sets[name]).items():
            ph = np.concatenate([r["authors_phase"] if name == "EPG" else r["phase"] for r in rr])
            pv = np.concatenate([r["phase"] for r in rr])
            bar = np.concatenate([r["bar"] for r in rr])
            wk = np.concatenate([r["walking"] for r in rr])
            idx = (wk > 1) & (bar >= -135) & (bar <= 135) & np.isfinite(ph)
            g = rr[0]["genotype"]
            out[f"{g}|{fly}"] = {
                "set": name,
                "ours_authors_phase": corrcc(bar[idx], ph[idx]),
                "ours_population_vector": corrcc(bar[idx], pv[idx]),
                "deposited": deposited.get(f"{g}|{fly}"),
                "frames": int(idx.sum()),
            }
    return out


def step_4b(sets: dict[str, list[dict[str, Any]]], rng: np.random.Generator) -> dict[str, Any]:
    out = {}
    for name in ("FC2", "EPG"):
        recs = sets[name]
        dt = float(np.median([r["dt"] for r in recs]))
        top = round(MAX_LAG_S / dt)
        lags = np.unique(np.round(np.logspace(0, np.log10(top), 28)).astype(int))
        curves = {}
        for kind, key in (("phase", "phase"), ("heading", "bar")):
            per_fly: dict[str, dict[int, tuple[float, int]]] = {}
            for fly, rr in by_fly(recs).items():
                ch = lag_changes(rr, key, lags, unwrap=True, use="all")
                per_fly[fly] = {
                    int(k): (float(v.var(ddof=1)), int(v.size)) for k, v in ch.items() if v.size > 1
                }
            med, lo, hi, nflies, npairs = [], [], [], [], []
            flies = [f for f in per_fly if per_fly[f]]
            boots = np.full((RESAMPLES, lags.size), np.nan)
            picks = [rng.choice(flies, len(flies)) for _ in range(RESAMPLES)]
            for j, k in enumerate(lags):
                vals = {f: per_fly[f][int(k)][0] for f in flies if int(k) in per_fly[f]}
                nflies.append(len(vals))
                npairs.append(int(sum(per_fly[f][int(k)][1] for f in vals)))
                med.append(float(np.median(list(vals.values()))) if vals else float("nan"))
                for b, pick in enumerate(picks):
                    v = [vals[f] for f in pick if f in vals]
                    if v:
                        boots[b, j] = np.median(v)
                iv = (
                    np.nanpercentile(boots[:, j], [2.5, 97.5])
                    if np.isfinite(boots[:, j]).any()
                    else [np.nan, np.nan]
                )
                lo.append(float(iv[0]))
                hi.append(float(iv[1]))
            read = np.array(nflies) >= MIN_FLIES
            plateau = None
            last = int(np.flatnonzero(read)[-1]) if read.any() else None
            if last is not None and lags[last] == lags[-1]:
                diff = boots[:, last : last + 1] - boots
                for j in range(last):
                    if not read[j]:
                        continue
                    iv = np.nanpercentile(diff[:, j], [2.5, 97.5])
                    if iv[0] <= 0 <= iv[1]:
                        plateau = {
                            "lag_frames": int(lags[j]),
                            "lag_s": float(lags[j] * dt),
                            "interval": iv.tolist(),
                        }
                        break
            curves[kind] = {
                "median": med,
                "interval": [lo, hi],
                "flies": nflies,
                "pairs": npairs,
                "plateau": plateau,
                "sixty_s_read": bool(last is not None and lags[last] == lags[-1]),
                "per_fly": {f: {str(k): v[0] for k, v in d.items()} for f, d in per_fly.items()},
            }
        out[name] = {
            "lags_frames": lags.tolist(),
            "lags_s": (lags * dt).tolist(),
            "frame_s": dt,
            **curves,
        }
    return out


def five_mean(phase: np.ndarray, ok: np.ndarray) -> np.ndarray:
    z = np.where(ok, np.exp(1j * np.deg2rad(np.where(ok, phase, 0.0))), 0)
    c = np.convolve(z, np.ones(5), mode="same")
    cnt = np.convolve(ok.astype(float), np.ones(5), mode="same")
    out = np.rad2deg(np.angle(c))
    out[cnt == 0] = np.nan
    return np.asarray(out)


def lights_of(recs: list[dict[str, Any]], a4: dict[str, Any], name: str) -> list[dict[str, Any]]:
    rows = []
    for r in recs:
        t, ph, amp, ok, dt = r["t"], r["phase"], r["amp"], r["readable"], r["dt"]
        rr, how = fly_r(a4, name, r["fly"], fallback="control")
        band = 1.96 * np.sqrt(rr)
        sm = five_mean(ph, ok)
        for k, li in enumerate(r["lights"]):
            s, e = li["start"], li["end"]
            nxt = r["lights"][k + 1]["start"] if k + 1 < len(r["lights"]) else t.size
            pre_m = ok & (t >= t[s] - PRE_S) & (t < t[s])
            pre = cmean(ph[pre_m])
            gap = np.arange(e, nxt)
            t_end = t[nxt - 1] + dt
            set_m = ok & (t >= t_end - SETTLED_S) & (t < t_end) & (np.arange(t.size) >= e)
            settled = cmean(ph[set_m])
            site = li["site_deg"]
            f0 = e
            land = ph[f0] if ok[f0] else float("nan")
            pre_amp = amp[pre_m]
            confirmed = bool(
                pre_amp.size
                and np.percentile(pre_amp, 2.5) <= amp[f0] <= np.percentile(pre_amp, 97.5)
            )
            settle = None
            if np.isfinite(settled):
                hit = np.flatnonzero(np.abs(wrap(sm[gap] - settled)) <= band)
                settle = int(hit[0]) if hit.size else None
            apart = float(wrap(site - pre)) if np.isfinite(pre) else float("nan")
            row = {
                "fly": r["fly"],
                "recording": r["recording"],
                "light": k + 1,
                "site": li["site"],
                "site_deg": site,
                "R": rr,
                "R_from": how,
                "pre_deg": pre,
                "pre_frames": int(pre_m.sum()),
                "landing_deg": float(land),
                "landing_readable": bool(np.isfinite(land)),
                "landing_vs_site": float(wrap(land - site)),
                "landing_vs_pre": float(wrap(land - pre)),
                "settled_vs_site": float(wrap(settled - site)),
                "settled_vs_pre": float(wrap(settled - pre)),
                "settle_frames": settle,
                "settle_s": settle * dt if settle is not None else None,
                "amp_first": float(amp[f0]),
                "amp_pre_mean": float(pre_amp.mean()) if pre_amp.size else None,
                "confirmed": confirmed,
                "pre_to_site_deg": apart,
                "classed": bool(np.isfinite(apart) and abs(apart) >= APART_DEG),
            }
            if row["classed"]:
                sh = wrap(land - pre) / apart if np.isfinite(land) else float("nan")
                lo_hi = sorted(
                    [(wrap(land - pre) - band) / apart, (wrap(land - pre) + band) / apart]
                )
                ret = bool(np.any(np.abs(wrap(sm[gap] - pre)) <= band)) and np.isfinite(pre)
                if not np.isfinite(settled):
                    cls = "unreadable"
                elif ret:
                    cls = "returns"
                elif abs(wrap(settled - site)) <= band:
                    cls = "holds"
                else:
                    cls = "neither"
                row |= {
                    "share": float(sh),
                    "share_interval": [float(lo_hi[0]), float(lo_hi[1])],
                    "class": cls,
                    "settled_share": float(wrap(settled - pre) / apart)
                    if np.isfinite(settled)
                    else None,
                }
            rows.append(row)
    return rows


def summarise_lights(rows: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for site in ("A", "B", "both"):
        mine = [x for x in rows if site == "both" or x["site"] == site]
        flies = sorted({x["fly"] for x in mine}, key=int)
        byf = {f: [x for x in mine if x["fly"] == f] for f in flies}

        def med(key: str, sub: list[dict[str, Any]]) -> float:
            v = [x[key] for x in sub if x.get(key) is not None and np.isfinite(x[key])]
            return float(np.median(v)) if v else float("nan")

        def boot(
            key: str,
            only: str | None = None,
            flies: list[str] = flies,
            byf: dict[str, list[dict[str, Any]]] = byf,
        ) -> list[float]:
            vals = []
            for _ in range(RESAMPLES):
                pick = rng.choice(flies, len(flies))
                sub = [x for f in pick for x in byf[f] if only is None or x[only]]
                vals.append(med(key, sub))
            return np.nanpercentile(vals, [2.5, 97.5]).tolist()

        classed = [x for x in mine if x["classed"]]
        counts = {
            c: sum(x["class"] == c for x in classed)
            for c in ("returns", "holds", "neither", "unreadable")
        }

        def pooled_share(
            cls: str,
            flies: list[str] = flies,
            byf: dict[str, list[dict[str, Any]]] = byf,
            classed: list[dict[str, Any]] = classed,
        ) -> tuple[float, list[float]]:
            def share(group: list[dict[str, Any]]) -> float:
                den = sum(x["class"] in ("returns", "holds", "neither") for x in group)
                return sum(x["class"] == cls for x in group) / den if den else float("nan")

            vals = []
            for _ in range(RESAMPLES):
                pick = rng.choice(flies, len(flies))
                vals.append(share([x for f in pick for x in byf[f] if x["classed"]]))
            return share(classed), np.nanpercentile(vals, [2.5, 97.5]).tolist()

        in_point = sum(BAND[0] <= x["share"] <= BAND[1] for x in classed if np.isfinite(x["share"]))
        in_iv = sum(
            BAND[0] <= x["share_interval"][0] and x["share_interval"][1] <= BAND[1]
            for x in classed
            if np.isfinite(x["share"])
        )
        ret_share, ret_iv = pooled_share("returns")
        hold_share, hold_iv = pooled_share("holds")
        settle = [x["settle_s"] for x in mine if x["settle_s"] is not None]
        per_fly = {}
        for f in flies:
            sub = [x for x in mine if x["fly"] == f]
            v = np.array([x["landing_vs_site"] for x in sub if np.isfinite(x["landing_vs_site"])])
            bs = (
                [np.median(v[rng.integers(0, v.size, v.size)]) for _ in range(RESAMPLES)]
                if v.size > 1
                else []
            )
            per_fly[f] = {
                "lights": len(sub),
                "landing_vs_site_median": float(np.median(v)) if v.size else None,
                "landing_vs_site_interval": np.percentile(bs, [2.5, 97.5]).tolist() if bs else None,
                "landing_vs_pre_median": med("landing_vs_pre", sub),
                "returns": sum(x.get("class") == "returns" for x in sub),
                "holds": sum(x.get("class") == "holds" for x in sub),
                "neither": sum(x.get("class") == "neither" for x in sub),
                "R_from": sub[0]["R_from"],
            }
        out[site] = {
            "lights": len(mine),
            "flies": len(flies),
            "landing_readable": sum(x["landing_readable"] for x in mine),
            "confirmed": sum(x["confirmed"] for x in mine),
            "amp_ratio_quartiles": np.percentile(
                [x["amp_first"] / x["amp_pre_mean"] for x in mine if x["amp_pre_mean"]],
                [25, 50, 75],
            ).tolist(),
            "landing_vs_site_median": med("landing_vs_site", mine),
            "landing_vs_site_interval": boot("landing_vs_site"),
            "landing_vs_pre_median": med("landing_vs_pre", mine),
            "landing_vs_pre_interval": boot("landing_vs_pre"),
            "confirmed_landing_vs_site_median": med(
                "landing_vs_site", [x for x in mine if x["confirmed"]]
            ),
            "confirmed_landing_vs_pre_median": med(
                "landing_vs_pre", [x for x in mine if x["confirmed"]]
            ),
            "settled_vs_site_median": med("settled_vs_site", mine),
            "settled_vs_pre_median": med("settled_vs_pre", mine),
            "pre_to_site_abs_median": float(
                np.median(
                    [abs(x["pre_to_site_deg"]) for x in mine if np.isfinite(x["pre_to_site_deg"])]
                )
            ),
            "settle_s_median": float(np.median(settle)) if settle else None,
            "settle_s_interval": boot("settle_s"),
            "never_settled": sum(x["settle_frames"] is None for x in mine),
            "classed": len(classed),
            "apart_count": len(mine) - len(classed),
            "classes": counts,
            "returns_share": ret_share,
            "returns_interval": ret_iv,
            "holds_share": hold_share,
            "holds_interval": hold_iv,
            "share_median": med("share", classed),
            "share_interval_flies": boot("share", "classed"),
            "in_band_point": int(in_point),
            "in_band_interval": int(in_iv),
            "R_population_median_flies": sorted(
                {x["fly"] for x in mine if x["R_from"] != "own"}, key=int
            ),
            "per_fly": per_fly,
        }
    return out


def chr_against_control(
    chr_rows: list[dict[str, Any]], ctl_rows: list[dict[str, Any]], rng: np.random.Generator
) -> dict[str, Any]:
    out = {}
    for site in ("A", "B", "both"):
        a = [x for x in chr_rows if site == "both" or x["site"] == site]
        b = [x for x in ctl_rows if site == "both" or x["site"] == site]
        fa, fb = sorted({x["fly"] for x in a}), sorted({x["fly"] for x in b})
        ga = {f: [x for x in a if x["fly"] == f] for f in fa}
        gb = {f: [x for x in b if x["fly"] == f] for f in fb}
        res = {}
        for key in ("landing_vs_site", "landing_vs_pre"):

            def med(sub: list[dict[str, Any]], k: str = key) -> float:
                v = [x[k] for x in sub if np.isfinite(x[k])]
                return float(np.median(v)) if v else float("nan")

            d0 = med(a) - med(b)
            ds = []
            for _ in range(RESAMPLES):
                pa, pb = rng.choice(fa, len(fa)), rng.choice(fb, len(fb))
                ds.append(med([x for f in pa for x in ga[f]]) - med([x for f in pb for x in gb[f]]))
            res[key] = {
                "chr": med(a),
                "control": med(b),
                "difference": d0,
                "interval": np.nanpercentile(ds, [2.5, 97.5]).tolist(),
            }
        out[site] = res
    return out


def watson_u2(theta: np.ndarray) -> float:
    u = np.sort(np.mod(theta, 360.0) / 360.0)
    n = u.size
    i = np.arange(1, n + 1)
    return float(
        np.sum((u - (2 * i - 1) / (2 * n)) ** 2) - n * (u.mean() - 0.5) ** 2 + 1 / (12 * n)
    )


def u2_test(stretches: list[np.ndarray], rng: np.random.Generator) -> dict[str, Any]:
    stretches = [s for s in stretches if s.size]
    obs = watson_u2(np.concatenate(stretches)) if stretches else float("nan")
    res: dict[str, Any] = {
        "stretches": len(stretches),
        "frames": int(sum(s.size for s in stretches)),
        "U2": obs,
    }
    if len(stretches) < 2:
        res |= {"p": None, "testable": False}
        return res
    sizes = np.array([s.size for s in stretches])
    allp = np.concatenate(stretches)
    ge = 0
    for _ in range(NULL_DRAWS):
        rot = np.repeat(rng.uniform(0, 360, len(stretches)), sizes)
        ge += watson_u2(allp + rot) >= obs
    res |= {"p": float((ge + 1) / (NULL_DRAWS + 1)), "testable": True}
    return res


def kappa_for(sd_deg: float) -> float:
    target = np.exp(-(np.deg2rad(sd_deg) ** 2) / 2)
    lo, hi = 0.01, 500.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if special.i1e(mid) / special.i0e(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def peaks(stretches: list[np.ndarray]) -> dict[str, Any]:
    stretches = [s for s in stretches if s.size]
    if not stretches:
        return {"peaks": 0, "list": []}
    k = kappa_for(KERNEL_SD_DEG)
    grid = np.arange(-180.0, 180.0, 1.0)
    allp = np.deg2rad(np.concatenate(stretches))
    dens = np.zeros(grid.size)
    g = np.deg2rad(grid)
    for chunk in np.array_split(allp, max(1, allp.size // 5000)):
        dens += np.exp(k * (np.cos(g[:, None] - chunk[None, :]) - 1)).sum(axis=1)
    dens /= dens.sum()  # per degree
    uniform = 1.0 / 360.0
    left, right = np.roll(dens, 1), np.roll(dens, -1)
    idx = np.flatnonzero((dens > left) & (dens >= right) & (dens >= 2 * uniform))
    means = np.array([cmean(s) for s in stretches])
    out = []
    for i in idx:
        # the stretches whose mean lies nearer this peak than any other peak
        d = np.abs(wrap(means[:, None] - grid[idx][None, :]))
        out.append(
            {
                "at_deg": float(grid[i]),
                "height_over_uniform": float(dens[i] / uniform),
                "stretches": int(np.sum(np.argmin(d, axis=1) == list(idx).index(i))),
            }
        )
    return {"peaks": len(idx), "list": out}


def step_4c_uniformity(
    sets: dict[str, list[dict[str, Any]]], rng: np.random.Generator
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name in ("FC2", "control", "Chr"):
        recs = sets[name]
        col, barf, perfly = [], [], {}
        for fly, rr in by_fly(recs).items():
            fly_st = []
            for r in rr:
                m = r["readable"] & r["stable"]
                if name in ("Chr", "control"):
                    m &= ~r["excluded"]
                for k in range(len(r["bouts"])):
                    sel = m & (r["stretch"] == k)
                    if sel.any():
                        fly_st.append(r["phase"][sel])
                        col.append(r["phase"][sel])
                        barf.append(wrap(r["phase"][sel] - r["offset"]))
            perfly[fly] = {
                "test": u2_test(fly_st, rng),
                "peaks": peaks(fly_st),
                "offsets": [r["offset"] for r in rr],
            }
        out[name] = {
            "per_fly": perfly,
            "pooled_column_frame": u2_test(col, rng),
            "pooled_bar_frame": u2_test(barf, rng),
            "pooled_column_peaks": peaks(col),
            "pooled_bar_peaks": peaks(barf),
        }
    return out


def jumps_of(r: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    ta, sid = r["abf_t"], r["abf_stimid"]
    for name, (lo, hi) in inv.JUMPS.items():
        for s, _ in inv.runs((sid > lo) & (sid < hi)):
            out.append({"size": name, "onset": float(ta[s]), "sample": int(s)})
    return sorted(out, key=lambda x: x["onset"])


def step_4d(
    sets: dict[str, list[dict[str, Any]]], a4: dict[str, Any], rng: np.random.Generator
) -> dict[str, Any]:
    res: dict[str, Any] = {}
    for name in ("FC2", "EPG"):
        rows = []
        for r in sets[name]:
            t, ph, ok, amp = r["t"], r["phase"], r["readable"], r["amp"]
            rr, how = fly_r(a4, name, r["fly"])
            for j in jumps_of(r):
                rel = t - j["onset"]
                b, a = ok & (rel >= -1) & (rel < 0), ok & (rel >= 1) & (rel <= 2)
                row = {
                    "fly": r["fly"],
                    "recording": r["recording"],
                    "size": j["size"],
                    "R": rr,
                    "R_from": how,
                    "n_before": int(b.sum()),
                    "n_after": int(a.sum()),
                }
                if b.any() and a.any():
                    mv = float(wrap(cmean(ph[a]) - cmean(ph[b])))
                    bound = 1.96 * np.sqrt(rr / b.sum() + rr / a.sum())
                    row |= {
                        "readable": True,
                        "movement": mv,
                        "bound": float(bound),
                        "moves": bool(abs(mv) > bound),
                        "moves_literal": bool(abs(mv) > np.sqrt(rr)),
                    }
                else:
                    row |= {"readable": False}
                # the authors' classes, counted beside and never joined to the movement
                ta, xs = r["abf_t"], r["abf_xstim"]
                relb = ta - j["onset"]
                jump_pos = cmean(xs[(relb >= 0) & (relb <= 2)])
                goal = cmean(xs[(relb >= -5) & (relb < 0)])
                after = cmean(xs[(relb >= 5) & (relb < 10)])
                in_bout = any(bb["start_s"] < j["onset"] < bb["end_s"] for bb in r["bouts"])
                amp_during = float(np.mean(amp[(rel >= 0) & (rel <= 2)]))
                row["authors"] = {
                    "bar_in_front": bool(-135 <= jump_pos <= 135),
                    "in_bout": bool(in_bout),
                    "amplitude_above_0.3": bool(amp_during > AUTHORS_AMP),
                    "corrected": bool(abs(wrap(after - goal)) < 45),
                }
                # the authors' ED Fig. 3e reading on their phase, for its replication only
                aph = r["authors_phase"] if name == "EPG" else ph
                z = (rel >= -1) & (rel <= 0)
                w = (rel >= 1) & (rel <= 2)
                zeroed = wrap(aph[w] - cmean(aph[z]))
                row["authors_zeroed_during"] = (zeroed * (1 if j["size"] == "+90" else -1)).tolist()
                rows.append(row)
        summary = {}
        for size in ("+90", "-90", "both"):
            mine = [x for x in rows if size == "both" or x["size"] == size]
            flies = sorted({x["fly"] for x in mine}, key=int)
            byf = {f: [x for x in mine if x["fly"] == f] for f in flies}

            def pooled(sub: list[dict[str, Any]], key: str) -> float:
                rd = [x for x in sub if x["readable"]]
                return sum(x[key] for x in rd) / len(rd) if rd else float("nan")

            def boot(
                key: str, byf: dict[str, list[dict[str, Any]]] = byf, flies: list[str] = flies
            ) -> list[float]:
                vals = []
                for _ in range(RESAMPLES):
                    pick = rng.choice(flies, len(flies))
                    vals.append(pooled([x for f in pick for x in byf[f]], key))
                return np.nanpercentile(vals, [2.5, 97.5]).tolist()

            flipped = defaultdict(list)
            for x in mine:
                if x["readable"]:
                    flipped[x["fly"]].append(x["movement"] * (1 if x["size"] == "+90" else -1))
            auth = [x["authors"] for x in mine]
            summary[size] = {
                "jumps": len(mine),
                "flies": len(flies),
                "readable": sum(x["readable"] for x in mine),
                "moved": sum(x.get("moves", False) for x in mine),
                "moved_share": pooled(mine, "moves"),
                "moved_interval": boot("moves"),
                "moved_literal": sum(x.get("moves_literal", False) for x in mine),
                "moved_literal_share": pooled(mine, "moves_literal"),
                "moved_literal_interval": boot("moves_literal"),
                "flipped_median_per_fly": {f: float(np.median(v)) for f, v in flipped.items()},
                "R_population_median_flies": sorted(
                    {x["fly"] for x in mine if x["R_from"] != "own"}, key=int
                ),
                "authors_counts": {
                    "bar_in_front": sum(a["bar_in_front"] for a in auth),
                    "in_bout": sum(a["in_bout"] for a in auth),
                    "amplitude_above_0.3": sum(a["amplitude_above_0.3"] for a in auth),
                    "corrected": sum(a["corrected"] for a in auth),
                    "uncorrected": sum(not a["corrected"] for a in auth),
                    "all_four": sum(all(a.values()) for a in auth),
                },
            }
        # the ED Fig. 3e replication: their selection by the bar and the amplitude, no floor
        rep = {}
        for fly in sorted({x["fly"] for x in rows}, key=int):
            v = [
                z
                for x in rows
                if x["fly"] == fly
                and x["authors"]["bar_in_front"]
                and x["authors"]["amplitude_above_0.3"]
                for z in x["authors_zeroed_during"]
            ]
            rep[fly] = cmean(np.array(v)) if v else None
        res[name] = {
            "summary": summary,
            "ED_Fig_3e_replication": rep,
            "jumps": [{k: v for k, v in x.items() if k != "authors_zeroed_during"} for x in rows],
        }
    return res


def main(argv: list[str]) -> int:
    root, xlsx = Path(argv[1]), Path(argv[2])
    rng = np.random.default_rng(SEED)
    inventory = json.loads((OUT / "inventory.json").read_text())["recordings"]
    bouts = {
        r["recording"]: r["bouts"]
        for r in json.loads((OUT / "bouts.json").read_text())["recordings"]
    }
    sets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in inventory:
        r = recording(row, root, bouts[row["recording"]])
        sets[r["set"]].append(r)
        print(r["set"], r["recording"], flush=True)
    sheet = {n: bt.sheet(xlsx, n) for n in ("ED_Fig_1a", "ED_Fig_3e", "Fig_1o")}
    dep = {
        n: {f"{x[0]}|{x[1]}": float(x[2]) for x in v[1:] if len(x) > 2 and x[2]}
        for n, v in sheet.items()
    }
    a4 = step_4a(sets, rng)
    print("4a", flush=True)
    rep = replication(sets, dep["ED_Fig_1a"])
    b4 = step_4b(sets, rng)
    print("4b", flush=True)
    chr_rows, ctl_rows = (
        lights_of(sets["Chr"], a4, "Chr"),
        lights_of(sets["control"], a4, "control"),
    )
    c4 = {
        "Chr": summarise_lights(chr_rows, rng),
        "control": summarise_lights(ctl_rows, rng),
        "chr_against_control": chr_against_control(chr_rows, ctl_rows, rng),
        "lights": {"Chr": chr_rows, "control": ctl_rows},
    }
    print("4c lights", flush=True)
    c4["uniformity"] = step_4c_uniformity(sets, rng)
    print("4c uniformity", flush=True)
    d4 = step_4d(sets, a4, rng)
    print("4d", flush=True)
    record = {
        "4a": a4,
        "4a_replication": rep,
        "4b": b4,
        "4c": c4,
        "4d": d4,
        "deposited": {"ED_Fig_3e": dep["ED_Fig_3e"], "Fig_1o": dep["Fig_1o"]},
        "mouse": {
            "Chen 2021": {"sessions": 135, "units": 127, "bin_s": 0.05, "R": 0.542, "sigma": 0.893},
            "Inagaki 2019": {"sessions": 21, "units": 48, "bin_s": 0.05, "R": 1.83, "sigma": 1.66},
        },
    }
    (OUT / "step4.json").write_text(
        json.dumps(record, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else str(o))
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
