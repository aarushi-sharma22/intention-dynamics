"""Run the v2 toy's stages (#145). Nothing here is a result about mice, and nothing reads Chen's
processed files: the twins come from the nuisance table's and the audit's committed records.

Each stage writes its record to reports/toy/runs/toy_v2_{stage}.json.gz and prints its table.

- push: the light's push under variant A for each paper setting, fitted on two_wells over every
  twin under its own light, and the bilateral pull under Inagaki's light for the recovery check,
  fitted on the standard-task twins (``intention.bio.toy.v2.push``).
- depth: a_start of the depth input, fitted to Inagaki's undisturbed selectivity in the v1 records.
- calibrate: Stage 1, the R knob of every twin on every landscape, with the reading of its
  undisturbed trials.
- stage2: the landscapes against the real nuisance numbers: the pull as a consistency check, each
  landscape's behaviour on silenced trials under each push setting against the papers, the
  recovery under Inagaki's light with A and B, and v1's push of g = 4.7 re-read per trial.
- build: every twin's session on every landscape under each push setting, both variants, cached
  under outputs/toy/v2 for the next two stages.
- stage3: the shared fit's weight w swept over 0, 0.1, 0.3 and 1 on the standard-task twins.
- stage4: the path test at 20, 58 and 133 twins at the chosen w, the true-position ceiling, the
  entry curve by R, and the per-session ridge count and k over k_blur for the record.

    caffeinate -i uv run python scripts/bio/run_toy_v2.py push
    caffeinate -i uv run python scripts/bio/run_toy_v2.py stage4 --w 0.1
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import pickle
import re
import sys
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import blur
from intention.bio.toy import cells as toy_cells
from intention.bio.toy.config import ToyConfig, load_config
from intention.bio.toy.landscapes import Landscape, make
from intention.bio.toy.routes import filtered, projection, shared, tuned
from intention.bio.toy.simulate import simulate as v1_simulate
from intention.bio.toy.v2 import push, realism, recovery, twins
from intention.bio.toy.v2 import session as ss

OUT = REPO_ROOT / "reports" / "toy" / "runs"
CACHE = REPO_ROOT / "outputs" / "toy" / "v2"
LANDSCAPES = ("two_wells", "single_well", "cue_driven", "slope_barrier", "line",
              "two_wells_deepening")  # fmt: skip
VARIANTS = ("A", "B")
W_GRID = (0.0, 0.1, 0.3, 1.0)
JOBS = 3
SMALL = 20  # the smallest size, a seeded draw from the standard-task twins
CHEN_MIDDLE = (-0.106, 0.372)  # Chen's interquartile range of k - k_blur (#138, ruling 3)
DEPTH_GRID = tuple(round(0.05 * k, 2) for k in range(1, 21))

#: Supplementary Table 2 of Inagaki 2019, columns N and O, "Peformance" on unperturbed trials
#: and on 0.3 mW trials, for the 18 sessions that state both (T-I30).
INAGAKI_TABLE_2 = (
    ("HI124_020817", 95.1111111111111, 81.481481481481495),
    ("HI124_020917", 98.734177215189902, 82.352941176470594),
    ("HI125_022817", 90.434782608695699, 84.0),
    ("HI125_030117", 93.913043478260903, 93.877551020408205),
    ("HI125_030217", 94.584837545126405, 93.103448275862092),
    ("HI125_030317", 92.96875, 88.235294117647101),
    ("HI126_032117", 96.396396396396398, 92.452830188679201),
    ("HI127_031317", 87.5, 85.714285714285694),
    ("HI127_031417", 85.661764705882305, 77.272727272727309),
    ("HI127_031517", 90.0, 85.714285714285694),
    ("HI127_031617", 85.427135678391991, 72.727272727272691),
    ("HI129_040417", 80.933852140077803, 72.093023255813904),
    ("HI129_040517", 81.881533101045306, 74.242424242424192),
    ("HI129_040617", 76.995305164319205, 66.6666666666667),
    ("HI129_040717", 78.921568627450995, 63.636363636363605),
    ("HI130_050817", 71.844660194174807, 78.571428571428598),
    ("HI130_050917", 73.953488372093005, 66.6666666666667),
    ("HI130_051217", 75.90361445783131, 70.0),
)
TARGETS = {
    "Li bilateral": push.Target("Li 2016", "both", 51.4, None, "T-L28"),
    "Li one side": push.Target("Li 2016", "one side", 70.3, None, "T-L28"),
    "Chen one side": push.Target("Chen 2021", "one side", 77.3, 83.9, "T-C17"),
    "Inagaki bilateral": push.Target(
        "Inagaki 2019", "both",
        float(np.mean([r[2] for r in INAGAKI_TABLE_2])),
        float(np.mean([r[1] for r in INAGAKI_TABLE_2])), "T-I30",
    ),
}  # fmt: skip
#: The two push settings: bilateral from Li 2016, the only paper that states a percent correct
#: for it, and one-sided from Li 2016 or from Chen 2021, which disagree (#145).
SETTINGS = {"Li": ("Li bilateral", "Li one side"), "Chen": ("Li bilateral", "Chen one side")}


def toy() -> str:
    """The toy's version: "first" as stage 3 found it, "monotone" the same with every cell sigmoid
    or flat, its bump cells made sigmoid (#145, the ruling on the fold), or "realistic" with its
    landscape fitted to Inagaki's rising selectivity (D-146). Set by --toy, read by every worker."""
    return os.environ.get("TOY_V2", "first")


#: The monotone toy's cells: v1's bump share given to the sigmoids, so the tuned share is kept.
MONOTONE_MIX = {"sigmoid": 0.7, "bump": 0.0, "flat": 0.3}
#: Stages whose record the monotone toy shares with the first, since its ball is the first's.
SHARED_WITH_FIRST = ("push", "depth")


@cache
def config() -> ToyConfig:
    """v1's configuration, with the realistic toy's fitted cue or the monotone toy's cells."""
    cfg = load_config()
    if toy() == "realistic":
        trial = cfg.trial.model_copy(update={"cue_c0": FLAT_SHAPE["cue"]})
        cfg = cfg.model_copy(update={"trial": trial})
    if toy() == "monotone":
        cfg = cfg.model_copy(update={"cells": cfg.cells.model_copy(update={"mix": MONOTONE_MIX})})
    return cfg


def landscapes(a_start: float, timing: ss.Timing, cfg: ToyConfig) -> dict[str, Landscape]:
    out = {name: make(name, cfg) for name in LANDSCAPES if name != "two_wells_deepening"}
    out["two_wells"] = recovery.wells(depth(), timing)
    if toy() == "realistic":
        out["two_wells"] = realism.flat_wells(FLAT_SHAPE["z_in"], FLAT_SHAPE["z_out"],
                                              FLAT_SHAPE["h"], FLAT_WALL, timing)  # fmt: skip
    out["two_wells_deepening"] = recovery.deepening(a_start, timing, depth())
    return out


def _stem(stage: str) -> str:
    if toy() == "first" or (toy() == "monotone" and stage in SHARED_WITH_FIRST):
        return f"toy_v2_{stage}"
    return f"toy_v2_{toy()}_{stage}"


def write(stage: str, payload: Any, commit: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"{_stem(stage)}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"revision": commit, "toy": toy(), **payload}, fh, default=_plain)


def read(stage: str) -> dict[str, Any]:
    with gzip.open(OUT / f"{_stem(stage)}.json.gz", "rt", encoding="utf-8") as fh:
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


@cache
def all_twins() -> list[twins.Twin]:
    return twins.load()[0]


def standard() -> list[twins.Twin]:
    return [t for t in all_twins() if t.standard]


def small_names() -> list[str]:
    """The 20 standard-task twins of the smallest size, drawn with a recorded seed."""
    names = sorted(t.session for t in standard())
    rng = np.random.default_rng(ss.seed_of("sizes", SMALL))
    return sorted(rng.choice(names, size=SMALL, replace=False).tolist())


@cache
def pushes() -> dict[str, ss.Push]:
    record = read("push")
    out = {
        name: ss.Push(collapse=s["collapse"], force=s["force"])
        for name, s in record["settings"].items()
    }
    out["Inagaki"] = ss.Push(**record["inagaki"]["push"])
    return out


def bilateral_only(twin: twins.Twin) -> dict[str, int]:
    """Inagaki's silencing was bilateral, so under Inagaki's light every silenced trial is."""
    return {"both": sum(twin.silenced.values())}


def inagaki_timing(_: twins.Twin) -> ss.Timing:
    return ss.INAGAKI


def _pool(fn: Callable[[Any], Any], jobs: Sequence[Any], workers: int) -> list[Any]:
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(fn, jobs))


# --- push ---------------------------------------------------------------------------------


def _push_job(name: str) -> tuple[str, dict[str, Any]]:
    cfg = config()
    land = landscapes(a_start(), ss.INAGAKI, cfg)["two_wells"]  # the toy's own two_wells
    target = TARGETS[name]
    if name == "Inagaki bilateral":
        _, rec = push.fit(standard(), land, cfg, both=target, one_side=None,
                          timing=inagaki_timing, sites=bilateral_only)  # fmt: skip
    elif target.sites == "both":
        _, rec = push.fit(all_twins(), land, cfg, both=target, one_side=None)
    else:
        _, rec = push.fit(all_twins(), land, cfg, both=None, one_side=target)
    return name, rec


def stage_push(args: argparse.Namespace, commit: str) -> None:
    fitted = dict(_pool(_push_job, list(TARGETS), args.jobs))
    settings = {}
    for setting, (both, one) in SETTINGS.items():
        g, f = fitted[both]["both"]["g"], fitted[one]["one side"]["f"]
        settings[setting] = {
            "collapse": {"left": 0.0, "right": 0.0, "both": g},
            "force": {"left": -f, "right": f, "both": 0.0},
            "targets": {"both": both, "one side": one},
        }
    g = fitted["Inagaki bilateral"]["both"]["g"]
    inagaki = {"push": {"collapse": {"left": 0.0, "right": 0.0, "both": g},
                        "force": {"left": 0.0, "right": 0.0, "both": 0.0}}}  # fmt: skip
    targets = {k: vars(v) for k, v in TARGETS.items()}
    write("push", {"targets": targets, "fits": fitted, "settings": settings,
                   "inagaki": inagaki, "inagaki_table_2": INAGAKI_TABLE_2}, commit)  # fmt: skip
    for name, rec in fitted.items():
        key = "both" if "both" in rec else "one side"
        r = rec[key]
        strength = f"g {r['g']:.3f}" if key == "both" else f"f {r['f']:.3f}"
        print(f"{name}: target {r['target']:.1f}% correct, toy control {rec['control']:.1f}%, "
              f"{strength}, reached {r['reached']:.1f}%")  # fmt: skip


# --- depth --------------------------------------------------------------------------------


def stage_depth(args: argparse.Namespace, commit: str) -> None:
    out = recovery.fit_depth(standard(), config(), DEPTH_GRID)
    write("depth", out, commit)
    for row in out["grid"]:
        print(f"a_start {row['a_start']:.2f}  sse {row['sse']:.4f}")
    print(f"chosen a_start {out['a_start']}")


@cache
def a_start() -> float:
    """The depth input's start as a share of its end depth."""
    if toy() == "realistic":
        return 1.0  # the flat wells carry no depth input
    return float(read("depth")["a_start"])


@cache
def depth() -> float:
    """two_wells' depth, a = b, v1's 1 in the first toy and fitted in the realistic one."""
    return 1.0


# --- realism ------------------------------------------------------------------------------

CUE_GRID = (0.1, 0.3, 0.5, 1.0)
END_DEPTHS = (1.0, 2.0, 4.0, 8.0, 16.0)
START_SHARES = (0.05, 0.1, 0.2, 0.4, 0.7, 1.0)


def _realism_job(job: tuple[float, float, float]) -> dict[str, Any]:
    """The toy's undisturbed selectivity under Inagaki's trial at cue strength c0, end depth and
    the depth input's start as a share of it, against Inagaki's, on the ball itself (D-146)."""
    cue, end, share = job
    base = load_config()
    cfg = base.model_copy(update={"trial": base.trial.model_copy(update={"cue_c0": cue})})
    target, _ = recovery.inagaki_selectivity()
    land = recovery.deepening(share, ss.INAGAKI, end)
    mine, _ = recovery.toy_selectivity(standard(), land, cfg)
    return {"cue": cue, "depth": end, "a_start": share,
            "sse": float(np.sum((mine - target) ** 2)), "curve": mine.tolist()}  # fmt: skip


def stage_realism(args: argparse.Namespace, commit: str) -> None:
    """The cue c0, two_wells' end depth and the depth input's start fitted together so that the
    toy's undisturbed selectivity rises through the delay as Inagaki's does, a start share of 1
    being no deepening."""
    if toy() != "realistic":
        raise SystemExit("realism fits the realistic toy, run it with --toy realistic")
    jobs = [(c, d, a) for c in CUE_GRID for d in END_DEPTHS for a in START_SHARES]
    grid = _pool(_realism_job, jobs, args.jobs)
    best = min(grid, key=lambda r: r["sse"])
    plain = min((r for r in grid if r["a_start"] >= 1.0), key=lambda r: r["sse"])
    target, at = recovery.inagaki_selectivity()
    write("realism", {"cue": best["cue"], "depth": best["depth"], "a_start": best["a_start"],
                      "grid": grid, "best_without_depth_input": plain, "target": target.tolist(),
                      "from_delay_start_s": at.tolist()}, commit)  # fmt: skip
    print(f"chosen cue {best['cue']}, depth {best['depth']}, a_start share {best['a_start']}, "
          f"sse {best['sse']:.3f}; without the depth input: cue {plain['cue']}, depth "
          f"{plain['depth']}, sse {plain['sse']:.3f}")  # fmt: skip
    print("delay s  inagaki  toy  toy without depth input")
    for k in range(0, len(target), 4):
        print(f"{at[k]:6.2f}  {target[k]:7.3f}  {best['curve'][k]:7.3f}  {plain['curve'][k]:7.3f}")


@cache
def active() -> tuple[str, ...]:
    """The landscapes that run. When the depth input's fit lands on a start share of 1, no
    deepening, two_wells_deepening is two_wells itself and does not run twice."""
    if a_start() >= 1.0:
        return tuple(n for n in LANDSCAPES if n != "two_wells_deepening")
    return LANDSCAPES


# --- flat wells, the realistic toy -------------------------------------------------------

FLAT_WALL = 20.0  # the outer walls' stiffness, steep beside the flat bottoms
#: The v2 toy's two_wells (D-149): the flat shape with cue 5 that keeps memory and a real sigma,
#: giving up the rise (T-T29).
FLAT_SHAPE = {"cue": 5.0, "z_in": 0.5, "z_out": 1.4, "h": 1.0}
FLAT_GRID = {"cue": (0.5, 1.0, 2.0, 5.0), "z_in": (0.1, 0.2, 0.3, 0.5),
             "z_out": (0.8, 1.1, 1.4), "h": (1.0, 2.0, 4.0, 8.0)}  # fmt: skip
MEMORY_FLOOR = 87.0 - 8.4  # Inagaki's stated control less one s.d. (T-I30)
SIGMA_BAND = (0.75, 1.25)  # the ball's multi-lag sigma within 25% of the twin's own
#: The shapes rejected before the flat wells, kept as rows (T-T26, T-T27), and v1's two_wells.
QUARTIC_ROWS = (("v1 two_wells", 1.0, 1.0, 1.0), ("best shape, quartic", 0.3, 16.0, 0.7),
                ("shape and memory, quartic", 5.0, 32.0, 0.7))  # fmt: skip


def _flat_job(job: tuple[str, float, float, float, float, float]) -> dict[str, Any]:
    kind, cue, a, b, c, d = job
    base = load_config()
    cfg = base.model_copy(update={"trial": base.trial.model_copy(update={"cue_c0": cue})})
    if kind == "flat":
        land: Landscape = realism.flat_wells(a, b, c, d, ss.INAGAKI)
        shape = {"z_in": a, "z_out": b, "h": c, "k_wall": d}
    else:
        land = recovery.deepening(b, ss.INAGAKI, a)
        shape = {"depth": a, "a_start": b}
    return {"kind": kind, "cue": cue, **shape, **realism.evaluate(standard(), land, cfg)}


def stage_flat(args: argparse.Namespace, commit: str) -> None:
    """The flat-bottomed, steep-walled two_wells of the realistic toy, chosen to give a rising
    selectivity, kept memory and a real multi-lag sigma together, with the rejected quartic
    shapes read the same way beside it."""
    if toy() != "realistic":
        raise SystemExit("flat fits the realistic toy, run it with --toy realistic")
    g = FLAT_GRID
    jobs: list[tuple[str, float, float, float, float, float]] = [
        ("flat", c, zi, zo, h, FLAT_WALL)
        for c in g["cue"] for zi in g["z_in"] for zo in g["z_out"] for h in g["h"]
    ]  # fmt: skip
    jobs += [("quartic", c, d, a, 0.0, 0.0) for _, c, d, a in QUARTIC_ROWS]
    rows = _pool(_flat_job, jobs, args.jobs)
    flat = [r for r in rows if r["kind"] == "flat"]
    quartic = dict(zip([n for n, *_ in QUARTIC_ROWS], [r for r in rows if r["kind"] == "quartic"],
                       strict=True))  # fmt: skip

    def keeps(r: dict[str, Any]) -> bool:
        ratio = r["sigma_ratio"]
        return bool(r["correct"] >= MEMORY_FLOOR and ratio is not None
                    and SIGMA_BAND[0] <= ratio <= SIGMA_BAND[1])  # fmt: skip

    passing = [r for r in flat if keeps(r)]
    chosen = min(passing, key=lambda r: r["sse"]) if passing else None
    write("flat", {"grid": flat, "quartic": quartic, "chosen": chosen, "memory_floor":
                   MEMORY_FLOOR, "sigma_band": SIGMA_BAND, "k_wall": FLAT_WALL,
                   "best_shape": min(flat, key=lambda r: r["sse"]),
                   "best_memory": max(flat, key=lambda r: r["correct"])}, commit)  # fmt: skip
    for name, r in quartic.items():
        print(f"{name}: sse {r['sse']:.2f}, correct {r['correct']:.1f}%, sigma ratio "
              f"{r['sigma_ratio']}, no sigma {r['no_sigma']}")  # fmt: skip
    print(f"flat shapes keeping memory and sigma: {len(passing)} of {len(flat)}")
    for r in sorted(flat, key=lambda r: r["sse"])[:8]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
               if k != "curve"})  # fmt: skip
    print("chosen:", None if chosen is None else {k: v for k, v in chosen.items() if k != "curve"})


# --- calibrate (Stage 1) ------------------------------------------------------------------


def _calibrate_job(job: tuple[str, str]) -> dict[str, Any]:
    session, name = job
    twin = next(t for t in all_twins() if t.session == session)
    cfg = config()
    land = landscapes(a_start(), ss.chen_timing(twin), cfg)[name]
    started = time.perf_counter()
    got = ss.knob_for(twin, land, cfg)
    return {
        "twin": session, "landscape": name, "standard": twin.standard, "units": twin.units,
        "undisturbed": twin.undisturbed, "silenced": twin.silenced, "sigma_true": twin.sigma,
        "R_target": twin.R, "chen_training": twin.training, "chen_k_net": twin.k_net,
        **got, "seconds": time.perf_counter() - started,
    }  # fmt: skip


def stage_calibrate(args: argparse.Namespace, commit: str) -> None:
    jobs = [(t.session, name) for name in active() for t in all_twins()]
    records = _pool(_calibrate_job, jobs, args.jobs)
    write("calibrate", {"records": records}, commit)
    for name in active():
        mine = [r for r in records if r["landscape"] == name]
        ratio = [r["R"] / r["R_target"] for r in mine if r["R"]]
        failed = sum(1 for r in mine if not r["R"])
        print(
            f"{name}: R reached / target median {np.median(ratio):.3f}, middle half "
            f"{np.percentile(ratio, 25):.3f} to {np.percentile(ratio, 75):.3f}, failed {failed}"
        )


@cache
def knobs() -> dict[tuple[str, str], float]:
    return {(r["twin"], r["landscape"]): r["lam"] for r in read("calibrate")["records"]}


# --- stage 2 ------------------------------------------------------------------------------


def _behaviour_job(job: tuple[str, str]) -> dict[str, Any]:
    setting, name = job
    cfg = config()
    land = landscapes(a_start(), ss.chen_timing(all_twins()[0]), cfg)[name]
    p = pushes()[setting]
    return {"setting": setting, "landscape": name,
            "behaviour": push.behaviour(all_twins(), land, cfg, p)}  # fmt: skip


def _recovery_job(job: tuple[str, str, str]) -> dict[str, Any]:
    """One standard-task twin's recovery under Inagaki's light, or, with kind "v1 g", under
    Chen's light with v1's pull of 4.7 on every site."""
    session, name, kind = job
    twin = next(t for t in all_twins() if t.session == session)
    cfg = config()
    lam = knobs()[(session, name)]
    if kind == "inagaki":
        land = landscapes(a_start(), ss.INAGAKI, cfg)[name]
        b = ss.build(twin, land, cfg, pushes()["Inagaki"], lam=lam, timing=ss.INAGAKI,
                     sites=bilateral_only(twin))  # fmt: skip
    else:
        land = landscapes(a_start(), ss.chen_timing(twin), cfg)[name]
        v1 = ss.Push(collapse={"left": 4.7, "right": 4.7, "both": 4.7})
        b = ss.build(twin, land, cfg, v1, lam=lam)
    out: dict[str, Any] = {"twin": session, "landscape": name, "kind": kind}
    full_end = b.timing.light().full_end_s
    for v in VARIANTS:
        dec = b.decoded[v]
        if isinstance(dec, str):
            out[v] = {"failure": dec}
            continue
        rows = {"silenced": np.flatnonzero(b.site > 0),
                "bilateral": np.flatnonzero(b.site == ss.SITE_CODES["both"])}  # fmt: skip
        out[v] = {
            k: recovery.times(
                dec.z, b.side, r, dec.drift_trials, starts=dec.starts, full_end=full_end
            )
            for k, r in rows.items()
            if r.size
        }
        out[v]["R"] = ss.reading(dec)["R"]
        out[v]["wrong_side"] = float(np.mean(b.lick[v][b.site > 0] != b.side[b.site > 0]))
    return out


def stage_stage2(args: argparse.Namespace, commit: str) -> None:
    calibrated = read("calibrate")["records"]
    pull = {}
    for name in active():
        rows = [r for r in calibrated if r["landscape"] == name and r["reading"]]
        k_net = np.array([r["reading"]["k_net"] for r in rows])
        still = np.array([r["reading"]["still_ball"] for r in rows if r["reading"]["still_ball"]])
        pull[name] = {
            "twins": len(rows), "k_net_median": float(np.median(k_net)),
            "still_ball_median": float(np.median(still)),
            "inside_chen_middle": bool(CHEN_MIDDLE[0] <= np.median(k_net) <= CHEN_MIDDLE[1]),
            "k_net_quartiles": np.percentile(k_net, [25, 75]).tolist(),
        }  # fmt: skip
    jobs = [(s, name) for s in SETTINGS for name in active()]
    behaviour = _pool(_behaviour_job, jobs, args.jobs)
    rec_jobs = [(t.session, name, "inagaki") for name in active() for t in standard()]
    rec_jobs += [(t.session, "two_wells", "v1 g") for t in standard()]
    recoveries = _pool(_recovery_job, rec_jobs, args.jobs)
    write("stage2", {"pull": pull, "behaviour": behaviour, "recovery": recoveries}, commit)
    for name, p in pull.items():
        print(
            f"pull {name}: k - k_blur median {p['k_net_median']:.3f}, sigma^2 / (2 Var z) "
            f"{p['still_ball_median']:.3f}, inside Chen's middle half {p['inside_chen_middle']}"
        )
    for b in behaviour:
        x = b["behaviour"]
        print(
            f"behaviour {b['setting']} {b['landscape']}: control {x['control']['correct']:.1f}, "
            f"bilateral {x['both']['correct']:.1f}, one side {x['one side']['correct']:.1f} "
            f"(ipsi {x['ipsilateral']['correct']:.1f}, contra {x['contralateral']['correct']:.1f})"
        )


# --- build --------------------------------------------------------------------------------


def _build_job(job: tuple[str, str, str]) -> dict[str, Any]:
    session, name, setting = job
    twin = next(t for t in all_twins() if t.session == session)
    cfg = config()
    land = landscapes(a_start(), ss.chen_timing(twin), cfg)[name]
    b = ss.build(twin, land, cfg, pushes()[setting], lam=knobs()[(session, name)])
    out: dict[str, Any] = {"twin": session, "standard": twin.standard}
    for v in VARIANTS:
        for true in (False, True):
            p = ss.paths(b, v, true)
            out[f"{v}{' true' if true else ''}"] = p if isinstance(p, str) else _compact(p)
        silenced = b.site > 0
        out[f"{v} wrong side"] = float(np.mean(b.lick[v][silenced] != b.side[silenced]))
    return out


def _compact(p: shared.Paths) -> shared.Paths:
    """The paths with positions in single precision, for the cache."""
    return shared.Paths(**{**vars(p), "z": p.z.astype(np.float32)})


def cache_path(setting: str, name: str) -> Any:
    root = CACHE if toy() == "first" else CACHE / toy()
    return root / setting / f"{name}.pkl"


def stage_build(args: argparse.Namespace, commit: str) -> None:
    for setting in SETTINGS:
        for name in active():
            started = time.perf_counter()
            jobs = [(t.session, name, setting) for t in all_twins()]
            built = _pool(_build_job, jobs, args.jobs)
            cache_path(setting, name).parent.mkdir(parents=True, exist_ok=True)
            with cache_path(setting, name).open("wb") as fh:
                pickle.dump({"revision": commit, "sessions": built}, fh)
            failed = {k: sum(1 for b in built if isinstance(b[k], str))
                      for k in ("A", "B", "A true", "B true")}  # fmt: skip
            print(f"built {setting} {name}: {len(built)} twins in "
                  f"{time.perf_counter() - started:.0f} s, failures {failed}")  # fmt: skip


def load(setting: str, name: str) -> list[dict[str, Any]]:
    with cache_path(setting, name).open("rb") as fh:
        out: list[dict[str, Any]] = pickle.load(fh)["sessions"]
    return out


def sessions(built: list[dict[str, Any]], kind: str, names: Sequence[str] | None) -> Any:
    """The usable paths of one kind, A or B, decoded or true, for the twins ``names``."""
    keep = None if names is None else set(names)
    return [b[kind] for b in built if not isinstance(b[kind], str)
            and (keep is None or b["twin"] in keep)]  # fmt: skip


# --- stage 3 ------------------------------------------------------------------------------


def _fit_job(job: tuple[str, str, str, float, str, tuple[str, ...] | None]) -> dict[str, Any]:
    setting, name, kind, w, size, names = job
    paths = sessions(load(setting, name), kind, names)
    seed = ss.seed_of("bootstrap", setting, name, kind, size, w)
    result = shared.run(paths, w, seed)
    result.pop("scored", None)
    return {"setting": setting, "landscape": name, "kind": kind, "w": w, "size": size,
            "sessions": len(paths), **result}  # fmt: skip


def _margin_line(r: dict[str, Any]) -> str:
    if "margins" not in r:
        return f"failed: {r.get('failure')}"
    m = r["margins"]
    sw, cd = m["single_well"], m["cue_driven"]
    line = (f"over single_well {sw['margin']:.1f} ({sw['interval'][0]:.1f} to "
            f"{sw['interval'][1]:.1f}), over cue_driven {cd['margin']:.1f} ({cd['interval'][0]:.1f}"
            f" to {cd['interval'][1]:.1f})")  # fmt: skip
    if "likelihood_ratio_single_well" in m:
        line += f", LR {m['likelihood_ratio_single_well']:.1f}"
    penalty = m["penalty"]
    if isinstance(penalty, dict):
        return line + ", penalty " + ", ".join(f"{k} {v:g}" for k, v in penalty.items())
    return line + f", penalty {penalty:.1f}"


def stage_stage3(args: argparse.Namespace, commit: str) -> None:
    names = tuple(t.session for t in standard())
    jobs = [(s, name, v, w, "standard", names) for s in SETTINGS for name in active()
            for v in VARIANTS for w in W_GRID]  # fmt: skip
    results = _pool(_fit_job, jobs, args.jobs)
    choice = {}
    for s in SETTINGS:

        def margin(v: str, w: float, s: str = s) -> float:
            r = next(x for x in results if x["setting"] == s and x["landscape"] == "two_wells"
                     and x["kind"] == v and x["w"] == w)  # fmt: skip
            return float(r["margins"]["single_well"]["margin"]) if "margins" in r else np.nan

        a_best = max(W_GRID, key=lambda w: margin("A", w))
        b_best = min(W_GRID, key=lambda w: abs(margin("B", w)))
        choice[s] = {"largest A margin": a_best, "B margin nearest zero": b_best,
                     "agree": a_best == b_best}  # fmt: skip
    write("stage3", {"results": results, "choice": choice}, commit)
    for r in results:
        print(f"{r['setting']} {r['landscape']} {r['kind']} w {r['w']}: {_margin_line(r)}")
    print(json.dumps(choice))


# --- check3 -------------------------------------------------------------------------------

CHECK_W = 0.3  # the weight at which stage 3's false win was first checked (T-T22)


def _check_job(job: tuple[str, str, str, bool]) -> dict[str, Any]:
    """The shared fit on the standard-task twins at CHECK_W, plain or with every session's blur
    pull given to every model."""
    setting, name, kind, with_blur = job
    names = {t.session for t in standard()}
    paths = sessions(load(setting, name), kind, tuple(names))
    seed = ss.seed_of("check3", setting, name, kind, with_blur)
    result = shared.run(paths, CHECK_W, seed, blur=with_blur)
    scored = result.pop("scored", [])
    pairs = sum(x["pairs"] for x in scored)
    return {"setting": setting, "landscape": name, "kind": kind, "blur": with_blur,
            "sessions": len(paths), "pairs": pairs, **result}  # fmt: skip


def stage_check3(args: argparse.Namespace, commit: str) -> None:
    """Stage 3's checks through the runner (T-T22): decoded against true positions, the entry
    curve by R on single_well's and two_wells' own data, and the blur pull given to every
    model, on the sessions stage 3 used."""
    kinds = [f"{v}{t}" for v in VARIANTS for t in ("", " true")]
    jobs = [(s, name, k, b) for s in SETTINGS for name in active() for k in kinds
            for b in (False, True) if not (b and k.endswith("true"))]  # fmt: skip
    results = _pool(_check_job, jobs, args.jobs)
    entry_jobs = [(s, name, "A", CHECK_W, "standard") for s in SETTINGS
                  for name in ("single_well", "two_wells")]  # fmt: skip
    entries = _pool(_entry_job, entry_jobs, args.jobs)
    write("check3", {"w": CHECK_W, "results": results, "entry": entries}, commit)
    for r in results:
        print(f"{r['setting']} {r['landscape']} {r['kind']}{' blur' if r['blur'] else ''}: "
              f"{_margin_line(r)}")  # fmt: skip
    for e in entries:
        first = e["curve"][0]
        print(
            f"entry {e['setting']} {e['landscape']}: at {first['sessions']} twins, R up to "
            f"{first['R']:.3f}, over single_well {_margin(first)}; entry {e['entry']}"
        )


def _margin(c: dict[str, Any]) -> str:
    x = c["single_well"]
    return f"{x['margin']:.1f} ({x['interval'][0]:.1f} to {x['interval'][1]:.1f})"


# --- filter (D-144) ----------------------------------------------------------------------


def score_trials(b: ss.Built, variant: str) -> filtered.Trials | str:
    """The session's score-half silenced trials for the grid filter, with the bins in the last
    600 ms of the delay from light off, and the session's multi-lag sigma from its decode."""
    dec = b.decoded[variant]
    if isinstance(dec, str):
        return dec
    lags = shared.noise(dec.z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    assert dec.loglik is not None and dec.grid is not None
    cols = np.flatnonzero(dec.window & (dec.starts >= b.timing.light().off_s - 1e-9))
    rows = b.halves["score"]
    emissions = dec.loglik[np.ix_(rows, cols)]
    return filtered.Trials(b.twin, dec.grid, float(lags["sigma"]), [(emissions, b.side[rows])])


def _filter_score_job(job: tuple[str, str, str, dict[Any, Any]]) -> dict[str, Any]:
    """One twin's filter scores under every cheap fit of its setting and landscape."""
    session, name, setting, fits = job
    twin = next(t for t in all_twins() if t.session == session)
    cfg = config()
    land = landscapes(a_start(), ss.chen_timing(twin), cfg)[name]
    b = ss.build(twin, land, cfg, pushes()[setting], lam=knobs()[(session, name)],
                 emissions=True)  # fmt: skip
    out: dict[str, Any] = {"twin": session}
    for v in VARIANTS:
        trials = score_trials(b, v)
        if isinstance(trials, str):
            out[v] = trials
            continue
        out[v] = {str(w): filtered.score(fits[(v, w)], trials) for w in W_GRID
                  if (v, w) in fits}  # fmt: skip
    return out


def cheap_fits(setting: str, name: str, names: tuple[str, ...]) -> tuple[dict[Any, Any], Any]:
    """The cheap version's models for each variant and w, fitted on the decoded pairs of the
    twins ``names``, and each store's effective degrees of freedom."""
    built = load(setting, name)
    fits, edf = {}, {}
    for v in VARIANTS:
        paths = sessions(built, v, names)
        for w in W_GRID:
            store = shared.fit(paths, w)
            if store.ok:
                fits[(v, w)] = filtered.models_of(store)
                edf[(v, w)] = float(projection.spline_edf(store))
    return fits, edf


def stage_filter(args: argparse.Namespace, commit: str) -> None:
    """The cheap version of D-144 on the standard-task twins: every model fitted on decoded
    pairs as the shared fit fits them and scored through the grid filter, at every w, with the
    pass conditions in their order."""
    names = tuple(t.session for t in standard())
    results = []
    for setting in SETTINGS:
        for name in active():
            fits, edf = cheap_fits(setting, name, names)
            usable = {b["twin"] for b in load(setting, name) if not isinstance(b["A"], str)}
            jobs = [(t, name, setting, fits) for t in names if t in usable]
            scored = _pool(_filter_score_job, jobs, args.jobs)
            for v in VARIANTS:
                for w in W_GRID:
                    rows = [x[v][str(w)] for x in scored if isinstance(x[v], dict)
                            and str(w) in x[v]]  # fmt: skip
                    if not rows:
                        continue
                    seed = ss.seed_of("filter", setting, name, v, w)
                    m = shared.margins(rows, edf[(v, w)], seed)
                    results.append({"setting": setting, "landscape": name, "kind": v, "w": w,
                                    "edf": edf[(v, w)], "margins": m,
                                    "pairs": sum(r["pairs"] for r in rows)})  # fmt: skip
            print(f"filtered {setting} {name}", flush=True)
    checks = pass_conditions(results)
    write("filter", {"version": "cheap", "results": results, "pass": checks}, commit)
    for r in results:
        print(f"{r['setting']} {r['landscape']} {r['kind']} w {r['w']}: {_margin_line(r)}")
    print(json.dumps(checks, indent=1))


def pass_conditions(results: list[dict[str, Any]]) -> dict[str, Any]:
    """D-144's pass conditions in order, per setting and w: single_well's own data under A and
    under B spans zero, cue_driven's own data spans zero or favours cue_driven, and two_wells
    under A is clear of zero, each over single_well and the last over the best rival."""
    out: dict[str, Any] = {}
    for r in results:
        key = f"{r['setting']} w {r['w']}"
        m = r["margins"]
        row = out.setdefault(key, {})
        if r["landscape"] == "single_well":
            lo, hi = m["single_well"]["interval"]
            row[f"single_well {r['kind']} spans zero"] = bool(lo <= 0 <= hi)
        if r["landscape"] == "cue_driven" and r["kind"] == "A":
            lo, hi = m["cue_driven"]["interval"]
            row["cue_driven spans zero or favours cue_driven"] = bool(lo <= 0)
        if r["landscape"] == "two_wells" and r["kind"] == "A":
            row["two_wells A clear of zero"] = bool(m[m["best_rival"]]["interval"][0] > 0)
    for row in out.values():
        row["all"] = all(row.values())
    return out


# --- filter, full version (D-144) --------------------------------------------------------

COEFFICIENTS = 10  # the store's B-spline coefficients when fitted through the filter, its penalty


def fit_trials(b: ss.Built, variant: str) -> filtered.Trials | str:
    """The session's fitting trials for the grid filter: the fit half's recovery phases from
    light off to the go cue and the undisturbed drift trials' last 600 ms of the delay, both at
    full weight, since w has no role when the spline is fitted through the filter (D-145)."""
    dec = b.decoded[variant]
    if isinstance(dec, str):
        return dec
    lags = shared.noise(dec.z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    assert dec.loglik is not None and dec.grid is not None
    st = shared.SETTINGS
    off = b.timing.light().off_s
    recovery_cols = np.flatnonzero(
        (dec.starts >= off - 1e-9) & (dec.starts + st.bin_s <= dec.go + 1e-9)
    )
    rows = b.halves["fit"]
    window_cols = np.flatnonzero(dec.window)
    groups = [
        (dec.loglik[np.ix_(rows, recovery_cols)], b.side[rows]),
        (dec.loglik[np.ix_(dec.drift_trials, window_cols)], b.side[dec.drift_trials]),
    ]
    return filtered.Trials(b.twin, dec.grid, float(lags["sigma"]), groups)


def _filter_data_job(job: tuple[str, str, str, str]) -> dict[str, Any]:
    """One twin's fitting and scoring trials for the grid filter under one variant."""
    session, name, setting, variant = job
    twin = next(t for t in all_twins() if t.session == session)
    cfg = config()
    land = landscapes(a_start(), ss.chen_timing(twin), cfg)[name]
    b = ss.build(twin, land, cfg, pushes()[setting], lam=knobs()[(session, name)],
                 variants=(variant,), emissions=True)  # fmt: skip
    return {"twin": session, "fit": fit_trials(b, variant), "score": score_trials(b, variant)}


def filter_data(setting: str, name: str, variant: str, names: tuple[str, ...], jobs: int) -> Any:
    usable = {b["twin"] for b in load(setting, name) if not isinstance(b[variant], str)}
    todo = [(t, name, setting, variant) for t in names if t in usable]
    got = _pool(_filter_data_job, todo, jobs)
    return [g for g in got if not isinstance(g["fit"], str) and not isinstance(g["score"], str)]


def stage_filter_time(args: argparse.Namespace, commit: str) -> None:
    """The compute estimate for fitting the spline through the filter: one pooled evaluation of
    the store's filter likelihood on the standard-task twins' fitting trials, timed."""
    names = tuple(t.session for t in standard())
    started = time.perf_counter()
    data = filter_data("Li", "two_wells", "A", names, args.jobs)
    built = time.perf_counter() - started
    trials = [d["fit"] for d in data]
    fits, _ = cheap_fits("Li", "two_wells", names)
    start = fits[("A", 0.0)]["store"]
    model = filtered.spline_model(np.zeros(COEFFICIENTS), start.lo, start.hi)
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        filtered.pooled(model, trials)
        times.append(time.perf_counter() - t0)
    one = float(np.median(times))
    pairs = sum(t.pairs for t in trials)
    out = {"twins": len(trials), "pairs": pairs, "data_seconds": built, "evaluation_seconds": one,
           "coefficients": COEFFICIENTS}  # fmt: skip
    write("filter_time", out, commit)
    print(json.dumps(out))


PASS_FITS = (("single_well", "A"), ("single_well", "B"), ("cue_driven", "A"), ("two_wells", "A"))


def _filter_full_job(job: tuple[str, str, str]) -> dict[str, Any]:
    """The full version on the standard-task twins for one setting, landscape and variant: the
    store and both rivals fitted by maximising the pooled filter likelihood of the fitting
    trials, each started from the cheap fit, then scored on the score half."""
    setting, name, variant = job
    names = tuple(t.session for t in standard())
    usable = {b["twin"] for b in load(setting, name) if not isinstance(b[variant], str)}
    data = [_filter_data_job((t, name, setting, variant)) for t in names if t in usable]
    data = [d for d in data if not isinstance(d["fit"], str) and not isinstance(d["score"], str)]
    fit_set = [d["fit"] for d in data]
    start = cheap_fits(setting, name, names)[0][(variant, 0.0)]
    started = time.perf_counter()
    rivals, rival_fit = filtered.fit_rivals(fit_set, start)
    lo, hi = start["store"].lo, start["store"].hi
    store, store_fit = filtered.fit_store(
        fit_set, rivals["single_well"], COEFFICIENTS, lo=lo, hi=hi
    )
    models = {"store": store, **rivals}
    scored = [filtered.score(models, d["score"]) for d in data]
    seed = ss.seed_of("filter full", setting, name, variant)
    return {"setting": setting, "landscape": name, "kind": variant, "twins": len(data),
            "store_fit": store_fit, "rival_fit": rival_fit, "edf": float(COEFFICIENTS),
            "store_beta": store.tck[1][:COEFFICIENTS].tolist() if store.tck else None,
            "range": [store.lo, store.hi], "seconds": time.perf_counter() - started,
            "margins": shared.margins(scored, float(COEFFICIENTS), seed),
            "pairs": sum(r["pairs"] for r in scored)}  # fmt: skip


def stage_filter_full(args: argparse.Namespace, commit: str) -> None:
    """D-144's pass conditions with every model fitted through the filter, w dropped (D-145)."""
    jobs = [(s, name, v) for s in SETTINGS for name, v in PASS_FITS]
    results = _pool(_filter_full_job, jobs, args.jobs)
    for r in results:
        r["w"] = "none"
    checks = pass_conditions(results)
    write("filter_full", {"version": "full", "coefficients": COEFFICIENTS, "results": results,
                          "pass": checks}, commit)  # fmt: skip
    for r in results:
        print(f"{r['setting']} {r['landscape']} {r['kind']}: {_margin_line(r)}; store "
              f"{r['store_fit']['evaluations']} evaluations, converged "
              f"{r['store_fit']['converged']}, {r['seconds']:.0f} s")  # fmt: skip
    print(json.dumps(checks, indent=1))


WARP_BINS = 12


def _warp_job(job: tuple[str, str]) -> list[dict[str, Any]]:
    """How the decoded position bends against the true one, per standard-task twin, on the
    undisturbed drift trials' last 600 ms under A: the slope of a cubic of decoded on true at
    the true centre and at the true 5th and 95th percentiles, and their correlation."""
    setting, name = job
    keep = {t.session for t in standard()}
    out = []
    for b in load(setting, name):
        p, q = b["A"], b["A true"]
        if isinstance(p, str) or isinstance(q, str) or b["twin"] not in keep:
            continue
        cols = np.flatnonzero(p.window)
        z = p.z[np.ix_(p.drift_trials, cols)].ravel().astype(float)
        x = q.z[np.ix_(p.drift_trials, cols)].ravel().astype(float)
        cubic = np.polyfit(x, z, 3)
        slope = np.polyder(cubic)
        edges = np.percentile(x, [5, 95])
        # the same without a shape: the mean decode in 12 bins of the true position, equal in
        # count, and the largest step down from one bin to the next as a share of the means'
        # range, beside the share of steps that go down
        cuts = np.percentile(x, np.linspace(0, 100, WARP_BINS + 1))
        which = np.clip(np.searchsorted(cuts, x, side="right") - 1, 0, WARP_BINS - 1)
        means = np.array([z[which == k].mean() for k in range(WARP_BINS)])
        truth = np.array([x[which == k].mean() for k in range(WARP_BINS)])
        # the binned slope over the two outer bins of each side against the four central ones
        outer = np.mean(
            [
                (means[1] - means[0]) / (truth[1] - truth[0]),
                (means[-1] - means[-2]) / (truth[-1] - truth[-2]),
            ]
        )
        inner = (means[7] - means[4]) / (truth[7] - truth[4])
        steps = np.diff(means)
        span = float(means.max() - means.min())
        out.append({"twin": b["twin"], "centre": float(np.polyval(slope, np.median(x))),
                    "edges": float(np.polyval(slope, edges).mean()),
                    "correlation": float(np.corrcoef(x, z)[0, 1]),
                    "binned_means": means.tolist(), "binned_true": truth.tolist(),
                    "outer_over_inner": float(outer / inner) if inner else None,
                    "largest_drop": float(max(0.0, -steps.min()) / span) if span > 0 else 0.0,
                    "drops": float(np.mean(steps < 0))})  # fmt: skip
    return out


def stage_warp(args: argparse.Namespace, commit: str) -> None:
    """The decoder's coordinate against the true position, on every landscape (T-T25)."""
    jobs = [("Li", name) for name in active()]
    got = dict(zip([n for _, n in jobs], _pool(_warp_job, jobs, args.jobs), strict=True))
    write("warp", {"setting": "Li", "landscapes": got}, commit)
    for name, rows in got.items():
        c = np.array([r["centre"] for r in rows])
        e = np.array([r["edges"] for r in rows])
        drop = np.array([r["largest_drop"] for r in rows])
        print(f"{name}: binned, the largest step down as a share of the range, median "
              f"{np.median(drop):.3f}, 90th percentile {np.percentile(drop, 90):.3f}")  # fmt: skip
        bends = [r["outer_over_inner"] for r in rows if r["outer_over_inner"]]
        print(f"   steps down, median share {np.median([r['drops'] for r in rows]):.2f}; outer "
              f"over central binned slope, median {np.median(bends):.2f}")  # fmt: skip
        print(f"{name}: slope of decoded on true at the centre, median {np.median(c):.2f}; at the "
              f"5th and 95th percentiles, median {np.median(e):.2f}; edge over centre, middle half "
              f"{np.percentile(e / c, 25):.2f} to {np.percentile(e / c, 75):.2f}; correlation "
              f"median {np.median([r['correlation'] for r in rows]):.2f}")  # fmt: skip


# --- shapes (D-148) -----------------------------------------------------------------------


def _shapes_job(job: tuple[str, str, str]) -> dict[str, Any]:
    """D-148 on the standard-task twins for one setting, landscape and variant: the three shape
    classes fitted through the filter on the fitting trials and scored on the score half."""
    setting, name, variant = job
    names = tuple(t.session for t in standard())
    usable = {b["twin"] for b in load(setting, name) if not isinstance(b[variant], str)}
    data = [_filter_data_job((t, name, setting, variant)) for t in names if t in usable]
    data = [d for d in data if not isinstance(d["fit"], str) and not isinstance(d["score"], str)]
    fit_set = [d["fit"] for d in data]
    start = cheap_fits(setting, name, names)[0][(variant, 0.0)]
    lo, hi = start["store"].lo, start["store"].hi
    started = time.perf_counter()
    rivals, _ = filtered.fit_rivals(fit_set, start)
    models, info = filtered.fit_shapes(fit_set, COEFFICIENTS, lo=lo, hi=hi,
                                       line_k=rivals["single_well"].k)  # fmt: skip
    scored = [filtered.score(models, d["score"]) for d in data]
    edf = info["edf"]
    seed = ss.seed_of("shapes", setting, name, variant)
    raw = filtered.margins(scored, {"single_well": 0.0, "cue_driven": 0.0}, seed)
    penalty = {r: float(edf["store"] - edf[r]) for r in ("single_well", "cue_driven")}
    return {"setting": setting, "landscape": name, "kind": variant, "twins": len(data),
            "range": [lo, hi], "fit": info, "seconds": time.perf_counter() - started,
            "raw_margins": raw, "margins": filtered.margins(scored, penalty, seed),
            "pairs": sum(r["pairs"] for r in scored), "w": "none"}  # fmt: skip


def stage_shapes(args: argparse.Namespace, commit: str) -> None:
    """D-148's pass conditions: stable points compared through the filter by shape class."""
    jobs = [(s, name, v) for s in SETTINGS for name, v in PASS_FITS]
    results = _pool(_shapes_job, jobs, args.jobs)
    checks = pass_conditions(results)
    write("shapes", {"coefficients": COEFFICIENTS, "results": results, "pass": checks}, commit)
    for r in results:
        raw = r["raw_margins"]
        print(f"{r['setting']} {r['landscape']} {r['kind']}: raw over single_well "
              f"{raw['single_well']['margin']:.1f}, over cue_driven "
              f"{raw['cue_driven']['margin']:.1f}; penalised {_margin_line(r)}; edf "
              f"{r['fit']['edf']}")  # fmt: skip
        print(f"   fixed points {r['fit']['fixed_points']}")
    print(json.dumps(checks, indent=1))


# --- the pass rule (D-152) -----------------------------------------------------------------


def rule_conditions(results: list[dict[str, Any]]) -> dict[str, Any]:
    """D-148's four pass conditions under D-152, per setting: on single_well's own data under A
    and under B and on cue_driven's the store does not pass, and on two_wells under A it does,
    the store passing only with its penalised margin clear of zero and two wells in its fit."""
    out: dict[str, Any] = {}
    for r in results:
        row = out.setdefault(r["setting"], {})
        verdict = r["store"]["passes"]
        if r["landscape"] == "single_well":
            row[f"single_well {r['kind']}: the store does not pass"] = not verdict
        elif r["landscape"] == "cue_driven" and r["kind"] == "A":
            row["cue_driven: the store does not pass"] = not verdict
        elif r["landscape"] == "two_wells" and r["kind"] == "A":
            row["two_wells A: the store passes"] = verdict
    for row in out.values():
        row["all"] = all(row.values())
    return out


def stage_passrule(args: argparse.Namespace, commit: str) -> None:
    """D-148's pass conditions read again under D-152 from the shape-class record, with the
    store's slope turns as a diagnostic. No fit is run."""
    results = []
    for r in read("shapes")["results"]:
        lo, hi = r["range"]
        store = filtered.spline_model(np.asarray(r["fit"]["coefficients"]["store"]), lo, hi)
        points = r["fit"]["fixed_points"]["store"]
        verdict = filtered.store_passes(r["margins"], points)
        results.append({"setting": r["setting"], "landscape": r["landscape"],
                        "kind": r["kind"], "store": verdict, "fixed_points": points,
                        "slope_turns": filtered.slope_turns(store, lo, hi),
                        "margins": r["margins"]})  # fmt: skip
    checks = rule_conditions(results)
    write("passrule", {"source": _stem("shapes"), "results": results, "pass": checks}, commit)
    for r in results:
        v = r["store"]
        print(f"{r['setting']} {r['landscape']} {r['kind']}: clear {v['clear_of_zero']}, two "
              f"wells {v['two_wells']}, passes {v['passes']}; stable "
              f"{len(r['fixed_points']['both stable'])}, unstable "
              f"{len(r['fixed_points']['both unstable'])}, turns {r['slope_turns']}")  # fmt: skip
    print(json.dumps(checks, indent=1))


# --- Route B as the second instrument (D-150) ---------------------------------------------

#: Route B's finished fits on v1's toy sessions (#115), each a run folder and its input under the
#: Route B worktree's outputs. No Route B fit is run here.
ROUTE_B_FITS = (
    *((f"route_b/{n}_t400_s0.15_g0_k10", f"route_b/{n}_t400_s0.15_g0_k10/input.npz") for n in
      ("two_wells", "single_well", "cue_driven", "slope_barrier", "line", "two_wells_deepening")),
    *((f"route_b/{n}_t400_s0.15_g0_k15", f"route_b/{n}_t400_s0.15_g0_k15/input.npz") for n in
      ("two_wells", "single_well")),
    *((f"route_b/two_wells_t400_s0.15_g{g}_k100_nostop",
       f"route_b/two_wells_t400_s0.15_g{g}_k100_nostop/input.npz") for g in (0, 1, 2)),
    ("route_b_timed/cpu_k100_e150", "route_b_timed/input_k100.npz"),
)  # fmt: skip
ROUTE_B_ROOT = REPO_ROOT.parent / "rp3-routeb" / "outputs" / "toy"
#: v1's configuration before D-120, under which Route B's inputs were built: its cue_driven was
#: the walled version, kept as cue_driven_walls.
BEFORE_D120 = "aab70fa2b78d259e"  # pragma: allowlist secret, a configuration hash


def _route_b_job(job: tuple[str, str, str]) -> dict[str, Any]:
    """One Route B fit's session through D-148's filter on the trials Route B saw: the session
    rebuilt from its input's seeds and checked against the input's true positions, the decoder's
    direction and tuning from its training trials, the drift trials' emissions from Route B's own
    spikes in the last 600 ms, the three shape classes fitted on each half and scored on the
    other, beside Route B's fitted stable points for the same half at its last epoch."""
    root, run, source = job
    d = np.load(Path(root) / source)
    meta = dict(re.findall(r"(\w+)=(\S+)", " ".join(str(m) for m in d["meta"])))
    landscape, trials, sigma = meta["landscape"], int(meta["trials"]), float(meta["sigma"])
    simulated = landscape
    if landscape == "cue_driven" and meta["config_hash"] == BEFORE_D120:
        simulated = "cue_driven_walls"
    cfg = load_config()
    sim = v1_simulate(cfg, simulated, trials, sigma, seed=int(meta["session"]),
                      protocol="half_delay")  # fmt: skip
    go = cfg.trial.sample_s + cfg.trial.delay_s
    window_s = float(d["window_s"])
    drift = d["drift_rows"]
    steps = np.flatnonzero((sim.t >= go - window_s - 1e-9) & (sim.t <= go + 1e-9))
    rebuilt = float(np.abs(sim.z[np.ix_(drift, steps)] - d["z_window"]).max())
    out: dict[str, Any] = {"run": run, "landscape": landscape, "simulated": simulated,
                           "trials": trials, "sigma": sigma, "cells": int(d["k"]),
                           "rebuilt_max_difference": rebuilt,
                           "truth_stable": d["stable"].tolist(),
                           "truth_ridges": d["ridges"].tolist()}  # fmt: skip
    if rebuilt > 1e-4:
        return out | {"failure": "the rebuilt session differs from Route B's"}
    drawn = toy_cells.draw_cells(cfg, seed=int(d["cells_seed"]))
    chosen = d["chosen"]
    base = toy_cells.base_counts(drawn, sim.z, chosen, cfg.dt_s)
    dec = ss.decode(base, sim.side, sim.outcome == "correct", sim.silenced, go=go,
                    split_seed=int(meta["split"]), emissions=True)  # fmt: skip
    if isinstance(dec, str):
        return out | {"failure": dec}
    out["drift_rows_match"] = bool(np.array_equal(np.sort(drift), dec.drift_trials))
    st = shared.SETTINGS
    bins = round(window_s / st.bin_s)
    counts = np.zeros((chosen.size, drift.size, bins), dtype=np.int32)
    which = np.minimum((d["time"] / st.bin_s).astype(int), bins - 1)
    np.add.at(counts, (d["unit"], d["trial"], which), 1)
    assert dec.tuning is not None and dec.grid is not None
    full = tuned.log_likelihoods(dec.tuning, counts, st.bin_s)
    m_right, m_left = dec.scale
    z = (2.0 * tuned.ml_decode(dec.tuning, full) - (m_right + m_left)) / (m_right - m_left)
    loglik = full.astype(np.float32)
    halves: list[filtered.Trials | None] = []
    for h in (0, 1):
        mine = d["half"] == h
        lags = projection.multi_lag_noise(z[mine], np.ones(z[mine].shape, dtype=bool),
                                          bin_s=st.bin_s)  # fmt: skip
        halves.append(
            None
            if lags["sigma"] is None
            else filtered.Trials(
                f"{run} half {h}", dec.grid, float(lags["sigma"]), [(loglik[mine], d["side"][mine])]
            )
        )
    wells = json.loads((Path(root) / run / "wells_by_epoch.json").read_text(encoding="utf-8"))
    for h in (0, 1):
        last = wells[f"half{h}"]["rows"][-1]
        entry: dict[str, Any] = {"route_b": {"epoch": last["epoch"], "stable": last["stable_z"],
                                             "ridges": last["ridges_z"]}}  # fmt: skip
        fit_on, score_on = halves[h], halves[1 - h]
        if fit_on is None or score_on is None:
            out[f"half{h}"] = entry | {"failure": "noise"}
            continue
        out[f"half{h}"] = entry | {"filter": _route_b_half(z[d["half"] == h], fit_on, score_on)}
    return out


def _route_b_half(
    zs: npt.NDArray[np.float64], fit_on: filtered.Trials, score_on: filtered.Trials
) -> dict[str, Any]:
    """D-148's three shape classes fitted through the filter on one half and scored on the
    other, started from the line fitted on the half's decoded pairs."""
    st = shared.SETTINGS
    now, after = zs[:, :-1].ravel(), zs[:, 1:].ravel()
    k0 = -float(np.sum(now * (after - now)) / np.sum(now**2)) / st.bin_s
    start = {"single_well": filtered.Model("single_well", k=k0),
             "cue_driven": filtered.Model("cue_driven", k=k0, c=1.0)}  # fmt: skip
    rivals, _ = filtered.fit_rivals([fit_on], start)
    lo, hi = (float(v) for v in np.percentile(zs, [1, 99]))
    models, info = filtered.fit_shapes([fit_on], COEFFICIENTS, lo=lo, hi=hi,
                                       line_k=rivals["single_well"].k)  # fmt: skip
    scored = filtered.score(models, score_on)
    edf = info["edf"]
    penalty = {r: float(edf["store"] - edf[r]) for r in ("single_well", "cue_driven")}
    return {
        "fixed_points": info["fixed_points"], "edf": edf, "sigma": fit_on.sigma,
        "range": [lo, hi], "raw": {r: scored["store"] - scored[r] for r in penalty},
        "penalised": {r: scored["store"] - scored[r] - penalty[r] for r in penalty},
    }  # fmt: skip


def stage_routeb(args: argparse.Namespace, commit: str) -> None:
    """D-150: Route B's fitted stable points beside D-148's filter on the same sessions' trials."""
    jobs = [(str(args.route_b), run, source) for run, source in ROUTE_B_FITS]
    results = _pool(_route_b_job, jobs, args.jobs)
    write("routeb", {"route_b_root": str(args.route_b), "results": results}, commit)
    for r in results:
        head = (f"{r['landscape']} k{r['cells']} s{r['sigma']:g} ({r['run'].split('/')[-1]}), "
                f"truth {len(r['truth_stable'])} stable, rebuilt within "
                f"{r['rebuilt_max_difference']:.1g}")  # fmt: skip
        if r.get("failure"):
            print(head + f": failed, {r['failure']}")
            continue
        print(head + f", drift rows match {r['drift_rows_match']}")
        for h in (0, 1):
            e = r[f"half{h}"]
            rb = e["route_b"]
            line = f"   half {h}: Route B {len(rb['stable'])} stable, {len(rb['ridges'])} ridges"
            if "filter" in e:
                fp = e["filter"]["fixed_points"]["store"]
                pen = e["filter"]["penalised"]
                line += (f"; filter store {len(fp['both stable'])} stable, "
                         f"{len(fp['both unstable'])} unstable; held-out penalised margin over "
                         f"single_well {pen['single_well']:.1f}, over cue_driven "
                         f"{pen['cue_driven']:.1f}")  # fmt: skip
            else:
                line += f"; filter {e.get('failure')}"
            print(line)


# --- stage 4 on the filter (D-148, D-152) -------------------------------------------------


def size_names(size: str) -> tuple[str, ...]:
    """The twins of a size: 20 drawn from the standard-task twins, the 58 standard-task twins,
    all 133, or n30 and n40, the 20 with the next 10 or 20 of a seeded order of the other
    standard-task twins, so that 20, 30, 40 and 58 nest (#147)."""
    if size == "small":
        return tuple(small_names())
    if size.startswith("n"):
        base = small_names()
        rest = sorted({t.session for t in standard()} - set(base))
        order = np.random.default_rng(ss.seed_of("sizes", "nested")).permutation(rest)
        return tuple(sorted([*base, *order[: int(size[1:]) - len(base)].tolist()]))
    return tuple(t.session for t in (standard() if size == "standard" else all_twins()))


def _stage4f_job(job: tuple[str, str, str, str]) -> dict[str, Any]:
    """D-148's three shape classes fitted through the filter on one setting, landscape, variant
    and size, scored on the score half, with D-152's verdict and the store's slope turns."""
    setting, name, variant, size = job
    names = size_names(size)
    usable = {b["twin"] for b in load(setting, name) if not isinstance(b[variant], str)}
    data = [_filter_data_job((t, name, setting, variant)) for t in names if t in usable]
    data = [d for d in data if not isinstance(d["fit"], str) and not isinstance(d["score"], str)]
    fit_set = [d["fit"] for d in data]
    start = cheap_fits(setting, name, names)[0][(variant, 0.0)]
    binned = shared.fit(sessions(load(setting, name), variant, names), 0.0)
    lo, hi = start["store"].lo, start["store"].hi
    started = time.perf_counter()
    rivals, _ = filtered.fit_rivals(fit_set, start)
    models, info = filtered.fit_shapes(fit_set, COEFFICIENTS, lo=lo, hi=hi,
                                       line_k=rivals["single_well"].k)  # fmt: skip
    scored = [filtered.score(models, d["score"]) for d in data]
    edf = info["edf"]
    seed = ss.seed_of("stage 4", setting, name, variant, size)
    penalty = {r: float(edf["store"] - edf[r]) for r in ("single_well", "cue_driven")}
    margins = filtered.margins(scored, penalty, seed)
    return {"setting": setting, "landscape": name, "kind": variant, "size": size,
            "twins": len(data), "trials": int(sum(x["trials"] for x in scored)),
            "pairs": int(sum(x["pairs"] for x in scored)), "range": [lo, hi], "fit": info,
            "raw_margins": filtered.margins(scored, {r: 0.0 for r in penalty}, seed),
            "margins": margins,
            "bins": {"centres": binned.centres.tolist(), "pairs": binned.pairs.tolist()},
            "store": filtered.store_passes(margins, info["fixed_points"]["store"],
                                           (binned.centres, binned.pairs)),
            "seconds": time.perf_counter() - started}  # fmt: skip


def stage_stage4f(args: argparse.Namespace, commit: str) -> None:
    """Stage 4 under D-148 and D-152: every landscape under A and B at 20, 58 and 133 twins, the
    largest first. B takes no push, so it runs once, in the Li setting, and serves both."""
    jobs = [(s, n, v, size) for s in SETTINGS for n in active() for v in VARIANTS
            for size in ("all", "standard", "small") if not (v == "B" and s != "Li")]  # fmt: skip
    results = _pool(_stage4f_job, jobs, args.jobs)
    write("stage4f", {"coefficients": COEFFICIENTS, "results": results}, commit)
    for r in results:
        v = r["store"]
        fp = r["fit"]["fixed_points"]["store"]
        print(f"{r['setting']} {r['landscape']} {r['kind']} {r['size']} ({r['twins']} twins, "
              f"{r['trials']} trials): {_margin_line(r)}; store {len(fp['both stable'])} stable, "
              f"{len(fp['both unstable'])} unstable, turns {r['fit']['store_slope_turns']}; "
              f"passes {v['passes']}")  # fmt: skip


# --- the size curve (D-154) ---------------------------------------------------------------

CURVE_SIZES = ("n30", "n40")  # 20 and 58 come from Stage 4, run the same way
CURVE_FITS = (("two_wells", "A"), ("single_well", "A"), ("single_well", "B"), ("cue_driven", "A"))


def stage_sizecurve(args: argparse.Namespace, commit: str) -> None:
    """The size curve of D-154 on the realistic toy: two_wells under A and the controls at 30 and
    40 twins, nested on Stage 4's 20 and within its 58. B takes no push, so it runs in the Li
    setting and serves both."""
    jobs = [(s, n, v, size) for size in CURVE_SIZES for s in SETTINGS for n, v in CURVE_FITS
            if not (v == "B" and s != "Li")]  # fmt: skip
    results = _pool(_stage4f_job, jobs, args.jobs)
    write("sizecurve", {"sizes": {z: list(size_names(z)) for z in CURVE_SIZES},
                        "results": results}, commit)  # fmt: skip
    for r in results:
        v = r["store"]
        print(f"{r['setting']} {r['landscape']} {r['kind']} {r['size']} ({r['twins']} twins): "
              f"{_margin_line(r)}; passes {v['passes']}")  # fmt: skip


# --- the rule read again (D-153, D-155) ---------------------------------------------------


def _record(stem: str) -> dict[str, Any]:
    with gzip.open(OUT / f"{stem}.json.gz", "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _sides(points: dict[str, list[float]], centres: Any, pairs: Any) -> list[dict[str, Any]]:
    """Each stable point with the populated bins and pairs below and above it in the range."""
    c, n = np.asarray(centres), np.asarray(pairs)
    kept = n >= shared.SETTINGS.min_pairs
    return [{"stable": s, "bins_below": int(np.sum(kept & (c < s))),
             "bins_above": int(np.sum(kept & (c > s))),
             "pairs_below": int(n[kept & (c < s)].sum()),
             "pairs_above": int(n[kept & (c > s)].sum())}
            for s in points["both stable"]]  # fmt: skip


def stage_rules(args: argparse.Namespace, commit: str) -> None:
    """Every earlier verdict read again with no new fit of the filter: the first and monotone
    toys' pass conditions under D-153, and the realistic toy's Stage 4 under D-153 and D-155,
    each case's binned data rebuilt from the cache as the size curve's jobs record it."""
    if toy() != "realistic":
        raise SystemExit("rules reads the realistic toy's cache, run it with --toy realistic")
    earlier = []
    for stem in ("toy_v2_passrule", "toy_v2_monotone_passrule"):
        for r in _record(stem)["results"]:
            now = filtered.store_passes(r["margins"], r["fixed_points"])
            earlier.append({"record": stem, "setting": r["setting"], "landscape": r["landscape"],
                            "kind": r["kind"], "before": r["store"]["passes"],
                            "after": now["passes"], "store": now})  # fmt: skip
    stage4 = []
    for r in _record("toy_v2_realistic_stage4f")["results"]:
        binned = shared.fit(sessions(load(r["setting"], r["landscape"]), r["kind"],
                                     size_names(r["size"])), 0.0)  # fmt: skip
        points = r["fit"]["fixed_points"]["store"]
        now = filtered.store_passes(r["margins"], points, (binned.centres, binned.pairs))
        best = filtered.store_passes(r["margins"], points)
        stage4.append({"setting": r["setting"], "landscape": r["landscape"], "kind": r["kind"],
                       "size": r["size"], "before": r["store"]["passes"],
                       "every_rival": best["passes"], "after": now["passes"], "store": now,
                       "sides": _sides(points, binned.centres, binned.pairs),
                       "bins": {"centres": binned.centres.tolist(),
                                "pairs": binned.pairs.tolist()}})  # fmt: skip
    write("rules", {"earlier": earlier, "stage4": stage4}, commit)
    changed = [e for e in earlier if e["before"] != e["after"]]
    print(f"first and monotone toys: {len(changed)} of {len(earlier)} verdicts change under D-153")
    for r in stage4:
        if r["before"] != r["every_rival"]:
            print(f"D-153 changes {r['setting']} {r['landscape']} {r['kind']} {r['size']}")
    for r in stage4:
        if r["size"] == "standard" and r["landscape"] in ("slope_barrier", "two_wells",
                                                          "single_well"):  # fmt: skip
            sides = ", ".join(f"{x['stable']:.2f}: {x['bins_below']} bins below, "
                              f"{x['bins_above']} above" for x in r["sides"])  # fmt: skip
            print(f"{r['setting']} {r['landscape']} {r['kind']} 58: before {r['before']}, "
                  f"after {r['after']} ({sides})")  # fmt: skip
    print("D-155 changes:", [(r["setting"], r["landscape"], r["kind"], r["size"])
                             for r in stage4 if r["every_rival"] != r["after"]])  # fmt: skip


# --- stage 4 ------------------------------------------------------------------------------


def _ridge_job(job: tuple[str, str]) -> list[dict[str, Any]]:
    """v1's per-session fit on each standard-task twin's decode under A, for the record: whether
    the store has a ridge inside its range, and k over k_blur."""
    setting, name = job
    keep = {t.session for t in standard()}
    out = []
    for b in load(setting, name):
        p = b["A"]
        if isinstance(p, str) or b["twin"] not in keep:
            continue
        recovery_rows = {int(r): p.off for r in p.fit_rows}
        z = p.z.astype(float)
        dyn = projection.fit_on_positions(
            z, p.side, settings=shared.SETTINGS, train=np.zeros(0, np.int64),
            drift_trials=p.drift_trials, window=p.window, starts=p.starts, go=p.go,
            recovery=recovery_rows, noise_estimator="multi_lag",
        )  # fmt: skip
        if not dyn.ok:
            out.append({"twin": b["twin"], "failure": dyn.failure})
            continue
        now, _ = blur.pairs(z, dyn, side=p.side, window=p.window, starts=p.starts, go=p.go,
                            recovery=recovery_rows, bin_s=shared.SETTINGS.bin_s)  # fmt: skip
        k_blur = blur.blur_slope(float(dyn.noise_lags["intercept"]) / 2, now, shared.SETTINGS.bin_s)
        out.append({"twin": b["twin"], "ridge_inside": bool(dyn.ridges),
                    "ratio": float(dyn.single_k) / k_blur})  # fmt: skip
    return out


def _entry_job(job: tuple[str, str, str, float, str]) -> dict[str, Any]:
    setting, name, kind, w, size = job
    names = None if size == "all" else tuple(t.session for t in standard())
    paths = sessions(load(setting, name), kind, names)
    curve = shared.entry_curve(paths, w, ss.seed_of("entry", setting, name, kind, size, w))
    return {"setting": setting, "landscape": name, "kind": kind, "w": w, "size": size,
            "curve": curve, "entry": shared.entry_value(curve)}  # fmt: skip


def stage_stage4(args: argparse.Namespace, commit: str) -> None:
    w = args.w
    sizes = {"small": tuple(small_names()), "standard": tuple(t.session for t in standard()),
             "all": None}  # fmt: skip
    kinds = [f"{v}{t}" for v in VARIANTS for t in ("", " true")]
    jobs = [(s, name, k, w, size, names) for s in SETTINGS for name in active()
            for k in kinds for size, names in sizes.items()]  # fmt: skip
    results = _pool(_fit_job, jobs, args.jobs)
    entry_jobs = [(s, "two_wells", v, w, size) for s in SETTINGS for v in VARIANTS
                  for size in ("standard", "all")]  # fmt: skip
    entries = _pool(_entry_job, entry_jobs, args.jobs)
    ridges = dict(zip([f"{s} {n}" for s in SETTINGS for n in ("two_wells", "single_well")],
                      _pool(_ridge_job, [(s, n) for s in SETTINGS
                                         for n in ("two_wells", "single_well")], args.jobs),
                      strict=True))  # fmt: skip
    write("stage4", {"w": w, "sizes": {k: v for k, v in sizes.items() if v}, "results": results,
                     "entry": entries, "ridges": ridges}, commit)  # fmt: skip
    for r in results:
        print(f"{r['setting']} {r['landscape']} {r['kind']} {r['size']} ({r['sessions']}): "
              f"{_margin_line(r)}")  # fmt: skip
    for e in entries:
        print(f"entry {e['setting']} {e['kind']} {e['size']}: {e['entry']}")


STAGES = {
    "push": stage_push,
    "depth": stage_depth,
    "realism": stage_realism,
    "flat": stage_flat,
    "calibrate": stage_calibrate,
    "stage2": stage_stage2,
    "build": stage_build,
    "stage3": stage_stage3,
    "check3": stage_check3,
    "filter": stage_filter,
    "filter_time": stage_filter_time,
    "filter_full": stage_filter_full,
    "warp": stage_warp,
    "shapes": stage_shapes,
    "routeb": stage_routeb,
    "passrule": stage_passrule,
    "stage4f": stage_stage4f,
    "sizecurve": stage_sizecurve,
    "rules": stage_rules,
    "stage4": stage_stage4,
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--w", type=float, default=None)
    ap.add_argument("--toy", choices=("first", "monotone", "realistic"), default="first")
    ap.add_argument("--route-b", type=Path, default=ROUTE_B_ROOT)
    args = ap.parse_args(argv)
    os.environ["TOY_V2"] = args.toy
    if args.stage == "stage4" and args.w is None:
        ap.error("stage4 needs --w, the weight stage3 chose")
    commit = git_commit(REPO_ROOT)
    started = time.perf_counter()
    STAGES[args.stage](args, commit)
    print(f"{args.stage} took {time.perf_counter() - started:.0f} s at {commit[:7]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
