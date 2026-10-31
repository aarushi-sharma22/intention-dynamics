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
OUT_MATCHED = REPO_ROOT / "reports" / "toy" / "toy_two_axis_stage1_matched.md"
RESAMPLES, SEED = 1000, 20261031
SCALE_STEPS = 8
#: The cells' mean gain on a, the spread held at ``ta.GAIN_SPREAD`` (D-240). Toy settings.
GAIN_MEANS = (1.0, 0.5, 0.25, 0.125)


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


def _knob(job: tuple[v2_twins.Twin, float, float]) -> dict[str, Any]:
    twin, scale, mean = job
    act = ta.activities()[twin.session]
    cfg = fk.config()
    true = twin.sigma * ta.factor()

    def measure(lam: float) -> float | None:
        got = ta.undisturbed(twin, act, cfg, lam=lam, scale=scale, true_sigma=true,
                             gain_mean=mean)  # fmt: skip
        if isinstance(got, str) or not np.isfinite(got.reading["R"]) or got.reading["R"] <= 0:
            return None
        return float(got.reading["R"])

    lam, reached, tried = ss.calibrate(measure, twin.R)
    return {"session": twin.session, "lam": lam, "R": reached, "target": twin.R, "tried": tried}


def _read(job: tuple[v2_twins.Twin, float, float, float, float]) -> dict[str, Any]:
    twin, lam, scale, true, mean = job
    got = ta.undisturbed(twin, ta.activities()[twin.session], fk.config(), lam=lam, scale=scale,
                         true_sigma=true, gain_mean=mean)  # fmt: skip
    if isinstance(got, str):
        return {"session": twin.session, "failure": got}
    return {"session": twin.session, "failure": "", "reading": got.reading,
            "activity": got.activity, "loading": got.loading,
            "drift_trials": got.drift_trials}  # fmt: skip


def _fluctuations(rows: list[dict[str, Any]]) -> list[float]:
    return [v["fluctuation"] for r in rows if not r["failure"] for v in r["activity"].values()
            if v is not None]  # fmt: skip


def knobs(scale: float, mean: float = 1.0) -> dict[str, Any]:
    ts = twins()
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(_knob, [(t, scale, mean) for t in ts]))
    return {"scale": scale, "gain_mean": mean, "twins": got}


def scale_stage(
    knob: dict[str, Any], mean: float = 1.0, steps: int = SCALE_STEPS
) -> dict[str, Any]:
    ts = twins()
    lam = {k["session"]: k["lam"] for k in knob["twins"]}
    real = ta.activities()
    target = float(np.median([v for a in real.values() for v in a.fluctuation.values()]))
    lo, hi = np.log(0.3), np.log(30.0)
    tried = []
    for _ in range(steps):
        s = float(np.exp((lo + hi) / 2))
        jobs = [(t, lam[t.session], s, t.sigma * ta.factor(), mean) for t in ts]
        with ProcessPoolExecutor(max_workers=3) as pool:
            rows = list(pool.map(_read, jobs))
        got = float(np.median(_fluctuations(rows)))
        lag8 = [r["loading"][7] for r in rows if not r["failure"] and r["loading"]]
        tried.append({"scale": s, "median_fluctuation": got,
                      "median_loading_lag8": float(np.median(lag8))})  # fmt: skip
        if got > target:
            hi = np.log(s)
        else:
            lo = np.log(s)
    best = min(tried, key=lambda x: abs(np.log(x["median_fluctuation"] / target)))
    return {"target": target, "tried": tried, "scale": best["scale"], "gain_mean": mean,
            "median_loading_lag8": best["median_loading_lag8"]}  # fmt: skip


def loading_stage(knob: dict[str, Any]) -> dict[str, Any]:
    """For each mean gain, the scale that keeps a's median fluctuation at Chen's, and the twins'
    median share of the one-line steps a accounts for at lag 8 there. The mean gain whose share
    comes nearest Chen's median, on a log scale, is taken."""
    with gzip.open(ta.ACTIVITY, "rt", encoding="utf-8") as fh:
        real = [g["loading"]["steps_by_lag"][7] for g in json.load(fh)["sessions"]
                if "loading" in g]  # fmt: skip
    target = float(np.median(real))
    grid = [scale_stage(knob, m, steps=6) for m in GAIN_MEANS]
    best = min(grid, key=lambda g: abs(np.log(g["median_loading_lag8"] / target)))
    return {"target_loading_lag8": target, "grid": grid, "gain_mean": best["gain_mean"],
            "scale": best["scale"]}  # fmt: skip


def _pooled(sig: np.ndarray, w: np.ndarray) -> float:
    return float(np.sqrt(np.sum(w * sig**2) / np.sum(w)))


def _summary(sig: dict[str, np.ndarray], w: np.ndarray, draws: np.ndarray) -> dict[str, Any]:
    """Each arm's pooled read sigma with its 95% interval over resamples of twins, and its
    median."""
    out = {}
    for arm, x in sig.items():
        boot = np.array([_pooled(x[d], w[d]) for d in draws])
        out[arm] = {"pooled": _pooled(x, w), "interval": np.percentile(boot, [2.5, 97.5]).tolist(),
                    "median": float(np.median(x))}  # fmt: skip
    return out


def inflation(knob: dict[str, Any], scale: float, mean: float = 1.0) -> dict[str, Any]:
    """Three reads of each twin by the one-line instrument: a on at the true sigma of D-239, a off
    at that sigma, and the reference, a off at the session's read sigma. A read whose multi-lag
    line has no positive slope counts as zero, as D-238 counted them, and the same reads over the
    twins whose three lines all slope up are given beside."""
    ts = twins()
    lam = {k["session"]: k["lam"] for k in knob["twins"]}
    jobs = {
        "on": [(t, lam[t.session], scale, t.sigma * ta.factor(), mean) for t in ts],
        "off": [(t, lam[t.session], 0.0, t.sigma * ta.factor(), mean) for t in ts],
        "reference": [(t, lam[t.session], 0.0, t.sigma, mean) for t in ts],
    }
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = {arm: list(pool.map(_read, j)) for arm, j in jobs.items()}
    keep = [i for i in range(len(ts)) if not any(rows[a][i]["failure"] for a in rows)]
    sig = {a: np.array([rows[a][i]["reading"]["sigma"] or 0.0 for i in keep]) for a in rows}
    w = np.array([rows["on"][i]["drift_trials"] for i in keep], dtype=float)
    draws = np.random.default_rng(SEED).integers(0, len(keep), size=(RESAMPLES, len(keep)))
    every = _summary(sig, w, draws)
    sloped = np.array([all(sig[a][j] > 0 for a in sig) for j in range(len(keep))])
    sub_draws = np.random.default_rng(SEED).integers(
        0, sloped.sum(), size=(RESAMPLES, sloped.sum())
    )
    subset = _summary({a: x[sloped] for a, x in sig.items()}, w[sloped], sub_draws)
    lo, hi = every["on"]["interval"]
    return {
        "scale": scale, "gain_mean": mean, "twins": len(keep),
        "zero_slopes": {a: int((x == 0).sum()) for a, x in sig.items()},
        "rows": rows, "all": every, "sloped": subset, "sloped_twins": int(sloped.sum()),
        "pooled_true": _pooled(np.array([ts[i].sigma * ta.factor() for i in keep]), w),
        "pooled_session": _pooled(np.array([ts[i].sigma for i in keep]), w),
        "passes": bool(lo <= every["reference"]["pooled"] <= hi),
    }  # fmt: skip


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("knobs", "scale", "knobs2", "inflation", "loading",
                                          "knobs3", "inflation2"))  # fmt: skip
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
    elif args.stage == "inflation":
        out = inflation(_load("knobs2"), float(_load("scale")["scale"]))
    elif args.stage == "loading":
        out = loading_stage(_load("knobs2"))
    elif args.stage == "knobs3":
        chosen = _load("loading")
        out = knobs(float(chosen["scale"]), float(chosen["gain_mean"]))
    else:
        chosen = _load("loading")
        out = inflation(_load("knobs3"), float(chosen["scale"]), float(chosen["gain_mean"]))
    out |= {"commit": commit, "seconds": time.time() - start}
    _save(args.stage, out)
    if args.stage in ("inflation", "inflation2"):
        knob_stage = "knobs2" if args.stage == "inflation" else "knobs3"
        lines = note(out, knob_stage)
        (OUT if args.stage == "inflation" else OUT_MATCHED).write_text(
            "\n".join(lines), encoding="utf-8"
        )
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


def note(r: dict[str, Any], knob_stage: str = "knobs2") -> list[str]:
    real = ta.activities()
    on = [x for x in r["rows"]["on"] if not x["failure"]]
    sessions = {x["session"] for x in on}
    with gzip.open(ta.ACTIVITY, "rt", encoding="utf-8") as fh:
        real_rows = [g for g in json.load(fh)["sessions"]
                     if g["session"] in sessions and "loading" in g]  # fmt: skip
    proc = [v for x in on for v in x["activity"].values() if v is not None]
    rp = [real[s] for s in sessions if s in real]
    knob = _load(knob_stage)
    reached = [k["R"] / k["target"] for k in knob["twins"] if k["R"]]
    verdict = "passes" if r["passes"] else "fails"
    names = {"on": "one-line, a on, true sigma at the factor",
             "off": "one-line, a off, true sigma at the factor",
             "reference": "reference, a off, true sigma the session's read sigma"}  # fmt: skip

    def rows(summary: dict[str, Any]) -> list[str]:
        return [f"| {names[a]} | {v['pooled']:.3f} | {v['interval'][0]:.3f} to "
                f"{v['interval'][1]:.3f} | {v['median']:.3f} |"
                for a, v in summary.items()]  # fmt: skip

    zero = r["zero_slopes"]
    return [
        "# The two-axis toy, stage 1's first test: does the one-line read inflate through a?",
        "",
        f"Built by `scripts/bio/run_toy_two_axis.py` at {r['commit'][:7]} under D-235, "
        f"D-236 and D-239, on {r['twins']} two-axis twins of Chen's standard-task "
        "sessions, their undisturbed trials only. Nothing here is a result about mice. "
        "Each twin's true sigma of c is its session's read sigma times "
        f"{ta.factor():.3f}, pooled {r['pooled_true']:.3f} against the sessions' "
        f"{r['pooled_session']:.3f} over these twins, a is at the shared scale "
        f"{r['scale']:.3g} with each cell's gain on it {r.get('gain_mean', 1.0):.3g} plus "
        f"{ta.GAIN_SPREAD} times a normal draw, and each twin's R knob brings its one-line R "
        f"to its session's, the reached R over the target {_q(reached)} over twins. Each twin is "
        "read three times by the one-line instrument, and the reference, a off at the "
        "session's read sigma, is Chen's read in the toy's own units. A read whose "
        "multi-lag line has no positive slope counts as zero, as D-238 counted them: "
        f"{zero['on']} twins with a on, {zero['off']} with a off and "
        f"{zero['reference']} in the reference. The read sigma is pooled as the root of "
        "the mean square weighted by drift trials, with its 95% interval over 1,000 "
        "resamples of twins.",
        "",
        "| read | pooled read sigma | 95% interval | median |",
        "|---|---|---|---|",
        *rows(r["all"]),
        "",
        f"The test {verdict}: the reference's pooled read sigma "
        f"{'lies inside' if r['passes'] else 'lies outside'} the 95% interval of the twins' "
        "pooled read with a on.",
        "",
        f"The same over the {r['sloped_twins']} twins whose three lines all slope up:",
        "",
        "| read | pooled read sigma | 95% interval | median |",
        "|---|---|---|---|",
        *rows(r["sloped"]),
        "",
        "## a in the twins against a in Chen's sessions",
        "",
        "Read from the twins' spikes with a on by step 1's estimator, median over twins and "
        "hemispheres with the quartiles, beside the same over Chen's sessions.",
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
