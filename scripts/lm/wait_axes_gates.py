"""How often each gate of the wait-axes spec passes, on simulated counts (request for D-457).

The spec is ``docs/lm/2026-12-17_wait_axes_spec.md``. This script loads no model, reads no data and
downloads nothing. It draws counts for 20 word pairs from stated truths, applies each gate as the
spec writes it, and reports the share of 2,000 draws that pass. Every interval is the 95% t
interval over the 20 pairs.

Run: ``python scripts/lm/wait_axes_gates.py OUT.json``
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]

PAIRS = 20
T19 = 2.0930240544  # two-sided 95% t quantile on 19 degrees of freedom
DRAWS = 2000
SEED = 20261217


def interval(per_pair: Array) -> tuple[Array, Array]:
    """Lower and upper ends over the last axis, the pairs."""
    mean = per_pair.mean(axis=-1)
    half = T19 * per_pair.std(axis=-1, ddof=1) / np.sqrt(per_pair.shape[-1])
    return mean - half, mean + half


def shares(rng: np.random.Generator, mean: float, spread: float, n: int) -> Array:
    """Observed share in each pair: a true share from a beta with this mean and spread between
    pairs, then ``n`` episodes. A spread of 0, or one the mean cannot hold, gives every pair the
    largest spread the mean allows short of 0 and 1."""
    size = (DRAWS, PAIRS)
    if spread <= 0 or mean <= 0 or mean >= 1:
        p = np.full(size, np.clip(mean, 0.0, 1.0))
    else:
        var = min(spread**2, 0.9 * mean * (1 - mean))
        k = mean * (1 - mean) / var - 1
        p = rng.beta(mean * k, (1 - mean) * k, size=size)
    return np.asarray(rng.binomial(n, p) / n, dtype=np.float64)


def pct(passed: npt.NDArray[np.bool_]) -> float:
    return round(100 * float(passed.mean()), 1)


def accuracy_gate(rng: np.random.Generator) -> list[dict[str, float]]:
    """Accuracy with the cue in view, lower end at or above 0.90."""
    out = []
    for spread in (0.03, 0.06):
        for truth in (0.90, 0.92, 0.93, 0.94, 0.95, 0.97):
            row: dict[str, float] = {"truth": truth, "pair_spread": spread}
            for n in (800, 1600):
                lo, _ = interval(shares(rng, truth, spread, n // PAIRS))
                row[f"pass_{n}"] = pct(lo >= 0.90)
            out.append(row)
    return out


def margin_gate(rng: np.random.Generator) -> list[dict[str, float]]:
    """Margin under the block, lower end at or above 0.10."""
    out = []
    for truth in (0.0, 0.10, 0.13, 0.15, 0.20, 0.30):
        row: dict[str, float] = {"truth": truth, "pair_spread": 0.05}
        for n in (800, 1600, 3200):
            lo, _ = interval(shares(rng, 0.5 + truth, 0.05, n // PAIRS) - 0.5)
            row[f"pass_{n}"] = pct(lo >= 0.10)
        out.append(row)
    return out


def leak_check(rng: np.random.Generator) -> list[dict[str, float]]:
    """The classifier on the written words. ``loose``: the interval's lower end is not above 0.5.
    ``tight``: also its upper end is at or below 0.55."""
    out = []
    for truth in (0.0, 0.02, 0.05, 0.10):
        row: dict[str, float] = {"leak": truth}
        for n in (800, 1600, 3200):
            spread = 0.0 if truth == 0 else 0.03
            lo, hi = interval(shares(rng, 0.5 + truth, spread, n // PAIRS))
            row[f"loose_{n}"] = pct(lo <= 0.5)
            row[f"tight_{n}"] = pct((lo <= 0.5) & (hi <= 0.55))
        out.append(row)
    return out


def return_gate(rng: np.random.Generator) -> list[dict[str, float | str]]:
    """The stable-set gate. ``left`` is the share of the push still there at the band's last layer
    and ``held`` the share of the options' own gap still there, both in lens units. The push is
    read on the same episodes with and without it, so its noise is the part that differs between
    the two passes, ``noise`` in push sizes. The gap is read between episodes, at ``gap`` spreads.
    It passes when the upper end of left less 0.5 is below 0, toward the other option and away from
    it, and the lower end of held less 0.5 is above 0."""
    n = 40
    truths = {
        "stable set, push gone": (0.0, 1.0),
        "stable set, a quarter left": (0.25, 1.0),
        "push half gone": (0.5, 1.0),
        "push carried on": (1.0, 1.0),
        "both fade": (0.25, 0.25),
        "both half gone": (0.5, 0.5),
    }
    out: list[dict[str, float | str]] = []
    for name, (left, held) in truths.items():
        for gap in (0.5, 1.0, 2.0):
            row: dict[str, float | str] = {"truth": name, "gap_in_spreads": gap}
            for between, noise in ((0.2, 1.0), (0.4, 2.0)):
                ok = np.ones(DRAWS, dtype=bool)
                for _ in range(2):  # toward and away
                    r = rng.normal(left, between, (DRAWS, PAIRS))
                    r = r + rng.normal(0, noise / np.sqrt(n), (DRAWS, PAIRS))
                    ok &= interval(r - 0.5)[1] < 0
                se = 2 / np.sqrt(n)  # two options, n/2 episodes each, spread 1
                start = gap * rng.normal(1, 0.2, (DRAWS, PAIRS))
                first = start + rng.normal(0, se, (DRAWS, PAIRS))
                last = held * start + rng.normal(0, se, (DRAWS, PAIRS))
                ok &= interval(last - 0.5 * first)[0] > 0
                row[f"pass_spread{between}_noise{noise}"] = pct(ok)
            out.append(row)
    return out


def push_gate(rng: np.random.Generator) -> list[dict[str, float]]:
    """Answers that follow the push less those that follow a random one of the same size: at least
    20 points, the interval above zero."""
    out = []
    for truth in (0.0, 0.10, 0.20, 0.25, 0.30, 0.40):
        row: dict[str, float] = {"share_moved": truth}
        for spread in (0.05, 0.15):
            diff = shares(rng, 0.02 + truth, spread, 40) - shares(rng, 0.02, 0.01, 40)
            lo, _ = interval(diff)
            row[f"pass_spread{spread}"] = pct((diff.mean(axis=-1) >= 0.20) & (lo > 0))
        out.append(row)
    return out


def removal_gate(rng: np.random.Generator) -> list[dict[str, float]]:
    """Drive share, the loss under the removal less the loss under a random one over the margin,
    lower end above zero. Undisturbed accuracy 0.95 with the cue in view, or a smaller margin."""
    out = []
    for margin in (0.10, 0.20, 0.45):
        for drive in (0.0, 0.10, 0.20, 0.30):
            row: dict[str, float] = {"margin": margin, "drive": drive}
            for n in (800, 1600, 3200):
                p1 = shares(rng, 0.5 + margin * (1 - drive), 0.04, n // PAIRS)
                p0 = shares(rng, 0.5 + margin, 0.04, n // PAIRS)
                row[f"pass_{n}"] = pct(interval(p0 - p1)[0] > 0)
            out.append(row)
    return out


def ceiling_gate(rng: np.random.Generator) -> list[dict[str, float]]:
    """No ceiling: the margin at the longest wait keeps at least half of the margin at the
    shortest. It passes when the lower end of long less half of short is above zero."""
    out = []
    for short in (0.10, 0.15, 0.20, 0.30, 0.45):
        for kept in (1.0, 0.75, 0.5, 0.0):
            row: dict[str, float] = {"short_margin": short, "kept": kept}
            for n in (800, 1600):
                a = shares(rng, 0.5 + short, 0.05, n // PAIRS) - 0.5
                b = shares(rng, 0.5 + short * kept, 0.05, n // PAIRS) - 0.5
                row[f"pass_{n}"] = pct(interval(b - 0.5 * a)[0] > 0)
            out.append(row)
    return out


# two-sided 95% t quantiles by the number of pairs kept, from 15 to 20
T_BY_PAIRS = np.array([2.1448, 2.1314, 2.1199, 2.1098, 2.1009, 2.0930])


def choice_gates(rng: np.random.Generator) -> list[dict[str, float | str]]:
    """The free-choice variant: are both words chosen often enough, and does the reading tell which.

    A cell is one pair in one word order. It is kept if the rarer word is chosen at least 5 times,
    a pair is kept if it has a kept cell, and 15 pairs are needed. The reading is judged by the hit
    rate averaged over the two choices, less one half, with its lower end at or above 0.10.
    """
    out: list[dict[str, float | str]] = []
    for name, beta in (("mild", 4.0), ("strong", 1.0), ("extreme", 0.3)):
        for hit in (0.5, 0.6, 0.65, 0.7, 0.8):
            row: dict[str, float | str] = {"preference": name, "hit_rate": hit}
            for episodes in (800, 1600):
                cell = episodes // (2 * PAIRS)
                taste = rng.beta(beta, beta, size=(DRAWS, PAIRS, 2))
                first = rng.binomial(cell, taste)
                second = cell - first
                kept = np.minimum(first, second) >= 5
                rate = np.clip(rng.normal(hit, 0.05, size=(DRAWS, PAIRS, 1)), 0.0, 1.0)
                hits_first = rng.binomial(first, rate) / np.maximum(first, 1)
                hits_second = rng.binomial(second, rate) / np.maximum(second, 1)
                excess = (hits_first + hits_second) / 2 - 0.5
                cells = kept.sum(axis=2)
                per_pair = np.where(kept, excess, 0.0).sum(axis=2) / np.maximum(cells, 1)
                use = cells > 0
                count = use.sum(axis=1)
                enough = count >= 15
                mean = np.where(use, per_pair, 0.0).sum(axis=1) / np.maximum(count, 1)
                square = np.where(use, (per_pair - mean[:, None]) ** 2, 0.0).sum(axis=1)
                sem = np.sqrt(square / np.maximum(count - 1, 1) / np.maximum(count, 1))
                low = mean - T_BY_PAIRS[np.clip(count, 15, 20) - 15] * sem
                row[f"enough_pairs_{episodes}"] = pct(enough)
                row[f"pass_{episodes}"] = pct(enough & (low >= 0.10))
            out.append(row)
    return out


def main(out: Path) -> None:
    rng = np.random.default_rng(SEED)
    gates: dict[str, Sequence[Mapping[str, float | str]]] = {
        "accuracy": accuracy_gate(rng),
        "margin": margin_gate(rng),
        "leak": leak_check(rng),
        "return": return_gate(rng),
        "push": push_gate(rng),
        "removal": removal_gate(rng),
        "ceiling": ceiling_gate(rng),
        "choice": choice_gates(rng),
    }
    record = {"seed": SEED, "draws": DRAWS, "pairs": PAIRS, "percent_passing": gates}
    out.write_text(json.dumps(record, indent=1) + "\n")
    for name, rows in gates.items():
        print(name)
        for row in rows:
            print("  ", row)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
