"""The predicted recovery of the plan coordinate after one-sided light in Li 2016 (D-506 item 2).

    uv run python scripts/bio/li2016_recovery_prediction.py

From Chen 2021's fitted k and s (D-443) in the trial-average form of D-444 item two: the mean over
trials of the two-option model's state, on the chain the fit uses, with no simulated trials. The
light is one-sided, from the delay's start for 0.8 s of a 1.7 s wait, as in Li's codes 4 and 8 and
in Chen's own light. It keeps the share q + (1 - q) / 2 of the state and stops the pull while it is
on, as `forward.Removal` does with `sides` 1. The reading is the time from the light's end after
which the mean with light stays at or above 80% of the mean without it until the go cue. The shares
at the light's end, at the go cue and over the last 400 ms are given beside it. The interval comes
from the fitted intervals of k and s, read at their ends, since the fit's resamples were not kept
and making them again would read Chen's files. The single-trial form, withdrawn by D-444, is given
beside it for comparison only. No file of Li or of Chen is opened.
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
import forward_bars as mouse
import forward_chen_outputs as outs

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.float64]
T, ON, OFF, H, SHARE, GRID, LAST = 1.7, 0.0, 0.8, 0.005, 0.8, 401, 0.4
OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "li2016_recovery"


def start_variance(k: float, s: float, measured: float) -> float:
    """The state's own starting variance that gives Chen's measured one, as D-444's outputs did."""
    d = mouse.read_layout()["chen2021"]
    span = d["bins"] * d["bin_s"]
    return ff.state_v0(k * span, s * math.sqrt(span), measured, d["bins"])[0]


def means(k: float, s: float, v0: float, left: float, dark: tuple[float, float],
          ) -> tuple[Array, Array]:  # fmt: skip
    """The mean state over trials at every step, without light and with it."""
    x = ff.positions(1.0 + 4.5 * math.sqrt(v0 + s**2 * T), GRID)
    free, held = expm(ff.generator(x, k, s) * H), expm(ff.generator(x, 0.0, s) * H)
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    still = np.diff(norm.cdf(edges, 1.0, math.sqrt(v0)))
    lit = still.copy()
    on, off, steps = round(dark[0] / H), round(dark[1] / H), round(T / H)
    a, b = [], []
    for i in range(steps + 1):
        if i == on:
            lit = outs.moved(x, lit, left * x)
        a.append(float(still @ x))
        b.append(float(lit @ x))
        if i == steps:
            break
        still = still @ free
        lit = lit @ (held if on <= i < off else free)
    return np.array(a), np.array(b)


def recovery(k: float, s: float, v0: float, q: float = 0.0) -> dict[str, Any]:
    """The time from the light's end after which the mean with light stays at or above 80% of the
    mean without it until the go cue, and the shares at the light's end and at the go cue. The
    time is 0 when the share is there at the light's end and stays, and infinite when it is never
    there to stay before the go cue."""
    still, lit = means(k, s, v0, q + (1.0 - q) / 2.0, (ON, OFF))
    ratio = lit / still
    first = round(OFF / H)
    after = ratio[first:]
    below = np.flatnonzero(after < SHARE)
    time = 0.0
    if below.size:
        j = int(below[-1])
        time = math.inf
        if j + 1 < after.size:
            time = H * (j + (SHARE - after[j]) / (after[j + 1] - after[j]))
    # Li 2016's own rule, the first time 80% is reached, whether or not it then stays
    up = np.flatnonzero(after >= SHARE)
    reached = math.inf
    if up.size:
        i = int(up[0])
        reached = 0.0
        if i:
            reached = H * (i - 1 + (SHARE - after[i - 1]) / (after[i] - after[i - 1]))
    last = round(LAST / H)
    window = float(lit[-last - 1 :].mean() / still[-last - 1 :].mean())
    return {"seconds": time, "first_reached_seconds": reached, "share_last_400ms": window,
            "share_at_light_end": float(after[0]), "share_at_go": float(after[-1]),
            "highest_after_light": float(after.max())}  # fmt: skip


def single(k: float, q: float = 0.0) -> float:
    """The single-trial form: a trial near its option, its distance from it falling as exp(-k t)."""
    return math.log((1.0 - (q + (1.0 - q) / 2.0)) / (1.0 - SHARE)) / k


def check_push(k: float, s: float, v0: float) -> float:
    """D-444's half-return time of a push of 0.1, on this chain, to set beside 0.64 s."""
    got = outs.outputs((k, s, v0, GRID))
    return float(got["push_0.1"]["half_s"])


def main() -> None:
    fit = json.loads((mouse.OUT / "fit_data.json").read_text(encoding="utf-8"))["chen2021"]
    was = json.loads((mouse.OUT / "chen_outputs.json").read_text(encoding="utf-8"))
    k, s, measured = fit["k"], fit["s"], fit["v0"]
    v0 = start_variance(k, s, measured)
    if abs(v0 - was["state_v0"]) > 1e-6:
        raise SystemExit("the starting variance is not D-444's")
    best = recovery(k, s, v0)
    ends = {f"k {a:.3f}, s {b:.3f}": recovery(a, b, start_variance(a, b, measured))
            for a, b in product(fit["k_ci"], [s, *fit["s_ci"]])}  # fmt: skip
    times = [e["seconds"] for e in ends.values()]
    at_go = [e["share_at_go"] for e in ends.values()]
    rec = {
        "decision": "D-506 item 2",
        "from": {"k": k, "k_ci": fit["k_ci"], "s": s, "s_ci": fit["s_ci"], "measured_v0": measured,
                 "state_v0": v0, "source": "reports/bio/forward/fit_data.json, D-443"},
        "light": {"from_s": ON, "to_s": OFF, "wait_s": T, "sides": 1, "q": 0.0,
                  "codes": "Li's 4 and 8, the recorded left side, one or four spots"},
        "reading": "seconds from the light's end after which the mean with light stays at or "
                   "above 0.8 of the mean without it until the go cue, the trial average, null "
                   "when never",
        "predicted_seconds": best["seconds"],
        "predicted_interval": [min(times), max(times)],
        "li_rule_first_reached_seconds": best["first_reached_seconds"],
        "li_rule_first_reached_at_the_ends": [e["first_reached_seconds"] for e in ends.values()],
        "share_last_400ms": best["share_last_400ms"],
        "share_last_400ms_interval": [min(e["share_last_400ms"] for e in ends.values()),
                                      max(e["share_last_400ms"] for e in ends.values())],
        "share_at_light_end": best["share_at_light_end"],
        "share_at_go": best["share_at_go"],
        "share_at_go_interval": [min(at_go), max(at_go)],
        "at_the_ends_of_the_fitted_intervals": ends,
        "single_trial_form_withdrawn_by_D_444": {
            "seconds": single(k), "interval": sorted(single(a) for a in fit["k_ci"]),
            "note": "for comparison only"},
        "outside_share_beside": {f"q {q}": recovery(k, s, v0, q) for q in (0.37, 0.42)},
        "check_push_0.1_half_s": {"here": check_push(k, s, v0),
                                  "D_444": was["push_0.1"]["half_s"]},
    }  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1, default=lambda v: None) + "\n"
    (OUT / "prediction.json").write_text(text.replace("Infinity", "null"), encoding="utf-8")
    print(json.dumps({a: rec[a] for a in ("predicted_seconds", "predicted_interval",
                                          "share_at_light_end", "share_at_go",
                                          "share_at_go_interval",
                                          "single_trial_form_withdrawn_by_D_444",
                                          "outside_share_beside", "check_push_0.1_half_s")},
                     indent=1))  # fmt: skip


if __name__ == "__main__":
    main()
