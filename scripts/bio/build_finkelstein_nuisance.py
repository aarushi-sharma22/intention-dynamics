"""The nuisance table of the Finkelstein toy twins, one row per ALM session (D-173, #202).

For each ALM session, from its plain trials only, computed as the v2 nuisance table computes Chen's
(``intention.bio.fit.reading``): the median units recording a trial, the training trials, the
reading error R and sigma of the tuned decode's multi-lag line, and the undisturbed drift after
subtracting blur, k - k_blur. Beside them, the session's share of units in the left hemisphere
and its trials by type, which the twins' distractor trials follow. The trials read are those
``reading.finkelstein_rows`` keeps, each cut 2.85 s back from its go cue, the sample's start. No
blinded trial's outcome is read, and vS1 sessions are left out, since they are not the store.
Each session's median first-lick latency after the go cue comes from its responded plain trials'
first licks (D-174, ``finkelstein2021.first_lick_latencies``), the time the toy reads its side.

Writes reports/bio/finkelstein_nuisance.md and reports/bio/runs/finkelstein_nuisance.json.gz.

    caffeinate -i uv run python scripts/bio/build_finkelstein_nuisance.py
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import h5py
import numpy as np

from intention.bio.data import finkelstein2021
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, RAW_ROOT, REPO_ROOT, require_verified
from intention.bio.fit import reading

DATASET = "finkelstein2021"
OUT = REPO_ROOT / "reports" / "bio"
SPAN_S = reading.FINKELSTEIN_SAMPLE_S + reading.FINKELSTEIN_DELAY_S


def area_of(notes: str) -> str:
    match = re.search(r"Recorded area: ([^.]*)\.", notes)
    return match.group(1) if match else "unknown"


def one(path: str) -> dict[str, Any] | None:
    s = read_session(Path(path))
    area = area_of(s.sidecar.notes)
    if not area.startswith("ALM"):
        return None
    sid = s.sidecar.session_id
    rows, removed = reading.finkelstein_rows(s)
    t = s.trials
    types = Counter(str(x) for x in t["perturbation_label_raw"] if x != "")
    left = float(np.mean(s.units["hemisphere"] == "left"))
    base = {
        "dataset": DATASET,
        "session": sid,
        "area": area,
        "left_share": left,
        "types": dict(types),
        "removed": removed,
    }
    if rows.size < 20:
        return base | {"failure": "too few trials", "trials": int(rows.size)}
    correct = float(np.mean(t["outcome"][rows] == "correct"))
    relative = s.sidecar.source_files[0].path
    require_verified([relative])
    with h5py.File(RAW_ROOT / relative, "r") as f:
        latency = finkelstein2021.first_lick_latencies(f, finkelstein2021.read_trials(f))
    lick = latency[np.isfinite(latency)]
    base |= {
        "lick_latency_s": float(np.median(lick)) if lick.size else None,
        "lick_trials": int(lick.size),
    }
    return (
        base | {"correct": correct} | reading.reading_error(s, rows, dataset=DATASET, span_s=SPAN_S)
    )


def _fmt(v: Any) -> str:
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "none"
    return f"{v:.3g}" if isinstance(v, float) else str(v)


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    paths = [str(p) for p in sorted((PROCESSED_ROOT / DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = [r for r in pool.map(one, paths) if r is not None]
    usable = [r for r in rows if not r.get("failure")]
    k_net = np.array([r["k_net"] for r in usable])
    middle = [float(v) for v in np.percentile(k_net, [25, 75])]
    correct = 100.0 * float(np.mean([r["correct"] for r in usable]))
    record = {
        "commit": commit,
        "span_s": SPAN_S,
        "sessions": rows,
        "k_net_middle": middle,
        "correct_percent": correct,
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "finkelstein_nuisance.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1, default=float) + "\n")
    failed = [r for r in rows if r.get("failure")]
    lines = [
        "# The Finkelstein nuisance table, ALM sessions",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/build_finkelstein_nuisance.py` (D-173, "
        "#202). One row per ALM session, from its plain trials only, each cut "
        f"{SPAN_S:.2f} s back from its go cue, computed as the v2 nuisance table computes Chen's "
        "(`intention.bio.fit.reading`). vS1 sessions are left out, and no blinded trial's "
        "outcome is read. Decision 5's 40 units per trial applies, as the data card applies "
        "it (D-176). "
        "Each session's median first-lick latency after the go cue, on its responded plain "
        "trials, is the time the toy reads its side (D-174).",
        "",
        f"{len(rows)} ALM sessions, {len(usable)} with a sigma. "
        + (
            "Without one: " + ", ".join(f"{r['session']} ({r['failure']})" for r in failed) + "."
            if failed
            else "Every one has a sigma."
        )
        + f" The middle half of k - k_blur over those with a sigma is {middle[0]:.3f} to "
        f"{middle[1]:.3f} per second, the band the twins' pull is read against. Their plain "
        f"trials are {correct:.1f}% correct on average over sessions, beside the toy's kept "
        "memory.",
        "",
        "| session | area | units recording | trials | correct | training | R | sigma | "
        "k - k_blur | first lick (s) |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *[
            f"| {r['session']} | {r['area']} | {_fmt(r.get('units_recording'))} | "
            f"{r.get('trials', 0)} | {_fmt(r.get('correct'))} | {r.get('training', 'none')} | "
            f"{_fmt(r.get('R'))} | "
            f"{_fmt(r.get('sigma'))} | {_fmt(r.get('k_net'))} | "
            f"{_fmt(r.get('lick_latency_s'))} |"
            for r in rows
        ],
        "",
    ]
    (OUT / "finkelstein_nuisance.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(rows)} ALM sessions, {len(usable)} with a sigma, k_net middle {middle}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
