"""Check the raw data files against data/manifest.json (ADR-0010).

Exits 1 when a listed file is missing, when its size or SHA-256 differs from the manifest,
or when a dataset named with --dataset has no files listed. Files on disk that the manifest
does not list are reported but not checked, and they do not fail the run.

    uv run python scripts/bio/verify_manifest.py
    uv run python scripts/bio/verify_manifest.py --dataset inagaki2019

A named exception to the rule that no script keeps a default list of datasets (D-390 item 4).
With no --dataset it checks every dataset the manifest lists. It reads data/manifest.json and
each listed raw file's size and the SHA-256 of its bytes. It parses no file's contents, decodes no
recording and no outcome, and opens no processed session.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path, PurePosixPath

from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    load_manifest,
    unlisted_on_disk,
    verify,
)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--dataset", action="append", help="check this dataset only (repeatable)")
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    args = ap.parse_args(argv)

    manifest = load_manifest(args.manifest)
    datasets = args.dataset or sorted({PurePosixPath(k).parts[0] for k in manifest.files})
    if not datasets:
        print("The manifest lists no files, so there is nothing to verify.")
        return 0
    failed = False
    for name in datasets:
        listed = manifest.dataset_files(name)
        report = verify(manifest, args.raw_root, listed)
        status = "ok" if report.ok else "FAILED"
        print(f"{name}: {len(report.verified)} of {len(listed)} listed files verified, {status}")
        for line in report.failures():
            print(f"  {line}")
        for path in unlisted_on_disk(manifest, args.raw_root, name):
            print(f"  {path}: on disk but not in the manifest (not checked)")
        failed |= not report.ok
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
