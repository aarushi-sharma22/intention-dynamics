"""Read-data controls for the fly hold and drive protocol (D-381, phase 3 of D-377).

Each control is named in the protocol's threat table and runs the protocol's own code in
`fly_hold_drive.py` on Mussells Pires 2024's read data with one thing changed or one split
added. Every number here is exploratory and in sample.

    python -I scripts/bio/fly_hold_drive_controls.py SHARED_DATA_ROOT [OUT_DIR]
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import fly_hold_drive_twins as tw
import scout_mussellspires2024 as inv
import scout_mussellspires2024_step4 as s4

OUT = hd.REPO / "reports" / "bio" / "fly_hold_drive" / "controls"
BOUTS = hd.REPO / "reports" / "bio" / "mussellspires2024_scout" / "bouts.json"
wrap, cmean, csd = s4.wrap, s4.cmean, s4.csd
SYT_FLIES = {str(k) for k in range(1, 10)}  # FC2 flies 1 to 9 carry sytGCaMP7f, 10 to 15 GCaMP7f


@contextmanager
def design(**kw: Any) -> Iterator[None]:
    """The protocol's constants changed for one control, then restored."""
    old = {k: getattr(hd, k) for k in kw}
    for k, v in kw.items():
        setattr(hd, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(hd, k, v)


def load_all(root: Path) -> dict[str, list[dict[str, Any]]]:
    sets: dict[str, list[dict[str, Any]]] = {"EPG": [], "FC2": [], "CHR": [], "CTL": []}
    bouts = {b["recording"]: b["bouts"] for b in json.loads(BOUTS.read_text())["recordings"]}
    for folder in ("EPG_FC2_imaging", "FC2_stimulation"):
        for row in hd.rows_of(root, folder):
            g = row["genotype"]
            r = hd.load(root, row)
            im = inv.table(root / s4.FOLDER[g] / g / f"{row['recording']}_im.h5")
            abf = inv.table(root / s4.FOLDER[g] / g / f"{row['recording']}_abf.h5")
            pre = "pb" if g == "60D05" else "fb"
            rng_ = range(2, 18) if g == "60D05" else range(1, 17)
            raw = np.stack([im[f"{pre}_c1_roi_{j}_F"] for j in rng_], axis=1).astype(float)
            if g == "60D05":
                x = np.empty_like(raw)
                x[:, 0::2], x[:, 1::2] = raw[:, 8:], raw[:, :8]
                raw = x
            r["raw_c1"] = raw
            if f"{pre}_c2_roi_{rng_[0]}_F" in im:
                c2 = np.stack([im[f"{pre}_c2_roi_{j}_F"] for j in rng_], axis=1).astype(float)
                if g == "60D05":
                    x = np.empty_like(c2)
                    x[:, 0::2], x[:, 1::2] = c2[:, 8:], c2[:, :8]
                    c2 = x
                r["raw_c2"] = c2
            r["abf_heading"] = abf["heading"].astype(float)
            r["bouts"] = bouts.get(row["recording"], [])
            key = {
                "60D05": "EPG", "VT065306-AD-VT029306-DBD": "FC2", hd.CHR: "CHR", hd.CONTROL: "CTL",
            }[g]  # fmt: skip
            sets[key].append(r)
    return sets


def with_phase(
    r: dict[str, Any],
    phase: np.ndarray,
    amp: np.ndarray | None = None,
    readable: np.ndarray | None = None,
) -> dict[str, Any]:
    """A copy of the recording read along another axis."""
    out = dict(r)
    out["phase"] = phase
    if amp is not None:
        out["amp"] = amp
    if readable is not None:
        out["readable"] = readable
    return out


def hold_read(
    recs: list[dict[str, Any]], rng: np.random.Generator, settle: float | None = None
) -> dict[str, Any]:
    """The hold side as the protocol reads it, plus the admission test of T11."""
    if settle is None:
        curves = [
            hd.displacement_curve(r, j, "state")
            for r in recs
            for j in hd.jumps(r)
            if j["half"] == "fit"
        ]
        st = hd.settle_time(curves)
        settle = st["settle_s"]
    real = hd.hold_numbers(recs, "state", settle, rng, sham=False)
    sham = hd.hold_numbers(recs, "state", settle, rng, sham=True)
    return {
        "settle_s": settle, "jumps": real["jumps"], "readable": real["readable"],
        "follow": hd.drop(real["follow"]), "hold": real["hold"],
        "sham_follow": hd.drop(sham["follow"]), "admission": tw.admission(real, sham, rng),
        "per_fly_follow": real["follow"].get("per_fly", {}), "rows": real["rows"],
    }  # fmt: skip


def per_fly_mean(rows: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    per: dict[str, list[float]] = {}
    for x in rows:
        if x.get("readable"):
            per.setdefault(x["fly"], []).append(x["follow"])
    return hd.drop(hd.boot_mean({f: float(np.mean(v)) for f, v in per.items()}, rng))


# the hold side


def c_min_frames(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T1: MIN_FRAMES at 2, 3 and 4, with the per-fly spread."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        for mf in (2, 3, 4):
            with design(MIN_FRAMES=mf):
                h = hold_read(sets[name], rng)
            vals = np.array(list(h["per_fly_follow"].values()), dtype=float)
            out[f"{name}_min_frames_{mf}"] = {
                "readable": h["readable"], "follow": h["follow"],
                "per_fly_sd": float(vals.std(ddof=1)) if vals.size > 1 else None,
            }  # fmt: skip
    return out


def c_denominators(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T2: both denominators for both states, GAIN_MIN scanned, the gain at five lags."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        h = hold_read(sets[name], rng)
        gains = {}
        for lag in (0.6, 1.0, 1.4, 2.0, 3.0):
            with design(GAIN_LAG_S=lag):
                per: dict[str, list[float]] = {}
                for r in sets[name]:
                    g = hd.closed_loop_gain(r, "state")["gain"]
                    if np.isfinite(g):
                        per.setdefault(r["fly"], []).append(g)
                gains[str(lag)] = hd.drop(
                    hd.boot_mean({f: float(np.mean(v)) for f, v in per.items()}, rng)
                )
        g1 = gains["1.0"]["mean"]
        alt = {
            "mean": h["follow"]["mean"] / g1,
            "interval": [v / g1 for v in h["follow"]["interval"]],
        }
        out[name] = {
            "follow_90": h["follow"], "hold_90": h["hold"],
            "follow_against_gain": alt, "hold_against_gain": {
                "mean": 1 - alt["mean"],
                "interval": [1 - alt["interval"][1], 1 - alt["interval"][0]],
            },
            "gain_by_lag_s": gains,
            "gain_min_scan": {
                str(gm): ("readable" if g1 >= gm else "not readable")
                for gm in (0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5)
            },
        }  # fmt: skip
    return out


def c_admission(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T11: the admission test for both states, with the shuffled-label follow beside."""
    out = {}
    for name in ("EPG", "FC2"):
        h = hold_read(sets[name], rng)
        out[name] = {k: h[k] for k in ("readable", "follow", "sham_follow", "hold", "admission")}
    return out


def c_bar_as_state(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T13: the bar position itself read as a state through the hold pipeline."""
    out = {}
    for name in ("EPG", "FC2"):
        recs = [
            with_phase(r, r["bar"], np.ones(r["t"].size), np.isfinite(r["bar"])) for r in sets[name]
        ]
        h = hold_read(recs, rng)
        out[name] = {k: h[k] for k in ("settle_s", "readable", "follow", "hold", "admission")}
    return out


def c_ordering(sets: dict[str, Any]) -> dict[str, Any]:
    """T14: the ordering under both rules at 10,000 resamples and 20 seeds, the readable count
    per fly, and the numbers with flies under 4 readable jumps dropped."""
    rng0 = np.random.default_rng(hd.seed("controls", "ordering", "base"))
    g = hold_read(sets["FC2"], rng0)
    c = hold_read(sets["EPG"], rng0)
    gv = np.array(list(g["per_fly_follow"].values()), dtype=float)
    cv = np.array(list(c["per_fly_follow"].values()), dtype=float)
    seeds = []
    for k in range(20):
        rng = np.random.default_rng(hd.seed("controls", "ordering", k))
        n = 10_000
        gd = np.array([np.mean(rng.choice(gv, gv.size)) for _ in range(n)])
        cd = np.array([np.mean(rng.choice(cv, cv.size)) for _ in range(n)])
        g_hold = 1 - np.percentile(gd, [97.5, 2.5])
        c_hold = 1 - np.percentile(cd, [97.5, 2.5])
        diff = np.percentile(cd - gd, [2.5, 97.5])
        seeds.append(
            {
                "goal_hold_interval": g_hold.tolist(),
                "compass_hold_interval": c_hold.tolist(),
                "difference_interval": diff.tolist(),
                "overlap_rule": bool(g_hold[0] > c_hold[1]),
                "difference_rule": bool(diff[0] > 0),
            }
        )
    counts = {}
    for name, h in (("FC2", g), ("EPG", c)):
        per: dict[str, int] = {}
        for x in h["rows"]:
            per[x["fly"]] = per.get(x["fly"], 0) + int(bool(x.get("readable")))
        counts[name] = per
    dropped = {}
    for name, h in (("FC2", g), ("EPG", c)):
        keep = {f: v for f, v in h["per_fly_follow"].items() if counts[name][f] >= 4}
        dropped[name] = hd.drop(hd.boot_mean(keep, rng0))
    return {
        "difference_mean": float(cv.mean() - gv.mean()),
        "seeds_ordered_overlap_rule": sum(s["overlap_rule"] for s in seeds),
        "seeds_ordered_difference_rule": sum(s["difference_rule"] for s in seeds),
        "seeds": seeds, "readable_jumps_per_fly": counts,
        "follow_with_flies_under_4_jumps_dropped": dropped,
    }  # fmt: skip


def c_estimators(sets: dict[str, Any]) -> dict[str, Any]:
    """T15: four estimators of the follow share on each half and on both."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        recs = sets[name]
        curves = [
            hd.displacement_curve(r, j, "state")
            for r in recs
            for j in hd.jumps(r)
            if j["half"] == "fit"
        ]
        settle = hd.settle_time(curves)["settle_s"]
        rows = [hd.follow_of(r, j, "state", settle) for r in recs for j in hd.jumps(r)]
        for half in ("fit", "measure", "both"):
            sub = [x for x in rows if x["readable"] and (half == "both" or x["half"] == half)]
            per: dict[str, list[float]] = {}
            for x in sub:
                per.setdefault(x["fly"], []).append(x["follow"])
            pooled = np.array([x["follow"] for x in sub])
            out[f"{name}_{half}"] = {
                "jumps": len(sub),
                "mean_of_fly_means": float(np.mean([np.mean(v) for v in per.values()])),
                "median_of_fly_medians": float(np.median([np.median(v) for v in per.values()])),
                "pooled_mean": float(pooled.mean()),
                "pooled_median": float(np.median(pooled)),
            }
    return out


def c_fourier(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T16: the EPG rows on the Fourier phase, with the vector's amplitude and floor."""
    recs = [with_phase(r, r["authors_phase"]) for r in sets["EPG"]]
    h = hold_read(recs, rng)
    corr = {
        r["recording"]: s4.corrcc(r["phase"][r["readable"]], r["authors_phase"][r["readable"]])
        for r in sets["EPG"]
    }
    return {
        "fourier": {k: h[k] for k in ("settle_s", "readable", "follow", "hold", "admission")},
        "vector_fourier_correlation_per_recording": corr,
    }


def c_amplitude_selection(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T17: the follow by pre-jump amplitude tercile and by the after window's readable count,
    and the exclusion counts by reason."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        h = hold_read(sets[name], rng)
        amp_of = {}
        for r in sets[name]:
            for j in hd.jumps(r):
                rel = r["t"] - j["onset"]
                m = (rel >= -hd.PRE_S) & (rel < 0)
                amp_of[(r["recording"], j["index"])] = (
                    float(r["amp"][m].mean()) if m.any() else np.nan
                )
        rows = h["rows"]
        amps = np.array([amp_of[(x["recording"], x["index"])] for x in rows])
        terc = np.nanpercentile(amps, [33.3, 66.7])
        by_terc = {}
        for k, (lo, hi) in enumerate(((-np.inf, terc[0]), (terc[0], terc[1]), (terc[1], np.inf))):
            sub = [x for x, a in zip(rows, amps, strict=True) if lo <= a < hi]
            by_terc[f"tercile_{k + 1}"] = per_fly_mean(sub, rng) | {"jumps": len(sub)}
        by_n = {}
        for key, (lo, hi) in {"2": (2, 2), "3": (3, 3), "4+": (4, 99)}.items():
            sub = [x for x in rows if lo <= x["n_after"] <= hi]
            by_n[key] = per_fly_mean(sub, rng) | {"jumps": len(sub)}
        reasons = {
            "frames_before": sum(x["n_before"] < hd.MIN_FRAMES for x in rows),
            "frames_after": sum(x["n_after"] < hd.MIN_FRAMES for x in rows),
            "bar_moved_under_60": sum(
                not (np.isfinite(x["bar_moved_deg"]) and x["bar_moved_deg"] >= hd.BAR_JUMP_MIN_DEG)
                for x in rows
            ),
        }
        out[name] = {"by_amplitude_tercile": by_terc, "by_after_frames": by_n, "excluded": reasons}
    return out


def c_indicator(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T24: the FC2 hold by indicator group."""
    out = {}
    for label, flies in (("sytGCaMP7f_1_to_9", SYT_FLIES), ("GCaMP7f_10_to_15", None)):
        recs = [r for r in sets["FC2"] if (r["fly"] in SYT_FLIES) == (flies is not None)]
        h = hold_read(recs, rng)
        out[label] = {k: h[k] for k in ("readable", "follow", "hold", "admission")} | {
            "flies": sorted({r["fly"] for r in recs}, key=int)
        }
    return out


def c_other_axes(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T9, T12, T27, T30: a random axis with its floor from a second column order, the
    tdTomato vector, and the vector of raw F less each column's median, through the hold
    pipeline with the admission test."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        recs_random, recs_c2, recs_raw = [], [], []
        for r in sets[name]:
            x = r["columns"]
            rng_r = np.random.default_rng(hd.seed(r["recording"], "second order"))
            ph, amp = r["random_phase"], r["random_amp"]
            _, amp2 = s4.pva(x[:, rng_r.permutation(16)])
            floor2 = float(np.percentile(amp2[~r["under_light"]], s4.FLOOR_Q))
            recs_random.append(with_phase(r, ph, amp, ~r["under_light"] & (amp >= floor2)))
            if "raw_c2" in r:
                ph2, amp_c2 = s4.pva(s4.dff(r["raw_c2"]))
                recs_c2.append(
                    with_phase(r, ph2, amp_c2, ~r["under_light"] & np.isfinite(ph2) & (amp_c2 > 0))
                )
            ph3, amp3 = s4.pva(r["raw_c1"] - np.median(r["raw_c1"], axis=0))
            recs_raw.append(with_phase(r, ph3, amp3, r["readable"]))
        for label, recs in (
            ("random_axis_second_order_floor", recs_random),
            ("tdTomato_vector", recs_c2),
            ("raw_less_column_median", recs_raw),
        ):
            if not recs:
                out[f"{name}_{label}"] = {"recordings": 0}
                continue
            h = hold_read(recs, rng)
            share = float(np.mean([r["readable"].mean() for r in recs]))
            out[f"{name}_{label}"] = {
                "recordings": len(recs), "readable_frame_share": share,
                **{k: h[k] for k in ("settle_s", "readable", "follow", "hold", "admission")},
            }  # fmt: skip
    return out


def c_bouts_and_bar(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T9, T28, T29: the follow in and out of menotaxis bouts, by the authors' bar-in-front
    class, and against the fly's own yaw over the read window."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        h = hold_read(sets[name], rng)
        info = {}
        for r in sets[name]:
            ta, xs, hdg = r["abf_t"], r["abf_xstim"], r["abf_heading"]
            for j in hd.jumps(r):
                relb = ta - j["onset"]
                pos = cmean(xs[(relb >= 0) & (relb <= 2)])
                yaw_b = cmean(hdg[(relb >= -hd.PRE_S) & (relb < 0)])
                yaw_a = cmean(hdg[(relb >= h["settle_s"]) & (relb < hd.JUMP_S)])
                info[(r["recording"], j["index"])] = {
                    "bar_in_front": bool(-135 <= pos <= 135),
                    "in_bout": any(b["start_s"] < j["onset"] < b["end_s"] for b in r["bouts"]),
                    "yaw_deg": float(wrap(yaw_a - yaw_b) * j["sign"]),
                }
        rows = [x | info[(x["recording"], x["index"])] for x in h["rows"]]
        rd = [x for x in rows if x["readable"]]
        yaw = np.array([x["yaw_deg"] for x in rd])
        disp = np.array([x["displacement_deg"] for x in rd])
        slope = float(np.polyfit(yaw, disp, 1)[0]) if rd else None
        out[name] = {
            "bar_in_front": per_fly_mean([x for x in rows if x["bar_in_front"]], rng)
            | {"jumps": sum(x["bar_in_front"] for x in rows)},
            "bar_behind": per_fly_mean([x for x in rows if not x["bar_in_front"]], rng)
            | {"jumps": sum(not x["bar_in_front"] for x in rows)},
            "in_bout": per_fly_mean([x for x in rows if x["in_bout"]], rng)
            | {"jumps": sum(x["in_bout"] for x in rows)},
            "outside_bout": per_fly_mean([x for x in rows if not x["in_bout"]], rng)
            | {"jumps": sum(not x["in_bout"] for x in rows)},
            "yaw_under_15": per_fly_mean([x for x in rows if abs(x["yaw_deg"]) < 15], rng)
            | {"jumps": sum(abs(x["yaw_deg"]) < 15 for x in rows)},
            "displacement_on_yaw_slope": slope,
            "yaw_median_abs_deg": float(np.median(np.abs(yaw))) if rd else None,
        }
    return out


def c_jump_sham_shifts(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T20: the jump sham at ten shifts between 20 and 60 s before each jump, excluding shifts
    within 12 s of a real jump."""
    out: dict[str, Any] = {}
    for name in ("EPG", "FC2"):
        h = hold_read(sets[name], rng)
        shifts = {}
        for sh in np.linspace(20, 60, 10):
            with design(SHAM_BEFORE_S=float(sh)):
                sham = hd.hold_numbers(sets[name], "state", h["settle_s"], rng, sham=True)
            shifts[f"{sh:.1f}"] = hd.drop(sham["follow"])
        means = [v["mean"] for v in shifts.values()]
        out[name] = {
            "real_follow": h["follow"]["mean"], "sham_by_shift": shifts,
            "sham_mean_over_shifts": float(np.mean(means)),
            "sham_sd_over_shifts": float(np.std(means)),
            "real_above_every_shift": bool(h["follow"]["mean"] > max(means)),
        }  # fmt: skip
    return out


def c_bump_width(sets: dict[str, Any]) -> dict[str, Any]:
    """T5: the natural bump's width, columns above half the peak, on readable unlit frames."""
    out = {}
    for name in ("FC2", "CHR"):
        widths = []
        for r in sets[name]:
            x = r["columns"][r["readable"]]
            if x.size == 0:
                continue
            x = x - x.min(axis=1, keepdims=True)
            widths.append(float(np.median((x >= 0.5 * x.max(axis=1, keepdims=True)).sum(axis=1))))
        out[name] = {
            "median_columns_above_half_peak": float(np.median(widths)),
            "recordings": len(widths),
        }
    return out


def c_phase_histograms(sets: dict[str, Any]) -> dict[str, Any]:
    """T9, T27, T31: readable inter-light phases in sixteen column bins per recording, their
    concentration, and the per-column mean dF/F0 between lights in both lines."""
    out = {}
    edges = np.linspace(-180, 180, 17)
    for name in ("FC2", "CHR", "CTL"):
        conc, cols = [], []
        for r in sets[name]:
            m = r["readable"].copy()
            if name != "FC2":
                for li in r["lights"]:
                    t = r["t"]
                    m &= ~((t >= t[li["start"]] - 5) & (t < t[min(li["end"], t.size - 1)] + 30))
            if m.sum() < 20:
                continue
            hist, _ = np.histogram(r["phase"][m], bins=edges)
            conc.append(float(hist.max() / hist.sum()))
            cols.append(r["columns"][m].mean(axis=0))
        out[name] = {
            "max_bin_share_median": float(np.median(conc)),
            "max_bin_share_max": float(np.max(conc)),
            "uniform_bin_share": 1 / 16, "per_column_mean_dff": np.mean(cols, axis=0).tolist(),
            "recordings": len(conc),
        }  # fmt: skip
    return out


# the drive side


def drive_read(
    chr_recs: list[dict[str, Any]],
    ctl_recs: list[dict[str, Any]],
    rng: np.random.Generator,
    *,
    fit_half: str = "fit",
    site_of: Any = None,
) -> dict[str, Any]:
    """The drive side as the protocol reads it, the halves and the sites as given."""
    dec = hd.decay_frames(
        [hd.excess_curve(r, li) for r in chr_recs for li in hd.lights(r) if li["half"] == fit_half]
    )
    noise: dict[str, float] = {}
    per: dict[str, list[float]] = {}
    for r in chr_recs + ctl_recs:
        v = hd.read_noise(r, "state")
        if np.isfinite(v):
            per.setdefault(r["fly"], []).append(v)
    noise = {f: float(np.mean(v)) for f, v in per.items()}
    pop = float(np.median(list(noise.values())))
    for r in chr_recs + ctl_recs:
        noise.setdefault(r["fly"], pop)
    offsets = {r["recording"]: hd.light_offset(r, fit_half) for r in chr_recs + ctl_recs}
    if site_of is not None:
        chr_recs = [site_of(r) for r in chr_recs]
        ctl_recs = [site_of(r) for r in ctl_recs]
    kw: dict[str, Any] = {
        "axis": "state", "decay": dec["decay_frames"], "noise": noise, "offsets": offsets,
        "rng": rng,
    }  # fmt: skip
    real = hd.drive_numbers(chr_recs, sham=False, **kw)
    sham = hd.drive_numbers(chr_recs, sham=True, **kw)
    ctl = hd.drive_numbers(ctl_recs, sham=False, **kw)
    chance = sham["heading_share_classed"]["mean"]
    return {
        "decay": dec, "noise": noise, "offsets": offsets, "real": real, "sham": sham,
        "control": ctl,
        "drive_share": hd.rescale(real["heading_share_took"], chance),
        "summary": {
            "decay_frames": dec["decay_frames"], "classed": real["classed"],
            "landing_readable": real["landing_readable"], "took": real["took"],
            "heading_share_classed": hd.drop(real["heading_share_classed"]),
            "sham_classed": hd.drop(sham["heading_share_classed"]),
            "control_classed": hd.drop(ctl["heading_share_classed"]),
            "drive_share": hd.rescale(real["heading_share_took"], chance),
        },
    }  # fmt: skip


def swapped_lights(mode: str) -> Any:
    """The light halves assigned another way: swapped, or by pairs so each half holds both
    sites (T3)."""

    def f(r: dict[str, Any]) -> list[dict[str, Any]]:
        out = []
        for k, li in enumerate(r["lights"], start=1):
            if mode == "swap":
                half = "measure" if k % 2 else "fit"
            else:
                half = "fit" if (k - 1) % 4 < 2 else "measure"
            out.append(li | {"index": k, "half": half})
        return out

    return f


def c_halves(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T3: each half's site composition, the drive numbers with the halves swapped and by
    pairs, and the decay curve per site."""
    comp: dict[str, dict[str, int]] = {"fit": {}, "measure": {}}
    for r in sets["CHR"]:
        for li in hd.lights(r):
            comp[li["half"]][li["site"]] = comp[li["half"]].get(li["site"], 0) + 1
    out: dict[str, Any] = {"site_composition_by_half": comp}
    base = hd.lights
    for mode in ("swap", "pairs"):
        hd.lights = swapped_lights(mode)
        try:
            out[f"halves_{mode}"] = drive_read(sets["CHR"], sets["CTL"], rng)["summary"]
        finally:
            hd.lights = base
    per_site = {}
    for site in ("A", "B"):
        curves = [
            hd.excess_curve(r, li) for r in sets["CHR"] for li in hd.lights(r) if li["site"] == site
        ]
        d = hd.decay_frames(curves)
        per_site[site] = {
            "decay_frames": d["decay_frames"],
            "median_by_frame": d["median_by_frame"][:8],
        }
    out["decay_by_site"] = per_site
    signs: dict[str, dict[str, int]] = {"fit": {}, "measure": {}}
    for name in ("EPG", "FC2"):
        for r in sets[name]:
            for j in hd.jumps(r):
                signs[j["half"]][j["size"]] = signs[j["half"]].get(j["size"], 0) + 1
    out["jump_sign_by_half"] = signs
    return out


def c_light_artefact(sets: dict[str, Any]) -> dict[str, Any]:
    """T4, T25: the excess curve on the control lights, the first-frame amplitude ratio on all
    landings and on the readable ones, and the tdTomato channel in the lit columns before
    against after each light by light index."""
    ctl_curves = [hd.excess_curve(r, li) for r in sets["CTL"] for li in hd.lights(r)]
    ctl_dec = hd.decay_frames([c for c in ctl_curves if c]) if any(ctl_curves) else {}
    excess = {}
    for name in ("CHR", "CTL"):
        vals = []
        for r in sets[name]:
            x, share, t = r["columns"], r["light_share"], r["t"]
            for li in hd.lights(r):
                s_, e_ = li["start"], li["end"]
                lit = share[s_:e_].mean(axis=0) > 0
                pre_m = (t >= t[s_] - hd.LIGHT_PRE_S) & (t < t[s_])
                if pre_m.any() and lit.any() and e_ <= t.size:
                    vals.append(float(x[e_ - 5 : e_][:, lit].mean() - x[pre_m][:, lit].mean()))
        excess[name] = {
            "lights": len(vals), "under_less_pre_dff_median": float(np.median(vals)),
            "share_positive": float(np.mean(np.array(vals) > 0)),
        }  # fmt: skip
    ratios_all, ratios_readable = [], []
    c2_by_index: dict[int, list[float]] = {}
    c1_pre_by_index: dict[int, list[float]] = {}
    for r in sets["CHR"]:
        t, amp, ok = r["t"], r["amp"], r["readable"]
        for li in hd.lights(r):
            s, e = li["start"], li["end"]
            pre = ok & (t >= t[s] - hd.LIGHT_PRE_S) & (t < t[s])
            if pre.sum() < 2 or e >= t.size:
                continue
            ratio = float(amp[e] / amp[pre].mean())
            ratios_all.append(ratio)
            if ok[e]:
                ratios_readable.append(ratio)
            lit = r["light_share"][s:e].mean(axis=0) > 0
            if "raw_c2" in r and lit.any():
                before = (t >= t[s] - hd.LIGHT_PRE_S) & (t < t[s])
                after = (t >= t[e] + 5) & (t < t[e] + 20)
                c2 = r["raw_c2"][:, lit].mean(axis=1)
                c2_by_index.setdefault(li["index"], []).append(
                    float(c2[after].mean() / c2[before].mean())
                )
                c1 = r["raw_c1"][:, lit].mean(axis=1)
                c1_pre_by_index.setdefault(li["index"], []).append(float(c1[before].mean()))
    return {
        "lit_columns_excess_under_light": excess,
        "control_lights_excess": {
            "lights": len([c for c in ctl_curves if c]),
            "decay_frames": ctl_dec.get("decay_frames"),
            "median_by_frame": ctl_dec.get("median_by_frame", [])[:8],
        },
        "first_frame_amplitude_ratio": {
            "all_landings": {"n": len(ratios_all), "median": float(np.median(ratios_all))},
            "readable_landings": {
                "n": len(ratios_readable),
                "median": float(np.median(ratios_readable)) if ratios_readable else None,
            },
        },
        "tdTomato_lit_columns_after_over_before_by_light_index": {
            str(k): float(np.median(v)) for k, v in sorted(c2_by_index.items())
        },
        "c1_lit_columns_pre_light_by_light_index": {
            str(k): float(np.median(v)) for k, v in sorted(c1_pre_by_index.items())
        },
    }


def c_sham_placement(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T20, T21, T33: chance at sham placements 35, 45 and 55 s and before the first light
    only, chance on sham windows passing the landing's readability rule, the classed against
    unclassed sham heading share, and the heading's relaxation after each light."""
    out: dict[str, Any] = {}
    base = drive_read(sets["CHR"], sets["CTL"], rng)
    kw: dict[str, Any] = {
        "axis": "state", "decay": base["decay"]["decay_frames"], "noise": base["noise"],
        "offsets": base["offsets"], "rng": rng,
    }  # fmt: skip
    for sh in (35.0, 45.0, 55.0):
        with design(SHAM_BEFORE_S=sh):
            sham = hd.drive_numbers(sets["CHR"], sham=True, **kw)
        out[f"sham_{int(sh)}_s"] = hd.drop(sham["heading_share_classed"]) | {
            "classed": sham["classed"]
        }
    # before the first light only: each recording's first light's sham window at 35 s
    first = [dict(r) | {"lights": r["lights"][:1]} for r in sets["CHR"]]
    sham1 = hd.drive_numbers(first, sham=True, **kw)
    out["sham_before_first_light"] = hd.drop(sham1["heading_share_classed"]) | {
        "classed": sham1["classed"]
    }
    sham = hd.drive_numbers(sets["CHR"], sham=True, **kw)
    passing = [
        x
        for x in sham["rows"]
        if x.get("classed") and "landing_deg" in x and x.get("heading_share") is not None
    ]
    per: dict[str, list[float]] = {}
    for x in passing:
        per.setdefault(x["fly"], []).append(x["heading_share"])
    out["sham_with_readable_landing"] = hd.drop(
        hd.boot_mean({f: float(np.mean(v)) for f, v in per.items()}, rng)
    ) | {"lights": len(passing)}
    with design(APART_DEG=20.0):
        wide = hd.drive_numbers(sets["CHR"], sham=True, **kw)
    unclassed = [
        x
        for x in wide["rows"]
        if x.get("classed")
        and x.get("heading_share") is not None
        and abs(x["pre_to_site_deg"]) < 45
    ]
    per = {}
    for x in unclassed:
        per.setdefault(x["fly"], []).append(x["heading_share"])
    out["sham_unclassed_20_to_45"] = hd.drop(
        hd.boot_mean({f: float(np.mean(v)) for f, v in per.items()}, rng)
    ) | {"lights": len(unclassed)}
    # the heading's relaxation after each fit-half light, by 5 s bin
    bins = np.arange(0, 60, 5.0)
    dist: dict[float, list[float]] = {b: [] for b in bins}
    for r in sets["CHR"]:
        t, bar, walk = r["t"], r["bar"], r["walking_frames"]
        for li in hd.lights(r):
            if li["half"] != "fit":
                continue
            s, e = li["start"], min(li["end"], t.size - 1)
            pre = walk & (t >= t[s] - hd.LIGHT_PRE_S) & (t < t[s]) & np.isfinite(bar)
            if pre.sum() < 10:
                continue
            h0 = cmean(bar[pre])
            for b in bins:
                m = walk & (t >= t[e] + b) & (t < t[e] + b + 5) & np.isfinite(bar)
                if m.sum() >= 3:
                    dist[b].append(abs(float(wrap(cmean(bar[m]) - h0))))
    out["heading_distance_from_pre_light_by_s_after_light"] = {
        str(int(b)): float(np.median(v)) if v else None for b, v in dist.items()
    }
    return out


def c_random_site(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T12: a random site per light for the drive read."""

    def site_of(r: dict[str, Any]) -> dict[str, Any]:
        rr = np.random.default_rng(hd.seed(r["recording"], "random site"))
        out = dict(r)
        out["lights"] = [li | {"site_deg": float(rr.uniform(-180, 180))} for li in r["lights"]]
        return out

    out: dict[str, Any] = drive_read(sets["CHR"], sets["CTL"], rng, site_of=site_of)["summary"]
    return out


def c_joint_bootstrap(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T18: a joint bootstrap over flies for the classed heading share and the sham chance,
    chance clipped at 0 from below."""
    base = drive_read(sets["CHR"], sets["CTL"], rng)
    real = base["real"]["heading_share_classed"].get("per_fly", {})
    sham = base["sham"]["heading_share_classed"].get("per_fly", {})
    flies = sorted(set(real) & set(sham))
    if len(flies) < 3:
        return {"flies": len(flies)}
    rv = np.array([real[f] for f in flies])
    sv = np.array([sham[f] for f in flies])
    draws = []
    for _ in range(hd.RESAMPLES):
        idx = rng.integers(0, len(flies), len(flies))
        ch = max(0.0, float(sv[idx].mean()))
        draws.append((float(rv[idx].mean()) - ch) / (1 - ch) if ch < 1 else np.nan)
    ch0 = max(0.0, float(sv.mean()))
    return {
        "flies": len(flies), "chance_clipped": ch0,
        "classed_drive_share_joint": {
            "mean": (float(rv.mean()) - ch0) / (1 - ch0),
            "interval": np.nanpercentile(draws, [2.5, 97.5]).tolist(),
        },
        "note": "classed lights, not took lights, since no push took on the draft",
    }  # fmt: skip


def c_floor_after_light(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T26: the floor recomputed on frames at least 10 s after each light's end."""
    recs = []
    for r in sets["CHR"]:
        t = r["t"]
        away = ~r["under_light"]
        for li in r["lights"]:
            away &= ~((t >= t[li["start"]] - 1) & (t < t[min(li["end"], t.size - 1)] + 10))
        rr = np.random.default_rng(hd.seed(r["recording"], "floor"))
        x = r["columns"]
        perm = rr.permuted(np.tile(np.arange(16), (x.shape[0], 1)), axis=1)
        _, amp_null = s4.pva(np.take_along_axis(x, perm, axis=1))
        floor = float(np.percentile(amp_null[away], s4.FLOOR_Q))
        recs.append(
            with_phase(r, r["phase"], r["amp"], ~r["under_light"] & (r["amp"] >= floor))
            | {"floor": floor}
        )
    before = float(np.mean([r["readable"][~r["under_light"]].mean() for r in sets["CHR"]]))
    after = float(np.mean([r["readable"][~r["under_light"]].mean() for r in recs]))
    d = drive_read(recs, sets["CTL"], rng)["summary"]
    return {
        "readable_share_before": before,
        "readable_share_after": after,
        "drive_with_new_floor": d,
    }


def c_pre_window(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T32, T34: the pre-light phases' spread, the share of lights whose first and last 5 s
    differ by over 41°, the drive numbers with a 5 s pre window, and the offset's frame count
    and spread per recording."""
    spreads, changed, total = [], 0, 0
    offsets = {}
    for r in sets["CHR"]:
        t, ph, ok, bar, walk = r["t"], r["phase"], r["readable"], r["bar"], r["walking_frames"]
        for li in hd.lights(r):
            s = li["start"]
            m = ok & (t >= t[s] - hd.LIGHT_PRE_S) & (t < t[s])
            if m.sum() >= 3:
                spreads.append(csd(ph[m]))
            a = ok & (t >= t[s] - hd.LIGHT_PRE_S) & (t < t[s] - hd.LIGHT_PRE_S + 5)
            b = ok & (t >= t[s] - 5) & (t < t[s])
            if a.any() and b.any():
                total += 1
                changed += abs(float(wrap(cmean(ph[b]) - cmean(ph[a])))) > 41
        m = np.zeros(t.size, dtype=bool)
        for li in hd.lights(r):
            if li["half"] == "fit":
                m |= (t >= t[li["start"]] - hd.LIGHT_PRE_S) & (t < t[li["start"]])
        m &= ok & walk & (bar > -135) & (bar < 135)
        offsets[r["recording"]] = {
            "frames": int(m.sum()),
            "spread_deg": csd(wrap(ph[m] - bar[m])) if m.sum() >= 3 else None,
        }
    with design(LIGHT_PRE_S=5.0):
        short = drive_read(sets["CHR"], sets["CTL"], rng)["summary"]
    return {
        "pre_light_phase_spread_median_deg": float(np.median(spreads)),
        "lights_whose_first_and_last_5_s_differ_over_41": {
            "share": changed / max(total, 1),
            "n": total,
        },
        "drive_with_5_s_pre_window": short,
        "offset_frames_and_spread_per_recording": offsets,
        "offset_frames_median": float(np.median([v["frames"] for v in offsets.values()])),
    }


def c_between_site(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T34: the between-site form, the heading under A lights less under B lights over the
    site difference, which needs neither offset nor pre-light goal, with sham A against B."""
    out = {}
    for name in ("CHR", "CTL"):
        per: dict[str, list[float]] = {}
        per_sham: dict[str, list[float]] = {}
        for r in sets[name]:
            t, bar, walk = r["t"], r["bar"], r["walking_frames"]
            for sham, store in ((False, per), (True, per_sham)):
                h: dict[str, list[float]] = {"A": [], "B": []}
                site = {}
                for li in hd.lights(r):
                    s, e = t[li["start"]], t[min(li["end"], t.size - 1)]
                    if sham:
                        s, e = s - hd.SHAM_BEFORE_S, e - hd.SHAM_BEFORE_S
                    m = walk & (t >= s + hd.ACTION_SKIP_S) & (t < e) & np.isfinite(bar)
                    if m.sum() * r["dt"] >= hd.ACTION_MIN_S:
                        h[li["site"]].append(cmean(bar[m]))
                    site[li["site"]] = li["site_deg"]
                if h["A"] and h["B"] and len(site) == 2:
                    dh = wrap(cmean(np.array(h["A"])) - cmean(np.array(h["B"])))
                    ds = wrap(site["A"] - site["B"])
                    if abs(ds) >= hd.APART_DEG:
                        store.setdefault(r["fly"], []).append(float(dh / ds))
        out[name] = {
            "between_site_share": hd.drop(
                hd.boot_mean({f: float(np.mean(v)) for f, v in per.items()}, rng)
            ),
            "between_site_sham": hd.drop(
                hd.boot_mean({f: float(np.mean(v)) for f, v in per_sham.items()}, rng)
            ),
        }
    return out


def c_walking_and_index(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T35, T36, T1: the walking share under the light against the sham window, the heading
    share by walking tercile and by light index, and the drive read as a ratio of sums and as
    a landing-band share beside the mean of ratios."""
    out: dict[str, Any] = {}
    base = drive_read(sets["CHR"], sets["CTL"], rng)
    for name, d in (("CHR", base["real"]), ("CTL", base["control"])):
        walk_real = [x["walk_s"] for x in d["rows"]]
        out[f"{name}_walk_s_under_light_median"] = float(np.median(walk_real))
    out["CHR_walk_s_sham_median"] = float(np.median([x["walk_s"] for x in base["sham"]["rows"]]))
    rows = [
        x for x in base["real"]["rows"] if x.get("classed") and x.get("heading_share") is not None
    ]
    ws = np.array([x["walk_s"] for x in rows])
    terc = np.percentile(ws, [33.3, 66.7])
    by_walk = {}
    for k, (lo, hi) in enumerate(((-np.inf, terc[0]), (terc[0], terc[1]), (terc[1], np.inf))):
        sub = [x for x in rows if lo <= x["walk_s"] < hi]
        per: dict[str, list[float]] = {}
        for x in sub:
            per.setdefault(x["fly"], []).append(x["heading_share"])
        by_walk[f"tercile_{k + 1}"] = hd.drop(
            hd.boot_mean({f: float(np.mean(v)) for f, v in per.items()}, rng)
        ) | {"lights": len(sub)}
    out["heading_share_by_walking_tercile"] = by_walk
    by_index = {}
    for k in range(1, 11):
        sub = [
            x
            for x in base["real"]["rows"] + base["sham"]["rows"]
            if x["index"] == k and x.get("heading_share") is not None and not x["sham"]
        ]
        by_index[str(k)] = float(np.mean([x["heading_share"] for x in sub])) if sub else None
    out["heading_share_by_light_index_classed_mean"] = by_index

    # the other estimators of T1
    def ratio_of_sums(rs: list[dict[str, Any]]) -> float | None:
        """The summed heading change toward the site over the summed site distance."""
        den = np.array([wrap(x["site_heading_deg"] - x["heading_pre_deg"]) for x in rs])
        num = np.array([wrap(x["heading_during_deg"] - x["heading_pre_deg"]) for x in rs])
        return float(np.sum(num * np.sign(den)) / np.sum(np.abs(den))) if rs else None

    def band_share(rs: list[dict[str, Any]]) -> float | None:
        hits = [
            abs(wrap(x["heading_during_deg"] - x["site_heading_deg"])) <= 1.96 * np.sqrt(x["R"])
            for x in rs
        ]
        return float(np.mean(hits)) if rs else None

    sham_rows = [
        x for x in base["sham"]["rows"] if x.get("classed") and x.get("heading_share") is not None
    ]
    out["estimators"] = {
        "mean_of_ratios": {
            "real": base["summary"]["heading_share_classed"]["mean"],
            "sham": base["summary"]["sham_classed"]["mean"],
        },
        "ratio_of_sums": {"real": ratio_of_sums(rows), "sham": ratio_of_sums(sham_rows)},
        "landed_within_band_of_site": {"real": band_share(rows), "sham": band_share(sham_rows)},
    }
    return out


def c_heading_noise(sets: dict[str, Any]) -> dict[str, Any]:
    """T6: the heading's change from a 20 s pre window to a 25 s action window at random
    onsets on the unlit FC2 recordings, the no-light width of the heading share's numerator."""
    rng = np.random.default_rng(hd.seed("controls", "heading noise"))
    changes = []
    for r in sets["FC2"]:
        t, bar, walk = r["t"], r["bar"], r["walking_frames"]
        for on in rng.uniform(t[0] + 25, t[-1] - 35, 20):
            pre = walk & (t >= on - 20) & (t < on) & np.isfinite(bar)
            act = walk & (t >= on + 5) & (t < on + 30) & np.isfinite(bar)
            if pre.sum() >= 10 and act.sum() * r["dt"] >= hd.ACTION_MIN_S:
                changes.append(abs(float(wrap(cmean(bar[act]) - cmean(bar[pre])))))
    return {
        "windows": len(changes),
        "abs_change_median_deg": float(np.median(changes)),
        "abs_change_sd_deg": float(np.std(changes)),
        "share_over_45_deg": float(np.mean(np.array(changes) > 45)),
    }


def c_random_axis_drive(sets: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    """T12: the random axis's readable share on the stimulation recordings, as a number."""
    return {
        "CHR_random_axis_readable_share": float(
            np.mean([r["random_readable"][~r["under_light"]].mean() for r in sets["CHR"]])
        ),
        "CHR_state_readable_share": float(
            np.mean([r["readable"][~r["under_light"]].mean() for r in sets["CHR"]])
        ),
    }


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    root = Path(argv[0])
    out_dir = Path(argv[1]) if len(argv) > 1 else OUT
    sets = load_all(root)
    rng = np.random.default_rng(hd.seed("controls"))
    res: dict[str, Any] = {
        "T1_min_frames": c_min_frames(sets, rng),
        "T2_denominators": c_denominators(sets, rng),
        "T3_halves": c_halves(sets, rng),
        "T4_T25_light_artefact": c_light_artefact(sets),
        "T5_bump_width": c_bump_width(sets),
        "T6_heading_noise": c_heading_noise(sets),
        "T9_T27_T31_phase_histograms": c_phase_histograms(sets),
        "T9_T12_T27_T30_other_axes": c_other_axes(sets, rng),
        "T9_T28_T29_bouts_bar_yaw": c_bouts_and_bar(sets, rng),
        "T12_random_site": c_random_site(sets, rng),
        "T12_random_axis_readability": c_random_axis_drive(sets, rng),
        "T11_admission": c_admission(sets, rng),
        "T13_bar_as_state": c_bar_as_state(sets, rng),
        "T14_ordering": c_ordering(sets),
        "T15_estimators": c_estimators(sets),
        "T16_fourier": c_fourier(sets, rng),
        "T17_amplitude_selection": c_amplitude_selection(sets, rng),
        "T18_joint_bootstrap": c_joint_bootstrap(sets, rng),
        "T20_jump_sham_shifts": c_jump_sham_shifts(sets, rng),
        "T20_T21_T33_sham_placement": c_sham_placement(sets, rng),
        "T24_indicator": c_indicator(sets, rng),
        "T26_floor_after_light": c_floor_after_light(sets, rng),
        "T32_T34_pre_window": c_pre_window(sets, rng),
        "T34_between_site": c_between_site(sets, rng),
        "T35_T36_T1_walking_index_estimators": c_walking_and_index(sets, rng),
    }
    hd.write(out_dir / "controls.json.gz", res)

    def strip(o: Any) -> Any:
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if k not in ("rows", "per_fly", "seeds")}
        if isinstance(o, list):
            return [strip(v) for v in o]
        return o

    (out_dir / "controls_summary.json").write_text(
        json.dumps(strip(res), indent=1, default=float) + "\n"
    )
    print(json.dumps(strip(res), indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
