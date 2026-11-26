"""The MAP's nuisance table, R and sigma per session, so the v3 twins have their numbers (D-203).

For each processed session of DANDI 000363 (`scripts/bio/process_map2024.py`), from the fit half's
undisturbed trials only, computed as the v2 nuisance table computes Chen's
(``intention.bio.fit.reading``): the median units recording a trial, the training trials, the
reading error R and sigma of the tuned decode's multi-lag line, and the undisturbed drift after
subtracting blur, k - k_blur. The trials read are those ``reading.map_rows`` keeps, each cut from
its sample's start, ``reading.MAP_SAMPLE_S`` back from the delay, to its go cue. The score half's
outcomes are locked at load and every silenced trial is left out, so no locked outcome is read.

The sessions are those of a spike estimate with ALM units, the early-light estimate by default, or
the estimate named by ``--estimate``. Writes reports/bio/map2024_nuisance.md and
reports/bio/runs/map2024_nuisance.json.gz, or under the name given by ``--name``.

    caffeinate -i uv run python scripts/bio/build_map2024_nuisance.py [--estimate NAME]
        [--name NAME]
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data import map2024
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import reading

OUT = REPO_ROOT / "reports" / "bio"
SPAN_S = reading.MAP_SAMPLE_S + reading.MAP_DELAY_S


def one(path: str) -> dict[str, Any]:
    s = read_session(Path(path))
    sid = s.sidecar.session_id
    rows, removed = reading.map_rows(s)
    kind = re.search(r"Light protocol: (\w+)\.", s.sidecar.notes)
    base = {
        "session": sid,
        "subject": s.sidecar.subject_id,
        "protocol": kind.group(1) if kind else "unknown",
        "alm_units": len(s.units),
        "left_share": float(np.mean(s.units["hemisphere"] == "left")) if len(s.units) else None,
        "removed": removed,
    }
    if rows.size < 20:
        return base | {"failure": "too few trials", "trials": int(rows.size)}
    t = s.trials
    correct = float(np.mean(t["outcome"][rows] == "correct"))
    sample = float(np.median(t["t_delay_start"][rows] - t["t_sample_start"][rows]))
    return (
        base
        | {"correct": correct, "sample_s": sample}
        | reading.reading_error(s, rows, dataset=map2024.DATASET, span_s=SPAN_S)
    )


def _fmt(v: Any) -> str:
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "none"
    return f"{v:.3g}" if isinstance(v, float) else str(v)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--estimate", default="spike_estimate", help="the estimate's file name")
    ap.add_argument("--name", default="map2024_nuisance", help="the record's and note's file name")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if not np.isfinite(SPAN_S):
        print("reading.MAP_SAMPLE_S is not set, so the span is not defined")
        return 1
    with gzip.open(OUT / "map2024" / f"{args.estimate}.json.gz", "rt", encoding="utf-8") as fh:
        chosen = {r["session"] for r in json.load(fh)["files"] if "alm_units" in r}
    paths = [
        str(p) for p in sorted((PROCESSED_ROOT / map2024.DATASET).glob("*.npz")) if p.stem in chosen
    ]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(one, paths))
    usable = [r for r in rows if not r.get("failure")]
    record = {"commit": commit, "span_s": SPAN_S, "sessions": rows}
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / f"{args.name}.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1, default=float) + "\n")

    def median(key: str) -> str:
        vals = [r[key] for r in usable if r.get(key) is not None]
        return _fmt(float(np.median(vals))) if vals else "none"

    lines = [
        "# The MAP nuisance table, DANDI 000363",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/build_map2024_nuisance.py` (D-203). One row "
        "per processed session, from the fit half's undisturbed correct and incorrect trials only, "
        f"each cut {SPAN_S:.2f} s back from its go cue, computed as the v2 nuisance table computes "
        "Chen's (`intention.bio.fit.reading`). The units are ALM by D-203, motor cortex on the ALM "
        "probes. The score half's outcomes are locked at load, and no silenced trial is read. "
        f"{len(usable)} of {len(rows)} sessions give a sigma. Across them the medians are: units "
        f"recording a trial {median('units_recording')}, R {median('R')}, sigma "
        f"{median('sigma')}, k - k_blur {median('k_net')}, correct share {median('correct')}.",
        "",
        "| session | mouse | protocol | ALM units | left share | trials | units recording | "
        "sample (s) | R | "
        "sigma | k - k_blur | correct | failure |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
        *[
            f"| {r['session']} | {r['subject']} | {r['protocol']} | {r['alm_units']} | "
            f"{_fmt(r['left_share'])} | {r.get('trials', '')} | {_fmt(r.get('units_recording'))} "
            f"| {_fmt(r.get('sample_s'))} "
            f"| {_fmt(r.get('R'))} | {_fmt(r.get('sigma'))} | {_fmt(r.get('k_net'))} | "
            f"{_fmt(r.get('correct'))} | {r.get('failure', '')} |"
            for r in rows
        ],
        "",
    ]
    (OUT / f"{args.name}.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[2:3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
