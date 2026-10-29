"""D-195: D-194 rerun under the plan coordinate, which decides whether it is adopted.

For every ALM session the plan coordinate (``finkelstein.plan_instrument``) is built on the plain
trials ``reading.finkelstein_rows`` keeps: half of the plain correct and incorrect trials,
labelled by the lick made and drawn equal by lick side with the session's seed, train the coding
direction and the tuning curves, and the other half are the drift trials. A session whose drift
trials give no sigma is left out (D-123). On the held-out plain trials, each one's endpoint, its
mean decoded position over the last 100 ms of the delay, is read against the side of the lick
made, for the incorrect trials and for the correct, pooled with a 95% percentile interval over
1,000 resamples of sessions and per session. The coordinate is adopted if the incorrect trials'
share is above D-194's 57.2% with an interval clear of it. Only plain trials' outcomes are read,
which the lock does not hold.

Writes reports/bio/finkelstein_fit/plan_coordinate.md and runs/plan_coordinate.json.gz.

    uv run python scripts/bio/finkelstein_plan_coordinate.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import finkelstein, reading

OUT = REPO_ROOT / "reports" / "bio" / "finkelstein_fit"
S5 = "sub-353936_ses-20170617"
RESAMPLES, SEED = 1000, 20261029


def one(path: str) -> dict[str, Any] | None:
    """One ALM session under the plan coordinate: its sigma and, for each held-out plain trial,
    its outcome and whether its endpoint sits on the side of the lick made."""
    s = read_session(Path(path))
    if not lock.in_alm(s):
        return None
    rows, _ = reading.finkelstein_rows(s)
    base = {"session": s.sidecar.session_id}
    if rows.size < 20:
        return base | {"failure": "too few trials"}
    inst = finkelstein.plan_instrument(s, rows)
    if isinstance(inst, str):
        return base | {"failure": inst}
    lags = reading.noise(inst)
    if lags["sigma"] is None:
        return base | {"failure": "noise"}
    t = s.trials
    held = rows[inst.others]
    ends = inst.ml[np.ix_(inst.others, np.flatnonzero(inst.end))].mean(axis=1)
    lick = t["lick_side_actual"][held].astype(str)
    outcome = t["outcome"][held].astype(str)
    out: dict[str, list[bool]] = {"correct": [], "incorrect": []}
    for o, side, e in zip(outcome, lick, ends, strict=True):
        if o in out:
            out[o].append(bool((e > 0) == (side == "right")))
    return base | {
        "failure": "",
        "sigma": float(lags["sigma"]),
        "R": lags["intercept"] / 2,
        "training": int(inst.train.size),
        "drift": int(inst.others.size),
        "on_lick_side": out,
    }


def pooled(sessions: list[dict[str, Any]], kind: str) -> dict[str, Any]:
    mine = [s for s in sessions if s["on_lick_side"][kind]]
    hits = np.array([sum(s["on_lick_side"][kind]) for s in mine], dtype=float)
    counts = np.array([len(s["on_lick_side"][kind]) for s in mine], dtype=float)
    draws = np.random.default_rng(SEED).integers(0, len(mine), size=(RESAMPLES, len(mine)))
    shares = hits[draws].sum(axis=1) / counts[draws].sum(axis=1)
    lo, hi = np.percentile(shares, [2.5, 97.5])
    return {
        "sessions": len(mine),
        "trials": int(counts.sum()),
        "share": float(hits.sum() / counts.sum()),
        "interval": [float(lo), float(hi)],
        "sessions_above_half": int(np.sum(hits / counts > 0.5)),
    }


def _pct(v: float | None) -> str:
    return "none" if v is None else f"{100 * v:.1f}%"


def _mean(v: list[bool]) -> str:
    return _pct(float(np.mean(v)) if v else None)


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    paths = [str(p) for p in sorted((PROCESSED_ROOT / finkelstein.DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = [r for r in pool.map(one, paths) if r is not None]
    sessions = [r for r in got if not r["failure"]]
    with gzip.open(OUT / "runs" / "plain_errors.json.gz", "rt", encoding="utf-8") as fh:
        old = json.load(fh)["pooled"]
    new = {"incorrect": pooled(sessions, "incorrect"), "correct": pooled(sessions, "correct")}
    bar = old["incorrect"]["share"]
    adopted = new["incorrect"]["share"] > bar and new["incorrect"]["interval"][0] > bar
    record = {
        "commit": commit,
        "sessions": len(sessions),
        "failed": {r["session"]: r["failure"] for r in got if r["failure"]},
        "old": old,
        "new": new,
        "bar": bar,
        "adopted": adopted,
        "per_session": {s["session"]: s for s in sessions},
    }
    with gzip.open(OUT / "runs" / "plan_coordinate.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    s5 = record["per_session"].get(S5)
    lines = [
        "# The plan coordinate on Finkelstein (D-195)",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/finkelstein_plan_coordinate.py` under "
        "D-195, before any tag. The coordinate is trained on half of the plain correct and "
        "incorrect trials, labelled by the lick made and drawn equal by lick side with each "
        "session's seed, and read on the other half, the drift trials. Each held-out plain "
        "trial's endpoint, its mean decoded position over the last 100 ms of the delay, is read "
        "against the side of the lick made. D-194's figures, under the coordinate trained on the "
        "instructed side of the correct trials, stand beside them. Only plain trials' outcomes "
        f"are read. {len(sessions)} ALM sessions have a sigma under the plan coordinate.",
        "",
        "| coordinate | plain trials | sessions | trials | endpoint on the side of the lick made "
        "| 95% interval over sessions | sessions above half |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {name} | {k} | {v['sessions']} | {v['trials']} | {_pct(v['share'])} | "
            f"{_pct(v['interval'][0])} to {_pct(v['interval'][1])} | {v['sessions_above_half']} |"
            for name, block in (("instruction, D-194", old), ("plan, D-195", new))
            for k, v in block.items()
        ],
        "",
        f"The plan coordinate is {'adopted' if adopted else 'not adopted'}: its incorrect trials' "
        f"share, {_pct(new['incorrect']['share'])}, interval "
        f"{_pct(new['incorrect']['interval'][0])} to {_pct(new['incorrect']['interval'][1])}, "
        + ("is above" if adopted else "is not above")
        + f" D-194's {_pct(bar)} with an interval clear of it (D-195).",
        "",
        (
            f"S5, {S5}: incorrect {len(s5['on_lick_side']['incorrect'])} held-out trials, "
            f"{_mean(s5['on_lick_side']['incorrect'])} "
            f"on the lick's side, correct {len(s5['on_lick_side']['correct'])}, "
            f"{_mean(s5['on_lick_side']['correct'])}."
            if s5
            else f"S5, {S5}, has no sigma under the plan coordinate."
        ),
        "",
        "| session | sigma | incorrect trials | on the lick's side | correct trials | "
        "on the lick's side |",
        "|---|---|---|---|---|---|",
        *[
            f"| {sid} | {s['sigma']:.3f} | {len(s['on_lick_side']['incorrect'])} | "
            f"{_mean(s['on_lick_side']['incorrect'])} | "
            f"{len(s['on_lick_side']['correct'])} | "
            f"{_mean(s['on_lick_side']['correct'])} |"
            for sid, s in record["per_session"].items()
        ],
        "",
    ]
    (OUT / "plan_coordinate.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
