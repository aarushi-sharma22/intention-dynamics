"""Exploratory, not registered: the first cross-lab prediction, run under its approved spec (#184,
`docs/bio/2026-10-24_crosslab_prediction_spec.md`, approved with Aarushi's three rulings on #181).

The v2 toy's ball engine (``toy.v2.session.ball``) is loaded with Chen's fitted store and each of
Chen's sessions' sigma, and a push read from Inagaki's own decoded trace, and it predicts the share
of Inagaki's bilateral-silencing trials at 0.3 mW that end on the wrong side. The target is
Supplementary Table 2 of Inagaki et al. 2019, and Chen's fitted single_well and cue_driven run in
the store's place beside it.

- Inagaki's trials: in each session with silenced trials in v1's analysis set
  (``fit.analysis_set``), the fit half's 0.3 mW trials, all bilateral, each decoded by v2's
  instrument built from the session's undisturbed trials alone (``reading.instrument``), as the
  exploratory read of #179 decodes them. A session without a sigma is left out (D-123). Each
  trial's light is the label's, on at the delay's start, 0.6 s at full power and a 0.4 s ramp
  (D-38, T-I29), and the run stops if any trial's inferred light differs by more than 1 ms.
- The starts: each trial's decoded position in the last 50 ms bin before the light, with its
  instructed side from its label, held inside Chen's range.
- The push: the engine's pull toward zero, g times the light's profile, one g for every session,
  fitted by maximising the grid filter's likelihood (D-144) of the bins under the light given the
  bin before it, Chen's store held as the drift and each Inagaki session's own sigma. The reading
  error enters through each bin's emissions, as everywhere in v2. Within each 50 ms step the pull
  is integrated exactly, a factor exp(-g r dt) on the position, with r the light's mean level over
  the step, so a strong pull cannot overshoot zero in the filter's one step per bin.
- The engine: per Chen session, 1,000 runs drawn from the starts, from the light's onset to the go
  cue 2.0 s later, Euler at 1 ms, reflecting at the ends of Chen's range, with the session's sigma.
  A run ends on the wrong side when the go cue finds it on the other side of the store's unstable
  point, -0.257, from its instructed lick (ruling 2). The same draws run with the light off, and
  with single_well and cue_driven in the store's place under the same push.
- Pooled as the mean over Chen's sessions with its 95% percentile interval over 1,000 resamples of
  sessions, and again without the sessions the ratio flag marks (D-119), a sensitivity outside the
  hit. The table's 18 sessions with a 0.3 mW value get the same interval.

A hit is the table's mean wrong side share at 0.3 mW inside the store's interval. No trial of the
v2 held-out list is read, and no Inagaki outcome enters any input. Writes
reports/bio/crosslab/exploratory_prediction.md and
reports/bio/crosslab/runs/exploratory_prediction.json.gz.

    caffeinate -i uv run python scripts/bio/crosslab_prediction_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.optimize import minimize_scalar

from intention.bio.data import inagaki2019, registry
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, RAW_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.config import load_config
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.routes import filtered, tuned
from intention.bio.toy.simulate import Light
from intention.bio.toy.v2 import session as ss

Array = npt.NDArray[np.float64]
DATASET = analysis_set.DATASET
SPAN_S = analysis_set.SAMPLE_S + analysis_set.DELAY_S
POWER = 0.3
BIN_S = filtered.BIN_S
SPEC = Path("docs/bio/2026-10-24_crosslab_prediction_spec.md")
FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "crosslab"
TABLE = f"{inagaki2019.SOURCE_DIR}/{inagaki2019.SI_TABLES['FixedDelayTask']}"
#: The engine's Inagaki light and delay, run from the light's onset at the delay's start.
TIMING = replace(ss.INAGAKI, sample_s=0.0)
RUNS, RESAMPLES = 1000, 1000
#: The light's onset and off may differ from the bin edges and from trial to trial by the
#: delay's jitter, a fraction of a millisecond (T-I09), and no more than this.
TOLERANCE_S = 0.001
G_HIGH = 200.0  # the bound of the search for g, the toy's bisection bound for the pull (D-141)
FLAG_RATIO = 200.0  # section 7, decision 4 of prereg-bio1-v2 (D-119)
MODELS = ("store", "single_well", "cue_driven")


@dataclass(frozen=True)
class Fitted(Landscape):
    """One of Chen's fitted shapes as the engine's landscape."""

    model: filtered.Model | None = None

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        m = self.model
        assert m is not None
        z = np.asarray(z, dtype=float)
        if not m.sided:
            return m.drift(z, 0)
        return np.where(np.asarray(side) == 1, m.drift(z, 1), m.drift(z, -1))


def _load(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def prepare(path: str) -> dict[str, Any] | None:
    """One Inagaki session's fit-half 0.3 mW trials: their emissions from the bin before the
    light to the last bin under it, their starts and sides, and the session's sigma."""
    s = read_session(Path(path))
    a = analysis_set.build(s)
    t = s.trials
    rows = a.rows["fit half"]
    rows = rows[np.isclose(a.power[rows], POWER)]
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
    origin = t["t_go"][rows] - SPAN_S
    onset = t["perturbation_onset_s_inferred"][rows] - origin
    off = a.off_s[rows] - origin
    want = TIMING.full_s + TIMING.ramp_s
    if (
        np.ptp(onset) > TOLERANCE_S
        or np.ptp(off) > TOLERANCE_S
        or (np.abs(off - onset - want).max() > TOLERANCE_S)
    ):
        raise RuntimeError(f"{sid}: a trial's inferred light differs from the label's")
    on, end = float(onset.mean()), float(off.mean())
    before = int(np.flatnonzero(inst.starts + BIN_S <= on + TOLERANCE_S)[-1])
    last = int(np.flatnonzero(inst.starts < end - TOLERANCE_S)[-1])
    cols = np.arange(before, last + 1)
    z, loglik = inst.decode(s, rows)
    return {
        "session": sid,
        "trials": int(rows.size),
        "failure": "",
        "sigma": float(lags["sigma"]),
        "grid": inst.grid,
        "emissions": loglik[:, cols, :].astype(np.float32),
        "bin_starts": inst.starts[cols],
        "onset": on,
        "start": z[:, before].astype(float),
        "side": np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8),
    }


def levels(bin_starts: Array, onset: float) -> Array:
    """The light's mean level over each step between consecutive bin centres."""
    light = Light(onset, onset + TIMING.full_s, onset + TIMING.full_s + TIMING.ramp_s)
    centres = bin_starts + BIN_S / 2
    return np.array([light.profile(np.linspace(a, b, 201)).mean() for a, b in pairwise(centres)])


def forward_steps(loglik: npt.NDArray[np.float32], steps: list[Array]) -> Array:
    """``filtered.forward`` with its own transition for each step."""
    e = np.asarray(loglik, dtype=float)
    top = e.max(axis=2, keepdims=True)
    weight = np.exp(e - top)
    alpha = weight[:, 0] / weight[:, 0].sum(axis=1, keepdims=True)
    out = np.zeros(e.shape[0])
    for k in range(1, e.shape[1]):
        joint = (alpha @ steps[k - 1]) * weight[:, k]
        total = joint.sum(axis=1)
        out += np.log(np.maximum(total, 1e-300)) + top[:, k, 0]
        alpha = joint / np.maximum(total, 1e-300)[:, None]
    return out


def push_loglik(g: float, store: filtered.Model, sessions: list[dict[str, Any]]) -> float:
    """The pooled filter log-likelihood of the bins under the light, given the bin before it,
    with the store's drift and the pull g."""
    total = 0.0
    for s in sessions:
        grid = s["grid"]
        drift = store.drift(grid, 0)
        noise = np.full(grid.shape, s["sigma"])
        steps = [
            tuned.transition(grid, drift + grid * np.expm1(-g * r * BIN_S) / BIN_S, noise, BIN_S)
            for r in levels(s["bin_starts"], s["onset"])
        ]
        total += float(forward_steps(s["emissions"], steps).sum())
    return total


def run_session(job: tuple[str, float, float, Array, npt.NDArray[np.int8]]) -> dict[str, Any]:
    """One Chen session's runs: each model with the light on and off, on the same draws."""
    sid, sigma, g, starts, sides = job
    fit = _load(FIT)
    lo, hi = fit["pooled"]["range"]
    ridge = _ridge(fit)
    models = cs.models_from(fit["pooled"])
    config = load_config()
    pick = np.random.default_rng(reading.seed_of("crosslab", sid, "starts")).integers(
        0, starts.size, RUNS
    )
    start, side = starts[pick], sides[pick]
    seed = reading.seed_of("crosslab", sid, "ball") % 2**63
    push = ss.Push(collapse={"left": 0.0, "right": 0.0, "both": g})
    row: dict[str, Any] = {"session": sid, "sigma": sigma}
    for name in MODELS:
        land = Fitted(name, {}, max(abs(lo), abs(hi)), 0.0, TIMING.delay_s, model=models[name])
        for light, site in (("on", ss.SITE_CODES["both"]), ("off", 0)):
            z = ss.ball(
                land,
                TIMING,
                side,
                np.full(RUNS, site, dtype=np.int8),
                sigma,
                push=push,
                seed=seed,
                config=config,
                start=start,
                edges=(lo, hi),
            )
            end = z[:, -1].astype(float)
            wrong = np.where(side == 1, end < ridge, end > ridge)
            row[f"{name} {light}"] = float(wrong.mean())
    return row


def _ridge(fit: dict[str, Any]) -> float:
    """The store's unstable point between its stable points on either side of zero."""
    points = fit["pooled"]["shapes"]["fixed_points"]["store"]
    stable = sorted(points["both stable"])
    left = max(p for p in stable if p < 0)
    right = min(p for p in stable if p > 0)
    between = [p for p in points["both unstable"] if left < p < right]
    if len(between) != 1:
        raise RuntimeError("the store has no single unstable point between its two wells")
    return float(between[0])


def table_two() -> list[dict[str, Any]]:
    """Supplementary Table 2's percent correct per session, unperturbed and at 0.3 mW, from the
    repository's copy, verified against the manifest before it is read."""
    registry.require_verified([TABLE])
    rows = inagaki2019.read_xlsx(RAW_ROOT / TABLE)
    if (
        rows[1].get("N") != "Peformance"
        or rows[2].get("N") != "Unperturbed trials"
        or (rows[2].get("O") != "0.3mW trials")
    ):
        raise RuntimeError("Supplementary Table 2's performance columns are not where expected")
    out = []
    for row in rows:
        name = row.get("A", "")
        if not re.fullmatch(r"[A-Z]+\d+_\d{6}", name):
            continue
        control, silenced = float(row["N"]), float(row["O"])
        if np.isfinite(control) and np.isfinite(silenced):
            out.append({"session": name, "unperturbed": control, "0.3 mW": silenced})
    return out


def interval(values: Array, tag: str) -> dict[str, Any]:
    rng = np.random.default_rng(reading.seed_of("crosslab", "pooled", tag))
    means = values[rng.integers(0, values.size, size=(RESAMPLES, values.size))].mean(axis=1)
    lo, hi = (float(v) for v in np.percentile(means, [2.5, 97.5]))
    return {"mean": float(values.mean()), "interval": [lo, hi], "width": hi - lo}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    clock = time.time()
    fit = _load(FIT)
    lo, hi = fit["pooled"]["range"]
    store = cs.models_from(fit["pooled"])["store"]
    paths = [str(p) for p in sorted((PROCESSED_ROOT / DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        prepared = [p for p in pool.map(prepare, paths) if p is not None]
    used = [p for p in prepared if not p["failure"]]
    print(f"{len(prepared)} sessions with fit-half 0.3 mW trials, {len(used)} with a sigma")
    found = minimize_scalar(
        lambda g: -push_loglik(g, store, used),
        bounds=(0.0, G_HIGH),
        method="bounded",
        options={"xatol": 1e-3},
    )
    g = float(found.x)
    print(f"g = {g:.4f} per second after {found.nfev} evaluations", flush=True)
    starts = np.concatenate([p["start"] for p in used])
    sides = np.concatenate([p["side"] for p in used])
    outside = int(np.sum((starts < lo) | (starts > hi)))
    starts = np.clip(starts, lo, hi)
    chen = [
        (s["session"], float(s["sigma"]), float(s["ratio"]))
        for s in fit["sessions"]
        if not s["failure"]
    ]
    jobs = [(sid, sigma, g, starts, sides) for sid, sigma, _ in chen]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(run_session, jobs))
    ratio = {sid: r for sid, _, r in chen}
    for row in rows:
        row["ratio"] = ratio[row["session"]]
    reliable = [r for r in rows if r["ratio"] <= FLAG_RATIO]
    pooled: dict[str, Any] = {}
    for name in MODELS:
        for light in ("on", "off"):
            key = f"{name} {light}"
            pooled[key] = interval(np.array([r[key] for r in rows]), key)
            pooled[f"{key}, unflagged"] = interval(
                np.array([r[key] for r in reliable]), f"{key}/unflagged"
            )
    table = table_two()
    wrong = {k: np.array([100.0 - r[k] for r in table]) / 100.0 for k in ("unperturbed", "0.3 mW")}
    target = {k: interval(v, f"table/{k}") for k, v in wrong.items()}
    goal = target["0.3 mW"]["mean"]

    def holds(key: str) -> bool:
        return inside(pooled[key], goal)

    store_on = pooled["store on"]
    verdict = {
        "target": goal,
        "hit": holds("store on"),
        "side": "inside"
        if holds("store on")
        else ("above" if store_on["interval"][1] < goal else "below"),
        "rivals_inside": {m: holds(f"{m} on") for m in ("single_well", "cue_driven")},
    }
    verdict["tells_apart"] = verdict["hit"] and not any(verdict["rivals_inside"].values())
    run = {
        "exploratory": True,
        "commit": commit,
        "fit_commit": fit["commit"],
        "spec": str(SPEC),
        "settings": {
            "power_mw": POWER,
            "runs": RUNS,
            "resamples": RESAMPLES,
            "dt_s": ss.DT_S,
            "timing": [
                TIMING.sample_s,
                TIMING.delay_s,
                TIMING.onset_s,
                TIMING.full_s,
                TIMING.ramp_s,
            ],
            "range": [lo, hi],
            "ridge": _ridge(fit),
            "flag_ratio": FLAG_RATIO,
        },
        "inagaki": [
            {k: p[k] for k in ("session", "trials", "failure")}
            | (
                {
                    "sigma": p["sigma"],
                    "transitions": int(p["emissions"].shape[0] * (p["emissions"].shape[1] - 1)),
                }
                if not p["failure"]
                else {}
            )
            for p in prepared
        ],
        "push": {
            "g": g,
            "evaluations": int(found.nfev),
            "at_bound": bool(g > G_HIGH - 0.01 or g < 0.01),
            "log_likelihood": -float(found.fun),
            "log_likelihood_at_zero": push_loglik(0.0, store, used),
            "trials": int(starts.size),
        },
        "starts": {
            "trials": int(starts.size),
            "right": int(np.sum(sides == 1)),
            "left": int(np.sum(sides == -1)),
            "outside_range": outside,
            "wrong_side_at_onset": float(
                np.mean(np.where(sides == 1, starts < _ridge(fit), starts > _ridge(fit)))
            ),
        },
        "sessions": rows,
        "pooled": pooled,
        "table": {"rows": table, "wrong_side": target},
        "verdict": verdict,
        "seconds": round(time.time() - clock, 1),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "exploratory_prediction.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    write_note(run)
    print(json.dumps({"g": g, "verdict": verdict, "store on": store_on}, default=float))
    return 0


def inside(m: dict[str, Any], value: float) -> bool:
    return bool(m["interval"][0] <= value <= m["interval"][1])


def _pc(m: dict[str, Any]) -> str:
    a, b = m["interval"]
    return f"{100 * m['mean']:.2f}% ({100 * a:.2f} to {100 * b:.2f})"


def write_note(run: dict[str, Any]) -> None:
    p, v, push, st = run["pooled"], run["verdict"], run["push"], run["starts"]
    target = run["table"]["wrong_side"]
    used = [s for s in run["inagaki"] if not s["failure"]]
    left_out = [s["session"] for s in run["inagaki"] if s["failure"]]
    flagged = [r["session"] for r in run["sessions"] if r["ratio"] > run["settings"]["flag_ratio"]]
    n = len(run["sessions"])
    lines = [
        "# Exploratory: the first cross-lab prediction, Chen's landscape on Inagaki's silencing",
        "",
        "Exploratory, not registered, and run once under its spec "
        f"([{SPEC.name}](../../../{SPEC})), "
        "as Aarushi approved it with her three rulings on #181 (#184). It bears on no registered "
        "outcome. No trial of the v2 held-out list was read, and no Inagaki outcome entered any "
        f"input. Built by `scripts/bio/crosslab_prediction_exploratory.py` at {run['commit'][:7]} "
        f"from Chen's fit record of {run['fit_commit'][:7]}, in {run['seconds']:.0f} s.",
        "",
        "## The result",
        "",
        f"Inagaki's Supplementary Table 2 gives a wrong side share of {_pc(target['0.3 mW'])} at "
        f"0.3 mW over its {len(run['table']['rows'])} sessions with a value, the interval over "
        "1,000 resamples of them. The store predicts "
        f"{_pc(p['store on'])} over Chen's {n} sessions, an interval "
        f"{100 * p['store on']['width']:.2f} "
        "points wide, which spans the spread of Chen's per-session sigma and the draws, and not "
        "the uncertainty in the push or in the starts. "
        + (
            f"The table's {100 * v['target']:.2f}% lies inside it, a hit."
            if v["hit"]
            else f"The table's {100 * v['target']:.2f}% lies {v['side']} it, a miss."
        )
        + " "
        + (
            "Neither rival's interval holds it, so the hit tells the store apart from them."
            if v["tells_apart"]
            else (
                "A rival's interval also holds it, so the hit does not tell the store apart."
                if v["hit"]
                else (
                    "Neither rival's interval holds it either."
                    if not any(v["rivals_inside"].values())
                    else "A rival's interval holds it."
                )
            )
        ),
        "",
        "| model | light on, 95% interval | width (points) | light off, 95% interval | "
        "table's 0.3 mW share inside |",
        "|---|---|---|---|---|",
        *[
            f"| {m} | {_pc(p[f'{m} on'])} | {100 * p[f'{m} on']['width']:.2f} | "
            f"{_pc(p[f'{m} off'])} | "
            f"{'yes' if inside(p[f'{m} on'], v['target']) else 'no'} |"
            for m in MODELS
        ],
        f"| Table 2 | {_pc(target['0.3 mW'])} | {100 * target['0.3 mW']['width']:.2f} | "
        f"{_pc(target['unperturbed'])}, unperturbed | |",
        "",
        "The light off column is the spec's check on the engine, the same starts with no push, "
        f"against the table's unperturbed {100 * target['unperturbed']['mean']:.2f}%, and is not "
        "part of the hit. "
        + (
            f"The check fails: with the light off the store gives {_pc(p['store off'])}, so "
            "most of the predicted share is there before any push acts, and "
            f"{100 * st['wrong_side_at_onset']:.2f}% of the starts already sit on the wrong side "
            f"of {run['settings']['ridge']:.3f} at the light's onset. "
            if not inside(p["store off"], target["unperturbed"]["mean"])
            else f"The check holds: with the light off the store gives {_pc(p['store off'])}. "
        )
        + "The rivals run under the store's push, so the rows differ only in the landscape.",
        "",
        "## The push and the starts",
        "",
        f"g is {push['g']:.3f} per second, fitted on {push['trials']} fit-half 0.3 mW trials in "
        f"{len(used)} Inagaki sessions with a sigma, "
        f"{sum(s['transitions'] for s in used):,} transitions under the light, after "
        f"{push['evaluations']} evaluations"
        + (", at the bound of its search." if push["at_bound"] else ".")
        + " The pooled filter log-likelihood of those transitions is "
        f"{push['log_likelihood']:,.1f}, "
        f"against {push['log_likelihood_at_zero']:,.1f} with no push. "
        + (f"Left out for want of a sigma: {', '.join(left_out)}. " if left_out else "")
        + f"The starts are those {st['trials']} trials' decoded positions in the last bin before "
        f"the light, {st['right']} instructed right and {st['left']} left. "
        f"{100 * st['wrong_side_at_onset']:.2f}% already sit on the wrong side of "
        f"{run['settings']['ridge']:.3f} there, and {st['outside_range']} lie outside Chen's "
        "range and are held at its ends.",
        "",
        "## Without the ratio-flagged session, a sensitivity",
        "",
        "Outside the hit, as D-119 reports a flagged session's figures. The ratio flag marks "
        + (", ".join(flagged) if flagged else "no session")
        + ".",
        "",
        "| model | light on | light off |",
        "|---|---|---|",
        *[
            f"| {m} | {_pc(p[f'{m} on, unflagged'])} | {_pc(p[f'{m} off, unflagged'])} |"
            for m in MODELS
        ],
        "",
        "## By Chen session",
        "",
        "| session | sigma | store, on | store, off | single_well, on | cue_driven, on |",
        "|---|---|---|---|---|---|",
        *[
            f"| {r['session']} | {r['sigma']:.3f} | {100 * r['store on']:.1f}% | "
            f"{100 * r['store off']:.1f}% | {100 * r['single_well on']:.1f}% | "
            f"{100 * r['cue_driven on']:.1f}% |"
            for r in sorted(run["sessions"], key=lambda r: r["sigma"])
        ],
        "",
    ]
    (OUT / "exploratory_prediction.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
