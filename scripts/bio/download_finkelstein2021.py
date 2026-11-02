"""Fetch Finkelstein, Fontolan et al. 2021 from DANDI 000060, the whole dandiset (#192).

The draft version, the only one, holds 98 NWB files, 1,009,087,545 B, open with no account and
with no licence (docs/bio/scouting_finkelstein2021.md, T-F01). On 26 October 2026 Aarushi ruled
Finkelstein the next preregistration after Chen, the dataset used as deposited under the paper's
data availability statement, with the licence question stated in any report that uses it. The
script runs three steps.

1. It reads the draft version's asset list and each asset's metadata from the DANDI API.
2. It downloads each asset into data/raw/finkelstein2021/ at its dandiset path, smallest first,
   through a .part file that it resumes after a dropped connection or a stream that ends early,
   giving up after five tries in a row that add nothing.
3. It checks each file's size and SHA-256 against DANDI's digest, and deletes a file only when it
   is whole and its SHA-256 is wrong.

A file whose size and SHA-256 already match is not fetched again. Everything stays under data/,
which git ignores. With --register, once every file matches, the script records the SHA-256 and
size of every file in data/manifest.json and writes the dataset's entry in data/registry.yaml.

    caffeinate -i uv run python scripts/bio/download_finkelstein2021.py
    caffeinate -i uv run python scripts/bio/download_finkelstein2021.py --register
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

from intention.bio.data.fetch import CHUNK, FetchError, git_user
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

DATASET = "finkelstein2021"
API = "https://api.dandiarchive.org/api"
DANDISET = "000060"
ATTEMPTS = 5
PAPER = "https://www.nature.com/articles/s41593-021-00840-6"


def _get(url: str) -> Any:
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.load(resp)


def assets() -> list[dict[str, Any]]:
    """Every asset of the draft version with its metadata, smallest first."""
    out: list[dict[str, Any]] = []
    url: str | None = f"{API}/dandisets/{DANDISET}/versions/draft/assets/?page_size=100"
    while url:
        page = _get(url)
        out += [
            _get(f"{API}/assets/{a['asset_id']}/") | {"_path": a["path"]} for a in page["results"]
        ]
        url = page["next"]
    return sorted(out, key=lambda a: int(a["contentSize"]))


def matches(path: Path, size: int, sha256: str) -> bool:
    return path.is_file() and path.stat().st_size == size and sha256_file(path) == sha256


def fetch(url: str, dest: Path, *, size: int, sha256: str) -> None:
    """Download ``url`` to ``dest`` through a .part file, resuming from its end after a dropped
    connection or a stream that ends early, then check the SHA-256, as the Chen download does
    with its MD5."""
    if matches(dest, size, sha256):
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
    if part.stat().st_size != size or sha256_file(part) != sha256:
        part.unlink()
        raise FetchError(f"{dest.name}: size or SHA-256 differs from DANDI's digest")
    part.replace(dest)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--list", action="store_true", help="print the asset list and stop")
    ap.add_argument("--register", action="store_true", help="then write the manifest and registry")
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    args = ap.parse_args(argv)

    listed = assets()
    total = sum(int(a["contentSize"]) for a in listed)
    print(f"{len(listed)} files, {total:,} B", flush=True)
    if args.list:
        for a in listed:
            print(f"  {a['_path']}: {int(a['contentSize']):,} B, {a['digest']['dandi:sha2-256']}")
        return 0
    folder = args.raw_root / DATASET
    done = 0
    started = time.time()
    for a in listed:
        path, size = str(a["_path"]), int(a["contentSize"])
        sha256 = str(a["digest"]["dandi:sha2-256"])
        url = f"{API}/assets/{a['identifier']}/download/"
        fetch(url, folder / path, size=size, sha256=sha256)
        done += size
        minutes = (time.time() - started) / 60
        print(
            f"{path}: {size:,} B, SHA-256 matches DANDI. {done / total:.1%} after "
            f"{minutes:.1f} min",
            flush=True,
        )
    print("every file's size and SHA-256 match DANDI's digest", flush=True)
    if args.register:
        register(listed, args)
    return 0


def register(listed: list[dict[str, Any]], args: argparse.Namespace) -> None:
    """Record every file in the manifest and write the registry entry."""
    paths = sorted(f"{DATASET}/{a['_path']}" for a in listed)
    manifest = record_files(load_manifest(args.manifest), args.raw_root, paths)
    save_manifest(manifest, args.manifest)
    mine = manifest.dataset_files(DATASET)
    info = _get(f"{API}/dandisets/{DANDISET}/versions/draft/info/")
    meta = info["metadata"]
    people = [c["name"] for c in meta.get("contributor", []) if c.get("schemaKey") == "Person"]
    registry = load_registry(args.registry)
    registry.datasets[DATASET] = DatasetEntry(
        name=str(meta["name"]),
        citation=(
            "Finkelstein A, Fontolan L, Economo MN, Li N, Romani S, Svoboda K (2021). Attractor "
            "dynamics gate cortical information flow during decision-making. Nature Neuroscience "
            "24:843. Dataset: " + ", ".join(people) + f", DANDI {DANDISET}, draft version."
        ),
        doi="none for the dandiset, the paper's is 10.1038/s41593-021-00840-6",
        repository_url=f"https://dandiarchive.org/dandiset/{DANDISET}/draft",
        licence="none stated, used as deposited under the paper's data availability statement",
        licence_url=PAPER,
        date_downloaded=datetime.now(tz=UTC).date(),
        downloaded_by=git_user(REPO_ROOT),
        local_path=f"data/raw/{DATASET}",
        file_count=len(mine),
        total_bytes=sum(manifest.files[p].bytes for p in mine),
        repository_bytes=int(info["size"]),
        notes=(
            f"DANDI {DANDISET}, its draft version, the only one, downloaded in full by "
            "scripts/bio/download_finkelstein2021.py on Aarushi's ruling of 26 October 2026 "
            "(#192). Each file's size and SHA-256 matched DANDI's digest. DANDI marks the version "
            "invalid because it has no licence, and the dataset is used as deposited under the "
            "paper's data availability statement, with the licence question stated in any report "
            "that uses it (T-F01). The scouting note is docs/bio/scouting_finkelstein2021.md."
        ),
    )
    save_registry(registry, args.registry)
    print(f"manifest: {len(mine)} {DATASET} files recorded. registry: entry written.")


if __name__ == "__main__":
    sys.exit(main())
