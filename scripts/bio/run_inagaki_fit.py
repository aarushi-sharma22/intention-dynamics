"""Run the Inagaki fit on the tagged plan, stages 1 to 6, and stop before held-out scoring (#128).

Stage 1 builds every session's analysis set, writes its counts to
reports/bio/inagaki_fit/analysis_set.md and compares the scored silenced trials with the minimum
of section 9, 250. Below it the run stops. Stages 2 to 6 fit every session that holds a silenced
trial of the primary set, then fit the pooled landscape and compute the secondary outcomes that
use positions only. The records go to reports/bio/inagaki_fit/runs/fit.json.gz. Nothing here calls
the held-out scoring function (D-127).

    caffeinate -i uv run python scripts/bio/run_inagaki_fit.py
"""

from __future__ import annotations

import argparse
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
from intention.bio.fit import analysis_set, secondary, session
from intention.bio.fit.analysis_set import ROLES, STEPS
from intention.bio.toy import score

PROCESSED = REPO_ROOT / "data" / "processed" / "inagaki2019"
OUT = REPO_ROOT / "reports" / "bio" / "inagaki_fit"
MINIMUM = 250  # section 9


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return out


def stage_one(sets: list[analysis_set.AnalysisSet], commit: str) -> tuple[int, dict[str, int]]:
    """Write the analysis-set counts and return the scored silenced trials, in all and by
    power."""
    header = ["session", "trials", *[name for name, _ in STEPS], *ROLES]
    rows: list[list[Any]] = []
    total = {k: 0 for k in ["trials", *[n for n, _ in STEPS], *ROLES]}
    by_power: dict[str, int] = {}
    for a in sets:
        counts = [a.trials, *[a.removed[n] for n, _ in STEPS], *[a.count(r) for r in ROLES]]
        rows.append([a.session_id, *counts])
        for key, value in zip(total, counts, strict=True):
            total[key] += value
        for p in a.power[a.rows["score half"]]:
            by_power[f"{p:g} mW"] = by_power.get(f"{p:g} mW", 0) + 1
    rows.append(["all", *total.values()])
    scored = total["score half"]
    lines = [
        "# Inagaki fit, stage 1: the analysis set",
        "",
        f"Built on {datetime.now(UTC):%Y-%m-%d} at commit {commit[:7]} by "
        "`scripts/bio/run_inagaki_fit.py`, through `intention.bio.fit.analysis_set`, on the plan "
        "tagged prereg-bio1-v1 (D-128, #128). Every session is read through "
        "`format.read_session`, so every silenced trial's outcome reads locked.",
        "",
        "Each column from E1 to decision 7 counts the trials a step removes that no earlier step "
        "removed, so a session's counts sum to its trials. The last four columns are the trials "
        "left: the undisturbed correct and incorrect trials, and the silenced trials at 0.2 and "
        "0.3 mW in the fit half and the score half of the held-out list.",
        "",
        *[f"- {name}: {what}." for name, what in STEPS],
        "",
        *_table(header, rows),
        "",
        f"Scored silenced trials, the score half at 0.2 and 0.3 mW: {scored}, against the minimum "
        f"of section 9, {MINIMUM}. By power: "
        + ", ".join(f"{k} {v}" for k, v in sorted(by_power.items()))
        + ". Section 7 leaves open whether the path score pools a session's power levels.",
        "",
        "E1 reads the outcome, which is locked on listed trials, so it removes 14 of its 18 trials "
        "here. The other 4, the HI148_051718 tag trials of T-I08, are listed and leave at the "
        "light-off step, since no source describes their protocol.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis_set.md").write_text("\n".join(lines), encoding="utf-8")
    return scored, by_power


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-lifetime", action="store_true", help="skip the lifetimes")
    args = parser.parse_args()
    commit = git_commit(REPO_ROOT)
    started = time.time()

    sessions = {p.stem: read_session(p) for p in sorted(PROCESSED.glob("*.npz"))}
    sets = [analysis_set.build(s) for s in sessions.values()]
    scored, by_power = stage_one(sets, commit)
    print(f"stage 1: {scored} scored silenced trials, {by_power}", flush=True)
    if scored < MINIMUM:
        print(f"below the minimum of {MINIMUM}: stopping before the fit", flush=True)
        return 1

    fits, records = [], []
    for a in sets:
        if a.count("fit half") + a.count("score half") == 0:
            continue
        f = session.fit(sessions[a.session_id], a, lifetime=not args.no_lifetime)
        record = f.record()
        record["score half"] = a.count("score half")
        record["removed"] = a.removed
        if f.fitted:
            record["secondary"] = secondary.outcomes(f)
        fits.append(f)
        records.append(record)
        print(f"{a.session_id}: {record['failure'] or 'fitted'}", flush=True)

    store, life = session.pooled(fits, lifetime=not args.no_lifetime)
    margins = score.margins(store.stable, store.ridges) if store.ok else (np.nan, np.nan)
    pooled = {
        "failure": store.failure,
        "noise": store.noise_lags,
        "range": [store.lo, store.hi],
        "stable": list(store.stable),
        "ridges": list(store.ridges),
        "margins": [None if not np.isfinite(m) else m for m in margins],
        "lifetime_s": None if life is None else life[0],
        "lifetime_capped": None if life is None else life[1],
        "single_k": store.single_k,
        "cue_k": store.cue_k,
        "cue_c": store.cue_c,
        "bins": {
            "centres": store.centres.tolist(),
            "drift": store.drift.tolist(),
            "weights": store.spline_weights.tolist(),
        },
    }
    run = {
        "commit": commit,
        "tag": "prereg-bio1-v1",
        "list_sha256": lock.sha256(lock.LIST_FILE),
        "settings": session.SETTINGS.__dict__,
        "read_s": session.READ_S,
        "ratio_limit": session.RATIO_LIMIT,
        "lifetime": {
            "dt_s": session.LIFETIME_DT_S,
            "runs": session.LIFETIME_RUNS,
            "cap_s": session.LIFETIME_CAP_S,
        },
        "scored_silenced": scored,
        "scored_by_power": by_power,
        "sessions": records,
        "pooled": pooled,
        "seconds": round(time.time() - started, 1),
        "finished": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}",
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    path = OUT / "runs" / "fit.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    print(f"wrote {path.relative_to(REPO_ROOT)} in {run['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
