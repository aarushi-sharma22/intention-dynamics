"""Fetch Chen et al. 2021, CRCNS alm-7, from Zenodo record 6713616 (D-74, #128).

The record holds 31 files, 74.1 GB, under CC BY 4.0 (docs/bio/scouting_chen2021.md). Aarushi
approved the download on 22 October 2026, to start once the Inagaki fit is past its stage 2.
The script runs three steps.

1. It reads the record's file list from the Zenodo API.
2. It downloads each file into data/raw/chen2021/, smallest first, resuming a partial download.
3. It checks each file's size and MD5 against the API's listing.

A file whose size and MD5 already match is not fetched again. Nothing is extracted, and the
manifest and registry entries wait until the files are opened, which the scouting note's
expectations govern. Everything stays under data/, which git ignores.

    caffeinate -i uv run python scripts/bio/download_chen2021.py
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

from intention.bio.data.fetch import FetchError, download
from intention.bio.data.registry import RAW_ROOT

DATASET = "chen2021"
RECORD = "https://zenodo.org/api/records/6713616"
ATTEMPTS = 5


def record() -> dict[str, Any]:
    with urllib.request.urlopen(RECORD, timeout=60) as resp:
        data: dict[str, Any] = json.load(resp)
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--list", action="store_true", help="print the file list and stop")
    args = ap.parse_args(argv)

    files = sorted(record()["files"], key=lambda f: int(f["size"]))
    total = sum(int(f["size"]) for f in files)
    print(f"{len(files)} files, {total:,} B", flush=True)
    if args.list:
        for f in files:
            print(f"  {f['key']}: {int(f['size']):,} B, {f['checksum']}")
        return 0
    folder = args.raw_root / DATASET
    done = 0
    started = time.time()
    for f in files:
        name, size = str(f["key"]), int(f["size"])
        algorithm, md5 = str(f["checksum"]).split(":", 1)
        if algorithm != "md5":
            raise FetchError(f"{name}: Zenodo lists a {algorithm} checksum, not MD5")
        for attempt in range(1, ATTEMPTS + 1):
            try:
                download(str(f["links"]["self"]), folder / name, size=size, md5=md5, progress=False)
                break
            except (OSError, FetchError) as err:
                print(f"{name}: attempt {attempt} failed, {err}", flush=True)
                if attempt == ATTEMPTS:
                    raise
                time.sleep(30 * attempt)
        done += size
        hours = (time.time() - started) / 3600
        print(f"{name}: {size:,} B, MD5 matches Zenodo. {done / total:.1%} after {hours:.2f} h",
              flush=True)  # fmt: skip
    print("every file's size and MD5 match Zenodo's listing", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
