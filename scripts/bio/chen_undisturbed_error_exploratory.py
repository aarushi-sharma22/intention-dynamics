"""Exploratory, not registered: the undisturbed-error check on Chen's fitted v2 store (#182, after
Aarushi's request of 24 October).

Per session, the store's lifetime and the session's sigma give a predicted share of undisturbed
trials that end on the wrong side over the 1.7 s delay, set against the session's observed
undisturbed error rate. Only undisturbed trials are read (``reading.chen_rows``), and the guard
below stops the run if any of them is silenced, so no trial of the v2 held-out list is read.

- The trials: each of the fit's sessions with a sigma, its undisturbed correct and incorrect
  trials as the instrument reads them, the observed error rate their share of incorrect.
- From the lifetime (``exploratory_lifetime.json.gz``, #177, cap 600 s): a switch taken as a
  memoryless escape whose median wait is the session's lifetime, so the share that has switched
  by the end of the delay is 1 - 2^(-1.7 / lifetime).
- From sigma directly, a check on that conversion: 1,000 runs of the shared store's drift with the
  session's sigma from each stable point of the pair, Euler at 1 ms, reflecting at the range's
  edges, for the 1.7 s delay, and the share ending on the other side of the unstable point between
  them. Each side is weighted by the session's undisturbed trials of that instructed side.
- Pooled as the mean over sessions of the predicted and observed shares and of observed less
  predicted, each with its 95% percentile interval over 1,000 resamples of sessions.

Writes reports/bio/chen_fit/exploratory_undisturbed_error.md and
reports/bio/chen_fit/runs/exploratory_undisturbed_error.json.gz.

    uv run python scripts/bio/chen_undisturbed_error_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import spearmanr

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen, reading
from intention.bio.toy.routes import filtered

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
FIT = OUT / "runs" / "chen_fit.json.gz"
LIFETIME = OUT / "runs" / "exploratory_lifetime.json.gz"
DELAY_S = reading.CHEN_DELAY_S
DT_S, RUNS, RESAMPLES = 0.001, 1000, 1000


def _load(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _ending_across(sid: str, sigma: float) -> dict[str, float]:
    """The share of runs from each stable point of the pair that end the delay on the other side
    of the unstable point between them."""
    fit = _load(FIT)
    store = _store(fit)
    lo, hi = fit["pooled"]["range"]
    pair = _load(LIFETIME)["pair"]
    rng = np.random.default_rng(reading.seed_of("chen2021", sid, "exploratory/undisturbed_error"))
    out = {}
    for side, start in (("left", pair["left"]), ("right", pair["right"])):
        z = np.full(RUNS, float(start))
        for _ in range(round(DELAY_S / DT_S)):
            z = z + store.drift(z, 0) * DT_S + sigma * np.sqrt(DT_S) * rng.standard_normal(RUNS)
            z = np.where(z > hi, 2 * hi - z, z)
            z = np.where(z < lo, 2 * lo - z, z)
        across = z > pair["unstable"] if side == "left" else z < pair["unstable"]
        out[side] = float(across.mean())
    return out


def _store(fit: dict[str, Any]) -> filtered.Model:
    lo, hi = fit["pooled"]["range"]
    beta = np.asarray(fit["pooled"]["shapes"]["coefficients"]["store"], dtype=float)
    return filtered.spline_model(beta, lo, hi)


def _one(job: tuple[str, float, float]) -> dict[str, Any]:
    sid, sigma, life = job
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    rows, _ = reading.chen_rows(s)
    t = s.trials
    if t["perturbed"][rows].astype(bool).any():
        raise RuntimeError(f"{sid}: a silenced trial among the undisturbed rows")
    outcome = t["outcome"][rows]
    if not np.isin(outcome, ["correct", "incorrect"]).all():
        raise RuntimeError(f"{sid}: an outcome other than correct or incorrect")
    right = t["lick_side_instructed"][rows] == "right"
    across = _ending_across(sid, sigma)
    n, n_right = int(rows.size), int(right.sum())
    return {
        "session": sid,
        "sigma": sigma,
        "lifetime_s": life,
        "trials": n,
        "right": n_right,
        "errors": int((outcome == "incorrect").sum()),
        "observed": float((outcome == "incorrect").mean()),
        "from_lifetime": float(1 - 2 ** (-DELAY_S / life)),
        "from_sigma": (n_right * across["right"] + (n - n_right) * across["left"]) / n,
        "across": across,
    }


def _pooled(values: np.ndarray, picks: np.ndarray) -> dict[str, Any]:
    means = values[picks].mean(axis=1)
    return {
        "mean": float(values.mean()),
        "interval": [float(v) for v in np.percentile(means, [2.5, 97.5])],
    }


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    fit, life = _load(FIT), _load(LIFETIME)
    if life["settings"]["cap_s"] != 600.0:
        print(f"the lifetime record's cap is {life['settings']['cap_s']} s, not 600 s")
        return 1
    lifetimes = {r["session"]: r["lifetime_s"] for r in life["sessions"]}
    jobs = [
        (s["session"], float(s["sigma"]), float(lifetimes[s["session"]]))
        for s in fit["sessions"]
        if not s["failure"]
    ]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(_one, jobs))
    rng = np.random.default_rng(reading.seed_of("chen2021", "exploratory", "undisturbed/bootstrap"))
    picks = rng.integers(0, len(rows), size=(RESAMPLES, len(rows)))
    observed = np.array([r["observed"] for r in rows])
    pooled = {
        "sessions": len(rows),
        "trials": int(sum(r["trials"] for r in rows)),
        "observed": _pooled(observed, picks),
    }
    for name in ("from_lifetime", "from_sigma"):
        predicted = np.array([r[name] for r in rows])
        pooled[name] = _pooled(predicted, picks)
        pooled[f"observed_less_{name}"] = _pooled(observed - predicted, picks)
        pooled[f"by_session_{name}"] = {
            "above_observed": int((predicted > observed).sum()),
            "range": [float(predicted.min()), float(predicted.max())],
            "spearman": float(spearmanr(observed, predicted).statistic),
        }
    run = {
        "exploratory": True,
        "commit": commit,
        "fit_commit": fit["commit"],
        "lifetime_commit": life["commit"],
        "pair": life["pair"],
        "settings": {
            "delay_s": DELAY_S,
            "dt_s": DT_S,
            "runs_each_side": RUNS,
            "resamples": RESAMPLES,
            "lifetime_cap_s": life["settings"]["cap_s"],
        },
        "sessions": rows,
        "pooled": pooled,
    }
    path = OUT / "runs" / "exploratory_undisturbed_error.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    write_note(run)
    print({k: pooled[k] for k in ("observed", "from_lifetime", "from_sigma")})
    return 0


def _iv(m: dict[str, Any], scale: float = 100.0) -> str:
    lo, hi = m["interval"]
    return f"{scale * m['mean']:.2f}% ({scale * lo:.2f} to {scale * hi:.2f})"


def write_note(run: dict[str, Any]) -> None:
    p, pair = run["pooled"], run["pair"]
    cap = run["settings"]["lifetime_cap_s"]
    at_cap = sum(r["lifetime_s"] >= cap for r in run["sessions"])
    low = min(run["sessions"], key=lambda r: r["from_sigma"])
    high = max(run["sessions"], key=lambda r: r["from_sigma"])
    lines = [
        "# Exploratory: the undisturbed-error check on Chen's fitted store",
        "",
        "Exploratory, not registered, at Aarushi's request of 24 October (#182). Per session, the "
        "store's lifetime and the session's sigma give a predicted share of undisturbed trials "
        "that end on the wrong side over the 1.7 s delay, set against the share the session's "
        "mice got wrong. Only undisturbed trials are read, and the run stops if any is silenced, "
        "so no trial of the v2 held-out list is read. Built by "
        f"`scripts/bio/chen_undisturbed_error_exploratory.py` at {run['commit'][:7]}, from the fit "
        f"record of {run['fit_commit'][:7]} and the lifetime record of "
        f"{run['lifetime_commit'][:7]}.",
        "",
        "## How each share is made",
        "",
        "Observed: each session's undisturbed correct and incorrect trials as the instrument reads "
        "them (`reading.chen_rows`), and the share of incorrect among them.",
        "",
        "From the lifetime: a switch taken as a memoryless escape whose median wait is the "
        f"session's lifetime between the stable points at {pair['left']:.2f} and "
        f"{pair['right']:.2f} (`exploratory_lifetime.md`, cap {cap:.0f} s), so the share switched "
        "by the go cue is 1 - 2^(-1.7 / lifetime). "
        + (
            f"In {at_cap} {'session' if at_cap == 1 else 'sessions'} the lifetime is at the cap, "
            "so the share there is an upper bound."
            if at_cap
            else "No session's lifetime is at the cap."
        ),
        "",
        "From sigma, a check on that conversion: 1,000 runs of the shared store's drift with the "
        "session's sigma from each of the two stable points, Euler at 1 ms, reflecting at the "
        "range's edges, for 1.7 s, and the share ending on the other side of the unstable point "
        f"at {pair['unstable']:.3f}, each side weighted by the session's undisturbed trials of "
        "that instructed side.",
        "",
        "Neither prediction holds the sample epoch, so an error made before the delay starts "
        "counts in the observed share and in neither predicted one.",
        "",
        "## Pooled",
        "",
        f"Over {p['sessions']} sessions and {p['trials']:,} undisturbed trials, the mean over "
        "sessions with its 95% percentile interval over 1,000 resamples of sessions.",
        "",
        "| share | mean over sessions | observed less this |",
        "|---|---|---|",
        f"| observed | {_iv(p['observed'])} | |",
        f"| from the lifetime | {_iv(p['from_lifetime'])} | "
        f"{_iv(p['observed_less_from_lifetime'])} |",
        f"| from sigma | {_iv(p['from_sigma'])} | {_iv(p['observed_less_from_sigma'])} |",
        "",
        "## By session",
        "",
        *[
            f"From {label}, the predicted share runs from {100 * b['range'][0]:.2f}% to "
            f"{100 * b['range'][1]:.2f}% over sessions, above the observed share in "
            f"{b['above_observed']} of {p['sessions']}, with a rank correlation with the observed "
            f"share of {b['spearman']:.2f} (Spearman)."
            for label, b in (
                ("the lifetime", p["by_session_from_lifetime"]),
                ("sigma", p["by_session_from_sigma"]),
            )
        ],
        "",
        f"The spread follows each session's sigma, from {100 * low['from_sigma']:.2f}% at sigma "
        f"{low['sigma']:.3f} to {100 * high['from_sigma']:.2f}% "
        + (
            f"at the highest, {high['sigma']:.3f}"
            if high["sigma"] == max(r["sigma"] for r in run["sessions"])
            else f"at sigma {high['sigma']:.3f}"
        )
        + ", and the toy found the same pull of Chen's measured sigma, its ball crossing the ridge "
        "more often than the mice err ([T-T21](../../../docs/bio/traps.md)).",
        "",
        "| session | sigma | lifetime (s) | trials | observed | from the lifetime | from sigma |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {r['session']} | {r['sigma']:.3f} | {r['lifetime_s']:.3f} | {r['trials']} | "
            f"{100 * r['observed']:.2f}% | {100 * r['from_lifetime']:.2f}% | "
            f"{100 * r['from_sigma']:.2f}% |"
            for r in sorted(run["sessions"], key=lambda r: r["sigma"])
        ],
        "",
    ]
    (OUT / "exploratory_undisturbed_error.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
