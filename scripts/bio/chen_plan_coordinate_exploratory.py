"""Exploratory, not registered: D-195's check on Chen, whether the coordinate holds the plan on
error trials there, to tell a Finkelstein problem from a property of the instrument.

On Chen's standard-task sessions, their undisturbed trials as ``reading.chen_rows`` keeps them,
each coordinate is built and read on its own held-out trials: the v2 coordinate
(``reading.instrument``), trained on the instructed side of half the correct trials, and the plan
coordinate (``finkelstein.plan_instrument``), trained on half the correct and incorrect trials
labelled by the lick made. Each held-out trial's endpoint, its mean decoded position over the last
100 ms of the delay, is read against the side of the lick made, for the incorrect and the correct
trials, pooled with a 95% percentile interval over 1,000 resamples of sessions, as D-194 and D-195
read Finkelstein. Only undisturbed trials are read, and the run stops if any is silenced. Nothing
registered on Chen is touched, since its scoring is done.

Writes reports/bio/chen_fit/exploratory_plan_coordinate.md and its run file.

    uv run python scripts/bio/chen_plan_coordinate_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen, finkelstein, reading

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
SPAN_S = chen.SPAN_S
RESAMPLES, SEED = 1000, 20261029
COORDINATES = ("instruction", "plan")


def _shares(inst: reading.Instrument, session: Any) -> dict[str, list[bool]]:
    t = session.trials
    held = inst.rows[inst.others]
    ends = inst.ml[np.ix_(inst.others, np.flatnonzero(inst.end))].mean(axis=1)
    out: dict[str, list[bool]] = {"correct": [], "incorrect": []}
    for o, lick, e in zip(
        t["outcome"][held].astype(str), t["lick_side_actual"][held].astype(str), ends, strict=True
    ):
        if o in out and lick in ("left", "right"):
            out[o].append(bool((e > 0) == (lick == "right")))
    return out


def one(path: str) -> dict[str, Any] | None:
    s = read_session(Path(path))
    if chen.task(s) != chen.STANDARD:
        return None
    rows, _ = reading.chen_rows(s)
    if s.trials["perturbed"][rows].astype(bool).any():
        raise RuntimeError(f"{s.sidecar.session_id}: a silenced trial among the undisturbed rows")
    out: dict[str, Any] = {"session": s.sidecar.session_id}
    if rows.size < 20:
        return out | {"failure": "too few trials"}
    built = {
        "instruction": reading.instrument(s, rows, dataset=chen.DATASET, span_s=SPAN_S),
        "plan": finkelstein.plan_instrument(s, rows, dataset=chen.DATASET, span_s=SPAN_S),
    }
    for name, inst in built.items():
        if isinstance(inst, str) or reading.noise(inst)["sigma"] is None:
            out[name] = None
        else:
            out[name] = _shares(inst, s)
    return out | {"failure": ""}


def pooled(sessions: list[dict[str, Any]], name: str, kind: str) -> dict[str, Any]:
    mine = [s[name][kind] for s in sessions if s.get(name) and s[name][kind]]
    hits = np.array([sum(v) for v in mine], dtype=float)
    counts = np.array([len(v) for v in mine], dtype=float)
    draws = np.random.default_rng(SEED).integers(0, len(mine), size=(RESAMPLES, len(mine)))
    shares = hits[draws].sum(axis=1) / counts[draws].sum(axis=1)
    lo, hi = np.percentile(shares, [2.5, 97.5])
    return {
        "sessions": len(mine),
        "trials": int(counts.sum()),
        "share": float(hits.sum() / counts.sum()),
        "interval": [float(lo), float(hi)],
    }


def _pct(v: float) -> str:
    return f"{100 * v:.1f}%"


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    paths = [str(p) for p in sorted((PROCESSED_ROOT / chen.DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = [r for r in pool.map(one, paths) if r is not None]
    sessions = [r for r in got if not r["failure"]]
    result = {
        name: {kind: pooled(sessions, name, kind) for kind in ("incorrect", "correct")}
        for name in COORDINATES
    }
    with gzip.open(
        OUT / "runs" / "exploratory_plan_coordinate.json.gz", "wt", encoding="utf-8"
    ) as fh:
        fh.write(json.dumps({"commit": commit, "pooled": result, "sessions": got}) + "\n")
    lines = [
        "# Exploratory: the plan on Chen's error trials, under both coordinates",
        "",
        "Exploratory, not registered, at Aarushi's request of 29 October (D-195), to tell a "
        "Finkelstein problem from a property of the instrument. Built by "
        f"`scripts/bio/chen_plan_coordinate_exploratory.py` at {commit[:7]}. On Chen's "
        "standard-task sessions' undisturbed trials, each coordinate is built and read on its own "
        "held-out trials: v2's, trained on the instructed side of half the correct trials, and "
        "the plan coordinate, trained on half the correct and incorrect trials labelled by the "
        "lick made. Each held-out trial's endpoint, its mean decoded position over the last 100 ms "
        "of the delay, is read against the side of the lick made. Only undisturbed trials are "
        "read, and nothing registered on Chen is touched.",
        "",
        "| coordinate | trials | sessions | count | endpoint on the side of the lick made | 95% "
        "interval over sessions |",
        "|---|---|---|---|---|---|",
        *[
            f"| {name} | {kind} | {v['sessions']} | {v['trials']} | {_pct(v['share'])} | "
            f"{_pct(v['interval'][0])} to {_pct(v['interval'][1])} |"
            for name, block in result.items()
            for kind, v in block.items()
        ],
        "",
        "On Finkelstein the same reads gave 57.2% of plain incorrect trials on the lick's side "
        "under the instruction coordinate and 57.3% under the plan coordinate "
        "(`reports/bio/finkelstein_fit/plain_errors.md`, `plan_coordinate.md`).",
        "",
    ]
    (OUT / "exploratory_plan_coordinate.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
