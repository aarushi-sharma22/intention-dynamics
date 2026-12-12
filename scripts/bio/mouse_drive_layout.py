"""How trialTypeMat is stored in each Chen session the score stage decoded (D-398 item 1), read
from each raw file's layout metadata alone, for the score report.

It runs after the score stage and is not among the files frozen at the protocol's tag. It reads
no value of any dataset: each session's raw file comes from its processed sidecar, the JSON beside
the processed file, and from the raw file it reads trialTypeMat's shape, type, storage layout,
chunk shape and filters, and the shapes of trialIds and trialTypeStr, which give the trial axis.
Under D-397 the reader asks the library for the declared trials' columns alone, and the library
may read raw bytes beside them into its own buffer: the chunk that holds a column, the sieve
buffer of a contiguous dataset, or the object header of a compact one. None of those bytes is
decoded.

    uv run python scripts/bio/mouse_drive_layout.py SCORE_RECORD PROCESSED_ROOT OUT_JSON
"""

from __future__ import annotations

import gzip
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import h5py

from intention.bio.data.format import Sidecar
from intention.bio.data.registry import RAW_ROOT

LAYOUTS = {
    h5py.h5d.COMPACT: "compact",
    h5py.h5d.CONTIGUOUS: "contiguous",
    h5py.h5d.CHUNKED: "chunked",
}


def decoded_sessions(rec: dict[str, Any]) -> list[str]:
    """The Chen sessions in the score record with at least one declared trial, the ones the
    score stage read from their raw files (the lock opens no file for an empty list)."""
    out = set()
    for s in rec["per_session"]:
        if s["dataset"] != "chen2021":
            continue
        counted = sum(
            sum(sum(by.values()) for by in cell.values()) for cell in s["silenced"].values()
        )
        if counted + sum(s.get("other", {}).values()) > 0:
            out.add(s["session"])
    return sorted(out)


def raw_path(processed: Path, session: str) -> str:
    """The raw session file the decode opens, from the processed sidecar alone."""
    text = (processed / "chen2021" / f"{session}.json").read_text(encoding="utf-8")
    return Sidecar.model_validate_json(text).source_files[0].path


def layout(path: Path) -> dict[str, Any]:
    """trialTypeMat's storage, from metadata alone: no value is read."""
    with h5py.File(path, "r") as f:
        obj = f["obj"]
        stored = obj["trialTypeMat"]
        n = math.prod(obj["trialIds"].shape)
        k = math.prod(obj["trialTypeStr"].shape)
        shape = tuple(stored.shape)
        axis = 0 if shape == (n, k) else 1 if shape == (k, n) else None
        chunks = stored.chunks
        return {
            "shape": list(shape),
            "dtype": str(stored.dtype),
            "layout": LAYOUTS.get(stored.id.get_create_plist().get_layout(), "other"),
            "chunks": list(chunks) if chunks else None,
            "trials_per_chunk": None if chunks is None or axis is None else int(chunks[axis]),
            "trials": int(n),
            "compression": stored.compression,
            "shuffle": bool(stored.shuffle),
        }


def summary(rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    per = [r["trials_per_chunk"] for r in rows.values() if r["trials_per_chunk"] is not None]
    return {
        "sessions": len(rows),
        "layout": dict(Counter(r["layout"] for r in rows.values())),
        "compression": dict(Counter(str(r["compression"]) for r in rows.values())),
        "trials_per_chunk": [min(per), max(per)] if per else None,
        "chunk_holds_every_trial": sum(
            r["trials_per_chunk"] is not None and r["trials_per_chunk"] >= r["trials"]
            for r in rows.values()
        ),
    }


def run(score_record: Path, processed: Path, raw_root: Path = RAW_ROOT) -> dict[str, Any]:
    with gzip.open(score_record, "rt", encoding="utf-8") as fh:
        rec = json.load(fh)
    rows = {s: layout(raw_root / raw_path(processed, s)) for s in decoded_sessions(rec)}
    return {"ruling": "D-398 item 1", "sessions": rows, "summary": summary(rows)}


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 1
    res = run(Path(argv[0]), Path(argv[1]))
    Path(argv[2]).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res["summary"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
