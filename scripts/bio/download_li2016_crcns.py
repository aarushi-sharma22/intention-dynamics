"""Fetch Li et al. 2016 files from CRCNS alm-3, the second copy of the Li data (D-53).

CRCNS needs an account. The script reads CRCNS_USERNAME and CRCNS_PASSWORD from the
environment or from .env and never prints them. With --list it logs in, saves CRCNS's
filelist.txt and checksums.md5 under data/raw/li2016/crcns/alm-3/ and prints the file
names with their sizes. With --files it downloads the named files into the same folder,
resuming partial downloads, checks each against CRCNS's MD5, and adds them to the
manifest and to the li2016 registry entry. A selection over 5 GB needs
--approved-over-5gb.

    uv run python scripts/bio/download_li2016_crcns.py --list
    uv run python scripts/bio/download_li2016_crcns.py --files <name> [<name> ...]
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from intention.bio.data.crcns import (
    DOWNLOAD,
    SITE,
    Client,
    CrcnsError,
    credentials,
    parse_checksums,
    parse_file_list,
)
from intention.bio.data.fetch import git_user
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REGISTRY_PATH,
    REPO_ROOT,
    AdditionalSource,
    load_manifest,
    load_registry,
    record_files,
    save_manifest,
    save_registry,
)

DATASET, CRCNS_ID = "li2016", "alm-3"
FOLDER = f"crcns/{CRCNS_ID}"  # under data/raw/li2016/
LIMIT_BYTES = 5_000_000_000
RAW_TRACES = "data/RawVoltageTraces/"
SOURCE = {
    "name": "CRCNS alm-3",
    "citation": "Li, Daie, Svoboda, Druckmann (2016). Data and simulations related to: Robust "
    "neuronal dynamics in premotor cortex during motor planning. CRCNS.org. "
    "http://dx.doi.org/10.6080/K0RB72JW",
    "doi": "10.6080/K0RB72JW",
    "repository_url": "https://crcns.org/data-sets/motor-cortex/alm-3",
    "licence": "CRCNS.org terms of use",
    "licence_url": "https://crcns.org/terms",
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    pick = ap.add_mutually_exclusive_group(required=True)
    pick.add_argument("--list", action="store_true")
    pick.add_argument("--files", nargs="+")
    ap.add_argument("--approved-over-5gb", action="store_true")
    ap.add_argument("--env-file", type=Path, default=REPO_ROOT / ".env")
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    ap.add_argument("--site", default=SITE)
    ap.add_argument("--download", default=DOWNLOAD)
    args = ap.parse_args(argv)

    client = Client(CRCNS_ID, credentials(args.env_file), site=args.site, download=args.download)
    client.login()
    folder = args.raw_root / DATASET / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    listing = client.text("filelist.txt")
    sums = client.text("checksums.md5")
    (folder / "filelist.txt").write_text(listing, encoding="utf-8")
    (folder / "checksums.md5").write_text(sums, encoding="utf-8")
    sizes, md5s = parse_file_list(listing), parse_checksums(sums)
    paths = [f"{DATASET}/{FOLDER}/filelist.txt", f"{DATASET}/{FOLDER}/checksums.md5"]

    if args.list:
        for name, size in sorted(sizes.items()):
            print(f"{size:>15,}  {name}")
        print(f"{len(sizes)} files, {sum(sizes.values()):,} B in total")
    else:
        unknown = [n for n in args.files if n not in sizes or n not in md5s]
        if unknown:
            raise CrcnsError(f"not in CRCNS's file list or checksums: {unknown}")
        total = sum(sizes[n] for n in args.files)
        if total > LIMIT_BYTES and not args.approved_over_5gb:
            raise CrcnsError(
                f"the selection is {total:,} B, over 5 GB, and needs Aarushi's approval "
                "(--approved-over-5gb)"
            )
        for name in args.files:
            print(f"{name}: {client.fetch(name, folder / name, size=sizes[name], md5=md5s[name])}")
            paths.append(f"{DATASET}/{FOLDER}/{name}")

    manifest = record_files(load_manifest(args.manifest), args.raw_root, paths)
    save_manifest(manifest, args.manifest)
    registry = load_registry(args.registry)
    entry = registry.datasets[DATASET]
    fetched = sorted({*(s for src in entry.additional_sources for s in src.files), *paths})
    others = [s for s in entry.additional_sources if s.name != SOURCE["name"]]
    raw = {n: b for n, b in sizes.items() if n.startswith(RAW_TRACES)}
    entry.additional_sources = [
        *others,
        AdditionalSource(
            **SOURCE,
            date_downloaded=datetime.now(tz=UTC).date(),
            downloaded_by=git_user(REPO_ROOT),
            files=fetched,
            notes="Fetched by scripts/bio/download_li2016_crcns.py with a CRCNS account. "
            "Each data file's size and MD5 matched CRCNS's checksums.md5. The CRCNS terms "
            "allow use for scientific purposes only and forbid redistribution except to "
            f"direct collaborators. The raw voltage traces ({RAW_TRACES}, {len(raw)} files, "
            f"{sum(raw.values()):,} B) exist on CRCNS and are not fetched, because spike "
            "sorting is the authors' and the project does not re-sort (D-64).",
        ),
    ]
    mine = manifest.dataset_files(DATASET)
    entry.file_count, entry.total_bytes = len(mine), sum(manifest.files[p].bytes for p in mine)
    save_registry(registry, args.registry)
    print(f"manifest: {len(mine)} {DATASET} files recorded. registry: CRCNS source written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
