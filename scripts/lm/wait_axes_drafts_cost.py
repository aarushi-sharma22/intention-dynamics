"""The arithmetic behind the drafts of Part 5b and Part 2b (D-497). No model is loaded. A GB is
10^9 bytes throughout.

Every time is scaled from one measured on the Mac. What is assumed and not measured is named in
`ASSUMED`. The prices are those read on the two public pages at 12:20 UTC on 20 December 2026.

    uv run python scripts/lm/wait_axes_drafts_cost.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

OUT = Path(__file__).resolve().parents[2] / "reports" / "lm" / "wait_axes" / "drafts_cost.json"

ASSUMED = {
    "backward pass, in forward passes": [1.0, 2.0],
    "A100 over the Mac": 15,
    "H100 SXM over the Mac": 25,
    "A10, A40 and A6000 over the Mac": 6,
    "minutes to start a machine, install and download": 30,
    "minutes to check the model and the masks on the card": 5,
    "minutes to bring the results back": 5,
}

# Huginn, from its configuration.
WIDTH, MLP, VOCAB, HEADS = 5280, 17920, 65536, 55
LAYER = WIDTH * 3 * WIDTH + WIDTH**2 + WIDTH * 2 * MLP + MLP * WIDTH
PARAMETERS = VOCAB * WIDTH + 8 * LAYER + 2 * WIDTH * WIDTH
RANK, BATCH, TOKENS = 16, 8, 65
GATE2_S, PASS_LAYERS = 5382.1 / 1600, 2 + 4 * 32 + 2
AFTER_CUT = 0.47
LOAD, GRAD_LOAD, MEAN_WAIT, LONG_WAIT = 16, 8, 10, 16

# The published price an hour, the card's memory, and which speed above it is given.
CARDS = {
    "Lambda A100 SXM 40 GB": (1.99, 15),
    "Lambda A6000 48 GB": (1.09, 6),
    "Runpod RTX A6000 48 GB": (0.69, 6),
    "Lambda H100 SXM 80 GB": (4.89, 25),
}
PARAMS_9B_OVER_2B = 9241705984 / 2614341888

# Minutes on the Mac in gemma-2-2b-it. True where the minutes were measured.
FIRST = [
    ("free choice, gate 1: the writing and the first word past markup", 19 + 15.7, True),
    ("free choice, gate 2: enough pairs", 0.1, True),
    ("free choice, gate 3: the leak check", 10, False),
    ("free choice, gate 4: the early reading, tier 1", 5, False),
    ("instructed, gate 1: the open arm written and scored", 18 + 20, True),
    ("instructed, gates 2 and 3: the handover arm written, the leak check and the margin",
     18 + 10 + 20, False),
    ("instructed, gate 4: tier 1", 5, False),
]  # fmt: skip
SECOND = [
    ("free choice, the hidden arm", 10, False),
    ("free choice, tiers 2 to 4", 80, False),
    ("free choice, the sampled repeat", 19 + 15.7, True),
    ("instructed, tiers 2 to 4", 80, False),
    ("instructed, the other three arms", 3 * 38, False),
    ("instructed, the sampled repeat", 19.9 + 16, True),
]


def huginn() -> dict[str, Any]:
    layer_s = GATE2_S / PASS_LAYERS
    lora = RANK * ((WIDTH + 3 * WIDTH) + 2 * WIDTH + (WIDTH + 2 * MLP) + (MLP + WIDTH)) * 8
    # What one token leaves behind in one layer for the backward pass, in bytes. The norms run in
    # 32 bits, the rest in 16.
    norms = 4 * 2 * WIDTH * 4
    attention = 2 * (WIDTH + 3 * WIDTH + WIDTH) + 4 * 2 * WIDTH
    feedforward = 2 * (WIDTH + 4 * MLP)
    kept = (norms + attention + feedforward) * TOKENS * BATCH / 1e9
    memory = {
        "weights by count": PARAMETERS * 2 / 1e9,
        "weights as loaded on the Mac, measured": 8.23,
        "the low-rank weights, their gradients and the optimiser": lora * 4 * 4 / 1e9,
        "one iteration of the block, kept for the backward pass": 4 * kept,
        "the first two and the last two layers": (2 + 2 * AFTER_CUT) * kept,
        "the state at each iteration": (GRAD_LOAD + LONG_WAIT) * TOKENS * BATCH * WIDTH * 2 / 1e9,
        "working room, assumed": 0.5,
    }
    added = sum(list(memory.values())[2:])
    forward = 2 + 4 * LOAD + (4 * MEAN_WAIT + 2) * AFTER_CUT
    again = 4 * GRAD_LOAD + 4 * MEAN_WAIT * AFTER_CUT
    through = 2 + again + 2 * AFTER_CUT
    per = [(forward + again + b * through) * layer_s for b in (1.0, 2.0)]
    mid = sum(per) / 2
    check_s = 240 * forward * layer_s / 2000  # a stop check of 240 episodes every 2,000
    counts = (2000, 4000, 12000, 24000)
    hours = {str(n): [round((x + check_s) * n / 3600, 1) for x in (*per, mid)] for n in counts}
    rented = {
        name: {str(n): [round((mid + check_s) * n / 3600 / speed + 2 / 3, 2),
                        round(((mid + check_s) * n / 3600 / speed + 2 / 3) * price, 2)]
               for n in (4000, 12000, 24000)}
        for name, (price, speed) in CARDS.items()
    }  # fmt: skip
    to_64 = (2 + 4 * LOAD + (4 * 48 + 2 * 5) * AFTER_CUT) * layer_s * 1600 / 3600
    pushes = 800 * 22 * (4 * 16 + 2) * AFTER_CUT * layer_s / 3600
    return {
        "parameters": PARAMETERS,
        "low_rank_parameters": lora,
        "memory_gb": {k: round(v, 2) for k, v in memory.items()},
        "peak_gb_batch_8": round(8.23 + added, 1),
        "peak_gb_batch_4": round(8.23 + memory["working room, assumed"]
                                 + memory["the low-rank weights, their gradients and the optimiser"]
                                 + (added - 0.5 - lora * 16 / 1e9) / 2, 1),
        "peak_gb_without_recomputing": round(
            8.23 + added + 4 * kept * (GRAD_LOAD - 1 + LONG_WAIT * AFTER_CUT), 1),
        "seconds_a_layer_an_episode": round(layer_s, 4),
        "seconds_an_episode": [round(x, 2) for x in (*per, mid)],
        "hours_low_high_mid_with_checks": hours,
        "minutes_a_check": round(check_s * 2000 / 60, 1),
        "rented_hours_and_dollars": rented,
        "gate_2_hours_measured": round(5382.1 / 3600, 2),
        "gate_3_to_64_hours": round(to_64, 2),
        "gate_4_hours_at_most": round(pushes, 2),
    }  # fmt: skip


def gemma() -> dict[str, Any]:
    fixed = sum(v for k, v in ASSUMED.items() if k.startswith("minutes"))  # type: ignore[misc]
    out: dict[str, Any] = {
        "parameters_over_2b": round(PARAMS_9B_OVER_2B, 2),
        "fixed_minutes": fixed,
        "measured_on_the_2b": {n: ok for n, _, ok in FIRST + SECOND},
    }
    for name, (price, speed) in CARDS.items():
        row: dict[str, Any] = {}
        for label, steps in (("first", FIRST), ("second", SECOND)):
            mins = {n: m * PARAMS_9B_OVER_2B / speed for n, m, _ in steps}
            work = sum(mins.values())
            row[label] = {
                "steps_minutes_and_dollars": {
                    n: [round(x, 1), round(x / 60 * price, 2)] for n, x in mins.items()
                },
                "fixed_dollars": round(fixed / 60 * price, 2),
                "hours_low_mid_high": [round((fixed + work * f) / 60, 2) for f in (0.5, 1, 2)],
                "dollars_low_mid_high": [
                    round((fixed + work * f) / 60 * price, 2) for f in (0.5, 1, 2)
                ],
            }
        out[name] = {"price": price, "speed": speed, **row}
    kv = 42 * 2 * 8 * 256 * 2
    out["memory_gb"] = {
        "weights": round(9241705984 * 2 / 1e9, 2),
        "a token in the cache": kv / 1e9,
        "40 texts of 300 tokens": round(40 * 300 * kv / 1e9, 2),
        "16 texts of 300 tokens": round(16 * 300 * kv / 1e9, 2),
    }
    return out


def main() -> int:
    rec = {"decision": "D-497", "assumed_not_measured": ASSUMED, "part_5b": huginn(),
           "part_2b": gemma()}  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
