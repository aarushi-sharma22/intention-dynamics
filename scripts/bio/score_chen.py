"""Score the v2 Chen fit on the held-out half, once, under section 7 of prereg-bio1-v2 (#168).
Run only after Aarushi wrote "score" in chat (D-158, D-164).

The script refuses to run if a score record exists, so the scoring runs once, and refuses a tree
with uncommitted changes. It reads the v2 held-out list's hash against D-157 before anything
else, rebuilds the three shapes from the fit record and checks their fixed points, then reads
every Chen session through the lock, three at a time (``intention.bio.fit.chen_scoring``). Each
standard-task session with a fit is scored on its score half with its instrument rebuilt and its
sigma checked against the record, and each reversed-task session with a sigma gets the
reversed-task secondary. No call reads the outcome of a silenced trial. The record goes to
reports/bio/chen_fit/runs/score.json.gz.

    caffeinate -i uv run python scripts/bio/score_chen.py
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen, secondary
from intention.bio.fit import chen_scoring as cs
from intention.bio.reproduction.inagaki import bootstrap_sem
from intention.bio.toy.routes import filtered

RUNS = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs"
FIT = RUNS / "chen_fit.json.gz"
RECORD = RUNS / "score.json.gz"
REVERSED = ("Fully reversed task", "Reversed contingency task", "Reversed tactile stimulus task")
POOLED = ("Fully reversed task", "Reversed contingency task")  # tactile is identical (D-162)


@lru_cache(maxsize=1)
def _fit() -> dict[str, Any]:
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _one(path: str) -> dict[str, Any]:
    s = read_session(Path(path))
    sid = s.sidecar.session_id
    fit = _fit()
    recorded = next((r for r in fit["sessions"] if r["session"] == sid and not r["failure"]), None)
    models = cs.models_from(fit["pooled"])
    return cs.score_session(s, lock.listed(chen.DATASET, sid), models, recorded)


def _primary(results: list[dict[str, Any]], fit: dict[str, Any]) -> dict[str, Any]:
    pooled = fit["pooled"]
    scored = [r for r in results if r["task"] == chen.STANDARD and not r["failure"]]
    edf = pooled["shapes"]["edf"]
    penalty = {r: float(edf["store"] - edf[r]) for r in cs.RIVALS}
    seed = cs.seed_of("bootstrap")
    raw = filtered.margins(scored, dict.fromkeys(cs.RIVALS, 0.0), seed)
    penalised = filtered.margins(scored, penalty, seed)
    points = pooled["shapes"]["fixed_points"]["store"]
    bins = (pooled["bins"]["centres"], pooled["bins"]["pairs"])
    lo, hi = pooled["range"]
    best = penalised["best_rival"]
    per_session = sorted(
        (
            {
                "session": r["session"],
                "trials": r["trials"],
                "pairs": r["pairs"],
                "over single_well": r["store"] - r["single_well"],
                "over cue_driven": r["store"] - r["cue_driven"],
            }
            for r in scored
        ),
        key=lambda x: -x[f"over {best}"],
    )
    conditions = {}
    for site in chen.SITES:
        rows = [r["sites"][site] for r in scored]
        trials = int(sum(x["trials"] for x in rows))
        sessions = int(sum(x["trials"] > 0 for x in rows))
        power = [p for x in rows for p in x["power"]]
        sums = {m: float(sum(x[m] for x in rows)) for m in cs.MODELS}
        conditions[site] = {
            "sessions": sessions,
            "trials": trials,
            "pairs": int(sum(x["pairs"] for x in rows)),
            "power_mw": float(np.median(power)) if power else None,
            **sums,
            "over single_well": sums["store"] - sums["single_well"],
            "over cue_driven": sums["store"] - sums["cue_driven"],
            "against the minimum": cs.against_minimum(sessions, trials),
        }
    return {
        "sessions": len(scored),
        "trials": int(sum(r["trials"] for r in scored)),
        "pairs": int(sum(r["pairs"] for r in scored)),
        "edf": edf,
        "penalty": penalty,
        "seed": seed,
        "raw": raw,
        "penalised": penalised,
        "rule": filtered.store_passes(penalised, points, bins),
        "fixed_points": cs.fixed_point_table(points, lo, hi, bins),
        "range": [lo, hi],
        "conditions": conditions,
        "per_session": per_session,
    }


def _reversed(results: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    terms_by_task = {}
    for task in REVERSED:
        rows = [r for r in results if r["task"] == task and not r["failure"]]
        terms = np.array([r["lick"] - r["cue"] for r in rows], dtype=float)
        terms_by_task[task] = terms
        trials = int(sum(r["trials"] for r in rows))
        entry = cs.bootstrap(terms, cs.seed_of(f"reversed/{task}")) | {
            "trials": trials,
            "pairs": int(sum(r["pairs"] for r in rows)),
            "against the minimum": cs.against_minimum(len(rows), trials),
            "largest term": float(np.abs(terms).max()) if terms.size else None,
        }
        if task not in POOLED:
            entry["against the minimum"] = "identical by construction, margin zero"
        out[task] = entry
    pooled = np.concatenate([terms_by_task[t] for t in POOLED])
    trials = int(sum(out[t]["trials"] for t in POOLED))
    out["pooled"] = cs.bootstrap(pooled, cs.seed_of("reversed/pooled")) | {
        "tasks": list(POOLED),
        "trials": trials,
        "against the minimum": cs.against_minimum(int(pooled.size), trials),
    }
    out["failures"] = [
        {"session": r["session"], "task": r["task"], "failure": r["failure"]}
        for r in results
        if r["task"] in REVERSED and r["failure"]
    ]
    return out


def _secondary(results: list[dict[str, Any]]) -> dict[str, Any]:
    scored = [r for r in results if r["task"] == chen.STANDARD and not r["failure"]]
    recovery = {}
    for site in chen.SITES:
        entries = [r["recovery"][site] for r in scored]
        read = [x for x in entries if x["read"]]
        times = [x["seconds"] for x in read if x["seconds"] is not None]
        mean, sem = (None, None)
        if times:
            seed = cs.seed_of(f"recovery/{site}")
            mean, sem = bootstrap_sem(np.asarray(times), cs.RESAMPLES, seed)
        recovery[site] = {
            "sessions with the site": len(read),
            "sessions that recover": len(times),
            "mean_s": mean,
            "sem_s": sem,
            "failures": [r["session"] for r in scored if r["recovery"][site].get("failure")],
        }
    ends = [v for r in scored for side in ("right", "left") for v in r["endpoints"][side]]
    return {
        "recovery": recovery,
        "bimodality": {"endpoints": len(ends), "share": secondary.middle_share(ends)},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Score the v2 Chen fit once.")
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args(argv)
    if RECORD.exists():
        print(f"{RECORD.relative_to(REPO_ROOT)} exists: the scoring has run once already")
        return 1
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit}): commit before scoring")
        return 1
    list_hash = lock.sha256(lock.V2_LIST_FILE)
    if list_hash != lock.recorded_v2_sha256():
        print("the v2 held-out list does not match D-157")
        return 1
    started = datetime.now(UTC)
    clock = time.time()
    fit = _fit()
    models = cs.models_from(fit["pooled"])
    store_points = filtered.fixed_points(models["store"], *fit["pooled"]["range"])
    print(
        f"commit {commit}, list {list_hash[:16]}, started {started:%Y-%m-%dT%H:%M:%SZ}", flush=True
    )
    paths = [str(p) for p in sorted((PROCESSED_ROOT / chen.DATASET).glob("*.npz"))]
    results = []
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for r in pool.map(_one, paths):
            results.append(r)
            print(
                f"{r['session']} ({r['task']}): {r['failure'] or str(r['trials']) + ' trials'}",
                flush=True,
            )
    run = {
        "commit": commit,
        "tag": "prereg-bio1-v2",
        "issue": "#168",
        "started": f"{started:%Y-%m-%dT%H:%M:%SZ}",
        "list_sha256": list_hash,
        "fit_commit": fit["commit"],
        "store_points": store_points,
        "primary": _primary(results, fit),
        "reversed": _reversed(results),
        "secondary": _secondary(results),
        "sessions": results,
        "finished": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}",
        "seconds": round(time.time() - clock, 1),
    }
    with gzip.open(RECORD, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    print(f"wrote {RECORD.relative_to(REPO_ROOT)} in {run['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
