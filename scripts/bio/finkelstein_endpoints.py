"""D-192: where the fit half's distractor trials end, before the tag, and S5's one-session check.

On the fit half, positions only: for every ALM session with a sigma, each distractor trial of the
lock's fit half that the fit reads (``finkelstein.half_rows``) is decoded with the session's
instrument, and its endpoint is its mean decoded position over the last 100 ms of the delay, in
the rescaled coordinate where the training trials end at -1 and +1. Per onset and instructed side
the endpoints' distribution and their share beyond zero, toward the lick-right well, pooled and
per session, with the plain drift trials' endpoints beside them. No outcome is read there.

On S5 alone, the same endpoints against the stored outcomes the scout read (D-172), through
``finkelstein2021.scouted_outcomes``, which refuses every other session: for its lick-left
trials with a response and no early lick, by onset, the share whose endpoint is beyond zero
against the share that ended in a right lick, and the share of trials whose endpoint's side
agrees with their lick. S5's result is a one-session instrument check, never a result about mice.

Writes reports/bio/finkelstein_fit/endpoints.md and runs/endpoints.json.gz.

    caffeinate -i uv run python scripts/bio/finkelstein_endpoints.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data import finkelstein2021, lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import finkelstein, reading

OUT = REPO_ROOT / "reports" / "bio" / "finkelstein_fit"
S5 = "sub-353936_ses-20170617"
QUANTILES = (10, 25, 50, 75, 90)
ONSET = {0: "none", 1: "early", 2: "early", 3: "late", 4: "late"}


def one(path: str) -> dict[str, Any] | None:
    """One ALM session's endpoints: its fit half's distractor trials and its plain drift trials,
    each with its onset and instructed side, decoded positions only."""
    s = read_session(Path(path))
    if not lock.in_alm(s):
        return None
    sid = s.sidecar.session_id
    rows, _ = reading.finkelstein_rows(s)
    if rows.size < 20:
        return None
    inst = reading.instrument(s, rows, dataset=finkelstein.DATASET, span_s=finkelstein.SPAN_S)
    if isinstance(inst, str) or reading.noise(inst)["sigma"] is None:
        return None
    t = s.trials
    fit_rows, codes, _ = finkelstein.half_rows(s, lock.listed(finkelstein.DATASET, sid), "fit")
    z, _ = inst.decode(s, fit_rows)
    ends = z[:, inst.end].mean(axis=1)
    plain = inst.ml[np.ix_(inst.others, np.flatnonzero(inst.end))].mean(axis=1)
    return {
        "session": sid,
        "trial_ids": t["trial_id"][fit_rows].astype(int).tolist()
        + t["trial_id"][rows[inst.others]].astype(int).tolist(),
        "onset": [ONSET[int(c)] for c in codes] + ["none"] * int(inst.others.size),
        "side": t["lick_side_instructed"][fit_rows].astype(str).tolist()
        + t["lick_side_instructed"][rows[inst.others]].astype(str).tolist(),
        "end": ends.tolist() + plain.tolist(),
        "source": s.sidecar.source_files[0].path,
        "plain_outcomes": {
            int(t["trial_id"][r]): (str(t["outcome"][r]), str(t["lick_side_actual"][r]))
            for r in rows[inst.others]
        }
        if sid == S5
        else {},
    }


def summary(ends: list[float]) -> dict[str, Any]:
    x = np.asarray(ends, dtype=float)
    return {
        "trials": int(x.size),
        "quantiles": [float(v) for v in np.percentile(x, QUANTILES)] if x.size else None,
        "mean": float(x.mean()) if x.size else None,
        "beyond_zero": float(np.mean(x > 0)) if x.size else None,
    }


def table(sessions: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out = {}
    for onset in ("none", "early", "late"):
        for side in ("left", "right"):
            ends = [
                e
                for s in sessions
                for e, o, d in zip(s["end"], s["onset"], s["side"], strict=True)
                if o == onset and d == side
            ]
            out[f"{onset} {side}"] = summary(ends)
    return out


def s5_check(s5: dict[str, Any]) -> dict[str, Any]:
    """S5's lick-left trials with a response and no early lick, by onset: the share whose
    endpoint is beyond zero against the share that ended in a right lick, and the agreement."""
    listed = [t for t, o in zip(s5["trial_ids"], s5["onset"], strict=True) if o != "none"]
    outcomes = finkelstein2021.scouted_outcomes(S5, s5["source"], listed)
    outcomes |= {int(k): tuple(v) for k, v in s5["plain_outcomes"].items()}
    out: dict[str, Any] = {}
    for onset in ("early", "late", "none"):
        rows = [
            (e, outcomes[t])
            for t, e, o, d in zip(s5["trial_ids"], s5["end"], s5["onset"], s5["side"], strict=True)
            if o == onset and d == "left" and outcomes[t][0] in ("correct", "incorrect")
        ]
        if not rows:
            continue
        beyond = np.array([e > 0 for e, _ in rows])
        right = np.array([actual == "right" for _, (_, actual) in rows])
        out[onset] = {
            "trials": len(rows),
            "beyond_zero": float(beyond.mean()),
            "right_licks": float(right.mean()),
            "agreement": float(np.mean(beyond == right)),
            "right_beyond": float(beyond[right].mean()) if right.any() else None,
            "left_beyond": float(beyond[~right].mean()) if (~right).any() else None,
        }
    return out


def _pct(v: float | None) -> str:
    return "none" if v is None else f"{100 * v:.1f}%"


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if lock.sha256(lock.FINKELSTEIN_LIST_FILE) != lock.recorded_finkelstein_sha256():
        print("the Finkelstein list does not match D-188")
        return 1
    paths = [str(p) for p in sorted((PROCESSED_ROOT / finkelstein.DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        sessions = [s for s in pool.map(one, paths) if s is not None]
    pooled = table(sessions)
    per_session = {s["session"]: table([s]) for s in sessions}
    s5 = s5_check(next(s for s in sessions if s["session"] == S5))
    record = {
        "commit": commit,
        "sessions": len(sessions),
        "pooled": pooled,
        "per_session": per_session,
        "s5": s5,
        "ends": {
            s["session"]: {k: s[k] for k in ("trial_ids", "onset", "side", "end")} for s in sessions
        },
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "endpoints.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1, default=float) + "\n")
    q = ", ".join(f"{v}th" for v in QUANTILES)
    lines = [
        "# Where the fit half's distractor trials end, and S5's one-session check (D-192)",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/finkelstein_endpoints.py` under D-192, "
        "before the tag. On the fit half, positions only: each distractor trial the fit reads, "
        "in the "
        f"{len(sessions)} ALM sessions with a sigma, decoded with its session's instrument, its "
        "endpoint its mean decoded position over the last 100 ms of the delay, in the rescaled "
        "coordinate where the training trials end at -1 on lick left and +1 on lick right. The "
        "plain drift trials' endpoints stand beside them. Beyond zero is toward the lick-right "
        "well. No outcome is read in this part.",
        "",
        f"| onset | instructed side | trials | {q} percentiles | mean | beyond zero |",
        "|---|---|---|---|---|---|",
        *[
            f"| {k.split()[0]} | {k.split()[1]} | {v['trials']} | "
            + (", ".join(f"{x:.2f}" for x in v["quantiles"]) if v["quantiles"] else "none")
            + f" | {v['mean']:.2f} | {_pct(v['beyond_zero'])} |"
            for k, v in pooled.items()
            if v["trials"]
        ],
        "",
        "## S5, a one-session instrument check",
        "",
        "S5's lick-left trials with a response and no early lick, their endpoints read as above, "
        "set against the licks stored in the raw file, which the scout read before the data "
        "card (D-172, the scouting note's table of S5), through a reader that refuses every "
        "other session. This checks the instrument on one session. It is never a result about "
        "mice.",
        "",
        "| onset | trials | endpoint beyond zero | right licks | the endpoint's side agrees with "
        "the lick | beyond zero among right licks | beyond zero among left licks |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {k} | {v['trials']} | {_pct(v['beyond_zero'])} | {_pct(v['right_licks'])} | "
            f"{_pct(v['agreement'])} | {_pct(v['right_beyond'])} | {_pct(v['left_beyond'])} |"
            for k, v in s5.items()
        ],
        "",
        "## By session",
        "",
        "| session | onset | instructed side | trials | median | beyond zero |",
        "|---|---|---|---|---|---|",
        *[
            f"| {sid} | {k.split()[0]} | {k.split()[1]} | {v['trials']} | "
            f"{v['quantiles'][2]:.2f} | {_pct(v['beyond_zero'])} |"
            for sid, rows in per_session.items()
            for k, v in rows.items()
            if v["trials"]
        ],
        "",
    ]
    (OUT / "endpoints.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:24]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
