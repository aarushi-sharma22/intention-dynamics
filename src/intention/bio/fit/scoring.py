"""Held-out scoring of the Inagaki fit, section 7 of the preregistration as Amendments 1 and 2
amend it (D-131, #128). Run once, after Aarushi wrote "score".

The score half is decoded with each session's own instrument, its tuning curves, rescaling and
filter dynamics, exactly as the fit's trials were (``session.SessionFit``).

- The primary outcome. For each scored trial and each pair of consecutive bins in the
  decision-3 window from its light off, the log density of the next decoded position given the
  current one under each model, Gaussian with mean the position plus the drift times the bin
  width and variance sigma^2 dt + 2R, every bin scored (D-115, D-120), through
  ``ablation.path_log_likelihood``, the toy's path test. A session without a sigma is left out
  (D-123). The score sums over the full-power conditions, each condition's score reported apart
  (section 7, Amendment 1).
- Pass and fail, as Aarushi ruled before scoring (D-131). The margin over single_well is the
  store's path log-likelihood less single_well's, less the store spline's effective degrees of
  freedom, and the margin over cue_driven is the plain difference. Both are summed over
  sessions, and each bootstrap resample sums the drawn sessions' terms. The best rival gives
  the smaller pooled margin. The store passes when that margin's 95% percentile interval over
  1,000 resamples of sessions lies wholly above zero (section 9).
- Switching. Each scored trial's start is the filtered decode over decision 8's read window
  after light off, and 1,000 forward runs per model give its four class shares (D-91), with
  the toy's rewind and pause widths. The observed class, as Aarushi ruled before scoring
  (D-131), is switch when the lick lies on the other side of zero, the axis's midpoint between
  the training trials' ends, from the trial's decoded position at light onset, read causally,
  and recover otherwise. No-response trials are left out with their count. The lick is the one
  outcome the scoring function returns (section 5).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.format import Session
from intention.bio.fit import analysis_set, secondary
from intention.bio.fit.analysis_set import AnalysisSet
from intention.bio.fit.session import READ_S, SETTINGS, SPAN_S, SessionFit, log_likelihoods
from intention.bio.toy import ablation, predict
from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.config import load_config
from intention.bio.toy.routes import projection, tuned
from intention.bio.toy.simulate import SILENCED_CLASSES

Array = npt.NDArray[np.float64]
MODELS = predict.MODELS
RUNS = 1000
FORWARD_DT_S = 0.001  # the toy simulator's step
RESAMPLES = 1000
LEVEL = 0.95


def seed_of(tag: str) -> int:
    digest = hashlib.sha256(f"inagaki2019/scoring/{tag}".encode()).digest()
    return int.from_bytes(digest[:8], "big") % 2**63


@dataclass
class ScoreHalf:
    """One session's score half, decoded with the fit's instrument."""

    rows: npt.NDArray[np.int64]  # rows of the session's trials table
    trial_ids: npt.NDArray[np.int64]
    side: npt.NDArray[np.int8]
    power: Array
    off: Array  # light off at the end of the ramp, from the cut's start
    onset: Array
    full_end: Array
    ml: Array  # rescaled maximum-likelihood decode
    filtered: Array  # rescaled filtered decode, for the read


def decode(session: Session, aset: AnalysisSet, fit: SessionFit) -> ScoreHalf:
    """The score half decoded with the session's tuning curves, rescaling and filter."""
    if fit.curves is None or fit.own is None or not fit.own.ok:
        raise ValueError(f"{fit.session_id}: the fit has no instrument to decode with")
    st = SETTINGS
    t = session.trials
    rows = aset.rows["score half"]
    cut = t["t_go"][rows] - SPAN_S
    n_base = round(SPAN_S / BASE_BIN_S)
    counts = analysis_set.base_counts(session, rows, cut, n_base, BASE_BIN_S)
    present = analysis_set.recording(session, rows)
    binned = coarsen(counts, round(st.bin_s / BASE_BIN_S))
    loglik = log_likelihoods(fit.curves, binned, present, st.bin_s)
    ml_raw = tuned.ml_decode(fit.curves, loglik)
    filtered_raw = tuned.forward_filter(
        fit.curves.grid, loglik, fit.own.drift_at, fit.own.noise_at, st.bin_s
    )

    def rescaled(x: Array, scale: tuple[float, float]) -> Array:
        m_right, m_left = scale
        out: Array = (2.0 * x - (m_right + m_left)) / (m_right - m_left)
        return out

    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    return ScoreHalf(
        rows, t["trial_id"][rows].astype(np.int64), side, aset.power[rows],
        aset.off_s[rows] - cut, aset.onset_s[rows] - cut, aset.full_end_s[rows] - cut,
        rescaled(ml_raw, fit.scale), rescaled(filtered_raw, fit.scale_filtered),
    )  # fmt: skip


def scored_bins(fit: SessionFit, half: ScoreHalf) -> npt.NDArray[np.bool_]:
    """Each scored trial's bins in the decision-3 window from its light off."""
    return fit.window[None, :] & (fit.starts[None, :] >= half.off[:, None] - 1e-9)


def path(fit: SessionFit, half: ScoreHalf) -> dict[str, Any]:
    """Each model's path log-likelihood on the score half, by condition, with the variance,
    sigma, R and the store's effective degrees of freedom."""
    st = fit.store
    sigma = float(st.pooled_noise)
    reading = float(st.noise_lags["intercept"]) / 2
    variance = sigma**2 * SETTINGS.bin_s + 2 * reading
    usable = scored_bins(fit, half)
    out: dict[str, Any] = {
        "sigma": sigma,
        "R": reading,
        "variance": variance,
        "edf": float(projection.spline_edf(st)),
        "conditions": {},
    }
    for power in sorted({float(p) for p in half.power}):
        mine = np.isclose(half.power, power)
        entry: dict[str, Any] = {"trials": int(mine.sum())}
        for model in MODELS:
            drift, _ = predict.model_of(st, model)
            ll, pairs = ablation.path_log_likelihood(
                half.ml[mine], usable[mine], side=half.side[mine], drift=drift,
                variance=variance, bin_s=SETTINGS.bin_s,
            )  # fmt: skip
            entry[model] = ll
            entry["pairs"] = pairs
        out["conditions"][f"{power:g}"] = entry
    for model in MODELS:
        out[model] = sum(c[model] for c in out["conditions"].values())
    out["pairs"] = sum(c["pairs"] for c in out["conditions"].values())
    out["trials"] = int(half.rows.size)
    return out


def margins(paths: list[dict[str, Any]]) -> dict[str, Any]:
    """The pooled margins over each rival, their 95% bootstrap intervals over sessions, the
    best rival and the verdict of section 9 as ruled (D-131)."""
    terms = {
        "single_well": np.array([p["store"] - p["single_well"] - p["edf"] for p in paths]),
        "cue_driven": np.array([p["store"] - p["cue_driven"] for p in paths]),
    }
    rng = np.random.default_rng(seed_of("bootstrap"))
    draws = rng.integers(0, len(paths), size=(RESAMPLES, len(paths)))
    out: dict[str, Any] = {"resamples": RESAMPLES, "sessions": len(paths)}
    lo_q, hi_q = 100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2
    for rival, term in terms.items():
        sums = term[draws].sum(axis=1)
        lo, hi = np.percentile(sums, [lo_q, hi_q])
        out[rival] = {"margin": float(term.sum()), "interval": [float(lo), float(hi)]}
    out["likelihood_ratio_single_well"] = float(sum(p["store"] - p["single_well"] for p in paths))
    out["penalty"] = float(sum(p["edf"] for p in paths))
    best = min(terms, key=lambda r: out[r]["margin"])
    lo, hi = out[best]["interval"]
    out["best_rival"] = best
    out["verdict"] = "pass" if lo > 0 else "fail"
    out["interval_side"] = "above zero" if lo > 0 else ("below zero" if hi < 0 else "across zero")
    return out


def condition_margins(paths: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Each condition's summed log-likelihoods, pairs and trials over the scored sessions."""
    out: dict[str, dict[str, float]] = {}
    for p in paths:
        for power, c in p["conditions"].items():
            row = out.setdefault(power, {"trials": 0, "pairs": 0, **{m: 0.0 for m in MODELS}})
            row["trials"] += c["trials"]
            row["pairs"] += c["pairs"]
            for m in MODELS:
                row[m] += c[m]
    return out


def switching(
    fit: SessionFit, half: ScoreHalf, outcomes: dict[int, tuple[str, str]], seed: int
) -> dict[str, Any]:
    """Each model's predicted class shares on the score half against the observed class, the
    binary log-likelihood of switch against not switch and the four-class confusion."""
    cfg = load_config()
    licks = np.array([outcomes[int(i)][1] for i in half.trial_ids])
    lick = np.where(licks == "right", 1, np.where(licks == "left", -1, 0))
    keep = lick != 0
    rows = np.flatnonzero(keep)
    start, at_onset, origin = predict.reads(
        half.filtered, rows, half.off[keep], half.onset[keep], bin_s=SETTINGS.bin_s, read_s=READ_S
    )
    before = np.where(at_onset >= 0, 1, -1)
    observed = np.where(lick[keep] == before, "recover", "switch")
    switched = observed == "switch"
    out: dict[str, Any] = {
        "trials": int(keep.sum()),
        "no_response": int((~keep).sum()),
        "observed": observed.tolist(),
        "power": half.power[keep].tolist(),
    }
    for m, model in enumerate(MODELS):
        shares, ridge = predict.class_probabilities(
            fit.store, model, start, start_s=half.off[keep], onset=at_onset, origin=origin,
            side=half.side[keep], go_s=fit.go, dt=FORWARD_DT_S, runs=RUNS, seed=seed + m,
            rewind_within=cfg.outcome.rewind_within, pause_within=cfg.outcome.pause_within,
        )  # fmt: skip
        p = shares[:, SILENCED_CLASSES.index("switch")]
        out[model] = {
            "p": p.tolist(),
            "log_likelihood": predict.log_likelihood(p, switched, RUNS),
            "confusion": predict.confusion(observed, shares),
            "ridge_reference": ridge,
        }
    return out


def endpoints_against_undisturbed(
    fit: SessionFit, half: ScoreHalf, outcomes: dict[int, tuple[str, str]]
) -> dict[str, list[float]]:
    """The score half's correct trials' endpoints, normalised by the session's undisturbed
    correct drift trials' medians, by instructed side."""
    end = secondary._end_bins(fit)
    rows = fit.store.drift_trials[fit.correct[fit.store.drift_trials]]
    tail = fit.ml[np.ix_(rows, np.flatnonzero(end))].mean(axis=1)
    right = fit.side[rows] == 1
    m_right, m_left = float(np.median(tail[right])), float(np.median(tail[~right]))
    correct = np.array([outcomes[int(i)][0] == "correct" for i in half.trial_ids])
    mine = half.ml[np.ix_(np.flatnonzero(correct), np.flatnonzero(end))].mean(axis=1)
    norm = (mine - m_left) / (m_right - m_left)
    side = half.side[correct]
    return {"right": norm[side == 1].tolist(), "left": norm[side == -1].tolist()}


def funnelling(fit: SessionFit, half: ScoreHalf) -> dict[str, Any]:
    """Funnelling of section 7 on the score half's positions, each model's predicted rate at
    the window's first bin beside the observed slope."""
    store = fit.store
    cols = np.flatnonzero(fit.window)
    out: dict[str, Any] = {}
    for name, s in (("right", 1), ("left", -1)):
        z_all = half.ml[half.side == s]
        if z_all.shape[0] < 3:
            continue
        variance = z_all.var(axis=0, ddof=1)
        slope = float(np.polyfit(fit.starts[cols], variance[cols], 1)[0])
        z = z_all[:, cols[0]]
        sides = np.full(z.size, s, dtype=np.int8)
        rates = {}
        for model in MODELS:
            drift, _ = predict.model_of(store, model)
            f = drift(z[:, None], sides)[:, 0]
            rates[model] = float(2 * np.cov(z, f)[0, 1] + store.pooled_noise**2)
        out[name] = {"trials": int(z.size), "slope": slope, "predicted_rate": rates}
    return out


def recovery(fit: SessionFit, half: ScoreHalf) -> dict[str, Any]:
    """The recovery endpoint on the score half, per power, against the undisturbed drift
    trials' selectivity."""
    control_rows = fit.store.drift_trials
    control = secondary._selectivity(fit.ml[control_rows], fit.side[control_rows])
    full_end = float(half.full_end.mean())
    out: dict[str, Any] = {}
    for power in sorted({float(p) for p in half.power}):
        mine = np.isclose(half.power, power)
        sides = half.side[mine]
        entry: dict[str, Any] = {"trials": int(mine.sum()), "seconds": None}
        if min(int(np.sum(sides == 1)), int(np.sum(sides == -1))) >= 2:
            sel = secondary._selectivity(half.ml[mine], sides)
            entry["seconds"] = secondary._first_recovered(sel, control, fit.starts, full_end)
        out[f"{power:g}"] = entry
    return out
