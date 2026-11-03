"""Run the Finkelstein toy twins' first stages (D-173, #202): calibration, then realism, and
stop if a realism check fails. Nothing here is a result about mice, and nothing reads
Finkelstein's processed files: the twins come from the committed nuisance record
(``intention.bio.toy.v2.finkelstein``).

- calibrate: Stage 1, the R knob of every twin on each truth, static and deepening, under
  Finkelstein's trial, with the reading of its plain trials at the chosen knob, as the v2 toy
  calibrates Chen's twins (``session.knob_for``).
- realism: the v2 toy's realism checks that apply to Finkelstein, and the new one.
  - Calibration: every twin reaches an R, and the median of R reached over its target lies
    within 10% of 1.
  - The pull: the median over twins of k - k_blur on their decoded plain trials lies inside the
    middle half of the ALM sessions' own (the nuisance record), as the v2 toy reads Chen's.
  - Kept memory: at least 78.6% of the undisturbed balls end on their cue's side, the v2 toy's
    floor from Inagaki's control less one s.d. (T-I30), with the mice's own beside it.
  - A real sigma: the median ratio of the ball's multi-lag sigma to the twin's own lies within
    0.75 to 1.25, the v2 toy's band.
  - New: on the deepening truth, at each push strength, the share of lick-left distractor
    trials that end on the right falls from the early-delay distractor to the late-delay one,
    in the direction S5's one-session table shows, 64% at -1.6 s and 40% at -0.8 s (D-173). The
    static truth's shares are reported beside it.
  The v2 checks of silenced behaviour against the papers and of recovery after the light do not
  apply, since Finkelstein's light excites vS1 and silences nothing. The selectivity rise was
  given up under D-149.

Each stage writes reports/toy/runs/toy_finkelstein_{stage}.json.gz, and realism also writes
reports/toy/toy_finkelstein_report.md. Those two stages are D-173's first run, kept as its record.

The sweep of D-174 to D-176 reruns both stages on every depth ratio, with the side read at each
session's median first-lick latency (D-174), the sigma check reading the toy's decoded sigma
against the session's (D-175), and decision 5 applied to the twins' plain trials (D-176).

- sweep-calibrate: the R knob of every twin at every end-to-start depth ratio, 1, 2, 3, 5 and 10,
  the mean scale over the delay held at 1, its training trials marked correct by the side at the
  lick (``finkelstein.knob_at_lick``).
- sweep-realism: at each ratio, calibration, the pull, kept memory at the lick and the read sigma,
  the median over twins of the decoded sigma at the chosen knob over the session's, within 0.75
  to 1.25, with the ball's own sigma ratio reported and not gating. A ratio is plausible when it
  passes all four. Then at each ratio and push strength the early and late flip shares at the
  lick. Realism passes when a plausible cell gives the fall (D-176), and the path test would run
  at that cell and its neighbours. It does not run here.

The sweep writes reports/toy/runs/toy_finkelstein_sweep_{stage}.json.gz and
reports/toy/toy_finkelstein_sweep.md, the flat wells' grid as found.

D-177 adds two forms on the same twins, pushes and ratios: the quartic wells of T-T28 with their
depth scaled (quartic-calibrate, quartic-realism), and the static flat wells with the push's gain
falling through the delay at gain ratios 1, 1/2, 1/3, 1/5 and 1/10 (gate-calibrate,
gate-realism). forms-report sets the three grids side by side against S5's 24-point fall in
reports/toy/toy_finkelstein_forms.md.

    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py calibrate
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py realism
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py sweep-calibrate
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py sweep-realism
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import cache, partial
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import distractor as dx
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins
from intention.bio.toy.v2.twins import Twin

OUT = REPO_ROOT / "reports" / "toy"
RUNS = OUT / "runs"
TRUTHS = tuple(fk.DEPTHS)
JOBS = 3
MEMORY_FLOOR = 87.0 - 8.4  # the v2 toy's, Inagaki's stated control less one s.d. (T-I30)
SIGMA_BAND = (0.75, 1.25)
RATIO_BAND = (0.9, 1.1)
S5_TABLE = {"early": 0.64, "late": 0.40}  # the scouting note's one-session table, -1.6 and -0.8 s


@cache
def twins() -> tuple[list[Twin], dict[str, dict[str, int]], dict[str, str]]:
    return fk.load()


def write(stage: str, payload: Any, commit: str) -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUNS / f"toy_finkelstein_{stage}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"revision": commit, **payload}, fh, default=_plain)


def read(stage: str) -> dict[str, Any]:
    with gzip.open(RUNS / f"toy_finkelstein_{stage}.json.gz", "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _plain(x: Any) -> Any:
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x))


def _calibrate_job(job: tuple[str, str]) -> dict[str, Any]:
    session, name = job
    twin = next(t for t in twins()[0] if t.session == session)
    started = time.perf_counter()
    got = ss.knob_for(twin, fk.wells(name), fk.config(), timing=fk.TIMING)
    return {
        "twin": session,
        "landscape": name,
        "lam": got["lam"],
        "R": got["R"],
        "R_target": twin.R,
        "tried": got["tried"],
        "reading": got["reading"],
        "seconds": round(time.perf_counter() - started, 2),
    }


def stage_calibrate(args: argparse.Namespace, commit: str) -> None:
    jobs = [(t.session, name) for name in TRUTHS for t in twins()[0]]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_calibrate_job, jobs))
    write("calibrate", {"records": records, "missing": twins()[2]}, commit)
    for name in TRUTHS:
        mine = [r for r in records if r["landscape"] == name]
        ratio = [r["R"] / r["R_target"] for r in mine if r["R"]]
        print(
            f"{name}: R reached / target median {np.median(ratio):.3f}, "
            f"failed {sum(not r['R'] for r in mine)} of {len(mine)}"
        )


def _realism_job(name: str) -> dict[str, Any]:
    all_twins, counts, _ = twins()
    cfg = fk.config()
    land = fk.wells(name)
    return {
        "landscape": name,
        "undisturbed": fk.undisturbed(all_twins, land, cfg),
        "flips": {f"{s:g}": fk.flips(all_twins, counts, land, cfg, s) for s in fk.STRENGTHS},
    }


def stage_realism(args: argparse.Namespace, commit: str) -> None:
    calibrated = read("calibrate")["records"]
    nuisance = fk._read(fk.NUISANCE)
    middle = nuisance["k_net_middle"]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        runs = {r["landscape"]: r for r in pool.map(_realism_job, TRUTHS)}
    checks: dict[str, dict[str, Any]] = {}
    for name in TRUTHS:
        mine = [r for r in calibrated if r["landscape"] == name]
        ratio = float(np.median([r["R"] / r["R_target"] for r in mine if r["R"]]))
        failed = sum(not r["R"] for r in mine)
        k_net = float(np.median([r["reading"]["k_net"] for r in mine if r["reading"]]))
        u = runs[name]["undisturbed"]
        checks[name] = {
            "calibration": {
                "median_ratio": ratio,
                "failed": failed,
                "pass": failed == 0 and RATIO_BAND[0] <= ratio <= RATIO_BAND[1],
            },
            "pull": {
                "median_k_net": k_net,
                "middle": middle,
                "pass": middle[0] <= k_net <= middle[1],
            },
            "kept_memory": {
                "correct": u["correct"],
                "floor": MEMORY_FLOOR,
                "mice": nuisance["correct_percent"],
                "pass": u["correct"] >= MEMORY_FLOOR,
            },
            "sigma": {
                "median_ratio": u["sigma_ratio"],
                "no_sigma": u["no_sigma"],
                "pass": u["sigma_ratio"] is not None
                and SIGMA_BAND[0] <= u["sigma_ratio"] <= SIGMA_BAND[1],
            },
        }
        falls = {
            s: f["early"]["share"] > f["late"]["share"] for s, f in runs[name]["flips"].items()
        }
        checks[name]["flip_falls"] = {
            "by_strength": falls,
            "pass": all(falls.values()),
            "required": name == "deepening",
        }
    required = [
        c["pass"]
        for name, by in checks.items()
        for k, c in by.items()
        if k != "flip_falls" or c["required"]
    ]
    verdict = {"all_pass": all(required), "stop": not all(required)}
    write(
        "realism",
        {"checks": checks, "runs": runs, "verdict": verdict, "s5_table": S5_TABLE},
        commit,
    )
    report(checks, runs, verdict, commit)
    print(json.dumps({"verdict": verdict, "checks": checks}, default=_plain, indent=1))


def _yes(v: bool) -> str:
    return "yes" if v else "no"


def report(
    checks: dict[str, Any], runs: dict[str, Any], verdict: dict[str, Any], commit: str
) -> None:
    calibrate = read("calibrate")
    n = len(twins()[0])
    lines = [
        "# The Finkelstein toy twins: calibration and realism",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} (D-173, #202), from the twins of `reports/bio/finkelstein_nuisance.md`: "
        f"{n} ALM sessions with a sigma, the "
        f"{len(calibrate['missing'])} without one getting no twin (D-123). Each twin runs on the "
        "v2 toy's flat two_wells under Finkelstein's trial, its drift scaled linearly from the "
        "delay's start to the go cue, static at 1 and 1 and deepening from 0.5 to 1.5, with the "
        "distractor as a push toward the lick-right well at 0.5, 1 and 2 times the instruction "
        "cue, a Mini pulse at half a Full one (`intention.bio.toy.v2.finkelstein`).",
        "",
        "The run stops after realism when a check fails, and the path test runs only after "
        "every check passes. "
        + (
            "Every check passes."
            if verdict["all_pass"]
            else "A check fails, so the run stops here."
        ),
        "",
        "| check | static | deepening | rule |",
        "|---|---|---|---|",
    ]
    s, d = checks["static"], checks["deepening"]
    lines += [
        f"| calibration, median R reached over target, failures | "
        f"{s['calibration']['median_ratio']:.3f}, {s['calibration']['failed']} | "
        f"{d['calibration']['median_ratio']:.3f}, {d['calibration']['failed']} | "
        "no failure and the median within 0.9 to 1.1 |",
        f"| the pull, median k - k_blur per second | {s['pull']['median_k_net']:.3f} | "
        f"{d['pull']['median_k_net']:.3f} | inside the sessions' middle half, "
        f"{s['pull']['middle'][0]:.3f} to {s['pull']['middle'][1]:.3f} |",
        f"| kept memory, undisturbed correct | {s['kept_memory']['correct']:.1f}% | "
        f"{d['kept_memory']['correct']:.1f}% | at least {MEMORY_FLOOR:.1f}%, the mice "
        f"{s['kept_memory']['mice']:.1f}% |",
        f"| a real sigma, median ball sigma over the twin's | "
        f"{s['sigma']['median_ratio']:.3f} | {d['sigma']['median_ratio']:.3f} | "
        f"within {SIGMA_BAND[0]} to {SIGMA_BAND[1]} |",
        f"| the flip share falls early to late, at every strength | "
        f"{_yes(s['flip_falls']['pass'])}, reported | {_yes(d['flip_falls']['pass'])} | "
        "required on the deepening truth |",
        "",
        "Each check passes or not as follows: "
        + ", ".join(
            f"{name} {k} {_yes(c['pass'])}" for name, by in checks.items() for k, c in by.items()
        )
        + ".",
        "",
        "## The flip shares",
        "",
        "The share of lick-left distractor trials whose ball ends on the right, pooled over the "
        "twins, each with its own early-delay and late-delay distractor trials. S5's one-session "
        f"table shows {100 * S5_TABLE['early']:.0f}% at -1.6 s and "
        f"{100 * S5_TABLE['late']:.0f}% at -0.8 s.",
        "",
        "| truth | push, times the cue | early, -1.6 s | late, -0.8 s | falls |",
        "|---|---|---|---|---|",
        *[
            f"| {name} | {strength} | {100 * f['early']['share']:.1f}% of "
            f"{f['early']['trials']:,} | {100 * f['late']['share']:.1f}% of "
            f"{f['late']['trials']:,} | {_yes(f['early']['share'] > f['late']['share'])} |"
            for name in TRUTHS
            for strength, f in runs[name]["flips"].items()
        ],
        "",
        "The v2 checks of silenced behaviour against the papers and of recovery after the light "
        "do not apply, since Finkelstein's light excites vS1 and silences nothing. The "
        "selectivity rise was given up under D-149.",
        "",
    ]
    (OUT / "toy_finkelstein_report.md").write_text("\n".join(lines), encoding="utf-8")


# --- the sweep of D-174 to D-176 ----------------------------------------------------------------


@cache
def sweep_twins() -> tuple[list[Twin], dict[str, dict[str, int]], dict[str, float], dict[str, str]]:
    return fk.load_with_latency()


#: Each form's record prefix and its ratios (D-176, D-177): the flat wells' depth, the quartic
#: wells' depth, and the gate form's falling push gain on the static flat wells.
FORMS = {
    "flat": ("sweep", fk.RATIOS),
    "quartic": ("quartic", fk.RATIOS),
    "gate": ("gate", fk.GATE_RATIOS),
}


def landscape_of(form: str, ratio: float, h: float = fk.FLAT_SHAPE["h"]) -> Any:
    if form == "quartic":
        return fk.quartic_at(ratio)
    if form == "store":
        return fk.store_at(ratio)
    return fk.wells_at(1.0 if form == "gate" else ratio, h)


def _sweep_calibrate_job(job: tuple[str, float, str]) -> dict[str, Any]:
    session, ratio, form = job
    all_twins, _, latency, _ = sweep_twins()
    twin = next(t for t in all_twins if t.session == session)
    started = time.perf_counter()
    got = fk.knob_at_lick(twin, landscape_of(form, ratio), fk.config(), latency[session])
    reading = got["reading"]
    read_sigma = None if not reading or reading["sigma"] is None else reading["sigma"] / twin.sigma
    return {
        "twin": session,
        "ratio": ratio,
        "lam": got["lam"],
        "R": got["R"],
        "R_target": twin.R,
        "tried": got["tried"],
        "reading": reading,
        "read_sigma_ratio": read_sigma,
        "correct": got["correct"],
        "seconds": round(time.perf_counter() - started, 2),
    }


def stage_sweep_calibrate(args: argparse.Namespace, commit: str, form: str = "flat") -> None:
    prefix, ratios = FORMS[form]
    all_twins, _, latency, missing = sweep_twins()
    jobs = [(t.session, r, form) for r in ratios for t in all_twins]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_sweep_calibrate_job, jobs))
    write(
        f"{prefix}_calibrate",
        {"form": form, "records": records, "missing": missing, "latency": latency},
        commit,
    )
    for r in ratios:
        mine = [x for x in records if x["ratio"] == r]
        ratio = [x["R"] / x["R_target"] for x in mine if x["R"]]
        print(
            f"ratio {r:g}: R reached / target median {np.median(ratio):.3f}, "
            f"failed {sum(not x['R'] for x in mine)} of {len(mine)}"
        )


def _sweep_realism_job(job: tuple[float, str]) -> dict[str, Any]:
    ratio, form = job
    all_twins, counts, latency, _ = sweep_twins()
    cfg = fk.config()
    land = landscape_of(form, ratio)
    gain = ratio if form == "gate" else 1.0
    return {
        "ratio": ratio,
        "undisturbed": fk.undisturbed_at_lick(all_twins, latency, land, cfg),
        "flips": {
            f"{s:g}": fk.flips_at_lick(
                all_twins, counts, latency, land, cfg, strength=s, gain_ratio=gain
            )
            for s in fk.STRENGTHS
        },
    }


def _neighbours(
    cell: tuple[float, float], ratios: tuple[float, ...] = fk.RATIOS
) -> list[tuple[float, float]]:
    order, strengths = list(ratios), list(fk.STRENGTHS)
    i, j = order.index(cell[0]), strengths.index(cell[1])
    out = [cell]
    out += [(order[k], cell[1]) for k in (i - 1, i + 1) if 0 <= k < len(order)]
    out += [(cell[0], strengths[k]) for k in (j - 1, j + 1) if 0 <= k < len(strengths)]
    return out


def stage_sweep_realism(args: argparse.Namespace, commit: str, form: str = "flat") -> None:
    prefix, ratios = FORMS[form]
    calibrated = read(f"{prefix}_calibrate")["records"]
    nuisance = fk._read(fk.NUISANCE)
    middle = nuisance["k_net_middle"]
    jobs = [(x, form) for x in ratios]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        runs = {r["ratio"]: r for r in pool.map(_sweep_realism_job, jobs)}
    checks: dict[str, dict[str, Any]] = {}
    cells: list[dict[str, Any]] = []
    for ratio in ratios:
        mine = [r for r in calibrated if r["ratio"] == ratio]
        reached = float(np.median([r["R"] / r["R_target"] for r in mine if r["R"]]))
        failed = sum(not r["R"] for r in mine)
        k_net = float(np.median([r["reading"]["k_net"] for r in mine if r["reading"]]))
        read_sigma = [r["read_sigma_ratio"] for r in mine if r["read_sigma_ratio"] is not None]
        sigma = float(np.median(read_sigma)) if read_sigma else None
        u = runs[ratio]["undisturbed"]
        c = {
            "calibration": {
                "median_ratio": reached,
                "failed": failed,
                "pass": failed == 0 and RATIO_BAND[0] <= reached <= RATIO_BAND[1],
            },
            "pull": {"median_k_net": k_net, "pass": middle[0] <= k_net <= middle[1]},
            "kept_memory": {"correct": u["correct"], "pass": u["correct"] >= MEMORY_FLOOR},
            "read_sigma": {
                "median_ratio": sigma,
                "true_ratio": u["true_sigma_ratio"],
                "pass": sigma is not None and SIGMA_BAND[0] <= sigma <= SIGMA_BAND[1],
            },
        }
        plausible = all(v["pass"] for v in c.values())
        checks[f"{ratio:g}"] = {**c, "plausible": plausible}
        for strength, f in runs[ratio]["flips"].items():
            cells.append(
                {
                    "ratio": ratio,
                    "strength": float(strength),
                    "early": f["early"]["share"],
                    "late": f["late"]["share"],
                    "early_trials": f["early"]["trials"],
                    "late_trials": f["late"]["trials"],
                    "falls": f["early"]["share"] > f["late"]["share"],
                    "plausible": plausible,
                }
            )
    passing = [(c["ratio"], c["strength"]) for c in cells if c["falls"] and c["plausible"]]
    path_cells = sorted({n for cell in passing for n in _neighbours(cell, ratios)})
    verdict = {"pass": bool(passing), "passing_cells": passing, "path_test_cells": path_cells}
    write(
        f"{prefix}_realism",
        {
            "form": form,
            "checks": checks,
            "cells": cells,
            "verdict": verdict,
            "middle": middle,
            "mice_correct": nuisance["correct_percent"],
        },
        commit,
    )
    if form == "flat":
        sweep_report(
            checks, cells, verdict, middle=middle, mice=nuisance["correct_percent"], commit=commit
        )
    print(json.dumps({"verdict": verdict, "checks": checks}, default=_plain, indent=1))


def sweep_report(
    checks: dict[str, Any],
    cells: list[dict[str, Any]],
    verdict: dict[str, Any],
    *,
    middle: list[float],
    mice: float,
    commit: str,
) -> None:
    calibrate = read("sweep_calibrate")
    n = len(sweep_twins()[0])
    latency = list(calibrate["latency"].values())
    lines = [
        "# The Finkelstein toy twins: the depth sweep",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-174 to D-176 (#202), after D-173's first run stopped on two "
        f"checks. {n} twins, one per ALM session with a sigma once decision 5 applies, the "
        f"{len(calibrate['missing'])} others getting none. Each twin's side is read at its "
        "session's median first-lick latency after the go cue, a median over twins of "
        f"{np.median(latency):.3f} s, from {min(latency):.3f} to {max(latency):.3f} s (D-174). "
        "The depth runs from s to r times s over the delay, the mean of the two 1, at end-to-start "
        "ratios r of 1, 2, 3, 5 and 10, a ratio of 1 being static. The push is 0.5, 1 and 2 times "
        "the instruction cue, and a Mini pulse at half a Full one is an assumption (D-173).",
        "",
        "## The realism checks by ratio",
        "",
        "A ratio is plausible when it passes all four (D-176). The sigma check reads the toy's "
        "decoded sigma at its calibrated knob against the session's own, the same measure in the "
        "same window (D-175). The ball's own sigma over the session's is reported and does not "
        f"gate. The pull's band is the ALM sessions' middle half, {middle[0]:.3f} to "
        f"{middle[1]:.3f}, and the mice's plain trials are {mice:.1f}% correct.",
        "",
        "| ratio | R reached over target, failures | median k - k_blur | kept memory at the lick | "
        "read sigma ratio | true sigma ratio, reported | plausible |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {r} | {c['calibration']['median_ratio']:.3f}, {c['calibration']['failed']} | "
            f"{c['pull']['median_k_net']:.3f} | {c['kept_memory']['correct']:.1f}% | "
            + (
                f"{c['read_sigma']['median_ratio']:.3f}"
                if c["read_sigma"]["median_ratio"] is not None
                else "none"
            )
            + f" | {c['read_sigma']['true_ratio']:.3f} | {_yes(c['plausible'])} |"
            for r, c in checks.items()
        ],
        "",
        "## The flip grid",
        "",
        "The share of lick-left distractor trials whose ball ends on the right at the lick, "
        "pooled over the twins. S5's one-session table shows 64% at -1.6 s and 40% at -0.8 s, a "
        "fall.",
        "",
        "| ratio | push, times the cue | early, -1.6 s | late, -0.8 s | falls | plausible |",
        "|---|---|---|---|---|---|",
        *[
            f"| {c['ratio']:g} | {c['strength']:g} | {100 * c['early']:.1f}% of "
            f"{c['early_trials']:,} | {100 * c['late']:.1f}% of {c['late_trials']:,} | "
            f"{_yes(c['falls'])} | {_yes(c['plausible'])} |"
            for c in cells
        ],
        "",
        (
            "Realism passes: "
            + ", ".join(f"ratio {r:g} at {s:g} times the cue" for r, s in verdict["passing_cells"])
            + " give the fall and are plausible. The path test would run at those cells and "
            "their neighbours, "
            + ", ".join(f"({r:g}, {s:g})" for r, s in verdict["path_test_cells"])
            + ", and does not run until Aarushi has seen this grid."
            if verdict["pass"]
            else "Realism does not pass: no plausible cell gives the fall, so the path test "
            "does not run."
        ),
        "",
    ]
    (OUT / "toy_finkelstein_sweep.md").write_text("\n".join(lines), encoding="utf-8")


# --- the three forms side by side, D-177 ----------------------------------------------------------

S5_FALL_POINTS = 100 * (S5_TABLE["early"] - S5_TABLE["late"])  # the yardstick, 24 points
#: A fall of S5's order, half to twice its fall, 12 to 48 points (confirmed with D-179).
S5_ORDER = (0.5 * S5_FALL_POINTS, 2 * S5_FALL_POINTS)


def _fall(cell: dict[str, Any]) -> tuple[float, float]:
    """A cell's fall from the early to the late distractor in points, and twice its standard
    error from the two binomial shares, as a guide to noise."""
    e, n_e, late, n_l = cell["early"], cell["early_trials"], cell["late"], cell["late_trials"]
    se = np.sqrt(e * (1 - e) / n_e + late * (1 - late) / n_l)
    return 100 * (e - late), 200 * se


def _label(form: str, ratio: float) -> str:
    return f"1/{round(1 / ratio):d}" if form == "gate" and ratio < 1 else f"{ratio:g}"


def _finding_line(
    title: str, form: str, cells: list[dict[str, Any]], best: tuple[float, str]
) -> str:
    if not cells:
        return f"- {title}: no fall of that order, its largest {best[0]:.1f} points, {best[1]}."
    shown = ", ".join(
        f"ratio {_label(form, c['ratio'])} and {c['strength']:g} times the cue, "
        f"{_fall(c)[0]:.1f} points from {100 * c['early']:.1f}% to {100 * c['late']:.1f}%"
        + ("" if c["plausible"] else ", not plausible")
        for c in cells
    )
    return f"- {title}: falls of that order at {shown}."


def stage_forms_report(args: argparse.Namespace, commit: str) -> None:
    records = {form: read(f"{prefix}_realism") for form, (prefix, _) in FORMS.items()}
    titles = {
        "flat": "flat wells, depth",
        "quartic": "quartic wells, depth",
        "gate": "flat wells, push gain",
    }
    order = {
        form: [c for c in rec["cells"] if 0.5 * S5_FALL_POINTS <= _fall(c)[0] <= 2 * S5_FALL_POINTS]
        for form, rec in records.items()
    }
    best: dict[str, tuple[float, str]] = {}
    for form, rec in records.items():
        top = max(rec["cells"], key=lambda c: _fall(c)[0])
        best[form] = (
            _fall(top)[0],
            f"ratio {_label(form, top['ratio'])} at "
            f"{top['strength']:g} times the cue, plausible {_yes(top['plausible'])}",
        )
    lines = [
        "# The Finkelstein toy twins: three forms of the gate, side by side",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-174 to D-177 (#202), from the three sweeps' records: the flat "
        "wells with their depth scaled through the delay (D-176), the curved-bottom quartic "
        "wells of T-T28 with their depth scaled the same way, and the flat wells static with the "
        "push's gain falling through the delay, a gate form rather than a depth form (D-177). "
        "Every form has the same 49 twins, the side read at the lick (D-174), the read sigma "
        "check (D-175) and the pushes 0.5, 1 and 2 times the cue, a Mini pulse at half a Full "
        "one an assumption. A depth ratio is the depth at the go cue over the depth at the "
        "delay's start, a gain ratio the push's gain at the go cue over its gain at the delay's "
        "start, each schedule averaging 1.",
        "",
        f"The yardstick is S5's one-session fall of {S5_FALL_POINTS:.0f} points, 64% of lick-left "
        "trials licking right after the early-delay distractor against 40% after the late one. "
        "A fall is in points, early less late, beside twice its standard error from the two "
        "shares.",
        "",
        "## The finding",
        "",
        "A fall of S5's order is read here as within a factor of two of its 24 points, 12 to 48.",
        "",
        *[_finding_line(titles[form], form, order[form], best[form]) for form in FORMS],
        "",
        "In this toy a fall of S5's order comes from the gate form, a push whose gain falls "
        "through the delay, whose shares lie near S5's own, and from deepening only in the stiff "
        "quartic wells and only at the strongest push, from lower shares. The flat wells' depth "
        "gives none. The gate form's cells are not plausible as the read sigma check is applied, "
        "since its static landscape's read sigma is "
        f"{records['gate']['checks']['1']['read_sigma']['median_ratio']:.3f} of the sessions', "
        "while its ball's own is "
        f"{records['gate']['checks']['1']['read_sigma']['true_ratio']:.3f}, within v2's band. "
        "None of the quartic wells' ratios passes the read sigma check.",
        "",
        "## Plausibility by ratio",
        "",
        "A ratio is plausible when it passes calibration, the pull, kept memory at the lick and "
        "the read sigma (D-176). The gate form's landscape is the static flat wells at every gain "
        "ratio, so its checks are the flat sweep's ratio 1. Its read sigma ratio is under the "
        "0.75 floor, while its ball's own sigma ratio is within v2's band, which D-175 reports and "
        "does not gate on. Ratio 5 of the flat wells misses the read sigma floor by 0.00002, noise "
        "against a soft threshold, noted here with the rule left alone.",
        "",
        "| form | ratio | read sigma ratio | true sigma ratio | kept memory | plausible |",
        "|---|---|---|---|---|---|",
        *[
            f"| {titles[form]} | {_label(form, float(k))} | "
            + (
                f"{c['read_sigma']['median_ratio']:.3f}"
                if c["read_sigma"]["median_ratio"] is not None
                else "none"
            )
            + f" | {c['read_sigma']['true_ratio']:.3f} | {c['kept_memory']['correct']:.1f}% | "
            f"{_yes(c['plausible'])} |"
            for form, rec in records.items()
            for k, c in rec["checks"].items()
        ],
        "",
        "## The three grids",
        "",
        "Each cell gives the early and late shares of lick-left distractor trials licking right "
        "at the lick, and the fall in points with twice its standard error.",
        "",
        "| ratio row | push | " + " | ".join(titles[f] for f in FORMS) + " |",
        "|---|---|---|---|---|",
    ]
    by_form = {form: rec["cells"] for form, rec in records.items()}
    for i in range(len(by_form["flat"])):
        cells = {form: by_form[form][i] for form in FORMS}
        row = [f"{i // len(fk.STRENGTHS) + 1}", f"{cells['flat']['strength']:g}"]
        for form in FORMS:
            c = cells[form]
            pts, two_se = _fall(c)
            row.append(
                f"{_label(form, c['ratio'])}: {100 * c['early']:.1f} to "
                f"{100 * c['late']:.1f}, {pts:+.1f} (2 SE {two_se:.1f})"
                + ("" if c["plausible"] else ", not plausible")
            )
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "The path test runs only on a form that produces the fall (D-177), and not on the flat "
        "wells' cells, whose falls are within noise and undone by more push.",
        "",
    ]
    (OUT / "toy_finkelstein_forms.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:20]))


# --- D-178: the true sigma calibrated, on the landscapes the path test can use -------------------

#: Every form's landscapes (D-178): the flat wells and the quartic wells at each depth ratio, the
#: static flat wells being the gate form's, whose push gain is swept on them.
SIGMA_CELLS = tuple((form, r) for form in ("flat", "quartic") for r in fk.RATIOS)


def _sigma_job(job: tuple[str, str, float, float]) -> dict[str, Any]:
    session, form, ratio, h = job
    all_twins, _, latency, _ = sweep_twins()
    twin = next(t for t in all_twins if t.session == session)
    started = time.perf_counter()
    got = fk.knob_and_sigma(twin, landscape_of(form, ratio, h), fk.config(), latency[session])
    tried = [{k: v for k, v in step.items() if k != "reading"} for step in got.pop("tried")]
    return {
        "twin": session,
        "form": form,
        "ratio": ratio,
        "h": h,
        "R_target": twin.R,
        **got,
        "tried": tried,
        "seconds": round(time.perf_counter() - started, 2),
    }


def stage_sigma_calibrate(args: argparse.Namespace, commit: str) -> None:
    all_twins, _, _, missing = sweep_twins()
    jobs = [(t.session, f, r, fk.FLAT_SHAPE["h"]) for f, r in SIGMA_CELLS for t in all_twins]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_sigma_job, jobs))
    write("sigma_calibrate", {"cells": SIGMA_CELLS, "records": records, "missing": missing}, commit)
    for f, r in SIGMA_CELLS:
        mine = [x for x in records if x["form"] == f and x["ratio"] == r]
        ok = [x for x in mine if x["m"] is not None]
        print(
            f"{f} {r:g}: m median {np.median([x['m'] for x in ok]):.2f}, read ratio median "
            f"{np.median([x['read_ratio'] for x in ok]):.3f}, failed {len(mine) - len(ok)}"
        )


def _sigma_realism_job(job: tuple[str, str, float, float]) -> dict[str, Any]:
    """One landscape's undisturbed trials and flips at every twin's calibrated true sigma from
    the record ``stage``, under each push and, on a static landscape, each gain ratio."""
    stage, form, ratio, h = job
    all_twins, counts, latency, _ = sweep_twins()
    calibrated = {
        x["twin"]: x
        for x in read(stage)["records"]
        if x["form"] == form and x["ratio"] == ratio and x.get("h", 1.0) == h and x["m"] is not None
    }
    twins_ = [
        replace(t, sigma=calibrated[t.session]["sigma_true"])
        for t in all_twins
        if t.session in calibrated
    ]
    cfg = fk.config()
    land = landscape_of(form, ratio, h)
    gains = fk.GATE_RATIOS if ratio == 1.0 and form in ("flat", "store") else (1.0,)
    return {
        "form": form,
        "ratio": ratio,
        "h": h,
        "twins": len(twins_),
        "undisturbed": fk.undisturbed_at_lick(twins_, latency, land, cfg),
        "flips": {
            f"{g:g}/{s:g}": fk.flips_at_lick(
                twins_, counts, latency, land, cfg, strength=s, gain_ratio=g
            )
            for g in gains
            for s in fk.STRENGTHS
        },
    }


def _landscape_row(
    run: dict[str, Any], records: list[dict[str, Any]], middle: list[float]
) -> dict[str, Any]:
    """A landscape's checks, its sigma beside the session's, and its flip cells."""
    mine = [
        x
        for x in records
        if x["form"] == run["form"] and x["ratio"] == run["ratio"] and x.get("h", 1.0) == run["h"]
    ]
    ok = [x for x in mine if x["m"] is not None]
    read = [x for x in ok if x["read_ratio"] is not None]
    reached = float(np.median([x["R"] / x["R_target"] for x in ok]))
    k_net = float(np.median([x["reading"]["k_net"] for x in ok]))
    checks = {
        "calibration": {
            "median_ratio": reached,
            "failed": len(mine) - len(ok),
            "pass": len(mine) == len(ok) and RATIO_BAND[0] <= reached <= RATIO_BAND[1],
        },
        "pull": {"median_k_net": k_net, "pass": middle[0] <= k_net <= middle[1]},
        "kept_memory": {
            "correct": run["undisturbed"]["correct"],
            "pass": run["undisturbed"]["correct"] >= MEMORY_FLOOR,
        },
    }
    sigma = {
        "m_median": float(np.median([x["m"] for x in ok])),
        "read_ratio_median": float(np.median([x["read_ratio"] for x in read])),
        "true_ratio": run["undisturbed"]["true_sigma_ratio"],
        "within_10": sum(abs(x["read_ratio"] - 1) <= 0.1 for x in read),
        "within_25": sum(abs(x["read_ratio"] - 1) <= 0.25 for x in read),
        "no_read": len(ok) - len(read),
    }
    cells = []
    for key, f in run["flips"].items():
        gain, strength = (float(v) for v in key.split("/"))
        cell = {
            "early": f["early"]["share"],
            "late": f["late"]["share"],
            "early_trials": f["early"]["trials"],
            "late_trials": f["late"]["trials"],
        }
        fall, two_se = _fall(cell)
        cells.append({"gain": gain, "strength": strength, **cell, "fall": fall, "two_se": two_se})
    return {
        "form": run["form"],
        "ratio": run["ratio"],
        "h": run["h"],
        "twins": run["twins"],
        "checks": checks,
        "sigma": sigma,
        "plausible": all(c["pass"] for c in checks.values()),
        "cells": cells,
    }


def stage_sigma_realism(args: argparse.Namespace, commit: str) -> None:
    records = read("sigma_calibrate")["records"]
    middle = fk._read(fk.NUISANCE)["k_net_middle"]
    jobs = [("sigma_calibrate", f, r, fk.FLAT_SHAPE["h"]) for f, r in SIGMA_CELLS]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        runs = list(pool.map(_sigma_realism_job, jobs))
    out = [_landscape_row(run, records, middle) for run in runs]
    write("sigma_realism", {"landscapes": out, "middle": middle}, commit)
    sigma_report(out, middle, commit)


def _sigma_findings(out: list[dict[str, Any]]) -> list[str]:
    """What the table shows, in sentences: the read sigma twin by twin, kept memory against its
    floor, and the falls of S5's order."""
    within_10 = [x["sigma"]["within_10"] for x in out]
    within_25 = [x["sigma"]["within_25"] for x in out]
    memory = [x["checks"]["kept_memory"]["correct"] for x in out]
    failing = [x for x in out if not x["checks"]["kept_memory"]["pass"]]
    order = [(x, c) for x in out for c in x["cells"] if S5_ORDER[0] <= c["fall"] <= S5_ORDER[1]]
    records = read("sigma_calibrate")["records"]
    miss = [r["R_target"] for r in records if r["m"] is not None and abs(r["read_ratio"] - 1) > 0.1]
    hit = [r["R_target"] for r in records if r["m"] is not None and abs(r["read_ratio"] - 1) <= 0.1]
    high = float(np.mean(np.array(miss) > np.median(miss + hit)))
    biggest = max(((x, c) for x in out for c in x["cells"]), key=lambda p: p[1]["fall"])
    return [
        "The median read sigma lands within 3% of the session's on every landscape, the check's "
        f"own statistic. Twin by twin, {min(within_10)} to {max(within_10)} of "
        f"{out[0]['twins']} are within 10% and {min(within_25)} to {max(within_25)} within 25%. "
        f"The misses lean to twins of high R: {100 * high:.0f}% of them are above the median R, "
        f"their median R {np.median(miss):.2f} against {np.median(hit):.2f} for the rest, and "
        "a high R twin's read sigma can jump between nearby true sigmas, so the bisection keeps "
        "the closest step it tried.",
        "",
        f"Kept memory at the lick is {min(memory):.1f}% to {max(memory):.1f}% and fails its "
        f"floor of {MEMORY_FLOOR:.1f}% on {len(failing)} of the {len(out)} landscapes, so "
        f"{'no landscape is' if len(failing) == len(out) else 'not every landscape is'} "
        "plausible. Matching the session's read sigma takes a ball 1.2 to 2.8 times noisier "
        "than the session's sigma, which forgets more of the cue.",
        "",
        f"{len(order)} cells fall by S5's order, {S5_ORDER[0]:.0f} to {S5_ORDER[1]:.0f} points. "
        "The largest fall is "
        f"{biggest[1]['fall']:.1f} points ({biggest[1]['two_se']:.1f} at 2 SE), on the "
        f"{_sigma_name(biggest[0])} with push gain ratio {_label('gate', biggest[1]['gain'])} at "
        f"{biggest[1]['strength']:g} times the cue.",
        "",
    ]


def _sigma_name(x: dict[str, Any]) -> str:
    if (x["form"], x["ratio"]) == ("flat", 1.0):
        return "flat wells, static"
    return f"{x['form']} wells, depth ratio {x['ratio']:g}"


def sigma_report(out: list[dict[str, Any]], middle: list[float], commit: str) -> None:
    def name(x: dict[str, Any]) -> str:
        if (x["form"], x["ratio"]) == ("flat", 1.0):
            return "flat wells, static"
        return f"{x['form']} wells, depth ratio {x['ratio']:g}"

    lines = [
        "# The Finkelstein toy twins: the true sigma calibrated (D-178)",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-178 (#202). Each twin's true sigma is calibrated with its R knob "
        "so that the toy's read sigma, the multi-lag sigma of its decoded plain trials, comes "
        "within 5% of its session's read sigma, the same measure on both. The sigma check is "
        "then met by construction and does not gate, and the true sigma is reported beside it. "
        "It runs on every form's landscapes: the flat and the quartic wells at each depth ratio, "
        "the static flat wells carrying the gate form's falling push gain. A landscape is "
        "plausible when calibration, the pull, inside "
        f"{middle[0]:.3f} to {middle[1]:.3f}, and kept memory at the lick, at least "
        f"{MEMORY_FLOOR:.1f}%, pass.",
        "",
        "| landscape | twins | true sigma over the session's, median | read sigma over the "
        "session's | R reached over target | k - k_blur | kept memory | plausible |",
        "|---|---|---|---|---|---|---|---|",
        *[
            f"| {name(x)} | {x['twins']} | {x['sigma']['m_median']:.2f} | "
            f"{x['sigma']['read_ratio_median']:.3f} | "
            f"{x['checks']['calibration']['median_ratio']:.3f} | "
            f"{x['checks']['pull']['median_k_net']:.3f} | "
            f"{x['checks']['kept_memory']['correct']:.1f}% | {_yes(x['plausible'])} |"
            for x in out
        ],
        "",
        *_sigma_findings(out),
        "## The flips, against S5's 24-point fall",
        "",
        "| landscape | push gain ratio | push, times the cue | early, -1.6 s | late, -0.8 s | "
        "fall, points (2 SE) |",
        "|---|---|---|---|---|---|",
        *[
            f"| {name(x)} | {_label('gate', c['gain'])} | {c['strength']:g} | "
            f"{100 * c['early']:.1f}% | {100 * c['late']:.1f}% | {c['fall']:+.1f} "
            f"({c['two_se']:.1f}) |"
            for x in out
            for c in x["cells"]
        ],
        "",
    ]
    (OUT / "toy_finkelstein_sigma.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:14]))


# --- D-180: the flat wells' barrier height swept, the true sigma calibrated at each ------------

#: The barrier heights between the flat bottoms (D-180), 1 being the v2 toy's.
H_VALUES = (1.0, 2.0, 4.0, 8.0)


def _h_record(ratios: Sequence[float]) -> str:
    return "h_calibrate" if tuple(ratios) == (1.0,) else "h_calibrate_depth"


def stage_h_calibrate(args: argparse.Namespace, commit: str) -> None:
    """D-178's calibration on the flat wells at every barrier height of D-180, static unless
    ``--ratios`` names the depth ratios too."""
    ratios = tuple(float(v) for v in args.ratios.split(","))
    all_twins, _, _, missing = sweep_twins()
    cells = [("flat", r, h) for h in H_VALUES for r in ratios]
    jobs = [(t.session, f, r, h) for f, r, h in cells for t in all_twins]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_sigma_job, jobs))
    write(_h_record(ratios), {"cells": cells, "records": records, "missing": missing}, commit)
    for _, r, h in cells:
        ok = [x for x in records if x["ratio"] == r and x["h"] == h and x["m"] is not None]
        print(
            f"h {h:g}, ratio {r:g}: m median {np.median([x['m'] for x in ok]):.2f}, read "
            f"ratio median {np.median([x['read_ratio'] for x in ok]):.3f}, {len(ok)} of "
            f"{len(all_twins)} calibrated"
        )


def h_records() -> list[dict[str, Any]]:
    """The barrier height sweep's calibration records, static and, once run, the depth ratios."""
    out = list(read("h_calibrate")["records"])
    if (OUT / "runs" / "toy_finkelstein_h_calibrate_depth.json.gz").exists():
        out += read("h_calibrate_depth")["records"]
    return out


def choose_truths(
    rows: list[dict[str, Any]], band: tuple[float, float] | None = None
) -> dict[str, Any]:
    """D-180's truths: among plausible landscapes, the gate cell, static with a falling gain, with
    the largest fall, and the depth cell, deepening with a constant gain, with the largest. With
    ``band``, D-183's, only a cell whose fall lies in it counts, S5's order of 12 to 48 points."""

    def kind(x: dict[str, Any], c: dict[str, Any]) -> str | None:
        if x["ratio"] == 1.0 and c["gain"] < 1.0:
            return "gate"
        if x["ratio"] > 1.0 and c["gain"] == 1.0:
            return "depth"
        return None

    out: dict[str, Any] = {}
    for name in ("gate", "depth"):
        cells = [
            (x, c)
            for x in rows
            if x["plausible"]
            for c in x["cells"]
            if kind(x, c) == name and (band is None or band[0] <= c["fall"] <= band[1])
        ]
        if not cells:
            out[name] = None
            continue
        x, c = max(cells, key=lambda p: p[1]["fall"])
        out[name] = {
            "form": x["form"],
            "h": x["h"],
            "ratio": x["ratio"],
            "gain": c["gain"],
            "strength": c["strength"],
            "fall": c["fall"],
            "two_se": c["two_se"],
            "early": c["early"],
            "late": c["late"],
        }
    return out


def stage_h_realism(args: argparse.Namespace, commit: str) -> None:
    """D-180's grid: every barrier height and depth ratio's checks and flips at the calibrated
    true sigma, and the truths it gives D-179."""
    records = h_records()
    middle = fk._read(fk.NUISANCE)["k_net_middle"]
    cells = sorted({(x["ratio"], x["h"]) for x in records}, key=lambda c: (c[1], c[0]))
    stage = {1.0: "h_calibrate"}
    jobs = [(stage.get(r, "h_calibrate_depth"), "flat", r, h) for r, h in cells]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        runs = list(pool.map(_sigma_realism_job, jobs))
    rows = [_landscape_row(run, records, middle) for run in runs]
    truths = choose_truths(rows)
    write("h_realism", {"landscapes": rows, "middle": middle, "truths": truths}, commit)
    h_report(rows, truths, middle, commit)


def _h_trend(rows: list[dict[str, Any]]) -> str:
    """How kept memory, the true sigma and the ball's own sigma move with the barrier on the
    static wells."""
    static = sorted((x for x in rows if x["ratio"] == 1.0), key=lambda x: x["h"])
    memory = ", ".join(f"{x['checks']['kept_memory']['correct']:.1f}%" for x in static)
    heights = ", ".join(f"{x['h']:g}" for x in static)
    first, last = static[0]["sigma"], static[-1]["sigma"]
    return (
        f"On the static wells kept memory is {memory} at h {heights}. The true sigma that "
        f"matches the read rises with the barrier, {first['m_median']:.2f} to "
        f"{last['m_median']:.2f} times the session's, while the ball's own multi-lag sigma in "
        f"the delay's last 600 ms falls, {first['true_ratio']:.2f} to {last['true_ratio']:.2f} "
        "of the true sigma that drives it. A taller barrier holds the ball closer inside its "
        "well, so the same read sigma takes more driving noise, which carries the ball over the "
        "barrier more often."
    )


def stage_h_report(args: argparse.Namespace, commit: str) -> None:
    """The grid's report rebuilt from its record, at the commit that built the record."""
    rec = read("h_realism")
    h_report(rec["landscapes"], rec["truths"], rec["middle"], rec["revision"])


def _h_name(x: dict[str, Any]) -> str:
    depth = "static" if x["ratio"] == 1.0 else f"depth ratio {x['ratio']:g}"
    return f"h {x['h']:g}, {depth}"


def h_report(
    rows: list[dict[str, Any]], truths: dict[str, Any], middle: list[float], commit: str
) -> None:
    kept = [x for x in rows if x["checks"]["kept_memory"]["pass"]]
    plausible = [x for x in rows if x["plausible"]]
    memory = [x["checks"]["kept_memory"]["correct"] for x in rows]

    def truth_line(name: str) -> str:
        t = truths.get(name)
        if t is None:
            return f"No plausible {name} cell, so there is no {name} truth."
        gain = f"push gain ratio {_label('gate', t['gain'])}, " if name == "gate" else ""
        depth = "static" if t["ratio"] == 1.0 else f"depth ratio {t['ratio']:g}"
        return (
            f"The {name} truth is h {t['h']:g}, {depth}, {gain}at {t['strength']:g} times the "
            f"cue, falling {t['fall']:.1f} points ({t['two_se']:.1f} at 2 SE), "
            f"{100 * t['early']:.1f}% early to {100 * t['late']:.1f}% late."
        )

    lines = [
        "# The Finkelstein toy twins: the barrier height swept (D-180)",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-180 (#202). The flat wells' barrier between their bottoms is "
        f"{', '.join(f'{h:g}' for h in H_VALUES)} high, at the depth ratios of D-176, each twin's "
        "true sigma calibrated under D-178 so that its read sigma matches its session's. A "
        "landscape is plausible when calibration, the pull, inside "
        f"{middle[0]:.3f} to {middle[1]:.3f}, and kept memory at the lick, at least "
        f"{MEMORY_FLOOR:.1f}%, pass, the read sigma being matched by construction. D-179's "
        "truths are the plausible gate cell, static with a falling push gain, and the plausible "
        "depth cell, deepening with a constant gain, each with the largest fall.",
        "",
        f"Kept memory at the lick is {min(memory):.1f}% to {max(memory):.1f}% and passes its "
        f"floor on {len(kept)} of the {len(rows)} landscapes, {len(plausible)} of them "
        "plausible. "
        + (
            "No landscape keeps memory at any h, which says the read sigma is not the ball's "
            "noise, a question about the noise estimator before it is one about the toy, and the "
            "work stops here (D-180)."
            if not kept
            else f"{truth_line('gate')} {truth_line('depth')}"
        ),
        "",
        _h_trend(rows),
        "",
        "| landscape | twins | true sigma over the session's, median | read sigma over the "
        "session's | R reached over target | k - k_blur | kept memory | plausible |",
        "|---|---|---|---|---|---|---|---|",
        *[
            f"| {_h_name(x)} | {x['twins']} | {x['sigma']['m_median']:.2f} | "
            f"{x['sigma']['read_ratio_median']:.3f} | "
            f"{x['checks']['calibration']['median_ratio']:.3f} | "
            f"{x['checks']['pull']['median_k_net']:.3f} | "
            f"{x['checks']['kept_memory']['correct']:.1f}% | {_yes(x['plausible'])} |"
            for x in rows
        ],
        "",
        "## The flips, against S5's 24-point fall",
        "",
        "| landscape | push gain ratio | push, times the cue | early, -1.6 s | late, -0.8 s | "
        "fall, points (2 SE) |",
        "|---|---|---|---|---|---|",
        *[
            f"| {_h_name(x)} | {_label('gate', c['gain'])} | {c['strength']:g} | "
            f"{100 * c['early']:.1f}% | {100 * c['late']:.1f}% | {c['fall']:+.1f} "
            f"({c['two_se']:.1f}) |"
            for x in rows
            for c in x["cells"]
        ],
        "",
    ]
    (OUT / "toy_finkelstein_h.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:6]))


# --- D-182: the read sigma taken apart at h 1 static, and a spread of ramps injected ----------


def _decompose_job(job: tuple[str, bool]) -> dict[str, Any]:
    session, ramp = job
    all_twins, _, latency, _ = sweep_twins()
    twin = next(t for t in all_twins if t.session == session)
    x = next(
        r
        for r in read("h_calibrate")["records"]
        if r["twin"] == session and r["h"] == 1.0 and r["ratio"] == 1.0
    )
    return fk.decomposition(
        replace(twin, sigma=x["sigma_true"]),
        fk.wells_at(1.0, 1.0),
        fk.config(),
        latency[session],
        lam=x["lam"],
        ramp=ramp,
    )


def _variance(fit: dict[str, Any]) -> float:
    """The straight line's sigma squared, its slope per second."""
    return float(fit["line_slope"]) / ss.SETTINGS.bin_s


def _med(values: Sequence[float | None]) -> float | None:
    """The median of the values that are numbers, skipping a twin whose line is empty."""
    v = [x for x in values if x is not None and np.isfinite(x)]
    return float(np.median(v)) if v else None


def _decompose_summary(records: list[dict[str, Any]], ramp: bool) -> dict[str, Any]:
    mine = [r for r in records if r["ramp"] == ramp and not r["failure"]]
    read_v = [_variance(r["read"]) for r in mine]
    parts = {
        "inside a well": [_variance(r["within"]) for r in mine],
        "crossings": [_variance(r["ball"]) - _variance(r["within"]) for r in mine],
        "decode error": [_variance(r["read"]) - _variance(r["ball"]) for r in mine],
    }
    out: dict[str, Any] = {
        "twins": len(mine),
        "none_inside": sorted(r["twin"] for r in mine if r["within"]["trials"] == 0),
        "crossing_share": _med([r["crossing_share"] for r in mine]),
        "sigma_true": _med([r["sigma_true_rescaled"] for r in mine]),
        "expected_quadratic": _med([r["expected_quadratic"] for r in mine]),
        "read_variance": _med(read_v),
        "parts": {k: _med(v) for k, v in parts.items()},
        "shares": {
            k: _med([p / q for p, q in zip(v, read_v, strict=True) if q > 0])
            for k, v in parts.items()
        },
    }
    for name in ("read", "ball", "within", "seen"):
        fits = [r[name] for r in mine]
        out[name] = {
            "sigma_line": _med([f["sigma_line"] for f in fits]),
            "sigma_linear": _med([f["sigma_linear"] for f in fits]),
            "quadratic": _med([f["quadratic"] for f in fits]),
            "above_zero": sum(f["interval"][0] > 0 for f in fits),
            "below_zero": sum(f["interval"][1] < 0 for f in fits),
            "linear_not_positive": sum(f["sigma_linear"] is None for f in fits),
        }
    return out


def stage_decompose(args: argparse.Namespace, commit: str) -> None:
    """D-182's toy run: every twin at h 1 static, without and with the spread of ramps."""
    names = [t.session for t in sweep_twins()[0]]
    jobs = [(n, ramp) for ramp in (False, True) for n in names]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_decompose_job, jobs))
    summaries = {
        "none": _decompose_summary(records, False),
        "ramp": _decompose_summary(records, True),
    }
    write(
        "decompose",
        {"ramp_lag_s": fk.RAMP_LAG_S, "summaries": summaries, "records": records},
        commit,
    )
    decompose_report(summaries, records, commit)


def decompose_report(
    summaries: dict[str, dict[str, Any]], records: list[dict[str, Any]], commit: str
) -> None:
    plain, ramp = summaries["none"], summaries["ramp"]
    failed = sorted({r["twin"] for r in records if r["failure"]})

    def row(label: str, s: dict[str, Any], name: str) -> str:
        f = s[name]
        return (
            f"| {label} | {_f3(f['sigma_line'])} | {_f3(f['sigma_linear'])} | "
            f"{_f5(f['quadratic'])} | {f['above_zero']} | {f['below_zero']} | "
            f"{f['linear_not_positive']} |"
        )

    lines = [
        "# The Finkelstein toy twins: the read sigma taken apart (D-182)",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-182 (#202), on every twin at h 1 static, its true sigma and knob "
        "as D-180's calibration set them. Every line is the multi-lag line on the drift trials' "
        "last 600 ms, lags 1 to 8, beside D-182's quadratic fit, in the decode's rescaled units. "
        "The read is the decode's line, the registered read sigma. The ball is the same line on "
        "the ball's own binned positions, rescaled as the decode is. Inside a well is the "
        "ball's line on the drift trials that keep one sign through the window, so crossings "
        "are the ball's variance less that, and decode error the read's less the ball's, each a "
        "difference of slopes and not a clean split, since the trials that stay are the calmer "
        "ones. "
        + (f"Twins without a decode: {', '.join(failed)}. " if failed else "")
        + f"{plain['twins']} twins.",
        "",
        "## Without a ramp",
        "",
        f"The median true sigma in rescaled units is {_f3(plain['sigma_true'])}, and the median "
        f"share of drift trials that cross the barrier in the window is "
        f"{100 * plain['crossing_share']:.0f}%. The median read variance per second, sigma "
        f"squared, is {_f3(plain['read_variance'])}, and as a share of each twin's read: "
        + ", ".join(f"{k} {_f3(v)}" for k, v in plain["shares"].items())
        + " (medians, so they need not sum to 1)."
        + (
            f" {', '.join(plain['none_inside'])} has no drift trial that stays inside one well "
            "through the window and is left out of the parts."
            if plain["none_inside"]
            else ""
        )
        + (
            " The decode's read is below the ball's own line, so decode error takes variance "
            "away rather than adding it."
            if (plain["shares"]["decode error"] or 0.0) < 0
            else ""
        ),
        "",
        "## With a spread of ramps",
        "",
        "Each trial's cells read the ball plus a ramp from the window's start, its velocity "
        "drawn from a normal whose standard deviation is the twin's true sigma over the square "
        f"root of {fk.RAMP_LAG_S:g} s, so that at lag 8 the ramp adds as much variance as the "
        "noise driving the ball. The ball itself is unchanged. Seen is the line on the positions "
        "the cells read, the ball plus its ramp, before the decode. The quadratic term the ramp "
        f"puts there is known, median {_f5(ramp['expected_quadratic'])} per lag squared.",
        "",
        "| line | sigma, straight line, median | sigma, linear term, median | quadratic, median "
        "| quadratic above zero | below zero | linear term not positive |",
        "|---|---|---|---|---|---|---|",
        row("ball, no ramp", plain, "ball"),
        row("read, no ramp", plain, "read"),
        row("seen, ramp", ramp, "seen"),
        row("read, ramp", ramp, "read"),
        "",
    ]
    (OUT / "toy_finkelstein_decompose.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


def _f3(v: float | None) -> str:
    return "none" if v is None else f"{v:.3f}"


def _f5(v: float | None) -> str:
    return "none" if v is None else f"{v:.5f}"


# --- D-183: Chen's fitted store as the twins' landscape ------------------------------------------


def _store_record(ratios: Sequence[float]) -> str:
    return "store_calibrate" if tuple(ratios) == (1.0,) else "store_calibrate_depth"


def stage_store_calibrate(args: argparse.Namespace, commit: str) -> None:
    """D-178's calibration on Chen's fitted store (D-183), static unless ``--ratios`` names the
    depth ratios too."""
    ratios = tuple(float(v) for v in args.ratios.split(","))
    all_twins, _, _, missing = sweep_twins()
    jobs = [(t.session, "store", r, fk.FLAT_SHAPE["h"]) for r in ratios for t in all_twins]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_sigma_job, jobs))
    write(
        _store_record(ratios),
        {"ratios": ratios, "fit": fk.CHEN_FIT_COMMIT, "records": records, "missing": missing},
        commit,
    )
    for r in ratios:
        ok = [x for x in records if x["ratio"] == r and x["m"] is not None]
        print(
            f"store, ratio {r:g}: m median {np.median([x['m'] for x in ok]):.2f}, read ratio "
            f"median {np.median([x['read_ratio'] for x in ok]):.3f}, {len(ok)} of "
            f"{len(all_twins)} calibrated"
        )


def side_by_side() -> dict[str, Any]:
    """The two datasets' read sigma and units recording, Finkelstein's ALM twins beside Chen's
    standard-task twins, as their nuisance records give them."""
    chen = [t for t in v2_twins.load()[0] if t.standard]
    fink = sweep_twins()[0]
    out = {}
    for name, ts in (("Finkelstein, ALM", fink), ("Chen, standard task", chen)):
        sigma = np.array([t.sigma for t in ts])
        units = np.array([t.units for t in ts])
        out[name] = {
            "twins": len(ts),
            "sigma_median": float(np.median(sigma)),
            "sigma_middle": [float(v) for v in np.percentile(sigma, [25, 75])],
            "units_median": float(np.median(units)),
            "R_median": float(np.median([t.R for t in ts])),
        }
    return out


def at_read_sigma(records: list[dict[str, Any]], all_twins: Sequence[Twin]) -> dict[str, Any]:
    """Kept memory and the toy's read sigma at the calibration's first step, each twin's true
    sigma equal to its session's read sigma, as #183 took it, pooled over the twins' undisturbed
    trials as kept memory is. Read from the calibration's record, with no run of its own."""
    n = {t.session: t.undisturbed for t in all_twins}
    first = [(r["twin"], r["tried"][0]) for r in records if r["tried"][0]["m"] == 1.0]
    weight = np.array([n[s] for s, _ in first], dtype=float)
    correct = np.array([step["correct"] for _, step in first])
    reads = [step["read_ratio"] for _, step in first if step["read_ratio"] is not None]
    return {
        "twins": len(first),
        "kept_memory": 100.0 * float((weight * correct).sum() / weight.sum()),
        "read_ratio_median": float(np.median(reads)),
    }


def stage_store_memory(args: argparse.Namespace, commit: str) -> None:
    """D-183's first check: kept memory at the lick on Chen's static store at each twin's
    calibrated true sigma, against the 78.6% floor, before anything else runs, with the
    calibration and the pull from the calibration's record. If memory fails, the two datasets'
    read sigma side by side."""
    records = read("store_calibrate")["records"]
    middle = fk._read(fk.NUISANCE)["k_net_middle"]
    all_twins, _, latency, _ = sweep_twins()
    calibrated = {x["twin"]: x for x in records if x["m"] is not None}
    twins_ = [
        replace(t, sigma=calibrated[t.session]["sigma_true"])
        for t in all_twins
        if t.session in calibrated
    ]
    undisturbed = fk.undisturbed_at_lick(twins_, latency, fk.store_at(1.0), fk.config())
    run = {
        "form": "store",
        "ratio": 1.0,
        "h": fk.FLAT_SHAPE["h"],
        "twins": len(twins_),
        "undisturbed": undisturbed,
        "flips": {},
    }
    row = _landscape_row(run, records, middle)
    kept = row["checks"]["kept_memory"]["pass"]
    out = {
        "landscape": row,
        "side_by_side": None if kept else side_by_side(),
        "at_read_sigma": at_read_sigma(records, all_twins),
    }
    write("store_memory", out, commit)
    store_report(out, middle, commit)


def store_report(out: dict[str, Any], middle: list[float], commit: str) -> None:
    row = out["landscape"]
    land = fk.store_at(1.0)
    memory = row["checks"]["kept_memory"]["correct"]
    lines = [
        "# The Finkelstein toy twins on Chen's fitted store (D-183)",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-183 (#202). The landscape is Chen's fitted store, the v2 fit at "
        f"{fk.CHEN_FIT_COMMIT}, its spline as fitted over its fitted range, {land.lo:.2f} to "
        f"{land.hi:.2f}, with stable points at {land.left:.2f} and {land.right:.2f} and the "
        f"hill between them at {land.boundary:.3f}. Each trial is held at its instructed side's "
        "stable point through the sample and runs from there, the ball reflecting at the "
        "range's ends, and its side is read at the hill. Each twin's true sigma is calibrated "
        "under D-178 so that its read sigma matches its session's. The first check is kept "
        f"memory at the lick against the {MEMORY_FLOOR:.1f}% floor, before anything else runs.",
        "",
        "| twins | true sigma over the session's, median | read sigma over the session's | R "
        "reached over target | k - k_blur | kept memory | plausible |",
        "|---|---|---|---|---|---|---|",
        f"| {row['twins']} | {row['sigma']['m_median']:.2f} | "
        f"{row['sigma']['read_ratio_median']:.3f} | "
        f"{row['checks']['calibration']['median_ratio']:.3f} | "
        f"{row['checks']['pull']['median_k_net']:.3f} | {memory:.1f}% | "
        f"{_yes(row['plausible'])} |",
        "",
        f"Kept memory is {memory:.1f}%, "
        + (
            f"above its floor, so the sweep of D-183 can follow. The pull, inside {middle[0]:.3f} "
            f"to {middle[1]:.3f}, and calibration "
            f"{'pass' if row['plausible'] else 'do not both pass'}."
            if row["checks"]["kept_memory"]["pass"]
            else "below its floor even on Chen's store at Finkelstein's read sigma, so the sweep "
            "does not run, and the two datasets' read sigma stand side by side below (D-183)."
        ),
        "",
        f"From the calibration's own first step, where each twin's true sigma equals its "
        f"session's read sigma, as #183 took it on Chen, kept memory on the store is "
        f"{out['at_read_sigma']['kept_memory']:.1f}% over {out['at_read_sigma']['twins']} twins, "
        f"while the toy's read sigma is then {out['at_read_sigma']['read_ratio_median']:.3f} of "
        "the session's at the median. Matching the session's read sigma takes a true sigma "
        f"{row['sigma']['m_median']:.2f} times it, and that noise costs the memory. These come "
        "from the calibration's record, with no run of their own.",
        "",
    ]
    if out["side_by_side"]:
        lines += [
            "| dataset | twins | read sigma, median (middle half) | R, median | units recording, "
            "median |",
            "|---|---|---|---|---|",
            *[
                f"| {name} | {s['twins']} | {s['sigma_median']:.3f} ({s['sigma_middle'][0]:.3f} "
                f"to {s['sigma_middle'][1]:.3f}) | {s['R_median']:.3f} | {s['units_median']:.0f} |"
                for name, s in out["side_by_side"].items()
            ],
            "",
        ]
    (OUT / "toy_finkelstein_store.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[8:]))


def store_records() -> list[dict[str, Any]]:
    """Chen's store's knob records at m = 1 (D-184), every depth ratio."""
    out: list[dict[str, Any]] = read("store_knob")["records"]
    return out


def _knob_job(job: tuple[str, float]) -> dict[str, Any]:
    """One twin's R knob on Chen's store at depth ratio ``ratio``, its true sigma its session's
    read sigma (D-184), in the calibration record's form, m being 1."""
    session, ratio = job
    all_twins, _, latency, _ = sweep_twins()
    twin = next(t for t in all_twins if t.session == session)
    started = time.perf_counter()
    got = fk.knob_at_lick(twin, fk.store_at(ratio), fk.config(), latency[session])
    reading = got["reading"]
    read = None if not reading or reading["sigma"] is None else reading["sigma"] / twin.sigma
    ok = got["R"] is not None and bool(np.isfinite(got["R"]))
    return {
        "twin": session,
        "form": "store",
        "ratio": ratio,
        "h": fk.FLAT_SHAPE["h"],
        "R_target": twin.R,
        "m": 1.0 if ok else None,
        "sigma_true": twin.sigma,
        "lam": got["lam"],
        "R": got["R"],
        "read_ratio": read,
        "reading": reading,
        "correct": got["correct"],
        "tried": got["tried"],
        "seconds": round(time.perf_counter() - started, 2),
    }


def stage_store_knob(args: argparse.Namespace, commit: str) -> None:
    """D-184's calibration on Chen's store: each twin's R knob at every depth ratio, its true
    sigma its session's read sigma."""
    all_twins, _, _, missing = sweep_twins()
    jobs = [(t.session, r) for r in fk.RATIOS for t in all_twins]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_knob_job, jobs))
    write(
        "store_knob",
        {"ratios": fk.RATIOS, "fit": fk.CHEN_FIT_COMMIT, "records": records, "missing": missing},
        commit,
    )
    for r in fk.RATIOS:
        ok = [x for x in records if x["ratio"] == r and x["m"] is not None]
        reads = [x["read_ratio"] for x in ok if x["read_ratio"] is not None]
        print(
            f"store, ratio {r:g}: R reached over target median "
            f"{np.median([x['R'] / x['R_target'] for x in ok]):.3f}, toy read sigma over true "
            f"median {np.median(reads):.3f}, {len(ok)} of "
            f"{len(all_twins)}"
        )


def stage_store_realism(args: argparse.Namespace, commit: str) -> None:
    """D-183's sweep on Chen's store at m = 1 (D-184): every depth ratio's checks and flips, the
    gain ratios on the static store, and the truths of S5's order it gives D-179."""
    records = store_records()
    middle = fk._read(fk.NUISANCE)["k_net_middle"]
    ratios = sorted({x["ratio"] for x in records})
    jobs = [("store_knob", "store", r, fk.FLAT_SHAPE["h"]) for r in ratios]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        runs = list(pool.map(_sigma_realism_job, jobs))
    rows = [_landscape_row(run, records, middle) for run in runs]
    truths = choose_truths(rows, S5_ORDER)
    write("store_realism", {"landscapes": rows, "middle": middle, "truths": truths}, commit)
    store_sweep_report(rows, truths, middle, commit)


def _store_finding(rows: list[dict[str, Any]]) -> list[str]:
    """The finding of the sweep (D-179, D-185), in its own paragraph, as a finding about the model
    on the toy and not about mice, its numbers from the rows."""
    static = next(x for x in rows if x["ratio"] == 1.0)
    gate = max((c for c in static["cells"] if c["gain"] < 1.0), key=lambda c: c["fall"])
    depth = [c for x in rows if x["ratio"] > 1.0 for c in x["cells"]]
    rises = [-c["fall"] for c in depth]
    return [
        "## The finding",
        "",
        "On Chen's fitted store, each twin's true sigma its session's read sigma, only a push "
        "whose gain falls through the delay reproduces S5's fall. At gain ratio "
        f"{_label('gate', gate['gain'])} and {gate['strength']:g} times the cue the flip share "
        f"falls {gate['fall']:.1f} points, from {100 * gate['early']:.1f}% at the early "
        f"distractor to {100 * gate['late']:.1f}% at the late, against S5's 64% to 40%. "
        "Deepening the store never does: at every depth ratio from "
        f"{min(x['ratio'] for x in rows if x['ratio'] > 1.0):g} to "
        f"{max(x['ratio'] for x in rows):g} and every push "
        + (
            f"the flip share rises from early to late, by {min(rises):.1f} to {max(rises):.1f} "
            "points, much as on the static store at a constant gain."
            if min(rises) > 0
            else f"the change from early to late runs from {-max(rises):+.1f} to "
            f"{-min(rises):+.1f} points."
        )
        + " This is a finding about the model on the toy and not about mice: in this engine, on "
        "this landscape, the distractor's fall comes from the push's gain and not from the "
        "landscape's depth.",
        "",
    ]


def _store_pull() -> list[str]:
    """How strongly Chen's store pulls where the plan sits, beside the push: the drift's slope
    at each stable point and its time constant, and the largest drift between the two wells,
    against the push of 1 times the cue."""
    land = fk.store_at(1.0)
    h = 1e-3
    rows = []
    for name, z in (("left", land.left), ("right", land.right)):
        slope = float(land.drift(np.array([z + h]))[0] - land.drift(np.array([z - h]))[0]) / (2 * h)
        rows.append(f"| {name} stable point, {z:.3f} | {slope:.3f} | {-1 / slope:.2f} |")
    between = float(np.abs(land.drift(np.linspace(land.left, land.right, 401))).max())
    cue = fk.config().trial.cue_c0
    return [
        "## The store's pull",
        "",
        "| where | drift's slope (per second) | time constant (s) |",
        "|---|---|---|",
        *rows,
        "",
        f"Between the two wells the drift is at most {between:.2f} per second, against the push "
        f"of {cue:g} per second at 1 times the cue over its 0.4 s pulse. Deepening the store to "
        f"10 times its start scales the drift by at most {fk._mean_one(10.0)[1]:.2f} at the go "
        "cue.",
        "",
    ]


def stage_store_report(args: argparse.Namespace, commit: str) -> None:
    """The store sweep's report rebuilt from its record, at the commit that built the record."""
    rec = read("store_realism")
    store_sweep_report(rec["landscapes"], rec["truths"], rec["middle"], rec["revision"])


def store_sweep_report(
    rows: list[dict[str, Any]], truths: dict[str, Any], middle: list[float], commit: str
) -> None:
    def name(x: dict[str, Any]) -> str:
        return "static" if x["ratio"] == 1.0 else f"depth ratio {x['ratio']:g}"

    def truth_line(kind: str) -> str:
        t = truths.get(kind)
        if t is None:
            return f"No plausible {kind} cell falls by S5's order, so there is no {kind} truth."
        gain = f"push gain ratio {_label('gate', t['gain'])}, " if kind == "gate" else ""
        return (
            f"The {kind} truth is Chen's store, {name(t)}, {gain}at {t['strength']:g} times the "
            f"cue, falling {t['fall']:.1f} points ({t['two_se']:.1f} at 2 SE), "
            f"{100 * t['early']:.1f}% early to {100 * t['late']:.1f}% late."
        )

    lines = [
        "# The Finkelstein toy twins on Chen's fitted store: the sweep (D-183, D-184)",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{commit[:7]} under D-183 and D-184 (#202), on Chen's fitted store as "
        "`toy_finkelstein_store.md` sets it out, at the depth ratios of D-176, the pushes at 0.5, "
        "1 and 2 times the cue and, on the static store, the gain ratios of D-177, the flips read "
        "at the lick. Each twin's true sigma is its session's read sigma, m = 1, as #183 took it "
        "on Chen (D-184), and its R knob is calibrated to its session's R. The toy's read sigma "
        "over its true sigma is reported beside the checks as a known limit of the toy decode and "
        "does not gate. A landscape is plausible when calibration, the pull, inside "
        f"{middle[0]:.3f} to {middle[1]:.3f}, and kept memory at the lick, at least "
        f"{MEMORY_FLOOR:.1f}%, pass. D-179's truths are the plausible gate and depth cells with "
        f"the largest fall inside S5's order, {S5_ORDER[0]:.0f} to {S5_ORDER[1]:.0f} points.",
        "",
        f"{truth_line('gate')} {truth_line('depth')}",
        "",
        "At m = 1 the toy reads no sigma, its multi-lag slope not positive, from "
        + ", ".join(f"{x['sigma']['no_read']} twins at {name(x)}" for x in rows)
        + ". Their knob is calibrated on R all the same, and the read-to-true ratio is over the "
        "rest.",
        "",
        "| landscape | twins | the toy's read sigma over its true sigma, median, a known limit "
        "| R reached over target | k - k_blur | kept memory | plausible |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {name(x)} | {x['twins']} | {x['sigma']['read_ratio_median']:.3f} | "
            f"{x['checks']['calibration']['median_ratio']:.3f} | "
            f"{x['checks']['pull']['median_k_net']:.3f} | "
            f"{x['checks']['kept_memory']['correct']:.1f}% | {_yes(x['plausible'])} |"
            for x in rows
        ],
        "",
        *_store_finding(rows),
        *_store_pull(),
        "## The flips, against S5's 24-point fall",
        "",
        "| landscape | push gain ratio | push, times the cue | early, -1.6 s | late, -0.8 s | "
        "fall, points (2 SE) |",
        "|---|---|---|---|---|---|",
        *[
            f"| {name(x)} | {_label('gate', c['gain'])} | {c['strength']:g} | "
            f"{100 * c['early']:.1f}% | {100 * c['late']:.1f}% | {c['fall']:+.1f} "
            f"({c['two_se']:.1f}) |"
            for x in rows
            for c in x["cells"]
        ],
        "",
    ]
    (OUT / "toy_finkelstein_store_sweep.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:6]))


# --- D-179: the path test, four engine forms on twins of two truths ------------------------------

#: The twins the size curve refits at, each a nested draw, with a recorded seed, from the twins
#: that have a path session under the truth, 32 on the store's gate truth (D-185).
SIZES = (8, 16, 24)
#: The path test's records and report under D-186, the depth and both forms bound to deepening.
#: D-185's first run, without the bound, is ``path_pass`` and ``toy_finkelstein_path.md``, at
#: 781a068.
PASS_RECORD, SIZE_RECORD = "path_pass_deepening", "path_size_deepening"
PATH_REPORT = "toy_finkelstein_path_deepening.md"
#: The run the path stages serve, read from the environment so that spawned workers see it: d186,
#: the run under D-186 at 1 times the cue, or d190, the gate truth at the fit half's push, its
#: distractor trials alone scored (D-190).
RUN = os.environ.get("FINKELSTEIN_PATH_RUN", "d186")
COUNTS_RECORD = "path_counts"
if RUN == "d190":
    PASS_RECORD, SIZE_RECORD = "path_pass_d190", "path_size_d190"
    PATH_REPORT, COUNTS_RECORD = "toy_finkelstein_path_d190.md", "path_counts_d190"
#: The real fit's record, whose gate gain and Mini shares set D-190's truth.
REAL_FIT = REPO_ROOT / "reports" / "bio" / "finkelstein_fit" / "runs" / "finkelstein_fit.json.gz"
SCORED = (1, 2, 3, 4) if RUN == "d190" else None


#: D-179's truths as D-185 fixes them on Chen's store: the gate truth static with the push's gain
#: falling to 1/10 at 1 times the cue, and the depth truth at depth ratio 10 with a constant gain
#: at 1 times the cue, the largest plausible deepening and not a match to S5's fall.
TRUTH_CELLS: dict[str, dict[str, Any]] = {
    "gate": {
        "form": "store",
        "h": fk.FLAT_SHAPE["h"],
        "ratio": 1.0,
        "gain": 1 / 10,
        "strength": 1.0,
    },
    "depth": {
        "form": "store",
        "h": fk.FLAT_SHAPE["h"],
        "ratio": 10.0,
        "gain": 1.0,
        "strength": 1.0,
    },
}


def truth_of(name: str) -> tuple[dict[str, Any], fp.Truth]:
    """The truth ``name`` of D-185, its cell with its flips from the store sweep's record, and
    the truth."""
    cell = dict(TRUTH_CELLS[name])
    for x in read("store_realism")["landscapes"]:
        for c in x["cells"]:
            if (x["ratio"], c["gain"], c["strength"]) == (
                cell["ratio"],
                cell["gain"],
                cell["strength"],
            ):
                cell |= {k: c[k] for k in ("fall", "two_se", "early", "late")}
    if RUN == "d190" and name == "gate":
        setup = read("d190_setup")
        cell = {k: v for k, v in cell.items() if k not in ("fall", "two_se", "early", "late")}
        cell |= {"strength": setup["strength"], **setup["flips"]}
    land = landscape_of(cell["form"], cell["ratio"], cell["h"])
    return cell, fp.Truth(name, land, cell["strength"], cell["gain"])


def truth_records(cell: dict[str, Any]) -> list[dict[str, Any]]:
    """The calibration records the truth's twins take their true sigma and knob from."""
    if cell.get("form") == "store":
        return store_records()
    return h_records()


@cache
def path_sessions(name: str) -> tuple[tuple[fp.Session, ...], dict[str, str]]:
    """Every twin's session under the truth ``name``, at its calibrated true sigma and knob
    (D-178), and the twins whose session failed with the step, dropped under D-123 (D-181)."""
    cell, truth = truth_of(name)
    all_twins, counts, latency, _ = sweep_twins()
    calibrated = {
        x["twin"]: x
        for x in truth_records(cell)
        if x["ratio"] == cell["ratio"] and x.get("h", 1.0) == cell["h"]
    }
    cfg = fk.config()
    mini = read("d190_setup")["mini"] if RUN == "d190" else {}
    out, failed = [], {}
    for t in all_twins:
        x = calibrated[t.session]
        if x["m"] is None:
            failed[t.session] = "sigma calibration"
            continue
        s = fp.build(
            replace(t, sigma=x["sigma_true"]),
            counts[t.session],
            truth,
            cfg,
            lam=x["lam"],
            latency=latency[t.session],
            mini=mini.get(t.session, fk.MINI),
        )
        if isinstance(s, str):
            failed[t.session] = s
        else:
            out.append(s)
    return tuple(out), failed


def stage_path_time(args: argparse.Namespace, commit: str) -> None:
    """The compute estimate's basis: one pooled evaluation of each form's filter likelihood on
    the gate truth's 49 fit halves, timed, beside the time to build them."""
    started = time.perf_counter()
    sessions, failed = path_sessions("gate")
    built = time.perf_counter() - started
    lo, hi = fp.span(sessions)
    p0 = fp.start(lo, hi)
    seconds = {}
    for form in fp.FORMS:
        x = fp.pack(form, fp.Params(p0.beta, 0.5, (2.0, 1.0)))
        times = []
        for _ in range(3):
            t0 = time.perf_counter()
            fp.pooled(form, x, sessions, "fit", lo=lo, hi=hi)
            times.append(time.perf_counter() - t0)
        seconds[form] = float(np.median(times))
    out = {
        "twins": len(sessions),
        "failed": failed,
        "build_seconds": built,
        "evaluation_seconds": seconds,
        "range": [lo, hi],
    }
    write("path_time", out, commit)
    print(json.dumps(out, indent=1))


def _path_fit_job(
    job: tuple[str, str, int | None, dict[str, Any] | None],
) -> dict[str, Any]:
    """One form fitted on the fit halves of the first ``size`` twins of the size curve's order
    that have a session under one truth (all when None), from ``x0`` or, for neither, from the
    line, then scored on each twin's score half."""
    name, form, size, x0 = job
    sessions, _ = path_sessions(name)
    mine = list(sessions) if size is None else drawn(sessions, size)
    lo, hi = fp.span(mine)
    if x0 is None:
        begin = fp.start(lo, hi)
    else:
        begin = fp.Params(
            np.array(x0["beta"]),
            float(np.log(x0["ratio"])),
            (float(x0["gain"][0]), float(x0["gain"][1])),
        )
    started = time.perf_counter()
    p, info = fp.fit(form, mine, begin, lo=lo, hi=hi)
    x = fp.pack(form, p)
    scored = {
        s.name: fp.log_likelihood(form, x, s, "score", lo=lo, hi=hi, classes=SCORED) for s in mine
    }
    return {
        "truth": name,
        "size": len(mine),
        "range": [lo, hi],
        **info,
        "scored": scored,
        "seconds": round(time.perf_counter() - started, 1),
    }


def drawn(sessions: Sequence[fp.Session], size: int) -> list[fp.Session]:
    """The first ``size`` sessions in the size curve's order, one seeded permutation of every
    twin, so that the draws nest."""
    names = [t.session for t in sweep_twins()[0]]
    order = np.random.default_rng(ss.seed_of("finkelstein path sizes")).permutation(len(names))
    rank = {names[i]: k for k, i in enumerate(order)}
    return sorted(sessions, key=lambda s: rank[s.name])[:size]


def _both_start(fits: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The both form's start: the better fitting of depth and gate, so that it begins no worse."""
    return max((fits["depth"], fits["gate"]), key=lambda f: f["log_likelihood"])


def path_fits(
    truths: Sequence[str], draws: Sequence[int | None], jobs: int
) -> list[dict[str, dict[str, Any]]]:
    """Every truth's four forms on every draw of twins, neither first, then depth and gate from
    it, then both from the better of the two."""
    chains = [(t, d) for t in truths for d in draws]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        first = list(pool.map(_path_fit_job, [(t, "neither", d, None) for t, d in chains]))
        second = list(
            pool.map(
                _path_fit_job,
                [
                    (t, f, d, n)
                    for (t, d), n in zip(chains, first, strict=True)
                    for f in ("depth", "gate")
                ],
            )
        )
        fits = [
            {"neither": n, "depth": second[2 * i], "gate": second[2 * i + 1]}
            for i, n in enumerate(first)
        ]
        third = list(
            pool.map(
                _path_fit_job,
                [(t, "both", d, _both_start(f)) for (t, d), f in zip(chains, fits, strict=True)],
            )
        )
    for f, b in zip(fits, third, strict=True):
        f["both"] = b
    return fits


def _summary(fits: dict[str, dict[str, Any]]) -> dict[str, Any]:
    twins = sorted(fits["neither"]["scored"])
    scored = [{form: fits[form]["scored"][t] for form in fp.FORMS} for t in twins]
    seed = ss.seed_of("finkelstein path", fits["neither"]["truth"], len(twins))
    return {
        "truth": fits["neither"]["truth"],
        "twins": len(twins),
        "margins": fp.margins(scored, seed),
        "fits": {form: {k: v for k, v in f.items() if k != "scored"} for form, f in fits.items()},
        "scored": scored,
    }


def _clear(m: dict[str, Any]) -> bool:
    return bool(m["interval"][0] > 0)


def _spans(m: dict[str, Any]) -> bool:
    return bool(m["interval"][0] <= 0 <= m["interval"][1])


def half_conditions(margins: dict[str, Any], truth: str, *, d187: bool = True) -> dict[str, bool]:
    """One half of D-179's pass conditions on a truth's twins: its own form's penalised margin
    over neither clear of zero and larger than the other form's, the other form's not clear of
    zero (D-187, which replaced "spans zero" after D-186's result, since a form fitted at its
    bound sits at minus its penalty), and so neither loses. ``d187`` False reads D-179's words."""
    other = "depth" if truth == "gate" else "gate"
    m = margins
    second = (
        (f"{other} not clear of zero", not _clear(m[other]))
        if d187
        else (f"{other} spans zero", _spans(m[other]))
    )
    return {
        f"{truth} wins": _clear(m[truth]) and m[truth]["margin"] > m[other]["margin"],
        second[0]: second[1],
        "neither loses": _clear(m[truth]),
    }


def path_pass(summaries: dict[str, dict[str, Any]], *, d187: bool = True) -> dict[str, Any]:
    """D-179's pass conditions on both truths, under D-187's wording unless ``d187`` is False,
    with D-179's verdict on both halves and D-186's on the gate half."""
    out: dict[str, Any] = {}
    for truth in ("gate", "depth"):
        out[truth] = half_conditions(summaries[truth]["margins"], truth, d187=d187)
    out["all"] = all(all(v.values()) for v in out.values())
    out["gate half"] = all(out["gate"].values())  # D-186's pass rule, after D-185's result
    return out


def stage_path_pass(args: argparse.Namespace, commit: str) -> None:
    truths = ("gate",) if RUN == "d190" else ("gate", "depth")
    fits = path_fits(truths, (None,), args.jobs)
    summaries = {f["neither"]["truth"]: _summary(f) for f in fits}
    failed = {t: path_sessions(t)[1] for t in summaries}
    v2_range = {t: fp.span(path_sessions(t)[0], 1.0) for t in summaries}
    if RUN == "d190":
        gate = half_conditions(summaries["gate"]["margins"], "gate")
        checks: dict[str, Any] = {"gate": gate, "gate half": all(gate.values())}
    else:
        checks = path_pass(summaries)
    write(
        PASS_RECORD,
        {
            "truths": {t: truth_of(t)[0] for t in summaries},
            "summaries": summaries,
            "failed": failed,
            "v2_range": v2_range,
            "pass": checks,
        },
        commit,
    )
    for truth, s in summaries.items():
        for form in fp.FORMS[1:]:
            m = s["margins"][form]
            print(
                f"{truth} truth, {s['twins']} twins: {form} over neither {m['margin']:+.1f} "
                f"({m['interval'][0]:+.1f} to {m['interval'][1]:+.1f})"
            )
    print(json.dumps(checks, indent=1))


def stage_path_size(args: argparse.Namespace, commit: str) -> None:
    """The size curve: the four forms refitted on nested draws of 8, 16 and 24 twins of each
    truth's sessions, after the pass conditions passed (D-181)."""
    if not read(PASS_RECORD)["pass"]["gate half"]:
        raise SystemExit("the gate half failed, so the size curve does not run (D-181, D-186)")
    fits = path_fits(("gate",), list(SIZES), args.jobs)
    summaries = [_summary(f) for f in fits]
    write(
        SIZE_RECORD,
        {
            "truths": {"gate": truth_of("gate")[0]},
            "sizes": SIZES,
            "draws": {
                s["truth"] + f" {s['twins']}": sorted(x for x in fits[k]["neither"]["scored"])
                for k, s in enumerate(summaries)
            },
            "summaries": summaries,
        },
        commit,
    )
    for s in summaries:
        line = ", ".join(
            f"{form} {s['margins'][form]['margin']:+.1f} "
            f"({s['margins'][form]['interval'][0]:+.1f} to "
            f"{s['margins'][form]['interval'][1]:+.1f})"
            for form in fp.FORMS[1:]
        )
        print(f"{s['truth']} truth, {s['twins']} twins: {line}")


def stage_path_restate(args: argparse.Namespace, commit: str) -> None:
    """D-187's restatement: the pass conditions recomputed from the committed fits of D-186's
    run, under D-187's wording and under D-179's, for the full set and each size of the curve.
    Nothing is refitted."""
    rec = read(PASS_RECORD)
    size = read(SIZE_RECORD)
    out = {
        "from": rec["revision"],
        "full": {
            "d187": path_pass(rec["summaries"]),
            "d179_words": path_pass(rec["summaries"], d187=False),
        },
        "sizes": [
            {
                "twins": s["twins"],
                "d187": half_conditions(s["margins"], "gate"),
                "d179_words": half_conditions(s["margins"], "gate", d187=False),
            }
            for s in size["summaries"]
        ],
    }
    write("path_restate", out, commit)
    print(json.dumps(out, indent=1))


def stage_path_counts(args: argparse.Namespace, commit: str) -> None:
    """The scored trials behind each size of the gate truth's curve and its full set: the score
    halves' trials, by class, of the twins each size draws."""
    sessions, _ = path_sessions("gate")
    rows = []
    for size in (*SIZES, None):
        mine = list(sessions) if size is None else drawn(sessions, size)
        codes = np.concatenate([s.score[1] for s in mine])
        rows.append(
            {
                "twins": len(mine),
                "scored": int(codes.size),
                "plain": int(np.sum(codes == 0)),
                "distractor": int(np.sum(codes > 0)),
                "early": int(np.sum(np.isin(codes, (1, 2)))),
                "late": int(np.sum(np.isin(codes, (3, 4)))),
            }
        )
    write(COUNTS_RECORD, {"truth": "gate", "rows": rows}, commit)
    print(json.dumps(rows, indent=1))


def _fitted(f: dict[str, Any], form: str) -> tuple[Any, float, float]:
    """A recorded fit's parameter vector and spline range."""
    x = fp.pack(
        form,
        fp.Params(
            np.asarray(f["beta"], dtype=float),
            float(np.log(f["ratio"])),
            (float(f["gain"][0]), float(f["gain"][1])),
        ),
    )
    lo, hi = f["range"]
    return x, float(lo), float(hi)


def _class_scores(summary: dict[str, Any], sessions: Sequence[fp.Session]) -> dict[str, Any]:
    """Each form's score-half log-likelihood per twin, split into plain and distractor trials,
    from a recorded fit, and the margins over neither on the distractor trials alone."""
    fits = summary["fits"]
    rows = []
    for s in sessions:
        row: dict[str, Any] = {"twin": s.name}
        for form in fp.FORMS:
            x, lo, hi = _fitted(fits[form], form)
            row[form] = {
                "plain": fp.log_likelihood(form, x, s, "score", lo=lo, hi=hi, classes=[0]),
                "distractor": fp.log_likelihood(
                    form, x, s, "score", lo=lo, hi=hi, classes=[1, 2, 3, 4]
                ),
            }
        rows.append(row)
    plain = {form: float(sum(r[form]["plain"] for r in rows)) for form in fp.FORMS}
    seed = ss.seed_of("finkelstein path", summary["truth"], len(rows))
    distractor = [{form: r[form]["distractor"] for form in fp.FORMS} for r in rows]
    return {
        "twins": len(rows),
        "plain_over_neither": {f: plain[f] - plain["neither"] for f in fp.FORMS[1:]},
        "distractor_margins": fp.margins(distractor, seed),
    }


def stage_path_classes(args: argparse.Namespace, commit: str) -> None:
    """The committed fits of D-186's run rescored by trial class, nothing refitted: how much of
    each form's margin over neither the plain trials carry, and the margins on the distractor
    trials alone, on both truths' full sets and at each size of the gate truth's curve."""
    rec = read(PASS_RECORD)
    size = read(SIZE_RECORD)
    out: dict[str, Any] = {"from": rec["revision"], "full": {}, "sizes": []}
    for truth in ("gate", "depth"):
        out["full"][truth] = _class_scores(rec["summaries"][truth], path_sessions(truth)[0])
    sessions = path_sessions("gate")[0]
    for s in size["summaries"]:
        out["sizes"].append(_class_scores(s, drawn(sessions, s["twins"])))
    write("path_classes", out, commit)
    print(json.dumps(out, indent=1))


def stage_d190_setup(args: argparse.Namespace, commit: str) -> None:
    """D-190's truth: the gate truth's push scaled so that the toy's fitted gate gain matches the
    fit half's, by the mean over the delay, each twin's Mini share its session's measured one, and
    the truth's flips at that push, on Chen's store at m = 1 (D-184)."""
    with gzip.open(REAL_FIT, "rt", encoding="utf-8") as fh:
        real = json.load(fh)
    gate = real["pooled"]["fits"]["gate"]
    toy = read("path_pass_deepening")["summaries"]["gate"]["fits"]["gate"]
    strength = float(np.mean(gate["gain"])) / float(np.mean(toy["gain"]))
    mini = {
        s["session"]: s["mini_share"]
        for s in real["sessions"]
        if s.get("mini_reference") not in (None, "no Mini trial")
    }
    all_twins, counts, latency, _ = sweep_twins()
    records = {x["twin"]: x for x in store_records() if x["ratio"] == 1.0 and x["m"] is not None}
    twins_ = [
        replace(t, sigma=records[t.session]["sigma_true"])
        for t in all_twins
        if t.session in records
    ]
    got = fk.flips_at_lick(
        twins_,
        counts,
        latency,
        fk.store_at(1.0),
        fk.config(),
        strength=strength,
        gain_ratio=1 / 10,
        mini=mini,
    )
    cell = {
        "early": got["early"]["share"],
        "late": got["late"]["share"],
        "early_trials": got["early"]["trials"],
        "late_trials": got["late"]["trials"],
    }
    fall, two_se = _fall(cell)
    out = {
        "real_fit": real["commit"],
        "real_gate_gain": gate["gain"],
        "toy_gate_gain": toy["gain"],
        "strength": strength,
        "mini": mini,
        "flips": {"early": cell["early"], "late": cell["late"], "fall": fall, "two_se": two_se},
    }
    write("d190_setup", out, commit)
    print(json.dumps({k: v for k, v in out.items() if k != "mini"}, indent=1))


def _margin_cells(m: dict[str, Any]) -> str:
    return (
        f"{m['raw']:+.1f} | {m['penalty']:.0f} | {m['margin']:+.1f} | "
        f"{m['interval'][0]:+.1f} to {m['interval'][1]:+.1f}"
    )


def _restated_lines() -> list[str]:
    """The pass conditions restated under D-187, from the committed fits, once restated."""
    if not (RUNS / "toy_finkelstein_path_restate.json.gz").exists():
        return []
    rec = read("path_restate")
    full = rec["full"]["d187"]
    return [
        "## The pass conditions under D-187",
        "",
        "D-187 reads the second condition as the other form not clear of zero, its interval's "
        "lower end at or below zero, in place of D-179's \"spans zero\", after D-186's run showed "
        "that a form fitted at its bound sits at minus its penalty with an interval below zero. "
        f"Recomputed from the fits of {rec['from'][:7]}, nothing refitted.",
        "",
        "| truth | twins | condition | met under D-187 | met under D-179's words |",
        "|---|---|---|---|---|",
        *[
            f"| {truth} | full set | {cond} | {_yes(met)} | "
            f"{_yes(list(rec['full']['d179_words'][truth].values())[k])} |"
            for truth in ("gate", "depth")
            for k, (cond, met) in enumerate(full[truth].items())
        ],
        *[
            f"| gate | {s['twins']} | {cond} | {_yes(met)} | "
            f"{_yes(list(s['d179_words'].values())[k])} |"
            for s in rec["sizes"]
            for k, (cond, met) in enumerate(s["d187"].items())
        ],
        "",
        f"Under D-187 the gate half is met on the full set and at every size: "
        f"{_yes(full['gate half'] and all(all(s['d187'].values()) for s in rec['sizes']))}. "
        f"Both halves, D-179's rule: {_yes(full['all'])}.",
        "",
    ]


def _count_lines() -> list[str]:
    if not (RUNS / f"toy_finkelstein_{COUNTS_RECORD}.json.gz").exists():
        return []
    rows = read(COUNTS_RECORD)["rows"]
    return [
        "## The scored trials",
        "",
        "The score halves' trials of the gate truth's twins at each size of the curve and on the "
        "full set, by class. The early and late distractors are the trials pushed 1.6 and 0.8 s "
        "before the go cue.",
        "",
        "| twins | scored trials | plain | distractor | early | late |",
        "|---|---|---|---|---|---|",
        *[
            f"| {r['twins']} | {r['scored']:,} | {r['plain']:,} | {r['distractor']:,} | "
            f"{r['early']:,} | {r['late']:,} |"
            for r in rows
        ],
        "",
    ]


def _class_lines() -> list[str]:
    """The fits rescored by trial class, once rescored."""
    if not (RUNS / "toy_finkelstein_path_classes.json.gz").exists():
        return []
    rec = read("path_classes")
    sets = [(t, v) for t, v in rec["full"].items()] + [("gate", v) for v in rec["sizes"]]

    def cell(m: dict[str, Any]) -> str:
        return f"{m['margin']:+.1f} ({m['interval'][0]:+.1f} to {m['interval'][1]:+.1f})"

    return [
        "## The margins by trial class",
        "",
        "The fits above rescored on their score halves by trial class, nothing refitted "
        f"({rec['from'][:7]}). On a plain trial the push is absent, so gate and neither share a "
        "form there, but each is fitted on its own and their splines differ, so the plain trials "
        "carry part of the margin. The margins on the distractor trials alone are less one "
        "parameter for gate and depth and two for both, as above.",
        "",
        "| truth | twins | plain trials, gate over neither, raw | gate over neither, distractor "
        "trials | depth over neither, distractor trials |",
        "|---|---|---|---|---|",
        *[
            f"| {t} | {v['twins']} | {v['plain_over_neither']['gate']:+.1f} | "
            f"{cell(v['distractor_margins']['gate'])} | {cell(v['distractor_margins']['depth'])} |"
            for t, v in sets
        ],
        "",
    ]


def _d190_lines() -> list[str]:
    """What D-190 changed: the push set to the fit half's, the Mini shares measured, and only the
    distractor trials scored, with the run at 1 times the cue kept as the validation."""
    setup = read("d190_setup")
    real, toy = setup["real_gate_gain"], setup["toy_gate_gain"]
    shares = list(setup["mini"].values())
    return [
        f"Under D-190 the gate truth's push is {setup['strength']:.4f} times the cue, the fit "
        f"half's gate gain, {real[0]:.3f} at the delay's start and {real[1]:.3f} at its end, over "
        f"the toy's at 1 times the cue, {toy[0]:.3f} and {toy[1]:.3f}, by their means "
        f"(`reports/bio/finkelstein_fit/fit_note.md` at {setup['real_fit'][:7]}). A twin's Mini "
        f"pulse takes its session's measured share of a Full one, {min(shares):.3f} to "
        f"{max(shares):.3f} (D-189), only the distractor trials are scored, and D-189's bound "
        "holds in the forms. The run at 1 times the cue stays as the validation at the cue's "
        "strength (`reports/toy/toy_finkelstein_path_deepening.md`).",
        "",
    ]


def stage_path_report(args: argparse.Namespace, commit: str) -> None:
    """The path test's report from its records: the pass conditions, every form's margin over
    neither on each truth's twins, the fitted depth and gain, and the size curve once run."""
    rec = read(PASS_RECORD)
    size = read(SIZE_RECORD) if (RUNS / f"toy_finkelstein_{SIZE_RECORD}.json.gz").exists() else None
    lines = [
        "# The Finkelstein toy twins: the path test under D-186"
        + (", the gate truth at the fit half's push (D-190)" if RUN == "d190" else ""),
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at "
        f"{rec['revision'][:7]} under D-179 as D-185 and D-186 amend it, with D-181's settings "
        "(#202). The depth and both forms may only deepen the landscape, their end-to-start "
        "ratio at least 1 (D-186). D-185's first run, without that bound, is "
        "`toy_finkelstein_path.md`. "
        "Four engine forms are fitted through the grid filter on the twins' fit halves and "
        "scored on their score halves, on Chen's fitted store with each twin's true sigma its "
        "session's read sigma (D-184). Each form's margin is its score-half log-likelihood over "
        "neither's, summed over twins, less its added parameters, with a 95% percentile interval "
        "over 1,000 resamples of twins, the fit held fixed.",
        "",
        *(_d190_lines() if RUN == "d190" else []),
    ]
    for name, cell in rec["truths"].items():
        s = rec["summaries"][name]
        lo, hi = s["fits"]["neither"]["range"]
        v2 = rec["v2_range"][name]
        kind = (
            f"static with the push's gain falling to {_label('gate', cell['gain'])}"
            if cell["ratio"] == 1.0
            else f"at depth ratio {cell['ratio']:g} with a constant gain"
        )
        lines += [
            f"## The {name} truth",
            "",
            f"Chen's store, {kind}, at {cell['strength']:g} times the cue, its flip share "
            f"{100 * cell['early']:.1f}% at the early distractor and {100 * cell['late']:.1f}% "
            f"at the late. {s['twins']} twins have a path session, "
            f"{len(rec['failed'][name])} dropped under D-123 since their session gives no "
            f"sigma (D-181). The spline's range is {lo:.2f} to {hi:.2f}, the 5th to 95th "
            f"percentile, where v2's 1st to 99th would give {v2[0]:.2f} to {v2[1]:.2f}.",
            "",
            "| form | over neither, raw | penalty | margin | 95% interval |",
            "|---|---|---|---|---|",
            *[f"| {form} | {_margin_cells(s['margins'][form])} |" for form in fp.FORMS[1:]],
            "",
            "| form | fit log-likelihood | evaluations | converged | depth ratio | gain at the "
            "delay's start and end |",
            "|---|---|---|---|---|---|",
            *[
                f"| {form} | {f['log_likelihood']:.1f} | {f['evaluations']} | "
                f"{_yes(f['converged'])} | {f['ratio']:.3f} | {f['gain'][0]:.3f}, "
                f"{f['gain'][1]:.3f} |"
                for form, f in s["fits"].items()
            ],
            "",
        ]
    checks = rec["pass"]
    lines += [
        "## The pass conditions",
        "",
        "| truth | condition | met |",
        "|---|---|---|",
        *[
            f"| {truth} | {cond} | {_yes(met)} |"
            for truth in ("gate", "depth")
            if truth in checks
            for cond, met in checks[truth].items()
        ],
        "",
        (
            f"All met, D-179's rule: {_yes(checks['all'])}. "
            if "all" in checks
            else "Only the gate truth ran (D-190). "
        )
        + f"The gate half met, D-186's rule after D-185's result: {_yes(checks['gate half'])}.",
        "",
    ]
    if size is not None:
        lines += [
            "## The size curve",
            "",
            "| truth | twins | "
            + " | ".join(f"{f} over neither (95% interval)" for f in fp.FORMS[1:])
            + " |",
            "|---|---|---|---|---|",
            *[
                f"| {s['truth']} | {s['twins']} | "
                + " | ".join(
                    f"{s['margins'][f]['margin']:+.1f} ({s['margins'][f]['interval'][0]:+.1f} "
                    f"to {s['margins'][f]['interval'][1]:+.1f})"
                    for f in fp.FORMS[1:]
                )
                + " |"
                for s in [*size["summaries"], rec["summaries"]["gate"]]
            ],
            "",
        ]
    if RUN == "d190":
        lines += _count_lines()
    else:
        lines += _restated_lines() + _count_lines() + _class_lines()
    (OUT / PATH_REPORT).write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


# --- D-215's width (D-201) -----------------------------------------------------------------------

#: The real fit half's push under D-206's rule, which sets the twins' truth (D-215, step 3).
D215_PUSH = REPO_ROOT / "reports" / "bio" / "d215" / "runs" / "push.json.gz"
D215_SEED = 20261030


def _d215_truth() -> tuple[fp.Truth, float, float]:
    """The gate truth on Chen's store, its gain falling to 1/10, its push the real F in the toy's
    units: F over the toy's fitted gate gain at 1 times the cue, by its mean, as D-190 matched
    the fit half's gate gain. Returns the truth, F and that strength."""
    with gzip.open(D215_PUSH, "rt", encoding="utf-8") as fh:
        force = float(json.load(fh)["pooled"]["force"])
    toy = read("path_pass_deepening")["summaries"]["gate"]["fits"]["gate"]
    strength = force / float(np.mean(toy["gain"]))
    land = landscape_of("store", 1.0, fk.FLAT_SHAPE["h"])
    return fp.Truth("gate", land, strength, dx.GAIN_RATIO), force, strength


def _d215_bundle(name: str) -> dx.Bundle | str:
    truth, _, _ = _d215_truth()
    all_twins, counts, latency, _ = sweep_twins()
    twin = next(t for t in all_twins if t.session == name)
    x = next(
        r for r in store_records()
        if r["twin"] == name and r["ratio"] == 1.0 and r.get("h", 1.0) == fk.FLAT_SHAPE["h"]
    )  # fmt: skip
    if x["m"] is None:
        return "sigma calibration"
    mini = read("d190_setup")["mini"].get(name, fk.MINI)
    return dx.twin_bundle(
        replace(twin, sigma=x["sigma_true"]), counts[name], truth, fk.config(), lam=x["lam"],
        latency=latency[name], mini=mini,
    )  # fmt: skip


@cache
def _d215_drift() -> dx.Drift:
    land = fk.store_at(1.0)
    return dx.Drift.tabulate(land.drift, land.lo, land.hi, land.boundary)


def _d215_first(name: str) -> dict[str, Any]:
    b = _d215_bundle(name)
    if isinstance(b, str):
        return {"session": name, "failure": b}
    rng = np.random.default_rng(ss.seed_of(name, "d215 width", "first"))
    table = dx.force_table(b, _d215_drift(), rng)
    gate = dx.gate_table(b, _d215_drift(), rng)
    return {
        "session": name, "failure": "", "sigma": b.sigma, "mini": b.mini,
        "codes": b.fit_codes.tolist(), "side": b.fit_side.tolist(),
        "real": b.fit_displacement.tolist(), "table": table.tolist(),
        "weight": b.plain_weight.tolist(), "right": b.plain_right, "total": b.plain_total,
        **{onset: v.tolist() for onset, v in gate.items()},
    }  # fmt: skip


def _d215_second(job: tuple[str, list[float], float]) -> dict[str, Any]:
    name, forces, force = job
    b = _d215_bundle(name)
    if isinstance(b, str):
        return {"session": name, "failure": b}
    rng = np.random.default_rng(ss.seed_of(name, "d215 width", "second"))
    gate = dx.predict_table(b, _d215_drift(), np.asarray(forces), dx.GAIN_RATIO, rng)
    neither = dx.predict_table(b, _d215_drift(), np.array([force]), 1.0, rng)[:, 0]
    assert b.score_right is not None
    return {
        "session": name, "failure": "", "codes": b.score_codes.tolist(), "gate": gate.tolist(),
        "neither": neither.tolist(), "right": b.score_right.tolist(),
    }  # fmt: skip


def stage_d215_width(args: argparse.Namespace, commit: str) -> None:
    """D-215's step 3: the whole prediction on the toy twins of the gate truth at the real F,
    each twin's push refitted from its own fit half, and W at each onset, twice the gap between
    the gate engine's predicted share and the constant-gain engine's, with the light-off gate on
    the twins and their true shares against the gate engine's intervals."""
    started = time.time()
    _, force_real, strength = _d215_truth()
    names = [t.session for t in sweep_twins()[0]]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        first = list(pool.map(_d215_first, names))
    push = dx.pool_push(first, D215_SEED)
    gate = dx.pool_gate(first, D215_SEED)
    force = float(push["force"])
    boot_f = np.asarray(push["boot"], dtype=float)
    spread = np.percentile(boot_f, np.linspace(0, 100, 9))
    forces = np.unique(np.concatenate([[force], spread]))
    ok = [g["session"] for g in first if not g["failure"]]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        second = list(pool.map(_d215_second, [(n, forces.tolist(), force) for n in ok]))
    pred = dx.pool_predict(second, forces, boot_f, force, D215_SEED)
    width, observed = {}, {}
    for onset, group in (("early", (1, 2)), ("late", (3, 4))):
        right = sum(int(np.sum(np.asarray(g["right"])[np.isin(g["codes"], group)])) for g in second)
        total = sum(int(np.isin(g["codes"], group).sum()) for g in second)
        observed[onset] = right / total if total else float("nan")
        width[onset] = 2 * abs(pred[onset]["predicted"] - pred[onset]["neither"])
    inside = {o: bool(pred[o]["interval"][0] <= observed[o] <= pred[o]["interval"][1])
              for o in ("early", "late")}  # fmt: skip
    out = {
        "real_force": force_real, "strength": strength, "twin_force": force,
        "twin_force_interval": push["interval"], "twins": len(ok),
        "failed": {g["session"]: g["failure"] for g in first if g["failure"]},
        "cells": push["cells"], "gate": gate, "prediction": pred, "observed": observed,
        "inside": inside, "W": width, "seconds": round(time.time() - started, 1),
    }  # fmt: skip
    write("d215_width", out, commit)
    d215_report(out, commit)
    print(json.dumps({k: v for k, v in out.items() if k not in ("cells", "prediction")}, indent=1))


def d215_report(out: dict[str, Any], commit: str) -> None:
    pred, gate = out["prediction"], out["gate"]

    def pc(x: float) -> str:
        return f"{100 * x:.1f}%"

    lines = [
        "# The Finkelstein toy twins: D-215's width (D-201)",
        "",
        "Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py "
        f"d215-width` at {commit[:7]} in {out['seconds']:.0f} s, under D-215's spec "
        "(`docs/bio/2026-10-30_d215_finkelstein_prediction_spec.md`, step 3). The truth is "
        "Chen's store, static, the push's gain falling to 1/10 (D-185), its push the real fit "
        f"half's F, {out['real_force']:+.3f} per second, at {out['strength']:+.4f} times the "
        "cue, D-190's conversion, each twin's sigma its session's read sigma and its Mini share "
        f"its session's. {out['twins']} twins have a bundle, the others dropped under D-123: "
        f"{out['failed'] or 'none'}. Every step of the real prediction runs on them, each "
        "twin's own decode and halves, and the twins' true licks are known.",
        "",
        f"The twins' F, refitted from their fit halves under D-206's rule, is "
        f"{out['twin_force']:+.3f} ({out['twin_force_interval'][0]:+.3f} to "
        f"{out['twin_force_interval'][1]:+.3f}).",
        "",
        "| onset | twins' trials | gate engine | 95% interval | constant-gain engine | W | "
        "twins' true share | inside |",
        "|---|---|---|---|---|---|---|---|",
        *[
            f"| {o} | {pred[o]['trials']} | {pc(pred[o]['predicted'])} | "
            f"{pc(pred[o]['interval'][0])} to {pc(pred[o]['interval'][1])} | "
            f"{pc(pred[o]['neither'])} | {100 * out['W'][o]:.1f} points | "
            f"{pc(out['observed'][o])} | {'yes' if out['inside'][o] else 'no'} |"
            for o in ("early", "late")
        ],
        "",
        "W is twice the gap between the gate engine and the constant-gain engine, so that an "
        "interval narrower than W about the prediction excludes the constant-gain engine's. The "
        "light-off gate on the twins' plain lick-left drift trials: observed "
        f"{pc(gate['observed'])}, predicted {pc(gate['early']['predicted'])} "
        f"({pc(gate['early']['interval'][0])} to {pc(gate['early']['interval'][1])}) at the early "
        f"onset's time and {pc(gate['late']['predicted'])} ({pc(gate['late']['interval'][0])} to "
        f"{pc(gate['late']['interval'][1])}) at the late, "
        + ("holding." if gate["holds"] else "failing."),
        "",
    ]
    (OUT / "toy_finkelstein_d215_width.md").write_text("\n".join(lines), encoding="utf-8")


STAGES: dict[str, Callable[[argparse.Namespace, str], None]] = {
    "calibrate": stage_calibrate,
    "realism": stage_realism,
    "sweep-calibrate": stage_sweep_calibrate,
    "sweep-realism": stage_sweep_realism,
    "quartic-calibrate": partial(stage_sweep_calibrate, form="quartic"),
    "quartic-realism": partial(stage_sweep_realism, form="quartic"),
    "gate-calibrate": partial(stage_sweep_calibrate, form="gate"),
    "gate-realism": partial(stage_sweep_realism, form="gate"),
    "forms-report": stage_forms_report,
    "sigma-calibrate": stage_sigma_calibrate,
    "sigma-realism": stage_sigma_realism,
    "path-time": stage_path_time,
    "path-pass": stage_path_pass,
    "path-size": stage_path_size,
    "h-calibrate": stage_h_calibrate,
    "h-realism": stage_h_realism,
    "h-report": stage_h_report,
    "decompose": stage_decompose,
    "store-calibrate": stage_store_calibrate,
    "store-memory": stage_store_memory,
    "store-realism": stage_store_realism,
    "store-knob": stage_store_knob,
    "store-report": stage_store_report,
    "path-report": stage_path_report,
    "path-restate": stage_path_restate,
    "path-counts": stage_path_counts,
    "path-classes": stage_path_classes,
    "d190-setup": stage_d190_setup,
    "d215-width": stage_d215_width,
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("stage", choices=sorted(STAGES))
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--ratios", default="1", help="h-calibrate's depth ratios, comma separated")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    STAGES[args.stage](args, commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
