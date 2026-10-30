"""D-226: depth reopened, two computations on unlocked data.

First, the shape of the error curve against delay on Inagaki's 34 random-delay sessions, undisturbed
trials only (``inagaki_delay_errors_exploratory.counts``). Each session's error rate at delay d is
a + (1 - a) F(d), a the session's own share of errors that no switch makes, constant over delay, and
F the share switched by d. Under a constant hazard F(d) = 1 - exp(-lambda d), the static store's
form. Under a decreasing hazard F(d) = 1 - exp(-(lambda d)^k) with k below 1, the Weibull form, in
which switching slows through the hold as a deepening store makes it. The two are nested at k = 1
and fitted by maximum likelihood to every session's counts at once, lambda and k shared and each
session's a its own, with the likelihood ratio and its chi-square p on one degree of freedom, and
k's 95% interval and the ratio's spread over 1,000 resamples of sessions.

Second, the law's lifetime: the median escape time between the plan wells of Chen's shared store
fit at one pooled sigma, the square root of the sessions' read variances averaged with their drift
trials as weights, run as #177 ran each session's (``toy.predict.lifetime``), and the error slope
it predicts on Inagaki's delays taken within session as D-198 takes it, beside the observed. Its
interval is over 1,000 resamples of Chen's sessions, the pooled sigma of each resample carried to a
lifetime by interpolating log lifetime against log sigma over a grid of sigmas each run in full.

Writes reports/bio/engine/depth_d226.md and its run file.

    caffeinate -i uv run python scripts/bio/engine_depth_d226.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chen_lifetime_exploratory as life
import inagaki_delay_errors_exploratory as ide

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import predict

OUT = REPO_ROOT / "reports" / "bio" / "engine"
DELAYS_RUN = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_delay_errors.json.gz"
RESAMPLES, SEED = 1000, 20261030
GRID = 9  # sigmas the lifetime is run at for the interpolation


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def arrays(cells: dict[str, dict[float, list[int]]]) -> tuple[Any, Any, Any, Any]:
    """Session index, delay, errors and trials of every session's delay cell."""
    s, d, e, n = [], [], [], []
    for i, mine in enumerate(cells.values()):
        for delay, (errors, trials) in mine.items():
            if trials:
                s.append(i)
                d.append(delay)
                e.append(errors)
                n.append(trials)
    return np.array(s), np.array(d, dtype=float), np.array(e, dtype=float), np.array(n, dtype=float)


def nll(x: Any, s: Any, d: Any, e: Any, n: Any, *, sessions: int, weibull: bool) -> float:
    a = 1 / (1 + np.exp(-x[:sessions]))
    lam = np.exp(x[sessions])
    k = np.exp(x[sessions + 1]) if weibull else 1.0
    f = 1 - np.exp(-((lam * d) ** k))
    p = np.clip(a[s] + (1 - a[s]) * f, 1e-9, 1 - 1e-9)
    return -float(np.sum(e * np.log(p) + (n - e) * np.log(1 - p)))


def fit(s: Any, d: Any, e: Any, n: Any, *, sessions: int, weibull: bool, x0: Any = None) -> Any:
    if x0 is None:
        rate = np.array([e[s == i].sum() / n[s == i].sum() for i in range(sessions)])
        base = np.log(np.clip(rate, 0.01, 0.9) / (1 - np.clip(rate, 0.01, 0.9)))
        x0 = np.concatenate([base, [np.log(0.03)], [0.0] if weibull else []])
    res = minimize(
        lambda x: nll(x, s, d, e, n, sessions=sessions, weibull=weibull), x0, method="L-BFGS-B"
    )
    return res.x, float(res.fun)


def hazard(cells: dict[str, dict[float, list[int]]]) -> dict[str, Any]:
    s, d, e, n = arrays(cells)
    m = len(cells)
    xc, fc = fit(s, d, e, n, sessions=m, weibull=False)
    xw, fw = fit(s, d, e, n, sessions=m, weibull=True, x0=np.concatenate([xc, [0.0]]))
    lr = 2 * (fc - fw)
    rng = np.random.default_rng(SEED)
    ks, lrs = [], []
    for _ in range(RESAMPLES):
        pick = rng.integers(0, m, m)
        rows = np.concatenate([np.flatnonzero(s == i) for i in pick])
        relabel = np.concatenate([np.full((s == i).sum(), j) for j, i in enumerate(pick)])
        args = (relabel, d[rows], e[rows], n[rows])
        bc, bfc = fit(*args, sessions=m, weibull=False, x0=np.concatenate([xc[pick], [xc[m]]]))
        bw, bfw = fit(*args, sessions=m, weibull=True, x0=np.concatenate([bc, [0.0]]))
        ks.append(float(np.exp(bw[m + 1])))
        lrs.append(2 * (bfc - bfw))
    return {
        "sessions": m, "cells": int(s.size),
        "constant": {"lambda": float(np.exp(xc[m])), "nll": fc},
        "decreasing": {"lambda": float(np.exp(xw[m])), "k": float(np.exp(xw[m + 1])), "nll": fw},
        "lr": lr, "p": float(chi2.sf(max(lr, 0.0), 1)),
        "k_interval": np.percentile(ks, [2.5, 97.5]).tolist(),
        "lr_interval": np.percentile(lrs, [2.5, 97.5]).tolist(),
        "share_k_below_1": float(np.mean(np.array(ks) < 1)),
    }  # fmt: skip


def _lifetime(sigma: float) -> float:
    fit_ = life._fit()
    store = life._store(fit_)
    lo, hi = fit_["pooled"]["range"]
    left, right, _, _ = life._pair(fit_)
    median, _ = predict.lifetime(
        lambda z: store.drift(z, 0), lambda z: np.full(np.shape(z), sigma), (left, right),
        lo=lo, hi=hi, dt=life.DT_S, runs=life.RUNS, cap_s=life.CAP_S, seed=SEED,
    )  # fmt: skip
    return float(median)


def pooled_sigma(sig: Any, w: Any) -> float:
    return float(np.sqrt(np.sum(w * sig**2) / np.sum(w)))


def law(cells: dict[str, dict[float, list[int]]]) -> dict[str, Any]:
    rows = [r for r in life._fit()["sessions"] if not r["failure"]]
    sig = np.array([r["sigma"] for r in rows])
    w = np.array([r["drift_trials"] for r in rows], dtype=float)
    sp = pooled_sigma(sig, w)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, sig.size, size=(RESAMPLES, sig.size))
    boot = np.array([pooled_sigma(sig[i], w[i]) for i in draws])
    grid = np.unique(
        np.concatenate([[sp], np.geomspace(boot.min() * 0.97, boot.max() * 1.03, GRID)])
    )
    with ProcessPoolExecutor(max_workers=3) as pool:
        lives = np.array(list(pool.map(_lifetime, grid.tolist())))
    tau = float(lives[np.argmin(np.abs(grid - sp))])
    boot_tau = np.exp(np.interp(np.log(boot), np.log(grid), np.log(lives)))
    delays = sorted({x for m in cells.values() for x in m})

    def slope(t: float) -> float:
        curve = {x: float(ide.predicted(np.array(x), t)) for x in delays}
        sl, wt = [], []
        for mine in cells.values():
            dd = np.array(sorted(mine))
            nn = np.array([mine[x][1] for x in dd], dtype=float)
            if (nn > 0).sum() < 2:
                continue
            sl.append(ide.slope(dd, np.array([curve[x] for x in dd]), nn))
            wt.append(nn.sum())
        return float(np.dot(sl, wt) / np.sum(wt))

    boot_slope = [slope(t) for t in boot_tau]
    return {
        "pooled_sigma": sp, "pooled_sigma_interval": np.percentile(boot, [2.5, 97.5]).tolist(),
        "median_sigma": float(np.median(sig)), "lifetime_s": tau,
        "lifetime_interval": np.percentile(boot_tau, [2.5, 97.5]).tolist(),
        "slope": slope(tau), "slope_interval": np.percentile(boot_slope, [2.5, 97.5]).tolist(),
        "grid": grid.tolist(), "grid_lifetimes": lives.tolist(),
    }  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    cells = ide.counts()
    observed = _gz(DELAYS_RUN)["within"]
    result = {
        "commit": commit,
        "observed": {"slope": observed["slope"], "interval": observed["interval"]},
        "hazard": hazard(cells),
        "law": law(cells),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "depth_d226.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(result) + "\n")
    write_note(result)
    return 0


def write_note(r: dict[str, Any]) -> None:
    h, lw, o = r["hazard"], r["law"], r["observed"]
    lines = [
        "# D-226: the shape of the error curve against delay, and the law's lifetime",
        "",
        f"Built by `scripts/bio/engine_depth_d226.py` at {r['commit'][:7]}, on unlocked data: "
        "Inagaki's undisturbed trials and Chen's fitted store. Intervals are 95% over 1,000 "
        "resamples of sessions.",
        "",
        "## The shape of the error curve",
        "",
        f"On {h['sessions']} random-delay sessions, {h['cells']} session-and-delay cells, each "
        "session's error rate a + (1 - a) F(d), a its own share of errors no switch makes. "
        "Constant "
        "hazard, F(d) = 1 - exp(-lambda d), against a Weibull hazard, F(d) = 1 - exp(-(lambda "
        "d)^k), nested at k = 1.",
        "",
        "| form | lambda per second | k | negative log-likelihood |",
        "|---|---|---|---|",
        f"| constant hazard | {h['constant']['lambda']:.4f} | 1 | {h['constant']['nll']:.2f} |",
        f"| Weibull hazard, falling when k is below 1 and rising above it | "
        f"{h['decreasing']['lambda']:.4f} | {h['decreasing']['k']:.3f} "
        f"({h['k_interval'][0]:.3f} to {h['k_interval'][1]:.3f}) | {h['decreasing']['nll']:.2f} |",
        "",
        f"The likelihood ratio is {h['lr']:.2f}, p = {h['p']:.3f} on one degree of freedom, "
        "and over "
        f"resamples of sessions it runs from {h['lr_interval'][0]:.2f} to "
        f"{h['lr_interval'][1]:.2f}, "
        f"with k below 1 in {100 * h['share_k_below_1']:.1f}% of them. A k below 1 is a "
        "hazard that "
        "falls through the hold. A mixture of trials or sessions with different constant hazards "
        "also gives a falling hazard in the pool, without any store deepening, and each session's "
        "own baseline answers only the part of that mixture that lies between sessions.",
        "",
        "## The law's lifetime",
        "",
        f"Chen's shared store at one pooled sigma, {lw['pooled_sigma']:.3f} "
        f"({lw['pooled_sigma_interval'][0]:.3f} to {lw['pooled_sigma_interval'][1]:.3f}), the "
        "square root of the 58 sessions' read variances weighted by their drift trials, against a "
        f"median sigma of {lw['median_sigma']:.3f}. Its median escape time between the plan "
        "wells is "
        f"{lw['lifetime_s']:.1f} s ({lw['lifetime_interval'][0]:.1f} to "
        f"{lw['lifetime_interval'][1]:.1f}), and the error slope that lifetime predicts on "
        f"Inagaki's delays, within session as D-198 takes it, is {100 * lw['slope']:.2f} "
        "points per "
        f"second ({100 * lw['slope_interval'][0]:.2f} to {100 * lw['slope_interval'][1]:.2f}), "
        f"against the observed {100 * o['slope']:.2f} ({100 * o['interval'][0]:.2f} to "
        f"{100 * o['interval'][1]:.2f}).",
        "",
        "| sigma | " + " | ".join(f"{x:.3f}" for x in lw["grid"]) + " |",
        "|---|" + "---|" * len(lw["grid"]),
        "| lifetime (s) | " + " | ".join(f"{x:.1f}" for x in lw["grid_lifetimes"]) + " |",
        "",
    ]
    (OUT / "depth_d226.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
