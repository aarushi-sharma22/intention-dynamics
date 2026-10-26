"""Convert a dataset's raw sessions into the common trial format (ADR-0010).

Each session is verified against data/manifest.json, converted by the dataset's loader,
validated, and written to data/processed/<dataset>/<session_id>.npz with its sidecar. A
session whose sidecar names the same source SHA-256 and loader version is skipped.

    uv run python scripts/bio/process_sessions.py inagaki2019
    uv run python scripts/bio/process_sessions.py inagaki2019 --only HI124_020617 --force
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from intention.bio.data import chen2021, finkelstein2021, inagaki2019, li2016
from intention.bio.data.format import Sidecar, session_paths, write_session
from intention.bio.data.registry import MANIFEST_PATH, PROCESSED_ROOT, RAW_ROOT, load_manifest

LOADERS = {
    "chen2021": chen2021,
    "finkelstein2021": finkelstein2021,
    "inagaki2019": inagaki2019,
    "li2016": li2016,
}


def up_to_date(sidecar: Path, source_shas: list[str], version: str) -> bool:
    if not sidecar.exists():
        return False
    try:
        old = Sidecar.model_validate_json(sidecar.read_text(encoding="utf-8"))
    except ValidationError:
        return False  # written under an older format, so rewrite it
    return old.loader_version == version and [f.sha256 for f in old.source_files] == source_shas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("dataset", choices=sorted(LOADERS))
    ap.add_argument("--only", action="append", help="process this session id only (repeatable)")
    ap.add_argument("--force", action="store_true", help="rewrite sessions that are up to date")
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--out", type=Path, default=PROCESSED_ROOT)
    args = ap.parse_args(argv)

    loader = LOADERS[args.dataset]
    manifest = load_manifest(args.manifest)
    out = args.out / args.dataset
    files = loader.session_files(args.raw_root, args.manifest)
    if args.only:
        files = [f for f in files if loader.describe(f).session_id in set(args.only)]
    written = skipped = 0
    for relative in files:
        session_id = loader.describe(relative).session_id
        _, sidecar = session_paths(out, session_id)
        shas = [manifest.files[p].sha256 for p in loader.source_paths(relative)]
        if not args.force and up_to_date(sidecar, shas, loader.LOADER_VERSION):
            skipped += 1
            continue
        session = loader.load_session(relative, raw_root=args.raw_root, manifest_path=args.manifest)
        write_session(session, out)
        written += 1
        print(f"{session_id}: {len(session.units)} units, {len(session.trials)} trials")
    print(f"{args.dataset}: {written} written, {skipped} already up to date, out of {len(files)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
