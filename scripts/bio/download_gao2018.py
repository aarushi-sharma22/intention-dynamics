"""Fetch the ALM sessions of Gao et al. 2018 from DANDI 000007, version 0.220126.1903 (D-437
item 5).

The version holds 54 NWB files from 13 mice, 199,439,472 B, CC BY 4.0. Each file is downloaded
into data/raw/gao2018/ at its dandiset path, smallest first, resumed after a dropped connection,
and checked against DANDI's size and SHA-256, as the Finkelstein download does. With --register,
once every file matches, the SHA-256 and size of every file go into data/manifest.json and the
dataset's entry into data/registry.yaml. No file is opened here.

    uv run python scripts/bio/download_gao2018.py --list
    uv run python scripts/bio/download_gao2018.py --register
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from download_finkelstein2021 import API, _get, fetch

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
)

DATASET = "gao2018"
DANDISET, VERSION = "000007", "0.220126.1903"


def assets() -> list[dict[str, Any]]:
    """Every asset of the version with its metadata, smallest first."""
    out: list[dict[str, Any]] = []
    url: str | None = f"{API}/dandisets/{DANDISET}/versions/{VERSION}/assets/?page_size=100"
    while url:
        page = _get(url)
        out += [
            _get(f"{API}/assets/{a['asset_id']}/") | {"_path": a["path"]} for a in page["results"]
        ]
        url = page["next"]
    return sorted(out, key=lambda a: int(a["contentSize"]))


def register(listed: list[dict[str, Any]]) -> None:
    paths = sorted(f"{DATASET}/{a['_path']}" for a in listed)
    manifest = record_files(load_manifest(MANIFEST_PATH), RAW_ROOT, paths)
    save_manifest(manifest, MANIFEST_PATH)
    mine = manifest.dataset_files(DATASET)
    info = _get(f"{API}/dandisets/{DANDISET}/versions/{VERSION}/info/")
    registry = load_registry(REGISTRY_PATH)
    registry.datasets[DATASET] = DatasetEntry(
        name=str(info["metadata"]["name"]),
        citation=(
            "Gao Z, Davis C, Thomas AM, Economo MN, Abrego AM, Svoboda K, De Zeeuw CI, Li N "
            "(2018). A cortico-cerebellar loop for motor planning. Nature 563:113-116. Dataset: "
            + str(info["metadata"]["citation"])
        ),
        doi=f"10.48324/dandi.{DANDISET}/{VERSION}",
        repository_url=f"https://dandiarchive.org/dandiset/{DANDISET}/{VERSION}",
        licence="CC BY 4.0",
        licence_url="https://creativecommons.org/licenses/by/4.0/",
        date_downloaded=datetime.now(tz=UTC).date(),
        downloaded_by=git_user(REPO_ROOT),
        local_path=f"data/raw/{DATASET}",
        file_count=len(mine),
        total_bytes=sum(manifest.files[p].bytes for p in mine),
        repository_bytes=int(info["size"]),
        notes=(
            f"DANDI {DANDISET}, version {VERSION}, the ALM recordings, downloaded in full by "
            "scripts/bio/download_gao2018.py under D-437 item 5. Each file's size and SHA-256 "
            "matched DANDI's digest. The data card is reports/data_cards/gao2018.md."
        ),
    )
    save_registry(registry, REGISTRY_PATH)
    print(f"manifest: {len(mine)} files recorded. registry: entry written.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list", action="store_true", help="print the asset list and stop")
    ap.add_argument("--register", action="store_true", help="then write the manifest and registry")
    args = ap.parse_args(argv)
    listed = assets()
    total = sum(int(a["contentSize"]) for a in listed)
    free = shutil.disk_usage(RAW_ROOT).free
    print(f"{len(listed)} files, {total:,} B, free space {free:,} B", flush=True)
    if args.list:
        return 0
    if free < 2 * total:
        print("free space is under twice the download, so nothing is fetched (D-436 item 3)")
        return 1
    for a in listed:
        fetch(
            f"{API}/assets/{a['identifier']}/download/",
            RAW_ROOT / DATASET / str(a["_path"]),
            size=int(a["contentSize"]),
            sha256=str(a["digest"]["dandi:sha2-256"]),
        )
    print("every file's size and SHA-256 match DANDI's digest", flush=True)
    if args.register:
        register(listed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
