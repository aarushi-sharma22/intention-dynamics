"""Exploratory, not registered: the activity level a on Chen's undisturbed trials, the two-axis
toy's step 1 (D-235, D-236).

On the 58 standard-task sessions with a sigma in the v2 fit (`reports/bio/chen_fit/runs/
chen_fit.json.gz`), each session's undisturbed trials are cut and binned as the one-line
instrument bins them (``reading.instrument``), 50 ms bins over the 3.0 s before the go cue. Each
unit's count in a bin is z-scored against its own mean and spread over the undisturbed trials it
records and the delay's bins, and a, per hemisphere, is the mean of those z-scores over the
hemisphere's units recording the trial, every unit weighted alike (`docs/bio/two_axis_instrument_
design.md`, section 1). Everything below is read on the drift trials, the undisturbed trials that
did not train the instrument, over the delay's bins, after each side's mean time course of a is
taken off:

- a's process: the lag-variance of its change at lags of 1 to 12 bins, fitted as twice a white
  measurement variance plus twice a relaxing fluctuation's variance times one less the exponential
  of the lag over its time constant, and the variance over trials of each trial's mean, with the
  part those two leave in it taken off, as the trial's offset.
- Each unit's coupling: the slope of its z-scored count on the mean of the other units of its
  hemisphere, the population coupling the toy's gain on a has to copy.
- The one-line axis's loading on a: in the last 600 ms of the delay, the instrument's decoded
  positions regressed on both hemispheres' a within each side and bin, and their steps of one bin on
  a's steps, with the share of each variance a accounts for.

Only undisturbed trials are read, positions only and no outcome, and the run stops on a session
whose undisturbed trial the v2 list holds. Nothing registered is touched.

Writes reports/bio/chen_fit/exploratory_activity_axis.md and its run file.

    caffeinate -i uv run python scripts/bio/chen_activity_axis_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.optimize import curve_fit
from scipy.stats import spearmanr

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.cells import BASE_BIN_S, coarsen

FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "exploratory_activity_axis.md"
RUN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_activity_axis.json.gz"
LAGS = np.arange(1, 13)
HEMISPHERES = ("left", "right")
MIN_UNITS = 5
Array = npt.NDArray[np.float64]


def lag_model(k: Array, m: float, v: float, tau: float) -> Array:
    """The lag-variance of a white measurement noise of variance m on a fluctuation of variance v
    relaxing with time constant tau seconds, at lags of k bins."""
    out: Array = 2 * m + 2 * v * (1 - np.exp(-k * SETTINGS.bin_s / tau))
    return out


def _process(r: Array) -> dict[str, Any]:
    """a's process from its residuals ``r``, drift trials by delay bins."""
    var = np.array([np.mean((r[:, k:] - r[:, :-k]) ** 2) for k in LAGS])
    try:
        start = (var[0] / 2, var[-1], 0.3)
        (m, v, tau), _ = curve_fit(lag_model, LAGS.astype(float), var, p0=start,
                                   bounds=([0, 0, 0.01], [np.inf, np.inf, 20.0]))  # fmt: skip
    except RuntimeError:
        return {"lag_variance": var.tolist(), "failure": "the lag fit did not converge"}
    n = r.shape[1]
    i = np.arange(n)
    shared = np.exp(-np.abs(i[:, None] - i[None, :]) * SETTINGS.bin_s / tau).sum() / n**2
    observed = float(np.var(r.mean(axis=1), ddof=1))
    return {
        "lag_variance": var.tolist(), "failure": "",
        "white": float(m), "fluctuation": float(v), "tau_s": float(tau),
        "offset_observed": observed,
        "offset": float(max(observed - m / n - v * shared, 0.0)),
    }  # fmt: skip


def _coupling(
    z: Array, drift: npt.NDArray[np.int64], side: npt.NDArray[np.int8], delay: npt.NDArray[np.bool_]
) -> list[float]:
    """Each unit's slope on the mean of the other units, both less their side's mean over the drift
    trials, on the delay's bins of the drift trials it records. ``z`` is NaN where a unit does not
    record a trial."""
    zd = z[:, drift][:, :, delay]
    sides = side[drift]
    for sd in (1, -1):
        zd[:, sides == sd] -= np.nanmean(zd[:, sides == sd], axis=1, keepdims=True)
    rec = ~np.isnan(zd[:, :, 0])
    total = np.nansum(zd, axis=0)
    count = rec.sum(axis=0)
    out = []
    for u in range(zd.shape[0]):
        others = count - rec[u]
        ok = rec[u] & (others >= MIN_UNITS - 1)
        if ok.sum() < 10:
            continue
        rest = (total[ok] - zd[u][ok]) / others[ok][:, None]
        x, y = rest.ravel(), zd[u][ok].ravel()
        if np.var(x) > 0:
            out.append(float(np.cov(x, y)[0, 1] / np.var(x, ddof=1)))
    return out


def _share(y: Array, x: Array) -> tuple[list[float], float]:
    """Least-squares coefficients of y on the columns of x, all centred, and the share of y's
    variance they account for."""
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    left = y - x @ beta
    return beta.tolist(), float(1 - left.var() / y.var()) if y.var() > 0 else float("nan")


def one(job: tuple[str, float]) -> dict[str, Any]:  # noqa: PLR0915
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
    n_base = round(chen.SPAN_S / BASE_BIN_S)
    counts = analysis_set.base_counts(s, rows, cut, n_base, BASE_BIN_S)
    binned = coarsen(counts, round(SETTINGS.bin_s / BASE_BIN_S)).astype(float)
    present = analysis_set.recording(s, rows)
    starts = inst.starts
    delay = (starts >= reading.CHEN_SAMPLE_S - 1e-9) & (
        starts + SETTINGS.bin_s <= chen.SPAN_S + 1e-9
    )
    hemi = s.units["hemisphere"].astype(str)
    drift, side = inst.others, inst.side
    out: dict[str, Any] = {"session": sid, "failure": "", "drift_trials": int(drift.size)}
    a_window: dict[str, Array] = {}
    for h in HEMISPHERES:
        units = np.flatnonzero(hemi == h)
        z = np.full((units.size, rows.size, starts.size), np.nan)
        for j, u in enumerate(units):
            rec = present[u]
            vals = binned[u][np.ix_(rec, delay)]
            sd = vals.std()
            if rec.sum() >= 10 and sd > 0:
                z[j][rec] = (binned[u][rec] - vals.mean()) / sd
        keep = ~np.isnan(z).all(axis=(1, 2))
        z = z[keep]
        if z.shape[0] < MIN_UNITS:
            out[h] = {"units": int(z.shape[0]), "failure": f"fewer than {MIN_UNITS} units"}
            continue
        a = np.nanmean(z, axis=0)  # trials x bins
        mean_course = {sd_: a[drift[side[drift] == sd_]].mean(axis=0) for sd_ in (1, -1)}
        course = np.where(side[drift][:, None] == 1, mean_course[1], mean_course[-1])
        r = (a[drift] - course)[:, delay]
        coupling = _coupling(z, drift, side, delay)
        out[h] = {
            "units": int(z.shape[0]), "failure": "",
            "course": {"right": mean_course[1][delay].tolist(),
                       "left": mean_course[-1][delay].tolist()},
            "process": _process(r),
            "coupling": {"median": float(np.median(coupling)) if coupling else None,
                         "quartiles": (np.percentile(coupling, [25, 75]).tolist()
                                       if coupling else None),
                         "units": len(coupling)},
        }  # fmt: skip
        a_window[h] = a
    if len(a_window) == 2:
        win = np.flatnonzero(inst.window)
        ys, xs, dys, dxs = [], [], [], []
        for sd_ in (1, -1):
            d = drift[side[drift] == sd_]
            y = inst.ml[np.ix_(d, win)]
            x = np.stack([a_window[h][np.ix_(d, win)] for h in HEMISPHERES], axis=-1)
            ys.append((y - y.mean(axis=0)).ravel())
            xs.append((x - x.mean(axis=0)).reshape(-1, 2))
            dys.append(np.diff(y, axis=1).ravel())
            dxs.append(np.diff(x, axis=1).reshape(-1, 2))
        beta, share = _share(np.concatenate(ys), np.vstack(xs))
        dbeta, dshare = _share(np.concatenate(dys) - np.concatenate(dys).mean(),
                               np.vstack(dxs) - np.vstack(dxs).mean(axis=0))  # fmt: skip
        by_lag = []
        for k in range(1, 9):
            ky, kx = [], []
            for sd_ in (1, -1):
                d = drift[side[drift] == sd_]
                y = inst.ml[np.ix_(d, win)]
                x = np.stack([a_window[h][np.ix_(d, win)] for h in HEMISPHERES], axis=-1)
                ky.append((y[:, k:] - y[:, :-k]).ravel())
                kx.append((x[:, k:] - x[:, :-k]).reshape(-1, 2))
            yk, xk = np.concatenate(ky), np.vstack(kx)
            by_lag.append(_share(yk - yk.mean(), xk - xk.mean(axis=0))[1])
        out["loading"] = {"positions": {"beta": beta, "share": share},
                          "steps": {"beta": dbeta, "share": dshare},
                          "steps_by_lag": by_lag}  # fmt: skip
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    jobs = [(s["session"], float(s["sigma"])) for s in record["sessions"] if not s["failure"]]
    weights = {s["session"]: s["drift_trials"] for s in record["sessions"] if not s["failure"]}
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, jobs))
    if any("v2 list" in g["failure"] for g in got):
        print("stopped: an undisturbed trial is on the v2 list")
        return 1
    for g in got:
        g["sigma"] = dict(jobs)[g["session"]]
        g["weight"] = weights[g["session"]]
    run = {"commit": commit, "fit_commit": record["commit"], "lags": LAGS.tolist(),
           "bin_s": SETTINGS.bin_s, "sessions": got}  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh)
    lines = note(run)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _q(x: list[float]) -> str:
    v = np.asarray([y for y in x if y is not None and np.isfinite(y)], dtype=float)
    if v.size == 0:
        return "none"
    lo, mid, hi = np.percentile(v, [25, 50, 75])
    return f"{mid:.3g} ({lo:.3g} to {hi:.3g}), {v.size} sessions"


def _against_sigma(rows: list[dict[str, Any]]) -> list[str]:
    """How a's share of the steps at lag 8 goes with the session's read sigma, and the read sigma
    pooled and at the median once each session's variance loses that share."""
    sig = np.array([g["sigma"] for g in rows])
    share = np.array([g["loading"]["steps_by_lag"][7] for g in rows])
    w = np.array([g["weight"] for g in rows], dtype=float)
    rho, p = spearmanr(sig, share)
    high = sig > np.median(sig)
    pooled = np.sqrt(np.sum(w * sig**2) / w.sum())
    pooled_cut = np.sqrt(np.sum(w * sig**2 * (1 - share)) / w.sum())
    return [
        "## Against the read sigma",
        "",
        f"a's share of the steps at lag 8 rises with the session's read sigma, a rank "
        f"correlation of {rho:.2f} (p = {p:.3f}) over {len(rows)} sessions, the median share "
        f"{np.median(share[high]):.3f} in the sessions above the median sigma and "
        f"{np.median(share[~high]):.3f} below. Taken off each session's read variance in full, "
        f"the share moves the read sigma pooled over sessions, weighted by drift trials, from "
        f"{pooled:.3f} to {pooled_cut:.3f}, and the median from {np.median(sig):.3f} to "
        f"{np.median(sig * np.sqrt(1 - share)):.3f}.",
        "",
    ]


def note(run: dict[str, Any]) -> list[str]:
    ok = [g for g in run["sessions"] if not g["failure"]]
    rows = []
    for h in HEMISPHERES:
        fit = [
            g[h] for g in ok if h in g and not g[h]["failure"] and not g[h]["process"]["failure"]
        ]
        p = [f["process"] for f in fit]
        rows.append(f"| {h} | {len(fit)} | {_q([f['units'] for f in fit])} | "
                    f"{_q([x['white'] for x in p])} | {_q([x['fluctuation'] for x in p])} | "
                    f"{_q([x['tau_s'] for x in p])} | {_q([x['offset'] for x in p])} | "
                    f"{_q([f['coupling']['median'] for f in fit])} |")  # fmt: skip
    load = [g["loading"] for g in ok if "loading" in g]
    lines = [
        "# Exploratory: the activity level a on Chen's undisturbed trials (D-235, D-236)",
        "",
        f"Exploratory, not registered, the two-axis toy's step 1. Built by "
        f"`scripts/bio/chen_activity_axis_exploratory.py` at {run['commit'][:7]} on the "
        f"{len(ok)} sessions of the v2 fit at {run['fit_commit'][:7]} with a sigma, their "
        "undisturbed trials alone, positions only. a is each hemisphere's mean z-scored count over "
        "its units in 50 ms bins, every unit weighted alike, read on the drift trials over the "
        "delay's bins after each side's mean time course is taken off. Each cell gives the median "
        "over sessions with the quartiles. The process's white and fluctuating variances are in "
        "z-score units squared, the fluctuation relaxing with the time constant given, and the "
        "offset is the variance over trials of each trial's mean, less what the other two leave in "
        "it. A unit's coupling is its slope on the mean of the other units of its hemisphere.",
        "",
        "| hemisphere | sessions | units | white variance | fluctuation's variance "
        "| time constant (s) "
        "| trial offset's variance | units' coupling, median a session |",
        "|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        "## The one-line axis's loading on a",
        "",
        "In the last 600 ms of the delay, the one-line instrument's decoded positions regressed on "
        "both hemispheres' a within each side and bin, and their steps of one bin on a's steps, "
        f"over {len(load)} sessions with both hemispheres. The share is the part of each variance "
        "a accounts for, and the coefficients are in rescaled units per unit of a.",
        "",
        "| read | coefficient on left a | coefficient on right a | share of the variance |",
        "|---|---|---|---|",
        f"| positions | {_q([x['positions']['beta'][0] for x in load])} | "
        f"{_q([x['positions']['beta'][1] for x in load])} | "
        f"{_q([x['positions']['share'] for x in load])} |",
        f"| steps of one bin | {_q([x['steps']['beta'][0] for x in load])} | "
        f"{_q([x['steps']['beta'][1] for x in load])} | "
        f"{_q([x['steps']['share'] for x in load])} |",
        "",
        "The share of the one-line steps' variance a accounts for at each lag the read sigma's "
        "multi-lag line uses, median over sessions with the quartiles:",
        "",
        "| lag (bins) | share of the steps' variance |",
        "|---|---|",
        *[f"| {k + 1} | {_q([x['steps_by_lag'][k] for x in load])} |" for k in range(8)],
        "",
        *_against_sigma([g for g in ok if "loading" in g]),
        "Sessions left out: "
        + (", ".join(f"{g['session']}, {g['failure']}" for g in run["sessions"] if g["failure"])
           or "none") + ".",
        "",
    ]  # fmt: skip
    return lines


if __name__ == "__main__":
    sys.exit(main())
