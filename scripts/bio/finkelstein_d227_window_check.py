"""The window check of D-227's impact numbers, from its committed run file alone (D-229).

D-227's impact, the authors' measure, is read from each distractor's onset for 0.8 s, so the early
distractor's ends 0.8 s before the go cue and the late one's at the go cue, in units of the correct
lick-right trajectory's largest value before the go cue, against control correct lick-left trials.
Its positions are shares of the separation between plain lick-left and lick-right trials of both
outcomes. This reads both onsets' lick-left distractor trials on matched windows, in left ALM as
the authors' Figure 2 shows: the authors' impact at 0.8 s after each onset and at the go cue, and
the same difference as a share of the separation between control correct lick-right and lick-left
trials at the same time, pooled as the sum over sessions of the differences over the sum of the
separations, with 95% intervals over 1,000 resamples of sessions.

Writes reports/bio/finkelstein_d227_window_check.md.

    uv run python scripts/bio/finkelstein_d227_window_check.py
"""

from __future__ import annotations

import gzip
import json
import sys
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT

RUN = REPO_ROOT / "reports" / "bio" / "runs" / "finkelstein_reproduction_d227.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "finkelstein_d227_window_check.md"
ONSETS = {"early": -1.6, "late": -0.8}
RESAMPLES, SEED = 1000, 20261030


def main() -> int:
    commit = git_commit(REPO_ROOT)
    with gzip.open(RUN, "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    ends = np.array(run["ends"])
    left = [g for g in run["sessions"] if g.get("failure") == "" and g["hemisphere"] == "left"]
    rng = np.random.default_rng(SEED)
    rows: list[dict[str, Any]] = []
    for onset, at in ONSETS.items():
        for label, t in (("0.8 s after onset", at + 0.8), ("the go cue", 0.0)):
            j = int(np.argmin(np.abs(ends - t)))
            diff, sep = [], []
            for g in left:
                have = [f"{onset}|{q}|left" for q in ("Full", "Mini")
                        if g["n"].get(f"{onset}|{q}|left", 0) >= 5]  # fmt: skip
                if not have:
                    continue
                m = float(np.mean([g["traj"][x][j] for x in have]))
                diff.append(m - g["traj"]["control|left"][j])
                sep.append(g["traj"]["control|right"][j] - g["traj"]["control|left"][j])
            d, s = np.array(diff), np.array(sep)
            draws = rng.integers(0, d.size, size=(RESAMPLES, d.size))
            rows.append({
                "onset": onset, "window": label, "seconds_after_onset": round(-at + t, 1),
                "sessions": int(d.size), "impact": float(d.mean()),
                "impact_ci": np.percentile(d[draws].mean(axis=1), [2.5, 97.5]).tolist(),
                "share": float(d.sum() / s.sum()),
                "share_ci": np.percentile(d[draws].sum(axis=1) / s[draws].sum(axis=1),
                                          [2.5, 97.5]).tolist(),
                "separation": float(s.mean()),
            })  # fmt: skip
    lines = [
        "# D-227's impact numbers on matched windows",
        "",
        f"Built by `scripts/bio/finkelstein_d227_window_check.py` at {commit[:7]} from D-227's "
        "committed run file alone, left ALM, Full and Mini pooled, lick-left distractor trials "
        "less control correct lick-left trials. The impact is in the authors' units, the correct "
        "lick-right trajectory's largest value before the go cue, and the share divides the same "
        "difference by the separation of control correct lick-right and lick-left trials at the "
        "same time. Each window is the causal 0.5 s boxcar ending at the time named.",
        "",
        "| onset | window | seconds after onset | sessions | impact, the authors' units | "
        "separation | share of the separation |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {r['onset']} | {r['window']} | {r['seconds_after_onset']:.1f} | {r['sessions']} | "
            f"{r['impact']:+.2f} ({r['impact_ci'][0]:+.2f} to {r['impact_ci'][1]:+.2f}) | "
            f"{r['separation']:.2f} | {r['share']:+.2f} ({r['share_ci'][0]:+.2f} to "
            f"{r['share_ci'][1]:+.2f}) |"
            for r in rows
        ],
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
