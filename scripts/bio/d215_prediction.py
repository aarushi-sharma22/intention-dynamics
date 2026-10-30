"""D-215: the engine's registered prediction of Finkelstein's flip shares by onset on the score
half (`docs/bio/2026-10-30_d215_finkelstein_prediction_spec.md`).

The engine is Chen's fitted store for the landscape's shape, each Finkelstein session's own read
sigma (D-184), the input channel's gain falling through the delay to 1/10 with mean 1 (D-185) and a
push per pulse set from the fit half's displacement under D-206's rule (``engine.distractor``). The
sessions are the 49 ALM sessions with a sigma in the Finkelstein fit, each read through the lock,
whose list hash is checked first. Stages, in the spec's order:

- push: on the fit half, positions only, each distractor trial's decoded displacement in the bin
  100 ms after its pulse ends, against the plain drift trials of its side, and the engine's at
  every force, from the trial's posterior starts with and without the pulse. F fits the eight
  cells, onset, pulse and side, by least squares, every cell counted once, with 1,000 refits on
  resamples of the fit-half trials (D-169).
- gate: the light-off gate on the plain lick-left drift trials, whose outcomes the lock does not
  hold, no pulse, starts drawn at each onset's time. It holds when the plain lick-left trials'
  observed right-lick share lies inside the predicted share's 95% interval over 1,000 resamples of
  sessions at both onsets.
- predict: only if the gate holds and the width is recorded (``run_toy_finkelstein.py
  d215-width``). The score half's lick-left distractor trials, positions only, each started from
  its own posterior at its pulse's onset, at F and at the spread of the refitted F, with the
  constant-gain engine at F beside. The share by onset, Full and Mini pooled, with its 95%
  interval over 1,000 joint resamples of the sessions and the refitted F. No outcome is read.

Each stage writes reports/bio/d215/runs/{stage}.json.gz, and every stage rewrites
reports/bio/d215/prediction.md from the records there. ``--limit`` runs the first sessions alone, a
timed pilot, and writes nothing.

    caffeinate -i uv run python scripts/bio/d215_prediction.py push
    caffeinate -i uv run python scripts/bio/d215_prediction.py gate
    caffeinate -i uv run python scripts/bio/run_toy_finkelstein.py d215-width
    caffeinate -i uv run python scripts/bio/d215_prediction.py predict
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

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import distractor as dx
from intention.bio.fit import chen_scoring as cs
from intention.bio.fit import crosslab, d215, reading

Array = np.ndarray
OUT = REPO_ROOT / "reports" / "bio" / "d215"
RUNS = OUT / "runs"
CHEN_FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
FINKELSTEIN_FIT = (
    REPO_ROOT / "reports" / "bio" / "finkelstein_fit" / "runs" / "finkelstein_fit.json.gz"
)
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "finkelstein_nuisance.json.gz"
WIDTH = REPO_ROOT / "reports" / "toy" / "runs" / "toy_finkelstein_d215_width.json.gz"
RESAMPLES, SEED = 1000, 20261030
SPREAD = 9  # forces across the refitted F's range the prediction is run at, beside F itself
GROUPS = ("early", "late", "early Full", "early Mini", "late Full", "late Mini")


def _gz(path: Any) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


@cache
def drift() -> dx.Drift:
    """Chen's fitted store, the landscape's shape, reflecting at its range, read at its hill."""
    fit = _gz(CHEN_FIT)
    lo, hi = fit["pooled"]["range"]
    _, ridge, _ = crosslab.ridge(fit)
    store = cs.models_from(fit["pooled"])["store"]
    return dx.Drift.tabulate(lambda z: store.drift(z, 0), float(lo), float(hi), ridge)


def sessions() -> list[str]:
    return [s["session"] for s in _gz(FINKELSTEIN_FIT)["sessions"] if not s["failure"]]


def _bundle(sid: str, parts: tuple[str, ...]) -> dx.Bundle | str:
    s = read_session(PROCESSED_ROOT / d215.DATASET / f"{sid}.npz")
    if not lock.in_alm(s):
        return "not an ALM session"
    latency = next(
        r.get("lick_latency_s") for r in _gz(NUISANCE)["sessions"] if r["session"] == sid
    )
    if latency is None:
        return "no first-lick latency"
    return d215.bundle(s, lock.listed(d215.DATASET, sid), float(latency), parts=parts)


def _rng(sid: str, tag: str) -> np.random.Generator:
    return np.random.default_rng(reading.seed_of(d215.DATASET, sid, f"d215 {tag}"))


def _push_job(sid: str) -> dict[str, Any]:
    b = _bundle(sid, ("fit",))
    if isinstance(b, str):
        return {"session": sid, "failure": b}
    table = dx.force_table(b, drift(), _rng(sid, "push"))
    return {
        "session": sid, "failure": "", "sigma": b.sigma, "mini": b.mini,
        "codes": b.fit_codes.tolist(), "side": b.fit_side.tolist(),
        "real": np.round(b.fit_displacement, 6).tolist(), "table": np.round(table, 6).tolist(),
    }  # fmt: skip


def _gate_job(sid: str) -> dict[str, Any]:
    b = _bundle(sid, ("plain",))
    if isinstance(b, str):
        return {"session": sid, "failure": b}
    got = dx.gate_table(b, drift(), _rng(sid, "gate"))
    return {
        "session": sid, "failure": "", "weight": b.plain_weight.tolist(),
        "right": b.plain_right, "total": b.plain_total,
        **{onset: v.tolist() for onset, v in got.items()},
    }  # fmt: skip


def _predict_job(job: tuple[str, list[float], float]) -> dict[str, Any]:
    sid, forces, force = job
    b = _bundle(sid, ("score",))
    if isinstance(b, str):
        return {"session": sid, "failure": b}
    rng = _rng(sid, "predict")
    gate = dx.predict_table(b, drift(), np.asarray(forces), dx.GAIN_RATIO, rng)
    neither = dx.predict_table(b, drift(), np.array([force]), 1.0, rng)[:, 0]
    return {
        "session": sid, "failure": "", "codes": b.score_codes.tolist(),
        "gate": gate.tolist(), "neither": neither.tolist(),
    }  # fmt: skip


def _ci(x: Any) -> list[float]:
    lo, hi = np.percentile(np.asarray(x, dtype=float), [2.5, 97.5])
    return [float(lo), float(hi)]


def pool_push(got: list[dict[str, Any]]) -> dict[str, Any]:
    ok = [g for g in got if not g["failure"]]
    real = np.concatenate([np.asarray(g["real"], dtype=float) for g in ok])
    table = np.concatenate([np.asarray(g["table"], dtype=float).reshape(-1, dx.FORCES.size)
                            for g in ok])  # fmt: skip
    cell = dx.cells(np.concatenate([np.asarray(g["codes"], dtype=np.int8) for g in ok]),
                    np.concatenate([np.asarray(g["side"], dtype=np.int8) for g in ok]))  # fmt: skip
    keep = np.isfinite(real) & np.isfinite(table).all(axis=1)
    real, table, cell = real[keep], table[keep], cell[keep]
    force = dx.best_force(real, table, cell)
    rng = np.random.default_rng(SEED)
    n = real.size
    boot = [
        dx.best_force(
            real, table, cell, np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        )
        for _ in range(RESAMPLES)
    ]
    return {
        "sessions": len(ok), "trials": int(n), "force": force, "interval": _ci(boot),
        "boot": boot, "cells": dx.cell_means(real, table, cell, force),
    }  # fmt: skip


def pool_gate(got: list[dict[str, Any]]) -> dict[str, Any]:
    ok = [g for g in got if not g["failure"] and g["weight"]]
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
    observed = sum(g["right"] for g in ok) / sum(g["total"] for g in ok)
    out: dict[str, Any] = {"sessions": len(ok), "observed": observed,
                           "plain_trials": sum(g["total"] for g in ok)}  # fmt: skip
    for onset in ("early", "late"):
        num = np.array([np.dot(g["weight"], g[onset]) for g in ok])
        den = np.array([np.sum(g["weight"]) for g in ok])
        boot = [float(num[d].sum() / den[d].sum()) for d in draws]
        lo, hi = _ci(boot)
        out[onset] = {"predicted": float(num.sum() / den.sum()), "interval": [lo, hi],
                      "holds": bool(lo <= observed <= hi)}  # fmt: skip
    out["holds"] = bool(out["early"]["holds"] and out["late"]["holds"])
    return out


def pool_predict(
    got: list[dict[str, Any]], forces: Array, boot_f: Array, force: float
) -> dict[str, Any]:
    ok = [g for g in got if not g["failure"] and g["codes"]]
    at = int(np.argmin(np.abs(forces - force)))
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
    groups = {"early": (1, 2), "late": (3, 4), "early Full": (1,), "early Mini": (2,),
              "late Full": (3,), "late Mini": (4,)}  # fmt: skip
    tables = [(np.asarray(g["codes"]), np.asarray(g["gate"], dtype=float),
               np.asarray(g["neither"], dtype=float)) for g in ok]  # fmt: skip

    def share(picks: Any, f: float | None, group: tuple[int, ...]) -> float:
        num = den = 0.0
        for i in picks:
            codes, gate, _ = tables[i]
            mine = np.isin(codes, group)
            if not mine.any():
                continue
            rows = gate[mine]
            p = rows[:, at] if f is None else np.array([np.interp(f, forces, r) for r in rows])
            num, den = num + p.sum(), den + mine.sum()
        return num / den if den else float("nan")

    out: dict[str, Any] = {"sessions": len(ok), "forces": forces.tolist()}
    for name, group in groups.items():
        trials = int(sum(np.isin(c, group).sum() for c, _, _ in tables))
        neither = sum(n[np.isin(c, group)].sum() for c, _, n in tables) / max(trials, 1)
        boot = [share(d, float(boot_f[b]), group) for b, d in enumerate(draws)]
        out[name] = {"trials": trials, "predicted": share(range(len(ok)), None, group),
                     "interval": _ci(boot), "neither": float(neither)}  # fmt: skip
    fall = [share(d, float(boot_f[b]), (1, 2)) - share(d, float(boot_f[b]), (3, 4))
            for b, d in enumerate(draws)]  # fmt: skip
    out["fall"] = {"predicted": out["early"]["predicted"] - out["late"]["predicted"],
                   "interval": _ci(fall)}  # fmt: skip
    return out


def write(stage: str, payload: dict[str, Any], commit: str) -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUNS / f"{stage}.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps({"commit": commit, **payload}) + "\n")


def read(stage: str) -> dict[str, Any] | None:
    path = RUNS / f"{stage}.json.gz"
    return _gz(path) if path.exists() else None


def _failed(got: list[dict[str, Any]]) -> dict[str, str]:
    return {g["session"]: g["failure"] for g in got if g["failure"]}


def run_stage(stage: str, sids: list[str]) -> dict[str, Any] | str:
    """The stage's record, or why it does not run."""
    if stage == "push":
        with ProcessPoolExecutor(max_workers=3) as pool:
            got = list(pool.map(_push_job, sids))
        return {"pooled": pool_push(got), "failed": _failed(got), "per_session": got}
    if stage == "gate":
        with ProcessPoolExecutor(max_workers=3) as pool:
            got = list(pool.map(_gate_job, sids))
        return {"pooled": pool_gate(got), "failed": _failed(got), "per_session": got}
    gate, push = read("gate"), read("push")
    if gate is None or push is None or not WIDTH.exists():
        return "the push, the gate and the width come first"
    if not gate["pooled"]["holds"]:
        return "the light-off gate failed, so the row reads not a prediction and nothing runs"
    force = float(push["pooled"]["force"])
    boot_f = np.asarray(push["pooled"]["boot"], dtype=float)
    spread = np.percentile(boot_f, np.linspace(0, 100, SPREAD))
    forces = np.unique(np.concatenate([[force], spread]))
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(_predict_job, [(s, forces.tolist(), force) for s in sids]))
    pooled = pool_predict(got, forces, boot_f, force)
    return {"pooled": pooled, "failed": _failed(got), "per_session": got}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("push", "gate", "predict", "note"))
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    commit = git_commit(REPO_ROOT)
    problem = ""
    if not args.limit and (commit.endswith("-dirty") or commit == "unknown"):
        problem = f"the tree is not clean ({commit})"
    elif lock.sha256(lock.FINKELSTEIN_LIST_FILE) != lock.recorded_finkelstein_sha256():
        problem = "the Finkelstein list's hash differs from D-188's"
    if problem:
        print(problem)
        return 1
    if args.stage == "note":
        write_note()
        return 0
    started = time.time()
    result = run_stage(args.stage, sessions()[: args.limit or None])
    if isinstance(result, str):
        print(result)
        return 1
    result["seconds"] = round(time.time() - started, 1)
    summary = {k: v for k, v in result["pooled"].items() if k not in ("boot", "forces")}
    print(
        json.dumps({"seconds": result["seconds"], "failed": result["failed"], **summary}, indent=1)
    )
    if not args.limit:
        write(args.stage, result, commit)
        write_note()
    return 0


def _pc(x: float) -> str:
    return f"{100 * x:.1f}%"


def write_note() -> None:
    lines = ["# D-215: the engine's prediction of Finkelstein's flip shares by onset", "",
             "Registered (D-215), run under its spec, "
             "`docs/bio/2026-10-30_d215_finkelstein_prediction_spec.md`, by "
             "`scripts/bio/d215_prediction.py`. Chen's fitted store gives the landscape's shape, "
             "each Finkelstein session's read sigma the noise, and the input channel's gain falls "
             "through the delay to 1/10 with mean 1. No score-half outcome has been read.",
             ""]  # fmt: skip
    push = read("push")
    if push is not None:
        p = push["pooled"]
        lines += [f"## The push, at {push['commit'][:7]}", "",
                  f"On the fit half, positions only, {p['trials']:,} distractor trials in "
                  f"{p['sessions']} sessions. F, the force on a Full pulse at gain 1, is "
                  f"{p['force']:+.3f} per second ({p['interval'][0]:+.3f} to "
                  f"{p['interval'][1]:+.3f} over 1,000 refits on resampled trials). Each cell's "
                  "mean displacement in the bin 100 ms after the pulse ends, decoded against the "
                  "plain drift trials of its side, beside the engine's at F:", "",
                  "| onset | pulse | instructed | trials | decoded | engine at F |",
                  "|---|---|---|---|---|---|",
                  *[f"| {c['onset']} | {c['pulse']} | {c['side']} | {c['trials']} | "
                    f"{c['real']:+.3f} | {c['engine']:+.3f} |" for c in p["cells"]],
                  "", f"Sessions without a bundle: {push['failed'] or 'none'}.", ""]  # fmt: skip
    gate = read("gate")
    if gate is not None:
        g = gate["pooled"]
        lines += [f"## The light-off gate, at {gate['commit'][:7]}", "",
                  f"On the plain lick-left drift trials of {g['sessions']} sessions, no pulse. The "
                  f"observed right-lick share over their {g['plain_trials']:,} plain lick-left "
                  f"trials with a response is {_pc(g['observed'])}.", "",
                  "| starts drawn at | predicted | 95% interval | holds the observed share |",
                  "|---|---|---|---|",
                  *[f"| the {o} onset's time | {_pc(g[o]['predicted'])} | "
                    f"{_pc(g[o]['interval'][0])} to {_pc(g[o]['interval'][1])} | "
                    f"{'yes' if g[o]['holds'] else 'no'} |" for o in ("early", "late")],
                  "", "The gate " + ("holds." if g["holds"] else "fails, so the row reads not a "
                  "prediction, with this table as the reason, and the prediction does not run."),
                  ""]  # fmt: skip
    if WIDTH.exists():
        w = _gz(WIDTH)
        w = w.get("payload", w)
        lines += [f"## The width, on the toy, at {str(w.get('commit', ''))[:7]}", "",
                  f"W, twice the gap between the gate engine and the constant-gain engine on the "
                  f"toy twins at this dataset's size and push: early {100 * w['W']['early']:.1f} "
                  f"points, late {100 * w['W']['late']:.1f} points "
                  "(`reports/toy/toy_finkelstein_d215_width.md`).", ""]  # fmt: skip
    pred = read("predict")
    if pred is not None:
        q = pred["pooled"]
        lines += [f"## The prediction, at {pred['commit'][:7]}", "",
                  f"The score half's lick-left distractor trials of {q['sessions']} sessions, each "
                  "started from its own posterior at its pulse's onset, positions only.", "",
                  "| onset | trials | predicted share of right licks | 95% interval | width | "
                  "constant-gain engine |", "|---|---|---|---|---|---|",
                  *[f"| {k} | {q[k]['trials']} | {_pc(q[k]['predicted'])} | "
                    f"{_pc(q[k]['interval'][0])} to {_pc(q[k]['interval'][1])} | "
                    f"{100 * (q[k]['interval'][1] - q[k]['interval'][0]):.1f} points | "
                    f"{_pc(q[k]['neither'])} |"
                    for k in GROUPS],
                  "", "The predicted fall from early to late is "
                  f"{100 * q['fall']['predicted']:+.1f} "
                  f"points ({100 * q['fall']['interval'][0]:+.1f} to "
                  f"{100 * q['fall']['interval'][1]:+.1f}).", ""]  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "prediction.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
