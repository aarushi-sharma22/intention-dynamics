"""The real fit half's kept memory and end-of-delay separation on 000363, the targets of the
rebuilt controls (D-209).

On the 23 sessions of the model-based set (D-205), from the fit half's undisturbed correct and
incorrect trials alone, the trials R was read on (``reading.map_rows``): the kept-memory share,
the share of them correct, and the separation of the two instructed sides at the delay's end, the
drift trials' decoded positions averaged over the last 100 ms, their means' difference over their
pooled standard deviation. The separation does not change under the decode's rescaling, so the toy
twins' separation is read the same way and compares directly. Medians over sessions are the
targets.

Writes reports/bio/map2024/memory_targets.md and its run file.

    uv run python scripts/bio/map2024_memory_targets.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np

from intention.bio.data import map2024
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import reading

OUT = REPO_ROOT / "reports" / "bio" / "map2024"
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "map2024_nuisance.json.gz"
SPAN_S = reading.MAP_SAMPLE_S + reading.MAP_DELAY_S
SENSITIVITY = ("SC013",)


def one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    rows, _ = reading.map_rows(s)
    inst = reading.instrument(s, rows, dataset=map2024.DATASET, span_s=SPAN_S)
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    correct = float(np.mean(s.trials["outcome"][rows] == "correct"))
    drift = inst.others
    end = inst.ml[np.ix_(drift, np.flatnonzero(inst.end))].mean(axis=1)
    side = inst.side[drift]
    r, lf = end[side == 1], end[side == -1]
    sd = float(np.sqrt((r.var(ddof=1) + lf.var(ddof=1)) / 2))
    return {
        "session": sid,
        "failure": "",
        "kept": correct,
        "separation": float((r.mean() - lf.mean()) / sd),
        "trials": int(rows.size),
        "drift": int(drift.size),
    }


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(NUISANCE, "rt", encoding="utf-8") as fh:
        rows = json.load(fh)["sessions"]
    sids = [r["session"] for r in rows if not r.get("failure") and r["subject"] not in SENSITIVITY]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, sids))
    ok = [g for g in got if not g["failure"]]
    targets = {
        "kept": float(np.median([g["kept"] for g in ok])),
        "separation": float(np.median([g["separation"] for g in ok])),
    }
    record = {"commit": commit, "targets": targets, "sessions": got}
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "memory_targets.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(record, fh)
    kept = [g["kept"] for g in ok]
    sep = [g["separation"] for g in ok]
    lines = [
        "# The real fit half's kept memory and end-of-delay separation, the controls' targets",
        "",
        f"Built by `scripts/bio/map2024_memory_targets.py` at {commit[:7]} (D-209), on the "
        f"{len(ok)} sessions of the model-based set, from the fit half's undisturbed correct and "
        "incorrect trials alone. The kept-memory share is the share correct, and the separation "
        "is the two instructed sides' difference in decoded position at the delay's end, the "
        "drift trials' mean over the last 100 ms, over their pooled standard deviation, which no "
        f"rescaling changes. Kept memory: median {targets['kept']:.3f}, {min(kept):.3f} to "
        f"{max(kept):.3f}. Separation: median {targets['separation']:.2f}, {min(sep):.2f} to "
        f"{max(sep):.2f}. The medians are the targets.",
        "",
    ]
    (OUT / "memory_targets.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[2:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
