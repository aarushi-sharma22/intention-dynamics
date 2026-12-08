"""An extract of S2's run metadata holding the driver memory each collection measured (D-316).

S2's collections wrote `torch.mps.driver_allocated_memory()` into their run metadata, the json
beside each array file under `data/lm_smoke/`, outside git. It was read once, at the end of each
collection, so it is the driver's allocation then and not a peak. This copies the four figures,
with the fields that name the run, into a committed record so each figure has one.

    uv run python scripts/lm/smoke_s2_memory.py   # reports/lm/smoke/s2_memory.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_twins as tw

OUT = Path(__file__).resolve().parents[2] / "reports" / "lm" / "smoke" / "s2_memory.json"
KEEP = ("model", "gap", "tag", "seed", "commit", "mps_driver_gib")


def main() -> int:
    runs = []
    for gap in (256, 1024):
        for name in ("qwen2.5-3b", "gemma-2-2b"):
            src = tw.DATA / f"s2r_{name}_{gap}.json"
            meta = json.loads(src.read_text(encoding="utf-8"))
            runs.append({k: meta[k] for k in KEEP} | {"source": f"data/lm_smoke/{src.name}"})
    rec = {
        "decisions": ["D-316"],
        "measured": "torch.mps.driver_allocated_memory() in GiB, read once at the end of each "
                    "S2 collection by scripts/lm/smoke_twins.py, not a peak",
        "runs": runs,
    }  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print("written", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
