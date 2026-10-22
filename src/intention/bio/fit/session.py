"""Stages 2 to 5 of the real-data fit for one Inagaki session, on the estimator of section 8 of
the preregistration, with the toy's code wherever the toy has it (#128).

Every trial of the analysis set is cut from 3.15 s before its go cue, the sample epoch and the
2 s delay, to the go cue, in 10 ms base bins, and binned at decision 1's 50 ms. The score half
of the held-out list is not read: its spikes are never binned here, so nothing in this module can
score it (D-127).

- The positions (stage 2). Route A's projection is the initial estimate (D-89), built on decision
  2's training half of the undisturbed correct trials, drawn equal by side with a seed from the
  session's id. The tuned decode follows ``intention.bio.toy.routes.tuned`` (D-107) with one
  change for real units, which do not all record every trial: a unit's tuning curve uses only the
  training bins of trials it records, and a trial's likelihood only the units that record it, so
  that a unit outside its recording span counts as unrecorded, not as silent (D-72). For Route A's
  projection, which needs every unit, an unrecorded unit's rate is its mean rate in that bin over
  the trials it records. The forward filter steps with A-plus's drift and multi-lag noise fitted
  on the unscaled decode, and both decodes are rescaled as the error budget rescales them, so
  that the training trials' mean over the last 100 ms of the delay is +1 on right trials and -1
  on left (T-T11).
- The dynamics (stage 3). A-plus is fitted on the rescaled maximum-likelihood decode with the
  fit half's recovery phases, at 0.2 and 0.3 mW, from the inferred light off at the end of the
  ramp to the go cue (decisions 6 and 8, D-38, section 8), through
  ``projection.fit_on_positions``, exactly as the toy's path test fitted it.
  The read at light off, for the fit half, is the filtered decode's mean over decision 8's 50 ms
  window, from bins up to its end (D-108).
- The noise (stage 4). The multi-lag line through lags 1 to 8 on the fitting bins (D-125) gives
  sigma, from its slope, and the reading error R, half its intercept. A session whose slope is not
  positive has no sigma and no fit (D-123). A session passes the noise gate when it has a sigma
  and its intercept-to-slope ratio is at most 200 bins (section 8).
- The landscapes (stage 5). The store is the fitted spline, single_well the drift -k z and
  cue_driven the drift -k (z - c side), all from the same pairs and sharing sigma and R (D-120).
  The store's effective degrees of freedom are its nested penalty (D-116). Margin and lifetime
  follow D-89: the narrower margin, and the median first passage between two bottoms over 1,000
  runs from each at 1 ms, capped at 60 s.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.ndimage import gaussian_filter1d

from intention.bio.data.format import Session
from intention.bio.fit import analysis_set
from intention.bio.fit.analysis_set import DATASET, DELAY_S, SAMPLE_S, AnalysisSet
from intention.bio.toy import predict, score
from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.routes import projection, tuned

Array = npt.NDArray[np.float64]

SETTINGS = projection.Settings()  # decisions 1 to 3 at their fixed values
SPAN_S = SAMPLE_S + DELAY_S  # every trial from sample onset to the go cue
READ_S = 0.05  # decision 8
RATIO_LIMIT = 200.0  # section 8's threshold
LIFETIME_DT_S = 0.001  # the toy simulator's step, at which D-89's lifetimes ran
LIFETIME_RUNS = 1000
LIFETIME_CAP_S = 60.0


def seed_of(session_id: str, tag: str) -> int:
    """A seed from the first 8 bytes of the SHA-256 of dataset/session_id/tag, as the held-out
    split seeds itself from dataset/session_id (section 5)."""
    digest = hashlib.sha256(f"{DATASET}/{session_id}/{tag}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


@dataclass
class SessionFit:
    """One session's fit. Rows index ``trial_rows``, the session's analysis-set trials in the
    order correct, incorrect, fit half."""

    session_id: str
    units: int
    trial_rows: npt.NDArray[np.int64]
    side: npt.NDArray[np.int8]
    silenced: npt.NDArray[np.bool_]
    correct: npt.NDArray[np.bool_]
    power: Array
    off: Array  # light off at the end of the ramp, from the cut's start, silenced rows only
    full_end: Array
    onset: Array
    starts: Array
    window: npt.NDArray[np.bool_]
    go: float
    ml: Array = field(repr=False)  # rescaled maximum-likelihood decode, trials x bins
    filtered: Array | None = field(repr=False)  # rescaled filtered decode, for the read
    store: projection.Fit = field(repr=False)
    recovery: dict[int, float] = field(default_factory=dict)
    seeds: dict[str, int] = field(default_factory=dict)
    lifetime: tuple[float, int] | None = None
    reads: Array | None = None  # the fit half's read at light off (decision 8)
    # the instrument, kept so that the score half is decoded exactly as the fit's trials
    curves: tuned.Tuning | None = field(default=None, repr=False)
    scale: tuple[float, float] = (np.nan, np.nan)  # the rescaling's right and left means
    scale_filtered: tuple[float, float] = (np.nan, np.nan)  # the same for the filtered read
    own: projection.Fit | None = field(default=None, repr=False)  # the filter's dynamics

    def recovery_positions(self) -> Array:
        """The fit half's decoded positions in its recovery phases, from the first bin that
        starts at or after light off to the go cue."""
        inside = self.starts + SETTINGS.bin_s <= self.go + 1e-9
        rows = np.flatnonzero(self.silenced)
        phases = [
            self.ml[r, inside & (self.starts >= o - 1e-9)]
            for r, o in zip(rows, self.off, strict=True)
        ]
        return np.concatenate(phases)

    @property
    def fitted(self) -> bool:
        return self.store.ok

    def record(self) -> dict[str, Any]:
        """The fit as plain values, for the run file and the note."""
        st = self.store
        lags = st.noise_lags
        slope = lags.get("slope")
        sigma = lags.get("sigma")
        ratio = lags.get("ratio")
        margins = score.margins(st.stable, st.ridges) if st.ok else (np.nan, np.nan)
        narrower = float(np.nanmin(margins)) if np.isfinite(margins).any() else None
        out: dict[str, Any] = {
            "session": self.session_id,
            "units": self.units,
            "trials": {
                "training": int(st.train.size),
                "drift": int(st.drift_trials.size),
                "fit half": int(self.silenced.sum()),
            },
            "seeds": self.seeds,
            "failure": st.failure,
            "noise": {
                "sigma": sigma,
                "R": lags["intercept"] / 2 if "intercept" in lags else None,
                "slope": slope,
                "intercept": lags.get("intercept"),
                "variances": lags.get("variances"),
                "ratio": ratio,
                "has_sigma": sigma is not None,
                "flagged": ratio is not None and ratio > RATIO_LIMIT,
            },
            "recovery_pairs": st.recovery_pairs,
        }
        out["noise"]["gate_pass"] = out["noise"]["has_sigma"] and not out["noise"]["flagged"]
        if not st.ok:
            return out
        out |= {
            "range": [st.lo, st.hi],
            "stable": list(st.stable),
            "ridges": list(st.ridges),
            "wall_bowls": list(st.wall_bowls),
            "ridge_inside": bool(st.ridges),
            "margins": [None if not np.isfinite(m) else float(m) for m in margins],
            "margin": narrower,
            "lifetime_s": None if self.lifetime is None else self.lifetime[0],
            "lifetime_capped": None if self.lifetime is None else self.lifetime[1],
            "single_k": st.single_k,
            "cue_k": st.cue_k,
            "cue_c": st.cue_c,
            "store_edf": projection.spline_edf(st),
            "bins": {
                "centres": st.centres.tolist(),
                "drift": st.drift.tolist(),
                "pairs": st.pairs.tolist(),
                "weights": st.spline_weights.tolist(),
            },
            "reads": None if self.reads is None else self.reads.tolist(),
            "recovery_range": _spread(self.recovery_positions()),
        }
        return out


def _spread(x: Array) -> dict[str, float]:
    """The least, the 5th and 95th percentiles and the greatest of ``x``."""
    lo, p5, p95, hi = np.percentile(x, [0, 5, 95, 100])
    return {"min": float(lo), "p5": float(p5), "p95": float(p95), "max": float(hi)}


def tuning_curves(
    counts: npt.NDArray[np.integer],
    z: Array,
    rows: npt.NDArray[np.int64],
    cols: npt.NDArray[np.int64],
    present: npt.NDArray[np.bool_],
    *,
    bin_s: float,
    points: int = 401,
    bandwidth: float = 0.1,
    floor_hz: float = 0.1,
) -> tuned.Tuning:
    """``tuned.tuning_curves`` with each unit's curve over the bins of the trials it records,
    ``present`` being shape (units, trials)."""
    x = z[np.ix_(rows, cols)].ravel()
    y = counts[:, rows][:, :, cols].reshape(counts.shape[0], -1) / bin_s
    mask = np.repeat(present[:, rows], cols.size, axis=1).astype(float)  # units x bins
    lo, hi = np.percentile(x, [0.5, 99.5])
    grid = np.linspace(lo, hi, points)
    weight = np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bandwidth) ** 2)  # points x bins
    rate = ((y * mask) @ weight.T) / np.maximum(mask @ weight.T, 1e-300)
    return tuned.Tuning(grid, np.maximum(rate, floor_hz), bandwidth, floor_hz)


def log_likelihoods(
    tuning: tuned.Tuning,
    counts: npt.NDArray[np.integer],
    present: npt.NDArray[np.bool_],
    bin_s: float,
) -> Array:
    """``tuned.log_likelihoods`` over only the units that record each trial."""
    units, trials, bins = counts.shape
    mean = tuning.rate * bin_s  # units x points
    flat = counts.reshape(units, -1).astype(float)  # an unrecorded unit holds no spike
    spikes = (np.log(mean).T @ flat).T.reshape(trials, bins, -1)
    expected = present.T.astype(float) @ mean  # trials x points
    return np.ascontiguousarray(spikes - expected[:, None, :])


def _rates(
    counts: npt.NDArray[np.int32], present: npt.NDArray[np.bool_], st: projection.Settings
) -> tuple[Array, npt.NDArray[np.int32]]:
    """Route A's smoothed rates, an unrecorded unit's rate being its mean in that bin over the
    trials it records, and the counts at the route's bin width."""
    binned = coarsen(counts, round(st.bin_s / BASE_BIN_S))
    rates = gaussian_filter1d(
        binned.astype(float) / st.bin_s, st.smooth_bins, axis=2, mode="nearest"
    )
    for u in np.flatnonzero(~present.all(axis=1)):
        mine = present[u]
        rates[u, ~mine] = rates[u, mine].mean(axis=0) if mine.any() else 0.0
    return rates, binned


def _rescale(
    x: Array,
    tail_cols: npt.NDArray[np.bool_],
    side: npt.NDArray[np.int8],
    train: npt.NDArray[np.int64],
) -> tuple[Array, tuple[float, float]]:
    """The error budget's step 2 for a decoder other than the projection (T-T11): the
    training trials' mean over the last 100 ms is +1 on right trials and -1 on left."""
    tail = x[:, tail_cols].mean(axis=1)
    m_right = float(tail[train[side[train] == 1]].mean())
    m_left = float(tail[train[side[train] == -1]].mean())
    return (2.0 * x - (m_right + m_left)) / (m_right - m_left), (m_right, m_left)


def fit(session: Session, aset: AnalysisSet, *, lifetime: bool = True) -> SessionFit:
    """Stages 2 to 5 for one session's analysis set."""
    st = SETTINGS
    sid = session.sidecar.session_id
    t = session.trials
    rows = np.concatenate([aset.rows["correct"], aset.rows["incorrect"], aset.rows["fit half"]])
    n_und = aset.count("correct") + aset.count("incorrect")
    silenced = np.arange(rows.size) >= n_und
    correct = np.arange(rows.size) < aset.count("correct")
    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    if np.any(t["lick_side_instructed"][rows] == "unknown"):
        raise ValueError(f"{sid}: an analysis-set trial has no instructed side")
    cut = t["t_go"][rows] - SPAN_S
    n_base = round(SPAN_S / BASE_BIN_S)
    counts = analysis_set.base_counts(session, rows, cut, n_base, BASE_BIN_S)
    present = analysis_set.recording(session, rows)

    per = round(st.bin_s / BASE_BIN_S)
    starts: Array = np.arange(n_base // per, dtype=float) * st.bin_s
    go = SPAN_S
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)

    seeds = {"training": seed_of(sid, "training"), "lifetime": seed_of(sid, "lifetime")}
    train = projection.split(side, ~silenced & correct, st.train_fraction, seeds["training"])
    drift_trials = np.setdiff1d(np.flatnonzero(~silenced), train)
    rates, binned = _rates(counts, present, st)
    projected = projection._project(rates, side, train, window, end)
    if isinstance(projected, str):
        raise ValueError(f"{sid}: Route A's {projected} failed")
    _, z, _ = projected

    off = (aset.off_s[rows] - cut)[silenced]
    recovery = {int(r): float(o) for r, o in zip(np.flatnonzero(silenced), off, strict=True)}
    cols = np.flatnonzero(starts + st.bin_s <= go + 1e-9)
    curves = tuning_curves(binned, z, train, cols, present, bin_s=st.bin_s)
    loglik = log_likelihoods(curves, binned, present, st.bin_s)
    ml_raw = tuned.ml_decode(curves, loglik)
    own = projection.fit_on_positions(
        ml_raw, side, settings=st, train=train, drift_trials=drift_trials, window=window,
        starts=starts, go=go, recovery=recovery, noise_estimator="multi_lag",
    )  # fmt: skip
    filtered_raw = (
        tuned.forward_filter(curves.grid, loglik, own.drift_at, own.noise_at, st.bin_s)
        if own.ok
        else None
    )
    ml, scale = _rescale(ml_raw, end, side, train)
    filtered, scale_filtered = (
        (None, (np.nan, np.nan))
        if filtered_raw is None
        else _rescale(filtered_raw, end, side, train)
    )
    store = projection.fit_on_positions(
        ml, side, settings=st, train=train, drift_trials=drift_trials, window=window,
        starts=starts, go=go, recovery=recovery, z_read=filtered, noise_estimator="multi_lag",
    )  # fmt: skip

    out = SessionFit(
        sid, len(session.units["unit_id"]), rows, side, silenced, correct,
        aset.power[rows], off, (aset.full_end_s[rows] - cut)[silenced],
        (aset.onset_s[rows] - cut)[silenced], starts, window, go, ml, filtered, store,
        recovery, seeds, curves=curves, scale=scale, scale_filtered=scale_filtered, own=own,
    )  # fmt: skip
    if store.ok and filtered is not None:
        fit_rows = np.flatnonzero(silenced)
        out.reads = predict.reads(
            filtered, fit_rows, off, out.onset, bin_s=st.bin_s, read_s=READ_S
        )[0]
    if lifetime and store.ok and len(store.stable) == 2:
        out.lifetime = predict.lifetime(
            store.drift_at, store.noise_at, (store.stable[0], store.stable[1]),
            lo=store.lo, hi=store.hi, dt=LIFETIME_DT_S, runs=LIFETIME_RUNS,
            cap_s=LIFETIME_CAP_S, seed=seeds["lifetime"] % 2**63,
        )  # fmt: skip
    return out


def pooled(fits: list[SessionFit], *, lifetime: bool = True) -> tuple[projection.Fit, Any]:
    """A-plus fitted on every session's fitting pairs at once, on the shared axis where each
    session's training trials end at +1 and -1, and its lifetime. Descriptive: the primary
    outcome uses the per-session fits (section 7)."""
    st = SETTINGS
    usable = [f for f in fits if f.fitted]
    z = np.concatenate([f.ml for f in usable])
    side = np.concatenate([f.side for f in usable])
    offset = np.cumsum([0] + [f.ml.shape[0] for f in usable[:-1]])
    train = np.concatenate([f.store.train + o for f, o in zip(usable, offset, strict=True)])
    drift = np.concatenate([f.store.drift_trials + o for f, o in zip(usable, offset, strict=True)])
    recovery = {
        r + int(o): v for f, o in zip(usable, offset, strict=True) for r, v in f.recovery.items()
    }
    first = usable[0]
    store = projection.fit_on_positions(
        z, side, settings=st, train=train, drift_trials=drift, window=first.window,
        starts=first.starts, go=first.go, recovery=recovery, noise_estimator="multi_lag",
    )  # fmt: skip
    life = None
    if lifetime and store.ok and len(store.stable) == 2:
        life = predict.lifetime(
            store.drift_at, store.noise_at, (store.stable[0], store.stable[1]),
            lo=store.lo, hi=store.hi, dt=LIFETIME_DT_S, runs=LIFETIME_RUNS,
            cap_s=LIFETIME_CAP_S, seed=seed_of("pooled", "lifetime") % 2**63,
        )  # fmt: skip
    return store, life
