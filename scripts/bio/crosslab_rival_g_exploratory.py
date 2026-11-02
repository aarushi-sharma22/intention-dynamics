"""Exploratory, not registered: the cross-lab prediction's rivals each with their own g, under the
stable point starts of the spec's version 2 (#190, D-170, after #187).

Version 2 ran single_well and cue_driven on the store's push. This run refits g for each rival
with its own drift through the grid filter, on the same bins under the light from the same
stable point states, and runs the engine with that g, so a rival's row no longer borrows the
store's push.

- Inagaki's trials, their decode and the light as version 2 read them
  (`crosslab_prediction_v2_exploratory.py`): the fit half's 0.3 mW trials in each session with a
  sigma, each trial's state at the light's onset the grid point nearest its instructed side's
  stable point of the store, -1.51 or 1.49.
- g for each rival, refitted on each trial's log-likelihood of the bins under the light, with the
  rival's drift held, cue_driven's taken on each trial's instructed side, on version 2's grid of
  g, and over 1,000 resamples of the trials. The store's g is refitted the same way as a check
  against version 2's.
- The engine per Chen session on version 2's stable point draws and seeds, the light off, which
  must reproduce version 2's light-off shares exactly or the run stops, then on at g values
  spanning the rival's resampled g.
- Pooled over version 2's resamples of Chen's sessions, each paired with a resampled g, and the
  gate applied as version 2 applies it.

No trial of the v2 held-out list is read, and no Inagaki outcome enters any input. Writes
reports/bio/crosslab/runs/exploratory_prediction_v2_rival_g.json.gz, from which
`crosslab_prediction_v2_exploratory.py --note` rebuilds version 2's note with the new rows.

    caffeinate -i uv run python scripts/bio/crosslab_rival_g_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, crosslab, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.config import load_config
from intention.bio.toy.v2 import session as ss

DATASET = analysis_set.DATASET
SPAN_S = analysis_set.SAMPLE_S + analysis_set.DELAY_S
BIN_S = crosslab.BIN_S
CHEN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs"
FIT = CHEN / "chen_fit.json.gz"
SIDES = CHEN / "exploratory_undisturbed_error.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "crosslab" / "runs"
V2 = OUT / "exploratory_prediction_v2.json.gz"
RUNS, RESAMPLES = 1000, 1000
TOLERANCE_S = 0.001
G_HIGH = 200.0
G_GRID = np.concatenate([[0.0], np.geomspace(1e-3, G_HIGH, 300)])  # version 2's
ENGINE_GS = 9
FLAG_RATIO = 200.0
FITTED = ("store", "single_well", "cue_driven")
RIVALS = ("single_well", "cue_driven")
VARIANT = "stable points"


def _load(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def prepare(path: str) -> dict[str, Any] | None:
    """One Inagaki session's trials as version 2 read them, and each fitted model's per-trial
    log-likelihood of the bins under the light on ``G_GRID`` from the stable point states."""
    s = read_session(Path(path))
    a = analysis_set.build(s)
    t = s.trials
    rows = a.rows["fit half"]
    rows = rows[np.isclose(a.power[rows], crosslab.POWER)]
    if rows.size == 0:
        return None
    sid = s.sidecar.session_id
    rows_u = np.sort(np.concatenate([a.rows["correct"], a.rows["incorrect"]])).astype(np.int64)
    inst = reading.instrument(s, rows_u, dataset=DATASET, span_s=SPAN_S)
    if isinstance(inst, str):
        return {"session": sid, "trials": int(rows.size), "failure": inst}
    lags = reading.noise(inst)
    if lags["sigma"] is None:
        return {"session": sid, "trials": int(rows.size), "failure": "noise"}
    sigma = float(lags["sigma"])
    origin = t["t_go"][rows] - SPAN_S
    onset = t["perturbation_onset_s_inferred"][rows] - origin
    off = a.off_s[rows] - origin
    want = crosslab.TIMING.full_s + crosslab.TIMING.ramp_s
    if (
        np.ptp(onset) > TOLERANCE_S
        or np.ptp(off) > TOLERANCE_S
        or (np.abs(off - onset - want).max() > TOLERANCE_S)
    ):
        raise RuntimeError(f"{sid}: a trial's inferred light differs from the label's")
    on, end = float(onset.mean()), float(off.mean())
    before = int(np.flatnonzero(inst.starts + BIN_S <= on + TOLERANCE_S)[-1])
    last = int(np.flatnonzero(inst.starts < end - TOLERANCE_S)[-1])
    _, loglik = inst.decode(s, rows)
    grid = inst.grid
    fit = _load(FIT)
    models = cs.models_from(fit["pooled"])
    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    left, _, right = crosslab.ridge(fit)
    stable = np.zeros((side.size, grid.size))
    nearest = np.abs(grid[None, :] - np.where(side == 1, right, left)[:, None]).argmin(axis=1)
    stable[np.arange(side.size), nearest] = 1.0
    light_bins = loglik[:, before + 1 : last + 1]
    light = crosslab.levels(inst.starts[before : last + 1], on)
    tables = {m: np.empty((side.size, G_GRID.size)) for m in FITTED}
    for j, g in enumerate(G_GRID):
        for name in FITTED:
            for s_ in (1, -1) if models[name].sided else (0,):
                mine = side == s_ if s_ else np.ones(side.size, dtype=bool)
                steps = crosslab.push_steps(grid, models[name].drift(grid, s_), sigma, g, light)
                tables[name][mine, j] = crosslab.light_loglik(stable[mine], light_bins[mine], steps)
    return {
        "session": sid,
        "trials": int(rows.size),
        "failure": "",
        "sigma": sigma,
        "transitions": int(light_bins.shape[0] * light_bins.shape[1]),
        "tables": tables,
    }


def run_session(job: dict[str, Any]) -> dict[str, Any]:
    """One Chen session's runs for each rival on version 2's stable point draws: the light off,
    then on at each of the rival's own g values."""
    sid, sigma = job["session"], job["sigma"]
    fit = _load(FIT)
    lo, hi = fit["pooled"]["range"]
    left, ridge, right = crosslab.ridge(fit)
    models = cs.models_from(fit["pooled"])
    config = load_config()
    seed = reading.seed_of("crosslab", sid, "v2/ball") % 2**63
    rng = np.random.default_rng(reading.seed_of("crosslab", sid, "v2/starts"))
    rng.integers(0, job["trials"], RUNS)  # version 2's posterior draws, consumed in its order
    rng.random(RUNS)
    side = np.where(rng.random(RUNS) < job["p_right"], 1, -1).astype(np.int8)
    start = np.where(side == 1, right, left)
    row: dict[str, Any] = {"session": sid, "sigma": sigma}
    for name in RIVALS:
        land = crosslab.Fitted(name, {}, max(abs(lo), abs(hi)), 0.0, 2.0, model=models[name])
        engine = {
            "land": land,
            "side": side,
            "start": start,
            "sigma": sigma,
            "seed": seed,
            "config": config,
            "edges": (lo, hi),
            "ridge": ridge,
        }
        row[f"{name}/off"] = _share(engine, 0, 0.0)
        row[f"{name}/on"] = [
            _share(engine, ss.SITE_CODES["both"], g) for g in job["engine_g"][name]
        ]
    return row


def _share(engine: dict[str, Any], site: int, g: float) -> float:
    """The share of the engine's runs that end on the wrong side, at ``site`` and pull ``g``, as
    version 2 reads it."""
    side = engine["side"]
    z = ss.ball(
        engine["land"],
        crosslab.TIMING,
        side,
        np.full(side.size, site, dtype=np.int8),
        engine["sigma"],
        push=ss.Push(collapse={"left": 0.0, "right": 0.0, "both": g}),
        seed=engine["seed"],
        config=engine["config"],
        start=engine["start"],
        edges=engine["edges"],
    )
    end = z[:, -1].astype(float)
    return float(np.where(side == 1, end < engine["ridge"], end > engine["ridge"]).mean())


def _interval(draws: np.ndarray) -> dict[str, Any]:
    lo, hi = (float(v) for v in np.percentile(draws, [2.5, 97.5]))
    return {"interval": [lo, hi], "width": hi - lo}


def pool(
    rows: list[dict[str, Any]], engine_g: dict[str, list[float]], g: dict[str, Any], tag: str
) -> dict[str, Any]:
    """As version 2 pools: its resamples of the sessions ``rows``, drawn first from the same seed,
    each paired on the light with a resampled g."""
    rng = np.random.default_rng(reading.seed_of("crosslab", "v2/pooled", tag))
    picks = rng.integers(0, len(rows), size=(RESAMPLES, len(rows)))
    out: dict[str, Any] = {}
    for name in RIVALS:
        gs, boot, best = np.asarray(engine_g[name]), g[name]["boot"], g[name]["g"]
        off = np.array([r[f"{name}/off"] for r in rows])
        on = np.array([r[f"{name}/on"] for r in rows])
        at = np.array([[np.interp(x, gs, s) for s in on] for x in boot])
        out[f"{name}/off"] = {"mean": float(off.mean())} | _interval(off[picks].mean(axis=1))
        out[f"{name}/on"] = {
            "mean": float(np.mean([np.interp(best, gs, s) for s in on]))
        } | _interval(np.take_along_axis(at, picks, axis=1).mean(axis=1))
    return out


def fit_g(used: list[dict[str, Any]], store_g: float) -> tuple[dict[str, Any], dict[str, Any]]:
    """Each rival's g for every trial and over resamples of the trials, the engine's g values
    spanning it, and the store's g refitted here against version 2's."""
    g: dict[str, Any] = {}
    engine_g: dict[str, list[float]] = {}
    for name in FITTED:
        table = np.concatenate([p["tables"][name] for p in used])
        best = crosslab.best_g(table, G_GRID)
        if name == "store":
            if abs(best - store_g) > 1e-9:
                raise RuntimeError(f"the store's g, {best}, differs from version 2's, {store_g}")
            continue
        boot = crosslab.bootstrap_g(
            table, G_GRID, RESAMPLES, reading.seed_of("crosslab", "v2/g", f"{VARIANT}/{name}")
        )
        spread = np.quantile(boot, np.linspace(0.0, 1.0, ENGINE_GS))
        engine_g[name] = sorted({round(float(x), 6) for x in [*spread, best]})
        j = int(np.argmin(np.abs(G_GRID - best)))
        g[name] = {
            "g": best,
            "interval": [float(v) for v in np.percentile(boot, [2.5, 97.5])],
            "at_bound": bool(best >= G_HIGH * 0.999 or boot.max() >= G_HIGH * 0.999),
            "log_likelihood": float(table[:, j].sum()),
            "log_likelihood_at_zero": float(table[:, 0].sum()),
            "boot": boot,
        }
        print(f"{name}: g {best:.4f}, 95% {g[name]['interval']}", flush=True)
    return g, engine_g


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    clock = time.time()
    v2 = _load(V2)
    fit = _load(FIT)
    paths = [str(p) for p in sorted((PROCESSED_ROOT / DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as workers:
        prepared = [p for p in workers.map(prepare, paths) if p is not None]
    used = [p for p in prepared if not p["failure"]]
    trials = sum(p["trials"] for p in used)
    if trials != v2["starts"]["trials"]:
        raise RuntimeError(f"{trials} trials, where version 2 read {v2['starts']['trials']}")
    g, engine_g = fit_g(used, v2["g"][VARIANT]["g"])
    p_right = {r["session"]: r["right"] / r["trials"] for r in _load(SIDES)["sessions"]}
    chen = [s for s in fit["sessions"] if not s["failure"]]
    jobs = [
        {
            "session": s["session"],
            "sigma": float(s["sigma"]),
            "trials": trials,
            "p_right": p_right[s["session"]],
            "engine_g": engine_g,
        }
        for s in chen
    ]
    with ProcessPoolExecutor(max_workers=3) as workers:
        rows = list(workers.map(run_session, jobs))
    earlier = {r["session"]: r for r in v2["sessions"]}
    for row in rows:
        row["ratio"] = earlier[row["session"]]["ratio"]
        for name in RIVALS:
            if row[f"{name}/off"] != earlier[row["session"]][f"{VARIANT}/{name}/off"]:
                raise RuntimeError(f"{row['session']}: {name}'s light-off share moved")
    pooled = pool(rows, engine_g, g, "all")
    pooled_unflagged = pool([r for r in rows if r["ratio"] <= FLAG_RATIO], engine_g, g, "unflagged")
    for name in RIVALS:
        if pooled[f"{name}/off"] != v2["pooled"][f"{VARIANT}/{name}/off"]:
            raise RuntimeError(f"{name}'s pooled light-off share moved from version 2's")
    target = v2["table"]["wrong_side"]
    goal = target["0.3 mW"]["mean"]
    verdicts = {}
    for name in RIVALS:
        off, on = pooled[f"{name}/off"], pooled[f"{name}/on"]
        gate = bool(off["interval"][0] <= target["unperturbed"]["mean"] <= off["interval"][1])
        holds = bool(on["interval"][0] <= goal <= on["interval"][1])
        verdicts[name] = {
            "gate": gate,
            "prediction": gate,
            "holds_target": holds,
            "target_is": "inside" if holds else ("above" if on["interval"][1] < goal else "below"),
        }
    run = {
        "exploratory": True,
        "commit": commit,
        "v2_commit": v2["commit"],
        "variant": VARIANT,
        "settings": {
            "runs": RUNS,
            "resamples": RESAMPLES,
            "engine_g": engine_g,
            "flag_ratio": FLAG_RATIO,
        },
        "g": {
            n: {k: x for k, x in d.items() if k != "boot"}
            | {
                "boot_quantiles": [
                    float(q) for q in np.quantile(d["boot"], [0.0, 0.025, 0.5, 0.975, 1.0])
                ]
            }
            for n, d in g.items()
        },
        "store_g_check": v2["g"][VARIANT]["g"],
        "trials": trials,
        "sessions": rows,
        "pooled": pooled,
        "pooled_unflagged": pooled_unflagged,
        "verdicts": verdicts,
        "seconds": round(time.time() - clock, 1),
    }
    with gzip.open(OUT / "exploratory_prediction_v2_rival_g.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    print(json.dumps({"verdicts": verdicts, "g": run["g"], "pooled": pooled}, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
