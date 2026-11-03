"""D-259: the engine's registered prediction on 000363's late-light set, steps 6 and 7 and the
prediction (`docs/bio/2026-11-03_d259_map_late_prediction_spec.md`). No outcome of a silenced
trial and no outcome of the score half is read, and nothing is scored.

The engine is the load list's, the late set a dataset of its own (``map2024_late``): Chen's store
and its stable-point starts, each session's read sigma times the behavioural factor, Chen's lapses
borrowed, the comparator instant at the go cue, and the direct channel a pull toward the middle at
each site's g from step 4 (`reports/bio/engine/map_late_d259.md`). Each session's wrong-lick share
is run on a grid of g at its own sigma, with the lapses taken in expectation, and read at any g by
interpolation, so that a resample's g is read again from its sessions' tables without a new run.
A pool's share is each session's share weighted by its trials in the cell. Stages, in the spec's
order:

- gate, step 6 and the control: the engine's undisturbed wrong-lick share on the model-based set
  against the fit half's observed undisturbed share, the gate holding when the observed share lies
  inside the engine's 95% interval over 1,000 resamples of sessions. Then SC043: its own pull, one
  g over all its light trials, predicts its light trials' wrong-lick share, which must hold its fit
  half's observed undisturbed share inside its interval, or the push model reads light.
- width, step 7: twins of the model-based sessions at their size, trial counts and read sigmas, on
  the registered form's truth, Chen's store under the pull toward the middle at each site's g from
  step 4 with the ball's sigma the engine's, the recorded cells on the silenced side or sides held
  at 10% of their rate under the light, decoded as the nuisance table decodes. On the twins the
  whole read runs as on the data: each site's g by the grid filter on the fit half's bins under the
  light, the secondary's reset point and rate as D-260 reads them, and the engine at each twin's
  read sigma. W is twice the gap between the registered engine's share and the reset-point form's,
  W' twice its gap to the no-push engine, per site and instructed side, on the score half's cells.
  The first run put the ball at the engine's behavioural sigma, and its record is kept. D-262
  corrects it before the score to the twins' convention since D-205, the ball at the session's read
  sigma (``--ball read``), with a stated limit: the twins' silenced cells are held at 10% of their
  rate under the light, so their decode collapses toward the middle where the mice's does not, and
  W carries the twins' collapse.
- predict: only when the gate and the control hold and the widths are recorded. Each site and
  instructed side's share on the score half's late-light silenced trials, its 95% interval over
  1,000 resamples of sessions with each site's g read again on each, the site's pool beside, the
  secondary, the reset-point form at step 4's read, and the no-push engine beside.

Each stage writes reports/bio/d259/runs/{stage}.json.gz, and every stage rewrites
reports/bio/d259/prediction.md from the records there.

    caffeinate -i uv run python scripts/bio/d259_prediction.py gate
    caffeinate -i uv run python scripts/bio/d259_prediction.py width [--ball read]
    caffeinate -i uv run python scripts/bio/d259_prediction.py predict
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crosslab_prediction_v2_exploratory as cl
import intermediate_conditions as ic
import map_late_d259 as ml
import pull_g_d261 as pg
import reset_points_d258 as rp
import reset_points_share_d258 as rs

from intention.bio.data import lock, map2024
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import Direct, Parameters, TrialSpec, run_trial
from intention.bio.engine.params import Param
from intention.bio.fit import chen_scoring as cs
from intention.bio.fit import crosslab, reading
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin
from intention.bio.toy.v3 import map as mp

Array = npt.NDArray[np.float64]
OUT = REPO_ROOT / "reports" / "bio" / "d259"
LATE = "map2024_late"
SITES = ("left", "right", "both")
SIDES = ("right", "left")
G_ENGINE = np.concatenate([[0.0], np.geomspace(0.05, 200.0, 40)])
RUNS = 4000
RESAMPLES = 1000
MODEL, SHAM = "model-based set", "SC043"


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def write(stage: str, payload: dict[str, Any], commit: str) -> None:
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / f"{stage}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"commit": commit, **payload}, fh, default=float)


def read(stage: str) -> dict[str, Any] | None:
    path = OUT / "runs" / f"{stage}.json.gz"
    return _gz(path) if path.exists() else None


def late() -> dict[str, Any]:
    out: dict[str, Any] = _gz(ml.RUN)
    return out


# --- the engine on a grid of g ----------------------------------------------------------------


def _params(row: dict[str, Any] | None = None) -> Parameters:
    """The load list without its lapse rows, so the runs give the plan's side, and with the late
    set's direct row for both sides set to ``row``."""
    p = Parameters.load()
    rows = {k: v for k, v in p.rows.items() if not k.startswith("lapse.")}
    if row is not None:
        key = f"direct.{LATE}.both.5.5"
        rows[key] = Param(key, row, "B", "D-259, the engine on a grid")
    return Parameters(rows, p.source)


def lapse() -> dict[str, float]:
    out: dict[str, float] = Parameters.load().get(f"lapse.{LATE}")
    return out


def with_lapse(plan_wrong: Array, side: str, rate: dict[str, float]) -> Array:
    """The wrong-lick share from the plan's wrong share, the lapses in expectation (D-253): a plan
    on the right licks left at the rate of left licks far to the right, and one on the left licks
    right at the rate of right licks far to the left."""
    if side == "right":
        return (1 - plan_wrong) * rate["left_far_right"] + plan_wrong * (1 - rate["right_far_left"])
    return (1 - plan_wrong) * rate["right_far_left"] + plan_wrong * (1 - rate["left_far_right"])


def plan_run(sigma: float, side: str, row: dict[str, Any] | None, seed: int) -> tuple[float, float]:
    """The plan's wrong share and its mean position at the read."""
    direct = None if row is None else Direct("both", 5.5)
    spec = TrialSpec(LATE, side, direct=direct, noise=float(sigma))
    out = run_trial(spec, RUNS, seed=seed, params=_params(row), keep_paths=True)
    assert out.paths is not None
    return out.flip_share, float(out.paths[:, -1].mean())


def curve(sigma: float, seed: int) -> dict[str, dict[str, list[float]]]:
    """The plan's wrong share and mean position at the read at each g of ``G_ENGINE``, per
    instructed side, with common noise across the grid."""
    out: dict[str, dict[str, list[float]]] = {"wrong": {}, "end": {}}
    for side in SIDES:
        runs = [plan_run(sigma, side, {"form": "pull to zero", "g": float(g)}, seed)
                for g in G_ENGINE]  # fmt: skip
        out["wrong"][side] = [w for w, _ in runs]
        out["end"][side] = [e for _, e in runs]
    return out


def at(curve_side: list[float], g: float) -> float:
    """A side's plan wrong share at ``g``, carried between the grid's points in asinh(g / 0.05)."""
    x = np.arcsinh(G_ENGINE / 0.05)
    return float(np.interp(np.arcsinh(g / 0.05), x, np.asarray(curve_side)))


# --- the sessions' counts ---------------------------------------------------------------------


def _late_rows(s: Any, sid: str, half: str, light: dict[str, float]) -> npt.NDArray[np.int64]:
    """The silenced trials of ``half`` at the light's median timing, as step 4 keeps them."""
    t = s.trials
    halves = lock.listed(map2024.DATASET, sid)
    which = np.array([halves[int(i)] for i in t["trial_id"]])
    cut = t["t_go"] - ic.MAP_SPAN_S
    on_cut = reading.MAP_SAMPLE_S + light["onset"]
    ok = t["perturbed"].astype(bool) & (which == half) & np.isfinite(t["t_go"])
    ok &= np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S
    ok &= t["units_recording"] >= reading.MIN_UNITS
    ok &= np.abs(t["perturbation_onset_s"] - cut - on_cut) <= ml.TIMING_TOL_S
    ok &= np.abs(t["perturbation_offset_s"] - cut - on_cut - light["full"]) <= ml.TIMING_TOL_S
    return np.flatnonzero(ok).astype(np.int64)


def session_job(job: dict[str, Any]) -> dict[str, Any]:
    """One session's counts and engine curves: its fit half's undisturbed wrong and total per
    side, its score half's silenced trials per site and side, and the plan's wrong share on the
    grid of g at its read sigma times the behavioural factor. No silenced or score-half outcome
    is read: the undisturbed rows are ``reading.map_rows``', which holds the fit half alone."""
    sid = job["session"]
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.map_rows(s)
    side_u, outcome = t["lick_side_instructed"][rows_u], t["outcome"][rows_u]
    undisturbed = {sd: [int(((side_u == sd) & (outcome == "incorrect")).sum()),
                        int((side_u == sd).sum())] for sd in SIDES}  # fmt: skip
    cells: dict[str, dict[str, dict[str, int]]] = {}
    for half in ("score", "fit"):
        rows = _late_rows(s, sid, half, job["light"])
        site = t["perturbation_site"][rows]
        side = t["lick_side_instructed"][rows]
        cells[half] = {x: {sd: int(((site == f"alm_{x}") & (side == sd)).sum()) for sd in SIDES}
                       for x in SITES}  # fmt: skip
    seed = reading.seed_of(sid, "d259", "engine") % 2**32
    sigma = job["sigma"] * job["factor"]
    out = {"session": sid, "subject": s.sidecar.subject_id, "group": ml.group_of(
        s.sidecar.subject_id), "sigma": job["sigma"], "undisturbed": undisturbed,
           "cells": cells, "curve": curve(sigma, seed), "secondary": {}}  # fmt: skip
    for x, sec in job["secondary"].items():
        row = {"form": "pull to reset", "g": sec["g"], "reset": sec["reset"]}
        out["secondary"][x] = {sd: plan_run(sigma, sd, row, seed)[0] for sd in SIDES}
    return out


# --- pooling ----------------------------------------------------------------------------------


def g_of(parts: dict[str, list[float]], sids: list[str]) -> float:
    """The pooled g over the sessions ``sids``, a session counted once for each draw of it."""
    table = np.array([parts[s] for s in sids if s in parts])
    return crosslab.best_g(table, pg.G_GRID) if table.size else float("nan")


def cell_share(sessions: list[dict[str, Any]], site: str, side: str, g: float,
               rate: dict[str, float], *, half: str = "score") -> tuple[float, int]:  # fmt: skip
    """The pool's wrong-lick share on one site and side's trials at ``g``, each session weighted
    by its trials there, and the trials."""
    num, n = 0.0, 0
    for x in sessions:
        k = x["cells"][half][site][side]
        if k:
            num += k * float(with_lapse(np.array(at(x["curve"]["wrong"][side], g)), side, rate))
            n += k
    return (num / n if n else float("nan")), n


def cell_end(sessions: list[dict[str, Any]], site: str, side: str, g: float) -> float:
    """The pool's mean plan position at the read on one site and side's trials at ``g``."""
    num, n = 0.0, 0
    for x in sessions:
        k = x["cells"]["score"][site][side]
        num += k * at(x["curve"]["end"][side], g)
        n += k
    return num / n if n else float("nan")


def undisturbed_share(sessions: list[dict[str, Any]], rate: dict[str, float]) -> dict[str, Any]:
    """The engine's and the mice's undisturbed wrong-lick share over the fit half's trials."""
    eng, obs, n = 0.0, 0, 0
    for x in sessions:
        for sd in SIDES:
            wrong, total = x["undisturbed"][sd]
            eng += total * float(with_lapse(np.array(at(x["curve"]["wrong"][sd], 0.0)), sd, rate))
            obs += wrong
            n += total
    return {"engine": eng / n, "observed": obs / n, "trials": n}


def _iv(values: list[float] | Array) -> list[float]:
    out: list[float] = np.percentile(np.asarray(values, dtype=float), [2.5, 97.5]).tolist()
    return out


# --- stage: gate ------------------------------------------------------------------------------


def stage_gate(args: argparse.Namespace, commit: str) -> dict[str, Any]:
    rec = late()
    factor = float(Parameters.load().get("noise.factor"))
    groups = rec["groups"]
    sigma: dict[str, float] = {}
    secondary: dict[str, dict[str, dict[str, float]]] = {}
    for group in (MODEL, SHAM):
        for c, x in groups.get(group, {}).items():
            if c.startswith("_"):
                continue
            sigma.update(x["sigma"])
            if group == MODEL and x["secondary"] is not None:
                site = c.split(",")[0].removeprefix("alm_")
                secondary[site] = {"g": x["secondary"]["g"], "reset": x["secondary"]["reset"]}
    jobs = [{"session": sid, "sigma": sg, "factor": factor, "light": rec["light"],
             "secondary": secondary} for sid, sg in sorted(sigma.items())]  # fmt: skip
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        sessions = list(pool.map(session_job, jobs))
    rate = lapse()
    model = [x for x in sessions if x["group"] == MODEL]
    sham = [x for x in sessions if x["group"] == SHAM]
    rng = np.random.default_rng(reading.seed_of(map2024.DATASET, "d259", "gate"))
    point = undisturbed_share(model, rate)
    draws = rng.integers(0, len(model), size=(RESAMPLES, len(model)))
    boot = [undisturbed_share([model[i] for i in d], rate)["engine"] for d in draws]
    gate = point | {"interval": _iv(boot)}
    gate["holds"] = bool(gate["interval"][0] <= point["observed"] <= gate["interval"][1])
    control: dict[str, Any] = {"sessions": len(sham)}
    if sham:
        tables: dict[str, list[float]] = {}
        for c, x in groups[SHAM].items():
            if c.startswith("_"):
                continue
            for sid, tb in x["per_session"].items():
                tables[sid] = (np.array(tables.get(sid, np.zeros(len(tb)))) + tb).tolist()
        sids = [x["session"] for x in sham]

        def sham_share(sel: list[dict[str, Any]], g: float) -> float:
            num, n = 0.0, 0
            for x in sel:
                for site in SITES:
                    for sd in SIDES:
                        k = x["cells"]["score"][site][sd]
                        num += k * float(
                            with_lapse(np.array(at(x["curve"]["wrong"][sd], g)), sd, rate)
                        )
                        n += k
            return num / n if n else float("nan")

        g = g_of(tables, sids)
        d2 = rng.integers(0, len(sham), size=(RESAMPLES, len(sham)))
        bg = [g_of(tables, [sids[i] for i in d]) for d in d2]
        bs = [sham_share([sham[i] for i in d], gb) for d, gb in zip(d2, bg, strict=True)]
        obs = undisturbed_share(sham, rate)
        control |= {"g": g, "g_interval": _iv(bg), "predicted": sham_share(sham, g),
                    "interval": _iv(bs), "observed": obs["observed"], "trials": obs["trials"],
                    "light_trials": sum(x["cells"]["score"][s][sd] for x in sham for s in SITES
                                        for sd in SIDES)}  # fmt: skip
        control["holds"] = bool(control["interval"][0] <= obs["observed"] <= control["interval"][1])
        control["spans_zero"] = bool(control["g_interval"][0] <= 0.0)
    return {"factor": factor, "lapse": rate, "light": rec["light"], "late_commit": rec["commit"],
            "secondary_read": secondary, "sessions": sessions, "gate": gate,
            "control": control}  # fmt: skip


# --- stage: width, the twins ------------------------------------------------------------------


def timing(light: dict[str, float]) -> ss.Timing:
    return ss.Timing(reading.MAP_SAMPLE_S, reading.MAP_DELAY_S, light["onset"], light["full"], 0.0)


@dataclass
class TwinRun:
    side: npt.NDArray[np.int8]
    site: npt.NDArray[np.int8]
    lick: npt.NDArray[np.int8]
    dec: ss.Decoded
    halves: dict[str, npt.NDArray[np.int64]]


def build_late(twin: Twin, tm: ss.Timing, push: ss.Push, lam: float) -> TwinRun | str:
    """``mp.build`` on the late light: the twin's session on Chen's store under ``push``."""
    cfg = mp.config()
    land = mp.landscape("two_wells", cfg)
    sd = mp.seeds(twin)
    side, site = ss.layout(twin, sd["layout"])
    z = fk.ball(land, tm, side, site, twin.sigma, push=push, seed=sd["ball"], config=cfg)
    lick = fk.sides(land, z[:, -1])
    cells = ss.knob(ss.draw(cfg, twin.units, sd["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    base = ss.counts(cells, z, left, site, tm.light())
    dec = ss.decode(base, side, lick == side, site > 0, go=tm.go, split_seed=sd["training"],
                    emissions=True)  # fmt: skip
    if isinstance(dec, str):
        return dec
    return TwinRun(side, site, lick, dec, ss.halves(side, site, sd["halves"]))


def twin_tables(run: TwinRun, rows: npt.NDArray[np.int64], sigma: float,
                tm: ss.Timing) -> Array:  # fmt: skip
    """``pull_g_d261.tables`` on a twin's emissions."""
    dec = run.dec
    assert dec.grid is not None and dec.loglik is not None
    fit = cl._load(cl.FIT)
    store = cs.models_from(fit["pooled"])["store"]
    left, _, right = crosslab.ridge(fit)
    light = tm.light()
    before = int(np.flatnonzero(dec.starts + pg.BIN_S <= light.onset_s + pg.TOL)[-1])
    last = int(np.flatnonzero(dec.starts < light.off_s - pg.TOL)[-1])
    grid, ordered = fp.ascending(dec.grid, dec.loglik[rows])
    loglik = np.asarray(ordered, dtype=float)
    drift = store.drift(grid, 0)
    side = run.side[rows]
    stable = np.zeros((side.size, grid.size))
    at_ = np.abs(grid[None, :] - np.where(side == 1, right, left)[:, None]).argmin(axis=1)
    stable[np.arange(side.size), at_] = 1.0
    bins = loglik[:, before + 1 : last + 1]
    centres = dec.starts[before : last + 1] + pg.BIN_S / 2
    levels = np.array([light.profile(np.linspace(a, b, 201)).mean() for a, b in pairwise(centres)])
    out = np.empty((side.size, pg.G_GRID.size))
    for j, g in enumerate(pg.G_GRID):
        steps = crosslab.push_steps(grid, drift, sigma, float(g), levels)
        out[:, j] = crosslab.light_loglik(stable, bins, steps)
    return out


def twin_secondary(run: TwinRun, rows: npt.NDArray[np.int64], tm: ss.Timing) -> dict[str, Any]:
    """D-260's sums on a twin's decoded positions: per side, the bin before the light, the first
    200 ms's bins and the last 300 ms at full power, and the drift trials' means there."""
    dec, light = run.dec, tm.light()
    starts, z = dec.starts, dec.z
    end = light.full_end_s
    last = np.flatnonzero((starts >= end - rp.LAST_S - 1e-9) & (starts + pg.BIN_S <= end + 1e-9))
    pre = np.flatnonzero(starts + pg.BIN_S <= light.onset_s + pg.BIN_S / 2)[-1]
    slots = [int(np.flatnonzero(np.abs(starts - (light.onset_s + k * pg.BIN_S)) < pg.BIN_S / 2)[0])
             for k in range(rp.SLOTS)]  # fmt: skip
    drift = dec.drift_trials
    ref = {sd: float(z[np.ix_(drift[run.side[drift] == sd], last)].mean()) for sd in (1, -1)}
    out: dict[str, Any] = {"right ref": ref[1], "left ref": ref[-1]}
    for sd, label in ((1, "right"), (-1, "left")):
        mine = rows[run.side[rows] == sd]
        out[label] = {
            "pre": [float(z[mine, pre].sum()), int(mine.size)],
            "slots": [[float(z[mine, c].sum()), int(mine.size)] for c in slots],
            "last": [float(z[np.ix_(mine, last)].mean(axis=1).sum()), int(mine.size)],
        }
    return out  # fmt: skip


def twin_job(job: dict[str, Any]) -> dict[str, Any]:
    """One twin: its knob, its session under the registered truth, the read on its fit half, its
    score half's cells and true wrong licks, and the engine's curves at its read sigma."""
    twin, tm = Twin(**job["twin"]), timing(job["light"])
    cfg = mp.config()
    knob = mp.knob_for(twin, mp.landscape("two_wells", cfg), cfg)
    if knob["lam"] is None:
        return {"session": twin.session, "failure": "knob"}
    push = ss.Push(collapse={x: float(job["g"][x]) for x in SITES},
                   force={x: 0.0 for x in SITES})  # fmt: skip
    run = build_late(twin, tm, push, float(knob["lam"]))
    if isinstance(run, str):
        return {"session": twin.session, "failure": run}
    got = ss.reading(run.dec)
    sigma = got.get("sigma")
    if sigma is None or not np.isfinite(sigma):
        return {"session": twin.session, "failure": "no sigma"}
    fit, score_rows = run.halves["fit"], run.halves["score"]
    tables: dict[str, Any] = {}
    second: dict[str, Any] = {}
    cells: dict[str, dict[str, int]] = {}
    true: dict[str, dict[str, int]] = {}
    for x in SITES:
        code = ss.SITE_CODES[x]
        rows = fit[run.site[fit] == code]
        tables[x] = twin_tables(run, rows, float(sigma), tm).sum(axis=0).tolist()
        second[x] = twin_secondary(run, rows, tm)
        srows = score_rows[run.site[score_rows] == code]
        cells[x], true[x] = {}, {}
        for sd, v in (("right", 1), ("left", -1)):
            mine = srows[run.side[srows] == v]
            cells[x][sd] = int(mine.size)
            true[x][sd] = int((run.lick[mine] != v).sum())
    seed = reading.seed_of(twin.session, "d259", "twin engine") % 2**32
    eff = float(sigma) * job["factor"]
    return {"session": twin.session, "failure": "", "lam": knob["lam"], "R": knob["R"],
            "sigma_read": float(sigma), "tables": tables, "second": second,
            "cells": {"score": cells}, "true": true, "curve": curve(eff, seed),
            "eff": eff, "seed": seed}  # fmt: skip


def twin_reset_job(job: dict[str, Any]) -> dict[str, Any]:
    out = {}
    for x, sec in job["secondary"].items():
        row = {"form": "pull to reset", "g": sec["g"], "reset": sec["reset"]}
        out[x] = {sd: plan_run(job["eff"], sd, row, job["seed"])[0] for sd in SIDES}
    return {"session": job["session"], "secondary": out}


def _twin_rows(rec: dict[str, Any], gate: dict[str, Any], ball: float) -> list[dict[str, Any]]:
    """The twins of the model-based sessions, the ball's sigma the read sigma times ``ball``."""
    nuis = {r["session"]: r for r in _gz(ml.NUISANCE)["sessions"]}
    out = []
    for x in gate["sessions"]:
        if x["group"] != MODEL:
            continue
        r = nuis[x["session"]]
        fit, sc = x["cells"]["fit"], x["cells"]["score"]
        silenced = {s: sum(fit[s].values()) + sum(sc[s].values()) for s in SITES}
        out.append({
            "session": x["session"], "task": "000363, late light",
            "units": round(float(r["units_recording"])), "left_share": float(r["left_share"]),
            "undisturbed": int(r["trials"]), "silenced": silenced, "R": float(r["R"]),
            "sigma": float(r["sigma"]) * ball, "onset_s": rec["light"]["onset"],
            "full_s": rec["light"]["full"], "ramp_s": 0.0, "training": int(r["training"]),
            "k_net": float(r["k_net"]), "sample_s": reading.MAP_SAMPLE_S,
            "delay_s": reading.MAP_DELAY_S,
        })  # fmt: skip
    return out


def pooled_g(model: dict[str, Any]) -> dict[str, float]:
    return {c.split(",")[0].removeprefix("alm_"): x["g"] for c, x in model.items()
            if not c.startswith("_")}  # fmt: skip


def stage_width(args: argparse.Namespace, commit: str) -> dict[str, Any] | str:
    gate = read("gate")
    if gate is None:
        return "the gate comes first"
    rec = late()
    g_true = pooled_g(rec["groups"][MODEL])
    ball = 1.0 if args.ball == "read" else float(gate["factor"])
    rows = _twin_rows(rec, gate, ball)
    jobs = [{"twin": r, "light": rec["light"], "g": g_true, "factor": gate["factor"]}
            for r in rows]  # fmt: skip
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        first = list(pool.map(twin_job, jobs))
    ok = [t for t in first if not t["failure"]]
    rate = gate["lapse"]
    read_g = {x: g_of({t["session"]: t["tables"][x] for t in ok}, [t["session"] for t in ok])
              for x in SITES}  # fmt: skip
    secondary: dict[str, dict[str, float]] = {}
    for x in SITES:
        parts = [
            {x: {"right ref": t["second"][x]["right ref"], "left ref": t["second"][x]["left ref"],
                 "right": t["second"][x]["right"]["last"], "left": t["second"][x]["left"]["last"]}}
            for t in ok
        ]  # fmt: skip
        sh = rs.share(parts, x)
        rate_x = rp.pool(
            [{f"{x}|{k}": t["second"][x][k] for k in ("right", "left")} for t in ok], x
        )
        if sh is not None and rate_x is not None:
            secondary[x] = {"reset": ml.LEFT_WELL + (ml.RIGHT_WELL - ml.LEFT_WELL) * sh["both"],
                            "g": rate_x["g"]}  # fmt: skip
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        second = list(pool.map(twin_reset_job, [
            {"session": t["session"], "eff": t["eff"], "seed": t["seed"], "secondary": secondary}
            for t in ok]))  # fmt: skip
    by = {s["session"]: s["secondary"] for s in second}
    cells: dict[str, Any] = {}
    for x in SITES:
        for sd in SIDES:
            reg, n = cell_share(ok, x, sd, read_g[x], rate)
            nopush, _ = cell_share(ok, x, sd, 0.0, rate)
            num = (
                sum(
                    t["cells"]["score"][x][sd]
                    * float(with_lapse(np.array(by[t["session"]][x][sd]), sd, rate))
                    for t in ok
                )
                if x in secondary
                else 0
            )
            reset = num / n if n and x in secondary else float("nan")
            wrong = sum(t["true"][x][sd] for t in ok)
            true_share = float(with_lapse(np.array(wrong / n), sd, rate)) if n else float("nan")
            draws = np.random.default_rng(
                reading.seed_of(map2024.DATASET, "d259 twins", f"{x} {sd}")
            ).integers(0, len(ok), size=(RESAMPLES, len(ok)))
            boot = []
            for d in draws:
                sel = [ok[i] for i in d]
                gb = g_of({t["session"]: t["tables"][x] for t in ok}, [t["session"] for t in sel])
                boot.append(cell_share(sel, x, sd, gb, rate)[0])
            iv = _iv(boot)
            cells[f"{x}|{sd}"] = {
                "trials": n, "registered": reg, "interval": iv, "reset": reset,
                "no_push": nopush, "W": 2 * abs(reg - reset), "W_prime": 2 * abs(reg - nopush),
                "true": true_share, "inside": bool(iv[0] <= true_share <= iv[1]),
            }  # fmt: skip
    return {"ball": args.ball, "ball_factor": ball, "g_true": g_true, "g_read": read_g,
            "secondary": secondary, "twins": len(ok),
            "failed": {t["session"]: t["failure"] for t in first if t["failure"]},
            "per_twin": [{k: t[k] for k in ("session", "lam", "R", "sigma_read")} for t in ok],
            "cells": cells}  # fmt: skip


# --- stage: predict ---------------------------------------------------------------------------


def stage_predict(args: argparse.Namespace, commit: str) -> dict[str, Any] | str:
    gate, first = read("gate"), read("width")
    width = read("width_read") or first
    if gate is None or width is None or first is None:
        return "the gate and the width come first"
    if not gate["gate"]["holds"] or not gate["control"].get("holds", False):
        return "the gate or the control failed, so there is no prediction"
    rec = late()
    rate = gate["lapse"]
    ridge = float(Parameters.load().get("store.ridge"))
    model = [x for x in gate["sessions"] if x["group"] == MODEL]
    groups = rec["groups"][MODEL]
    cells: dict[str, Any] = {}
    for c, info in groups.items():
        if c.startswith("_"):
            continue
        x = c.split(",")[0].removeprefix("alm_")
        tables = info["per_session"]
        sids = [m["session"] for m in model if m["session"] in tables]
        mine = [m for m in model if m["session"] in tables]
        g = g_of(tables, sids)
        draws = np.random.default_rng(reading.seed_of(map2024.DATASET, "d259 predict", x)).integers(
            0, len(mine), size=(RESAMPLES, len(mine))
        )
        gb = [g_of(tables, [sids[i] for i in d]) for d in draws]
        for sd in (*SIDES, "pool"):
            sides = SIDES if sd == "pool" else (sd,)

            def share(
                sel: list[dict[str, Any]], gv: float, sides: tuple[str, ...] = sides, x: str = x
            ) -> float:
                parts = [cell_share(sel, x, s, gv, rate) for s in sides]
                n = sum(k for _, k in parts)
                return sum(v * k for v, k in parts if k) / n if n else float("nan")

            boot = [share([mine[i] for i in d], gv) for d, gv in zip(draws, gb, strict=True)]
            n = sum(cell_share(mine, x, s, g, rate)[1] for s in sides)
            sec_parts = [(sum(m["cells"]["score"][x][s] * float(with_lapse(
                np.array(m["secondary"][x][s]), s, rate)) for m in mine if x in m["secondary"]),
                sum(m["cells"]["score"][x][s] for m in mine)) for s in sides]  # fmt: skip
            secondary = sum(a for a, _ in sec_parts) / n if n else float("nan")
            w = width["cells"].get(f"{x}|{sd}", {})
            w1 = first["cells"].get(f"{x}|{sd}", {})
            iv = _iv(boot)
            crosses = None
            if sd != "pool":
                ends = [cell_end([mine[i] for i in d], x, sd, gv)
                        for d, gv in zip(draws, gb, strict=True)]  # fmt: skip
                lo, hi = _iv(ends)
                crosses = {"end": cell_end(mine, x, sd, g), "interval": [lo, hi],
                           "crosses": bool(lo < ridge < hi)}  # fmt: skip
            cells[f"{x}|{sd}"] = {
                "trials": n, "sessions": len(mine), "g": g, "predicted": share(mine, g),
                "interval": iv, "width": iv[1] - iv[0], "no_push": share(mine, 0.0),
                "secondary": secondary, "W": w.get("W"), "W_prime": w.get("W_prime"),
                "W_first": w1.get("W"), "W_prime_first": w1.get("W_prime"),
                "hill": crosses,
            }  # fmt: skip
    return {"cells": cells, "gate": gate["gate"], "control": gate["control"], "ridge": ridge,
            "width_record": "width_read" if width is not first else "width",
            "g": {x: groups[c]["g"] for c in groups if not c.startswith("_")
                  for x in [c.split(",")[0].removeprefix("alm_")]}}  # fmt: skip


STAGES = {"gate": stage_gate, "width": stage_width, "predict": stage_predict}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stage", choices=tuple(STAGES))
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument(
        "--ball",
        choices=("behavioural", "read"),
        default="behavioural",
        help="the twins' ball sigma: the engine's, or the session's read sigma (D-262)",
    )
    args = ap.parse_args()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    started = time.time()
    got = STAGES[args.stage](args, commit)
    if isinstance(got, str):
        print(got)
        return 1
    name = "width_read" if args.stage == "width" and args.ball == "read" else args.stage
    write(name, got | {"seconds": time.time() - started}, commit)
    lines = note()
    (OUT / "prediction.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _pc(x: float | None) -> str:
    return "none" if x is None or not np.isfinite(x) else f"{100 * x:.1f}%"


def _pts(x: float | None) -> str:
    return "none" if x is None or not np.isfinite(x) else f"{100 * x:.1f} points"


def note() -> list[str]:
    gate, width, pred = read("gate"), read("width"), read("predict")
    corrected = read("width_read")
    lines = ["# D-259, the engine's registered prediction on 000363's late-light set", "",
             "Built by `scripts/bio/d259_prediction.py` from its stage records in "
             "`reports/bio/d259/runs/`. No outcome of a silenced trial and no outcome of the "
             "score half is read here. Intervals are 95% over 1,000 resamples of sessions.",
             ""]  # fmt: skip
    if gate is not None:
        g, c = gate["gate"], gate["control"]
        lines += [f"## Step 6, the gate, and the control, at {gate['commit'][:7]}", "",
                  f"The engine's undisturbed wrong-lick share on the model-based set's fit half, "
                  f"{g['trials']} trials: {_pc(g['engine'])} ({_pc(g['interval'][0])} to "
                  f"{_pc(g['interval'][1])}), against the mice's {_pc(g['observed'])}. The gate "
                  f"{'holds' if g['holds'] else 'fails'}.", ""]  # fmt: skip
        if c.get("sessions"):
            lines += [f"SC043, {c['sessions']} sessions: its own pull g {c['g']:.3f} "
                      f"({c['g_interval'][0]:.3f} to {c['g_interval'][1]:.3f}), which "
                      f"{'spans' if c['spans_zero'] else 'does not span'} zero (D-203). Its "
                      f"predicted wrong-lick share on its {c['light_trials']} score-half light "
                      f"trials {_pc(c['predicted'])} ({_pc(c['interval'][0])} to "
                      f"{_pc(c['interval'][1])}), against its fit half's undisturbed "
                      f"{_pc(c['observed'])} over {c['trials']} trials. The control "
                      f"{'holds' if c['holds'] else 'fails'}.", ""]  # fmt: skip
    for rec, title in (
        (width, "as first run, the ball at the engine's behavioural sigma"),
        (corrected, "corrected by D-262, the ball at the session's read sigma"),
    ):
        if rec is None:
            continue
        lines += [f"## Step 7, the widths on the twins, {title}, at {rec['commit'][:7]}", "",
                  f"{rec['twins']} twins on the registered truth, g "
                  + ", ".join(f"{x} {rec['g_true'][x]:.3f}" for x in SITES)
                  + ", read again on the twins as "
                  + ", ".join(f"{x} {rec['g_read'][x]:.3f}" for x in SITES) + ".", "",
                  "| site, instructed side | trials | registered | reset-point form | no push | "
                  "W | W' | the twins' true share | inside |",
                  "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
        for k, x in rec["cells"].items():
            lines.append(f"| {k.replace('|', ', ')} | {x['trials']} | {_pc(x['registered'])} "
                         f"({_pc(x['interval'][0])} to {_pc(x['interval'][1])}) | "
                         f"{_pc(x['reset'])} | {_pc(x['no_push'])} | {_pts(x['W'])} | "
                         f"{_pts(x['W_prime'])} | {_pc(x['true'])} | "
                         f"{'yes' if x['inside'] else 'no'} |")  # fmt: skip
        lines.append("")
    if corrected is not None:
        lines += ["A stated limit (D-262): the twins' recorded cells on the silenced side or sides "
                  "are held at 10% of their rate under the light, so the twins' decode collapses "
                  "toward the middle under the light where the mice's does not. The read gives g "
                  "of " + ", ".join(f"{x} {corrected['g_read'][x]:.3f}" for x in SITES)
                  + " on the twins, whose truth is near zero, against near zero on the mice. W "
                  "and W' carry the twins' collapse, not the mice's.", ""]  # fmt: skip
    if pred is not None:
        lines += [f"## The prediction, at {pred['commit'][:7]}", "",
                  f"W and W' from `{pred.get('width_record', 'width')}`, the first run's beside.",
                  "",
                  "| site, instructed side | trials | g | predicted wrong-lick share | 95% "
                  "interval | width | W | W' | W and W', first run | no push | the secondary |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
        for k, x in pred["cells"].items():
            lines.append(
                f"| {k.replace('|', ', ')} | {x['trials']} | {x['g']:.3f} | "
                f"{_pc(x['predicted'])} | {_pc(x['interval'][0])} to "
                f"{_pc(x['interval'][1])} | {_pts(x['width'])} | {_pts(x['W'])} | "
                f"{_pts(x['W_prime'])} | {_pts(x.get('W_first'))} and "
                f"{_pts(x.get('W_prime_first'))} | {_pc(x['no_push'])} | {_pc(x['secondary'])} |"
            )
        lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main())
