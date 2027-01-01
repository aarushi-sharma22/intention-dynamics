"""Mante 2013: a drift control beside (e) on the read half (D-518, its window as Claude suggested,
waiting for her word before it runs).

    uv run python scripts/bio/mante_drift.py run ZIP

(e)'s position and choice are taken as `scripts/bio/mante_read.py` takes them, each about its
cell's mean, on (e)'s trials in the order of the files' trial numbers. The positions are then
dealt within windows of 20 consecutive (e) trials of the group, the last window holding the
remainder, 400 times with seed 20270105. A slow drift that moves the choice bias and the units'
rates together stays in each dealt slope, and a link from trial to trial does not. The 95th
percentile of the mean over blocks of the dealt slopes is the drift-preserving line. It is a control
beside (e), not a test. If A's slope is below it, (e)'s pass carries the flag "not separated from
within-session drift". The record is `reports/bio/mante2013/drift.json`.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mante_read as mr
import mante_twins as mt

OUT = mr.OUT
SEED = 20270105
WINDOW_TRIALS = 20
DEALS = 400
Array = npt.NDArray[np.float64]


def deal_in_windows(x: Array, rng: np.random.Generator, size: int = WINDOW_TRIALS) -> Array:
    """x dealt among the trials of each window of `size` consecutive trials."""
    out = x.copy()
    for start in range(0, x.size, size):
        idx = np.arange(start, min(start + size, x.size))
        out[idx] = x[idx[rng.permutation(idx.size)]]
    return out


def group_slopes(xc: Array, yc: Array, rng: np.random.Generator) -> tuple[float, Array]:
    """The slope of the choice on the position, and its 400 values with the positions dealt."""
    ss = float(xc @ xc)
    dealt = np.array([float(deal_in_windows(xc, rng) @ yc) / ss for _ in range(DEALS)])
    return float(xc @ yc) / ss, dealt


def run(zip_path: str) -> int:
    t0 = time.time()
    by_monkey = mt.groups(zip_path)
    counts = mr.read_counts(zip_path)
    rec: dict[str, Any] = {"window_trials": WINDOW_TRIALS, "deals": DEALS, "seed": SEED,
                           "monkeys": {}}  # fmt: skip
    for mi, (monkey, gs) in enumerate(sorted(by_monkey.items())):
        p = mt.shares(gs)
        mu_of = {k: float(stats.norm.ppf(np.clip(v, 0.005, 0.995))) for k, v in p.items()}
        blocks: dict[str, list[tuple[float, Array]]] = {}
        for si, g in enumerate(gs):
            r = counts[monkey][si]
            if g["units"] < mr.MIN_UNITS or r is None:
                continue
            parts = mr.centred_e(mt.Group(g, mu_of, si), g, r)
            if parts is None:
                continue
            slope, dealt = group_slopes(*parts, np.random.default_rng([SEED, mi, si]))
            blocks.setdefault(g["block"], []).append((slope, dealt))
        e = np.array([np.mean([s for s, _ in v]) for v in blocks.values()])
        dealt_means = np.array([np.mean([d for _, d in v], axis=0) for v in blocks.values()])
        line = float(np.percentile(dealt_means.mean(axis=0), mt.LEVEL))
        rec["monkeys"][monkey] = {
            "blocks": int(e.size),
            "e_slope": float(e.mean()),
            "drift_line": line,
            "dealt_mean": float(dealt_means.mean()),
            "below_the_line": bool(e.mean() < line),
        }
        print(monkey, rec["monkeys"][monkey], f"{time.time() - t0:.0f} s", flush=True)
    rec["seconds"] = round(time.time() - t0)
    (OUT / "drift.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(sys.argv[2]))
