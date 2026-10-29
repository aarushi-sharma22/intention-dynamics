"""Exploratory, not registered: how the spread of Chen's undisturbed trials' filtered positions
grows through the delay (D-197).

On the 58 standard-task sessions with a sigma in the v2 fit (`reports/bio/chen_fit/runs/
chen_fit.json.gz`), each session's instrument is built as the fit built it, from its undisturbed
trials (``reading.instrument``), and its drift trials, the undisturbed trials that did not train
it, are run through the grid forward filter over the delay's 50 ms bins, with the fit's shared
store drift and the session's sigma, from a flat prior at the delay's start
(``tuned.forward_filter``). In each bin the variance across trials of the filter's posterior mean
position is taken per instructed side, then pooled over sessions as the mean of the sessions'
variances weighted by their trials less one. The slope of the pooled variance against time from
the delay's start is a least-squares line, with a 95% percentile interval over 1,000 resamples of
sessions. Only undisturbed trials' positions are read, no outcome, and nothing registered is
touched.

Writes reports/bio/chen_fit/exploratory_filter_variance.md and its run file.

    uv run python scripts/bio/chen_filter_variance_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
from scipy.interpolate import splev

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import filtered, tuned
from intention.bio.toy.v2 import finkelstein_path as fp

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
FIT = OUT / "runs" / "chen_fit.json.gz"
BIN_S = SETTINGS.bin_s
RESAMPLES, SEED = 1000, 20261029


def _fit() -> dict[str, Any]:
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def one(job: tuple[str, float]) -> dict[str, Any]:
    """One session's variance of the filtered posterior mean, per instructed side and delay bin."""
    sid, sigma = job
    fit = _fit()
    lo, hi = fit["pooled"]["range"]
    tck = filtered.spline_tck(np.asarray(fit["pooled"]["shapes"]["coefficients"]["store"]), lo, hi)
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    rows, _ = reading.chen_rows(s)
    if s.trials["perturbed"][rows].astype(bool).any():
        raise RuntimeError(f"{sid}: a silenced trial among the undisturbed rows")
    inst = reading.instrument(s, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    assert not isinstance(inst, str)
    cols = np.flatnonzero(
        (inst.starts >= reading.CHEN_SAMPLE_S - 1e-9) & (inst.starts + BIN_S <= chen.SPAN_S + 1e-9)
    )
    grid, loglik = fp.ascending(
        inst.grid, inst.loglik[np.ix_(inst.others, cols)].astype(np.float32)
    )

    def drift(z: np.ndarray) -> np.ndarray:
        out: np.ndarray = np.asarray(splev(np.clip(z, lo, hi), tck), dtype=float)
        return out

    mean = tuned.forward_filter(
        grid, np.asarray(loglik, dtype=float), drift, lambda z: np.full(z.shape, sigma), BIN_S
    )
    side = inst.side[inst.others]
    out: dict[str, Any] = {"session": sid, "bins": int(cols.size)}
    for name, code in (("left", -1), ("right", 1)):
        m = mean[side == code]
        out[name] = {
            "trials": int(m.shape[0]),
            "variance": m.var(axis=0, ddof=1).tolist() if m.shape[0] > 1 else None,
        }
    return out


def pool(sessions: list[dict[str, Any]], side: str) -> np.ndarray:
    v = np.array([s[side]["variance"] for s in sessions], dtype=float)
    w = np.array([s[side]["trials"] - 1 for s in sessions], dtype=float)
    out: np.ndarray = (v * w[:, None]).sum(axis=0) / w.sum()
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    fit = _fit()
    jobs = [(r["session"], float(r["sigma"])) for r in fit["sessions"] if not r["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool_:
        got = list(pool_.map(one, jobs))
    times = (np.arange(got[0]["bins"]) + 0.5) * BIN_S
    rng = np.random.default_rng(SEED)
    result = {}
    for side in ("left", "right"):
        mine = [s for s in got if s[side]["variance"] is not None]
        pooled = pool(mine, side)
        slope = float(np.polyfit(times, pooled, 1)[0])
        draws = rng.integers(0, len(mine), size=(RESAMPLES, len(mine)))
        boot = [float(np.polyfit(times, pool([mine[i] for i in d], side), 1)[0]) for d in draws]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        result[side] = {
            "sessions": len(mine),
            "trials": int(sum(s[side]["trials"] for s in mine)),
            "variance": pooled.tolist(),
            "slope": slope,
            "interval": [float(lo), float(hi)],
        }
    record = {
        "commit": commit,
        "fit": fit["commit"],
        "times_s": times.tolist(),
        "pooled": result,
        "sessions": got,
    }
    with gzip.open(
        OUT / "runs" / "exploratory_filter_variance.json.gz", "wt", encoding="utf-8"
    ) as fh:
        fh.write(json.dumps(record) + "\n")
    picks = [0, len(times) // 4, len(times) // 2, 3 * len(times) // 4, len(times) - 1]
    lines = [
        "# Exploratory: the spread of Chen's filtered positions through the delay",
        "",
        "Exploratory, not registered, at Aarushi's request of 29 October (D-197). Built by "
        f"`scripts/bio/chen_filter_variance_exploratory.py` at {commit[:7]}, from the v2 fit of "
        f"{fit['commit'][:7]}. On the {len(got)} standard-task sessions with a sigma, each "
        "session's drift trials, the undisturbed trials that did not train its decode, are run "
        "through the grid forward filter over the delay's 50 ms bins with the fit's shared store "
        "drift and the session's sigma, from a flat prior at the delay's start. In each bin the "
        "variance across trials of the filter's posterior mean position is taken per instructed "
        "side, pooled over sessions weighted by their trials less one. The slope against time is a "
        "least-squares line, its interval over 1,000 resamples of sessions. Only undisturbed "
        "trials' positions are read.",
        "",
        "| side | sessions | trials | "
        + " | ".join(f"variance at {times[k]:.3f} s" for k in picks)
        + " | slope per second | 95% interval |",
        "|---|---|---|" + "---|" * len(picks) + "---|---|",
        *[
            f"| {side} | {r['sessions']} | {r['trials']} | "
            + " | ".join(f"{r['variance'][k]:.3f}" for k in picks)
            + f" | {r['slope']:+.3f} | {r['interval'][0]:+.3f} to {r['interval'][1]:+.3f} |"
            for side, r in result.items()
        ],
        "",
        "Times are the bins' centres from the delay's start, and the variance is in the rescaled "
        "coordinate squared. The full curve is in the run file.",
        "",
    ]
    (OUT / "exploratory_filter_variance.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
