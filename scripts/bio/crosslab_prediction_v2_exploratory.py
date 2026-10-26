"""Exploratory, not registered: the cross-lab prediction under its spec's version 2 (#186, D-169,
`docs/bio/2026-10-24_crosslab_prediction_spec.md`).

Version 1's run (#185) failed its light-off control, its single-bin starts already on the wrong
side in 39.21% of trials. Version 2 keeps the target, the engine, the light and the wrong side read
at -0.257, and changes the starts, the push's fit, the gate and the interval.

- Inagaki's trials, as version 1 read them: the fit half's 0.3 mW trials, all bilateral, in each
  session with a sigma, decoded by v2's instrument built from its undisturbed trials alone.
- The posterior variant: each trial's state at the light's onset is the forward filter's
  posterior after the last bin before the light (``crosslab.prefix_posterior``), from a flat prior
  at the trial's first bin, with Chen's store as the drift and the session's own sigma. A run picks
  a trial and draws its start from that posterior.
- The stable point variant: each trial's state at the light's onset is its instructed side's
  stable point, -1.51 or 1.49, and each run's side is drawn in the proportions of the Chen session's
  undisturbed trials, as #183 weighted them (`exploratory_undisturbed_error.json.gz`).
- g, refitted for each variant on the bins under the light from that variant's state
  (``crosslab.light_loglik``): each trial's log-likelihood on a grid of g, its maximum for every
  trial and for 1,000 resamples of the trials with replacement (``crosslab.bootstrap_g``).
- The engine, per Chen session and variant, 1,000 runs from the light's onset to the go cue, the
  light off first, then on at g values spanning the resampled g, for the store, single_well and
  cue_driven on the same draws.
- The gate: a model's light-off share, over 1,000 resamples of Chen's sessions, must hold the
  table's unperturbed wrong side share inside its 95% interval, or its light-on share is not a
  prediction. The light-on interval pairs each resample of Chen's sessions with a resampled g,
  each session's share read at that g by interpolation between the engine's g values.

No trial of the v2 held-out list is read, and no Inagaki outcome enters any input. Writes
reports/bio/crosslab/exploratory_prediction_v2.md and
reports/bio/crosslab/runs/exploratory_prediction_v2.json.gz. With ``--note`` it only rebuilds the
note from that record, adding the rivals' rows with their own g from
`crosslab_rival_g_exploratory.py` when its record exists, and Aarushi's two proposals (#190,
D-170).

    caffeinate -i uv run python scripts/bio/crosslab_prediction_v2_exploratory.py
    uv run python scripts/bio/crosslab_prediction_v2_exploratory.py --note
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
import numpy.typing as npt

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, crosslab, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.config import load_config
from intention.bio.toy.v2 import session as ss

Array = npt.NDArray[np.float64]
DATASET = analysis_set.DATASET
SPAN_S = analysis_set.SAMPLE_S + analysis_set.DELAY_S
BIN_S = crosslab.BIN_S
CHEN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs"
SPEC = Path("docs/bio/2026-10-24_crosslab_prediction_spec.md")
FIT = CHEN / "chen_fit.json.gz"
SIDES = CHEN / "exploratory_undisturbed_error.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "crosslab"
RECORD = OUT / "runs" / "exploratory_prediction_v2.json.gz"
RIVAL_G = OUT / "runs" / "exploratory_prediction_v2_rival_g.json.gz"
RUNS, RESAMPLES = 1000, 1000
TOLERANCE_S = 0.001  # the light's onset and off against the bins, as in version 1
G_HIGH = 200.0  # version 1's bound on g
G_GRID = np.concatenate([[0.0], np.geomspace(1e-3, G_HIGH, 300)])
ENGINE_GS = 9  # the engine's g values per variant, from the resampled g's spread
FLAG_RATIO = 200.0  # section 7, decision 4 of prereg-bio1-v2 (D-119)
MODELS = ("store", "single_well", "cue_driven")
VARIANTS = ("posterior", "stable points")


def _load(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def prepare(path: str) -> dict[str, Any] | None:
    """One Inagaki session's fit-half 0.3 mW trials: each trial's posterior at the light's onset,
    its side, and its log-likelihood of the bins under the light on ``G_GRID`` from each
    variant's state."""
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
    store = cs.models_from(_load(FIT)["pooled"])["store"]
    drift = store.drift(grid, 0)
    plain = crosslab.push_steps(grid, drift, sigma, 0.0, np.zeros(1))[0]
    posterior = crosslab.prefix_posterior(loglik[:, : before + 1], plain)
    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    left, _, right = crosslab.ridge(_load(FIT))
    stable = np.zeros_like(posterior)
    stable[
        np.arange(side.size),
        np.abs(grid[None, :] - np.where(side == 1, right, left)[:, None]).argmin(axis=1),
    ] = 1.0
    light_bins = loglik[:, before + 1 : last + 1]
    light = crosslab.levels(inst.starts[before : last + 1], on)
    tables = {v: np.empty((side.size, G_GRID.size)) for v in VARIANTS}
    for j, g in enumerate(G_GRID):
        steps = crosslab.push_steps(grid, drift, sigma, float(g), light)
        tables["posterior"][:, j] = crosslab.light_loglik(posterior, light_bins, steps)
        tables["stable points"][:, j] = crosslab.light_loglik(stable, light_bins, steps)
    return {
        "session": sid,
        "trials": int(rows.size),
        "failure": "",
        "sigma": sigma,
        "transitions": int(light_bins.shape[0] * light_bins.shape[1]),
        "grid": np.broadcast_to(grid, posterior.shape).copy(),
        "posterior": posterior,
        "side": side,
        "tables": tables,
    }


def run_session(job: dict[str, Any]) -> dict[str, Any]:
    """One Chen session's runs: per variant and model, the light off, then on at each g."""
    sid, sigma = job["session"], job["sigma"]
    fit = _load(FIT)
    lo, hi = fit["pooled"]["range"]
    left, ridge, right = crosslab.ridge(fit)
    models = cs.models_from(fit["pooled"])
    config = load_config()
    seed = reading.seed_of("crosslab", sid, "v2/ball") % 2**63
    rng = np.random.default_rng(reading.seed_of("crosslab", sid, "v2/starts"))
    pick = rng.integers(0, job["side"].size, RUNS)
    cdf = job["posterior"][pick].cumsum(axis=1)
    point = np.minimum((cdf < rng.random(RUNS)[:, None]).sum(axis=1), cdf.shape[1] - 1)
    drawn = job["grid"][pick, point]
    side_b = np.where(rng.random(RUNS) < job["p_right"], 1, -1).astype(np.int8)
    starts = {
        "posterior": (np.clip(drawn, lo, hi), job["side"][pick]),
        "stable points": (np.where(side_b == 1, right, left), side_b),
    }
    row: dict[str, Any] = {"session": sid, "sigma": sigma}
    for variant, (start, side) in starts.items():
        for name in MODELS:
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
            row[f"{variant}/{name}/off"] = _share(engine, 0, 0.0)
            row[f"{variant}/{name}/on"] = [
                _share(engine, ss.SITE_CODES["both"], g) for g in job["engine_g"][variant]
            ]
    return row


def _share(engine: dict[str, Any], site: int, g: float) -> float:
    """The share of the engine's runs that end on the wrong side, at ``site`` and pull ``g``."""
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


def _interval(draws: Array) -> dict[str, Any]:
    lo, hi = (float(v) for v in np.percentile(draws, [2.5, 97.5]))
    return {"interval": [lo, hi], "width": hi - lo}


def pool(
    rows: list[dict[str, Any]], engine_g: dict[str, list[float]], g: dict[str, Any], tag: str
) -> dict[str, Any]:
    """Each variant and model's light-off share over resamples of the sessions ``rows``, and its
    light-on share over the same resamples paired with resampled g."""
    rng = np.random.default_rng(reading.seed_of("crosslab", "v2/pooled", tag))
    picks = rng.integers(0, len(rows), size=(RESAMPLES, len(rows)))
    out: dict[str, Any] = {}
    for variant in VARIANTS:
        gs, boot, best = np.asarray(engine_g[variant]), g[variant]["boot"], g[variant]["g"]
        for name in MODELS:
            off = np.array([r[f"{variant}/{name}/off"] for r in rows])
            on = np.array([r[f"{variant}/{name}/on"] for r in rows])
            at = np.array([[np.interp(x, gs, s) for s in on] for x in boot])  # resamples, sessions
            out[f"{variant}/{name}/off"] = {"mean": float(off.mean())} | _interval(
                off[picks].mean(axis=1)
            )
            out[f"{variant}/{name}/on"] = {
                "mean": float(np.mean([np.interp(best, gs, s) for s in on]))
            } | _interval(np.take_along_axis(at, picks, axis=1).mean(axis=1))
    return out


def fit_g(used: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, list[float]]]:
    """Each variant's g for every trial and over resamples of the trials, and the engine's g
    values spanning the resampled g."""
    g: dict[str, Any] = {}
    engine_g: dict[str, list[float]] = {}
    for variant in VARIANTS:
        table = np.concatenate([p["tables"][variant] for p in used])
        best = crosslab.best_g(table, G_GRID)
        seed = reading.seed_of("crosslab", "v2/g", variant)
        boot = crosslab.bootstrap_g(table, G_GRID, RESAMPLES, seed)
        spread = np.quantile(boot, np.linspace(0.0, 1.0, ENGINE_GS))
        engine_g[variant] = sorted({round(float(x), 6) for x in [*spread, best]})
        j = int(np.argmin(np.abs(G_GRID - best)))
        g[variant] = {
            "g": best,
            "interval": [float(v) for v in np.percentile(boot, [2.5, 97.5])],
            "at_bound": bool(best >= G_HIGH * 0.999 or boot.max() >= G_HIGH * 0.999),
            "log_likelihood": float(table[:, j].sum()),
            "log_likelihood_at_zero": float(table[:, 0].sum()),
            "boot": boot,
        }
        print(f"{variant}: g {best:.4f}, 95% {g[variant]['interval']}", flush=True)
    return g, engine_g


def judge(
    pooled: dict[str, Any], table2: list[dict[str, Any]]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The table's wrong side shares with their intervals, and each variant and model's gate and
    read against them."""
    wrong = {k: 1.0 - np.array([r[k] for r in table2]) / 100.0 for k in ("unperturbed", "0.3 mW")}
    rng = np.random.default_rng(reading.seed_of("crosslab", "v2/pooled", "table"))
    target: dict[str, Any] = {}
    for k, v in wrong.items():
        picks = rng.integers(0, v.size, size=(RESAMPLES, v.size))
        target[k] = {"mean": float(v.mean())} | _interval(v[picks].mean(axis=1))
    goal = target["0.3 mW"]["mean"]
    verdicts: dict[str, Any] = {}
    for variant in VARIANTS:
        verdicts[variant] = {}
        for name in MODELS:
            off, on = pooled[f"{variant}/{name}/off"], pooled[f"{variant}/{name}/on"]
            gate = bool(off["interval"][0] <= target["unperturbed"]["mean"] <= off["interval"][1])
            holds = bool(on["interval"][0] <= goal <= on["interval"][1])
            below = on["interval"][1] < goal
            verdicts[variant][name] = {
                "gate": gate,
                "prediction": gate,
                "holds_target": holds,
                "target_is": "inside" if holds else ("above" if below else "below"),
            }
    return target, verdicts


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if "--note" in sys.argv[1:]:
        rival = _load(RIVAL_G) if RIVAL_G.exists() else None
        write_note(_load(RECORD), rival, rebuilt=commit)
        return 0
    clock = time.time()
    fit = _load(FIT)
    lo, hi = fit["pooled"]["range"]
    left, ridge, right = crosslab.ridge(fit)
    paths = [str(p) for p in sorted((PROCESSED_ROOT / DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as workers:
        prepared = [p for p in workers.map(prepare, paths) if p is not None]
    used = [p for p in prepared if not p["failure"]]
    print(f"{len(prepared)} sessions, {len(used)} with a sigma", flush=True)
    g, engine_g = fit_g(used)
    grids = np.concatenate([p["grid"] for p in used])
    posterior = np.concatenate([p["posterior"] for p in used])
    sides = np.concatenate([p["side"] for p in used])
    wrong_mass = np.where(sides[:, None] == 1, grids < ridge, grids > ridge)
    p_right = {r["session"]: r["right"] / r["trials"] for r in _load(SIDES)["sessions"]}
    chen = [s for s in fit["sessions"] if not s["failure"]]
    jobs = [
        {
            "session": s["session"],
            "sigma": float(s["sigma"]),
            "p_right": p_right[s["session"]],
            "grid": grids,
            "posterior": posterior,
            "side": sides,
            "engine_g": engine_g,
        }
        for s in chen
    ]
    with ProcessPoolExecutor(max_workers=3) as workers:
        rows = list(workers.map(run_session, jobs))
    ratio = {s["session"]: float(s["ratio"]) for s in chen}
    for row in rows:
        row["ratio"] = ratio[row["session"]]
    pooled = pool(rows, engine_g, g, "all")
    pooled_unflagged = pool([r for r in rows if r["ratio"] <= FLAG_RATIO], engine_g, g, "unflagged")
    table2 = crosslab.table_two()
    target, verdicts = judge(pooled, table2)
    run = {
        "exploratory": True,
        "spec_version": 2,
        "commit": commit,
        "fit_commit": fit["commit"],
        "settings": {
            "runs": RUNS,
            "resamples": RESAMPLES,
            "dt_s": ss.DT_S,
            "range": [lo, hi],
            "stable": [left, right],
            "ridge": ridge,
            "g_grid": [0.0, 1e-3, G_HIGH, 301],
            "engine_g": engine_g,
            "flag_ratio": FLAG_RATIO,
        },
        "inagaki": [
            {k: p[k] for k in ("session", "trials", "failure")}
            | ({"sigma": p["sigma"], "transitions": p["transitions"]} if not p["failure"] else {})
            for p in prepared
        ],
        "g": {
            v: {k: x for k, x in d.items() if k != "boot"}
            | {
                "boot_quantiles": [
                    float(q) for q in np.quantile(d["boot"], [0.0, 0.025, 0.5, 0.975, 1.0])
                ]
            }
            for v, d in g.items()
        },
        "starts": {
            "trials": int(sides.size),
            "right": int(np.sum(sides == 1)),
            "left": int(np.sum(sides == -1)),
            "posterior_mass_wrong_side": float((posterior * wrong_mass).sum(axis=1).mean()),
            "posterior_sd": float(
                np.mean(
                    np.sqrt(
                        (posterior * grids**2).sum(axis=1) - (posterior * grids).sum(axis=1) ** 2
                    )
                )
            ),
            "p_right": [min(p_right.values()), max(p_right.values())],
        },
        "sessions": rows,
        "pooled": pooled,
        "pooled_unflagged": pooled_unflagged,
        "table": {"rows": table2, "wrong_side": target},
        "verdicts": verdicts,
        "seconds": round(time.time() - clock, 1),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    path = OUT / "runs" / "exploratory_prediction_v2.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    write_note(run)
    print(json.dumps({"verdicts": verdicts, "g": run["g"]}, default=float))
    return 0


def _pc(m: dict[str, Any]) -> str:
    a, b = m["interval"]
    return f"{100 * m['mean']:.2f}% ({100 * a:.2f} to {100 * b:.2f})"


def _status(d: dict[str, Any]) -> str:
    if not d["gate"]:
        return "not a prediction, the gate failed"
    return (
        "prediction, a hit" if d["holds_target"] else f"prediction, a miss, target {d['target_is']}"
    )


def write_note(
    run: dict[str, Any], rival: dict[str, Any] | None = None, rebuilt: str | None = None
) -> None:
    p, v, target, st = run["pooled"], run["verdicts"], run["table"]["wrong_side"], run["starts"]
    used = [s for s in run["inagaki"] if not s["failure"]]
    flagged = [r["session"] for r in run["sessions"] if r["ratio"] > run["settings"]["flag_ratio"]]
    control, goal = target["unperturbed"], target["0.3 mW"]

    def status(variant: str, name: str) -> str:
        d = v[variant][name]
        if name != "store" and d["gate"] and d["holds_target"]:
            later = (
                "read with its own g below" if rival else "not called a hit until its own g's run"
            )
            return f"holds the target under the store's g, {later}"
        return _status(d)

    def label(name: str) -> str:
        return name if name == "store" or rival is None else f"{name}, store's g"

    own = [] if rival is None else list(rival["verdicts"])
    rv: dict[str, Any] = rival if rival is not None else {}

    lines = [
        "# Exploratory: the cross-lab prediction under the spec's version 2",
        "",
        "Exploratory, not registered, and run once under version 2 of its spec "
        f"([{SPEC.name}](../../../{SPEC})), "
        "dated 26 October and recorded as D-169, which was written after version 1's run (#185) "
        "failed its light-off control (#186). It bears on no registered outcome. No trial of the "
        "v2 held-out list was read, and no Inagaki outcome entered any input. Built by "
        f"`scripts/bio/crosslab_prediction_v2_exploratory.py` at {run['commit'][:7]} from Chen's "
        f"fit record of {run['fit_commit'][:7]}, in {run['seconds']:.0f} s."
        + (
            ""
            if rival is None
            else " The rivals' rows with their own g come from "
            f"`scripts/bio/crosslab_rival_g_exploratory.py` at {rival['commit'][:7]}, in "
            f"{rival['seconds']:.0f} s (#190, D-170)"
            + (f", and the note was rebuilt at {rebuilt[:7]}." if rebuilt else ".")
        ),
        "",
        "## The table",
        "",
        f"The target is Supplementary Table 2's wrong side share, {_pc(goal)} at 0.3 mW and "
        f"{_pc(control)} unperturbed, over its {len(run['table']['rows'])} sessions with a value. "
        "The light-off control comes first and is a gate: a model's light-on share is a "
        f"prediction only if its light-off interval holds {100 * control['mean']:.2f}%. Each "
        "interval is the 95% percentile interval over 1,000 resamples of Chen's 58 sessions, "
        "and the light-on interval pairs each resample with a g refitted on a resample of "
        "Inagaki's trials, so it carries the uncertainty in g. Widths are in percentage points.",
        "",
        "| starts | model | light off, the gate | holds the control | light on | width | "
        "reported as |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {variant} | {label(name)} | {_pc(p[f'{variant}/{name}/off'])} | "
            f"{'yes' if v[variant][name]['gate'] else 'no'} | {_pc(p[f'{variant}/{name}/on'])} | "
            f"{100 * p[f'{variant}/{name}/on']['width']:.2f} | {status(variant, name)} |"
            for variant in VARIANTS
            for name in MODELS
        ],
        *[
            f"| {rv['variant']} | {name}, own g | {_pc(rv['pooled'][f'{name}/off'])} | "
            f"{'yes' if rv['verdicts'][name]['gate'] else 'no'} | "
            f"{_pc(rv['pooled'][f'{name}/on'])} | "
            f"{100 * rv['pooled'][f'{name}/on']['width']:.2f} | "
            f"{_status(rv['verdicts'][name])} |"
            for name in own
        ],
        "",
        "The rivals' rows marked store's g take the store's starts and push, so within a variant "
        "those rows differ only in the landscape."
        + (
            ""
            if rival is None
            else " The rows marked own g refit g with the rival's own drift, cue_driven's on each "
            "trial's instructed side, through the same filter from the same stable point states, "
            "and run the engine on the same draws, whose light-off shares they reproduce exactly."
        ),
        "",
        "## The push",
        "",
        "| starts | g (per second) | 95% interval over resampled trials | log-likelihood gain over "
        "no push |",
        "|---|---|---|---|",
        *[
            f"| {variant} | {d['g']:.3f} | {d['interval'][0]:.3f} to {d['interval'][1]:.3f} | "
            f"{d['log_likelihood'] - d['log_likelihood_at_zero']:,.1f} |"
            for variant, d in run["g"].items()
        ],
        *[
            f"| {rv['variant']}, {name}'s own | {d['g']:.3f} | {d['interval'][0]:.3f} to "
            f"{d['interval'][1]:.3f} | {d['log_likelihood'] - d['log_likelihood_at_zero']:,.1f} |"
            for name, d in rv.get("g", {}).items()
        ],
        "",
        f"Fitted on {st['trials']} fit-half 0.3 mW trials in {len(used)} Inagaki sessions with a "
        f"sigma, {sum(s['transitions'] for s in used):,} transitions under the light, on a grid of "
        "301 values of g from 0 to 200 refined by a parabola. "
        + (
            "A fit reached the grid's bound."
            if any(d["at_bound"] for d in run["g"].values())
            else "No fit reached the grid's bound."
        ),
        "",
        "## The starts",
        "",
        "The posteriors at the light's onset hold on average "
        f"{100 * st['posterior_mass_wrong_side']:.2f}% "
        f"of their mass on the wrong side of {run['settings']['ridge']:.3f}, against version 1's "
        f"39.21% of single-bin starts, with a mean posterior standard deviation of "
        f"{st['posterior_sd']:.3f} in the rescaled units. The stable point variant starts each "
        f"run at {run['settings']['stable'][0]:.3f} or {run['settings']['stable'][1]:.3f}, with a "
        "share of "
        f"right sides from {100 * st['p_right'][0]:.1f}% to {100 * st['p_right'][1]:.1f}% over "
        "Chen's sessions.",
        "",
        "## Without the ratio-flagged session, a sensitivity",
        "",
        "Outside the gate and the hit, as D-119 reports a flagged session's figures. The ratio "
        f"flag marks {', '.join(flagged) if flagged else 'no session'}.",
        "",
        "| starts | model | light off | light on |",
        "|---|---|---|---|",
        *[
            f"| {variant} | {label(name)} | "
            f"{_pc(run['pooled_unflagged'][f'{variant}/{name}/off'])} | "
            f"{_pc(run['pooled_unflagged'][f'{variant}/{name}/on'])} |"
            for variant in VARIANTS
            for name in MODELS
        ],
        *[
            f"| {rv['variant']} | {name}, own g | "
            f"{_pc(rv['pooled_unflagged'][f'{name}/off'])} | "
            f"{_pc(rv['pooled_unflagged'][f'{name}/on'])} |"
            for name in own
        ],
        "",
        *(
            []
            if rival is None
            else [
                "## Proposals, not findings",
                "",
                "Two proposals of Aarushi's, recorded on 26 October (D-170) and not tested here.",
                "",
                "1. The posterior starts show the plan is not in its well at Inagaki's light "
                "onset: the posteriors hold "
                f"{100 * st['posterior_mass_wrong_side']:.2f}% of their mass on the wrong side of "
                f"{run['settings']['ridge']:.3f} there. That is consistent with T-T20, where "
                "Inagaki's undisturbed selectivity at the delay's start is 0.74 of its late mean "
                "and rises to it over the delay.",
                "2. The store's miss is consistent with Chen's landscape being read at a "
                "shallower depth than Inagaki's push meets, which Finkelstein's data can test. "
                "The cue-set landscape hits this target, and in Chen's reversed-task secondary, "
                "which is descriptive, its cue-indexed version trails the lick-indexed one by "
                "958, and the two results are set beside each other without a verdict.",
                "",
            ]
        ),
    ]
    (OUT / "exploratory_prediction_v2.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
