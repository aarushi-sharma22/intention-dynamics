"""Run the Finkelstein fit, the stages that read no outcome, and stop before scoring (D-188).

Every processed Finkelstein session is read through the lock, which checks the list against
D-188. The ALM sessions are prepared, three at a time: the nuisance table's instrument on their
plain trials, sigma and R, and the fit half's distractor trials decoded with it
(``intention.bio.fit.finkelstein``). The sessions with a sigma are then fitted together, the four
forms through the grid filter. The record goes to reports/bio/finkelstein_fit/runs/
finkelstein_fit.json.gz with the commit it ran at, which must be clean, and the run stops if the
record holds a trial of the score half. Nothing here calls the held-out scoring function, and no
score-half trial is binned.

    caffeinate -i uv run python scripts/bio/run_finkelstein_fit.py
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
from intention.bio.fit import finkelstein
from intention.bio.fit.session import SETTINGS

OUT = REPO_ROOT / "reports" / "bio" / "finkelstein_fit"


def _one(path: str) -> finkelstein.Prepared | None:
    """One session prepared, or None when its units are not in ALM."""
    s = read_session(Path(path))
    if not lock.in_alm(s):
        return None
    return finkelstein.prepare(s, lock.listed(finkelstein.DATASET, s.sidecar.session_id))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The Finkelstein fit, stopping before scoring.")
    ap.add_argument("--jobs", type=int, default=3, help="sessions prepared at once")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit}), so the fit has no commit to record")
        return 1
    if lock.sha256(lock.FINKELSTEIN_LIST_FILE) != lock.recorded_finkelstein_sha256():
        print("the Finkelstein list does not match D-188")
        return 1
    started = time.time()
    begun = f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"
    print(f"commit {commit}, started {begun}", flush=True)
    paths = [str(p) for p in sorted((PROCESSED_ROOT / finkelstein.DATASET).glob("*.npz"))]
    prepared: list[finkelstein.Prepared] = []
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for p in pool.map(_one, paths):
            if p is None:
                continue
            prepared.append(p)
            r = p.record
            line = r["failure"] or (
                f"sigma {r['sigma']:.3f}, R {r['R']:.4f}, fit half {r['fit_half']}, Mini share "
                f"{r['mini_share']:.3f} ({r['mini_reference']})"
            )
            print(f"{p.session_id}: {line}", flush=True)
    fitted = [p for p in prepared if not p.failure]
    print(f"{len(prepared)} ALM sessions, {len(fitted)} with a fit", flush=True)
    records = [p.record for p in prepared]
    halves = {p.session_id: lock.listed(finkelstein.DATASET, p.session_id) for p in prepared}
    touched = finkelstein.touched_score_half({"sessions": records}, halves)
    if touched:
        print(f"the fit read {len(touched)} trials outside the fit half: {touched[:5]}")
        return 1
    pooled = finkelstein.fit(fitted)
    run = {
        "commit": commit,
        "decisions": "D-179, D-181, D-184, D-186, D-187, D-188, D-189",
        "list_sha256": lock.sha256(lock.FINKELSTEIN_LIST_FILE),
        "settings": SETTINGS.__dict__,
        "span_s": finkelstein.SPAN_S,
        "steps": [list(s) for s in finkelstein.STEPS],
        "sessions": records,
        "pooled": pooled,
        "started": begun,
        "finished": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}",
        "seconds": round(time.time() - started, 1),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    path = OUT / "runs" / "finkelstein_fit.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    for form, info in pooled["fits"].items():
        print(
            f"{form}: log-likelihood {info['log_likelihood']:.1f}, {info['evaluations']} "
            f"evaluations, converged {info['converged']}, ratio {info['ratio']:.3f}, gain "
            f"{info['gain'][0]:.3f} to {info['gain'][1]:.3f}",
            flush=True,
        )
    print(f"wrote {path.relative_to(REPO_ROOT)} in {run['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
