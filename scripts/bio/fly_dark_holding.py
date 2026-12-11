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
import scout_kim2017_step4 as s4

REPO = fp.REPO
OUT = REPO / "reports" / "bio" / "fly_dark_holding"
FREEZE = OUT / "freeze.txt"
Arr = np.ndarray

# The engine's k: the median over Kim 2017's 10 visual-environment flies' fitted k (D-365,
# reports/bio/fly_prediction/dark_holding.json.gz, summary.kim2017.k_median 0.2289). A derived
# number from flies already read, fixed before any of the 11 is opened (D-371).
K_HELD = 0.229
# The design's switches. Phase 2 ran the draft: the test at lags 2, 5 and 10 s on non-overlapping
# blocks, no flight rule, the raw read, the line on lags 1 to 8 volumes, a fly scored at 20 blocks
# in all. Phase 3 set them once, each beside the threat it answers in the protocol's threat table.
TEST_LAGS_S = (10.0, 20.0, 30.0)  # T33, T10, T32: 2 and 5 s dropped, 20 and 30 s added
PAIRS = "all"  # T31: every pair at the lag with both ends readable. "blocks": non-overlapping
MIN_BLOCKS = 20  # T31: pairs at each test lag for a fly to be scored
MIN_FLIES = 6
WRAPS = 5
P_HIT = 0.05
FLIGHT_RULE = True  # T2: a change admitted only when both ends and half its interior are flying
FLIGHT_INTERIOR = 0.5
STATIC_REMOVED = False  # T5, tried and withdrawn: each wedge less its STATIC_PCT percentile
STATIC_PCT = 10.0
RAW_FLOOR_SHARE = 0.3  # T5: a volume is unreadable when its raw vector length is under this share
RAW_FLOOR_PCT = 90.0  # of the trial's RAW_FLOOR_PCT percentile of raw vector length
FIT_LAGS_S = tuple(1.0 + 0.25 * i for i in range(9))  # T4, T18, T28: the line on lags 1 to 3 s


DESIGN_KEYS = (
    "K_HELD",
    "TEST_LAGS_S",
    "PAIRS",
    "MIN_BLOCKS",
    "MIN_FLIES",
    "FLIGHT_RULE",
    "FLIGHT_INTERIOR",
    "STATIC_REMOVED",
    "STATIC_PCT",
    "RAW_FLOOR_SHARE",
    "RAW_FLOOR_PCT",
    "FIT_LAGS_S",
)


def design() -> dict[str, Any]:
    """The design's switches as set, written into every record."""
    g = globals()
    return {k: list(g[k]) if isinstance(g[k], tuple) else g[k] for k in DESIGN_KEYS}


def blocks(read: Arr, lag: int, ok: Arr | None = None) -> tuple[Arr, Arr]:
    """The changes over ``lag`` volumes: every pair (PAIRS "all") or non-overlapping blocks from
    the stretch's first volume (PAIRS "blocks"), each where both ends are readable, with its start
    index. Under the flight rule ``ok`` marks the flying volumes and a change is admitted only
    when both ends are flying and at least FLIGHT_INTERIOR of its interior is."""
    r = np.asarray(read, dtype=float)
    if r.size <= lag:
        return np.array([]), np.array([])
    starts = np.arange(0, r.size - lag) if PAIRS == "all" else np.arange(0, r.size - lag, lag)
    y = np.asarray(fp.wrap(r[starts + lag] - r[starts]))
    m = np.isfinite(y)
    if FLIGHT_RULE and ok is not None:
        f = np.asarray(ok, dtype=float)
        c = np.concatenate([[0.0], np.cumsum(f)])
        interior = (c[starts + lag] - c[starts + 1]) / max(lag - 1, 1)
        m = m & (f[starts] > 0) & (f[starts + lag] > 0) & (interior >= FLIGHT_INTERIOR)
    return y[m], starts[m].astype(float)


def flying_mask(d: dict[str, Any]) -> Arr | None:
    """The trial's flying volumes under the flight rule, or None when the rule is off."""
    if not FLIGHT_RULE:
        return None
    if "flying" not in d:
        raise KeyError("the flight rule needs each trial's flying volumes")
    return np.asarray(d["flying"], dtype=bool)


def masked(d: dict[str, Any]) -> Arr:
    """The trial's phase with its resting volumes unreadable under the flight rule."""
    ph = np.asarray(d["phase"], dtype=float)
    ok = flying_mask(d)
    return ph if ok is None else np.where(ok, ph, np.nan)


def line_fit(reads: list[Arr], dts: list[float]) -> dict[str, Any]:
    """sigma (degrees a root second) and R (square degrees) by the line of the pooled mean square
    change against lag in seconds over FIT_LAGS_S, each trial's lag in volumes rounded from its
    own dt, every pair with both ends readable."""
    taus, var = [], []
    for lag_s in FIT_LAGS_S:
        ys, ts = [], []
        for r, dt in zip(reads, dts, strict=True):
            lag = max(1, round(lag_s / dt))
            y, _ = fp.lag_pairs([np.asarray(r, dtype=float)], lag)
            ys.append(y)
            ts.append(np.full(y.size, lag * dt))
        y = np.concatenate(ys)
        if y.size < 2:
            return {"sigma": float("nan"), "R": float("nan"), "variances": var, "lags_s": taus}
        var.append(float(np.mean(y**2)))
        taus.append(float(np.mean(np.concatenate(ts))))
    slope, icpt = np.polyfit(np.asarray(taus), np.asarray(var), 1)
    return {
        "sigma": float(math.sqrt(slope)) if slope > 0 else float("nan"),
        "R": float(max(icpt / 2, 0.0)),
        "variances": var,
        "lags_s": taus,
    }


def engine_form_fit(reads: list[Arr], dts: list[float], k: float) -> dict[str, Any]:
    """sigma and R under the engine's own form at k, on the same lags and pairs as `line_fit`:
    the pooled mean square change at each lag regressed on the engine's variance per unit sigma
    squared, averaged over the lag's pairs with their own start times, the intercept 2R."""
    basis, var = [], []
    for lag_s in FIT_LAGS_S:
        ys, bs = [], []
        for r, dt in zip(reads, dts, strict=True):
            lag = max(1, round(lag_s / dt))
            y, t0 = fp.lag_pairs([np.asarray(r, dtype=float)], lag)
            ys.append(y)
            bs.append(block_var(k, 1.0, 0.0, lag * dt, t0 * dt))
        y = np.concatenate(ys)
        if y.size < 2:
            return {"sigma": float("nan"), "R": float("nan"), "variances": var, "basis": basis}
        var.append(float(np.mean(y**2)))
        basis.append(float(np.mean(np.concatenate(bs))))
    slope, icpt = np.polyfit(np.asarray(basis), np.asarray(var), 1)
    return {
        "sigma": float(math.sqrt(slope)) if slope > 0 else float("nan"),
        "R": float(max(icpt / 2, 0.0)),
        "variances": var,
        "basis": basis,
    }


def phase_of(img: Arr, key: str) -> tuple[Arr, Arr, float]:
    """The phase of a dark trial's wedge image as the run stage reads it: the raw F of each
    volume's closing frame, the authors' population vector, the amplitude floor by D-273's rule on
    the trial's own permuted amplitudes, and under RAW_FLOOR_SHARE a second floor on the raw vector
    length (each volume less its median over the wedges, summed at the code's angles): a volume is
    unreadable when that length is under RAW_FLOOR_SHARE of the trial's RAW_FLOOR_PCT percentile,
    so that a dim volume whose concentration comes from a static pattern across the wedges is not
    read (T5). STATIC_REMOVED, each wedge less its STATIC_PCT percentile over the trial, was tried
    and withdrawn: it takes the held bump itself at its home wedges."""
    x = np.asarray(img, dtype=float)
    if STATIC_REMOVED:
        x = x - np.nanpercentile(x, STATIC_PCT, axis=0, keepdims=True)
    floor = float(s4.floor_of(x, np.random.default_rng(s4.seed(fp.FLOOR_SEED, key))))
    ph, amp = s4.pva(x)
    ok = (amp >= floor) & np.isfinite(ph)
    if RAW_FLOOR_SHARE > 0:
        xc = x - np.median(x, axis=1, keepdims=True)
        raw = np.abs((xc * np.exp(1j * s4.ANG)).sum(axis=1))
        ok &= raw >= RAW_FLOOR_SHARE * np.nanpercentile(raw, RAW_FLOOR_PCT)
    return np.where(ok, ph, np.nan), amp, floor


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
    """The fit on short lags only: g by the fly prediction protocol's gain fit, then on lags
    FIT_LAGS_S of the corrected read, the resting volumes unreadable under the flight rule, each
    model's own sigma and R under its own form: free drift's by the line (`line_fit`, the keys
    sigma and R), the engine's by its variance form at K_HELD (`engine_form_fit`, the keys
    sigma_engine and R_engine). No k is fitted here (D-371: the engine's k is K_HELD, and each
    fly's own k is exploratory, fitted beside by D-365's rule)."""
    phases = [masked(d) for d in darks]
    gain = fp.gain_fit(phases, [d["head"] for d in darks])
    g = gain["g"] if math.isfinite(gain["g"]) else 0.0
    reads = [
        fp.corrected(ph, d["head"], g, float(d["head"][0]))
        for ph, d in zip(phases, darks, strict=True)
    ]
    dts = [float(d.get("dt", dt)) for d in darks]
    line = line_fit(reads, dts)
    eng = engine_form_fit(reads, dts, K_HELD)
    allr = np.concatenate([d["phase"] for d in darks])
    return {
        "g": g,
        "gain_pairs": gain["pairs"],
        "sigma": line["sigma"],
        "R": line["R"],
        "sigma_engine": eng["sigma"],
        "R_engine": eng["R"],
        "line_variances": line["variances"],
        "line_lags_s": line["lags_s"],
        "engine_basis": eng["basis"],
        "unreadable": float(np.mean(~np.isfinite(allr))),
        "flying": float(np.mean(np.concatenate([d["flying"] for d in darks])))
        if FLIGHT_RULE
        else None,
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
    skip = ("line_variances", "line_lags_s", "engine_basis")
    out: dict[str, Any] = {"fit": {k: v for k, v in fit.items() if k not in skip}}
    pars = ("sigma", "R", "sigma_engine", "R_engine")
    ok = all(math.isfinite(fit[x]) for x in pars) and fit["sigma"] > 0 and fit["sigma_engine"] > 0
    reads = [fp.corrected(masked(d), d["head"], fit["g"], float(d["head"][0])) for d in darks]
    oks = [flying_mask(d) for d in darks]
    le, lf, per_lag = [], [], {}
    dts = [float(d.get("dt", dt)) for d in darks]
    for lag_s in TEST_LAGS_S:
        key = f"{lag_s:g}"
        if not any(r.size > round(lag_s / dti) for r, dti in zip(reads, dts, strict=True)):
            per_lag[key] = {"tau_s": lag_s, "blocks": 0, "not_read": "longer than every trial"}
            continue
        ys, t0s, taus = [], [], []
        for r, dti, fl in zip(reads, dts, oks, strict=True):
            lag = max(1, round(lag_s / dti))
            y, t0 = blocks(r, lag, fl)
            ys.append(y)
            t0s.append(t0 * dti)
            taus.append(np.full(y.size, lag * dti))
        y, t0, tau = np.concatenate(ys), np.concatenate(t0s), np.concatenate(taus)
        per_lag[key] = {
            "tau_s": lag_s,
            "blocks": int(y.size),
            "rms_measured": float(np.sqrt(np.mean(y**2))) if y.size else None,
        }
        if not ok or not y.size:
            continue
        ve = block_var(k_held, fit["sigma_engine"], fit["R_engine"], tau, t0)
        vf = block_var(0.0, fit["sigma"], fit["R"], tau, t0)
        per_lag[key] |= {
            "rms_engine": float(np.sqrt(np.mean(ve))),
            "rms_free": float(np.sqrt(np.mean(vf))),
        }
        le.append(wrapped_log_density(y, ve))
        lf.append(wrapped_log_density(y, vf))
    n = sum(v["blocks"] for v in per_lag.values())
    read = [v for v in per_lag.values() if "not_read" not in v]
    enough = bool(read) and all(v["blocks"] >= MIN_BLOCKS for v in read)
    out |= {"lags": per_lag, "blocks": n, "scored": bool(ok and enough)}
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
    line fitted on FIT_LAGS_S: the fingerprint of a read error that is not white is a curve that
    rises over the short lags and flattens below the line by 1 to 3 s."""
    fit = fit_short(darks, dt)
    reads = [fp.corrected(masked(d), d["head"], fit["g"], float(d["head"][0])) for d in darks]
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
