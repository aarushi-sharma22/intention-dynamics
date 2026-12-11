"""The bump's profile over the ring's 16 wedges and the wedge noise beside it, on D-273's read
power flies before their first light, for the wedge-level twin that D-369's admission rule needs.
Exploratory, on flies already read (D-358). No file of the 11 unseen flies is opened.

Per fly, on the volumes before the first light with a readable phase: each volume's raw wedge
values less the volume's minimum, as the authors' phase takes them, aligned so that the phase's
wedge is at 0 and divided by the volume's peak, then averaged over volumes. The profile's width is
the concentration kappa of the von Mises curve exp(kappa (cos d less 1)) fitted by least squares to
the mean profile. The wedge noise is the standard deviation of a wedge's value about its 5-volume
moving mean, over wedges 90 degrees or more from the phase, divided by the mean peak, so it is in
units of the bump's height. The twin plants the median kappa and calibrates its noise per fly from
the fly's R, with this ratio reported beside as the check.

Writes reports/bio/fly_prediction/bump_profile.json.gz.

    python -I scripts/bio/fly_prediction_bump_profile.py KIM2017_DIR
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
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_prediction as fp
import fly_prediction_rehearsal as reh
import scout_kim2017_step4 as s4

ANG = np.asarray(s4.ANG_DEG, dtype=float)


def profile(img: np.ndarray, phase: np.ndarray) -> dict[str, Any]:
    ok = np.isfinite(phase)
    x = img[ok] - img[ok].min(axis=1, keepdims=True)
    peak = x.max(axis=1)
    good = peak > 0
    x, ph = x[good] / peak[good, None], phase[ok][good]
    d = np.asarray(fp.wrap(ANG[None, :] - ph[:, None]))
    bins = np.round(d / 22.5).astype(int) % 16
    mean = np.array([x[bins == b].mean() for b in range(16)])
    centres = np.where(np.arange(16) <= 8, np.arange(16) * 22.5, (np.arange(16) - 16) * 22.5)
    cosd = np.cos(np.deg2rad(centres))

    def sse(kappa: float) -> float:
        return float(((np.exp(kappa * (cosd - 1)) - mean) ** 2).sum())

    kappa = float(minimize_scalar(sse, bounds=(0.1, 50.0), method="bounded").x)
    far = np.abs(d) >= 90
    sm = s4.moving_avg(x.T, 5).T
    noise = float(np.std((x - sm)[far]))
    return {
        "volumes": int(good.sum()),
        "mean_profile_by_wedge_offset": dict(zip(map(str, centres), mean.tolist(), strict=True)),
        "kappa": kappa,
        "half_width_deg": float(np.rad2deg(np.arccos(1 + np.log(0.5) / kappa))),
        "noise_over_peak": noise,
        "peak_over_min_median": float(np.median(peak[good])),
    }


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    root = Path(argv[1])
    inv = json.loads((fp.REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
    git = ["git", "-C", str(fp.REPO)]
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
    for s in sorted(inv["sessions"], key=lambda x: (x["protocol"], x["session"])):
        if s["protocol"] not in reh.PROTOCOLS:
            continue
        z = zips.setdefault(s["zip"], zipfile.ZipFile(root / s["zip"]))
        m = next(
            n
            for n in z.namelist()
            if n.split("/")[-1] == s["file"] and not n.split("/")[-1].startswith("._")
        )
        v = reh.session(z, m)
        pre = v["vl"] < v["lights"][0]["s1"]
        floor = fp.dark_floor(v["img"][pre], s["session"])
        phase, _ = fp.phase_of(v["img"][pre], floor)
        flies[s["session"]] = profile(v["img"][pre], phase)
        print(
            s["session"],
            {
                k: round(x, 3)
                for k, x in flies[s["session"]].items()
                if k != "mean_profile_by_wedge_offset"
            },
        )
    kappas = [f["kappa"] for f in flies.values()]
    noises = [f["noise_over_peak"] for f in flies.values()]
    res = {
        "label": "exploratory, D-273's read power flies before their first light, D-369",
        "kappa_median": float(np.median(kappas)),
        "kappa_range": [float(min(kappas)), float(max(kappas))],
        "half_width_deg_median": float(np.median([f["half_width_deg"] for f in flies.values()])),
        "noise_over_peak_median": float(np.median(noises)),
        "noise_over_peak_range": [float(min(noises)), float(max(noises))],
        "flies": flies,
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    fp.OUT.mkdir(parents=True, exist_ok=True)
    (fp.OUT / "bump_profile.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print({k: v for k, v in res.items() if k != "flies"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
