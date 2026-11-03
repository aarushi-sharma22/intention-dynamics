"""D-252, the shared hill against the sessions' own: section 10's per-session fits of
prereg-bio1-v2, run as registered for the first time, and the hill height read off each.

Section 10 registers per-session fits, each session's own shapes through the filter, scored on its
own score half (D-132). They had not run. Each of the 58 standard-task sessions with a fit is
prepared as the v2 fit prepared it (``chen.prepare``), and its own fit runs exactly as the pooled
fit ran on all of them together (``chen.fit`` on that session alone): the shared fit on its decoded
recovery pairs for the range, the rivals through the filter, and D-148's three shapes through the
filter on 10 coefficients. Each fit is then scored on the session's own score half as the v2
scoring scored the pooled fit (``chen_scoring.score_session``), the instrument rebuilt and its
sigma checked against the session's record, the store's held-out path log-likelihood less each
rival's, raw and less the effective degrees of freedom of the session's own fit. No outcome of a
silenced trial is read.

The hill. On the shared store and on each session's, the plan wells are the stable points nearest
zero on either side and the hill the unstable point between them. A hill's height is the
potential's rise from each well to the hill, the potential the negative integral of the drift, and
its height here is the mean of its two sides, a setting made here. A session's fit has a hill when
it holds a stable point on each side of zero with an unstable point between, and the rest are
counted. The median over the sessions with a hill carries a 95% interval over 1,000 resamples of
them, and the ratio is that median over the shared hill's height. The lifetime each implies is the
shared store's median escape time between its plan wells at the pooled read sigma, 1.513, run as
D-226 ran the 5.8 s, with the store's drift scaled so that its hill's height is the one named, the
potential scaling with the drift, its interval carried through a grid of scales each run in full.

Stated with it: each session's coordinate is rescaled so that its training trials end at plus and
minus one (decision 9), which lines the sessions' wells up by construction, so pooling may lower the
hill less than wells at different places would.

Writes reports/bio/chen_fit/exploratory_persession_d252.md and its run file.

    caffeinate -i uv run python scripts/bio/chen_persession_d252.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.integrate import quad

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chen_lifetime_exploratory as life
import engine_depth_d226 as d226

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy import predict
from intention.bio.toy.routes import filtered

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "exploratory_persession_d252.md"
RUN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_persession_d252.json.gz"
RESAMPLES, SEED = 1000, 20261103
GRID = 9
RIVALS = ("single_well", "cue_driven")


def plan_hill(points: dict[str, list[float]]) -> tuple[float, float, float] | None:
    """The plan wells either side of zero and the unstable point between them, or None."""
    stable = points.get("both stable", [])
    lefts = [s for s in stable if s < 0]
    rights = [s for s in stable if s > 0]
    if not lefts or not rights:
        return None
    left, right = max(lefts), min(rights)
    between = [u for u in points.get("both unstable", []) if left < u < right]
    return (left, right, between[0]) if between else None


def height(drift: Callable[[float], float], wells: tuple[float, float, float]) -> dict[str, float]:
    """The potential's rise from each well to the hill, and their mean."""
    left, right, hill = wells
    up_left = -quad(drift, left, hill, limit=200)[0]
    up_right = quad(drift, hill, right, limit=200)[0]
    return {"left": up_left, "right": up_right, "mean": (up_left + up_right) / 2}


def model_drift(model: filtered.Model) -> Callable[[float], float]:
    def f(z: float) -> float:
        return float(np.asarray(model.drift(np.array([z]), 0))[0])

    return f


def one(sid: str) -> dict[str, Any]:
    """One session's own fit, its score on its own score half, and its hill."""
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    halves = lock.listed(chen.DATASET, sid)
    prepared = chen.prepare(s, halves)
    if prepared.failure:
        return {"session": sid, "failure": f"prepare: {prepared.failure}"}
    fit = chen.fit([prepared])
    if fit["failure"]:
        return {"session": sid, "failure": f"fit: {fit['failure']}"}
    models = cs.models_from_unchecked(fit)
    score = cs.score_session(s, halves, models, prepared.record)
    out: dict[str, Any] = {"session": sid, "failure": "", "fit": fit,
                           "sigma": prepared.record["sigma"]}  # fmt: skip
    if score.get("failure"):
        out["score_failure"] = score["failure"]
    else:
        edf = fit["shapes"]["edf"]
        out["score"] = {
            "trials": score["trials"], "pairs": score["pairs"],
            "raw": {r: score["store"] - score[r] for r in RIVALS},
            "penalised": {r: score["store"] - score[r] - (edf["store"] - edf[r]) for r in RIVALS},
        }  # fmt: skip
    wells = plan_hill(fit["shapes"]["fixed_points"]["store"])
    out["wells"] = wells
    out["height"] = height(model_drift(models["store"]), wells) if wells else None
    return out


def lifetime_at(scale: float) -> float:
    """The shared store's lifetime at the pooled read sigma with its drift scaled."""
    fit = life._fit()
    store = life._store(fit)
    lo, hi = fit["pooled"]["range"]
    left, right, _, _ = life._pair(fit)
    sigma = d226.pooled_sigma(*_sigmas())
    median, _ = predict.lifetime(
        lambda z: scale * store.drift(z, 0), lambda z: np.full(np.shape(z), sigma), (left, right),
        lo=lo, hi=hi, dt=life.DT_S, runs=life.RUNS, cap_s=life.CAP_S, seed=d226.SEED,
    )  # fmt: skip
    return float(median)


def _sigmas() -> tuple[np.ndarray, np.ndarray]:
    rows = [r for r in life._fit()["sessions"] if not r["failure"]]
    return (np.array([r["sigma"] for r in rows]),
            np.array([r["drift_trials"] for r in rows], dtype=float))  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    shared_fit = life._fit()["pooled"]
    shared_models = cs.models_from(shared_fit)
    shared_wells = plan_hill(shared_fit["shapes"]["fixed_points"]["store"])
    assert shared_wells is not None
    shared_height = height(model_drift(shared_models["store"]), shared_wells)
    sids = [r["session"] for r in life._fit()["sessions"] if not r["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, sids))
        print(f"fits and scores, {time.time() - start:.0f} s", flush=True)
        with_hill = [g for g in got if not g["failure"] and g["height"] is not None]
        heights = np.array([g["height"]["mean"] for g in with_hill])
        med = float(np.median(heights))
        draws = np.random.default_rng(SEED).integers(
            0, heights.size, size=(RESAMPLES, heights.size)
        )
        boot = np.array([np.median(heights[d]) for d in draws])
        scales = boot / shared_height["mean"]
        grid = np.unique(np.concatenate([[1.0, med / shared_height["mean"]],
                                         np.geomspace(max(scales.min(), 0.05) * 0.97,
                                                      scales.max() * 1.03, GRID)]))  # fmt: skip
        lives = np.array(list(pool.map(lifetime_at, grid.tolist())))
    ratio = med / shared_height["mean"]
    life_med = float(np.exp(np.interp(np.log(ratio), np.log(grid), np.log(lives))))
    life_boot = np.exp(np.interp(np.log(np.maximum(scales, grid[0])), np.log(grid), np.log(lives)))
    scored = [g for g in got if "score" in g]
    out = {
        "commit": commit, "sessions": len(sids),
        "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
        "no_hill": [g["session"] for g in got if not g["failure"] and g["height"] is None],
        "shared": {"wells": list(shared_wells), "height": shared_height,
                   "lifetime_s": float(lives[int(np.argmin(np.abs(grid - 1.0)))])},
        "median_height": med, "median_interval": np.percentile(boot, [2.5, 97.5]).tolist(),
        "height_quartiles": np.percentile(heights, [25, 50, 75]).tolist(),
        "ratio": ratio, "ratio_interval": np.percentile(scales, [2.5, 97.5]).tolist(),
        "lifetime_s": life_med, "lifetime_interval": np.percentile(life_boot, [2.5, 97.5]).tolist(),
        "grid": grid.tolist(), "grid_lifetimes": lives.tolist(),
        "scores": {
            "sessions": len(scored),
            "raw_sum": {r: float(sum(g["score"]["raw"][r] for g in scored)) for r in RIVALS},
            "penalised_sum": {r: float(sum(g["score"]["penalised"][r] for g in scored))
                              for r in RIVALS},
            "penalised_positive_both": int(sum(all(g["score"]["penalised"][r] > 0 for r in RIVALS)
                                               for g in scored)),
            "failed": [f"{g['session']}, {g['score_failure']}" for g in got
                       if not g["failure"] and "score_failure" in g],
        },
        "rows": got, "seconds": time.time() - start,
    }  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    sh, sc = r["shared"], r["scores"]
    q = r["height_quartiles"]
    with_hill = r["sessions"] - len(r["failed"]) - len(r["no_hill"])
    return [
        "# D-252, the shared hill against the sessions' own",
        "",
        f"Exploratory, built by `scripts/bio/chen_persession_d252.py` at {r['commit'][:7]}. "
        "Section 10's per-session fits of prereg-bio1-v2, run as registered for the first time: "
        f"each of the {r['sessions']} standard-task sessions with a fit, its own three shapes "
        "through the filter, scored on its own score half. No outcome of a silenced trial is "
        "read. Intervals are 95% over 1,000 resamples of sessions.",
        "",
        "## The hills",
        "",
        "| | hill height, mean of its two sides | from the left well | from the right well | "
        "lifetime at the pooled read sigma |",
        "|---|---|---|---|---|",
        f"| the shared store | {sh['height']['mean']:.3f} | {sh['height']['left']:.3f} | "
        f"{sh['height']['right']:.3f} | {sh['lifetime_s']:.1f} s |",
        f"| the sessions' median, {with_hill} with a hill | {r['median_height']:.3f} "
        f"({r['median_interval'][0]:.3f} to {r['median_interval'][1]:.3f}) | | | "
        f"{r['lifetime_s']:.1f} s ({r['lifetime_interval'][0]:.1f} to "
        f"{r['lifetime_interval'][1]:.1f}) |",
        "",
        f"The ratio of the sessions' median to the shared hill is {r['ratio']:.3f} "
        f"({r['ratio_interval'][0]:.3f} to {r['ratio_interval'][1]:.3f}), the sessions' heights "
        f"running {q[0]:.3f}, {q[1]:.3f} and {q[2]:.3f} at their quartiles. Sessions whose own fit "
        f"has no hill: {len(r['no_hill'])}, {', '.join(r['no_hill']) or 'none'}. Sessions whose "
        f"fit failed: {', '.join(r['failed']) or 'none'}.",
        "",
        "Each session's coordinate is rescaled so that its training trials end at plus and minus "
        "one (decision 9), which lines the sessions' wells up by construction, so pooling may "
        "lower the hill less than wells at different places would.",
        "",
        "## The scores, section 10",
        "",
        f"Over the {sc['sessions']} sessions scored on their own score half, the store's held-out "
        f"path log-likelihood less single_well's sums to {sc['raw_sum']['single_well']:.1f} raw "
        f"and {sc['penalised_sum']['single_well']:.1f} penalised, and less cue_driven's to "
        f"{sc['raw_sum']['cue_driven']:.1f} and {sc['penalised_sum']['cue_driven']:.1f}. The "
        f"store's penalised margin is above zero against both rivals in "
        f"{sc['penalised_positive_both']} of them. Sessions not scored: "
        f"{', '.join(sc['failed']) or 'none'}.",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
