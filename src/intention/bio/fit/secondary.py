"""Stage 6 of the real-data fit: the secondary outcomes that use positions only (section 7 of
the preregistration, #128).

Each reads the rescaled maximum-likelihood decode the dynamics are fitted on, never an outcome
of a silenced trial, and only the undisturbed trials and the fit half. The score half waits for
the scoring step (D-127).

- Bimodality: the share of the undisturbed correct drift trials' normalised endpoints between
  0.25 and 0.75, each session's right median at 1 and left median at 0 (Stage 2, D-105). The
  endpoint is the mean over the last 100 ms of the delay, the width of Stage 2's last window.
- Funnelling (D-116, D-120): per side, the across-trial variance of the position in each bin over
  the delay and its least-squares slope against time within the decision-3 window, beside each
  model's predicted rate, 2 Cov(z, f(z)) + sigma^2 on the positions at the window's first bin. It
  is computed on the undisturbed drift trials and, apart, on the fit half.
- The recovery endpoint (D-105): per power, the time from the end of full power to the centre of
  the first bin, starting at or after it, whose selectivity on the fit half reaches 80% of the
  undisturbed drift trials'. Selectivity is the mean position of instructed right trials minus
  instructed left, as in Stage 2, here on every fit-half trial, since their outcomes are locked.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.fit.analysis_set import DELAY_TOLERANCE_S
from intention.bio.fit.session import SETTINGS, SessionFit
from intention.bio.reproduction.inagaki import RECOVERED_SHARE
from intention.bio.toy import predict

Array = npt.NDArray[np.float64]
MIDDLE = (0.25, 0.75)


def _end_bins(fit: SessionFit) -> npt.NDArray[np.bool_]:
    st = SETTINGS
    return (fit.starts >= fit.go - st.end_s - 1e-9) & (fit.starts + st.bin_s <= fit.go + 1e-9)


def endpoints(fit: SessionFit) -> dict[str, list[float]]:
    """The undisturbed correct drift trials' normalised endpoints, by instructed side."""
    rows = fit.store.drift_trials[fit.correct[fit.store.drift_trials]]
    end = fit.ml[np.ix_(rows, np.flatnonzero(_end_bins(fit)))].mean(axis=1)
    right = fit.side[rows] == 1
    m_right, m_left = float(np.median(end[right])), float(np.median(end[~right]))
    norm = (end - m_left) / (m_right - m_left)
    return {"right": norm[right].tolist(), "left": norm[~right].tolist()}


def middle_share(values: list[float]) -> float:
    v = np.asarray(values, dtype=float)
    return float(np.mean((v > MIDDLE[0]) & (v < MIDDLE[1])))


def funnelling(fit: SessionFit, rows: npt.NDArray[np.int64]) -> dict[str, Any]:
    """Per side, each bin's across-trial variance, its slope within the window and each
    model's predicted rate at the window's first bin."""
    store = fit.store
    cols = np.flatnonzero(fit.window)
    sigma = store.pooled_noise
    out: dict[str, Any] = {}
    for name, s in (("right", 1), ("left", -1)):
        mine = rows[fit.side[rows] == s]
        if mine.size < 3:
            continue
        variance = fit.ml[mine].var(axis=0, ddof=1)
        slope = float(np.polyfit(fit.starts[cols], variance[cols], 1)[0])
        z = fit.ml[mine, cols[0]]
        side = np.full(z.size, s, dtype=np.int8)
        rates = {}
        for model in predict.MODELS:
            drift, _ = predict.model_of(store, model)
            f = drift(z[:, None], side)[:, 0]
            rates[model] = float(2 * np.cov(z, f)[0, 1] + sigma**2)
        out[name] = {
            "trials": int(mine.size),
            "variance": variance.tolist(),
            "slope": slope,
            "predicted_rate": rates,
        }
    return out


def recovery_times(fit: SessionFit) -> dict[str, dict[str, Any]]:
    """Per power, the fit half's recovery time and its trial count, or None for a power
    whose fit half lacks two trials on a side."""
    control_rows = fit.store.drift_trials
    control = _selectivity(fit.ml[control_rows], fit.side[control_rows])
    # each trial is cut back from its own go cue, so full power ends within the delay's
    # tolerance of the same time, and the fit half's mean stands for it
    if np.ptp(fit.full_end) > 2 * DELAY_TOLERANCE_S + 1e-9:
        raise ValueError(f"{fit.session_id}: the fit half's full power ends at different times")
    full_end = float(fit.full_end.mean())
    silenced = np.flatnonzero(fit.silenced)
    out: dict[str, dict[str, Any]] = {}
    for power in sorted({float(p) for p in fit.power[silenced]}):
        mine = silenced[np.isclose(fit.power[silenced], power)]
        sides = fit.side[mine]
        entry: dict[str, Any] = {"trials": int(mine.size), "seconds": None}
        if min(int(np.sum(sides == 1)), int(np.sum(sides == -1))) >= 2:
            sel = _selectivity(fit.ml[mine], sides)
            entry["seconds"] = _first_recovered(sel, control, fit.starts, full_end)
            entry["selectivity"] = sel.tolist()
        out[f"{power:g}"] = entry
    out["control"] = {"selectivity": control.tolist(), "full_power_end": full_end}
    return out


def _selectivity(z: Array, side: npt.NDArray[np.int8]) -> Array:
    out: Array = z[side == 1].mean(axis=0) - z[side == -1].mean(axis=0)
    return out


def _first_recovered(sel: Array, control: Array, starts: Array, full_end: float) -> float | None:
    half = SETTINGS.bin_s / 2
    for k, start in enumerate(starts.tolist()):
        if start < full_end - 1e-9:
            continue
        if control[k] > 0 and sel[k] >= RECOVERED_SHARE * control[k]:
            return float(start + half - full_end)
    return None


def outcomes(fit: SessionFit) -> dict[str, Any]:
    """Every position-only secondary outcome of one fitted session."""
    return {
        "endpoints": endpoints(fit),
        "funnelling": {
            "undisturbed": funnelling(fit, fit.store.drift_trials),
            "fit half": funnelling(fit, np.flatnonzero(fit.silenced)),
        },
        "recovery": recovery_times(fit),
    }
