"""M5's readers checked on animals already read (D-338), for the v2 addendum
(`prereg/bio_measure_m5_v2.md`). No file on M5's declared list is opened: the Kim 2017 sessions are
the ten visual-environment flies D-273 read, and the Kim 2019 sessions are OFFSET12's ten flies,
whose deposited offsets D-274 recorded, and OFFSET04's ten, which D-274 read.

Kim 2017, on the visual-environment flies:
- the readers' volumes reproduce the scout's recorded read noise in the dark trials, lag by lag,
  and its floor,
- the held-offset check, Rayleigh's test on each trial's mean offset over its last 5 s, on the bar
  trials and, as the reference where no scene anchors the bump, on the dark trials,
- the bump's gain on the bar: the change of the bump's angle over 16 volumes against the change of
  the bar's angle, the bar averaged over 0.5 s and taken 0 s and 0.5 s before the volume, on pairs
  where the bar moved 15 to 150 degrees, by least squares and by orthogonal regression, the sign of
  the bump's angle that M5's offset uses read from it.

Kim 2019:
- the 1 degree check of D-274 on the deposit that the authors saved as OFFSET10_data.mat, which
  holds OFFSET12's flies,
- the same gain, on OFFSET04's natural-scene trials before its first training.

Beside the gain, on the same lit stretches, the scene's own motion and the offset's change at M5's
primary lag, 10 volumes for Kim 2017 and 18 for Kim 2019: the variance of each change and its
kurtosis, pooled over a fly's stretches. These are descriptions of read flies, and neither enters a
pass rule.

Writes reports/bio/m5_v2/reader_checks.json.gz.

    python -I scripts/bio/m5_reader_checks.py KIM2017_PROCESSED_DIR KIM2019_PLASTICITY_PUB
"""

from __future__ import annotations

import gzip
import json
import subprocess
import sys
import time
import warnings
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import scipy.io as sio

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m5_readers as rd

k17, k19 = rd.k17, rd.k19
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "m5_v2"
VE_ZIP = "01._visual_environments.zip"
VE_DIR = "01. visual environments"
LAG_VOL, MOVE, DELAYS, SMOOTH_S = 16, (15.0, 150.0), (0.0, 0.5), 0.5
PRIMARY = {"kim2017": 10, "kim2019": 18}
OFFSET04 = "OFFSET04: Optogenetic bump shift with a natural scene"


def fit_gain(dp: np.ndarray, db: np.ndarray) -> dict[str, Any]:
    if dp.size < 3:
        return {"pairs": int(dp.size)}
    sxx, syy, sxy = float((db * db).sum()), float((dp * dp).sum()), float((dp * db).sum())
    tls = (syy - sxx + np.sqrt((syy - sxx) ** 2 + 4 * sxy**2)) / (2 * sxy) if sxy else np.nan
    return {
        "pairs": int(dp.size),
        "least_squares": sxy / sxx,
        "orthogonal": float(tls),
        "correlation": float(np.corrcoef(dp, db)[0, 1]),
    }


def changes(p: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    dp = k17.wrap(p[LAG_VOL:] - p[:-LAG_VOL])
    db = k17.wrap(b[LAG_VOL:] - b[:-LAG_VOL])
    m = np.isfinite(dp) & np.isfinite(db) & (np.abs(db) > MOVE[0]) & (np.abs(db) < MOVE[1])
    return np.asarray(dp[m]), np.asarray(db[m])


def at_lag(series: list[np.ndarray], lag: int) -> dict[str, Any]:
    """The variance and kurtosis of a ring state's change at one lag, pooled over stretches."""
    d = [k17.wrap(x[lag:] - x[:-lag]) for x in series if x.size > lag]
    c = np.concatenate(d) if d else np.array([])
    c = c[np.isfinite(c)]
    if c.size < 3:
        return {"pairs": int(c.size)}
    m = c - c.mean()
    return {
        "pairs": int(c.size),
        "variance": float(m.var()),
        "kurtosis": float((m**4).mean() / m.var() ** 2),
    }


def k17_motion(r: Any, key: str) -> dict[str, Any]:
    """The bar's change and the offset's change at the primary lag over the last 5 s of each bar
    trial."""
    vol = rd.k17_volumes(r, key)
    bars, offs = [], []
    for t in np.atleast_1d(r.bar_trials):
        tr = rd.k17_trial(vol, t, rd.bar_deg(np.asarray(t.Xpos, dtype=float).ravel() - 1))
        m = tr["t0"] >= tr["tt"][-1] - rd.K17_STRETCH_S
        bars.append(np.where(np.isfinite(tr["offset"][m]), tr["bar"][m], np.nan))
        offs.append(tr["offset"][m])
    lag = PRIMARY["kim2017"]
    return {"bar": at_lag(bars, lag), "offset": at_lag(offs, lag)}


def k17_gain(r: Any, key: str, kind: str) -> dict[str, Any]:
    vol = rd.k17_volumes(r, key)
    out = {}
    for d in DELAYS:
        dps, dbs = [], []
        for t in np.atleast_1d(getattr(r, kind)):
            bar = rd.bar_deg(np.asarray(t.Xpos, dtype=float).ravel() - 1)
            tr = rd.k17_trial(vol, t, bar)
            bt = np.asarray(t.time, dtype=float).ravel()
            tv = tr["t1"] - d
            b = rd.span_mean(bt, bar, tv - SMOOTH_S / 2, tv + SMOOTH_S / 2)
            b[(tv - SMOOTH_S / 2 < bt[0]) | (tr["t0"] < bt[0] + 1.0)] = np.nan
            p = np.where(vol["ok"][tr["vol"]], -vol["phase"][tr["vol"]], np.nan)
            dp, db = changes(p, b)
            dps.append(dp)
            dbs.append(db)
        out[f"bar {d} s before"] = fit_gain(np.concatenate(dps), np.concatenate(dbs))
    return out


def kim2017(root: Path) -> dict[str, Any]:
    flies = json.loads((REPO / "reports/bio/kim2017_scout/step4_flies.json").read_text())
    z = zipfile.ZipFile(root / VE_ZIP)
    out: dict[str, Any] = {}
    for key in sorted(k for k in flies if k.startswith("visual environments|")):
        rec = flies[key]
        s = rec["session"]
        r = k17.load(z, f"{VE_DIR}/{s}_compact.mat")
        dark = rd.k17_dark_read(r, s)
        want = np.asarray(rec["read_noise"]["variances"])
        got = np.asarray(dark["variances"])
        row = {
            "read_noise_max_abs_diff": float(np.max(np.abs(got - want))),
            "floor_abs_diff": abs(dark["floor"] - rec["floor"]),
            "volumes": [dark["volumes"], rec["read_noise"]["volumes"]],
        }
        for kind in ("bar_trials", "dark_trials", "cplx_trials"):
            env = rd.k17_environments(r, s, kind)
            row[f"held_{kind}"] = rd.held_offset(env["stretches"]) | {
                "unreadable": float(np.mean(np.isnan(np.concatenate(env["stretches"]))))
            }
        row["gain_bar_trials"] = k17_gain(r, s, "bar_trials")
        row["motion_bar_trials_at_primary_lag"] = k17_motion(r, s)
        out[s] = row
        print("kim2017", s, round(row["read_noise_max_abs_diff"], 9),
              round(row["held_bar_trials"]["rayleigh_p"], 5),
              round(row["gain_bar_trials"]["bar 0.5 s before"].get("orthogonal", np.nan), 2),
              flush=True)  # fmt: skip
    return out


def k19_deposit_check(root: Path) -> dict[str, Any]:
    """D-274's 1 degree check on OFFSET10_data.mat, OFFSET12's flies, by the scout's own rule."""
    data_dir = root / "data" / "plasticity_pub" / "processed_data_sImageTimeStack"
    d = sio.loadmat(root / "OFFSET10_data.mat", squeeze_me=True, struct_as_record=False)
    rows, n, bad, worst = {}, 0, 0, 0.0
    for rec in np.atleast_1d(d["all_results"]):
        f = str(rec.fly_id).replace(".mat", "_for_R.mat")
        dep = np.asarray(rec.bump_offsets, dtype=float).ravel()
        a = k19.authors_session(k19.load(data_dir / f))
        diffs = [
            abs(float(k19.wrap(a["trials"][k]["offset"] - v)))
            for k, v in enumerate(dep)
            if k < len(a["trials"]) and np.isfinite(v)
        ]
        n += len(diffs)
        bad += int(np.sum(~(np.asarray(diffs) <= k19.CHECK_DEG)))
        worst = max(worst, max(diffs) if diffs else 0.0)
        rows[f] = {"compared": len(diffs), "max_diff_deg": max(diffs) if diffs else None,
                   "trials_in_file": len(a["trials"]), "deposited": int(dep.size)}  # fmt: skip
        print("kim2019 deposit", f, rows[f]["max_diff_deg"], flush=True)
    return {"passes": bad == 0, "compared": n, "over_1_deg": bad, "max_diff_deg": worst,
            "per_fly": rows}  # fmt: skip


def k19_gain(root: Path) -> dict[str, Any]:
    data_dir = root / "data" / "plasticity_pub" / "processed_data_sImageTimeStack"
    inv = json.loads((REPO / "reports/bio/kim2019_scout/inventory.json").read_text())
    out: dict[str, Any] = {}
    for row in sorted(inv["sessions"], key=lambda x: x["session"]):
        if row.get("group") != OFFSET04:
            continue
        s = k19.load(data_dir / row["file"])
        vol = k19.volumes(s)
        tb = s["beh"][0]
        scene = (s["beh"][2] / 44 * 180 + 180) % 360 - 180
        trials = k19.scene_trials_before(s, 9)
        res = {}
        for d in DELAYS:
            sc = rd.span_mean(tb, scene, vol["t"] - d - SMOOTH_S / 2, vol["t"] - d + SMOOTH_S / 2)
            dps, dbs = [], []
            for k in trials:
                idx = np.flatnonzero(vol["trial"] == k)
                m = k19.trial_mask(vol, s, k, "all")[idx]
                dp, db = changes(np.where(m, vol["phase"][idx], np.nan), sc[idx])
                dps.append(dp)
                dbs.append(db)
            res[f"scene {d} s before"] = fit_gain(np.concatenate(dps), np.concatenate(dbs))
        scs, offs = [], []
        for k in trials:
            m = (vol["trial"] == k) & (vol["t"] >= s["ts"][k] + rd.K19_FROM_S)
            ok = vol["ok"][m]
            scs.append(np.where(ok, vol["scene"][m], np.nan))
            offs.append(np.where(ok, vol["offset"][m], np.nan))
        lag = PRIMARY["kim2019"]
        out[row["session"]] = {
            "trials": [k + 1 for k in trials],
            "gain": res,
            "motion_at_primary_lag": {"scene": at_lag(scs, lag), "offset": at_lag(offs, lag)},
        }
        print("kim2019 gain", row["session"], round(res["scene 0.5 s before"]["orthogonal"], 2),
              flush=True)  # fmt: skip
    return out


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    t0 = time.time()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True, cwd=REPO).stdout.strip()  # fmt: skip
    dirty = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True,
                           check=True, cwd=REPO).stdout.strip()  # fmt: skip
    out: dict[str, Any] = {"commit": commit, "tree_clean": not dirty}
    out["kim2017_visual_environments"] = kim2017(Path(argv[1]))
    root = Path(argv[2])
    out["kim2019_offset12_deposit_check"] = k19_deposit_check(root)
    out["kim2019_offset04_gain"] = k19_gain(root)
    out["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "reader_checks.json.gz").write_bytes(
        gzip.compress((json.dumps(out, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print("done in", out["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
