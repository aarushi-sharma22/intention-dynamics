"""The proposed pass rule for Kim 2017's reader (D-345, `prereg/bio_measure_m5_v2.md`): whether the
bump follows the bar inside the stretches, with its threshold from a twin whose bump does not.

The statistic. In each stretch the bump's angle, the reader's minus phase, and the bar averaged over
0.5 s and taken 0.5 s before, as M5 v2's gain check takes it, are each differenced at M1's primary
lag, 10 volumes. The pairs of every stretch are pooled, those with a volume unreadable or with the
bar's change at 150 degrees or more dropped, and the fly's statistic is the correlation of the two
changes. The dataset's statistic is the median over flies. Every pair lies inside one stretch, which
ends before the jump's first frame, and no stretch's level is compared with another's.

The twins. A fly's bump is v1's free held path (`m5_twins.py`, sigma 12 degrees a root second, the
read error 1.8 degrees, 0.60 unreadable) plus g times the lagged bar, at 38 or 39 volumes a stretch
and 64 stretches, 10 flies, the bar's paths those of Kim 2017's read visual-environment flies
(`m5_leak_twin.py`). The bump that does not follow has g of 0, and it sets the threshold, the 95th
percentile of the dataset's statistic over 1,000 datasets. A second 1,000 at g of 0 give the false
alarm rate, judged under D-298, and the bump that follows, at each read fly's gain, gives the power,
at its orthogonal gain and, as a sensitivity, its least-squares gain.

The basis. The rule read on the read flies' bar trials, the last 5 s of each, at their own counts,
against a threshold set by the same twin at those counts, each fly's stretches, lengths and
unreadable share.

Writes reports/bio/m5_v2/follow_rule.json.gz.

    python -I scripts/bio/m5_follow_rule.py KIM2017_DIR [DATASETS]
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
import m5_leak_twin as lt
import m5_readers as rd
import m5_twins as tw

k17 = rd.k17
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "m5_v2"
SEED = 20261209
LAG, MAX_MOVE, Q = 10, 150.0, 95.0
VE_ZIP, VE_DIR = "01._visual_environments.zip", "01. visual environments"
Pair = tuple[np.ndarray, np.ndarray]


def follow_r(stretches: list[Pair]) -> tuple[float, int]:
    """One fly's correlation of the bump's change and the lagged bar's change at the lag, its
    stretches' pairs pooled."""
    dbs, dss = [], []
    for b, s in stretches:
        if b.size <= LAG:
            continue
        db = k17.wrap(b[LAG:] - b[:-LAG])
        ds = s[LAG:] - s[:-LAG]
        m = np.isfinite(db) & np.isfinite(ds) & (np.abs(ds) < MAX_MOVE)
        dbs.append(db[m])
        dss.append(ds[m])
    db, ds = np.concatenate(dbs), np.concatenate(dss)
    if db.size < 3:
        return float("nan"), int(db.size)
    return float(np.corrcoef(db, ds)[0, 1]), int(db.size)


def twin_fly(rng: np.random.Generator, lengths: list[int], unreadable: float, g: float,
             bank: list[Pair]) -> list[Pair]:  # fmt: skip
    p = tw.SUBSETS["m1"]
    out = []
    for n in lengths:
        steps = rng.normal(0.0, p["sigma"] * np.sqrt(p["dt"]), n)
        held = np.cumsum(steps) - steps[0]
        _, sl = lt.window(bank, n, rng)
        b = held + g * sl + rng.normal(0.0, p["sqrt_r"], n)
        b[rng.random(n) < unreadable] = np.nan
        out.append((b, sl))
    return out


def twin(rng: np.random.Generator, layout: list[dict[str, Any]], gains: list[float],
         banks: list[list[Pair]], n_data: int) -> dict[str, Any]:  # fmt: skip
    """The dataset's statistic over n_data twin datasets, one fly a read fly."""
    meds, flies = [], []
    for _ in range(n_data):
        rs = []
        for a, lay in enumerate(layout):
            lengths = lay["lengths"] or list(38 + rng.integers(2, size=lay["stretches"]))
            rs.append(follow_r(twin_fly(rng, lengths, lay["unreadable"], gains[a], banks[a]))[0])
        meds.append(float(np.nanmedian(rs)))
        flies.append(rs)
    return {"medians": meds, "flies": flies}


def basis(root: Path) -> dict[str, Any]:
    """The read flies' own statistic on their bar trials, the last 5 s of each, and their layout."""
    z = zipfile.ZipFile(root / VE_ZIP)
    flies = sorted(lt.gains("kim2017"))
    out = {}
    for s in flies:
        r = k17.load(z, f"{VE_DIR}/{s}_compact.mat")
        vol = rd.k17_volumes(r, s)
        stretches = []
        for t in np.atleast_1d(r.bar_trials):
            bar = rd.bar_deg(np.asarray(t.Xpos, dtype=float).ravel() - 1)
            tr = rd.k17_trial(vol, t, bar)
            bt = np.asarray(t.time, dtype=float).ravel()
            tv = tr["t1"] - lt.LAG_S
            sl = rd.span_mean(bt, bar, tv - lt.SMOOTH_S / 2, tv + lt.SMOOTH_S / 2)
            sl[tv - lt.SMOOTH_S / 2 < bt[0]] = np.nan
            ok = np.isfinite(tr["bar"]) & np.isfinite(sl)
            su = np.full(sl.size, np.nan)
            if ok.any():
                su[ok] = lt.unwrapped(tr["bar"][ok], sl[ok])[1]
            b = np.where(vol["ok"][tr["vol"]], -vol["phase"][tr["vol"]], np.nan)
            m = tr["t0"] >= tr["tt"][-1] - rd.K17_STRETCH_S
            stretches.append((b[m], su[m]))
        r_fly, pairs = follow_r(stretches)
        allb = np.concatenate([x[0] for x in stretches])
        out[s] = {"r": r_fly, "pairs": pairs, "lengths": [int(x[0].size) for x in stretches],
                  "unreadable": float(np.mean(np.isnan(allb)))}  # fmt: skip
        print("basis", s, round(r_fly, 3), pairs, flush=True)
    return out


def share_above(meds: list[float], thr: float) -> dict[str, Any]:
    k = int(np.sum(np.asarray(meds) > thr))
    return {"share": k / len(meds), "interval": lt.wilson(k, len(meds))}


def run(root: Path, n_data: int) -> dict[str, Any]:
    bank = lt.bank_k17(root)
    g_by = lt.gains("kim2017")
    flies = sorted(bank)
    banks = [bank[f] for f in flies]
    m1 = [{"stretches": 64, "lengths": None, "unreadable": tw.SUBSETS["m1"]["unreadable"]}] * 10
    zero = [0.0] * len(flies)
    res: dict[str, Any] = {"lag_volumes": LAG, "max_move_deg": MAX_MOVE, "datasets": n_data,
                           "flies": flies}  # fmt: skip
    rng = np.random.default_rng([SEED, 1])
    cal = twin(rng, m1, zero, banks, n_data)
    thr = float(np.percentile(cal["medians"], Q))
    rng = np.random.default_rng([SEED, 2])
    chk = twin(rng, m1, zero, banks, n_data)
    fa = share_above(chk["medians"], thr)
    res["m1_layout"] = {
        "threshold": thr,
        "no_follow_median_q05_q95": [float(np.median(cal["medians"])),
                                     *np.percentile(cal["medians"], [5, 95]).tolist()],
        "false_alarm": fa | {"verdict": lt.verdict(fa["interval"])},
        "per_fly_q95_no_follow": float(np.nanpercentile(np.ravel(cal["flies"]), Q)),
    }  # fmt: skip
    for i, key in enumerate(("orthogonal", "least_squares")):
        rng = np.random.default_rng([SEED, 3 + i])
        fol = twin(rng, m1, [g_by[f][key] for f in flies], banks, n_data)
        res["m1_layout"][f"power_at_{key}_gains"] = share_above(fol["medians"], thr) | {
            "median_q05_q95": [float(np.median(fol["medians"])),
                               *np.percentile(fol["medians"], [5, 95]).tolist()],
            "gains": [g_by[f][key] for f in flies],
        }  # fmt: skip
    b = basis(root)
    lay = [{"stretches": len(b[f]["lengths"]), "lengths": b[f]["lengths"],
            "unreadable": b[f]["unreadable"]} for f in flies]  # fmt: skip
    rng = np.random.default_rng([SEED, 5])
    bcal = twin(rng, lay, zero, banks, n_data)
    bthr = float(np.percentile(bcal["medians"], Q))
    med = float(np.nanmedian([b[f]["r"] for f in flies]))
    res["basis"] = {"flies": b, "median": med, "threshold_at_its_counts": bthr,
                    "share_of_no_follow_twins_at_or_above_it": float(
                        np.mean(np.asarray(bcal["medians"]) >= med))}  # fmt: skip
    return res


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    n_data = int(argv[2]) if len(argv) > 2 else 1000
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()  # fmt: skip
    # Runs queued beside this one write untracked files under reports/, so the tree is read as
    # clean when nothing outside reports/ differs from the commit, untracked code included.
    dirty = subprocess.run([*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
                           capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    t0 = time.time()
    res = run(Path(argv[1]), n_data)
    res |= {"commit": commit, "tree_clean": not dirty, "seconds": round(time.time() - t0, 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    name = "follow_rule.json.gz" if n_data >= 1000 else "follow_rule_trial.json.gz"
    (OUT / name).write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
