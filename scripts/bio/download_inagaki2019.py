"""Fetch the Inagaki et al. 2019 silicon probe data from figshare (ADR-0010, D-37).

The source is figshare article 7489253, version 3, under CC BY 4.0. Phase 1a uses only
SiliconProbeData.zip. WholeCellData.zip is out of scope (D-37). The script runs six steps.

1. It reads the article's metadata and file list from the figshare API.
2. It downloads each wanted file into data/raw/inagaki2019/, resuming a partial download.
   With --from-local it copies a file downloaded earlier instead.
3. It checks each file's size and MD5 against the API's listing.
4. It extracts each zip next to itself and leaves out macOS folder metadata.
5. It records the SHA-256 and size of every file in data/manifest.json.
6. It writes the dataset's entry in data/registry.yaml.

A file whose size and MD5 already match is not fetched again. An extracted file whose size
and CRC-32 match its zip entry is not written again.

    uv run python scripts/bio/download_inagaki2019.py
    uv run python scripts/bio/download_inagaki2019.py --from-local ~/Downloads/SiliconProbeData.zip
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from intention.bio.data.fetch import copy_local, download, extract_zip, git_user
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

DATASET = "inagaki2019"
ARTICLE = "https://api.figshare.com/v2/articles/7489253/versions/3"
WANTED = ("SiliconProbeData.zip",)


def article() -> dict[str, Any]:
    with urllib.request.urlopen(ARTICLE, timeout=60) as resp:
        data: dict[str, Any] = json.load(resp)
    return data


def repository_bytes(meta: dict[str, Any]) -> int:
    """The size of every file of the article, as the figshare API lists them."""
    return sum(int(f["size"]) for f in meta["files"])


def notes(meta: dict[str, Any], skipped: int, local: Path | None, when: date) -> str:
    bundle = repository_bytes(meta)
    refs = ", ".join(meta.get("references", []))
    how = (
        f"{', '.join(WANTED)} was downloaded in a browser and copied in with --from-local. "
        f"Its file time gives the download date {when.isoformat()}."
        if local
        else f"Downloaded by scripts/bio/download_inagaki2019.py on {when.isoformat()}."
    )
    return (
        f"figshare article 7489253 version {meta['version']}. {how} "
        "Each file's size and MD5 matched the figshare API listing. "
        "WholeCellData.zip is out of scope for Phase 1a (D-37). "
        f"The figshare bundle, every file of the article, is {bundle:,} B by the API "
        "(repository_bytes). The brief gave this dataset's size as 367 MB, which was wrong "
        "for the bundle: it matches SiliconProbeData.zip alone (D-44). "
        f"Extraction left out {skipped} macOS folder-metadata entries "
        "(__MACOSX/, .DS_Store and ._ files). "
        "file_count and total_bytes cover every manifest file of this dataset, so the zip "
        "and its extracted contents are both counted. "
        f"References listed by figshare: {refs}."
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--from-local", type=Path, help="a copy of SiliconProbeData.zip on disk")
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    args = ap.parse_args(argv)

    meta = article()
    files = {f["name"]: f for f in meta["files"]}
    folder = args.raw_root / DATASET
    paths: list[str] = []
    skipped = 0
    for name in WANTED:
        listed = files[name]
        dest = folder / name
        size, md5 = int(listed["size"]), str(listed["computed_md5"])
        if args.from_local:
            copy_local(args.from_local.expanduser(), dest, size=size, md5=md5)
        else:
            download(str(listed["download_url"]), dest, size=size, md5=md5)
        print(f"{name}: {size:,} B, MD5 matches figshare")
        paths.append(f"{DATASET}/{name}")
        kept, left_out = extract_zip(dest, folder)
        skipped += len(left_out)
        paths += [f"{DATASET}/{member}" for member in kept]
        print(f"  extracted {len(kept)} files, left out {len(left_out)} macOS metadata entries")

    manifest = record_files(load_manifest(args.manifest), args.raw_root, paths)
    save_manifest(manifest, args.manifest)
    mine = manifest.dataset_files(DATASET)
    when = (
        datetime.fromtimestamp((folder / WANTED[0]).stat().st_mtime, tz=UTC).date()
        if args.from_local
        else datetime.now(tz=UTC).date()
    )
    registry = load_registry(args.registry)
    registry.datasets[DATASET] = DatasetEntry(
        name=meta["title"],
        citation=meta["citation"],
        doi=meta["doi"],
        repository_url=meta["url_public_html"],
        licence=meta["license"]["name"],
        licence_url=meta["license"]["url"],
        date_downloaded=when,
        downloaded_by=git_user(REPO_ROOT),
        local_path=f"data/raw/{DATASET}",
        file_count=len(mine),
        total_bytes=sum(manifest.files[p].bytes for p in mine),
        repository_bytes=repository_bytes(meta),
        notes=notes(meta, skipped, args.from_local, when),
    )
    save_registry(registry, args.registry)
    print(f"manifest: {len(mine)} {DATASET} files recorded. registry: entry written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
