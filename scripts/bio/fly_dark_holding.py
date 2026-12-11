"""The dark holding prediction on Kim 2017's 11 unseen flies (D-371, D-372): the test's numbers.

The reader and the fit on short lags are the fly prediction protocol's (`fly_prediction`: the
volumes, the population vector phase, the amplitude floor, the turning correction g and the line
on lags 1 to 8 for sigma and R). This module adds the test: non-overlapping blocks at the test
lags, each block's wrapped change scored under the engine holding at K_HELD toward the trial's
start place and under free drift, each a wrapped normal with mean 0 and the model's variance, D
per fly as the engine's mean log density less free drift's, and the exact sign-flip test over
flies on the mean of D. The 11 flies are opened only by the run stage on her "score".
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import fly_prediction as fp
import numpy as np

REPO = fp.REPO
OUT = REPO / "reports" / "bio" / "fly_dark_holding"
FREEZE = OUT / "freeze.txt"
Arr = np.ndarray

# The engine's k: the median over Kim 2017's 10 visual-environment flies' fitted k (D-365,
# reports/bio/fly_prediction/dark_holding.json.gz, summary.kim2017.k_median 0.2289). A derived
# number from flies already read, fixed before any of the 11 is opened (D-371).
K_HELD = 0.229
TEST_LAGS_S = (2.0, 5.0, 10.0)  # 16, 40 and 79 volumes at 0.126 s a volume
MIN_BLOCKS = 20
MIN_FLIES = 6
WRAPS = 5
P_HIT = 0.05


def blocks(read: Arr, lag: int) -> tuple[Arr, Arr]:
    """Non-overlapping blocks of ``lag`` volumes from the stretch's first volume: each block's
    wrapped change where both ends are readable, and the block's start index."""
    r = np.asarray(read, dtype=float)
    starts = np.arange(0, r.size - lag, lag)
    y = np.asarray(fp.wrap(r[starts + lag] - r[starts]))
    m = np.isfinite(y)
    return y[m], starts[m].astype(float)


def block_var(k: float, sigma: float, r: float, tau: Arr | float, t0: Arr) -> Arr:
    """Each block's variance under a bump that started at its place at time 0 and moves by the
    basin's equation at k: the fly prediction protocol's form per block, 2R on the read."""
    s2 = sigma**2
    tau = np.asarray(tau, dtype=float) * np.ones_like(np.asarray(t0, dtype=float))
    if k < 1e-9:
        return np.asarray(s2 * tau + 2 * r)
    a = (1 - np.exp(-k * tau)) ** 2 * s2 * (1 - np.exp(-2 * k * np.asarray(t0))) / (2 * k)
    b = s2 * (1 - np.exp(-2 * k * tau)) / (2 * k)
    return np.asarray(a + b + 2 * r)


def wrapped_log_density(y: Arr, v: Arr) -> Arr:
    """The wrapped normal's log density at y degrees, mean 0, variance v, over WRAPS turns."""
    m = np.arange(-WRAPS, WRAPS + 1) * 360.0
    yy = np.asarray(y)[:, None] + m[None, :]
    vv = np.asarray(v)[:, None]
    dens = np.exp(-(yy**2) / (2 * vv)) / np.sqrt(2 * math.pi * vv)
    return np.asarray(np.log(np.maximum(dens.sum(axis=1), 1e-300)))


def fit_short(darks: list[dict[str, Any]], dt: float) -> dict[str, Any]:
    """The fit on short lags only: g by the fly prediction protocol's gain fit, sigma and R by its
    line on lags 1 to 8 volumes of the corrected read. No k is fitted here (D-371: the engine's k
    is K_HELD, and each fly's own k is exploratory, fitted beside by `fly_prediction.k_fit`)."""
    gain = fp.gain_fit([d["phase"] for d in darks], [d["head"] for d in darks])
    g = gain["g"] if math.isfinite(gain["g"]) else 0.0
    reads = [fp.corrected(d["phase"], d["head"], g, float(d["head"][0])) for d in darks]
    line = fp.line_fit(reads, dt)
    allr = np.concatenate([d["phase"] for d in darks])
    return {
        "g": g,
        "gain_pairs": gain["pairs"],
        "sigma": line["sigma"],
        "R": line["R"],
        "line_variances": line["variances"],
        "unreadable": float(np.mean(~np.isfinite(allr))),
        "volumes": int(allr.size),
        "dt": dt,
    }


def score_fly(
    darks: list[dict[str, Any]],
    dt: float,
    *,
    k_held: float = K_HELD,
    fit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """One fly's scores. ``darks`` are its dark trials, each ``phase`` (nan where unreadable) and
    ``head``. The fit on short lags is `fit_short` unless a frozen one is given."""
    if fit is None:
        fit = fit_short(darks, dt)
    out: dict[str, Any] = {"fit": {k: v for k, v in fit.items() if k != "line_variances"}}
    ok = all(math.isfinite(fit[x]) for x in ("sigma", "R")) and fit["sigma"] > 0
    reads = [fp.corrected(d["phase"], d["head"], fit["g"], float(d["head"][0])) for d in darks]
    le, lf, per_lag = [], [], {}
    dts = [float(d.get("dt", dt)) for d in darks]
    for lag_s in TEST_LAGS_S:
        ys, t0s, taus = [], [], []
        for r, dti in zip(reads, dts, strict=True):
            lag = max(1, round(lag_s / dti))
            y, t0 = blocks(r, lag)
            ys.append(y)
            t0s.append(t0 * dti)
            taus.append(np.full(y.size, lag * dti))
        y, t0, tau = np.concatenate(ys), np.concatenate(t0s), np.concatenate(taus)
        key = f"{lag_s:g}"
        per_lag[key] = {
            "tau_s": lag_s,
            "blocks": int(y.size),
            "rms_measured": float(np.sqrt(np.mean(y**2))) if y.size else None,
        }
        if not ok or not y.size:
            continue
        ve = block_var(k_held, fit["sigma"], fit["R"], tau, t0)
        vf = block_var(0.0, fit["sigma"], fit["R"], tau, t0)
        per_lag[key] |= {
            "rms_engine": float(np.sqrt(np.mean(ve))),
            "rms_free": float(np.sqrt(np.mean(vf))),
        }
        le.append(wrapped_log_density(y, ve))
        lf.append(wrapped_log_density(y, vf))
    n = sum(v["blocks"] for v in per_lag.values())
    out |= {"lags": per_lag, "blocks": n, "scored": bool(ok and n >= MIN_BLOCKS)}
    if ok and le:
        e, f = np.concatenate(le), np.concatenate(lf)
        out |= {"engine": float(e.mean()), "free": float(f.mean()), "D": float(e.mean() - f.mean())}
    return out


EXACT_FLIPS_MAX = 16
FLIP_DRAWS = 200_000


def sampled_sign_flip_p(d: list[float]) -> float:
    """The sign-flip p by FLIP_DRAWS random sign patterns, for sets too large to enumerate (the
    controls on many flies). The 11 flies always take the exact test."""
    x = np.asarray(d, dtype=float)
    rng = np.random.default_rng(20261211)
    signs = rng.choice([-1.0, 1.0], size=(FLIP_DRAWS, x.size))
    flips = (signs * x).mean(axis=1)
    return float((np.sum(flips >= x.mean() - 1e-12) + 1) / (FLIP_DRAWS + 1))


def test(per_fly: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The one test: the exact sign-flip test on the mean of D over the scored flies, one-sided
    for a positive mean, a hit at p of P_HIT or less, not run under MIN_FLIES scored flies."""
    sc = {n: f for n, f in per_fly.items() if f.get("scored")}
    d = [f["D"] for f in sc.values()]
    out: dict[str, Any] = {"flies": len(sc), "of": len(per_fly), "run": len(sc) >= MIN_FLIES}
    if not out["run"]:
        return out | {"hit": None, "p": None, "mean_D": None}
    p = fp.sign_flip_p(d) if len(d) <= EXACT_FLIPS_MAX else sampled_sign_flip_p(d)
    return out | {
        "mean_D": float(np.mean(d)),
        "p": p,
        "hit": bool(p <= P_HIT),
        "positive": int(sum(x > 0 for x in d)),
    }


def shuffled_in_time(
    darks: list[dict[str, Any]], rng: np.random.Generator, block: int = 1
) -> list[dict[str, Any]]:
    """The second negative control: each trial's changes between consecutive readable volumes
    shuffled in time and re-summed from the trial's first readable place, the unreadable volumes
    kept where they were, the heading left as it was so the correction changes nothing new. With
    ``block`` above 1 the changes are shuffled in runs of that many, which keeps any colour of the
    read error below the run's length and removes holding beyond it."""
    out = []
    for d in darks:
        ph = np.asarray(d["phase"], dtype=float)
        ok = np.isfinite(ph)
        idx = np.flatnonzero(ok)
        new = np.full(ph.shape, np.nan)
        if idx.size > 1:
            steps = np.asarray(fp.wrap(np.diff(ph[idx])))
            if block > 1:
                n = steps.size - steps.size % block
                runs = steps[:n].reshape(-1, block)
                steps = np.concatenate([runs[rng.permutation(runs.shape[0])].ravel(), steps[n:]])
            else:
                steps = rng.permutation(steps)
            new[idx] = fp.wrap(ph[idx[0]] + np.concatenate([[0.0], np.cumsum(steps)]))
        out.append({k: v for k, v in d.items() if k != "phase"} | {"phase": new})
    return out


def lag_curve(darks: list[dict[str, Any]], dt: float, lags: int = 24) -> dict[str, Any]:
    """The mean square change of the corrected read at lags 1 to ``lags`` volumes against the
    line fitted on lags 1 to 8: the fingerprint of a read error that is not white is a curve that
    rises over the short lags and flattens below the line by 1 to 3 s."""
    fit = fit_short(darks, dt)
    reads = [fp.corrected(d["phase"], d["head"], fit["g"], float(d["head"][0])) for d in darks]
    ms = []
    for lag in range(1, lags + 1):
        y, _ = fp.lag_pairs(reads, lag)
        ms.append(float(np.mean(y**2)) if y.size > 1 else None)
    ok = math.isfinite(fit["sigma"])
    line = [
        fit["sigma"] ** 2 * lag * dt + 2 * fit["R"] if ok else None for lag in range(1, lags + 1)
    ]
    return {"dt": dt, "mean_square": ms, "line": line, "sigma": fit["sigma"], "R": fit["R"]}


def wrap_steps(read: np.ndarray) -> np.ndarray:
    """The wrapped changes between consecutive values."""
    return np.asarray(fp.wrap(np.diff(np.asarray(read, dtype=float))))


def write_freeze(path: Path, sha: str) -> None:
    path.write_text(sha + "\n")
