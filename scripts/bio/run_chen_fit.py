"""Run the v2 fit on Chen 2021, the stages that read no outcome, and stop before scoring (#159).

Every processed Chen session is read through the lock, which checks the v2 list against D-157.
The standard-task sessions are prepared, three at a time: the nuisance table's instrument on
their undisturbed trials, sigma and R, the fit half decoded with it, and the grid filter's
fitting trials (``intention.bio.fit.chen``). The sessions with a sigma are then fitted together:
the shared fit on decoded recovery pairs for the range, the rivals through the filter, and D-148's
three shapes through the filter. The record goes to reports/bio/chen_fit/runs/chen_fit.json.gz with
the commit it ran at, which must be clean. Nothing here calls the held-out scoring function, and
no score-half trial is binned (D-157, D-158).

    caffeinate -i uv run python scripts/bio/run_chen_fit.py
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen
from intention.bio.fit.session import SETTINGS

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"


def _one(path: str) -> chen.Prepared | None:
    """One session prepared, or None when it is not a standard-task session."""
    s = read_session(Path(path))
    if chen.task(s) != chen.STANDARD:
        return None
    return chen.prepare(s, lock.listed(chen.DATASET, s.sidecar.session_id))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The v2 fit on Chen 2021, stopping before scoring.")
    ap.add_argument("--jobs", type=int, default=3, help="sessions prepared at once")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit}), so the fit has no commit to record")
        return 1
    if lock.sha256(lock.V2_LIST_FILE) != lock.recorded_v2_sha256():
        print("the v2 list does not match D-157")
        return 1
    started = time.time()
    begun = f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"
    print(f"commit {commit}, started {begun}", flush=True)
    paths = [str(p) for p in sorted((PROCESSED_ROOT / chen.DATASET).glob("*.npz"))]
    prepared: list[chen.Prepared] = []
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for p in pool.map(_one, paths):
            if p is None:
                continue
            prepared.append(p)
            r = p.record
            line = (
                r["failure"] or f"sigma {r['sigma']:.3f}, R {r['R']:.4f}, fit half {r['fit_half']}"
            )
            print(f"{p.session_id}: {line}", flush=True)
    fitted = [p for p in prepared if not p.failure]
    print(f"{len(prepared)} standard-task sessions, {len(fitted)} with a fit", flush=True)
    pooled = chen.fit(fitted)
    run = {
        "commit": commit,
        "issue": "#159",
        "decisions": "D-132 to D-156, D-157, D-158",
        "list_sha256": lock.sha256(lock.V2_LIST_FILE),
        "settings": SETTINGS.__dict__,
        "span_s": chen.SPAN_S,
        "steps": [list(s) for s in chen.STEPS],
        "sessions": [p.record for p in prepared],
        "pooled": pooled,
        "started": begun,
        "finished": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}",
        "seconds": round(time.time() - started, 1),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    path = OUT / "runs" / "chen_fit.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    print(f"wrote {path.relative_to(REPO_ROOT)} in {run['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
