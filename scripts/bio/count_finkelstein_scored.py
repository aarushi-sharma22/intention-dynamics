"""Count the score half of the Finkelstein primary set: the lock's score-half distractor trials in
the ALM sessions with a sigma, S5 apart, left by the steps the fit half passes through
(``intention.bio.fit.finkelstein.STEPS``), in total and by class (D-188).

The sessions with a sigma are those the committed nuisance table gives one. Every session is read
through the lock, and only trial fields are read: no outcome, which the lock and Finkelstein's
blinding hold as locked, and no spike. Prints the counts for section 9 of
prereg/bio_phase1_finkelstein.md.

    uv run python scripts/bio/count_finkelstein_scored.py
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter

from intention.bio.data import lock
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import finkelstein
from intention.bio.toy.v2 import finkelstein_path as fp

NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "finkelstein_nuisance.json.gz"


def main() -> int:
    with gzip.open(NUISANCE, "rt", encoding="utf-8") as fh:
        rows = json.load(fh)["sessions"]
    sigma = {r["session"]: r.get("sigma") for r in rows}
    sessions = 0
    listed = 0
    kept: Counter[str] = Counter()
    removed: Counter[str] = Counter()
    for path in sorted((PROCESSED_ROOT / finkelstein.DATASET).glob("*.npz")):
        s = read_session(path)
        sid = s.sidecar.session_id
        if not lock.in_alm(s) or sigma.get(sid) is None:
            continue
        halves = lock.listed(finkelstein.DATASET, sid)
        score = sum(h == "score" for h in halves.values())
        if score == 0:
            continue
        sessions += 1
        listed += score
        _, codes, gone = finkelstein.half_rows(s, halves, "score")
        for k, (onset, pulse) in enumerate(fp.CLASSES, start=1):
            kept[f"{onset} {pulse}"] += int((codes == k).sum())
        removed.update(gone)
    total = sum(kept.values())
    print(
        f"{sessions} sessions with a sigma and a score half, {listed} listed score-half trials, "
        f"{total} left by the steps"
    )
    print("by class: " + ", ".join(f"{k} {v}" for k, v in kept.items()))
    print("removed: " + ", ".join(f"{k} {v}" for k, v in removed.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
