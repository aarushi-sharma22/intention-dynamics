"""D-261, the pull toward the middle fitted on every development row the way Inagaki's was.
Exploratory, on each dataset's fit half, positions only, no outcome read.

D-253's direct form is a pull toward the middle of the coordinate under the light,
dz = -g r(t) z dt, and D-259 registers it. The engine's development rows return to it (D-259),
each condition's g fitted as the cross-lab spec fitted Inagaki's for its stable-point starts (D-169,
``crosslab_prediction_v2_exploratory``): each fit-half silenced trial decoded with its session's
instrument, its log-likelihood of the bins under the light on a grid of g from its instructed
side's stable point, through the grid filter with Chen's store as the drift and the session's own
read sigma, summed over trials and sessions, the best g refined by a parabola, and its 95% interval
over 1,000 resamples of the trials. The conditions: Chen's three sites, their light per trial from
the laser trace, the session's medians setting the bins, Inagaki's two powers, their light
inferred as v1 inferred it, and 000363's three early-light sites, 0.5 s from the delay's start.
Inagaki's 0.3 mW row gives back the cross-lab spec's 1.997 as a check. Each session's summed
table is kept, so that D-259 can resample sessions. A stated limit, D-259's: g is a
phenomenological rate of the decoded collapse, read where the decode reads the silenced
population.

Writes reports/bio/engine/pull_g_d261.md and its run file.

    caffeinate -i uv run python scripts/bio/pull_g_d261.py inagaki2019 chen2021 map2024

The run names the datasets it reads, all three D-261 named, and refuses any other (D-389 item
1).
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crosslab_prediction_v2_exploratory as cl
import intermediate_conditions as ic
import named_datasets as nd

from intention.bio.data import lock, map2024
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, crosslab, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.simulate import Light
from intention.bio.toy.v2 import finkelstein_path as fp

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "pull_g_d261.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "pull_g_d261.json.gz"
BIN_S, TOL = 0.05, 0.001
RESAMPLES = 1000
G_GRID = cl.G_GRID


def levels(bin_starts: np.ndarray, onset: float, full: float, ramp: float) -> np.ndarray:
    """The light's mean level over each step between consecutive bin centres."""
    light = Light(onset, onset + full, onset + full + ramp)
    centres = bin_starts + BIN_S / 2
    return np.array([light.profile(np.linspace(a, b, 201)).mean() for a, b in pairwise(centres)])


def tables(s: Session, inst: reading.Instrument, rows: npt.NDArray[np.int64], *, sigma: float,
           onset: float, full: float, ramp: float) -> np.ndarray:  # fmt: skip
    """Each trial's log-likelihood of its bins under the light on ``G_GRID``, from its instructed
    side's stable point, (trials, len(G_GRID))."""
    fit = cl._load(cl.FIT)
    store = cs.models_from(fit["pooled"])["store"]
    left, _, right = crosslab.ridge(fit)
    end = onset + full + ramp
    before = int(np.flatnonzero(inst.starts + BIN_S <= onset + TOL)[-1])
    last = int(np.flatnonzero(inst.starts < end - TOL)[-1])
    _, raw = inst.decode(s, rows)
    grid, ordered = fp.ascending(inst.grid, np.asarray(raw, dtype=np.float32))
    loglik = np.asarray(ordered, dtype=float)
    drift = store.drift(grid, 0)
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1)
    stable = np.zeros((side.size, grid.size))
    at = np.abs(grid[None, :] - np.where(side == 1, right, left)[:, None]).argmin(axis=1)
    stable[np.arange(side.size), at] = 1.0
    light_bins = loglik[:, before + 1 : last + 1]
    light = levels(inst.starts[before : last + 1], onset, full, ramp)
    out = np.empty((side.size, G_GRID.size))
    for j, g in enumerate(G_GRID):
        steps = crosslab.push_steps(grid, drift, sigma, float(g), light)
        out[:, j] = crosslab.light_loglik(stable, light_bins, steps)
    return out


def _sigma(inst: reading.Instrument) -> float | None:
    lags = reading.noise(inst)
    return None if lags["sigma"] is None else float(lags["sigma"])


def chen_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.chen_rows(s)
    inst = reading.instrument(s, rows_u, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str) or (sigma := _sigma(inst)) is None:
        return {}
    rows, _ = chen.fit_half_rows(s, lock.listed(chen.DATASET, sid))
    cut = t["t_go"][rows] - chen.SPAN_S
    cond = np.array([f"{x}, {p:.1f} mW" for x, p in
                     zip(t["perturbation_site"][rows], t["perturbation_power_derived"][rows],
                         strict=True)])  # fmt: skip
    out = {}
    for c in sorted(set(cond)):
        mine = rows[cond == c]
        k = cond == c
        onset = float(np.median(t["perturbation_onset_s_derived"][rows][k] - cut[k]))
        full = float(np.median(t["perturbation_full_power_s_derived"][rows][k]))
        ramp = float(np.median(t["perturbation_ramp_s_derived"][rows][k]))
        out[c] = tables(s, inst, mine, sigma=sigma, onset=onset, full=full, ramp=ramp).tolist()
    return out


def inagaki_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / "inagaki2019" / f"{sid}.npz")
    t = s.trials
    a = analysis_set.build(s)
    rows_u = np.sort(np.concatenate([a.rows["correct"], a.rows["incorrect"]])).astype(np.int64)
    inst = reading.instrument(s, rows_u, dataset="inagaki2019", span_s=ic.INAGAKI_SPAN_S)
    if isinstance(inst, str) or (sigma := _sigma(inst)) is None:
        return {}
    rows = a.rows["fit half"]
    out = {}
    for power in sorted({float(p) for p in a.power[rows]}):
        mine = rows[np.isclose(a.power[rows], power)]
        origin = t["t_go"][mine] - ic.INAGAKI_SPAN_S
        onset = float(np.mean(t["perturbation_onset_s_inferred"][mine] - origin))
        off = float(np.mean(a.off_s[mine] - origin))
        out[f"alm_both, {power:g} mW"] = tables(
            s, inst, mine, sigma=sigma, onset=onset, full=crosslab.TIMING.full_s,
            ramp=off - onset - crosslab.TIMING.full_s,
        ).tolist()  # fmt: skip
    return out


def map_rows(s: Session, sid: str) -> npt.NDArray[np.int64]:
    t = s.trials
    halves = lock.listed(map2024.DATASET, sid)
    half = np.array([halves[int(i)] for i in t["trial_id"]])
    off = t["perturbation_offset_s"] - (t["t_go"] - ic.MAP_SPAN_S)
    ok = t["perturbed"].astype(bool) & (half == "fit") & np.isfinite(t["t_go"])
    ok &= np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S
    ok &= (t["units_recording"] >= reading.MIN_UNITS) & (off >= 1.10) & (off <= 1.20)
    return np.flatnonzero(ok).astype(np.int64)


def map_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.map_rows(s)
    inst = reading.instrument(s, rows_u, dataset=map2024.DATASET, span_s=ic.MAP_SPAN_S)
    if isinstance(inst, str) or (sigma := _sigma(inst)) is None:
        return {}
    rows = map_rows(s, sid)
    pairs = zip(t["perturbation_site"][rows], t["perturbation_power"][rows], strict=True)
    cond = np.array([f"{x}, {p:g} mW" for x, p in pairs])
    return {c: tables(s, inst, rows[cond == c], sigma=sigma, onset=reading.MAP_SAMPLE_S, full=0.5,
                      ramp=0.0).tolist() for c in sorted(set(cond))}  # fmt: skip


def summarise(parts: list[tuple[str, dict[str, Any]]], seed: int) -> dict[str, Any]:
    out: dict[str, Any] = {}
    keys = sorted({k for _, p in parts for k in p})
    for key in keys:
        per = {sid: np.array(p[key]) for sid, p in parts if key in p and len(p[key])}
        table = np.concatenate(list(per.values()))
        g = crosslab.best_g(table, G_GRID)
        boot = crosslab.bootstrap_g(table, G_GRID, RESAMPLES, seed)
        out[key] = {"g": g, "interval": np.percentile(boot, [2.5, 97.5]).tolist(),
                    "sessions": len(per), "trials": int(table.shape[0]),
                    "at_bound": bool(g >= G_GRID[-1] * 0.999),
                    "per_session": {sid: v.sum(axis=0).tolist() for sid, v in per.items()},
                    }  # fmt: skip
    return out


NAMED = ("inagaki2019", "chen2021", "map2024")
RULING = "D-261"


def main(argv: list[str]) -> int:
    nd.check_all(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    map_sids = [r["session"] for r in ic._gz(ic.MAP_NUISANCE)["sessions"]
                if not r.get("failure") and r["subject"] != "SC013"]  # fmt: skip
    chen_sids = [r["session"] for r in ic._gz(ic.CHEN_FIT)["sessions"] if not r["failure"]]
    nuis = ic._gz(ic.NUISANCE)
    rows = nuis["sessions"] if isinstance(nuis, dict) and "sessions" in nuis else nuis
    ina_sids = [r["session"] for r in rows
                if r.get("dataset") == "inagaki2019" and r.get("sigma") is not None]  # fmt: skip
    out: dict[str, Any] = {"commit": commit, "g_grid": [0.0, 1e-3, float(G_GRID[-1]), G_GRID.size],
                           "datasets": {}}  # fmt: skip
    with ProcessPoolExecutor(max_workers=3) as pool:
        for name, fn, sids in (("inagaki2019", inagaki_one, ina_sids),
                               ("chen2021", chen_one, chen_sids),
                               ("map2024", map_one, map_sids)):  # fmt: skip
            parts = [(sid, p) for sid, p in zip(sids, pool.map(fn, sids), strict=True) if p]
            out["datasets"][name] = summarise(parts, reading.seed_of(name, "d261", "g"))
            print(f"{name}, {time.time() - start:.0f} s", flush=True)
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    names = {"chen2021": "Chen", "inagaki2019": "Inagaki", "map2024": "000363, early light"}
    lines = [
        "# D-261, the pull toward the middle on every development row",
        "",
        f"Exploratory, built by `scripts/bio/pull_g_d261.py` at {r['commit'][:7]}, on each "
        "dataset's fit half, positions only. Each condition's g is fitted as the cross-lab "
        "spec fitted Inagaki's for stable-point starts, by the grid filter's likelihood of the "
        "bins under the light with Chen's store and each session's read sigma, its interval "
        "over 1,000 resamples of the trials. g is a phenomenological rate of the decoded "
        "collapse, read where the "
        "decode reads the silenced population (D-259).",
        "",
        "| dataset | condition | sessions, trials | g per second |",
        "|---|---|---|---|",
    ]
    for ds, conds in r["datasets"].items():
        for key, x in conds.items():
            iv = x["interval"]
            bound = ", at the bound" if x["at_bound"] else ""
            lines.append(f"| {names[ds]} | {key} | {x['sessions']}, {x['trials']} | {x['g']:.3f} "
                         f"({iv[0]:.3f} to {iv[1]:.3f}){bound} |")  # fmt: skip
    lines += ["", "The cross-lab spec's stable-point g for Inagaki at 0.3 mW was 1.997 (1.433 to "
              "2.824).", ""]  # fmt: skip
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
