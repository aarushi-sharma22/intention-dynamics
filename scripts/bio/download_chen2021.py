"""Fetch Chen et al. 2021, CRCNS alm-7, from Zenodo record 6713616 (D-74, #128).

The record holds 31 files, 74.1 GB, under CC BY 4.0 (docs/bio/scouting_chen2021.md). Aarushi
approved the download on 22 October 2026, to start once the Inagaki fit is past its stage 2.
The script runs three steps.

1. It reads the record's file list from the Zenodo API.
2. It downloads each file into data/raw/chen2021/, smallest first, through a .part file that it
   resumes after a dropped connection or a stream that ends early, giving up after five tries
   in a row that add nothing.
3. It checks each file's size and MD5 against the API's listing, and deletes a file only when it
   is whole and its MD5 is wrong.

A file whose size and MD5 already match is not fetched again. Everything stays under data/,
which git ignores.

With --register, once every file matches, the script also follows the Inagaki download's last
steps (#136): it extracts each zip next to itself, leaving out macOS folder metadata, records
the SHA-256 and size of every file, the zips and their contents, in data/manifest.json, and
writes the dataset's entry in data/registry.yaml.

    caffeinate -i uv run python scripts/bio/download_chen2021.py
    caffeinate -i uv run python scripts/bio/download_chen2021.py --register
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from intention.bio.data.fetch import CHUNK, FetchError, extract_zip, git_user, matches, md5_file
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REGISTRY_PATH,
    REPO_ROOT,
    DatasetEntry,
    load_manifest,
    load_registry,
    record_files,
    save_manifest,
    save_registry,
)

DATASET = "chen2021"
RECORD = "https://zenodo.org/api/records/6713616"
ATTEMPTS = 5


def record() -> dict[str, Any]:
    with urllib.request.urlopen(RECORD, timeout=60) as resp:
        data: dict[str, Any] = json.load(resp)
    return data


def fetch(url: str, dest: Path, *, size: int, md5: str) -> None:
    """Download ``url`` to ``dest`` through a .part file, resuming from its end after a dropped
    connection or a stream that ends early, then check the MD5. ``fetch.download`` treats a short
    file as wrong and starts again, which on a connection that drops every few gigabytes never
    finishes a large file."""
    if matches(dest, size, md5):
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    idle = 0
    while (start := part.stat().st_size if part.exists() else 0) < size:
        headers = {"Range": f"bytes={start}-"} if start else {}
        try:
            request = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(request, timeout=120) as resp:
                resumed = bool(start) and resp.status == 206
                with part.open("ab" if resumed else "wb") as fh:
                    while block := resp.read(CHUNK):
                        fh.write(block)
        except OSError as err:
            print(f"{dest.name}: {err}, resuming", flush=True)
        if part.stat().st_size > start:
            idle = 0
            continue
        idle += 1
        if idle >= ATTEMPTS:
            raise FetchError(f"{dest.name}: {ATTEMPTS} tries in a row added nothing")
        time.sleep(30 * idle)
    if part.stat().st_size != size or md5_file(part) != md5:
        part.unlink()
        raise FetchError(f"{dest.name}: size or MD5 differs from the repository's listing")
    part.replace(dest)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--list", action="store_true", help="print the file list and stop")
    ap.add_argument("--register", action="store_true", help="extract, then write the manifest")
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    args = ap.parse_args(argv)

    meta = record()
    files = sorted(meta["files"], key=lambda f: int(f["size"]))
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
        fetch(str(f["links"]["self"]), folder / name, size=size, md5=md5)
        done += size
        hours = (time.time() - started) / 3600
        print(f"{name}: {size:,} B, MD5 matches Zenodo. {done / total:.1%} after {hours:.2f} h",
              flush=True)  # fmt: skip
    print("every file's size and MD5 match Zenodo's listing", flush=True)
    if args.register:
        register(meta, folder, args)
    return 0


def register(meta: dict[str, Any], folder: Path, args: argparse.Namespace) -> None:
    """Extract the zips, record every file in the manifest and write the registry entry."""
    paths: list[str] = []
    skipped = 0
    for f in sorted(meta["files"], key=lambda f: str(f["key"])):
        name = str(f["key"])
        paths.append(f"{DATASET}/{name}")
        if name.endswith(".zip"):
            kept, left_out = extract_zip(folder / name, folder)
            skipped += len(left_out)
            paths += [f"{DATASET}/{member}" for member in kept]
            print(f"{name}: extracted {len(kept)} files", flush=True)
    manifest = record_files(load_manifest(args.manifest), args.raw_root, paths)
    save_manifest(manifest, args.manifest)
    mine = manifest.dataset_files(DATASET)
    m = meta["metadata"]
    registry = load_registry(args.registry)
    registry.datasets[DATASET] = DatasetEntry(
        name=m["title"],
        citation=(
            "Chen G, Kang B, Lindsey J, Druckmann S, Li N (2021). Modularity and robustness of "
            "frontal cortex networks. Cell 184(14):3717-3730. Dataset: "
            + ", ".join(c["name"] for c in m["creators"])
            + f", Zenodo, {m.get('publication_date', '')}."
        ),
        doi=str(meta["doi"]),
        repository_url=str(meta["links"]["self_html"]),
        licence="CC BY 4.0",
        licence_url="https://creativecommons.org/licenses/by/4.0/",
        date_downloaded=datetime.now(tz=UTC).date(),
        downloaded_by=git_user(REPO_ROOT),
        local_path=f"data/raw/{DATASET}",
        file_count=len(mine),
        total_bytes=sum(manifest.files[p].bytes for p in mine),
        repository_bytes=sum(int(f["size"]) for f in meta["files"]),
        notes=(
            "Zenodo record 6713616, the CRCNS alm-7 data, downloaded by "
            "scripts/bio/download_chen2021.py under D-74, approved by Aarushi on 22 October "
            "2026. Each file's size and MD5 matched the Zenodo API listing. Each zip is "
            f"extracted next to itself, leaving out {skipped} macOS folder-metadata entries, so "
            "file_count and total_bytes count the zips and their contents. Nothing is fitted on "
            "Chen under the Phase 1 preregistration (D-131), and the scouting note is "
            "docs/bio/scouting_chen2021.md."
        ),
    )
    save_registry(registry, args.registry)
    print(f"manifest: {len(mine)} {DATASET} files recorded. registry: entry written.")


if __name__ == "__main__":
    sys.exit(main())
