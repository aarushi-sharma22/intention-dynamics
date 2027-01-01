"""Simulated pass rates of the bars for the runs with noise (D-466 item 3, D-467, D-468). No model
runs and no data file is opened beyond the recorded result of Part 1's second version, which sets
the numbers the twins are drawn from.

    uv run python scripts/lm/noise_runs_sim.py

Run B adds state noise at every layer of Part 1's band. Run C adds it to Mamba's state at every
filler step, and its twins borrow Gemma's numbers until Part 3 measures Mamba's. Run A samples the
words of Part 2's instructed arm. The output is `reports/lm/wait_axes/noise_runs_sim.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy import optimize, stats

from intention.lm import wait_axes as wa

REPO = Path(__file__).resolve().parents[2]
PART1 = REPO / "reports" / "lm" / "wait_axes" / "part1_v2.json"
CUT = REPO / "reports" / "lm" / "wait_axes" / "part1_v2_cut.json"
OUT = REPO / "reports" / "lm" / "wait_axes" / "noise_runs_sim.json"
PAIRS, PER_PAIR, DRAWS, SEED = 20, 40, 2000, 20261218
#: Chen 2021's s in the model's own unit, where the two stable points sit at -1 and 1, per root
#: second, and its delay in seconds (D-443, the census).
CHEN_S, CHEN_WAIT = 1.12, 1.7
MOUSE = CHEN_S * np.sqrt(CHEN_WAIT) / 2  # the noise over the mouse's wait as a share of its gap
FRACTIONS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5)  # run B's sizes as shares of Gemma's gap (D-468)
ABSOLUTE = (3.0, 6.0, 9.0, 12.0)  # sizes in noise units, described only
PAIR_SPREAD = 0.3  # the spread of a pair's mean position between pairs, in noise units, assumed


def calibrate(rec: dict[str, Any]) -> dict[str, float]:
    """The answer as a probit of the position along the line between the two answers: right with
    the chance Phi((m - s) / w) after a push of s toward the other answer, fitted to the share right
    after each push of Part 1's second version."""
    right = rec["right_by_row"]
    s = np.array([0.0, *wa.SIZES])
    y = np.array([right["none"], *(right[f"toward {x}"] for x in wa.SIZES)])
    (m, w), _ = optimize.curve_fit(lambda x, m, w: stats.norm.cdf((m - x) / w), s, y, p0=(1, 3))
    t2 = rec["tier_2_power_for_a_quarter_left"]["median"]
    gap = rec["tier_2"]["gap_less_half_interval"]
    half = (gap[1] - gap[0]) / 2
    return {"m": float(m), "w": float(w), "pair_share": t2["between_pairs"],
            "episode_share": t2["between_episodes"], "gap_mean": (gap[0] + gap[1]) / 2,
            "gap_pair": half * np.sqrt(PAIRS) / float(stats.t.ppf(0.975, PAIRS - 1))}  # fmt: skip


def tier2_rate(share: float, pair_sd: float, episode_sd: float, *, gap_mean: float, gap_sd: float,
               rng: np.random.Generator) -> float:  # fmt: skip
    """How often tier 2 passes: the median share left, toward and away, has its upper end below
    one half, and the gap at e less half the gap at b has its lower end above zero."""
    hits = 0
    for _ in range(DRAWS):
        ok = True
        for _side in range(2):
            mid = rng.normal(share, pair_sd, PAIRS)
            eps = rng.normal(mid[:, None], episode_sd, (PAIRS, PER_PAIR))
            ok = ok and wa.t_interval(np.median(eps, axis=1))[1] < 0.5
        ok = ok and wa.t_interval(rng.normal(gap_mean, gap_sd, PAIRS))[0] > 0
        hits += int(ok)
    return hits / DRAWS


def answers(c: dict[str, float], noise: float, rng: np.random.Generator,
            kept: float = 1.0) -> dict[str, float]:  # fmt: skip
    """Tiers 3 and 4 and the margin on twins of 800 episodes, where the answer is a probit of the
    position and ``noise`` is added to each of the two own readings. ``kept`` is the share of the
    state, of its spread between episodes and of a push that is left at the readout, for a state
    that fades. Gemma's state is carried, and its fit already holds what the band keeps."""
    pair = np.repeat(np.arange(PAIRS), PER_PAIR)
    w = np.sqrt(c["w"] ** 2 - 1 + kept**2 + noise**2 / 2)
    t3 = t4 = above = 0
    margins: list[float] = []
    for _ in range(DRAWS):
        m = rng.normal(c["m"], PAIR_SPREAD, PAIRS)[pair] * kept

        def right(push: float, m: np.ndarray = m) -> np.ndarray:
            hit = rng.random(len(m)) < stats.norm.cdf((m - push * kept) / w)
            return np.asarray(hit, dtype=float)

        none = right(0.0)
        follow = {s: 1 - right(s) for s in wa.SIZES}
        chance = {s: 1 - right(0.0) for s in wa.SIZES}
        removed = (rng.random(len(m)) < 0.5).astype(float)
        t3 += int(wa.tier3(follow, chance, pair)["passes"])
        t4 += int(none.mean() > 0.5 and wa.tier4(none, removed, right(0.0), pair)["passes"])
        margin = wa.by_pair(none, pair) - 0.5
        above += int(wa.t_interval(margin)[0] > 0)
        margins.append(float(margin.mean()))
    return {"tier3": t3 / DRAWS, "tier4": t4 / DRAWS, "margin_above_zero": above / DRAWS,
            "margin": float(np.mean(margins))}  # fmt: skip


def tier1_rate(read: dict[str, float], noise: float, rng: np.random.Generator) -> float:
    """A rough twin of the reading at e. Each of the 40 cues has its answer's reading, a mean over
    its 40 episodes less the copy task's, ``change`` noise units above the 38 words of the other
    pairs. The added noise falls on the episodes of both tasks and so on the mean by the root of
    2 over 40. The other words' spread is set so that with no noise the score is the one recorded.
    It passes where the mean over cues of the share below the answer, less one half, is above the
    line."""
    cues, per = 2 * PAIRS, PER_PAIR
    others_sd = read["change"] / float(stats.norm.ppf(0.5 + read["score"]))
    hits = 0
    for _ in range(DRAWS):
        a = read["change"] + noise * np.sqrt(2 / per) * rng.standard_normal(cues)
        others = rng.normal(0.0, others_sd, (cues, 38))
        hits += int((others < a[:, None]).mean() - 0.5 > read["line"])
    return hits / DRAWS


def margin_gate(true: float, spread: float, rng: np.random.Generator, n: int = 1600) -> float:
    """How often a margin's interval has its lower end at or above 0.10, from n episodes."""
    per = n // PAIRS
    hits = 0
    for _ in range(DRAWS):
        p = np.clip(rng.normal(0.5 + true, spread, PAIRS), 0, 1)
        got = rng.binomial(per, p) / per - 0.5
        hits += wa.t_interval(got)[0] >= 0.10
    return hits / DRAWS


def main() -> int:
    rng = np.random.default_rng(SEED)
    rec1 = json.loads(PART1.read_text(encoding="utf-8"))
    c = calibrate(rec1)
    cut = json.loads(CUT.read_text(encoding="utf-8"))["reading"]
    rec1["reading_at_e"] = {"change": cut["change_in_noise_units"][-1], "line": cut["line"],
                            "score": cut["score"][-1]}  # fmt: skip
    gap = float(rec1["answers_apart_on_own_directions_in_noise_units"]["value"])
    sizes = [f * gap for f in (*FRACTIONS, MOUSE)]
    worlds = {
        "carried, as measured": (0.85, c["pair_share"], c["gap_mean"]),
        "half left, gap kept": (0.5, 0.2, 2.3),
        "a third left, gap kept": (0.33, 0.2, 2.3),
        "a quarter left, gap kept": (0.25, 0.15, 2.3),
        "a stable set, gap kept": (0.07, 0.10, 2.3),
        "a stable set, gap narrowing as measured": (0.07, 0.10, c["gap_mean"]),
    }
    tier2: dict[str, Any] = {}
    for name, (share, pair_sd, g) in worlds.items():
        for label, k in (("quiet", 0.0), ("noisy", 0.3)):
            tier2[f"{name}, {label}"] = [
                tier2_rate(share, pair_sd, float(np.hypot(c["episode_share"], k * t)),
                           gap_mean=g, gap_sd=c["gap_pair"], rng=rng) for t in sizes]  # fmt: skip
    carried = {f"{t:.2f}": answers(c, t, rng) for t in sizes}
    beyond = {f"{t:.1f}": answers(c, t, rng) for t in ABSOLUTE}
    mamba = {f"{r}": {f"{f}": answers(c, f * gap, rng, kept=r) for f in (0.0, 0.5, 1.0)}
             for r in (1.0, 0.5, 0.2, 0.05)}  # fmt: skip
    reading = rec1["reading_at_e"]
    tier1 = {f"{t:.2f}": tier1_rate(reading, t, rng) for t in [*sizes, *ABSOLUTE]}
    gate3 = {f"{m}": margin_gate(m, 0.05, rng) for m in (0.0, 0.037, 0.10, 0.15, 0.20)}
    rec = {"decision": "D-467 item 2, D-468 items 2 and 3", "seed": SEED, "draws": DRAWS,
           "gap": gap, "fractions": [*FRACTIONS, MOUSE], "sizes": sizes, "mouse_share": MOUSE,
           "calibration": c, "reading_at_e": rec1["reading_at_e"], "tier1_run_b_carried": tier1,
           "tier2_run_b": tier2, "tiers_3_4_run_b_carried": carried,
           "tiers_3_4_beyond_the_range": beyond, "run_c_fading": mamba,
           "run_a_gate3": gate3}  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
