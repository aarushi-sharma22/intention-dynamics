"""Scout of Mussells Pires et al. 2024, step 3: the per-recording table for the scouting note,
from `inventory.json` and `bouts.json` in reports/bio/mussellspires2024_scout/. Counts and
durations only.

Writes reports/bio/mussellspires2024_scout/recordings_table.md and prints it.

    python -I scripts/bio/scout_mussellspires2024_table.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mussellspires2024_scout"
LINE = {
    "VT065306-AD-VT029306-DBD": "FC2",
    "60D05": "EPG",
    "VT065306-AD-VT029306-DBD-sytGC7f-Chr": "FC2, CsChrimson",
    "VT065306-AD-VT029306-DBD-sytGC7f": "FC2, control",
}


def main() -> int:
    inv = json.loads((OUT / "inventory.json").read_text())["recordings"]
    bouts = {
        r["recording"]: r["bouts"]
        for r in json.loads((OUT / "bouts.json").read_text())["recordings"]
    }
    lines = [
        "| line | fly | recording | frames | imaged (s) | frame (s) | tdTomato | bouts "
        "| in bouts (s) | +90° jumps | -90° jumps | lights at A | lights at B |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(
        inv, key=lambda r: (list(LINE).index(r["genotype"]), int(r["fly"]), r["recording"])
    ):
        t0, t1 = r["im_t_first_last"]
        b = bouts[r["recording"]]
        inside = sum(min(x["end_s"], t1) - max(x["start_s"], t0) for x in b)
        c2 = "yes" if not any("_c2_" in c for c in r["F_all_nan_rois"]) else "no"
        jumps = r.get("bar_jumps", {})
        lights = r.get("light_counts", {})
        lines.append(
            f"| {LINE[r['genotype']]} | {r['fly']} | {r['recording']} | {r['frames']:,} | "
            f"{r['duration_s']:,.1f} | {r['frame_period_s']:.4f} | {c2} | {len(b)} | "
            f"{inside:,.0f} | "
            f"{jumps.get('+90', {}).get('count', 0)} | {jumps.get('-90', {}).get('count', 0)} | "
            f"{lights.get('A', 0)} | {lights.get('B', 0)} |"
        )
    text = "\n".join(lines) + "\n"
    (OUT / "recordings_table.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
