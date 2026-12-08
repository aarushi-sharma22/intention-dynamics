"""D-259's score: the score half's outcomes on the late-light silenced trials, read once through the
lock's scoring path on Aarushi's "score" (`docs/bio/2026-11-03_d259_map_late_prediction_spec.md`).

The trials are the prediction's own (``d259_prediction._late_rows``): each model-based session's
score-half silenced trials at the late light's median timing, by site and instructed side. Their
outcomes come from ``heldout.score_held_out``, which checks the list file against D-204's hash and
streams the outcome columns at the score half's rows alone. A trial's lick is wrong when its outcome
is incorrect, and the observed share is the incorrect over the correct and incorrect, as the gate
read the fit half's, with no-response and early-lick trials counted beside. Nothing is refitted.

The reading, fixed by the spec before the score, with D-262's widths and D-263's hill reading: the
control and the gate held, so each site and instructed side is read on its own, a hit when its 95%
interval holds the observed share and is narrower than both W and W', a miss otherwise, and not a
prediction when its interval crosses the hill. Each site's pool is reported beside, not read.

When this ran for D-264, ``score_held_out`` took no list and decoded every score-half row of
each session, 12,943 rows of which the count tallied 2,707 (D-326). The call now passes the
prediction's own trials, so that the lock decodes those rows alone.

The score half is read once: the script refuses to run when its record exists. Writes
reports/bio/d259/score.md and reports/bio/d259/runs/score.json.gz.

    caffeinate -i uv run python scripts/bio/d259_score.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d259_prediction as d

from intention.bio.data import map2024
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.score import heldout

RECORD = d.OUT / "runs" / "score.json.gz"
NOTE = d.OUT / "score.md"
KINDS = ("correct", "incorrect", "no_response", "early_lick")


def score_one(job: dict[str, Any]) -> dict[str, Any]:
    """One session's counts by site, instructed side and outcome on the prediction's trials."""
    sid = job["session"]
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows = d._late_rows(s, sid, "score", job["light"])
    cells = {
        int(i): (str(site).removeprefix("alm_"), str(side))
        for i, site, side in zip(
            t["trial_id"][rows], t["perturbation_site"][rows], t["lick_side_instructed"][rows],
            strict=True,
        )
    }  # fmt: skip

    def count(outcomes: dict[int, tuple[str, str]]) -> dict[str, dict[str, dict[str, int]]]:
        out = {x: {sd: dict.fromkeys(KINDS, 0) for sd in d.SIDES} for x in d.SITES}
        for trial, (site, side) in cells.items():
            if site in out and side in d.SIDES:
                out[site][side][outcomes[trial][0]] += 1
        return out

    counts = heldout.score_held_out(map2024.DATASET, sid, sorted(cells), count)
    return {"session": sid, "counts": counts}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if RECORD.exists():
        print(f"{RECORD} exists: the score half is read once")
        return 1
    gate, pred = d.read("gate"), d.read("predict")
    if gate is None or pred is None or pred.get("width_record") != "width_read":
        print("the prediction with D-262's widths comes first")
        return 1
    started = time.time()
    model = [x["session"] for x in gate["sessions"] if x["group"] == d.MODEL]
    jobs = [{"session": sid, "light": gate["light"]} for sid in model]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(score_one, jobs))
    cells: dict[str, Any] = {}
    for x in d.SITES:
        for sd in (*d.SIDES, "pool"):
            sides = d.SIDES if sd == "pool" else (sd,)
            n = {k: sum(g["counts"][x][s][k] for g in got for s in sides) for k in KINDS}
            licked = n["correct"] + n["incorrect"]
            observed = n["incorrect"] / licked if licked else float("nan")
            p = pred["cells"][f"{x}|{sd}"]
            lo, hi = p["interval"]
            inside = bool(lo <= observed <= hi)
            row: dict[str, Any] = {
                "counts": n, "observed": observed, "inside": inside, "predicted": p["predicted"],
                "interval": p["interval"], "width": p["width"], "W": p["W"],
                "W_prime": p["W_prime"],
            }  # fmt: skip
            if sd == "pool":
                row["read"] = "reported beside, not read"
            elif p["hill"]["crosses"]:
                row["read"] = "not a prediction, its interval crosses the hill"
            else:
                narrow = p["width"] < p["W"] and p["width"] < p["W_prime"]
                row["narrower"] = narrow
                row["read"] = "hit" if inside and narrow else "miss"
            cells[f"{x}|{sd}"] = row
    record = {"commit": commit, "sessions": len(got), "per_session": got, "cells": cells,
              "seconds": time.time() - started}  # fmt: skip
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RECORD, "wt", encoding="utf-8") as fh:
        json.dump(record, fh, default=float)
    lines = note(record)
    NOTE.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _why(x: dict[str, Any]) -> str:
    if x["read"] != "miss":
        return ""
    parts = []
    if not x["inside"]:
        parts.append("the observed share lies outside the interval")
    if not x["narrower"]:
        parts.append("the interval is not narrower than both widths")
    return ", and ".join(parts)


def note(r: dict[str, Any]) -> list[str]:
    lines = [
        "# D-259's score",
        "",
        f'Read once on Aarushi\'s "score" by `scripts/bio/d259_score.py` at {r["commit"][:7]}, '
        f"through the lock's scoring path, on the score half of {r['sessions']} sessions. The "
        "observed share is the incorrect over the correct and incorrect. Each cell is read by the "
        "spec's rule with D-262's widths: a hit when its interval holds the observed share and is "
        "narrower than both W and W'. Nothing was refitted.",
        "",
        "| site, instructed side | trials, correct and incorrect | no response, early lick | "
        "observed | predicted | 95% interval | width | W | W' | read | why |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for k, x in r["cells"].items():
        n = x["counts"]
        lines.append(
            f"| {k.replace('|', ', ')} | {n['correct'] + n['incorrect']} | "
            f"{n['no_response']}, {n['early_lick']} | {d._pc(x['observed'])} | "
            f"{d._pc(x['predicted'])} | {d._pc(x['interval'][0])} to {d._pc(x['interval'][1])} | "
            f"{d._pts(x['width'])} | {d._pts(x['W'])} | {d._pts(x['W_prime'])} | {x['read']} | "
            f"{_why(x)} |"
        )
    lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main())
