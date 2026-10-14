"""Build a dataset's data card from its processed sessions and raw files (ADR-0010).

Writes reports/data_cards/<dataset>.md and its figures under reports/data_cards/figures/.
Every raw file it reads is verified against data/manifest.json first.

    uv run python scripts/bio/build_data_cards.py inagaki2019
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data import inagaki2019
from intention.bio.data.format import Session, read_session
from intention.bio.data.registry import (
    MANIFEST_PATH,
    PROCESSED_ROOT,
    RAW_ROOT,
    REGISTRY_PATH,
    REPO_ROOT,
    load_manifest,
    load_registry,
)
from intention.bio.reports import datacard

CARDS = REPO_ROOT / "reports" / "data_cards"


def load_sessions(folder: Path) -> list[Session]:
    sessions = [read_session(p) for p in sorted(folder.glob("*.npz"))]
    return sorted(sessions, key=lambda s: s.sidecar.source_files[0].path)


def inagaki_inputs(spec: dict[str, Any], sessions: list[Session], args: Any) -> dict[str, Any]:
    files = inagaki2019.session_files(args.raw_root, args.manifest)
    raw = inagaki2019.raw_fields(files, raw_root=args.raw_root, manifest_path=args.manifest)
    tables = [f"{inagaki2019.DATASET}/{spec['documents'][k]}" for k in ("si2", "si3")]
    si = inagaki2019.si_unit_counts(tables, raw_root=args.raw_root, manifest_path=args.manifest)
    groups = {
        s.sidecar.session_id: datacard.group_of(s, "inagaki2019", spec["source_dir"])
        for s in sessions
    }
    regular: dict[str, list[float]] = {"fixed": [], "random": []}
    for s in sessions:
        t = s.trials
        keep = np.isin(t["outcome"], datacard.REGULAR) & np.isfinite(t["delay_length_s"])
        kind = "fixed" if groups[s.sidecar.session_id] == "FixedDelayTask" else "random"
        regular[kind] += t["delay_length_s"][keep].tolist()
    fixed = np.asarray(regular["fixed"])
    fixed_text = f"between {fixed.min():.4f} s and {fixed.max():.4f} s"
    random_values = sorted({round(v, 2) for v in regular["random"]})
    units = {s.sidecar.session_id: len(s.units) for s in sessions}
    si_text = {k: f"{v} ({'equal' if units.get(k) == v else 'differs'})" for k, v in si.items()}
    return {
        "raw_fields": raw,
        "extra_columns": {"SI table units": si_text},
        "prose": {
            "fixed_delay": fixed_text,
            "fixed_delay_n": f"{fixed.size:,}",
            "random_delays": ", ".join(f"{v:g}" for v in random_values) + " s",
        },
    }


HOOKS = {"inagaki2019": inagaki_inputs}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("dataset", choices=sorted(HOOKS))
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    ap.add_argument("--processed", type=Path, default=PROCESSED_ROOT)
    ap.add_argument("--out", type=Path, default=CARDS)
    args = ap.parse_args(argv)

    spec = datacard.load_spec(args.out / "sources" / f"{args.dataset}.yaml")
    sessions = load_sessions(args.processed / args.dataset)
    if not sessions:
        print(f"no processed sessions under {args.processed / args.dataset}")
        return 1
    entry = load_registry(args.registry).datasets[args.dataset].model_dump(mode="json")
    n_files = len(load_manifest(args.manifest).dataset_files(args.dataset))
    hooks = HOOKS[args.dataset](spec, sessions, args)
    inputs = datacard.CardInputs(
        spec=spec, registry_entry=entry, sessions=sessions, manifest_files=n_files, **hooks
    )
    out_md = args.out / f"{args.dataset}.md"
    fig_dir = args.out / "figures"
    datacard.build(inputs, out_md, fig_dir, lambda p: os.path.relpath(p, out_md.parent))
    print(f"wrote {out_md} and its figures in {fig_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
