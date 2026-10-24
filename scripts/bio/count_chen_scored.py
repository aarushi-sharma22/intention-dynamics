"""Count the score half of each Chen task: the v2 list's score-half silenced trials in the Chen
sessions with a sigma, left by the steps the fit half passes through
(``intention.bio.fit.chen.STEPS``), in total and by site, the standard task first, which is v2's
primary set, then the three reversed tasks of the reversed-task secondary (#161).

The sessions with a sigma are those the committed nuisance table gives one. Every session is read
through the lock, and only trial fields are read: no outcome, which the lock and Chen's blinding
hold as locked, and no spike. Prints the counts for sections 7 and 9 of prereg/bio_phase1_v2.md.

    uv run python scripts/bio/count_chen_scored.py
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter

from intention.bio.data import lock
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen

NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "nuisance_table.json.gz"


def main() -> int:
    with gzip.open(NUISANCE, "rt", encoding="utf-8") as fh:
        rows = json.load(fh)["sessions"]
    sigma = {r["session"]: r.get("sigma") for r in rows if r["dataset"] == chen.DATASET}
    sessions: Counter[str] = Counter()
    listed: Counter[str] = Counter()
    kept: Counter[str] = Counter()
    sites: dict[str, Counter[str]] = {}
    removed: dict[str, Counter[str]] = {}
    for path in sorted((PROCESSED_ROOT / chen.DATASET).glob("*.npz")):
        s = read_session(path)
        sid = s.sidecar.session_id
        if sigma.get(sid) is None:
            continue
        task = chen.task(s)
        sessions[task] += 1
        halves = lock.listed(chen.DATASET, sid)
        # The fit half's steps, applied to the score half by swapping the halves' names.
        swapped = {t: "fit" if h == "score" else "score" for t, h in halves.items()}
        rows_kept, steps = chen.fit_half_rows(s, swapped)
        listed[task] += sum(h == "score" for h in halves.values())
        kept[task] += rows_kept.size
        removed.setdefault(task, Counter()).update(steps)
        sites.setdefault(task, Counter()).update(
            s.trials["perturbation_site"][rows_kept].astype(str).tolist()
        )
    for task in sorted(sessions, key=lambda t: (t != chen.STANDARD, t)):
        print(
            f"{task}: {sessions[task]} sessions with a sigma, {listed[task]:,} score-half "
            f"trials listed, {kept[task]:,} left by the steps"
        )
        for name, _ in chen.STEPS:
            print(f"  {name}: {removed[task][name]:,} removed")
        for site in chen.SITES:
            print(f"  {site}: {sites[task][site]:,} left")
    return 0


if __name__ == "__main__":
    sys.exit(main())
