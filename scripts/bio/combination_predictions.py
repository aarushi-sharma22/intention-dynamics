"""The model's numbers for the mouse and monkey table and the closed halves (D-506 item 3).

    uv run python scripts/bio/combination_predictions.py

No data are opened. Every number comes from the two-option model at Chen 2021's fitted k and s
(D-443) in the trial-average form of D-444 item two, on the chain the fit uses, with the interval as
the range over the six corners of k's interval and s's value and interval. The monkey's numbers are
provisional: they borrow Chen's k and s, and the monkey's own read-half fit replaces them before any
held-out half is scored. The numbers are:

- the mouse's noise unit, the spread of one side's reads in a 50 ms bin, the state's spread over
  the wait plus Chen's read noise, in the unit that sets the reads' ends to plus and minus 1
- the drive share a removal takes, q = 0, one side and both, the light over the whole wait, at the
  monkey's delays of 1.25 and 1.55 s and at Guo 2017's delays of 1.3 and 1.2 s
- the share of a small nudge, 0.1 of the way to the midpoint, left at the go cue, at the monkey's
  0.6 and 0.9 s left after the pulse, in a 1.25 and a 1.55 s wait
"""

from __future__ import annotations

import json
import math
import sys
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.linalg import expm
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forward_chen_outputs as outs
import li2016_recovery_prediction as pred

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.float64]
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "bio" / "combination"
H, GRID, BIN, TAIL = 0.005, 401, 0.05, 0.1
PULSE_END = 0.65  # the monkey's pulse, 150 ms from 500 ms into the delay


def chain(k: float, s: float, v0: float, wait: float) -> tuple[Array, Array, Array, Array]:
    """The grid, the step with the pull, the step without it, and the start law."""
    x = ff.positions(1.0 + 4.5 * math.sqrt(v0 + s**2 * wait), GRID)
    free, held = expm(ff.generator(x, k, s) * H), expm(ff.generator(x, 0.0, s) * H)
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    return x, free, held, np.diff(norm.cdf(edges, 1.0, math.sqrt(v0)))


def removal_cost(k: float, s: float, v0: float, wait: float, sides: int) -> float:
    """The drive share taken by light over the whole wait that leaves nothing outside."""
    x, free, held, start = chain(k, s, v0, wait)
    right = np.where(np.abs(x) < 1e-9, 0.5, (x > 0).astype(float))
    steps = round(wait / H)
    p0 = float(start @ np.linalg.matrix_power(free, steps) @ right)
    lit = outs.moved(x, start, (0.0 if sides == 2 else 0.5) * x)
    p1 = float(lit @ np.linalg.matrix_power(held, steps) @ right)
    return (p0 - p1) / (p0 - 0.5)


def nudge_left(k: float, s: float, v0: float, wait: float) -> float:
    """The share of a nudge of 0.1 at the pulse's end left in the mean at the go cue."""
    x, free, _, start = chain(k, s, v0, wait)
    law = start @ np.linalg.matrix_power(free, round(PULSE_END / H))
    pushed = outs.moved(x, law, x - 0.1)
    rest = np.linalg.matrix_power(free, round(wait / H) - round(PULSE_END / H))
    return float(((law - pushed) @ rest) @ x) / 0.1


def noise_unit(k: float, s: float, v0: float, r: float) -> dict[str, float]:
    """One side's spread of reads in a 50 ms bin over Chen's wait, in the reads' own unit."""
    wait = 1.7
    x, free, _, law = chain(k, s, v0, wait)
    var, mean = [], []
    for _ in range(round(wait / BIN)):
        mean.append(float(law @ x))
        var.append(float(law @ x**2) - mean[-1] ** 2)
        law = law @ np.linalg.matrix_power(free, round(BIN / H))
    unit = float(np.mean(mean[-round(TAIL / BIN) :]))
    state = float(np.mean(var)) / unit**2
    return {"state_variance": state, "read_noise": r, "unit": math.sqrt(state + r**2),
            "end_mean_state_units": unit}  # fmt: skip


def spread(f: Any, fit: dict[str, Any]) -> dict[str, Any]:
    """The value at the fitted k and s and its range over the six corners."""
    measured = fit["v0"]
    best = f(fit["k"], fit["s"], pred.start_variance(fit["k"], fit["s"], measured))
    ends = [f(a, b, pred.start_variance(a, b, measured))
            for a, b in product(fit["k_ci"], [fit["s"], *fit["s_ci"]])]  # fmt: skip
    return {"value": best, "range": [min(ends), max(ends)]}


def main() -> None:
    fit = json.loads((ROOT / "reports/bio/forward/fit_data.json").read_text())["chen2021"]
    chen = json.loads((ROOT / "reports/bio/forward/chen_outputs.json").read_text())
    r = chen["r"]["median"]
    li = json.loads((pred.OUT / "prediction.json").read_text())
    unit = noise_unit(fit["k"], fit["s"], pred.start_variance(fit["k"], fit["s"], fit["v0"]), r)
    rec: dict[str, Any] = {"decision": "D-506 item 3", "from": "Chen 2021, D-443 and D-444",
                           "mouse_noise_unit": unit}  # fmt: skip
    for wait in (1.25, 1.55):
        for sides in (1, 2):
            rec[f"monkey_removal_{sides}_side_{wait}s"] = spread(
                lambda k, s, v, w=wait, n=sides: removal_cost(k, s, v, w, n), fit
            )
        rec[f"monkey_nudge_left_{wait}s"] = spread(
            lambda k, s, v, w=wait: nudge_left(k, s, v, w), fit
        )
    for wait in (1.3, 1.2):
        rec[f"guo_removal_1_side_{wait}s"] = spread(
            lambda k, s, v, w=wait: removal_cost(k, s, v, w, 1), fit
        )
    one = chen["drive_noise_1"]
    rec["mouse_removal_chen_light"] = {
        "one side": {"value": one["value"][0], "interval": [one["low"][0], one["high"][0]]},
        "both sides": {"value": chen["drive_noise_2"]["value"][0]},
        "note": "light from the wait's start for 0.8 s of 1.7 s, q 0, D-444's outputs",
    }  # fmt: skip
    rec["li_score_half"] = {"share_last_400ms": li["share_last_400ms"],
                            "interval": li["share_last_400ms_interval"]}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "predictions.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    for key, v in rec.items():
        print(key, json.dumps(v))


if __name__ == "__main__":
    main()
