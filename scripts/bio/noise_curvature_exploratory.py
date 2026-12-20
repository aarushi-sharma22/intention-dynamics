"""Exploratory, not registered: curvature in the read sigma's variance against lag on real data
(D-182, #202).

Per session, on undisturbed trials only, for Finkelstein's ALM sessions, Chen's standard-task
sessions and Inagaki's, the variance of the tuned decode's position change against lag, lags 1
to 8 over the drift trials' last 600 ms as the nuisance tables read it (``reading.instrument``,
``reading.noise``), is refitted as an intercept, a linear and a quadratic term
(``projection.multi_lag_curvature``), the quadratic term with a 95% percentile interval over
1,000 resamples of the session's drift trials. A spread of ramps from trial to trial adds
variance that grows as the square of the lag, so it shows as a positive quadratic term, while
the ball's own noise grows with the lag itself.

Per dataset: the share of sessions whose interval excludes zero, above and below it, the median
quadratic share of the fitted variance at lag 8, and the sigma from the linear term beside the
straight line's, which is the registered read sigma (D-123) and is checked against the nuisance
tables' records. No landscape is fitted and no silenced trial is read: the rows are each
dataset's undisturbed rows (``reading.chen_rows``, ``finkelstein_rows``, ``inagaki_rows``), and
the run stops if any of them is perturbed, or, on Finkelstein, carries a trial type other
than plain (FK2). Inagaki's raw label names every trial's type, its plain ones included.

Writes reports/bio/noise_curvature.md and reports/bio/runs/noise_curvature.json.gz.

    caffeinate -i uv run python scripts/bio/noise_curvature_exploratory.py DATASET [DATASET ...]
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named_datasets as nd

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import projection

OUT = REPO_ROOT / "reports" / "bio"
#: The datasets D-182 named. A run names its own from these and fails on any other (D-389
#: item 1).
NAMED = ("finkelstein2021", "chen2021", "inagaki2019")
RULING = "D-182"
NAMES = {
    "finkelstein2021": "Finkelstein, ALM",
    "chen2021": "Chen, standard task",
    "inagaki2019": "Inagaki",
}
SPAN = {
    "finkelstein2021": reading.FINKELSTEIN_SAMPLE_S + reading.FINKELSTEIN_DELAY_S,
    "chen2021": reading.CHEN_SAMPLE_S + reading.CHEN_DELAY_S,
    "inagaki2019": analysis_set.SAMPLE_S + analysis_set.DELAY_S,
}
ROWS = {
    "finkelstein2021": reading.finkelstein_rows,
    "chen2021": reading.chen_rows,
    "inagaki2019": reading.inagaki_rows,
}
NUISANCE = {
    "finkelstein2021": OUT / "runs" / "finkelstein_nuisance.json.gz",
    "chen2021": OUT / "runs" / "nuisance_table.json.gz",
    "inagaki2019": OUT / "runs" / "nuisance_table.json.gz",
}
LAGS = 8


def _load(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _kept(dataset: str, session: Any) -> bool:
    """Finkelstein's ALM sessions, Chen's standard-task sessions and every Inagaki session."""
    if dataset == "finkelstein2021":
        found = re.search(r"Recorded area: ([^.]*)\.", session.sidecar.notes)
        return bool(found and found.group(1).startswith("ALM"))
    if dataset == "chen2021":
        return chen.task(session) == chen.STANDARD
    return True


def one(job: tuple[str, str]) -> dict[str, Any] | None:
    dataset, path = job
    s = read_session(Path(path))
    if not _kept(dataset, s):
        return None
    sid = s.sidecar.session_id
    rows, _ = ROWS[dataset](s)
    t = s.trials
    blinded = dataset == "finkelstein2021" and (t["perturbation_label_raw"][rows] != "").any()
    if t["perturbed"][rows].astype(bool).any() or blinded:
        raise RuntimeError(f"{dataset} {sid}: a perturbed trial among the undisturbed rows")
    base = {"dataset": dataset, "session": sid, "trials": int(rows.size)}
    if rows.size < 20:
        return base | {"failure": "too few trials"}
    inst = reading.instrument(s, rows, dataset=dataset, span_s=SPAN[dataset])
    if isinstance(inst, str):
        return base | {"failure": inst}
    usable = projection.fitting_bins(inst.ml.shape, inst.others, inst.window, inst.starts, None)
    fit = projection.multi_lag_curvature(
        inst.ml,
        usable,
        bin_s=SETTINGS.bin_s,
        lags=LAGS,
        seed=reading.seed_of(dataset, sid, "curvature"),
    )
    return base | {"failure": ""} | fit


def summary(records: list[dict[str, Any]], dataset: str) -> dict[str, Any]:
    mine = [r for r in records if r["dataset"] == dataset and not r["failure"]]
    above = [r for r in mine if r["interval"][0] > 0]
    below = [r for r in mine if r["interval"][1] < 0]
    shares = [r["share_at_last_lag"] for r in mine if r["share_at_last_lag"] is not None]
    both = [r for r in mine if r["sigma_linear"] is not None and r["sigma_line"] is not None]
    return {
        "dataset": dataset,
        "sessions": len(mine),
        "failed": {
            r["session"]: r["failure"] for r in records if r["dataset"] == dataset and r["failure"]
        },
        "excludes_zero": len(above) + len(below),
        "above_zero": len(above),
        "below_zero": len(below),
        "median_share_at_lag_8": float(np.median(shares)) if shares else None,
        "middle_share_at_lag_8": [float(v) for v in np.percentile(shares, [25, 75])]
        if shares
        else None,
        "median_quadratic": float(np.median([r["quadratic"] for r in mine])),
        "sigma_line_median": float(np.median([r["sigma_line"] for r in both])),
        "sigma_linear_median": float(np.median([r["sigma_linear"] for r in both])),
        "ratio_median": float(np.median([r["sigma_linear"] / r["sigma_line"] for r in both])),
        "with_both": len(both),
        "linear_not_positive": sum(r["sigma_linear"] is None for r in mine),
    }


def matches_nuisance(records: list[dict[str, Any]], names: tuple[str, ...]) -> dict[str, Any]:
    """The straight line's sigma here against the nuisance tables' read sigma, session by
    session, a check that the same trials and bins are read."""
    out: dict[str, Any] = {}
    for dataset in names:
        known = {
            r["session"]: r.get("sigma")
            for r in _load(NUISANCE[dataset])["sessions"]
            if r.get("dataset", dataset) == dataset
        }
        pairs = [
            (r["sigma_line"], known.get(r["session"]))
            for r in records
            if r["dataset"] == dataset and not r["failure"]
        ]
        both = [(a, b) for a, b in pairs if a is not None and b is not None]
        out[dataset] = {
            "compared": len(both),
            "largest_difference": max((abs(a - b) for a, b in both), default=None),
        }
    return out


def _check_sentence(check: dict[str, Any]) -> str:
    worst = max((c["largest_difference"] or 0.0) for c in check.values())
    counts = ", ".join(f"{c['compared']} on {NAMES[d]}" for d, c in check.items())
    if worst <= 1e-9:
        return (
            "The straight line's sigma equals the nuisance tables' read sigma on every session "
            f"compared, {counts}, so the same trials and bins are read."
        )
    return (
        "The straight line's sigma differs from the nuisance tables' read sigma by up to "
        f"{worst:.6f} over the sessions compared, {counts}."
    )


#: The toy's decomposition and ramp run (D-182), whose ramp half closes the diagnostic.
TOY = REPO_ROOT / "reports" / "toy" / "runs" / "toy_finkelstein_decompose.json.gz"


def closing(pooled: dict[str, Any]) -> list[str]:
    """D-182 closed as found (D-183), its two halves side by side. Chance alone puts a 95%
    interval above zero in 2.5% of sessions, and the tail gives how often chance reaches the
    count seen."""
    ramp = _load(TOY)["summaries"]["ramp"]
    above = ", ".join(
        f"{p['above_zero']} of {p['sessions']} on {NAMES[d]}, against {0.025 * p['sessions']:.1f} "
        f"by chance and a tail of {binom.sf(p['above_zero'] - 1, p['sessions'], 0.025):.2f}"
        for d, p in pooled.items()
    )
    return [
        "## Closed as found (D-183)",
        "",
        "D-182 closes as found. The quadratic term does not go ahead and the registered estimator "
        "is unchanged. No ramp-sign curvature shows on real data beyond chance: the sessions whose "
        f"interval lies above zero are {above}. And the diagnostic is weak through a decode: on "
        "the Finkelstein toy twins at h 1 static a spread of ramps of stated size shows above "
        f"zero in {ramp['seen']['above_zero']} of {ramp['twins']} twins on the positions before "
        f"the decode and in {ramp['read']['above_zero']} of {ramp['twins']} after it "
        "(`reports/toy/toy_finkelstein_decompose.md`). So the null here is weak.",
        "",
    ]


def _f(v: Any, digits: int = 3) -> str:
    return "none" if v is None else f"{v:.{digits}f}"


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    jobs = [(d, str(p)) for d in names for p in sorted((PROCESSED_ROOT / d).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        records = [r for r in pool.map(one, jobs) if r is not None]
    pooled = {d: summary(records, d) for d in names}
    check = matches_nuisance(records, names)
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "noise_curvature.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(
            json.dumps(
                {
                    "commit": commit,
                    "lags": LAGS,
                    "pooled": pooled,
                    "nuisance_check": check,
                    "sessions": records,
                },
                indent=1,
                default=float,
            )
            + "\n"
        )
    lines = [
        "# Curvature in the read sigma's variance against lag, exploratory",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/noise_curvature_exploratory.py` under "
        "D-182 (#202). Exploratory and not registered. Per session, on undisturbed trials only, "
        "the variance of the tuned decode's position change against lag, lags 1 to 8 over the "
        "drift trials' last 600 ms as the nuisance tables read it, is refitted as an intercept, "
        "a linear and a quadratic term, the quadratic term with a 95% interval over 1,000 "
        "resamples of the session's drift trials. A spread of ramps from trial to trial grows as "
        "the square of the lag and shows as a quadratic term above zero, while the ball's own "
        "noise grows with the lag itself. The decode's smoothing correlates its error across "
        "neighbouring bins, which bends the curve the other way, below zero (D-125). The "
        "straight line is the registered read sigma (D-123). No landscape is fitted and no "
        "silenced trial is read.",
        "",
        "| dataset | sessions | quadratic interval excludes zero | above zero | below zero | "
        "quadratic share of the variance at lag 8, median (middle half) | sigma, straight "
        "line, median | sigma, linear term, median | linear term over straight line, median "
        "|",
        "|---|---|---|---|---|---|---|---|---|",
        *[
            f"| {NAMES[d]} | {p['sessions']} | {p['excludes_zero']} | {p['above_zero']} | "
            f"{p['below_zero']} | {_f(p['median_share_at_lag_8'])} "
            f"({_f(p['middle_share_at_lag_8'][0]) if p['middle_share_at_lag_8'] else 'none'} to "
            f"{_f(p['middle_share_at_lag_8'][1]) if p['middle_share_at_lag_8'] else 'none'}) | "
            f"{_f(p['sigma_line_median'])} | {_f(p['sigma_linear_median'])} | "
            f"{_f(p['ratio_median'])} |"
            for d, p in pooled.items()
        ],
        "",
        "The sigma columns take the sessions where both are defined. "
        + " ".join(
            f"{NAMES[d]}: {p['with_both']} of {p['sessions']}, the linear term not positive in "
            f"{p['linear_not_positive']}."
            for d, p in pooled.items()
        )
        + " Sessions without a fit: "
        + ", ".join(f"{NAMES[d]}, {len(p['failed'])}" for d, p in pooled.items())
        + ". "
        + _check_sentence(check),
        "",
        "| dataset | session | trials | quadratic | 95% interval | share at lag 8 | sigma, "
        "straight line | sigma, linear term |",
        "|---|---|---|---|---|---|---|---|",
        *[
            f"| {NAMES[r['dataset']]} | {r['session']} | {r['trials']} | "
            + (
                f"{r['quadratic']:.5f} | {r['interval'][0]:.5f} to {r['interval'][1]:.5f} | "
                f"{_f(r['share_at_last_lag'])} | {_f(r['sigma_line'])} | "
                f"{_f(r['sigma_linear'])} |"
                if not r["failure"]
                else f"{r['failure']} | | | | |"
            )
            for r in records
        ],
        "",
    ]
    lines += closing(pooled)
    (OUT / "noise_curvature.md").write_text("\n".join(lines), encoding="utf-8")
    for p in pooled.values():
        print(json.dumps({k: v for k, v in p.items() if k != "failed"}))
    print(json.dumps(check))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
