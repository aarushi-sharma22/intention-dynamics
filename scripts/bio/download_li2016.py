"""Fetch Li et al. 2016 sessions from DANDI 000011 with the dandi client (ADR-0010, D-37).

The source is dandiset 000011, version 0.220126.1907, under CC BY 4.0. The script runs five
steps.

1. It lists the dandiset's assets and keeps the session files
   (`*_behavior+ecephys+ogen.nwb`) in path order.
2. It selects the first N of them with --sessions N, or every one with --all.
3. It downloads each into data/raw/li2016/<DANDI path>, through a `.part` file. A file
   whose size and SHA-256 already match DANDI's listing is not fetched again.
4. It checks every file's size and SHA-256 against the digest DANDI lists, and refuses a
   mismatch.
5. It records the files in data/manifest.json and writes the dataset's entry in
   data/registry.yaml, including which sessions were fetched.

A selection larger than 5 GB needs --approved-over-5gb, because the brief requires
Aarushi's approval before any download that large. The whole dandiset is 32.4 GB.

    uv run python scripts/bio/download_li2016.py --sessions 3
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from dandi.dandiapi import DandiAPIClient

from intention.bio.data.fetch import git_user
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
    sha256_file,
)

DATASET = "li2016"
DANDISET, VERSION = "000011", "0.220126.1907"
SESSION_SUFFIX = "_behavior+ecephys+ogen.nwb"
LIMIT_BYTES = 5_000_000_000  # brief section 8: ask before downloading more than 5 GB at once
LICENCES = {"spdx:CC-BY-4.0": ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/")}


class DownloadError(RuntimeError):
    """A download failed its size or SHA-256 check, or the selection needs approval."""


def matches(path: Path, size: int, sha256: str) -> bool:
    return path.is_file() and path.stat().st_size == size and sha256_file(path) == sha256


def fetch(asset: Any, dest: Path) -> str:
    """Download one asset through a .part file and check it. Returns what happened."""
    meta = asset.get_raw_metadata()
    size, digest = int(asset.size), str(meta["digest"]["dandi:sha2-256"])
    if matches(dest, size, digest):
        return "already present and verified"
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    part.unlink(missing_ok=True)
    asset.download(part)
    if not matches(part, size, digest):
        part.unlink(missing_ok=True)
        raise DownloadError(f"{asset.path}: size or SHA-256 differs from DANDI's listing")
    part.replace(dest)
    return "downloaded and verified"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    pick = ap.add_mutually_exclusive_group(required=True)
    pick.add_argument("--sessions", type=int, help="the first N session files in path order")
    pick.add_argument("--all", action="store_true", help="every session file")
    ap.add_argument("--approved-over-5gb", action="store_true")
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    args = ap.parse_args(argv)

    with DandiAPIClient() as client:
        dandiset = client.get_dandiset(DANDISET, VERSION)
        meta = dandiset.get_raw_metadata()
        assets = sorted(dandiset.get_assets(), key=lambda a: a.path)
        sessions = [a for a in assets if a.path.endswith(SESSION_SUFFIX)]
        chosen = sessions if args.all else sessions[: args.sessions]
        total = sum(int(a.size) for a in chosen)
        print(f"{len(chosen)} of {len(sessions)} session files selected, {total:,} B")
        if total > LIMIT_BYTES and not args.approved_over_5gb:
            raise DownloadError(
                f"the selection is {total:,} B, over 5 GB, and needs Aarushi's approval "
                "(--approved-over-5gb)"
            )
        paths = []
        for asset in chosen:
            print(f"  {asset.path}: {fetch(asset, args.raw_root / DATASET / asset.path)}")
            paths.append(f"{DATASET}/{asset.path}")

    manifest = record_files(load_manifest(args.manifest), args.raw_root, paths)
    save_manifest(manifest, args.manifest)
    mine = manifest.dataset_files(DATASET)
    registry = load_registry(args.registry)
    old = registry.datasets.get(DATASET)
    fetched = sorted({*(old.sessions_fetched or [] if old else []), *paths})
    licence, licence_url = LICENCES[meta["license"][0]]
    registry.datasets[DATASET] = DatasetEntry(
        name=meta["name"],
        citation=meta["citation"],
        doi=meta["doi"],
        repository_url=meta["url"],
        licence=licence,
        licence_url=licence_url,
        date_downloaded=datetime.now(tz=UTC).date(),
        downloaded_by=git_user(REPO_ROOT),
        local_path=f"data/raw/{DATASET}",
        file_count=len(mine),
        total_bytes=sum(manifest.files[p].bytes for p in mine),
        repository_bytes=sum(int(a.size) for a in assets),
        sessions_fetched=fetched,
        notes=(
            f"DANDI dandiset {DANDISET} version {VERSION}, fetched with the dandi client by "
            "scripts/bio/download_li2016.py. Each file's size and SHA-256 matched the digest "
            f"DANDI lists. {len(fetched)} of the {len(sessions)} session files "
            f"({SESSION_SUFFIX}) are fetched so far, listed in sessions_fetched. The dandiset "
            f"also holds {len(assets) - len(sessions)} other file(s), not fetched. "
            "repository_bytes is the size of every asset of this version, as the DANDI API "
            "lists it."
        ),
    )
    save_registry(registry, args.registry)
    print(f"manifest: {len(mine)} {DATASET} files recorded. registry: entry written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
