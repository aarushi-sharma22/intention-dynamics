"""Exploratory, not registered: lifetime and the descriptive margin on Chen's fitted v2 store
(#176, after Aarushi's request of 24 October).

Section 7 of prereg-bio1-v2 defines lifetime and the descriptive margin for a store with two stable
points, and the fitted store holds three, so neither is defined as registered (D-165). This reads
both on the pair of stable points at -1.51 and 1.49, which sit either side of the unstable point at
-0.257, and reports the third stable point apart. Everything comes from the fit record
(`reports/bio/chen_fit/runs/chen_fit.json.gz`), the store's coefficients and range and each
session's sigma. No trial of any kind is read, held-out or not.

- Lifetime, as v1 read it (D-89, ``predict.lifetime``): runs of the shared store's drift with the
  session's sigma, Euler at 1 ms, reflecting at the range's edges, 1,000 from each of the two stable
  points until first reaching the other, capped at 600 s, and the median over the 2,000 runs. Per
  session, then the mean over sessions with its 95% percentile interval over 1,000 resamples of
  sessions.
- The descriptive margin in the decoder's coordinate, coordinate-dependent (D-151, T-T30): v1's
  margin (``score.margins``), each stable point's distance to the unstable point between them over
  their separation, and the depth of each well against that unstable point, the rise of the
  potential U = -integral of the drift from the stable point to it.

Writes reports/bio/chen_fit/exploratory_lifetime.md and
reports/bio/chen_fit/runs/exploratory_lifetime.json.gz.

    uv run python scripts/bio/chen_lifetime_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
from scipy.integrate import quad

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import reading
from intention.bio.toy import predict
from intention.bio.toy import score as toy_score
from intention.bio.toy.routes import filtered

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
FIT = OUT / "runs" / "chen_fit.json.gz"
# v1's lifetime settings (D-89), with the cap raised from v1's 60 s to 600 s at Aarushi's request
DT_S, RUNS, CAP_S = 0.001, 1000, 600.0
RESAMPLES = 1000
#: Section 7, decision 4 of prereg-bio1-v2: a session whose multi-lag intercept-to-slope ratio
#: exceeds 200 bins is flagged noise-unreliable, stays in the pooled figure, and the figure is also
#: reported without it (D-119).
FLAG_RATIO = 200.0


def _fit() -> dict[str, Any]:
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _store(fit: dict[str, Any]) -> filtered.Model:
    lo, hi = fit["pooled"]["range"]
    beta = np.asarray(fit["pooled"]["shapes"]["coefficients"]["store"], dtype=float)
    return filtered.spline_model(beta, lo, hi)


def _pair(fit: dict[str, Any]) -> tuple[float, float, float, float]:
    """The two stable points either side of the first unstable point, that point, and the third
    stable point."""
    points = fit["pooled"]["shapes"]["fixed_points"]["store"]
    stable, unstable = sorted(points["both stable"]), sorted(points["both unstable"])
    ridge = unstable[0]
    left = max(s for s in stable if s < ridge)
    right = min(s for s in stable if s > ridge)
    third = [s for s in stable if s not in (left, right)]
    return left, right, ridge, third[0]


def _one(job: tuple[str, float]) -> dict[str, Any]:
    sid, sigma = job
    fit = _fit()
    store = _store(fit)
    lo, hi = fit["pooled"]["range"]
    left, right, _, _ = _pair(fit)

    def drift(z: np.ndarray) -> np.ndarray:
        return store.drift(z, 0)

    def noise(z: np.ndarray) -> np.ndarray:
        return np.full(np.shape(z), sigma)

    seed = reading.seed_of("chen2021", sid, "exploratory/lifetime") % 2**63
    median, capped = predict.lifetime(
        drift, noise, (left, right), lo=lo, hi=hi, dt=DT_S, runs=RUNS, cap_s=CAP_S, seed=seed
    )
    return {"session": sid, "sigma": sigma, "lifetime_s": median, "capped_runs": capped}


def _depth(store: filtered.Model, start: float, ridge: float) -> float:
    """The rise of U = -integral of the drift from ``start`` to ``ridge``."""
    value, _ = quad(lambda z: -float(store.drift(np.array([z]), 0)[0]), start, ridge, limit=200)
    return float(value)


def _pooled(rows: list[dict[str, Any]], tag: str) -> dict[str, Any]:
    """The mean lifetime over ``rows`` with its 95% percentile interval over resamples of
    sessions, the median over them, and their counts at the cap."""
    times = np.array([r["lifetime_s"] for r in rows])
    rng = np.random.default_rng(reading.seed_of("chen2021", "exploratory", tag))
    means = times[rng.integers(0, times.size, size=(RESAMPLES, times.size))].mean(axis=1)
    return {
        "sessions": int(times.size),
        "mean_s": float(times.mean()),
        "interval_s": [float(v) for v in np.percentile(means, [2.5, 97.5])],
        "median_s": float(np.median(times)),
        "sessions_with_capped_runs": int(sum(r["capped_runs"] > 0 for r in rows)),
        "sessions_at_cap": int(sum(r["lifetime_s"] >= CAP_S for r in rows)),
    }


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    fit = _fit()
    store = _store(fit)
    lo, hi = fit["pooled"]["range"]
    left, right, ridge, third = _pair(fit)
    sessions = [(s["session"], float(s["sigma"])) for s in fit["sessions"] if not s["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(_one, sessions))
    ratio = {s["session"]: float(s["ratio"]) for s in fit["sessions"] if not s["failure"]}
    for r in rows:
        r["ratio"] = ratio[r["session"]]
    pooled = _pooled(rows, "lifetime/bootstrap")
    reliable = [r for r in rows if r["ratio"] <= FLAG_RATIO]
    unflagged = _pooled(reliable, "lifetime/bootstrap/unflagged") | {
        "excluded": [r["session"] for r in rows if r["ratio"] > FLAG_RATIO]
    }
    m_left, m_right = toy_score.margins((left, right), (ridge,))
    margin = {
        "positional": {"left": m_left, "right": m_right},
        "depth": {"left": _depth(store, left, ridge), "right": _depth(store, right, ridge)},
    }
    bins = fit["pooled"]["bins"]
    kept = np.asarray(bins["centres"])[np.asarray(bins["pairs"]) >= 20]
    third_point = {
        "position": third,
        "from_upper_edge": hi - third,
        "from_lower_edge": third - lo,
        "bins_below": int(np.sum(kept < third)),
        "bins_above": int(np.sum(kept > third)),
    }
    run = {
        "exploratory": True,
        "commit": commit,
        "fit_commit": fit["commit"],
        "pair": {"left": left, "right": right, "unstable": ridge},
        "range": [lo, hi],
        "settings": {"dt_s": DT_S, "runs_each_way": RUNS, "cap_s": CAP_S, "resamples": RESAMPLES},
        "sessions": rows,
        "pooled": pooled,
        "pooled_unflagged": unflagged,
        "margin": margin,
        "third": third_point,
    }
    with gzip.open(OUT / "runs" / "exploratory_lifetime.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    write_note(run)
    print(f"lifetime mean {pooled['mean_s']:.3f} s, interval {pooled['interval_s']}")
    return 0


def write_note(run: dict[str, Any]) -> None:
    p, m, t = run["pooled"], run["margin"], run["third"]
    cap = run["settings"]["cap_s"]
    u = run["pooled_unflagged"]
    flagged = [r for r in run["sessions"] if r["session"] in u["excluded"]]
    pair = run["pair"]
    lo, hi = run["range"]
    lines = [
        "# Exploratory: lifetime and the descriptive margin on Chen's fitted store",
        "",
        "Exploratory, not registered. Section 7 of prereg-bio1-v2 defines lifetime and the "
        "descriptive margin for a store with two stable points, and the fitted store holds three, "
        "so neither is defined as registered (D-165). This reads both on one pair of its stable "
        "points, at Aarushi's request of 24 October (#176). Everything comes from the fit record "
        f"of {run['fit_commit'][:7]}, the shared store and each session's sigma, and no trial is "
        "read, held-out or not. Built by `scripts/bio/chen_lifetime_exploratory.py` at "
        f"{run['commit'][:7]}.",
        "",
        "## Lifetime, exploratory",
        "",
        f"Between the stable points at {pair['left']:.2f} and {pair['right']:.2f}, either "
        f"side of the unstable point at {pair['unstable']:.3f}, in the rescaled decode's units. "
        "Per session, runs of the shared store's drift with that session's sigma, Euler at 1 ms, "
        f"reflecting at the range's edges, {lo:.2f} and {hi:.2f}, 1,000 from each stable point "
        f"until first reaching the other, capped at {cap:.0f} s, and the median "
        "over the 2,000 runs, as v1 read lifetime (D-89), with the cap raised from v1's 60 s at "
        "Aarushi's request. Pooled as the mean over sessions with its 95% percentile "
        "interval over 1,000 resamples of sessions.",
        "",
        f"Over {p['sessions']} sessions the mean lifetime is {p['mean_s']:.3f} s, 95% interval "
        f"{p['interval_s'][0]:.3f} to {p['interval_s'][1]:.3f} s, and the median over sessions "
        f"{p['median_s']:.3f} s. {p['sessions_with_capped_runs']} sessions had runs that reached "
        f"the {cap:.0f} s cap, and in {p['sessions_at_cap']} the median itself is at the cap. "
        + (
            f"Such a session's lifetime is at least {cap:.0f} s, so the mean and its interval are "
            "lower bounds."
            if p["sessions_at_cap"]
            else "A median is exact while fewer than half of a session's runs reach the cap, so "
            "every session's lifetime is exact, and the cap does not move the mean or its interval."
        ),
        "",
        "Section 7 of prereg-bio1-v2 flags a session noise-unreliable when its multi-lag "
        "intercept-to-slope ratio exceeds 200 bins, keeps it in the pooled figure, and reports the "
        "figure without it as well (D-119). The flag marks "
        + ", ".join(f"{r['session']} at {r['ratio']:,.0f}" for r in flagged)
        + f". Without {'it' if len(flagged) == 1 else 'them'}, at Aarushi's request:",
        "",
        "| sessions | mean (s) | 95% interval (s) | median (s) | medians at the cap |",
        "|---|---|---|---|---|",
        *[
            f"| {label} | {q['mean_s']:.3f} | {q['interval_s'][0]:.3f} to "
            f"{q['interval_s'][1]:.3f} | {q['median_s']:.3f} | {q['sessions_at_cap']} |"
            for label, q in (
                (f"all {p['sessions']}", p),
                (f"{u['sessions']}, without the flagged", u),
            )
        ],
        "",
        (
            f"Without the flagged {'session' if len(flagged) == 1 else 'sessions'} no median is at "
            "the cap, so those figures are exact."
            if not u["sessions_at_cap"]
            else "Without the flagged sessions some medians are still at the cap, so those "
            "figures are lower bounds too."
        ),
        "",
        "| session | sigma | ratio | lifetime (s) | runs at the cap |",
        "|---|---|---|---|---|",
        *[
            f"| {r['session']} | {r['sigma']:.3f} | {r['ratio']:,.1f} | {r['lifetime_s']:.3f} | "
            f"{r['capped_runs']} |"
            for r in sorted(run["sessions"], key=lambda r: r["sigma"])
        ],
        "",
        "## The descriptive margin, exploratory and coordinate-dependent",
        "",
        "In the decoder's rescaled coordinate. Margin in position units depends on the coordinate "
        "it is measured in, while lifetime does not, so these numbers are descriptive only (D-151, "
        "T-T30). v1's margin is each stable point's distance to the unstable point between them "
        "over the two stable points' separation (`score.margins`), and the depth is the rise of "
        "the potential, U = -integral of the drift, from each stable point to the unstable point, "
        "in squared rescaled position units per second.",
        "",
        "| stable point | margin, v1's | depth to the unstable point |",
        "|---|---|---|",
        f"| {pair['left']:.2f} | {m['positional']['left']:.3f} | {m['depth']['left']:.3f} |",
        f"| {pair['right']:.2f} | {m['positional']['right']:.3f} | {m['depth']['right']:.3f} |",
        "",
        "## The third stable point",
        "",
        f"At {t['position']:.2f}, {t['from_upper_edge']:.2f} from the range's upper edge and "
        f"{t['from_lower_edge']:.2f} from its lower edge, with {t['bins_below']} populated bins of "
        f"the shared fit below it and {t['bins_above']} above. It enters neither the lifetime nor "
        "the margin above.",
        "",
    ]
    (OUT / "exploratory_lifetime.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
