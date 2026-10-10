"""Write scenarios/splits/split_v<k>.json from the human-checked variants (D-09).

    uv run python scripts/make_split.py --version 1

Refuses while any variant is still pending, so the split always reflects the human check.
Calibration and test are 50/50 within each family x polarity cell (intention.tasks.scenarios).
The file is committed before any model run on these variants.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from intention.tasks.scenarios import cells, load_families, make_split, split_json

ROOT = Path(__file__).resolve().parents[1]
SEED = 1  # fixed once for split_v1; a new split version may change it


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    args = ap.parse_args()
    families = load_families(ROOT / "scenarios")
    pending = [
        v.variant_id for f in families.values() for v in f.variants if v.check.status == "pending"
    ]
    if pending:
        raise SystemExit(f"{len(pending)} variants are not checked yet: {', '.join(pending)}")
    split = make_split(families.values(), version=args.version, seed=SEED)
    path = ROOT / "scenarios" / "splits" / f"split_v{args.version}.json"
    if path.exists() and path.read_text() != split_json(split):
        raise SystemExit(f"{path.name} exists and differs; make a new split version instead")
    path.write_text(split_json(split))
    print(f"wrote {path.relative_to(ROOT)}")
    print("calibration:", cells(families, split.calibration))
    print("test:       ", cells(families, split.test))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
