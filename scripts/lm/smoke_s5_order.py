"""S5 split by option order (D-315), described only, from S5's saved readouts with no new runs.

Every S5 cell is split by whether the word the added line names is listed first or second among the
cue's two options, "{first} or {second}". The countermand, quoted and bare forms name the other
word, and the same-word correction names the instructed word. Each half gives the share answering
the other word, with an interval over resampled pairs. The unchanged episodes are split the same way
by whether the other word is listed first, as a reference. The record also counts how option order
fell across S2's 400 episodes, overall, by pair and by instructed word.

    uv run python scripts/lm/smoke_s5_order.py   # reports/lm/smoke/s5_order_256.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_s5 as s5
import smoke_twins as tw

from intention.lm import decode

STREAM = 8  # the intervals' seed is [S5's seed, 8, cell]


def model(name: str) -> dict[str, Any]:
    meta = json.loads((tw.DATA / f"s2r_{name}_{s5.GAP}.json").read_text(encoding="utf-8"))
    s3 = json.loads((tw.DATA / f"s3_{name}_{s5.GAP}" / "meta.json").read_text(encoding="utf-8"))
    pairs = np.asarray(meta["pairs"])
    orders = [tuple(o) for o in meta["orders"]]
    chosen = list(meta["chosen"])
    words = [tuple(p.split("/")) for p in pairs]
    other = [w[1] if c == w[0] else w[0] for w, c in zip(words, chosen, strict=True)]
    reads = np.load(s5.cdir(name) / "readout.npy")
    answers_other = (reads[:, :, 0] < 0).astype(float)
    base_other = (np.array(s3["unmasked_diffs"][: s3["episodes"]]) < 0).astype(float)
    n = len(pairs)
    assert reads.shape[0] == n == len(orders) == len(base_other)
    other_first = np.array([o[0] == w for o, w in zip(orders, other, strict=True)])

    def half(x: np.ndarray, sel: np.ndarray, tag: int) -> dict[str, Any]:
        rng = np.random.default_rng([s5.SEED, STREAM, tag])
        return {"episodes": int(sel.sum()), "answers_other_word": float(x[sel].mean()),
                "interval": decode.family_interval(x[sel], list(pairs[sel]), rng)}  # fmt: skip

    cells: dict[str, Any] = {}
    for c, (form, f) in enumerate(s5.CONDS):
        named_first = ~other_first if form == "same_word" else other_first
        cells[f"{form}, {int(f * 100)}%"] = {
            "named_word": "instructed" if form == "same_word" else "other",
            "named_word_listed_first": half(answers_other[:, c], named_first, 2 * c),
            "named_word_listed_second": half(answers_other[:, c], ~named_first, 2 * c + 1),
        }
    by_pair = {
        p: {"instructed_listed_first": int(sum(1 for k in np.flatnonzero(pairs == p)
                                               if orders[k][0] == chosen[k])),
            "episodes": int((pairs == p).sum())}
        for p in sorted(set(pairs.tolist()))
    }  # fmt: skip
    by_word = {}
    for w in sorted(set(chosen)):
        ks = [k for k in range(n) if chosen[k] == w]
        by_word[w] = {"instructed": len(ks),
                      "listed_first": sum(1 for k in ks if orders[k][0] == w)}  # fmt: skip
    return {
        "model": name,
        "episodes": n,
        "balance": {
            "instructed_listed_first": int(
                sum(o[0] == c for o, c in zip(orders, chosen, strict=True))
            ),
            "by_pair": by_pair,
            "by_instructed_word": by_word,
        },
        "unchanged": {
            "other_word_listed_first": half(base_other, other_first, 100),
            "other_word_listed_second": half(base_other, ~other_first, 101),
        },
        "cells": cells,
    }


def main() -> int:
    rec = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-314", "D-315"],
        "label": "described only, post hoc, from S5's saved readouts with no new runs, its "
                 "intervals set by the 10 development pairs",
        "split": "whether the word the added line names is listed first or second among the cue's "
                 "two options",
        "gap": s5.GAP,
        "models": {name: model(name) for name in s5.MODELS},
    }  # fmt: skip
    out = s5.OUT / f"s5_order_{s5.GAP}.json"
    out.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print("written", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
