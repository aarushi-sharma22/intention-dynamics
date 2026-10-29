"""D-194: whether the coordinate tracks the plan on plain error trials, before the tag.

Over the 49 ALM sessions with a sigma, the plain drift trials, those that did not train the
decode, each with its endpoint from D-192's record, the mean decoded position over the last 100 ms
of the delay. For the plain incorrect trials, where the lick made is the other side from the
instruction, the share whose endpoint sits on the side of the lick made, beside the same share on
the plain correct trials, pooled over trials with a 95% percentile interval over 1,000 resamples
of sessions, and per session, S5's row among them. Only plain trials' outcomes are read, which the
lock does not hold and Finkelstein's blinding leaves in the processed files (FK2).

Writes reports/bio/finkelstein_fit/plain_errors.md and runs/plain_errors.json.gz.

    uv run python scripts/bio/finkelstein_plain_errors.py
"""

from __future__ import annotations

import gzip
import json
import sys
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import finkelstein

OUT = REPO_ROOT / "reports" / "bio" / "finkelstein_fit"
S5 = "sub-353936_ses-20170617"
RESAMPLES, SEED = 1000, 20261029


def rows_of(sid: str, ends: dict[str, Any]) -> dict[str, list[bool]]:
    """One session's plain drift trials by outcome: for each, whether its endpoint sits on the
    side of the lick made."""
    t = read_session(PROCESSED_ROOT / finkelstein.DATASET / f"{sid}.npz").trials
    outcome = {
        int(i): (str(o), str(a))
        for i, o, a in zip(t["trial_id"], t["outcome"], t["lick_side_actual"], strict=True)
    }
    out: dict[str, list[bool]] = {"correct": [], "incorrect": []}
    for trial, onset, end in zip(ends["trial_ids"], ends["onset"], ends["end"], strict=True):
        if onset != "none":
            continue
        result, lick = outcome[int(trial)]
        if result in out and lick in ("left", "right"):
            out[result].append((end > 0) == (lick == "right"))
    return out


def pooled(per: dict[str, dict[str, list[bool]]], kind: str) -> dict[str, Any]:
    names = [s for s in per if per[s][kind]]
    hits = np.array([sum(per[s][kind]) for s in names], dtype=float)
    counts = np.array([len(per[s][kind]) for s in names], dtype=float)
    draws = np.random.default_rng(SEED).integers(0, len(names), size=(RESAMPLES, len(names)))
    shares = hits[draws].sum(axis=1) / counts[draws].sum(axis=1)
    lo, hi = np.percentile(shares, [2.5, 97.5])
    return {
        "sessions": len(names),
        "trials": int(counts.sum()),
        "share": float(hits.sum() / counts.sum()),
        "interval": [float(lo), float(hi)],
        "sessions_above_half": int(np.sum(hits / counts > 0.5)),
    }


def _pct(v: float | None) -> str:
    return "none" if v is None else f"{100 * v:.1f}%"


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(OUT / "runs" / "endpoints.json.gz", "rt", encoding="utf-8") as fh:
        endpoints = json.load(fh)
    per = {sid: rows_of(sid, ends) for sid, ends in endpoints["ends"].items()}
    result = {"incorrect": pooled(per, "incorrect"), "correct": pooled(per, "correct")}
    rows = {
        sid: {
            k: {"trials": len(v), "share": float(np.mean(v)) if v else None} for k, v in r.items()
        }
        for sid, r in per.items()
    }
    record = {
        "commit": commit,
        "endpoints_from": endpoints["commit"],
        "pooled": result,
        "per_session": rows,
    }
    with gzip.open(OUT / "runs" / "plain_errors.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    lines = [
        "# The plan on plain error trials (D-194)",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/finkelstein_plain_errors.py` under D-194, "
        f"before the tag, from D-192's endpoints at {endpoints['commit'][:7]}. Over the "
        f"{len(per)} ALM sessions with a sigma, each plain drift trial's endpoint, its mean "
        "decoded position over the last 100 ms of the delay, is read against the side of the lick "
        "made: beyond zero for a right lick and below it for a left. On an incorrect trial the "
        "lick made is the other side from the instruction, so a coordinate that tracks the plan "
        "puts its endpoint on the lick's side, and one that holds the instruction puts it on the "
        "other. The training trials, which set the coordinate, are left out. Only plain trials' "
        "outcomes are read, which the lock does not hold.",
        "",
        "| plain trials | sessions | trials | endpoint on the side of the lick made, pooled | 95% "
        "interval over sessions | sessions above half |",
        "|---|---|---|---|---|---|",
        *[
            f"| {k} | {v['sessions']} | {v['trials']} | {_pct(v['share'])} | "
            f"{_pct(v['interval'][0])} to {_pct(v['interval'][1])} | {v['sessions_above_half']} |"
            for k, v in result.items()
        ],
        "",
        f"S5, {S5}: incorrect {rows[S5]['incorrect']['trials']} trials, "
        f"{_pct(rows[S5]['incorrect']['share'])} on the lick's side, correct "
        f"{rows[S5]['correct']['trials']}, {_pct(rows[S5]['correct']['share'])}.",
        "",
        "| session | incorrect trials | on the lick's side | correct trials | on the lick's side |",
        "|---|---|---|---|---|",
        *[
            f"| {sid} | {r['incorrect']['trials']} | {_pct(r['incorrect']['share'])} | "
            f"{r['correct']['trials']} | {_pct(r['correct']['share'])} |"
            for sid, r in rows.items()
        ],
        "",
    ]
    (OUT / "plain_errors.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
