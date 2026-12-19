"""Dark holding on flies already read (D-365), exploratory: whether the bump is held near the place
it starts from in darkness, by the fly prediction protocol's own fit (`fly_prediction.fit_fly`), on
the dark trials of flies whose dark trials were read before. None of the 11 unseen flies is opened,
and no row of the measure or prediction lists is read.

- Kim 2017's 10 visual-environment flies, whose dark trials D-273's step 4 read for its read noise:
  10 dark trials of 15 s a fly, in closed loop on a dark pattern with no bar shown, read as D-273
  read them (`m5_readers.k17_volumes`), the heading from Xpos by M5 v2's `bar_deg`.
- Kim 2019's CsChrimson experiment, 54 flies in six groups, whose dark trials of 10 s or more
  D-274's step 4 read for its read noise, read as D-274 read them (`scout_kim2019_step4.volumes`),
  the heading from the panel's x position as D-274 reads the scene.

Each dark trial is read from its start, the engine's anchor, as the protocol reads the 11 flies'
dark trial, and the heading at each volume's time. Per fly, g, sigma, R and k by `fit_fly`, and k's
interval, the 2.5% and 97.5% points of k refitted on 200 draws of the engine at the fly's fitted
sigma, k and R on its own trials' lengths and readable volumes, the bump starting at its place in
each trial. Beside, the root mean square distance of the corrected read from its place in the
trial's first 0.5 s, at 2, 5, 10 and 14 s, against free drift's and the fitted engine's.

Writes reports/bio/fly_prediction/dark_holding.json.gz.

    python -I scripts/bio/fly_prediction_dark_holding.py \
        kim2017=KIM2017_DIR kim2019=KIM2019_PLASTICITY_PUB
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
import named_datasets as nd
import scout_kim2017_step4 as k17
import scout_kim2019_step4 as k19

REPO = fp.REPO
BOOT = 200
SEED = 20261212
MIN_DARK_S = 10.0
START_S = 0.5
AT_S = (2.0, 5.0, 10.0, 14.0)
VE = "visual environments"
K19_DATA = ("data", "plasticity_pub", "processed_data_sImageTimeStack")
K19_BEH = {"time": 0, "Xpos": 2, "L_R": 6}


#: The fly datasets D-365 named. A run names its own, each as NAME=ROOT, and fails on any other
#: (D-389 item 1).
NAMED = ("kim2017", "kim2019")
RULING = "D-365"


def loop_r(heads: list[np.ndarray], lrs: list[np.ndarray]) -> float:
    dh = np.concatenate([np.diff(h) for h in heads])
    lr = np.concatenate([x[1:] for x in lrs])
    m = np.isfinite(dh) & np.isfinite(lr)
    if m.sum() < 3 or np.std(dh[m]) == 0 or np.std(lr[m]) == 0:
        return float("nan")
    return float(np.corrcoef(dh[m], lr[m])[0, 1])


def k17_fly(z: zipfile.ZipFile, session: str) -> dict[str, Any]:
    r = k17.load(z, f"01. visual environments/{session}_compact.mat")
    vol = rd.k17_volumes(r, session)
    darks, lrs = [], []
    for t in np.atleast_1d(r.dark_trials):
        bt = np.asarray(t.time, dtype=float).ravel()
        x = np.asarray(t.Xpos, dtype=float).ravel()
        h_b = np.rad2deg(np.unwrap(np.deg2rad(rd.bar_deg(x - 1))))
        tr = rd.k17_trial(vol, t, rd.bar_deg(x - 1))
        tm = (tr["t0"] + tr["t1"]) / 2
        ph = np.where(vol["ok"][tr["vol"]], vol["phase"][tr["vol"]], np.nan)
        darks.append({"phase": np.asarray(ph), "head": np.interp(tm, bt, h_b), "t": tm - bt[0]})
        lrs.append(np.interp(tm, bt, np.asarray(t.l_r, dtype=float).ravel()))
        if np.any(np.asarray(t.Ypos, dtype=float).ravel() > fp.BAR_Y):
            raise ValueError(f"{session}: a dark trial shows the bar")
    return {"darks": darks, "dt": vol["dt"], "loop_r": loop_r([d["head"] for d in darks], lrs)}


def k19_fly(path: Path) -> dict[str, Any]:
    s = k19.load(path)
    vol = k19.volumes(s)
    tb = s["beh"][K19_BEH["time"]]
    xang = (s["beh"][K19_BEH["Xpos"]] / 44 * 180 + 180) % 360 - 180
    h_b = np.rad2deg(np.unwrap(np.deg2rad(xang)))
    lr_b = s["beh"][K19_BEH["L_R"]]
    darks, lrs = [], []
    for k in range(s["ts"].size):
        if s["desc"][k] != "dark" or s["te"][k] - s["ts"][k] < MIN_DARK_S:
            continue
        m = vol["trial"] == k
        tm = vol["t"][m]
        ph = np.where(vol["ok"][m], vol["phase"][m], np.nan)
        darks.append(
            {"phase": np.asarray(ph), "head": np.interp(tm, tb, h_b), "t": tm - s["ts"][k]}
        )
        lrs.append(np.interp(tm, tb, lr_b))
    return {"darks": darks, "dt": vol["dt"], "loop_r": loop_r([d["head"] for d in darks], lrs)}


def boot_k(fit: dict[str, Any], masks: list[np.ndarray], dt: float, rng: Any) -> list[float]:
    keep = math.exp(-fit["k"] * dt)
    step = math.sqrt((1 - keep**2) / (2 * fit["k"])) if fit["k"] > 1e-9 else math.sqrt(dt)
    ks = []
    for _ in range(BOOT):
        reads = []
        for ok in masks:
            e = rng.standard_normal(ok.size) * fit["sigma"] * step
            z = np.zeros(ok.size)
            for j in range(1, ok.size):
                z[j] = z[j - 1] * keep + e[j]
            r = np.asarray(fp.wrap(z + math.sqrt(fit["R"]) * rng.standard_normal(ok.size)))
            r[~ok] = np.nan
            reads.append(r)
        line = fp.line_fit(reads, dt)
        ks.append(fp.k_fit(reads, dt, line["sigma"], line["R"])["k"])
    return np.nanpercentile(ks, [2.5, 97.5]).tolist()


def spread_from_start(fit: dict[str, Any], darks: list[dict[str, Any]]) -> dict[str, Any]:
    out = {}
    s2, k, r = fit["sigma"] ** 2, fit["k"], fit["R"]
    for at in AT_S:
        d = []
        for x in darks:
            rc = fp.corrected(x["phase"], x["head"], fit["g"], float(x["head"][0]))
            start, n0 = fp.window_mean(rc, x["t"], 0.0, START_S)
            now, n1 = fp.window_mean(rc, x["t"], at - 0.25, at + 0.25)
            if n0 and n1:
                d.append(float(fp.wrap(now - start)))
        held = s2 * (1 - math.exp(-2 * k * at)) / (2 * k) if k > 1e-9 else s2 * at
        out[f"{at:g}"] = {
            "trials": len(d),
            "rms_measured": float(np.sqrt(np.mean(np.square(d)))) if d else None,
            "rms_free": float(math.sqrt(s2 * at + 2 * r)),
            "rms_engine_fitted": float(math.sqrt(held + 2 * r)),
        }
    return out


def one(name: str, rd_out: dict[str, Any], rng: Any) -> dict[str, Any]:
    darks, dt = rd_out["darks"], float(rd_out["dt"])
    fit = fp.fit_fly([{"phase": d["phase"], "head": d["head"]} for d in darks], dt)
    ok = all(math.isfinite(fit[x]) for x in ("sigma", "R", "k"))
    masks = [np.isfinite(d["phase"]) for d in darks]
    raw = fp.fit_fly([{"phase": d["phase"], "head": 0 * d["head"]} for d in darks], dt)
    out = {
        "fit": {k: v for k, v in fit.items() if k != "line_variances"},
        "k_interval_2_5_97_5": boot_k(fit, masks, dt, rng) if ok else [None, None],
        "k_raw_read_g_not_applied": raw["k"],
        "dark_trials": len(darks),
        "dark_s": float(sum(d["t"][-1] - d["t"][0] + dt for d in darks)),
        "loop_r": rd_out["loop_r"],
        "spread_from_start": spread_from_start(fit, darks) if ok else None,
    }
    iv = out["k_interval_2_5_97_5"]
    print(name, {k: round(fit[k], 3) for k in ("g", "sigma", "R", "k")}, iv, flush=True)
    return out


def summarise(flies: dict[str, Any], names: tuple[str, ...] = NAMED) -> dict[str, Any]:
    out = {}
    for ds in names:
        fs = [f for k, f in flies.items() if k.startswith(ds)]
        fit = [f for f in fs if f["k_interval_2_5_97_5"][0] is not None]
        ks = [f["fit"]["k"] for f in fit]
        out[ds] = {
            "flies": len(fs),
            "fitted": len(fit),
            "k_median": float(np.median(ks)) if ks else None,
            "k_q25_q75": np.percentile(ks, [25, 75]).tolist() if ks else None,
            "interval_above_0": sum(1 for f in fit if f["k_interval_2_5_97_5"][0] > 0),
            "interval_holds_row_k": sum(
                1
                for f in fit
                if f["k_interval_2_5_97_5"][0] <= fp.ROW_K <= f["k_interval_2_5_97_5"][1]
            ),
            "k_zero": sum(1 for k in ks if k == 0.0),
            "g_median": float(np.median([f["fit"]["g"] for f in fs])) if fs else None,
            "loop_r_median": float(np.nanmedian([f["loop_r"] for f in fs])) if fs else None,
        }
    return out


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    pairs = [a.split("=", 1) for a in argv[1:]]
    if any(len(x) != 2 for x in pairs):
        raise nd.UnnamedDatasetError("name each dataset with its root, as NAME=ROOT")
    names = nd.check(tuple(x[0] for x in pairs), NAMED, RULING)
    roots = {x[0]: Path(x[1]) for x in pairs}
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
    if "kim2017" in roots:
        inv17 = json.loads((REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
        z = zipfile.ZipFile(roots["kim2017"] / "01._visual_environments.zip")
        for s in sorted(x["session"] for x in inv17["sessions"] if x["protocol"] == VE):
            flies[f"kim2017|{s}"] = one(s, k17_fly(z, s), rng)
    if "kim2019" in roots:
        inv19 = json.loads((REPO / "reports/bio/kim2019_scout/inventory.json").read_text())
        rows = sorted(
            (x for x in inv19["sessions"] if x["experiment"] == "CsChrimson"),
            key=lambda x: (x["group"], x["session"]),
        )
        for x in rows:
            f = one(x["session"], k19_fly(roots["kim2019"].joinpath(*K19_DATA, x["file"])), rng)
            flies[f"kim2019|{x['session']}"] = f | {"group": x["group"]}
    res = {
        "label": "exploratory, flies already read, D-365",
        "row_k": fp.ROW_K,
        "summary": summarise(flies, names),
        "flies": flies,
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    fp.OUT.mkdir(parents=True, exist_ok=True)
    (fp.OUT / "dark_holding.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print(json.dumps(res["summary"], indent=1, default=float))
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
