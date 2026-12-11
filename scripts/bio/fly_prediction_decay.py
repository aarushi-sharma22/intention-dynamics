"""The decay of the light's fluorescence at the lit site after the light's end, for the fly
prediction's landing window (D-356), on D-273's read two-site and three-site power flies, labelled.

Per light, the lit ROI is the one with the largest mean on the stimulation lines during the light's
second window, as the authors' code picks its lit ROIs. Its image-line fluorescence, raw counts as
D-273 reads them, is taken from the light's last volume to 3 s after its end. Per fly those curves
are averaged at each volume and fitted as b + a exp(-t/tau) by least squares, t from the light's
end, tau bounded to 0.02 to 5 s. The decay so read holds the indicator's own decay and any movement
of the bump away from the lit site, so it is the longer of the two. The fly's tau is that fit's. The
protocol's wait is three times the median tau over flies, rounded up to whole volumes of the 11
flies' 0.126 s.

These flies are the ones D-273 read. Their files are read again here under Aarushi's word for the
rehearsal (D-358) and the ruling that the decay may come from flies already read (D-356). No
file of the 11 unseen flies is opened.

Writes reports/bio/fly_prediction/decay.json.gz.

    python -I scripts/bio/fly_prediction_decay.py PROCESSED_DIR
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
from scipy.optimize import curve_fit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_kim2017_step4 as s4

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_prediction"
AFTER_S = 3.0
VOLUME_S_UNSEEN = 0.126
PROTOCOLS = ("two-site power", "three-site power")


def curve(t: np.ndarray, b: float, a: float, tau: float) -> np.ndarray:
    return b + a * np.exp(-t / tau)


def fly_curve(sess: dict[str, Any]) -> dict[str, Any]:
    """The fly's mean lit-ROI fluorescence from the light's last volume to 3 s after its end, raw
    counts, and its fit."""
    g = sess["segments"][0]
    img, stm, tv, vf, vl = g["img"], g["stm"], g["t"], g["vf"], g["vl"]
    tfr = g["t_frame"]
    dt = float(np.median(np.diff(tv)))
    n_after = round(AFTER_S / dt)
    rows: list[np.ndarray] = []
    rels: list[np.ndarray] = []
    for li in g["lights"]:
        lit = (vf >= li["s"]) & (vl <= li["e"])
        if lit.sum() < 3:
            continue
        roi = int(np.argmax(stm[lit].mean(axis=0)))
        last = int(np.flatnonzero(lit)[-1])
        hi = li["next_on_frame"] if li["next_on_frame"] is not None else vl[-1] + 1
        after = np.flatnonzero((vf > li["e"]) & (vl < hi))[:n_after]
        if after.size < n_after:
            continue
        idx = np.concatenate([[last], after])
        rows.append(img[idx, roi])
        rels.append(tv[idx] - float(tfr[li["e"] - 1]))
    if len(rows) < 5:
        return {"lights": len(rows)}
    m = np.mean(rows, axis=0)
    t_rel = np.mean(rels, axis=0)
    try:
        (b, a, tau), _ = curve_fit(
            curve,
            t_rel,
            m,
            p0=(m[-1], m[0] - m[-1], 0.3),
            bounds=((-np.inf, -np.inf, 0.02), (np.inf, np.inf, 5.0)),
        )
    except RuntimeError:
        return {"lights": len(rows), "fit": "failed"}
    return {
        "lights": len(rows),
        "volume_s": dt,
        "t": t_rel.tolist(),
        "mean": m.tolist(),
        "b": float(b),
        "a": float(a),
        "tau_s": float(tau),
    }


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    root = Path(argv[1])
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
    flies: dict[str, Any] = {}
    zips: dict[str, zipfile.ZipFile] = {}
    for s in sorted(inv["sessions"], key=lambda x: x["session"]):
        if s["protocol"] not in PROTOCOLS:
            continue
        z = zips.setdefault(s["zip"], zipfile.ZipFile(root / s["zip"]))
        member = next(
            n
            for n in z.namelist()
            if n.split("/")[-1] == s["file"] and not n.split("/")[-1].startswith("._")
        )
        sess = s4.power_session(z, member, s["protocol"])
        flies[s["session"]] = {"protocol": s["protocol"]} | fly_curve(sess)
        print(s["session"], flies[s["session"]].get("tau_s"), flush=True)
    taus = [f["tau_s"] for f in flies.values() if "tau_s" in f]
    med = float(np.median(taus))
    wait_vol = math.ceil(3 * med / VOLUME_S_UNSEEN)
    res = {
        "label": "the lit site's fluorescence decay after the light, D-273's read power flies, "
        "exploratory, read again under D-356 and D-358",
        "flies": flies,
        "tau_median_s": med,
        "tau_range_s": [float(min(taus)), float(max(taus))],
        "flies_fitted": len(taus),
        "wait_volumes": wait_vol,
        "wait_s": wait_vol * VOLUME_S_UNSEEN,
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "decay.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1) + "\n").encode(), 9, mtime=0)
    )
    print("tau median", med, "wait", res["wait_s"], "done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
