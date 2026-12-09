"""The fly prediction's dress rehearsal (D-358) on D-273's read two-site and three-site power flies,
exploratory and in-sample for the landscape row's k, with the protocol's own functions
(`fly_prediction.py`). None of the 11 unseen flies is opened.

These flies do not have the 11 flies' layout, so the rehearsal departs from the protocol where the
files force it, and each departure is written into the record:

- No dark trial. Each session is one continuous recording, its first light 11 to 37 s in. The dark
  trial's place is taken by the imaging before the first light, read from the recording's start as
  the engine reads a trial from its anchor. sigma, R and k are fitted there.
- Behaviour only inside each light's record, from about 1.5 s before its first window to about
  3.6 s after its end. So g, the closed-loop check and the bar check are read on the records'
  windows before each light, and the lit trials are read on the raw phase, g reported and not
  applied, since the heading is missing at the later read.
- Each light has two windows, 3.9 s and 3.2 s, so the light runs from the first window's onset to
  the second's end. The next light starts 6.2 s or more after a light's end, after the later read,
  and the return against time stops at the next light's onset.

The interval on each fly's k is the 2.5% and 97.5% points of k refitted on 200 parametric draws
of the engine at the fly's fitted numbers, on the stretch's own length and readable volumes.

Writes reports/bio/fly_prediction/rehearsal.json.gz at the longer wait, the first design's, and
rehearsal_chosen.json.gz when run with `chosen`, the wait D-362 chose, for D-369's per-fly table.

    python -I scripts/bio/fly_prediction_rehearsal.py KIM2017_DIR [OUT] [longer|chosen]
"""

from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
import time
import warnings
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_prediction as fp
import m5_readers as rd
import scout_kim2017_step4 as s4

REPO = fp.REPO
PROTOCOLS = ("two-site power", "three-site power")
BOOT = 200
SEED = 20261211
WINDOWS: dict[str, dict[str, float]] = {
    "longer": {"wait_s": fp.WAIT_S, "read_from": fp.READ_FROM_S, "read_to": fp.READ_TO_S},
    "chosen": {
        "wait_s": fp.CHOSEN_WAIT_S,
        "read_from": fp.CHOSEN_READ_S[0],
        "read_to": fp.CHOSEN_READ_S[1],
    },
}


def later(window: dict[str, float]) -> list[tuple[float, float]]:
    """Twelve half-second windows after the landing's, for the return against time."""
    end = window["wait_s"] + fp.LAND_S
    return [(end + 0.5 * i, end + 0.5 * (i + 1)) for i in range(12)]


def frames_of(recs: Any, nf: int) -> dict[str, np.ndarray]:
    """The behaviour channels on the recording's frames, nan where no record covers a frame."""
    out = {c: np.full(nf, np.nan) for c in ("Xpos", "Ypos", "L_R", "LWB", "Freq")}
    for t in recs:
        idx = np.asarray(t.tp_idx, dtype=int).ravel() - 1
        b = t.behavior_downsampled_to_TP
        for c, arr in out.items():
            arr[idx] = np.asarray(getattr(b, c), dtype=float).ravel()
    return out


def session(z: zipfile.ZipFile, member: str) -> dict[str, Any]:
    r = s4.load(z, member)
    recs = np.atleast_1d(r.trials)
    roi_a = np.atleast_1d(r.ROIs)[0].ROI_A
    img_s = s4.ser(roi_a, "time_series_even")
    fpv = int(recs[0].TP_info.n_frames_per_volume)
    idx = np.concatenate([np.asarray(t.tp_idx, dtype=float).ravel() for t in recs])
    tt = np.concatenate([np.asarray(t.tp_time, dtype=float).ravel() for t in recs])
    a, c = np.polyfit(idx, tt, 1)
    nf = img_s.shape[1]
    tf = a * (np.arange(nf) + 1) + c
    img, vf, vl = s4.volumes(img_s, fpv)
    nv = img.shape[0]
    close = (np.arange(nv) + 1) * fpv - 1
    beh = frames_of(recs, nf)
    with np.errstate(invalid="ignore"):
        x = beh["Xpos"][close]
        lights = []
        for t in recs:
            s1 = int(np.asarray(t.stm_1st_tw_idx).ravel()[0])
            e2 = int(np.asarray(t.stm_2nd_tw_idx).ravel()[-1])
            lights.append(
                {
                    "rec_first": int(np.asarray(t.tp_idx).ravel()[0]),
                    "s1": s1,
                    "e": e2,
                    "setting_ref": float(np.atleast_1d(t.powerBox_stm_pwr_ref).ravel()[0]),
                    "setting": float(np.atleast_1d(t.powerBox_stm_pwr_2nd).ravel()[0]),
                }
            )
    return {
        "img": img,
        "vf": vf,
        "vl": vl,
        "t": s4.frame_means(tf, nv, fpv),
        "t_frame": tf,
        "x": x,
        "bar": beh["Ypos"][close] > fp.BAR_Y,
        "has_beh": np.isfinite(x),
        "lr": np.nanmean(beh["L_R"][: nv * fpv].reshape(nv, fpv), axis=1),
        "lwb": np.nanmean(beh["LWB"][: nv * fpv].reshape(nv, fpv), axis=1),
        "freq": np.nanmean(beh["Freq"][: nv * fpv].reshape(nv, fpv), axis=1),
        "lights": lights,
        "fpv": fpv,
    }


def boot_k(fit: dict[str, Any], ok: np.ndarray, dt: float, rng: np.random.Generator) -> list[float]:
    ks = []
    n = ok.size
    for _ in range(BOOT):
        z = np.zeros(n)
        keep = math.exp(-fit["k"] * dt)
        sd = fit["sigma"] * math.sqrt((1 - keep**2) / (2 * fit["k"]) if fit["k"] > 1e-9 else dt)
        e = rng.standard_normal(n)
        for j in range(1, n):
            z[j] = z[j - 1] * keep + sd * e[j]
        read = np.asarray(fp.wrap(z + math.sqrt(fit["R"]) * rng.standard_normal(n)))
        read[~ok] = np.nan
        line = fp.line_fit([read], dt)
        ks.append(fp.k_fit([read], dt, line["sigma"], line["R"])["k"])
    return np.nanpercentile(ks, [2.5, 97.5]).tolist()


def fly(
    sess: dict[str, Any], name: str, rng: np.random.Generator, window: dict[str, float]
) -> dict[str, Any]:
    v = sess
    dt = float(np.median(np.diff(v["t"])))
    first = v["lights"][0]["s1"]
    pre = v["vl"] < first
    floor = fp.dark_floor(v["img"][pre], name)
    phase, _ = fp.phase_of(v["img"], floor)
    # sigma, R and k on the imaging before the first light, from the recording's start
    stand = phase[pre]
    line = fp.line_fit([stand], dt)
    kk = fp.k_fit([stand], dt, line["sigma"], line["R"])
    fit = {"sigma": line["sigma"], "R": line["R"], "k": kk["k"], "g": 0.0}
    # g and the checks on each record's window before its light
    bumps, heads, bars, dh, lr, fly273, flyau = [], [], [], [], [], [], []
    for li in v["lights"]:
        w = (v["vf"] >= li["rec_first"]) & (v["vl"] < li["s1"]) & v["has_beh"]
        if w.sum() < 6:
            continue
        h = np.rad2deg(np.unwrap(np.deg2rad(rd.bar_deg(v["x"][w] - 1))))
        bumps.append(phase[w])
        heads.append(h)
        bars.append(v["bar"][w])
        dh.append(np.diff(h))
        lr.append(v["lr"][w][1:])
        fly273.append(~((v["lwb"][w] < 2) & (v["freq"][w] < 1)))
        flyau.append(v["lwb"][w] > 2)
    gain = fp.gain_fit(bumps, heads)
    dhc, lrc = np.concatenate(dh), np.concatenate(lr)
    loop_r = float(np.corrcoef(dhc, lrc)[0, 1]) if np.std(dhc) > 0 else float("nan")
    checks = {
        "bar_volumes_before_lights": int(np.concatenate(bars).sum()),
        "no_bar": bool(not np.concatenate(bars).any()),
        "loop_r": loop_r,
        "closed_loop": bool(math.isfinite(loop_r) and abs(loop_r) >= fp.LOOP_R),
        "stand_in_volumes": int(pre.sum()),
        "stand_in_s": float(pre.sum() * dt),
        "stand_in_volumes_with_behaviour": int((pre & v["has_beh"]).sum()),
    }
    k_int = boot_k(fit, np.isfinite(stand), dt, rng) if math.isfinite(fit["k"]) else [None, None]
    # the lit trials on the raw phase, by the protocol's windows
    qs, qf, rows = [], [], []
    ons = [float(v["t_frame"][li["s1"] - 1]) for li in v["lights"]] + [math.inf]
    for j, li in enumerate(v["lights"]):
        on, off = ons[j], float(v["t_frame"][li["e"] - 1])
        bar_after = bool(v["bar"][(v["t"] >= on) & v["has_beh"]].any())
        q = fp.trial_quantity(phase, v["t"], on, off, **window)
        during, n_d = fp.window_mean(phase, v["t"], off - fp.LAND_S, off)
        later_returns = []
        for lo, hi in later(window):
            p, n_p = fp.window_mean(phase, v["t"], off + lo, off + hi)
            ok = n_p and q["admitted"] and off + hi <= ons[j + 1]
            later_returns.append(
                float(-np.sign(q["d0"]) * fp.wrap(p - q["land"]) / abs(q["d0"])) if ok else None
            )
        span = (v["t"] >= on - fp.PRE_S) & (v["t"] < off) & v["has_beh"]
        flying = bool(span.any() and (~((v["lwb"][span] < 2) & (v["freq"][span] < 1))).all())
        rows.append(
            {
                "on": on,
                "off": off,
                "next_on": ons[j + 1] if math.isfinite(ons[j + 1]) else None,
                "setting_ref": li["setting_ref"],
                "setting": li["setting"],
                "bar_after": bar_after,
                "flying": flying,
                "landing_during": during,
                "n_during": n_d,
                "return_later": later_returns,
            }
            | q
        )
        if not bar_after:
            qs.append(q)
            if flying:
                qf.append(q)
    return {
        "fit": fit
        | {
            "k_interval_2_5_97_5": k_int,
            "g_read_not_applied": gain["g"],
            "g_pairs": gain["pairs"],
            "floor": floor,
            "dt": dt,
            "unreadable_stand_in": float(np.mean(~np.isfinite(stand))),
        },
        "checks": checks,
        "flying_share_d273": float(np.mean(np.concatenate(fly273))),
        "flying_share_authors": float(np.mean(np.concatenate(flyau))),
        "lights": len(v["lights"]),
        "scores": fp.fly_scores(fit, qs),
        "scores_flying_only_d273": fp.fly_scores(fit, qf),
        "trials": rows,
    }


def summarise(flies: dict[str, Any], window: dict[str, float]) -> dict[str, Any]:
    per = [{"fly": k} | f["scores"] for k, f in flies.items()]
    perf = [{"fly": k} | f["scores_flying_only_d273"] for k, f in flies.items()]
    rows = [r for f in flies.values() for r in f["trials"] if r["admitted"] and not r["bar_after"]]
    later = np.array([[np.nan if x is None else x for x in r["return_later"]] for r in rows])
    by_t = (
        {
            f"{lo:.2f}-{hi:.2f}": {
                "trials": int(np.isfinite(later[:, i]).sum()),
                "return_median": float(np.nanmedian(later[:, i])),
            }
            for i, (lo, hi) in enumerate(later(window))
        }
        if rows
        else {}
    )
    lands = [
        r for f in flies.values() for r in f["trials"] if r["n_during"] and r["n_l"] and r["n_c"]
    ]
    d_during = np.array([float(fp.wrap(r["landing_during"] - r["c"])) for r in lands])
    d_after = np.array([r["d0"] for r in lands])
    shrink = np.abs(d_after) / np.maximum(np.abs(d_during), 1e-9)
    by_power: dict[str, Any] = {}
    for prot, (lo, hi) in s4.TERTILES.items():
        for name, sel in (
            ("low", lambda s, lo=lo: s < lo),
            ("middle", lambda s, lo=lo, hi=hi: lo <= s < hi),
            ("high", lambda s, hi=hi: s >= hi),
        ):
            rr = [
                r
                for k, f in flies.items()
                for r in f["trials"]
                if r["admitted"] and not r["bar_after"] and k.startswith(prot) and sel(r["setting"])
            ]
            by_power[f"{prot}, {name}"] = {
                "trials": len(rr),
                "return_median": float(np.median([r["y"] / abs(r["d0"]) for r in rr]))
                if rr
                else None,
            }
    return {
        "test": fp.test(per),
        "test_flying_only_d273": fp.test(perf),
        "return_against_time_after_the_lights_end_s": by_t,
        "return_against_power": by_power,
        "landing_during_against_after": {
            "trials": len(lands),
            "median_abs_push_during": float(np.median(np.abs(d_during))) if lands else None,
            "median_abs_push_after": float(np.median(np.abs(d_after))) if lands else None,
            "median_after_over_during": float(np.median(shrink)) if lands else None,
            "share_during_30_to_150": float(
                np.mean((np.abs(d_during) >= 30) & (np.abs(d_during) <= 150))
            )
            if lands
            else None,
            "share_after_30_to_150": float(
                np.mean((np.abs(d_after) >= 30) & (np.abs(d_after) <= 150))
            )
            if lands
            else None,
        },
        "g_median": float(np.nanmedian([f["fit"]["g_read_not_applied"] for f in flies.values()])),
        "k_median": float(np.nanmedian([f["fit"]["k"] for f in flies.values()])),
    }


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    root = Path(argv[1])
    which = argv[3] if len(argv) > 3 else "longer"
    window = WINDOWS[which]
    inv = json.loads((REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    dirty = subprocess.run(
        [*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    flies: dict[str, Any] = {}
    zips: dict[str, zipfile.ZipFile] = {}
    for s in sorted(inv["sessions"], key=lambda x: (x["protocol"], x["session"])):
        if s["protocol"] not in PROTOCOLS:
            continue
        z = zips.setdefault(s["zip"], zipfile.ZipFile(root / s["zip"]))
        m = next(
            n
            for n in z.namelist()
            if n.split("/")[-1] == s["file"] and not n.split("/")[-1].startswith("._")
        )
        key = f"{s['protocol']}|{s['session']}"
        flies[key] = fly(session(z, m), s["session"], rng, window)
        f = flies[key]
        print(
            key,
            {k: round(f["fit"][k], 3) for k in ("sigma", "R", "k", "g_read_not_applied")},
            f["fit"]["k_interval_2_5_97_5"],
            f["checks"]["no_bar"],
            round(f["checks"]["loop_r"], 2),
            f["scores"].get("admitted"),
            flush=True,
        )
    res = {
        "label": "exploratory, in-sample for the landscape row's k, D-273's read power flies, "
        "D-358",
        "departures": __doc__.split("\n\n")[1:4],
        "summary": summarise(flies, window),
        "window": {"name": which} | window,
        "flies": flies,
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    fp.OUT.mkdir(parents=True, exist_ok=True)
    default = "rehearsal.json.gz" if which == "longer" else f"rehearsal_{which}.json.gz"
    out = Path(argv[2]) if len(argv) > 2 and argv[2] != "-" else fp.OUT / default
    out.write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print(json.dumps(res["summary"], default=float, indent=1))
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
