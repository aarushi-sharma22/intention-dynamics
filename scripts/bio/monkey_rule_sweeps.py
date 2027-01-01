"""Twin sweeps over the two values the monkey rules chose (D-506, points 1 and 4).

    uv run python scripts/bio/monkey_rule_sweeps.py

No file of the deposit is read. Both sweeps work from the published design alone, in noise units,
as `monkey_push_power.py` does, and ask whether the rule's call changes with the value chosen.

Point 1, the start of the windows that must each read the side across the wait in (a), swept over
0.2, 0.3, 0.4 and 0.5 s after the target's end. A pair's trials sit at plus or minus mu(t) along the
line, with the noise of one trial a window, half of it held through the trial and half fresh in each
window (SLOW, as in the push twins). A window passes when its share of trials told right, pooled
over W's 10 sessions, lies above the 95th percentile of that share with the sides dealt at random.
The call is that every window from the start to 1.25 s, the end of W's shorter delay, passes. Codes
planted: stable, mu the same in every window, and settling, mu rising as 1 - exp(-t / tau) from the
target's end with tau 0.1, 0.2 and 0.4 s, at a separation of the two targets' means at the go cue of
0.5, 1, 2 and 3 noise units, and no code at all.

Point 4, the margin within which W's two delays are called the same in (d) item 3, swept over 0.03,
0.05, 0.08 and 0.10, on the push twins' delay comparison at k of 0, 0.7, 1.35 and 3.38 per second.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_push_power as push

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "hold_drive_law"
SEED, RUNS, SESSIONS, SLOW, Z95 = 20261228, 2000, 10, 0.5, 1.6449
STARTS, END, STEP = (0.2, 0.3, 0.4, 0.5), 1.25, 0.1
MARGINS = (0.03, 0.05, 0.08, 0.10)


def readable(rng: np.random.Generator, gap: float, tau: float, n: int) -> dict[str, float]:
    """The share of sets in which every window from each start passes. ``gap`` is the distance
    between the two targets' means at the go cue in noise units, ``tau`` 0 for a stable code, and
    ``n`` the trials of the pair in a session."""
    starts = np.arange(0.0, END - STEP + 1e-9, STEP)
    mu = np.full(starts.size, gap / 2.0)
    if tau > 0:
        mu = mu * (1.0 - np.exp(-(starts + STEP / 2.0) / tau))
    held = np.sqrt(SLOW) * rng.standard_normal((RUNS, SESSIONS * n, 1))
    fresh = np.sqrt(1.0 - SLOW) * rng.standard_normal((RUNS, SESSIONS * n, starts.size))
    right = (mu + held + fresh > 0).mean(axis=1)  # runs x windows, the side signed to +
    passes = right > 0.5 + Z95 * 0.5 / np.sqrt(SESSIONS * n)
    out = {}
    for s in STARTS:
        keep = starts >= s - 1e-9
        out[f"{s:g}"] = float(passes[:, keep].all(axis=1).mean())
    return out


def same_or_not(rng: np.random.Generator, size: float, k: float, n: int) -> dict[str, Any]:
    """The calls of (d) item 3 at every margin, on the push twins' comparison of W's delays."""
    keep = [float(np.exp(-k * t)) for t in push.PULSE_TO_GO]
    est, half = zip(*(push.slope(*push.shifts(rng, size, s, n // 2)) for s in keep), strict=True)
    gap, width = est[0] - est[1], np.hypot(half[0], half[1])
    row: dict[str, Any] = {"trials_a_cell": n, "push_size": size, "k": k,
                           "difference_expected": keep[0] - keep[1],
                           "above_zero": float((gap - width > 0).mean()),
                           "half_width_median": float(np.median(width))}  # fmt: skip
    for m in MARGINS:
        same = (gap - width >= -m) & (gap + width <= m)
        row[f"same at {m:g}"] = float(same.mean())
        row[f"cannot tell at {m:g}"] = float((~same & ~(gap - width > 0)).mean())
    return row


def main() -> int:
    rng = np.random.default_rng(SEED)
    one = []
    for n in (24, 50):
        for gap in (0.0, 0.5, 1.0, 2.0, 3.0):
            for tau in (0.0, 0.1, 0.2, 0.4) if gap else (0.0,):
                got = readable(rng, gap, tau, n)
                one.append({"trials_a_pair_a_session": n, "gap": gap, "tau": tau, **got})
                print(json.dumps(one[-1]), flush=True)
    four = []
    for n in (12, 25):
        for size in (1.0, 2.0):
            for k in (0.0, 0.7, 1.35, 3.38):
                four.append(same_or_not(rng, size, k, n))
                print(json.dumps({a: round(b, 3) for a, b in four[-1].items()}), flush=True)
    rec = {"decision": "D-506, monkey rules points 1 and 4", "seed": SEED, "runs": RUNS,
           "point_1_window_start": one, "point_4_margin": four}  # fmt: skip
    (OUT / "monkey_rule_sweeps.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
