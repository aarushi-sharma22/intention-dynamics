"""The amendment to D-266 (D-267): EPG's 4a, 4b and 4d, and the sham-onset check, on the authors'
Fourier phase, by Aarushi's ruling after the run that it is EPG's primary read. The population
vector's rows stay in `step4.json` as the spec ran them.

Step 4 runs again unchanged in every step and seed, with each EPG recording's phase replaced by the
authors' Fourier phase over the bridge (`read_data.Bridge.process_data`). The amplitude, its floor
and the readability mask are the population vector's as before, the bump being the same bump.
Every number outside EPG must come out identical to `step4.json`, and the script stops if one does
not.

Writes reports/bio/mussellspires2024_scout/step4_epg_fourier.json.

    python -I scripts/bio/scout_mussellspires2024_epg_fourier.py EXTRACTED_SHARED_DATA
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024_checks as ck
import scout_mussellspires2024_step4 as s4

OUT = s4.OUT


def jsonable(x: Any) -> Any:
    return json.loads(
        json.dumps(x, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else str(o))
    )


def sham(
    recs: list[dict[str, Any]], a4: dict[str, Any], rng: np.random.Generator
) -> dict[str, Any]:
    rows = []
    for r in recs:
        t, ph, ok = r["t"], r["phase"], r["readable"]
        rr, _ = s4.fly_r(a4, "EPG", r["fly"])
        onsets = [j["onset"] for j in s4.jumps_of(r)]
        for on in onsets:
            at = on - ck.SHAM_S
            if any(at - 1 - ck.CLEAR_S < o < at + 2 + ck.CLEAR_S for o in onsets):
                continue
            rel = t - at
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
    return {
        "moves": ck.pooled_share(rows, "moves", rng),
        "moves_literal": ck.pooled_share(rows, "moves_literal", rng),
        "abs_movement_median": float(np.median([x["abs_movement"] for x in rows])),
    }


def main(argv: list[str]) -> int:
    root = Path(argv[1])
    rng = np.random.default_rng(s4.SEED)
    inventory = json.loads((OUT / "inventory.json").read_text())["recordings"]
    bouts = {
        r["recording"]: r["bouts"]
        for r in json.loads((OUT / "bouts.json").read_text())["recordings"]
    }
    sets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in inventory:
        r = s4.recording(row, root, bouts[row["recording"]])
        if r["set"] == "EPG":
            r["phase"] = r["authors_phase"]
        sets[r["set"]].append(r)
    a4 = s4.step_4a(sets, rng)
    b4 = s4.step_4b(sets, rng)
    chr_rows = s4.lights_of(sets["Chr"], a4, "Chr")
    ctl_rows = s4.lights_of(sets["control"], a4, "control")
    s4.summarise_lights(chr_rows, rng)
    s4.summarise_lights(ctl_rows, rng)
    s4.chr_against_control(chr_rows, ctl_rows, rng)
    c4u = s4.step_4c_uniformity(sets, rng)
    d4 = s4.step_4d(sets, a4, rng)
    # every number outside EPG as the spec's run gave it
    ran = json.loads((OUT / "step4.json").read_text())
    same = {
        "4a FC2, control, CsChrimson": all(
            jsonable(a4[k]) == ran["4a"][k] for k in ("FC2", "control", "Chr")
        ),
        "4b FC2": jsonable(b4["FC2"]) == ran["4b"]["FC2"],
        "4c uniformity": jsonable(c4u) == ran["4c"]["uniformity"],
        "4d FC2": jsonable(d4["FC2"]) == ran["4d"]["FC2"],
    }
    print(same, flush=True)
    if not all(same.values()):
        raise SystemExit("a number outside EPG changed, so nothing is written")
    record = {
        "read": "EPG on the authors' Fourier phase, the amplitude and its floor unchanged",
        "4a": jsonable(a4["EPG"]),
        "4b": jsonable(b4["EPG"]),
        "4d": jsonable(d4["EPG"]),
        "sham_onsets": sham(sets["EPG"], a4, np.random.default_rng(s4.SEED + 2)),
        "outside_epg_identical": same,
    }
    (OUT / "step4_epg_fourier.json").write_text(json.dumps(record) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
