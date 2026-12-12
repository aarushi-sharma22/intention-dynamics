"""D-248, the colour of the noise: is the short-lag read sigma the sigma that crosses? Exploratory,
on undisturbed trials only, positions only, no outcome of a silenced trial read.

The read sigma is the multi-lag line through lags 1 to 8 on the decoded positions of the drift
trials' last 600 ms (D-125, ``reading.noise``). Behaviour asks for a store at 0.453 of it (D-247).
This reads the decoded positions over the whole delay, 50 ms bins, and asks which sigma a
white-noise ball on the dataset's fitted store needs to reproduce their spread at short lags and
at long ones.

- Chen: the 58 sessions of the v2 fit with a sigma, each session's tuned decode rebuilt as the fit
  built it (``reading.instrument``), its drift trials over the 1.7 s delay, 34 bins, Chen's fitted
  store of 650ea8e. Lags 1 to 8 against 16 to 30.
- Inagaki: the 18 sessions of the v2 exploratory read with a sigma, their undisturbed trials as
  v1's analysis set holds them, the drift trials over the 2.0 s delay, 40 bins, Inagaki's own store
  fitted in that read (``reports/bio/inagaki_v2_exploratory``). Lags 1 to 8 against 16 to 36.

For each lag k the data's variance is the variance of z[t + k] - z[t] over every pair of delay bins
on the drift trials, as ``multi_lag_noise`` reads it. The simulated curve: each drift trial run 20
times from its own start, the mean of its first two decoded bins, as a white-noise ball on the
store at 1 ms steps reflecting at the store's range, each bin the ball's mean over the bin, and the
session's read error R, half the multi-lag intercept, added to each bin as white noise. The sigma
is every session's read sigma times one factor, run on a grid of factors from 0.2 to 2 in 27 steps
even in log and 1, with the same random numbers at every factor, and carried between them in log
factor. Pooled, each lag's variance is the sessions' variances weighted by their pairs, for the
data and the simulation alike. The short-lag factor is the one whose simulated curve is nearest
the data's over lags 1 to 8 by least squares, the long-lag factor the same over the long range,
and the ratio is the long-lag factor over the short-lag one, so the store's own confinement is in
both and the ratio is unit-free. The sigmas they imply are the factors times the pooled read
sigma, the sessions' read variances weighted by their drift trials (D-226). Intervals are 95% over
1,000 resamples of sessions. Each session's own factors are reported beside the pooled ones.

The reading, fixed before the run as D-248 gives it, on each dataset on its own. If the ratio's
interval lies below 1 and holds 0.453, the short-lag read is not the crossing sigma, whether
through coloured noise or confinement the short-lag fit missed, and the test does not separate
those two. If the ratio's interval holds 1, or lies wholly above 0.614, both are ruled out and the
misfit stays open. Anything else, the test cannot tell. Stated with it: the decode is trained on
the delay's last 600 ms and Chen's coding direction turns through the delay, its early and late
decoders correlating at 0.84 (D-225), so early-delay positions carry an error of axis the
simulation lacks, which adds long-lag variance to the data alone and works against a ratio below 1.
R is read off the line through lags 1 to 8, whose intercept the store's confinement bends.

Writes reports/bio/exploratory_noise_colour_d248.md and its run file.

    caffeinate -i uv run python scripts/bio/noise_colour_d248.py DATASET [DATASET ...]
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.interpolate import splev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chen_lifetime_exploratory as life
import engine_depth_d226 as d226
import named_datasets as nd

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import filtered

INAGAKI_READ = REPO_ROOT / "reports" / "bio" / "inagaki_v2_exploratory" / "runs"
INAGAKI_READ = INAGAKI_READ / "exploratory_read.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "exploratory_noise_colour_d248.md"
RUN = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_noise_colour_d248.json.gz"
BIN_S, DT_S = SETTINGS.bin_s, 0.001
REPS, RESAMPLES, SEED = 20, 1000, 20261103
FACTORS = np.unique(np.concatenate([np.geomspace(0.2, 2.0, 27), [1.0]]))
FINE = np.geomspace(FACTORS[0], FACTORS[-1], 361)
SHORT = (1, 8)
TARGET, TOP = 0.453, 0.614  # D-247's factor and the top of its interval
DATASETS: dict[str, dict[str, Any]] = {
    "chen2021": {"sample_s": reading.CHEN_SAMPLE_S, "span_s": chen.SPAN_S, "long": (16, 30)},
    "inagaki2019": {"sample_s": analysis_set.SAMPLE_S,
                    "span_s": analysis_set.SAMPLE_S + analysis_set.DELAY_S, "long": (16, 36)},
}  # fmt: skip
SHOWN = (1, 2, 4, 8, 12, 16, 20, 24, 30, 36)


#: The datasets D-248 named. A run names its own from these and fails on any other
#: (D-389 item 1).
NAMED = tuple(DATASETS)
RULING = "D-248"


def _gz(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def store(dataset: str) -> tuple[np.ndarray, np.ndarray, float, float]:
    """The dataset's fitted store as a drift on a fine grid over its range, and the range."""
    if dataset == "chen2021":
        rec = life._fit()["pooled"]
        lo, hi = (float(v) for v in rec["range"])
        beta = np.asarray(rec["shapes"]["coefficients"]["store"], dtype=float)
    else:
        rec = _gz(INAGAKI_READ)
        lo, hi = (float(v) for v in rec["range"])
        beta = np.asarray(rec["shapes"]["coefficients"]["store"], dtype=float)
    grid = np.linspace(lo, hi, 8001)
    return grid, np.asarray(splev(grid, filtered.spline_tck(beta, lo, hi))), lo, hi


def sessions(dataset: str) -> dict[str, dict[str, Any]]:
    """The sessions with a sigma and their recorded sigma and drift trials."""
    if dataset == "chen2021":
        rows = [r for r in life._fit()["sessions"] if not r["failure"]]
        return {r["session"]: {"sigma": r["sigma"], "drift": r["drift_trials"]} for r in rows}
    rows = [r for r in _gz(INAGAKI_READ)["sessions"] if not r["failure"]]
    return {r["session"]: {"sigma": r["sigma"], "drift": None} for r in rows}


def lag_curve(z: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """The variance of z[t + k] - z[t] over every pair of bins, and the pairs, for k = 1..lags."""
    var, pairs = np.empty(lags), np.empty(lags)
    for k in range(1, lags + 1):
        change = (z[:, k:] - z[:, :-k]).ravel()
        change = change[np.isfinite(change)]
        var[k - 1] = change.var(ddof=1)
        pairs[k - 1] = change.size
    return var, pairs


def simulate(z: np.ndarray, sigma: float, r: float, dataset: str, seed: int) -> np.ndarray:
    """The simulated curve at every factor, (factors, lags), white noise on the store from each
    trial's own start with the read error added, the same random numbers at every factor."""
    grid, drift, lo, hi = store(dataset)
    lags = DATASETS[dataset]["long"][1]
    start = np.nanmean(z[:, :2], axis=1)
    start = np.clip(np.repeat(start[np.isfinite(start)], REPS), lo + 1e-6, hi - 1e-6)
    per = round(BIN_S / DT_S)
    n_bins = z.shape[1]
    error = np.random.default_rng([seed, 1]).standard_normal((start.size, n_bins)) * np.sqrt(r)
    out = np.empty((FACTORS.size, lags))
    for j, f in enumerate(FACTORS):
        rng = np.random.default_rng([seed, 0])
        kick = f * sigma * np.sqrt(DT_S)
        x = start.copy()
        path = np.empty((start.size, n_bins))
        for b in range(n_bins):
            acc = np.zeros_like(x)
            for _ in range(per):
                x = x + np.interp(x, grid, drift) * DT_S + kick * rng.standard_normal(x.size)
                x = np.where(x > hi, 2 * hi - x, x)
                x = np.where(x < lo, 2 * lo - x, x)
                acc += x
            path[:, b] = acc / per
        out[j], _ = lag_curve(path + error, lags)
    return out


def one(job: tuple[str, str]) -> dict[str, Any]:
    """One session: its decode rebuilt, its delay's lag curve and the simulated curves."""
    dataset, sid = job
    cfg = DATASETS[dataset]
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    if dataset == "chen2021":
        rows, _ = reading.chen_rows(s)
        listed = lock.listed(dataset, sid)
        if any(int(i) in listed for i in s.trials["trial_id"][rows]):
            return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    else:
        a = analysis_set.build(s)
        rows = np.sort(np.concatenate([a.rows["correct"], a.rows["incorrect"]])).astype(np.int64)
    inst = reading.instrument(s, rows, dataset=dataset, span_s=cfg["span_s"])
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    lags = reading.noise(inst)
    if lags["sigma"] is None:
        return {"session": sid, "failure": "noise"}
    delay = (inst.starts >= cfg["sample_s"] - 1e-9) & (inst.starts + BIN_S <= cfg["span_s"] + 1e-9)
    z = inst.ml[np.ix_(inst.others, np.flatnonzero(delay))]
    r = lags["intercept"] / 2
    var, pairs = lag_curve(z, cfg["long"][1])
    sim = simulate(z, float(lags["sigma"]), r, dataset, reading.seed_of(dataset, sid, "d248"))
    return {"session": sid, "failure": "", "sigma": float(lags["sigma"]), "R": float(r),
            "drift_trials": int(inst.others.size), "bins": int(z.shape[1]),
            "data": var.tolist(), "pairs": pairs.tolist(), "sim": sim.tolist()}  # fmt: skip


def factor(data: np.ndarray, sim: np.ndarray, span: tuple[int, int]) -> float:
    """The factor whose simulated curve is nearest the data's over lags ``span`` by least squares,
    the simulated variances carried to the fine factors in log factor."""
    ks = np.arange(span[0] - 1, span[1])
    fine = np.stack([np.interp(np.log(FINE), np.log(FACTORS), sim[:, k]) for k in ks], axis=1)
    return float(FINE[int(np.argmin(((fine - data[ks]) ** 2).sum(axis=1)))])


def pooled(rows: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray]:
    w = np.array([r["pairs"] for r in rows])
    data = (np.array([r["data"] for r in rows]) * w).sum(axis=0) / w.sum(axis=0)
    sim = (np.array([r["sim"] for r in rows]) * w[:, None, :]).sum(axis=0) / w.sum(axis=0)
    return data, sim


def read_ratio(iv: list[float]) -> str:
    if iv[1] < 1.0 and iv[0] <= TARGET <= iv[1]:
        return "not the crossing sigma"
    if iv[0] <= 1.0 <= iv[1] or iv[0] > TOP:
        return "ruled out"
    return "cannot tell"


def summarise(dataset: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    span = DATASETS[dataset]["long"]
    data, sim = pooled(rows)
    f_short, f_long = factor(data, sim, SHORT), factor(data, sim, span)
    sig = np.array([r["sigma"] for r in rows])
    wt = np.array([r["drift_trials"] for r in rows], dtype=float)
    read = d226.pooled_sigma(sig, wt)
    draws = np.random.default_rng(SEED).integers(0, len(rows), size=(RESAMPLES, len(rows)))
    boot = []
    for d in draws:
        pick = [rows[i] for i in d]
        bd, bs = pooled(pick)
        fs, fl = factor(bd, bs, SHORT), factor(bd, bs, span)
        bread = d226.pooled_sigma(sig[d], wt[d])
        boot.append((fs, fl, fl / fs, fl * bread))
    b = np.array(boot)
    iv = {k: np.percentile(b[:, i], [2.5, 97.5]).tolist()
          for i, k in enumerate(("short", "long", "ratio", "sigma_long"))}  # fmt: skip
    own = [(factor(np.array(r["data"]), np.array(r["sim"]), SHORT),
            factor(np.array(r["data"]), np.array(r["sim"]), span)) for r in rows]  # fmt: skip
    ratios = np.array([fl / fs for fs, fl in own])
    one_at = int(np.flatnonzero(np.isclose(FACTORS, 1.0))[0])

    def at(f: float) -> list[float]:
        return [
            float(np.interp(np.log(f), np.log(FACTORS), sim[:, k])) for k in range(sim.shape[1])
        ]

    return {
        "sessions": len(rows), "pooled_read_sigma": read, "short": f_short, "long": f_long,
        "ratio": f_long / f_short, "sigma_short": f_short * read, "sigma_long": f_long * read,
        "intervals": iv, "reading": read_ratio(iv["ratio"]),
        "per_session": {"short": [x for x, _ in own], "long": [y for _, y in own],
                        "ratio_quartiles": np.percentile(ratios, [25, 50, 75]).tolist()},
        "curves": {"data": data.tolist(), "read": sim[one_at].tolist(), "short": at(f_short),
                   "long": at(f_long)},
    }  # fmt: skip


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    out: dict[str, Any] = {"commit": commit, "factors": FACTORS.tolist(), "datasets": {}}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for dataset in names:
            known = sessions(dataset)
            got = list(pool.map(one, [(dataset, sid) for sid in known]))
            rows = [g for g in got if not g["failure"]]
            for g in rows:
                assert np.isclose(g["sigma"], known[g["session"]]["sigma"]), g["session"]
            out["datasets"][dataset] = summarise(dataset, rows) | {
                "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
                "rows": rows}  # fmt: skip
            print(f"{dataset} done, {time.time() - start:.0f} s", flush=True)
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _iv(x: list[float], fmt: str = ".3f") -> str:
    return f"{x[0]:{fmt}} to {x[1]:{fmt}}"


def note(r: dict[str, Any]) -> list[str]:
    names = {"chen2021": "Chen", "inagaki2019": "Inagaki"}
    readings = {
        "not the crossing sigma": "the ratio's interval lies below 1 and holds 0.453, so the "
        "short-lag read is not the crossing sigma, whether through coloured noise or "
        "confinement the short-lag fit missed, which the test does not separate",
        "ruled out": "the ratio's interval holds 1 or lies wholly above 0.614, so coloured noise "
        "and missed confinement are both ruled out and the misfit stays open",
        "cannot tell": "the ratio's interval neither holds 0.453 below 1 nor holds 1 or lies "
        "wholly above 0.614, so the test cannot tell",
    }
    lines = [
        "# D-248, the colour of the noise",
        "",
        f"Exploratory, built by `scripts/bio/noise_colour_d248.py` at {r['commit'][:7]}, on "
        "undisturbed trials only, positions only. Each session's decode is rebuilt as its fit "
        "built it and read over the whole delay in 50 ms bins on its drift trials. The "
        "simulation is a white-noise ball on the dataset's fitted store from each trial's own "
        "start, 20 runs a trial, with the session's read error R added, at every session's read "
        "sigma times one factor. The short-lag and long-lag factors are those whose simulated "
        "curve is nearest the data's over each range, so the store's confinement is in both. "
        "Intervals are 95% over 1,000 resamples of sessions.",
        "",
        "| dataset | sessions | long lags | short-lag factor | long-lag factor | ratio | "
        "pooled read sigma | sigma the long lags imply |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for ds, x in r["datasets"].items():
        iv, span = x["intervals"], DATASETS[ds]["long"]
        lines.append(
            f"| {names[ds]} | {x['sessions']} | {span[0]} to {span[1]} | {x['short']:.3f} "
            f"({_iv(iv['short'])}) | {x['long']:.3f} ({_iv(iv['long'])}) | {x['ratio']:.3f} "
            f"({_iv(iv['ratio'])}) | {x['pooled_read_sigma']:.3f} | {x['sigma_long']:.3f} "
            f"({_iv(iv['sigma_long'])}) |"
        )
    lines += ["", "Behaviour asks for 0.453 of the read sigma, 0.341 to 0.614 (D-247), on Chen "
              "0.685 against the pooled read sigma 1.513.", ""]  # fmt: skip
    for ds, x in r["datasets"].items():
        cv = x["curves"]
        lags = [k for k in SHOWN if k <= len(cv["data"])]
        q = x["per_session"]["ratio_quartiles"]
        lines += [
            f"## {names[ds]}",
            "",
            "The pooled variance of the change in position against lag, the data beside the "
            "simulated ball at the read sigma and at the two fitted factors.",
            "",
            "| lag (bins) | data | white ball at the read sigma | at the short-lag factor | "
            "at the long-lag factor |",
            "|---|---|---|---|---|",
            *[f"| {k} | {cv['data'][k - 1]:.4f} | {cv['read'][k - 1]:.4f} | "
              f"{cv['short'][k - 1]:.4f} | {cv['long'][k - 1]:.4f} |" for k in lags],
            "",
            f"Each session on its own: the ratio's quartiles are {q[0]:.3f}, {q[1]:.3f} and "
            f"{q[2]:.3f}. Sessions left out: {', '.join(x['failed']) or 'none'}.",
            "",
            f"The reading fixed before the run: {readings[x['reading']]}.",
            "",
        ]  # fmt: skip
    lines += [
        "Stated with the reading: the decode is trained on the delay's last 600 ms and Chen's "
        "coding direction turns through the delay, its early and late decoders correlating at "
        "0.84 (D-225), so early-delay positions carry an error of axis the simulation lacks, "
        "which adds long-lag variance to the data alone and works against a ratio below 1. R is "
        "read off the line through lags 1 to 8, whose intercept the store's confinement bends.",
        "",
    ]  # fmt: skip
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
