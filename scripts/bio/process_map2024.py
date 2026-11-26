"""Stream the MAP's sessions and write them in the common format, blinded at load (D-203, D-204).

The sessions are those of a spike estimate, `reports/bio/map2024/spike_estimate.json.gz` and so
the early-light sessions by default, or the estimate named by ``--estimate``, each through
``map2024.load_session``: its trials table, epochs, light and ALM units' spikes, an outcome read at
the fit half's undisturbed rows alone. The pass's limit is set by the estimate (D-203): the
estimate's ALM read and metadata for the chosen sessions, times 1.25, and the pass stops before a
session that would start past it. Each session's transfer goes to
reports/bio/map2024/process.json.gz, or under the name given by ``--record``. The processed files
go to data/processed/map2024/, outside git.

    caffeinate -i uv run python scripts/bio/process_map2024.py [--sessions ID ...]
        [--estimate NAME] [--record NAME]
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

from intention.bio.data import map2024
from intention.bio.data.format import git_commit, write_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "map2024"
MARGIN = 1.25


def one(asset: map2024.Asset) -> dict[str, Any]:
    transfer: dict[str, int] = {}
    session = map2024.load_session(asset, transfer)
    write_session(session, PROCESSED_ROOT / map2024.DATASET)
    return {
        "session": asset.session_id,
        "units": len(session.units["unit_id"]),
        "trials": len(session.trials),
        "spikes": int(session.spike_time_s.size),
        **transfer,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sessions", nargs="*", default=None, help="session ids, else the estimate's")
    ap.add_argument("--jobs", type=int, default=3, help="sessions streamed at once")
    ap.add_argument("--estimate", default="spike_estimate", help="the estimate's file name")
    ap.add_argument("--record", default="process", help="the transfer record's file name")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(OUT / f"{args.estimate}.json.gz", "rt", encoding="utf-8") as fh:
        rows = [r for r in json.load(fh)["files"] if "alm_units" in r]
    chosen = {r["session"]: r for r in rows}
    if args.sessions:
        chosen = {s: chosen[s] for s in args.sessions}
    limit = MARGIN * sum(r["alm_read_bytes"] + r["metadata_bytes"] for r in chosen.values())
    assets = [a for a in map2024.assets() if a.session_id in chosen]
    first = [a for a in assets if a.session_id in map2024.FIT_ONLY]
    assets = first + [a for a in assets if a.session_id not in map2024.FIT_ONLY]
    print(f"{len(assets)} sessions, limit {limit:,.0f} B", flush=True)
    done: list[dict[str, Any]] = []
    total = 0
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for k in range(0, len(assets), args.jobs):
            if total > limit:
                print(f"stopped at {total:,} B, past the limit, before {assets[k].session_id}")
                break
            for got in pool.map(one, assets[k : k + args.jobs]):
                done.append(got)
                total += got["bytes"]
                print(f"{got['session']}: {got['units']} units, {got['bytes']:,} B", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    record = {"commit": commit, "limit_bytes": limit, "bytes": total, "sessions": done}
    with gzip.open(OUT / f"{args.record}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(record, fh)
    print(f"{len(done)} sessions written, {total:,} B against a limit of {limit:,.0f} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
