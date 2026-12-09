"""D-369, item one: the rehearsal's 21 read power flies by their decay time, at both waits,
exploratory and in-sample for the landscape row's k. No file is opened here. The table joins three
records already written: the decay (`decay.json.gz`, D-356), the rehearsal at the longer wait
(`rehearsal.json.gz`, D-358) and the rehearsal at the chosen wait (`rehearsal_chosen.json.gz`,
D-369).

Per fly: its decay time, its admitted trials at each wait, its measured return over the read at
each wait (the mean over admitted trials of the movement toward c over the push, taken from the
trials for every fly with an admitted trial, whether or not its dark fit held), and the row's-k
version's D, the row's-k engine's score less free drift's, where the fly was scored (10 admitted
trials or more). Across flies: the Spearman rank correlation between decay time and measured
return at each wait, its interval from 2,000 resamples of flies, the median measured return over
flies with 10 admitted trials or more, the protocol's scoring rule, with its interval against the
row's 1 - exp(-kT), the pooled median over every admitted trial, the return
against laser power in thirds as each rehearsal record gives it, and the row's-k test at each wait.

Writes reports/bio/fly_prediction/rehearsal_by_decay.json.gz and prints the table.

    python -I scripts/bio/fly_prediction_rehearsal_by_decay.py
"""

from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_prediction as fp

SEED = 20261213
BOOT = 2000
WAITS = ("chosen", "longer")


def load(name: str) -> dict[str, Any]:
    return json.loads(gzip.decompress((fp.OUT / name).read_bytes()))


def interval(draws: list[float]) -> list[float]:
    return np.nanpercentile(draws, [2.5, 97.5]).tolist()


def across(rows: list[dict[str, Any]], w: str, rng: np.random.Generator) -> dict[str, Any]:
    ok = [
        r
        for r in rows
        if r["tau_s"] is not None
        and r[w]["return_trials"] is not None
        and r[w]["admitted"] >= fp.MIN_TRIALS
    ]
    tau = np.array([r["tau_s"] for r in ok])
    ret = np.array([r[w]["return_trials"] for r in ok])
    rho = float(spearmanr(tau, ret).statistic) if ok else float("nan")
    rhos, meds = [], []
    for _ in range(BOOT):
        i = rng.integers(0, len(ok), len(ok))
        meds.append(float(np.median(ret[i])))
        rhos.append(float(spearmanr(tau[i], ret[i]).statistic) if np.ptp(tau[i]) > 0 else np.nan)
    trials = [y / abs(d0) for r in rows for y, d0 in r[w]["admitted_y_over_push"]]
    return {
        "flies": len(ok),
        "flies_rule": f"flies with {fp.MIN_TRIALS} admitted trials or more, the scoring rule",
        "spearman_tau_against_return": rho,
        "spearman_interval": interval(rhos),
        "return_median_over_flies": float(np.median(ret)) if ok else None,
        "return_median_interval": interval(meds) if ok else None,
        "return_median_over_trials": float(np.median(trials)) if trials else None,
        "trials": len(trials),
    }


def main(argv: list[str]) -> int:
    decay, recs = load("decay.json.gz"), {"longer": load("rehearsal.json.gz")}
    recs["chosen"] = load("rehearsal_chosen.json.gz")
    rows = []
    for key in sorted(recs["longer"]["flies"]):
        prot, sess = key.split("|")
        d = decay["flies"].get(sess, {})
        row: dict[str, Any] = {
            "fly": sess,
            "protocol": prot,
            "tau_s": d.get("tau_s"),
            "lights": recs["longer"]["flies"][key]["lights"],
            "k_dark": recs["longer"]["flies"][key]["fit"]["k"],
        }
        for w in WAITS:
            f = recs[w]["flies"][key]
            s = f["scores"]
            adm = [t for t in f["trials"] if t["admitted"] and not t["bar_after"]]
            row[w] = {
                "admitted": s["admitted"],
                "scored": s["scored"],
                "return_measured": s.get("return_measured"),
                "return_trials": float(np.mean([t["y"] / abs(t["d0"]) for t in adm]))
                if adm
                else None,
                "return_rows": s.get("return_rows"),
                "D_row": (s["stands"] - s["free"]) if s["scored"] else None,
                "T": adm[0]["T"] if adm else None,
                "admitted_y_over_push": [(t["y"], t["d0"]) for t in adm],
            }
        rows.append(row)
    rng = np.random.default_rng(SEED)
    summary: dict[str, Any] = {}
    for w in WAITS:
        t_w = next(r[w]["T"] for r in rows if r[w]["T"] is not None)
        summary[w] = across(rows, w, rng) | {
            "T": t_w,
            "return_rows": 1 - math.exp(-fp.ROW_K * t_w),
            "window": recs[w].get("window", {"name": w}),
            "return_against_power": recs[w]["summary"]["return_against_power"],
            "test": recs[w]["summary"]["test"],
            "test_flying_only_d273": recs[w]["summary"]["test_flying_only_d273"],
            "record_commit": recs[w]["commit"],
        }
    for r in rows:
        for w in WAITS:
            del r[w]["admitted_y_over_push"]
    git = ["git", "-C", str(fp.REPO)]
    commit = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    res = {
        "label": "exploratory, in-sample for the landscape row's k, D-273's read power flies, "
        "D-369 item one",
        "summary": summary,
        "flies": rows,
        "decay_commit": decay["commit"],
        "commit": commit,
    }
    out = fp.OUT / "rehearsal_by_decay.json.gz"
    out.write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print(
        "| fly | protocol | decay s | k dark | admitted chosen, longer | return chosen | "
        "return longer | D row chosen | D row longer |"
    )
    print("|---|---|---|---|---|---|---|---|---|")

    def f(x: Any, n: int = 3) -> str:
        return "" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{n}f}"

    for r in sorted(rows, key=lambda r: (r["tau_s"] is None, r["tau_s"] or 0)):
        c, lo = r["chosen"], r["longer"]
        print(
            f"| {r['fly']} | {r['protocol']} | {f(r['tau_s'], 2)} | {f(r['k_dark'])} | "
            f"{c['admitted']}, {lo['admitted']} | {f(c['return_trials'])} | "
            f"{f(lo['return_trials'])} | {f(c['D_row'])} | {f(lo['D_row'])} |"
        )
    print(json.dumps(summary, indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
