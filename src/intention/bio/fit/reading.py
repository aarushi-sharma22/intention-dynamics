"""The reading error R of the tuned decode on one session's undisturbed trials (#136).

R is computed as the Inagaki fit computed it (``intention.bio.fit.session``), with no drift and
no landscape fitted, and reading no silenced trial. Every undisturbed correct or incorrect trial
of the analysis set is cut from the sample onset to its go cue and binned at 50 ms. Route A's
projection, built on half of the correct trials drawn equal by side with a seed from the
session's id, is the initial estimate. The tuned decode takes each unit's tuning curve over the
trials it records, and a trial's likelihood over the units that record it, and its positions
are rescaled so that the training trials' mean over the last 100 ms of the delay is +1 on right
trials and -1 on left. The multi-lag line through lags 1 to 8 on the other trials' bins in the
last 600 ms of the delay gives sigma from its slope and R, half its intercept (D-125).

The undisturbed drift after subtracting blur, the v2 toy's measure of how still the ball sits
(D-134), comes from the same bins and nothing more. On the pairs of consecutive bins in that
window, the least-squares slope of each step over dt on its start position, with an intercept,
gives a pull to the centre k. Reading error alone gives k_blur = R / (Var(z) dt), Amendment 2's
blur slope, and with an intercept in the fit the subtraction is exact, so k - k_blur is the
pull that blur does not account for. No other drift and no landscape is fitted.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import chen2021
from intention.bio.data.format import Session
from intention.bio.fit import analysis_set
from intention.bio.fit.session import SETTINGS, _rates, _rescale, log_likelihoods, tuning_curves
from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.routes import projection, tuned


def seed_of(dataset: str, session_id: str, tag: str) -> int:
    digest = hashlib.sha256(f"{dataset}/{session_id}/{tag}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


def blur_subtracted(
    now: npt.NDArray[np.float64], step: npt.NDArray[np.float64], reading: float, bin_s: float
) -> tuple[float, float, float]:
    """Var(z), the pull k from the least-squares slope with an intercept of each step over dt
    on its start position, and k_blur = R / (Var(z) dt), the pull reading error alone gives."""
    var_z = float(np.var(now, ddof=1))
    k = -float(np.cov(now, step)[0, 1]) / (var_z * bin_s)
    return var_z, k, reading / (var_z * bin_s)


@dataclass(frozen=True)
class Instrument:
    """One session's tuned decode, built from its undisturbed trials ``rows`` alone: the
    training rows, the tuning curves and the rescaling, with the decoded positions of ``rows``
    and their bins. Other trials of the session are decoded with it by ``decode``."""

    session_id: str
    rows: npt.NDArray[np.int64]  # rows of the trials table, undisturbed
    side: npt.NDArray[np.int8]
    train: npt.NDArray[np.int64]  # indices into ``rows``
    others: npt.NDArray[np.int64]  # indices into ``rows``, the drift trials
    curves: tuned.Tuning
    scale: tuple[float, float]  # the training trials' tail means, right and left
    ml: npt.NDArray[np.float64]  # rescaled positions, rows x bins
    loglik: npt.NDArray[np.float64]  # rows x bins x grid points
    starts: npt.NDArray[np.float64]
    window: npt.NDArray[np.bool_]
    end: npt.NDArray[np.bool_]
    span_s: float
    seed: int

    def rescaled(self, x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        m_right, m_left = self.scale
        out: npt.NDArray[np.float64] = (2.0 * x - (m_right + m_left)) / (m_right - m_left)
        return out

    @property
    def grid(self) -> npt.NDArray[np.float64]:
        """The decode's grid in rescaled units."""
        return self.rescaled(self.curves.grid)

    def decode(
        self, session: Session, rows: npt.NDArray[np.int64]
    ) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
        """Other trials of the session, rows of its trials table, cut and binned as ``rows``
        were and decoded with this instrument: their rescaled positions and their
        log-likelihoods on the grid, trials x bins x grid points."""
        st = SETTINGS
        cut = session.trials["t_go"][rows] - self.span_s
        n_base = round(self.span_s / BASE_BIN_S)
        counts = analysis_set.base_counts(session, rows, cut, n_base, BASE_BIN_S)
        present = analysis_set.recording(session, rows)
        binned = coarsen(counts, round(st.bin_s / BASE_BIN_S))
        loglik = log_likelihoods(self.curves, binned, present, st.bin_s)
        return self.rescaled(tuned.ml_decode(self.curves, loglik)), loglik


def instrument(
    session: Session, rows: npt.NDArray[np.int64], *, dataset: str, span_s: float
) -> Instrument | str:
    """The tuned decode of one session's undisturbed trials ``rows``, rows of its trials table,
    each cut ``span_s`` back from its go cue, or the name of the step that failed."""
    st = SETTINGS
    t = session.trials
    sid = session.sidecar.session_id
    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    correct = t["outcome"][rows] == "correct"
    cut = t["t_go"][rows] - span_s
    n_base = round(span_s / BASE_BIN_S)
    counts = analysis_set.base_counts(session, rows, cut, n_base, BASE_BIN_S)
    present = analysis_set.recording(session, rows)
    per = round(st.bin_s / BASE_BIN_S)
    starts: npt.NDArray[np.float64] = np.arange(n_base // per, dtype=float) * st.bin_s
    go = span_s
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    seed = seed_of(dataset, sid, "training")
    train = projection.split(side, correct, st.train_fraction, seed)
    others = np.setdiff1d(np.arange(rows.size), train)
    rates, binned = _rates(counts, present, st)
    projected = projection._project(rates, side, train, window, end)
    if isinstance(projected, str):
        return f"Route A's {projected}"
    _, z, _ = projected
    cols = np.flatnonzero(starts + st.bin_s <= go + 1e-9)
    curves = tuning_curves(binned, z, train, cols, present, bin_s=st.bin_s)
    loglik = log_likelihoods(curves, binned, present, st.bin_s)
    ml, scale = _rescale(tuned.ml_decode(curves, loglik), end, side, train)
    return Instrument(
        sid, rows, side, train, others, curves, scale, ml, loglik, starts, window, end, span_s, seed
    )


def noise(inst: Instrument) -> dict[str, Any]:
    """The multi-lag line on the drift trials' bins in the last 600 ms of the delay."""
    usable = projection.fitting_bins(inst.ml.shape, inst.others, inst.window, inst.starts, None)
    return projection.multi_lag_noise(inst.ml, usable, bin_s=SETTINGS.bin_s)


def reading_error(
    session: Session, rows: npt.NDArray[np.int64], *, dataset: str, span_s: float
) -> dict[str, Any]:
    """R, sigma and the multi-lag line of one session's undisturbed trials ``rows``, rows of
    its trials table, each cut ``span_s`` back from its go cue."""
    st = SETTINGS
    t = session.trials
    sid = session.sidecar.session_id
    inst = instrument(session, rows, dataset=dataset, span_s=span_s)
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    ml, others = inst.ml, inst.others
    lags = noise(inst)
    slope = lags["slope"]
    reading = lags["intercept"] / 2
    window_cols = np.flatnonzero(inst.window)
    now = ml[np.ix_(others, window_cols[:-1])].ravel()
    step = (ml[np.ix_(others, window_cols[1:])] - ml[np.ix_(others, window_cols[:-1])]).ravel()
    var_z, k, k_blur = blur_subtracted(now, step, reading, st.bin_s)
    return {
        "session": sid,
        "failure": "" if lags["sigma"] is not None else "noise",
        "units": len(session.units),
        "trials": int(rows.size),
        "training": int(inst.train.size),
        "scored": int(others.size),
        "seed": inst.seed,
        "R": reading,
        "sigma": lags["sigma"],
        "slope": slope,
        "intercept": lags["intercept"],
        "ratio": lags["intercept"] / slope if slope > 0 else None,
        "variances": lags["variances"],
        "units_recording": float(np.median(t["units_recording"][rows])),
        "var_z": var_z,
        "k": k,
        "k_blur": k_blur,
        "k_net": k - k_blur,
    }


#: Chen's trial: the sample epoch and the 1.7 s delay (#136).
CHEN_SAMPLE_S, CHEN_DELAY_S, DELAY_TOLERANCE_S = 1.3, 1.7, 0.01
MIN_UNITS = 40  # decision 5 of the Phase 1 preregistration, as the Inagaki fit applied it


def chen_rows(session: Session) -> tuple[npt.NDArray[np.int64], dict[str, int]]:
    """Chen's undisturbed trials that R reads, and the count each step removes in order: the
    silenced trials, the rules CE5 to CE8 (D-137), outcomes other than correct or incorrect
    (D-89), the delay, decision 5, and an unknown side or go cue."""
    t = session.trials
    excluded = np.zeros(len(t), dtype=bool)
    for mask in chen2021.analysis_exclusions(session).values():
        excluded |= mask
    steps = {
        "silenced": t["perturbed"].astype(bool),
        "CE5 to CE8": excluded,
        "not behaved": ~np.isin(t["outcome"], ["correct", "incorrect"]),
        "delay": ~(np.abs(t["delay_length_s"] - CHEN_DELAY_S) <= DELAY_TOLERANCE_S),
        "decision 5": t["units_recording"] < MIN_UNITS,
        "side or go cue": (t["lick_side_instructed"] == "unknown") | ~np.isfinite(t["t_go"]),
    }
    out = np.zeros(len(t), dtype=bool)
    removed = {}
    for name, mask in steps.items():
        removed[name] = int((mask & ~out).sum())
        out |= mask
    return np.flatnonzero(~out).astype(np.int64), removed


#: Finkelstein's trial, from the sample's start to the go cue: the 0.85 s from the sample's start
#: to the delay's start, the 0.700 s sample and the 0.150 s after its chirp, then the 2 s delay
#: (the data card's section Trial timing, T-F02).
FINKELSTEIN_SAMPLE_S, FINKELSTEIN_DELAY_S = 0.85, 2.0


def finkelstein_rows(session: Session) -> tuple[npt.NDArray[np.int64], dict[str, int]]:
    """Finkelstein's undisturbed trials that R reads, and the count each step removes in order:
    the blinded trials, every type but plain l or r (FK2), outcomes other than correct or
    incorrect, the delay, decision 5's 40 units recording per trial as the data card applies it,
    for consistency with v2 (D-176), and an unknown side or go cue."""
    t = session.trials
    steps = {
        "blinded": t["perturbation_label_raw"] != "",
        "not behaved": ~np.isin(t["outcome"], ["correct", "incorrect"]),
        "delay": ~(np.abs(t["delay_length_s"] - FINKELSTEIN_DELAY_S) <= DELAY_TOLERANCE_S),
        "decision 5": t["units_recording"] < MIN_UNITS,
        "side or go cue": (t["lick_side_instructed"] == "unknown") | ~np.isfinite(t["t_go"]),
    }
    out = np.zeros(len(t), dtype=bool)
    removed = {}
    for name, mask in steps.items():
        removed[name] = int((mask & ~out).sum())
        out |= mask
    return np.flatnonzero(~out).astype(np.int64), removed


#: The MAP's trial, DANDI 000363 (D-203): the delay is 1.2 s in every source and file read, and the
#: sample is 0.65 s, from the delay's start less the sample's on every undisturbed correct or
#: incorrect trial of the scouted session, the first loaded, before R was read. The nuisance table
#: reports each session's own sample length beside it.
MAP_DELAY_S = 1.2
MAP_SAMPLE_S = 0.65


def map_rows(session: Session) -> tuple[npt.NDArray[np.int64], dict[str, int]]:
    """The MAP's undisturbed trials that R reads, and the count each step removes in order: the
    silenced trials, outcomes other than correct or incorrect, which leaves out the score half
    locked at load (D-204), the delay, decision 5's 40 units recording per trial, and an unknown
    side or go cue."""
    t = session.trials
    steps = {
        "silenced": t["perturbed"].astype(bool),
        "not behaved": ~np.isin(t["outcome"], ["correct", "incorrect"]),
        "delay": ~(np.abs(t["delay_length_s"] - MAP_DELAY_S) <= DELAY_TOLERANCE_S),
        "decision 5": t["units_recording"] < MIN_UNITS,
        "side or go cue": (t["lick_side_instructed"] == "unknown") | ~np.isfinite(t["t_go"]),
    }
    out = np.zeros(len(t), dtype=bool)
    removed = {}
    for name, mask in steps.items():
        removed[name] = int((mask & ~out).sum())
        out |= mask
    return np.flatnonzero(~out).astype(np.int64), removed


def inagaki_rows(session: Session) -> tuple[npt.NDArray[np.int64], dict[str, int]]:
    """Inagaki's undisturbed trials that R reads: the analysis set's correct and incorrect
    trials (``analysis_set``), with the count each of its steps removes."""
    aset = analysis_set.build(session)
    rows = np.sort(np.concatenate([aset.rows["correct"], aset.rows["incorrect"]]))
    return rows.astype(np.int64), dict(aset.removed)
