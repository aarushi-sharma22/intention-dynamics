"""What the push test on Soldado-Magraner 2025 could see, from the design alone (D-494 item 5).

    uv run python scripts/bio/monkey_push_power.py

No file of the deposit is read. The sessions, patterns, targets and trial counts are those of the
paper's public pages. Positions are in noise units, the spread of one trial about its target's mean.
A push moves the state by a fixed amount in each cell, a session with one pattern and one target,
along two axes. The share left is the slope of the late shift on the early one, with the early shift
of half the trials as the instrument for the other half, so that noise in the early shift does not
pull the slope down. Its interval leaves one session out at a time.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "hold_drive_law"
SESSIONS, PATTERNS, TARGETS = 10, 3, 4
PULSE_TO_GO = (0.60, 0.90)  # s from the pulse's end to the go cue, Monkey W's two delays
T9 = 2.262  # the 97.5th percentile of t with 9 degrees of freedom
RUNS, SLOW = 2000, 0.5


def shifts(rng: np.random.Generator, size: float, left: float, n: int) -> tuple[np.ndarray, ...]:
    """Early and late shifts of the two halves (runs x sessions x cells x 2 halves). ``n`` trials a
    cell are split in two. The control trials of a target are shared by its patterns."""
    shape = (RUNS, SESSIONS, PATTERNS, TARGETS, 2)
    push = size * rng.standard_normal((*shape, 1))
    m = n / 2

    def noise() -> tuple[np.ndarray, np.ndarray]:
        out = []
        for s in (shape, (RUNS, SESSIONS, 1, TARGETS, 2)):
            slow = rng.standard_normal((*s, 2)) * np.sqrt(SLOW)
            fast = [rng.standard_normal((*s, 2)) * np.sqrt(1 - SLOW) for _ in range(2)]
            out.append([(slow + f) / np.sqrt(m) for f in fast])
        return out[0][0] - out[1][0], out[0][1] - out[1][1]

    e, la = noise()
    flat = (RUNS, SESSIONS, -1, 2)
    return (push + e).reshape(flat), (left * push + la).reshape(flat)


def slope(early: np.ndarray, late: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The slope by the two halves as each other's instrument, and its interval's half-width."""
    num = (late[..., 0] * early[..., 1] + late[..., 1] * early[..., 0]).sum(2)  # runs x sessions
    den = 2 * (early[..., 0] * early[..., 1]).sum(2)
    out = (num.sum(1, keepdims=True) - num) / (den.sum(1, keepdims=True) - den)
    se = np.sqrt((SESSIONS - 1) / SESSIONS * ((out - out.mean(1, keepdims=True)) ** 2).sum(1))
    return num.sum(1) / den.sum(1), T9 * se


def main() -> int:
    rng = np.random.default_rng(20261224)
    rec: dict[str, object] = {"decision": "D-494 item 5", "runs": RUNS, "seed": 20261224,
                              "sessions": SESSIONS, "slow_share_of_noise": SLOW}  # fmt: skip
    rows = []
    for n in (12, 25):
        for size in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
            row: dict[str, float] = {"trials_a_cell": n, "push_size": size}
            for left, name in ((0.13, "returns"), (0.5, "half"), (1.0, "carried")):
                e, la = shifts(rng, size, left, n)
                est, half = slope(e, la)
                row[f"{name}: called returned"] = float((est + half < 0.5).mean())
                row[f"{name}: called carried"] = float((est - half > 0.5).mean())
                if name == "half":
                    a, b = e[..., 0].reshape(RUNS, -1), e[..., 1].reshape(RUNS, -1)
                    r = [np.corrcoef(x, y)[0, 1] for x, y in zip(a, b, strict=True)]
                    row["agreement of two halves"] = float(np.mean(r))
            rows.append(row)
            print({k: round(v, 2) for k, v in row.items()}, flush=True)
    rec["share_left"] = rows
    early = []
    for n in (12, 25):
        for size in (1.0, 2.0):
            for k in (0.0, 0.7, 1.35, 3.38):
                keep = [float(np.exp(-k * t)) for t in PULSE_TO_GO]
                est, half = zip(*(slope(*shifts(rng, size, s, n // 2)) for s in keep), strict=True)
                gap, width = est[0] - est[1], np.hypot(half[0], half[1])
                early.append({"trials_a_cell": n, "push_size": size, "k": k,
                              "difference_expected": keep[0] - keep[1],
                              "seen_above_zero": float((gap - width > 0).mean()),
                              "half_width": float(np.median(width))})  # fmt: skip
                print({a: round(b, 2) for a, b in early[-1].items()}, flush=True)
    rec["earlier_push_undone_more"] = early
    (OUT / "monkey_push_power.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
