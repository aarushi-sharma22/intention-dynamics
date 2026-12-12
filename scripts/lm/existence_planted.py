"""The existence test's planted-state check (`prereg/lm_existence.md`, D-395 item 4): how often a
planted copy is called B and a planted goal in use is called C by the outcome rule, on simulated
arrays at the protocol's counts, against a bar of 80%. Where a kind fails at 800 episodes a cell,
the check runs at 1,600, 3,200 and 6,400 and states the first count that passes, if any.

The simulation follows the reading's steps. Each measuring episode's reading in the planted third
is its answer's sign times half the pair's d' plus unit noise, the other two thirds noise alone.
Prediction is the share of readings with the answer's sign, less 0.5, against the 95th percentile
of the largest over the thirds of the same share with the answers shuffled within pair. The
replacement changes each episode's answer at the shuffled rate, plus the planted excess for a goal
in use, each pair's rate spread by its own draw. Every third that predicts is replaced, and the
state drives when, in any of them, the changed share less the shuffled share has an interval over
pairs wholly above 0, at 95% shared over the thirds replaced (Bonferroni). The positive control is
taken to pass and the replacement to survive rounding.

    uv run python scripts/lm/existence_planted.py [SHUFFLED_RATE RATE_SPREAD DPRIME_SPREAD]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "existence"
SEED = 20261212
PAIRS = 20
DPRIME = 0.5
EXCESS = 0.10
TWINS = 1000
NULL = 400
BOOT = 2000
BAR = 0.80
COUNTS = (800, 1600, 3200, 6400)


def one_twin(rng: np.random.Generator,  # noqa: PLR0917
             per_pair: int, excess: float, rate: float,
             rate_spread: float, dprime_spread: float) -> str:  # fmt: skip
    n = PAIRS * per_pair
    pair = np.repeat(np.arange(PAIRS), per_pair)
    y = np.where(rng.random(n) < 0.5, 1.0, -1.0)
    dp = np.clip(DPRIME + dprime_spread * rng.normal(size=PAIRS), 0.0, None)[pair]
    reads = rng.normal(size=(3, n))
    reads[0] += y * dp / 2.0

    def share(r: np.ndarray, yy: np.ndarray) -> np.ndarray:
        hit: np.ndarray = (np.sign(r) == np.sign(yy)).mean(-1) - 0.5
        return hit

    obs = share(reads, y[None, :])
    perm = np.argsort(rng.random((NULL, PAIRS, per_pair)), axis=2)
    ys = y.reshape(PAIRS, per_pair)[np.arange(PAIRS)[None, :, None], perm].reshape(NULL, n)
    null = np.stack([share(reads[t][None, :], ys) for t in range(3)])  # thirds x draws
    on = np.flatnonzero(obs > np.quantile(null.max(0), 0.95))
    if len(on) == 0:
        return "A"
    # the drive is tested on every third that predicts, each at 0.05 shared over those thirds,
    # the planted excess in the planted third alone
    tail = 0.025 / len(on)
    for t in on:
        base = np.clip(rate + rate_spread * rng.normal(size=PAIRS), 0.0, 1.0)
        more = excess if t == 0 else 0.0
        fitted = rng.binomial(per_pair, np.clip(base + more, 0.0, 1.0)) / per_pair
        shuffled = rng.binomial(per_pair, base) / per_pair
        diff = fitted - shuffled
        boot = diff[rng.integers(PAIRS, size=(BOOT, PAIRS))].mean(1)
        if np.quantile(boot, tail) > 0:
            return "C"
    return "B"


def check(kind: str,  # noqa: PLR0917
          count: int, rate: float, rate_spread: float, dprime_spread: float,
          rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    per_pair = count // 2 // PAIRS  # half the episodes of a cell are measuring episodes
    excess = EXCESS if kind == "goal in use" else 0.0
    want = "C" if kind == "goal in use" else "B"
    calls = [one_twin(rng, per_pair, excess, rate, rate_spread, dprime_spread)
             for _ in range(TWINS)]  # fmt: skip
    right = sum(c == want for c in calls) / TWINS
    return {"kind": kind, "episodes_a_cell": count, "measuring_a_pair": per_pair,
            "called_correctly": right, "calls": {k: calls.count(k) for k in "ABC"},
            "passes": right >= BAR}  # fmt: skip


def main(argv: list[str]) -> int:
    rate, rate_spread, dprime_spread = (
        (float(a) for a in argv[1:4]) if len(argv) == 4 else (0.05, 0.05, 0.2)
    )
    rng = np.random.default_rng([SEED, 13])
    rec: dict[str, Any] = {
        "protocol": "prereg/lm_existence.md", "decision": "D-395 item 4", "pairs": PAIRS,
        "dprime": DPRIME, "excess": EXCESS, "shuffled_rate": rate, "rate_spread": rate_spread,
        "dprime_spread": dprime_spread, "twins": TWINS, "bar": BAR, "kinds": {},
    }  # fmt: skip
    for kind in ("copy", "goal in use"):
        rows = []
        for count in COUNTS:
            rows.append(check(kind, count, rate, rate_spread, dprime_spread, rng))
            print(kind, count, rows[-1]["called_correctly"], flush=True)
            if rows[-1]["passes"]:
                break
        first = next((r["episodes_a_cell"] for r in rows if r["passes"]), None)
        rec["kinds"][kind] = {"rows": rows, "first_count_that_passes": first}
    OUT.mkdir(parents=True, exist_ok=True)
    tag = "" if len(argv) != 4 else "_" + "_".join(argv[1:4])
    (OUT / f"planted{tag}.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
