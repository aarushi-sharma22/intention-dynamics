"""The compute estimate for Route B on the ten lowest-R Chen sessions, section 10 of
prereg-bio1-v2 (D-159, D-162, #171). Nothing is fitted.

Route B's cost follows the spikes it reads. v1's timed CPU fit (#115, the report
`reports/toy/route_b_timed_fit.md` on #115's branch) ran 50 epochs on each half of a two_wells
toy session at 100 cells, grid 16, C out of Adam's update: 988 s on 76 trials and 40,100 spikes,
about 19.8 s an epoch, alone. This script counts the spikes each session would give Route B
under two readings of which trials it fits, since D-159 names the sessions and the settings but
not the trials. Only spike times are read, of undisturbed trials and of the fit half, and no
outcome. It writes reports/bio/route_b_chen_estimate.md.

    uv run python scripts/bio/estimate_route_b_chen.py
"""

from __future__ import annotations

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.toy.cells import BASE_BIN_S

OUT = REPO_ROOT / "reports" / "bio" / "route_b_chen_estimate.md"
#: The ten standard-task sessions with the lowest R, as section 10 names them.
SESSIONS = (
    "BAYLORGC50_2018_12_07",
    "BAYLORGC95_2019_12_19",
    "BAYLORGC50_2018_12_13",
    "BAYLORGC87_2019_09_13",
    "BAYLORGC4_2018_03_21",
    "BAYLORGC86_2019_08_01",
    "BAYLORGC86_2019_07_31",
    "BAYLORGC86_2019_07_25",
    "BAYLORGC95_2019_12_16",
    "BAYLORGC86_2019_07_26",
)
ANCHOR_S, ANCHOR_EPOCHS, ANCHOR_SPIKES = 988.0, 50, 40_100  # v1's timed fit, one half
EPOCHS = 200  # D-162
SLOWDOWN = 1.76  # each of 3 fits at once against one alone, measured on v1's Route B fits
AT_ONCE = 3


def spikes(sid: str) -> dict[str, int]:
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    t = s.trials
    rows, _ = reading.chen_rows(s)
    inst = reading.instrument(s, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        raise ValueError(f"{sid}: {inst}")
    drift = rows[inst.others]
    window = analysis_set.base_counts(s, drift, t["t_go"][drift] - 0.6, 60, BASE_BIN_S)
    fit_rows, _ = chen.fit_half_rows(s, lock.listed(chen.DATASET, sid))
    off = chen.light_off(s)[fit_rows]
    bins = round(float(np.max(t["t_go"][fit_rows] - off)) / BASE_BIN_S)
    recovery = analysis_set.base_counts(s, fit_rows, off, bins, BASE_BIN_S)
    return {
        "units": len(s.units),
        "drift trials": int(drift.size),
        "drift spikes": int(window.sum()),
        "fit half": int(fit_rows.size),
        "recovery spikes": int(recovery.sum()),
    }


def hours(total_spikes: int) -> tuple[float, float]:
    """Hours for every fit run one at a time, and three at a time, at the anchor's rate."""
    per_spike = ANCHOR_S / ANCHOR_EPOCHS / ANCHOR_SPIKES
    alone = total_spikes * per_spike * EPOCHS / 3600
    return alone, alone * SLOWDOWN / AT_ONCE


def main() -> int:
    rows = {sid: spikes(sid) for sid in SESSIONS}
    drift = sum(r["drift spikes"] for r in rows.values())
    both = drift + sum(r["recovery spikes"] for r in rows.values())
    a_alone, a_three = hours(drift)
    b_alone, b_three = hours(both)
    lines = [
        "# Route B on Chen: the compute estimate",
        "",
        "Section 10 of prereg-bio1-v2 fits Route B after scoring, for the landscape only, on the "
        "ten "
        "standard-task sessions with the lowest R, under its v1 settings, a grid of 16, C held out "
        "of the fit, on the CPU, for 200 epochs with no stopping rule (D-159, D-162). Nothing is "
        "fitted here. Built by `scripts/bio/estimate_route_b_chen.py`.",
        "",
        "The rate comes from v1's timed CPU fit, 988 s for 50 epochs on one half of a two_wells "
        "toy "
        "session at 100 cells, 76 trials and 40,100 spikes, about 19.8 s an epoch alone "
        "(`reports/toy/route_b_timed_fit.md` on #115's branch), and three fits at once ran 1.76 "
        "times slower each. Route B's cost follows its spikes, so each session's count is scaled "
        "from it. The real sessions hold 96 to 239 units against the anchor's 100, and v1's "
        "likelihood passes grew faster than the spike count from 100 to 400 cells, so the "
        "estimate is a lower bound by up to about 1.4 at the largest sessions.",
        "",
        "D-159 names the sessions and the settings but not the trials Route B reads. Two readings:",
        "",
        "- A, as D-150's comparison read the toy: each session's undisturbed drift trials, the "
        "last "
        "600 ms of the delay, split in two halves as v1 fitted Route B.",
        "- B, the filter's fitting trials: A's trials and the fit half's recovery phases, from "
        "light off to the go cue.",
        "",
        "| session | units | drift trials | spikes, A | fit half | recovery spikes |",
        "|---|---|---|---|---|---|",
        *[
            f"| {sid} | {r['units']} | {r['drift trials']} | {r['drift spikes']:,} | "
            f"{r['fit half']} | {r['recovery spikes']:,} |"
            for sid, r in rows.items()
        ],
        "",
        "| reading | spikes | one at a time (h) | three at a time (h) |",
        "|---|---|---|---|",
        f"| A | {drift:,} | {a_alone:.1f} | {a_three:.1f} |",
        f"| B | {both:,} | {b_alone:.1f} | {b_three:.1f} |",
        "",
        "Either is over four hours, so the run is plugged in under the mains rule, under "
        "caffeinate, at most three fits at once, and spans a night. Aarushi chose reading A, "
        "the drift trials only, on 24 October (D-166).",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"wrote {OUT.relative_to(REPO_ROOT)}: A {a_three:.1f} h, B {b_three:.1f} h three at a time"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
