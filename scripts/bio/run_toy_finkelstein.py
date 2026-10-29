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
reports/toy/toy_finkelstein_sweep.md.

    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py calibrate
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py realism
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py sweep-calibrate
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py sweep-realism
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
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


def _sweep_calibrate_job(job: tuple[str, float]) -> dict[str, Any]:
    session, ratio = job
    all_twins, _, latency, _ = sweep_twins()
    twin = next(t for t in all_twins if t.session == session)
    started = time.perf_counter()
    got = fk.knob_at_lick(twin, fk.wells_at(ratio), fk.config(), latency[session])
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


def stage_sweep_calibrate(args: argparse.Namespace, commit: str) -> None:
    all_twins, _, latency, missing = sweep_twins()
    jobs = [(t.session, r) for r in fk.RATIOS for t in all_twins]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(_sweep_calibrate_job, jobs))
    write("sweep_calibrate", {"records": records, "missing": missing, "latency": latency}, commit)
    for r in fk.RATIOS:
        mine = [x for x in records if x["ratio"] == r]
        ratio = [x["R"] / x["R_target"] for x in mine if x["R"]]
        print(
            f"ratio {r:g}: R reached / target median {np.median(ratio):.3f}, "
            f"failed {sum(not x['R'] for x in mine)} of {len(mine)}"
        )


def _sweep_realism_job(ratio: float) -> dict[str, Any]:
    all_twins, counts, latency, _ = sweep_twins()
    cfg = fk.config()
    land = fk.wells_at(ratio)
    return {
        "ratio": ratio,
        "undisturbed": fk.undisturbed_at_lick(all_twins, latency, land, cfg),
        "flips": {
            f"{s:g}": fk.flips_at_lick(all_twins, counts, latency, land, cfg, strength=s)
            for s in fk.STRENGTHS
        },
    }


def _neighbours(cell: tuple[float, float]) -> list[tuple[float, float]]:
    ratios, strengths = list(fk.RATIOS), list(fk.STRENGTHS)
    i, j = ratios.index(cell[0]), strengths.index(cell[1])
    out = [cell]
    out += [(ratios[k], cell[1]) for k in (i - 1, i + 1) if 0 <= k < len(ratios)]
    out += [(cell[0], strengths[k]) for k in (j - 1, j + 1) if 0 <= k < len(strengths)]
    return out


def stage_sweep_realism(args: argparse.Namespace, commit: str) -> None:
    calibrated = read("sweep_calibrate")["records"]
    nuisance = fk._read(fk.NUISANCE)
    middle = nuisance["k_net_middle"]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        runs = {r["ratio"]: r for r in pool.map(_sweep_realism_job, fk.RATIOS)}
    checks: dict[str, dict[str, Any]] = {}
    cells: list[dict[str, Any]] = []
    for ratio in fk.RATIOS:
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
    path_cells = sorted({n for cell in passing for n in _neighbours(cell)})
    verdict = {"pass": bool(passing), "passing_cells": passing, "path_test_cells": path_cells}
    write(
        "sweep_realism",
        {
            "checks": checks,
            "cells": cells,
            "verdict": verdict,
            "middle": middle,
            "mice_correct": nuisance["correct_percent"],
        },
        commit,
    )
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


STAGES = {
    "calibrate": stage_calibrate,
    "realism": stage_realism,
    "sweep-calibrate": stage_sweep_calibrate,
    "sweep-realism": stage_sweep_realism,
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("stage", choices=sorted(STAGES))
    ap.add_argument("--jobs", type=int, default=JOBS)
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    STAGES[args.stage](args, commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
