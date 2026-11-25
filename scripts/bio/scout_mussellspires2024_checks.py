"""D-266, two checks outside the approved spec, each a reading of chance under a rule the spec
fixed, for Aarushi's ruling on whether they stand beside the results. Neither changes a rule.

1. The return count against a place the landscape gives no reason to visit: the same rule as
   4c's return class, with the pre-light phase replaced by its antipode, 180° away.
2. The 4d rule at sham onsets: for each bar jump, an onset 30 s before it, with the same windows,
   the same fly's R and the same bound, kept only when no jump starts within 5 s of the sham's
   windows. The share of sham onsets on which the phase moves is the rule's rate with no jump.

Writes reports/bio/mussellspires2024_scout/checks_outside_spec.json and prints it.

    python -I scripts/bio/scout_mussellspires2024_checks.py EXTRACTED_SHARED_DATA
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024_step4 as s4

OUT = s4.OUT
SHAM_S, CLEAR_S = 30.0, 5.0


def pooled_share(rows: list[dict[str, Any]], key: str, rng: np.random.Generator) -> dict[str, Any]:
    flies = sorted({x["fly"] for x in rows}, key=int)
    byf = {f: [x for x in rows if x["fly"] == f] for f in flies}

    def share(sub: list[dict[str, Any]]) -> float:
        return sum(x[key] for x in sub) / len(sub) if sub else float("nan")

    vals = [
        share([x for f in rng.choice(flies, len(flies)) for x in byf[f]])
        for _ in range(s4.RESAMPLES)
    ]
    return {
        "n": len(rows),
        "count": int(sum(x[key] for x in rows)),
        "share": share(rows),
        "interval": np.nanpercentile(vals, [2.5, 97.5]).tolist(),
    }


def main(argv: list[str]) -> int:
    root = Path(argv[1])
    rng = np.random.default_rng(s4.SEED + 1)
    d = json.loads((OUT / "step4.json").read_text())
    a4 = d["4a"]
    inventory = json.loads((OUT / "inventory.json").read_text())["recordings"]
    bouts = {
        r["recording"]: r["bouts"]
        for r in json.loads((OUT / "bouts.json").read_text())["recordings"]
    }
    sets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in inventory:
        r = s4.recording(row, root, bouts[row["recording"]])
        sets[r["set"]].append(r)
    out: dict[str, Any] = {}
    # 1. the antipode
    for line in ("Chr", "control"):
        rows = []
        for r in sets[line]:
            t, ph, ok = r["t"], r["phase"], r["readable"]
            rr, _ = s4.fly_r(a4, line, r["fly"], fallback="control")
            band = 1.96 * np.sqrt(rr)
            sm = s4.five_mean(ph, ok)
            for k, li in enumerate(r["lights"]):
                s, e = li["start"], li["end"]
                nxt = r["lights"][k + 1]["start"] if k + 1 < len(r["lights"]) else t.size
                pre = s4.cmean(ph[ok & (t >= t[s] - s4.PRE_S) & (t < t[s])])
                if not np.isfinite(pre) or abs(s4.wrap(li["site_deg"] - pre)) < s4.APART_DEG:
                    continue
                gap = np.arange(e, nxt)
                rows.append(
                    {
                        "fly": r["fly"],
                        "to_pre": bool(np.any(np.abs(s4.wrap(sm[gap] - pre)) <= band)),
                        "to_antipode": bool(np.any(np.abs(s4.wrap(sm[gap] - pre - 180)) <= band)),
                        "to_site": bool(np.any(np.abs(s4.wrap(sm[gap] - li["site_deg"])) <= band)),
                        "readable_share_of_gap": float(ok[gap].mean()),
                    }
                )
        out[f"return_check_{line}"] = {
            "comes_within_the_bound_of_the_pre_light_phase": pooled_share(rows, "to_pre", rng),
            "comes_within_the_bound_of_its_antipode": pooled_share(rows, "to_antipode", rng),
            "comes_within_the_bound_of_the_site": pooled_share(rows, "to_site", rng),
            "readable_share_of_gap_median": float(
                np.median([x["readable_share_of_gap"] for x in rows])
            ),
        }
    # 2. sham onsets
    for name in ("FC2", "EPG"):
        rows = []
        for r in sets[name]:
            t, ph, ok = r["t"], r["phase"], r["readable"]
            rr, _ = s4.fly_r(a4, name, r["fly"])
            onsets = [j["onset"] for j in s4.jumps_of(r)]
            for on in onsets:
                sham = on - SHAM_S
                if any(sham - 1 - CLEAR_S < o < sham + 2 + CLEAR_S for o in onsets):
                    continue
                rel = t - sham
                b, a = ok & (rel >= -1) & (rel < 0), ok & (rel >= 1) & (rel <= 2)
                if not (b.any() and a.any()):
                    continue
                mv = s4.wrap(s4.cmean(ph[a]) - s4.cmean(ph[b]))
                bound = 1.96 * np.sqrt(rr / b.sum() + rr / a.sum())
                rows.append(
                    {
                        "fly": r["fly"],
                        "moves": bool(abs(mv) > bound),
                        "moves_literal": bool(abs(mv) > np.sqrt(rr)),
                        "abs_movement": float(abs(mv)),
                    }
                )
        out[f"sham_onsets_{name}"] = {
            "moves": pooled_share(rows, "moves", rng),
            "moves_literal": pooled_share(rows, "moves_literal", rng),
            "abs_movement_median": float(np.median([x["abs_movement"] for x in rows])),
        }
    (OUT / "checks_outside_spec.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
