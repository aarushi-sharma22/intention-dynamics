"""The disk and transfer estimate for reading the MAP's ALM spikes, before any spike is read
(D-203).

Every file of DANDI 000363 is streamed for its light protocol, from the light events and go cues.
For the sessions of the chosen protocols, the early-light ones by default, the units table's
classification, atlas labels and probe targets name the ALM units (``map2024.alm_units``), and the
spike index gives each unit's spike count, so the bytes a spike pass would transfer and store
follow without reading a spike. The record goes to reports/bio/map2024/spike_estimate.json.gz and
the note to reports/bio/map2024/spike_estimate.md, or under another name given by ``--name``, so
that one protocol's estimate does not overwrite another's.

    uv run python scripts/bio/map2024_spike_estimate.py [--protocols early late] [--name NAME]
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial

from intention.bio.data import map2024
from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "map2024"
#: Bytes a processed spike holds: its unit index, trial id and time, 8 each, before compression.
STORED_PER_SPIKE = 24


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--protocols", nargs="+", default=["early"], help="protocols to estimate")
    ap.add_argument("--jobs", type=int, default=3, help="files streamed at once")
    ap.add_argument("--name", default="spike_estimate", help="the record's and note's file name")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    assets = map2024.assets()
    one = partial(map2024.spike_estimate, protocols=tuple(args.protocols))
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(one, assets))
    chosen = [r for r in rows if "alm_units" in r]
    by_protocol: dict[str, int] = {}
    for r in rows:
        by_protocol[r["protocol"]] = by_protocol.get(r["protocol"], 0) + 1
    meta = sum(r["metadata_bytes"] for r in rows)
    alm_read = sum(r["alm_read_bytes"] for r in chosen)
    probe_read = sum(r["probe_read_bytes"] for r in chosen)
    alm_spikes = sum(r["alm_spikes"] for r in chosen)
    probe_spikes = sum(r["probe_spikes"] for r in chosen)
    units = sorted(r["alm_units"] for r in chosen)
    summary = {
        "commit": commit,
        "version": map2024.VERSION,
        "protocols": args.protocols,
        "files": len(rows),
        "by_protocol": by_protocol,
        "sessions": len(chosen),
        "estimate_pass_bytes": meta,
        "alm_units_median": units[len(units) // 2] if units else None,
        "alm_units_range": [units[0], units[-1]] if units else None,
        "alm_spikes": alm_spikes,
        "alm_read_bytes": alm_read,
        "alm_store_bytes_at_most": alm_spikes * STORED_PER_SPIKE,
        "probe_spikes": probe_spikes,
        "probe_read_bytes": probe_read,
        "probe_store_bytes_at_most": probe_spikes * STORED_PER_SPIKE,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"{args.name}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"summary": summary, "files": rows}, fh)
    gb = 1e9
    lines = [
        "# The MAP's spike pass: the disk and transfer estimate",
        "",
        f"Built by `scripts/bio/map2024_spike_estimate.py` at {commit[:7]} before any spike was "
        f"read (D-203), on DANDI 000363 version {map2024.VERSION}. Every file was streamed for "
        "its light protocol from the light events and go cues, and the units table and spike "
        f"index of the {', '.join(args.protocols)}-light sessions for their ALM units, the good "
        "units labelled secondary motor area on the probes that target ALM. Spike times are stored "
        "contiguous and uncompressed, 8 bytes each, so a unit's read is its spikes' bytes rounded "
        "out to the reader's 64 KiB blocks, and a processed spike holds 24 bytes before "
        "compression, so storage is at most that, less the spikes outside every trial.",
        "",
        "| files by protocol | "
        + ", ".join(f"{k} {v}" for k, v in sorted(by_protocol.items()))
        + " |",
        "|---|---|",
        f"| this estimate's own transfer | {meta / gb:.3f} GB |",
        f"| sessions estimated | {len(chosen)} |",
        f"| ALM units a session, median and range | {summary['alm_units_median']}, "
        f"{summary['alm_units_range'][0] if units else ''} to "
        f"{summary['alm_units_range'][1] if units else ''} |",
        f"| ALM spikes | {alm_spikes:,} |",
        f"| ALM pass, transfer | {alm_read / gb:.3f} GB |",
        f"| ALM pass, disk at most | {alm_spikes * STORED_PER_SPIKE / gb:.3f} GB |",
        f"| every good unit on the ALM probes, the section 10 sensitivity, transfer | "
        f"{probe_read / gb:.3f} GB |",
        f"| the same, disk at most | {probe_spikes * STORED_PER_SPIKE / gb:.3f} GB |",
        "",
    ]
    (OUT / f"{args.name}.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
