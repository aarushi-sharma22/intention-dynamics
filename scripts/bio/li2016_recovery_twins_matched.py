"""The code 4 twins of the Li 2016 test, matched to the real undisturbed reads, scale per mouse,
under D-510.

    uv run python scripts/bio/li2016_recovery_twins_matched.py calibrate [--root PROCESSED_ROOT]
    uv run python scripts/bio/li2016_recovery_twins_matched.py twins [--sets N]

``calibrate`` opens the undisturbed trials of code 4's 32 sessions and no silenced trial. It runs
the reading script's first pass alone (li2016_recovery_read.still_part), which sets each session's
axis on half its correct undisturbed trials. On the undisturbed trials the axis was not set on it
takes each trial's mean signed read over the last 400 ms before the go cue, and keeps their count,
mean and variance for each session. It writes undisturbed_calibration_code4.json.

``twins`` opens no data. Every trial follows the two-option model at Chen's k, s and starting
variance with the light and the restoration arms of li2016_recovery_twins.py. Each session's read
of a trial over the last 400 ms is its gain times the model's mean state over those 400 ms plus
noise. The gain is the session's real undisturbed mean over the model's undisturbed mean, so it is
negative where the real mean is. The noise variance is the session's real undisturbed variance less
the gain squared times the model's, floored at zero, so the twin undisturbed reads match the real
ones in mean and variance. A lit trial and its twin path without light share their noise, as
before. The undisturbed counts are the real ones and the lit counts are the card's fit-half counts
of code 4, as in the earlier twins.

The scale is set per mouse: each mouse's share is the sum of its lit trials' reads over the sum,
across its sessions, of each session's lit trials times its undisturbed mean, so each session is
weighted by its lit trials and no session has a scale of its own. The point is the mean of the
mice's shares and the 95% interval is Student's t on mice less one degrees of freedom, as in D-507.
The forecast is refuted when the interval lies wholly above 0.670 or wholly below 0.545. Spreads
between mice are planted as before, a shift of the true share drawn once for each mouse.

Power is refutation with full restoration. Under D-510 it decides whether the test runs, read at
the realistic spreads between mice of D-509, 0.05 to 0.168: the rule is met when power at each of
them is at or above 40%. False calls, refutation either way with no restoration, are reported
beside it. The record goes to twins_N_matched_code4.json.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import li2016_recovery_prediction as pred
import li2016_recovery_read as rd
import li2016_recovery_twins as tw

from intention.bio.data import li2016
from intention.bio.data.registry import PROCESSED_ROOT

Array = npt.NDArray[np.float64]
OUT = pred.OUT
CALIBRATION = OUT / "undisturbed_calibration_code4.json"
SEED = 20261230
LAST, OFF, BIN = tw.LAST, tw.OFF, tw.BIN
MODEL_TRIALS = 20000  # undisturbed model trials for the model's mean and variance over 400 ms
REALISTIC = (0.05, 0.09, 0.168)
SPREADS = (0.0, *REALISTIC, 0.388)
FLOOR = 0.40  # D-510


def calibrate_one(session: Any) -> dict[str, Any]:
    """One session's undisturbed numbers over the last 400 ms, from the read's first pass alone."""
    part = rd.still_part(session)
    if "dropped" in part:
        return {"session": part["session"], "mouse": part["mouse"], "dropped": part["dropped"]}
    per_trial = part["still"][:, -LAST:].mean(axis=1)
    return {"session": part["session"], "mouse": part["mouse"], "units": part["units"],
            "still": int(per_trial.size), "mean": float(per_trial.mean()),
            "variance": float(per_trial.var(ddof=1))}  # fmt: skip


def calibrate(root: Path) -> dict[str, Any]:
    from intention.bio.data.format import read_session  # noqa: PLC0415

    began = time.time()
    rows = []
    for card in tw.sessions((4,)):
        s = read_session(root / li2016.DATASET / f"{card['session']}.npz")
        rows.append(calibrate_one(s) | {"lit": card["lit"]})
    return {"decision": "D-510", "opened": "undisturbed trials only, no silenced trial",
            "sessions": rows, "seconds": round(time.time() - began, 1)}  # fmt: skip


def model_moments(k: float, s: float, v0: float, rng: np.random.Generator) -> tuple[float, float]:
    """The model's undisturbed mean state over the last 400 ms, its mean and variance."""
    state = np.stack(list(tw.paths((MODEL_TRIALS, 0), k, s, v0, rng)), axis=1)
    last = state[:, -LAST:].mean(axis=1)
    return float(last.mean()), float(last.var(ddof=1))


def matched(rows: list[dict[str, Any]], mu: float, var_x: float) -> list[dict[str, Any]]:
    """Each session's gain and noise from its real undisturbed mean and variance."""
    out = []
    for r in rows:
        gain = r["mean"] / mu
        noise_var = r["variance"] - gain**2 * var_x
        out.append(r | {"gain": gain, "noise_sd": math.sqrt(max(noise_var, 0.0)),
                        "floored": noise_var < 0})  # fmt: skip
    return out


def reads(last: Array, gain: Array, noise_sd: Array, rng: np.random.Generator) -> Array:
    """Reads over the last 400 ms: gain times the mean state plus noise, one row per trial."""
    got: Array = gain * last + noise_sd * rng.standard_normal(last.size)
    return got


def mouse_interval(sums: Array, den: Array, mouse_of: npt.NDArray[np.int64],
                   tq: float) -> tuple[float, float]:  # fmt: skip
    """The mean of the mice's shares plus or minus t times their standard error."""
    each = np.bincount(mouse_of, sums) / np.bincount(mouse_of, den)
    half = tq * each.std(ddof=1) / math.sqrt(each.size)
    return float(each.mean() - half), float(each.mean() + half)


Intervals = dict[str, dict[float, tuple[float, float]]]


def one_set(rows: list[dict[str, Any]], k: float, s: float, v0: float, *,
            rng: np.random.Generator, mouse_rng: np.random.Generator) -> Intervals:  # fmt: skip
    """One matched twin set: the mouse interval under every arm and spread."""
    still = np.array([r["still"] for r in rows])
    lit = np.array([r["lit"] for r in rows])
    n_still, n_lit = int(still.sum()), int(lit.sum())
    state = np.stack(list(tw.paths((n_still, n_lit), k, s, v0, rng)), axis=1)
    who_still = np.repeat(np.arange(len(rows)), still)
    who_lit = np.repeat(np.arange(len(rows)), lit)
    gain = np.array([r["gain"] for r in rows])
    noise = np.array([r["noise_sd"] for r in rows])
    still_reads = reads(state[:n_still, -LAST:].mean(axis=1), gain[who_still], noise[who_still],
                        rng)  # fmt: skip
    noise_lit = noise[who_lit] * rng.standard_normal(n_lit)
    den = lit * np.bincount(who_still, still_reads, minlength=len(rows)) / still
    mice = sorted({r["mouse"] for r in rows})
    mouse_of = np.array([mice.index(r["mouse"]) for r in rows])
    tq = float(student.ppf(0.975, len(mice) - 1))
    z = mouse_rng.standard_normal(len(mice))
    bins = state.shape[1]
    t = (np.arange(bins) + 0.5) * BIN
    out = {}
    for name, (c, rate) in tw.ARMS.items():
        weight = np.where(t > OFF, c * (1.0 - np.exp(-rate * k * np.clip(t - OFF, 0, None))), 0.0)
        mixed = (1.0 - weight) * state[n_still + n_lit :] + weight * state[
            n_still : n_still + n_lit
        ]
        lit_reads = gain[who_lit] * mixed[:, -LAST:].mean(axis=1) + noise_lit
        sums = np.bincount(who_lit, lit_reads, minlength=len(rows))
        out[name] = {sd: mouse_interval(sums + sd * z[mouse_of] * den, den, mouse_of, tq)
                     for sd in SPREADS}  # fmt: skip
    return out


def twins(sets: int) -> dict[str, Any]:
    fit = json.loads((tw.FORWARD / "fit_data.json").read_text(encoding="utf-8"))["chen2021"]
    k, s = fit["k"], fit["s"]
    v0 = pred.start_variance(k, s, fit["v0"])
    made = json.loads((OUT / "prediction.json").read_text(encoding="utf-8"))
    low, top = made["share_last_400ms_interval"]
    calib = json.loads(CALIBRATION.read_text(encoding="utf-8"))
    kept = [r for r in calib["sessions"] if "dropped" not in r]
    rng = np.random.default_rng(SEED)
    mu, var_x = model_moments(k, s, v0, rng)
    rows = matched(kept, mu, var_x)
    mouse_rng = np.random.default_rng(SEED + 1)
    began = time.time()
    got = [one_set(rows, k, s, v0, rng=rng, mouse_rng=mouse_rng) for _ in range(sets)]
    took = time.time() - began
    table: dict[str, dict[str, Any]] = {}
    for arm in tw.ARMS:
        table[arm] = {}
        for sd in SPREADS:
            iv = [g[arm][sd] for g in got]
            above = sum(a > top for a, _ in iv)
            under = sum(b < low for _, b in iv)
            table[arm][str(sd)] = {"refutes_above": above / sets,
                                   "refutes_above_interval": tw.wilson(above, sets),
                                   "refutes_either": (above + under) / sets,
                                   "either_interval": tw.wilson(above + under, sets),
                                   "median_width": float(np.median([b - a for a, b in iv])),
                                   }  # fmt: skip
    power = {str(sd): table["full"][str(sd)]["refutes_above"] for sd in REALISTIC}
    return {
        "decision": "D-510", "sets": sets, "seed": SEED, "seconds": round(took, 1),
        "model": {"k": k, "s": s, "state_v0": v0, "undisturbed_mean_400ms": mu,
                  "undisturbed_variance_400ms": var_x},
        "sizes": {"sessions": len(rows), "mice": len({r["mouse"] for r in rows}),
                  "lit_trials": sum(r["lit"] for r in rows),
                  "undisturbed_trials": sum(r["still"] for r in rows),
                  "noise_floored": sum(r["floored"] for r in rows),
                  "negative_gain": sum(r["gain"] <= 0 for r in rows)},
        "forecast_interval": [low, top], "spreads_between_mice": list(SPREADS),
        "arms": table,
        "rule": {"floor": FLOOR, "realistic_spreads": list(REALISTIC), "power": power,
                 "met": all(p >= FLOOR for p in power.values())},
        "per_session": rows,
    }  # fmt: skip


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("calibrate", "twins"))
    parser.add_argument("--root", type=Path, default=PROCESSED_ROOT)
    parser.add_argument("--sets", type=int, default=1000)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.step == "calibrate":
        rec = calibrate(args.root)
        CALIBRATION.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        print(len(rec["sessions"]), "sessions", rec["seconds"], "s")
        return
    rec = twins(args.sets)
    name = f"twins_{args.sets}_matched_code4.json"
    (OUT / name).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("sets", "seconds", "sizes", "rule")}, indent=1))
    for arm, by in rec["arms"].items():
        print(arm, {sd: round(v["refutes_above"], 3) for sd, v in by.items()},
              "either", {sd: round(v["refutes_either"], 3) for sd, v in by.items()})  # fmt: skip


if __name__ == "__main__":
    main()
