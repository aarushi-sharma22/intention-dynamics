"""Exploratory, not registered: how far every direction off the choice mode could lower Chen's read
sigma, a bound for D-228's mechanism (D-237, D-238).

D-237 read the one-line axis's loading on four activity axes and found none carrying more than
about 6% of the one-line steps' variance. This bounds what any activity-like axis could carry. On
the 58 standard-task sessions with a sigma in the v2 fit, each hemisphere's directions off the
choice mode are the leading components of its units' trial-to-trial variance on the instrument's
training trials, in the delay's last 600 ms, each trial's rates less its side's mean in each bin,
with the choice mode, right less left training trials' mean rate there, projected out first. The
drift trials' rates are projected on the top K components of both hemispheres, K of 1, 3, 5, 10
and 20, and at each lag of 1 to 8 bins the one-line decoded positions' steps are
regressed on the projections' steps, the coefficients fitted on one half of the drift trials and
applied to the other, both ways, so that many regressors cannot fit the noise. Beyond 20 a
hemisphere the prediction is fitted on too few pairs to hold, so K stops there. The read sigma is
then the multi-lag line through the remaining steps' variances, as the instrument reads it
(``projection.multi_lag_noise``), beside the same line through the steps as they are, which is the
session's read sigma.

Only undisturbed trials are read, positions only and no outcome, and the run stops on a session
whose undisturbed trial the v2 list holds. Nothing registered is touched.

Writes reports/bio/chen_fit/exploratory_nonchoice_bound.md and its run file.

    caffeinate -i uv run python scripts/bio/chen_nonchoice_bound_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.cells import BASE_BIN_S, coarsen

FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "exploratory_nonchoice_bound.md"
RUN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_nonchoice_bound.json.gz"
HEMISPHERES = ("left", "right")
KS = (1, 3, 5, 10, 20)
LAGS = 8
MIN_UNITS = 5
Array = npt.NDArray[np.float64]


def components(rates: Array, train: Any, side: Any, win: Any) -> Array:
    """A hemisphere's directions off its choice mode, units x components, leading first."""
    right, left = train[side[train] == 1], train[side[train] == -1]
    choice = rates[:, right][:, :, win].mean(axis=(1, 2)) - rates[:, left][:, :, win].mean(
        axis=(1, 2)
    )
    choice = choice / np.linalg.norm(choice) if np.linalg.norm(choice) > 0 else choice
    x = rates[:, train][:, :, win].transpose(1, 2, 0).copy()  # trials x bins x units
    for sd in (1, -1):
        mine = side[train] == sd
        x[mine] -= x[mine].mean(axis=0, keepdims=True)
    x = x.reshape(-1, x.shape[-1])
    x -= np.outer(x @ choice, choice)
    _, values, vt = np.linalg.svd(x, full_matrices=False)
    keep = values > values[0] * 1e-8
    out: Array = vt[keep].T
    return out


def _sigma(variances: list[float]) -> float | None:
    slope, _ = np.polyfit(np.arange(1, LAGS + 1), variances, 1)
    return float(np.sqrt(slope / SETTINGS.bin_s)) if slope > 0 else None


def bound(ml: Array, proj: dict[str, Array], drift: Any, win: Any, seed: int) -> dict[str, Any]:
    """The read sigma before and after the steps lose what both hemispheres' top K components
    predict, for each K, the prediction fitted on one half of the drift trials and applied to the
    other."""
    y_all = ml[np.ix_(drift, win)]
    fold = np.random.default_rng(seed).permutation(drift.size) % 2
    before: list[float] = []
    after: dict[str, list[float]] = {str(k): [] for k in KS}
    for k in range(1, LAGS + 1):
        dy = y_all[:, k:] - y_all[:, :-k]
        before.append(float(dy.ravel().var(ddof=1)))
        for kk in KS:
            cols = [p[:, :, : min(kk, p.shape[2])]
                    for p in (proj[h] for h in HEMISPHERES)]  # fmt: skip
            x = np.concatenate(cols, axis=2)
            dx = x[:, k:] - x[:, :-k]
            resid = np.empty_like(dy)
            for f in (0, 1):
                fit_on, apply_to = fold != f, fold == f
                xa = dx[fit_on].reshape(-1, dx.shape[2])
                ya = dy[fit_on].ravel()
                design = np.column_stack([np.ones(ya.size), xa])
                beta, *_ = np.linalg.lstsq(design, ya, rcond=None)
                xb = dx[apply_to].reshape(-1, dx.shape[2])
                pred = np.column_stack([np.ones(xb.shape[0]), xb]) @ beta
                resid[apply_to] = dy[apply_to] - pred.reshape(dy[apply_to].shape)
            after[str(kk)].append(float(resid.ravel().var(ddof=1)))
    return {
        "variances": before, "sigma": _sigma(before),
        "after": {kk: {"variances": v, "sigma": _sigma(v)} for kk, v in after.items()},
    }  # fmt: skip


def one(job: tuple[str, float]) -> dict[str, Any]:
    sid, sigma = job
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    rows, _ = reading.chen_rows(s)
    listed = lock.listed(chen.DATASET, sid)
    if any(int(i) in listed for i in s.trials["trial_id"][rows]):
        return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    inst = reading.instrument(s, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    if reading.noise(inst)["sigma"] != sigma:
        return {"session": sid, "failure": "sigma differs from the fit record"}
    cut = s.trials["t_go"][rows] - chen.SPAN_S
    counts = analysis_set.base_counts(s, rows, cut, round(chen.SPAN_S / BASE_BIN_S), BASE_BIN_S)
    rates = coarsen(counts, round(SETTINGS.bin_s / BASE_BIN_S)).astype(float) / SETTINGS.bin_s
    present = analysis_set.recording(s, rows)
    for u in np.flatnonzero(~present.all(axis=1)):
        mine = present[u]
        rates[u, ~mine] = rates[u, mine].mean(axis=0) if mine.any() else 0.0
    hemi = s.units["hemisphere"].astype(str)
    win = np.flatnonzero(inst.window)
    proj: dict[str, Array] = {}
    count: dict[str, int] = {}
    for h in HEMISPHERES:
        units = np.flatnonzero((hemi == h) & (present.sum(axis=1) >= 10))
        if units.size < MIN_UNITS:
            return {"session": sid, "failure": f"fewer than {MIN_UNITS} units in {h} ALM"}
        r = rates[units]
        v = components(r, inst.train, inst.side, win)
        proj[h] = np.einsum("utb,uk->tbk", r[:, inst.others][:, :, win], v)
        count[h] = int(v.shape[1])
    got = bound(inst.ml, proj, inst.others, win, reading.seed_of(chen.DATASET, sid, "non-choice"))
    if got["sigma"] is None or abs(got["sigma"] - sigma) > 1e-6:
        return {"session": sid, "failure": f"the read sigma {got['sigma']} is not the record's"}
    return {"session": sid, "failure": "", "sigma": sigma, "drift_trials": int(inst.others.size),
            "components": count, **got}  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    jobs = [(s["session"], float(s["sigma"])) for s in record["sessions"] if not s["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, jobs))
    if any("v2 list" in g["failure"] for g in got):
        print("stopped: an undisturbed trial is on the v2 list")
        return 1
    run = {"commit": commit, "fit_commit": record["commit"], "sessions": got}
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh)
    lines = note(run)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(run: dict[str, Any]) -> list[str]:
    ok = [g for g in run["sessions"] if not g["failure"]]
    w = np.array([g["drift_trials"] for g in ok], dtype=float)
    sig = np.array([g["sigma"] for g in ok])

    def pooled(x: Array) -> float:
        return float(np.sqrt(np.sum(w * x**2) / w.sum()))

    rows = [f"| as read | {pooled(sig):.3f} | {np.median(sig):.3f} | {len(ok)} |"]
    for kk in KS:
        got = [g["after"][str(kk)]["sigma"] for g in ok]
        have = np.array([x is not None for x in got])
        x = np.array([0.0 if v is None else v for v in got])
        rows.append(f"| top {kk} off the choice mode, each hemisphere | {pooled(x):.3f} | "
                    f"{np.median(x):.3f} | {int(have.sum())} |")  # fmt: skip
    comps = [min(g["components"].values()) for g in ok]
    failed = [g for g in run["sessions"] if g["failure"]]
    return [
        "# Exploratory: how far every direction off the choice mode could lower Chen's read sigma "
        "(D-238)",
        "",
        "Exploratory, not registered. Built by `scripts/bio/chen_nonchoice_bound_exploratory.py` "
        f"at {run['commit'][:7]} on {len(ok)} sessions of the v2 fit at {run['fit_commit'][:7]}, "
        "their undisturbed trials alone, positions only. In each hemisphere the directions off "
        "the choice mode are the leading components of the training trials' rates less each "
        "side's mean in the delay's last 600 ms, the choice mode projected out, and the one-line "
        "decoded positions' steps at each lag of 1 to 8 bins lose what both hemispheres' top K "
        "components predict, fitted on one half of the drift trials and applied to the other. The "
        "read sigma is the instrument's multi-lag line through the steps' variances, pooled over "
        "sessions as the root of the mean square weighted by drift trials, and at the median. A "
        "session whose line has no positive slope after the regression counts as zero. Each "
        f"hemisphere holds between {min(comps)} and {max(comps)} components, the median "
        f"{int(np.median(comps))}, the fewer of its two hemispheres' counts.",
        "",
        "| read | pooled sigma | median sigma | sessions with a positive slope |",
        "|---|---|---|---|",
        *rows,
        "",
        "The directions off the choice mode can hold plan that the choice mode misses as well as "
        "activity, so the read sigma after the regression is a floor on what removing any "
        "activity-like axis could leave, not a reading of the plan's noise. For scale, the mice's "
        "within-session error slope on Inagaki's delays needs a lifetime near 36 s, which the "
        "shared store gives at a sigma of about 0.78 by D-226's lifetimes at 1.07 and 1.513.",
        "",
        "Sessions left out: "
        + (", ".join(f"{g['session']}, {g['failure']}" for g in failed) or "none") + ".",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
