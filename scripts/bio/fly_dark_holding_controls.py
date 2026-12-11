"""The controls on flies already read (D-372, phase 2), with the final code.

- Positive: Kim 2017's 10 visual-environment flies, read as D-365 read them. The test should hit.
  In-sample for k, since K_HELD is their median.
- Negative: Kim 2019's CsChrimson flies that D-365 found not held, those whose k interval did not
  lie above 0. The test should not hit. Beside, the same on every fitted Kim 2019 fly.
- Second negative: the positive-control flies with each trial's changes shuffled in time, SHUFFLES
  times, the hit share judged as a null under D-298 and D-300.

None of the 11 unseen flies is opened. Writes reports/bio/fly_dark_holding/controls.json.gz.

    python scripts/bio/fly_dark_holding_controls.py KIM2017_DIR KIM2019_ROOT [SHUFFLES]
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_dark_holding as dh
import fly_dark_holding_twins as tw2
import fly_prediction as fp
import fly_prediction_dark_holding as dhold

REPO = fp.REPO
SEED = 20261211
VE = "visual environments"


def score_set(flies: dict[str, dict[str, Any]]) -> dict[str, Any]:
    per = {}
    for name, rd_out in flies.items():
        darks = [{"phase": d["phase"], "head": d["head"]} for d in rd_out["darks"]]
        dt = float(rd_out["dt"])
        sc = dh.score_fly(darks, dt)
        own = fp.k_fit(
            [
                fp.corrected(d["phase"], d["head"], sc["fit"]["g"], float(d["head"][0]))
                for d in darks
            ],
            dt,
            sc["fit"]["sigma"],
            sc["fit"]["R"],
        )
        sc["own_k_exploratory"] = own["k"]
        sc["loop_r"] = rd_out["loop_r"]
        sc["dark_trials"] = len(darks)
        per[name] = sc
    return {"per_fly": per, "test": dh.test(per)}


def shuffle_set(
    flies: dict[str, dict[str, Any]], n: int, rng: np.random.Generator, block: int = 1
) -> dict[str, Any]:
    tests = []
    for _ in range(n):
        per = {}
        for name, rd_out in flies.items():
            darks = dh.shuffled_in_time(
                [{"phase": d["phase"], "head": d["head"]} for d in rd_out["darks"]], rng, block
            )
            per[name] = dh.score_fly(darks, float(rd_out["dt"]))
        tests.append(dh.test(per))
    hits = sum(1 for t in tests if t["hit"])
    iv = tw2.wilson(hits, n)
    return {
        "shuffles": n,
        "hit_share": hits / n,
        "interval": list(iv),
        "verdict_as_null": tw2.verdict(hits / n, iv),
        "mean_D_median": float(np.median([t["mean_D"] for t in tests if t["run"]])),
        "flies_scored_median": float(np.median([t["flies"] for t in tests])),
    }


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    k17_root, k19_root = Path(argv[1]), Path(argv[2])
    n_shuf = int(argv[3]) if len(argv) > 3 else 200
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
    inv17 = json.loads((REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
    z = zipfile.ZipFile(k17_root / "01._visual_environments.zip")
    ve = {}
    for s in sorted(x["session"] for x in inv17["sessions"] if x["protocol"] == VE):
        ve[f"kim2017|{s}"] = dhold.k17_fly(z, s)
    positive = score_set(ve)
    print("positive", json.dumps(positive["test"], default=float), flush=True)
    with gzip.open(REPO / "reports/bio/fly_prediction/dark_holding.json.gz") as fh:
        d365 = json.load(fh)
    not_held = {
        n
        for n, f in d365["flies"].items()
        if n.startswith("kim2019")
        and f["k_interval_2_5_97_5"][0] is not None
        and f["k_interval_2_5_97_5"][0] <= 0
    }
    inv19 = json.loads((REPO / "reports/bio/kim2019_scout/inventory.json").read_text())
    k19_all = {}
    for x in sorted(
        (x for x in inv19["sessions"] if x["experiment"] == "CsChrimson"),
        key=lambda x: x["session"],
    ):
        k19_all[f"kim2019|{x['session']}"] = dhold.k19_fly(
            k19_root.joinpath(*dhold.K19_DATA, x["file"])
        )
    negative = score_set({n: f for n, f in k19_all.items() if n in not_held})
    print("negative (not held)", json.dumps(negative["test"], default=float), flush=True)
    negative_all = score_set(k19_all)
    print("negative (all)", json.dumps(negative_all["test"], default=float), flush=True)
    rng = np.random.default_rng(SEED)
    shuffle = shuffle_set(ve, n_shuf, rng)
    print("shuffle", json.dumps(shuffle, default=float), flush=True)
    shuffle8 = shuffle_set(ve, n_shuf, rng, block=8)
    print("shuffle in 8-volume blocks", json.dumps(shuffle8, default=float), flush=True)
    colour = {n: dh.lag_curve(f["darks"], float(f["dt"])) for n, f in ve.items()}
    res = {
        "label": "controls on flies already read, D-372 phase 2",
        "k_held": dh.K_HELD,
        "positive_in_sample_for_k": positive,
        "negative_not_held_d365": negative,
        "negative_all_kim2019": negative_all,
        "shuffle_positive": shuffle,
        "shuffle_positive_8_volume_blocks": shuffle8,
        "lag_curve_positive": colour,
        "not_held_flies": sorted(not_held),
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    dh.OUT.mkdir(parents=True, exist_ok=True)
    (dh.OUT / "controls.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
