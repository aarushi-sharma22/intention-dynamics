"""The two-axis toy's stage 1, its first test: does the one-line read inflate through a (D-235,
D-236, D-239)? Nothing here is a result about mice.

On the 58 two-axis twins of Chen's standard-task sessions (``intention.bio.toy.two_axis``), their
undisturbed trials only, with each twin's true sigma of c its session's read sigma times D-239's
factor, 0.451, so that the store's lifetime is the one Inagaki's within-session slope implies.
Stages, each writing its run file under reports/toy/runs/:

- knobs: each twin's R knob, so that its one-line R is its session's, with a at scale 1.
- scale: one shared scale on a, by bisection, so that the twins' median fluctuation variance of a,
  read from their spikes by step 1's estimator, over twins and hemispheres, is the sessions'.
- knobs2: each twin's R knob again at that scale.
- inflation: each twin read by the one-line instrument with a on, and beside it the reference, the
  same twin with a off and its true sigma its session's read sigma, which is Chen's read in the
  toy's own units. The test passes when the reference's pooled read sigma lies inside the 95%
  interval of the twins' pooled read sigma with a on over 1,000 resamples of twins, the read sigma
  pooled as the root of the mean square weighted by drift trials. The note gives beside it a's
  process and the share of the one-line steps a accounts for, read from the twins' spikes as step 1
  reads Chen's, against the sessions'.

Writes reports/toy/toy_two_axis_stage1.md and the stages' run files.

    caffeinate -i uv run python scripts/bio/run_toy_two_axis.py knobs
    caffeinate -i uv run python scripts/bio/run_toy_two_axis.py scale
    caffeinate -i uv run python scripts/bio/run_toy_two_axis.py knobs2
    caffeinate -i uv run python scripts/bio/run_toy_two_axis.py inflation
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import two_axis as ta
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins

RUNS = REPO_ROOT / "reports" / "toy" / "runs"
OUT = REPO_ROOT / "reports" / "toy" / "toy_two_axis_stage1.md"
RESAMPLES, SEED = 1000, 20261031
SCALE_STEPS = 8


def _path(stage: str) -> Path:
    return RUNS / f"toy_two_axis_{stage}.json.gz"


def _save(stage: str, data: dict[str, Any]) -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    with gzip.open(_path(stage), "wt", encoding="utf-8") as fh:
        json.dump(data, fh)


def _load(stage: str) -> dict[str, Any]:
    with gzip.open(_path(stage), "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def twins() -> list[v2_twins.Twin]:
    acts = ta.activities()
    return [t for t in v2_twins.load()[0] if t.standard and t.session in acts]


def _knob(job: tuple[v2_twins.Twin, float]) -> dict[str, Any]:
    twin, scale = job
    act = ta.activities()[twin.session]
    cfg = fk.config()
    true = twin.sigma * ta.factor()

    def measure(lam: float) -> float | None:
        got = ta.undisturbed(twin, act, cfg, lam=lam, scale=scale, true_sigma=true)
        if isinstance(got, str) or not np.isfinite(got.reading["R"]) or got.reading["R"] <= 0:
            return None
        return float(got.reading["R"])

    lam, reached, tried = ss.calibrate(measure, twin.R)
    return {"session": twin.session, "lam": lam, "R": reached, "target": twin.R, "tried": tried}


def _read(job: tuple[v2_twins.Twin, float, float, float]) -> dict[str, Any]:
    twin, lam, scale, true = job
    got = ta.undisturbed(twin, ta.activities()[twin.session], fk.config(), lam=lam, scale=scale,
                         true_sigma=true)  # fmt: skip
    if isinstance(got, str):
        return {"session": twin.session, "failure": got}
    return {"session": twin.session, "failure": "", "reading": got.reading,
            "activity": got.activity, "loading": got.loading,
            "drift_trials": got.drift_trials}  # fmt: skip


def _fluctuations(rows: list[dict[str, Any]]) -> list[float]:
    return [v["fluctuation"] for r in rows if not r["failure"] for v in r["activity"].values()
            if v is not None]  # fmt: skip


def knobs(scale: float) -> dict[str, Any]:
    ts = twins()
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(_knob, [(t, scale) for t in ts]))
    return {"scale": scale, "twins": got}


def scale_stage(knob: dict[str, Any]) -> dict[str, Any]:
    ts = twins()
    lam = {k["session"]: k["lam"] for k in knob["twins"]}
    real = ta.activities()
    target = float(np.median([v for a in real.values() for v in a.fluctuation.values()]))
    lo, hi = np.log(0.3), np.log(30.0)
    tried = []
    for _ in range(SCALE_STEPS):
        s = float(np.exp((lo + hi) / 2))
        jobs = [(t, lam[t.session], s, t.sigma * ta.factor()) for t in ts]
        with ProcessPoolExecutor(max_workers=3) as pool:
            rows = list(pool.map(_read, jobs))
        got = float(np.median(_fluctuations(rows)))
        tried.append({"scale": s, "median_fluctuation": got})
        if got > target:
            hi = np.log(s)
        else:
            lo = np.log(s)
    best = min(tried, key=lambda x: abs(np.log(x["median_fluctuation"] / target)))
    return {"target": target, "tried": tried, "scale": best["scale"]}


def _pooled(sig: np.ndarray, w: np.ndarray) -> float:
    return float(np.sqrt(np.sum(w * sig**2) / np.sum(w)))


def inflation(knob: dict[str, Any], scale: float) -> dict[str, Any]:
    ts = twins()
    lam = {k["session"]: k["lam"] for k in knob["twins"]}
    on = [(t, lam[t.session], scale, t.sigma * ta.factor()) for t in ts]
    ref = [(t, lam[t.session], 0.0, t.sigma) for t in ts]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows_on = list(pool.map(_read, on))
        rows_ref = list(pool.map(_read, ref))
    keep = [i for i in range(len(ts)) if not rows_on[i]["failure"] and not rows_ref[i]["failure"]
            and rows_on[i]["reading"]["sigma"] and rows_ref[i]["reading"]["sigma"]]  # fmt: skip
    s_on = np.array([rows_on[i]["reading"]["sigma"] for i in keep])
    s_ref = np.array([rows_ref[i]["reading"]["sigma"] for i in keep])
    w = np.array([rows_on[i]["drift_trials"] for i in keep], dtype=float)
    draws = np.random.default_rng(SEED).integers(0, len(keep), size=(RESAMPLES, len(keep)))
    boot_on = np.array([_pooled(s_on[d], w[d]) for d in draws])
    boot_ref = np.array([_pooled(s_ref[d], w[d]) for d in draws])
    lo, hi = np.percentile(boot_on, [2.5, 97.5])
    ref_pooled = _pooled(s_ref, w)
    return {
        "scale": scale, "kept": len(keep), "on": rows_on, "reference": rows_ref,
        "pooled_on": _pooled(s_on, w), "pooled_on_interval": [float(lo), float(hi)],
        "pooled_reference": ref_pooled,
        "pooled_reference_interval": np.percentile(boot_ref, [2.5, 97.5]).tolist(),
        "median_on": float(np.median(s_on)), "median_reference": float(np.median(s_ref)),
        "pooled_true": _pooled(np.array([ts[i].sigma * ta.factor() for i in keep]), w),
        "passes": bool(lo <= ref_pooled <= hi),
    }  # fmt: skip


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("knobs", "scale", "knobs2", "inflation"))
    args = parser.parse_args()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    if args.stage == "knobs":
        out = knobs(1.0)
    elif args.stage == "scale":
        out = scale_stage(_load("knobs"))
    elif args.stage == "knobs2":
        out = knobs(float(_load("scale")["scale"]))
    else:
        out = inflation(_load("knobs2"), float(_load("scale")["scale"]))
    out |= {"commit": commit, "seconds": time.time() - start}
    _save(args.stage, out)
    if args.stage == "inflation":
        lines = note(out)
        OUT.write_text("\n".join(lines), encoding="utf-8")
        print("\n".join(lines))
    else:
        print(json.dumps({k: v for k, v in out.items() if k not in ("twins",)}, default=str)[:2000])
    return 0


def _q(x: list[float]) -> str:
    v = np.asarray([y for y in x if y is not None and np.isfinite(y)], dtype=float)
    if v.size == 0:
        return "none"
    lo, mid, hi = np.percentile(v, [25, 50, 75])
    return f"{mid:.3g} ({lo:.3g} to {hi:.3g})"


def note(r: dict[str, Any]) -> list[str]:
    real = ta.activities()
    on = [x for x in r["on"] if not x["failure"]]
    sessions = {x["session"] for x in on}
    with gzip.open(ta.ACTIVITY, "rt", encoding="utf-8") as fh:
        real_rows = [g for g in json.load(fh)["sessions"]
                     if g["session"] in sessions and "loading" in g]  # fmt: skip
    proc = [v for x in on for v in x["activity"].values() if v is not None]
    rp = [real[s] for s in sessions if s in real]
    knob = _load("knobs2")
    reached = [k["R"] / k["target"] for k in knob["twins"] if k["R"]]
    verdict = "passes" if r["passes"] else "fails"
    return [
        "# The two-axis toy, stage 1's first test: does the one-line read inflate through a?",
        "",
        f"Built by `scripts/bio/run_toy_two_axis.py` at {r['commit'][:7]} under D-235, D-236 and "
        f"D-239, on {r['kept']} of the 58 two-axis twins of Chen's standard-task sessions, their "
        "undisturbed trials only. Nothing here is a result about mice. Each twin's true sigma of c "
        f"is its session's read sigma times {ta.factor():.3f}, a is at the shared scale "
        f"{r['scale']:.3g}, and each twin's R knob brings its one-line R to its session's, the "
        f"reached R over the target {_q(reached)} over twins. The reference is each twin with a "
        "off and its true sigma its session's read sigma, Chen's read in the toy's own units.",
        "",
        "| read | pooled read sigma | 95% interval over twins | median |",
        "|---|---|---|---|",
        f"| true sigma of c | {r['pooled_true']:.3f} | | |",
        f"| one-line, a on, true sigma at the factor | {r['pooled_on']:.3f} | "
        f"{r['pooled_on_interval'][0]:.3f} to {r['pooled_on_interval'][1]:.3f} | "
        f"{r['median_on']:.3f} |",
        f"| reference, a off, true sigma the read sigma | {r['pooled_reference']:.3f} | "
        f"{r['pooled_reference_interval'][0]:.3f} to {r['pooled_reference_interval'][1]:.3f} | "
        f"{r['median_reference']:.3f} |",
        "",
        f"The test {verdict}: the reference's pooled read sigma "
        f"{'lies inside' if r['passes'] else 'lies outside'} the 95% interval of the twins' pooled "
        "read with a on.",
        "",
        "## a in the twins against a in Chen's sessions",
        "",
        "Read from the twins' spikes by step 1's estimator, median over twins and hemispheres with "
        "the quartiles, beside the same over Chen's sessions.",
        "",
        "| quantity | twins | Chen |",
        "|---|---|---|",
        f"| white variance | {_q([p['white'] for p in proc])} | "
        f"{_q([a.white[h] for a in rp for h in ta.HEMISPHERES])} |",
        f"| fluctuation's variance | {_q([p['fluctuation'] for p in proc])} | "
        f"{_q([a.fluctuation[h] for a in rp for h in ta.HEMISPHERES])} |",
        f"| time constant (s) | {_q([p['tau_s'] for p in proc])} | "
        f"{_q([a.tau_s[h] for a in rp for h in ta.HEMISPHERES])} |",
        f"| trial offset's variance | {_q([p['offset'] for p in proc])} | "
        f"{_q([a.offset[h] for a in rp for h in ta.HEMISPHERES])} |",
        *[f"| share of the one-line steps, lag {k + 1} | "
          f"{_q([x['loading'][k] for x in on if x['loading']])} | "
          f"{_q([g['loading']['steps_by_lag'][k] for g in real_rows])} |" for k in (0, 3, 7)],
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
