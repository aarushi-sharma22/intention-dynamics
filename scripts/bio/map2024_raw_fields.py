"""The MAP's raw-field record for its data card, streamed once from the processed sessions'
files (D-203).

Every dataset of the 46 early-light session files, outside the NWB schema copies, with its type,
shape, description, an example and the distinct values of scalars and text columns
(``map2024.raw_fields``). The outcome and early-lick columns are read at the fit half's undisturbed
rows alone and no lick time is read (M2). A probe of two files read 4,830,505 B, so the pass's
limit is 1.25 times that rate for the files chosen, checked file by file. The record goes to
reports/data_cards/runs/map2024_raw_fields.json.gz, which the card builder reads.

    caffeinate -i uv run python scripts/bio/map2024_raw_fields.py
"""

from __future__ import annotations

import dataclasses
import gzip
import json
import sys

from intention.bio.data import map2024
from intention.bio.data.format import git_commit
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT

OUT = REPO_ROOT / "reports" / "data_cards" / "runs" / "map2024_raw_fields.json.gz"
PROBE_BYTES_PER_FILE = 4_830_505 / 2
MARGIN = 1.25


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    done = {p.stem for p in (PROCESSED_ROOT / map2024.DATASET).glob("*.npz")}
    chosen = [a for a in map2024.assets() if a.session_id in done]
    limit = MARGIN * PROBE_BYTES_PER_FILE * len(chosen)
    total = {"requests": 0, "bytes": 0}
    fields: dict[str, map2024.RawField] = {}
    counts: dict[str, int] = {}
    for asset in chosen:
        if total["bytes"] > limit:
            print(f"stopped at {total['bytes']:,} B, past the limit, before {asset.session_id}")
            return 1
        got: dict[str, int] = {}
        for f in map2024.raw_fields([asset], got):
            counts[f.path] = counts.get(f.path, 0) + 1
            fields.setdefault(f.path, f)
            if f.values and fields[f.path].values != f.values:
                seen = set(fields[f.path].values.split(", ")) | set(f.values.split(", "))
                merged = (
                    ", ".join(sorted(seen)) if len(seen) <= 6 else "more than 6 distinct values"
                )
                fields[f.path] = dataclasses.replace(fields[f.path], values=merged)
        total = {k: total[k] + got[k] for k in total}
    record = {
        "commit": commit,
        "version": map2024.VERSION,
        "files": [a.path for a in chosen],
        "transfer": total,
        "limit_bytes": limit,
        "fields": [
            dataclasses.asdict(dataclasses.replace(f, files=counts[f.path]))
            for f in sorted(fields.values(), key=lambda f: f.path)
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    print(f"{len(chosen)} files, {len(fields)} fields, {total['bytes']:,} B of {limit:,.0f} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
