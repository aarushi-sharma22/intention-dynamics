"""Score the Inagaki fit on the held-out half, once (section 7 as Amendments 1 and 2 amend it,
D-131, #128). Run only after Aarushi wrote "score" in chat.

The script refuses to run if a score record exists, so the scoring runs once. It reads the
held-out list's hash before anything else, refits every session exactly as the stage 7 run did
and checks each fitted single_well k against that run, decodes the score half with each
session's own instrument, computes the primary path log-likelihood and the margins, and then
calls ``score_held_out`` once per scored session, the one call that reads outcomes, for the
switching outcome and the score half's bimodality. Funnelling and the recovery endpoint on the
score half read positions only. The record goes to reports/bio/inagaki_fit/runs/score.json.gz.

When this ran for D-131, ``score_held_out`` took no list and returned every score-half trial of
each session. The call now passes the scored trials, as D-326 requires.

    caffeinate -i uv run python scripts/bio/score_inagaki.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from datetime import UTC, datetime
from typing import Any

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import analysis_set, scoring, session
from intention.bio.score.heldout import score_held_out

PROCESSED = REPO_ROOT / "data" / "processed" / "inagaki2019"
OUT = REPO_ROOT / "reports" / "bio" / "inagaki_fit" / "runs"
RECORD = OUT / "score.json.gz"


def main() -> int:
    if RECORD.exists():
        print(f"{RECORD.relative_to(REPO_ROOT)} exists: the scoring has run once already")
        return 1
    started = datetime.now(UTC)
    clock = time.time()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit before scoring")
        return 1
    list_hash = lock.sha256(lock.LIST_FILE)
    if list_hash != lock.recorded_sha256():
        print("the held-out list does not match the preregistration")
        return 1
    with gzip.open(OUT / "fit.json.gz", "rt", encoding="utf-8") as fh:
        recorded = {s["session"]: s for s in json.load(fh)["sessions"]}

    sessions: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    paths = []
    for path in sorted(PROCESSED.glob("*.npz")):
        s = read_session(path)
        a = analysis_set.build(s)
        if a.count("fit half") + a.count("score half") == 0:
            continue
        fit = session.fit(s, a, lifetime=False)
        sid = fit.session_id
        if not fit.store.ok:
            excluded.append({"session": sid, "failure": fit.store.failure,
                             "score half": a.count("score half")})  # fmt: skip
            continue
        if not np.isclose(fit.store.single_k, recorded[sid]["single_k"], rtol=1e-12):
            raise ValueError(f"{sid}: the refit differs from the stage 7 run")
        half = scoring.decode(s, a, fit)
        scores = scoring.path(fit, half)
        paths.append(scores)

        def score(outcomes: dict[int, tuple[str, str]], fit=fit, half=half) -> dict[str, Any]:  # type: ignore[no-untyped-def]
            return {
                "switching": scoring.switching(
                    fit, half, outcomes, scoring.seed_of(f"forward/{fit.session_id}")
                ),
                "endpoints": scoring.endpoints_against_undisturbed(fit, half, outcomes),
            }

        found = score_held_out(analysis_set.DATASET, sid, half.trial_ids.tolist(), score)
        sessions.append({
            "session": sid,
            "path": scores,
            **found,
            "funnelling": scoring.funnelling(fit, half),
            "recovery": scoring.recovery(fit, half),
        })  # fmt: skip
        print(f"{sid}: scored {half.rows.size} trials", flush=True)

    m = scoring.margins(paths)
    run = {
        "commit": commit,
        "started": f"{started:%Y-%m-%dT%H:%M:%SZ}",
        "list_sha256": list_hash,
        "sessions": sessions,
        "excluded": excluded,
        "margins": m,
        "conditions": scoring.condition_margins(paths),
        "seconds": round(time.time() - clock, 1),
    }
    with gzip.open(RECORD, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    best = m[m["best_rival"]]
    print(f"verdict {m['verdict']}, best rival {m['best_rival']}, margin {best['margin']:.1f}")
    print(f"interval {best['interval']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
