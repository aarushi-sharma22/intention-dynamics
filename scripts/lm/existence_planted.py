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
    uv run python scripts/lm/existence_planted.py margin   # D-406 item 2
    uv run python scripts/lm/existence_planted.py margin-counts   # D-412 item 4

The margin check (D-405 item 2, D-406 item 2) asks whether 0.3 of each model's phase 0 margin, the
cue-blocked accuracy less 0.5, can be found as a drive at 80% power: twins of a planted goal in use
whose drive is that share at 800 episodes a cell, and over a grid of drives the smallest margin
whose 0.3 is found. No replacement has run, so the twins use the registered shuffled rate of 0.05,
the lowest registered, where power is highest.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence as run
import existence_read as rd

from intention.lm import decode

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
#: D-405 item 2: a drive share is found where 0.3 of the model's margin is found as a drive.
MARGIN_SHARE = 0.3
MARGIN_GRID = (0.01, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12)
#: D-412 item 4: the counts a cell at which the margin twins are run, the largest the registered
#: run may use.
MARGIN_COUNTS = (800, 1600, 3200)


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


def _found(drive: float, rng: np.random.Generator, count: int = 800) -> dict[str, Any]:
    """How many of TWINS twins of a goal in use with this drive, at ``count`` episodes a cell and
    the registered rates, are called C, with its interval."""
    calls = [one_twin(rng, count // 2 // PAIRS, drive, 0.05, 0.05, 0.2) for _ in range(TWINS)]
    found = calls.count("C")
    lo, hi = decode.clopper_pearson(found, TWINS)
    return {"drive": drive, "episodes_a_cell": count, "found": found, "twins": TWINS,
            "interval": [lo, hi], "calls": {k: calls.count(k) for k in "ABC"},
            "meets": found >= BAR * TWINS}  # fmt: skip


def readable_count(margin: float) -> dict[str, Any]:
    """D-412 item 4: the smallest of MARGIN_COUNTS at which 0.3 of this margin is found as a drive
    in at least 80% of the twins, None where no count up to the largest does, with each count's
    twins. The draws are fixed by the margin, so the answer can be made again."""
    rng = np.random.default_rng([SEED, 16, round(margin * 1e6)])
    rows = []
    for count in MARGIN_COUNTS:
        rows.append(_found(MARGIN_SHARE * margin, rng, count))
        if rows[-1]["meets"]:
            break
    first = rows[-1]["episodes_a_cell"] if rows[-1]["meets"] else None
    return {"margin": margin, "count": first, "twins_by_count": rows}


def margin_counts() -> int:
    """D-412 item 4: the margin twins of D-406 item 2 at each of MARGIN_COUNTS, for each model's
    margin and over the grid of drives, with the smallest margin on the grid that meets the bar at
    each count."""
    rng = np.random.default_rng([SEED, 15])
    rec: dict[str, Any] = {"decision": "D-412 item 4", "share_of_margin": MARGIN_SHARE,
                           "counts": list(MARGIN_COUNTS), "shuffled_rate": 0.05,
                           "rate_spread": 0.05, "dprime": DPRIME, "dprime_spread": 0.2,
                           "bar": BAR, "models": {}, "grid": {}, "smallest": {}}  # fmt: skip
    margins = {}
    for name in run.MODELS:
        d = run.DATA / name
        margins[name] = rd.phase0(run._meta(d), d, None)["carried_through_the_gap"]
    for count in MARGIN_COUNTS:
        for name, m in margins.items():
            row = _found(MARGIN_SHARE * m["value"], rng, count)
            rec["models"].setdefault(name, {"margin": m, "by_count": {}})
            rec["models"][name]["by_count"][str(count)] = {**row, "readable": row["meets"]}
            print(count, name, row["found"], flush=True)
        grid = [{"margin": dr / MARGIN_SHARE, **_found(dr, rng, count)} for dr in MARGIN_GRID]
        rec["grid"][str(count)] = grid
        rec["smallest"][str(count)] = next((g["margin"] for g in grid if g["meets"]), None)
        print(count, "grid", [g["found"] for g in grid], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "margin_counts.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


def margin() -> int:
    """D-406 item 2: each model's margin carried through the gap, whether 0.3 of it is found as a
    drive at 80% power, and the smallest margin over a grid of drives for which it is."""
    rng = np.random.default_rng([SEED, 14])
    rec: dict[str, Any] = {"decision": "D-406 item 2", "share_of_margin": MARGIN_SHARE,
                           "episodes_a_cell": 800, "shuffled_rate": 0.05, "rate_spread": 0.05,
                           "dprime": DPRIME, "dprime_spread": 0.2, "bar": BAR, "models": {},
                           "grid": []}  # fmt: skip
    for name in run.MODELS:
        d = run.DATA / name
        p0 = rd.phase0(run._meta(d), d, None)
        m = p0["carried_through_the_gap"]
        row = _found(MARGIN_SHARE * m["value"], rng)
        rec["models"][name] = {"margin": m, **row, "readable": row["meets"]}
        print(name, round(m["value"], 4), row["found"], flush=True)
    for drive in MARGIN_GRID:
        rec["grid"].append({"margin": drive / MARGIN_SHARE, **_found(drive, rng)})
        print("drive", drive, rec["grid"][-1]["found"], flush=True)
    first = next((g["margin"] for g in rec["grid"] if g["meets"]), None)
    rec["smallest_margin_on_the_grid_that_meets_it"] = first
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "margin.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["margin"]:
        return margin()
    if argv[1:] == ["margin-counts"]:
        return margin_counts()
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
