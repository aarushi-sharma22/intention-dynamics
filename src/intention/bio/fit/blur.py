"""The blur check of section 10, run before scoring (Amendment 2, D-130, #133).

A decoded position is the true position plus reading error of variance R, fresh in each bin.
Regressing each pair's step on its start position then gives a pull to the centre even when the
true position does not move: the step holds minus the start's own error, so its slope on the
start is -R / Var(z) per bin, a drift -k_blur z with k_blur = R / (Var(z) dt). The check sets
that slope beside the fitted single_well k. A ratio k / k_blur near 1 means the fitted drift is
what blur alone would produce, and a ratio well above 1 means it holds pull that blur does not
account for.

R is the reading error from the multi-lag intercept (section 8). Var(z) is the across-pair
variance of the decoded start positions of the pairs the session's drift is fitted on, the
undisturbed drift trials' consecutive bins in the decision-3 window and the fit half's recovery
pairs from light off to the go cue, as ``projection.fit_on_positions`` takes them. It reads
positions only and never an outcome.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.fit.session import SETTINGS, SessionFit
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]


def blur_slope(reading: float, starts: Array, bin_s: float) -> float:
    """k_blur = R / (Var(z) dt), the pull to the centre that reading error of variance R alone
    gives a drift fitted on pairs whose start positions are ``starts``."""
    return float(reading / (np.var(starts, ddof=1) * bin_s))


def fitting_pairs(fit: SessionFit) -> tuple[Array, Array]:
    """(start position, step) of every pair the session's drift is fitted on."""
    st = fit.store
    cols = np.flatnonzero(fit.window)
    rows = np.ix_(st.drift_trials, cols[:-1])
    after = np.ix_(st.drift_trials, cols[1:])
    now = fit.ml[rows].ravel()
    step = (fit.ml[after] - fit.ml[rows]).ravel()
    extra_now, extra_step, _ = projection._recovery_pairs(
        fit.ml, fit.side, fit.recovery, starts=fit.starts, bin_s=SETTINGS.bin_s, go=fit.go
    )
    if extra_now.size != st.recovery_pairs:
        raise ValueError(f"{fit.session_id}: the recovery pairs differ from the fit's")
    return np.concatenate([now, extra_now]), np.concatenate([step, extra_step])


def check(fit: SessionFit) -> dict[str, Any] | None:
    """The blur check of one session, or None for a session without a sigma (D-123)."""
    st = fit.store
    if not st.ok or st.noise_lags.get("sigma") is None:
        return None
    starts, _ = fitting_pairs(fit)
    reading = float(st.noise_lags["intercept"]) / 2
    k_blur = blur_slope(reading, starts, SETTINGS.bin_s)
    return {
        "session": fit.session_id,
        "R": reading,
        "var_z": float(np.var(starts, ddof=1)),
        "pairs": int(starts.size),
        "k_blur": k_blur,
        "k": float(st.single_k),
        "ratio": float(st.single_k) / k_blur,
    }
