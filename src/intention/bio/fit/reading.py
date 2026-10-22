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
"""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.format import Session
from intention.bio.fit import analysis_set
from intention.bio.fit.session import SETTINGS, _rates, _rescale, log_likelihoods, tuning_curves
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection, tuned


def seed_of(dataset: str, session_id: str, tag: str) -> int:
    digest = hashlib.sha256(f"{dataset}/{session_id}/{tag}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


def reading_error(
    session: Session, rows: npt.NDArray[np.int64], *, dataset: str, span_s: float
) -> dict[str, Any]:
    """R, sigma and the multi-lag line of one session's undisturbed trials ``rows``, rows of
    its trials table, each cut ``span_s`` back from its go cue."""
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
        return {"session": sid, "failure": f"Route A's {projected}"}
    _, z, _ = projected
    cols = np.flatnonzero(starts + st.bin_s <= go + 1e-9)
    curves = tuning_curves(binned, z, train, cols, present, bin_s=st.bin_s)
    ml, _ = _rescale(tuned.ml_decode(curves, log_likelihoods(curves, binned, present, st.bin_s)),
                     end, side, train)  # fmt: skip
    usable = projection.fitting_bins(ml.shape, others, window, starts, None)
    lags = projection.multi_lag_noise(ml, usable, bin_s=st.bin_s)
    slope = lags["slope"]
    return {
        "session": sid,
        "failure": "" if lags["sigma"] is not None else "noise",
        "units": len(session.units),
        "trials": int(rows.size),
        "training": int(train.size),
        "scored": int(others.size),
        "seed": seed,
        "R": lags["intercept"] / 2,
        "sigma": lags["sigma"],
        "slope": slope,
        "intercept": lags["intercept"],
        "ratio": lags["intercept"] / slope if slope > 0 else None,
        "variances": lags["variances"],
    }
