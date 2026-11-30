"""Scout of Kim et al. 2017, step 3: the per-session table for the scouting note, from
reports/bio/kim2017_scout/inventory.json. Counts, settings and timings only.

Writes reports/bio/kim2017_scout/sessions_table.md and prints a summary per protocol.

    python -I scripts/bio/scout_kim2017_table.py
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path
from typing import Any

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2017_scout"
ORDER = (
    "bump shifting",
    "control, no CsChrimson",
    "two-site power",
    "three-site power",
    "dose-response",
    "two sites at once",
    "behaviour",
    "visual environments",
    "visual shifting",
    "not in a protocol script",
)


def volume_s(s: dict[str, Any]) -> str:
    fd = (s.get("frame_dt_s") or {}).get("median")
    fpv = s.get("frames_per_volume") or []
    if fd and fpv:
        return f"{fd * fpv[0]:.3f}"
    return "" if fd is None else f"{fd:.3f} a frame"


def main() -> int:
    d = json.loads((OUT / "inventory.json").read_text())
    rows = sorted(d["sessions"], key=lambda s: (ORDER.index(s["protocol"]), s["session"]))
    lines = [
        "| protocol | session | fly, inferred | zip | records | volume (s) | light frames "
        "| light setting | second-light settings | Bayesian file |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    summary: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for s in rows:
        on, off = s.get("light_start_frame") or {}, s.get("light_end_frame") or {}
        lf = (
            f"{on.get('median', ''):.0f} to {off.get('median', ''):.0f}"
            if on and off and off.get("median") not in (None, float("inf"))
            else ""
        )
        ps = ", ".join(
            f"{k} x{v}" for k, v in (s.get("power_settings") or {}).items() if k != "NaN"
        )
        sec = s.get("second_light_powers") or {}
        secs = (
            f"{len(sec)} settings, {min(map(float, sec)):g} to {max(map(float, sec)):g}"
            if sec
            else ""
        )
        lines.append(
            f"| {s['protocol']} | {s['session']} | {s['fly_inferred']} | {s['zip'][:2]} "
            f"| {s['trials']} | "
            f"{volume_s(s)} | {lf} | {ps} | {secs} | {'yes' if s.get('has_bayesian') else 'no'} |"
        )
        c = summary[s["protocol"]]
        c["sessions"] += 1
        c["records"] += s["trials"]
        c["bayesian"] += int(bool(s.get("has_bayesian")))
    (OUT / "sessions_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    flies = {s["fly_inferred"] for s in rows}
    print(json.dumps({p: dict(v) for p, v in summary.items()}, indent=1))
    print("sessions", len(rows), "flies inferred", len(flies))
    return 0


if __name__ == "__main__":
    sys.exit(main())
