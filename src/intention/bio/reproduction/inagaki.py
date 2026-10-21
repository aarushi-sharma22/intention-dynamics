"""Inagaki et al.'s coding direction, endpoint split and recovery time, computed with their own
settings (Phase 1b, Stage 2, D-105, #120). Pre-lock reproduction: no landscape is fitted and no
outcome is predicted.

The settings come from the preprint (bioRxiv 10.1101/203448 v3, Methods): rates in 100 ms
windows sliding in 10 ms steps, the coding direction from the last 600 ms of the delay on a
random 20% of unperturbed correct trials, the remaining trials projected and normalised by the
difference between the two endpoint medians, the endpoint being the last bin before the go cue,
and recovery as the first bin whose selectivity reaches 80% of the control's, counted from 600 ms
after photoinhibition onset. Every window here is causal: the window at time t covers
[t - 0.1 s, t).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]

WINDOW_S = 0.1
STEP_S = 0.01
CD_LAST_S = 0.6
CD_SHARE = 0.2
RECOVERED_SHARE = 0.8
FULL_POWER_S = 0.6


def window_ends(start: float, stop: float) -> Array:
    """Window end times from ``start`` to ``stop`` inclusive, in STEP_S steps."""
    n = round((stop - start) / STEP_S)
    out: Array = start + STEP_S * np.arange(n + 1, dtype=np.float64)
    return out


def window_rates(
    spike_time: Array,
    spike_trial: npt.NDArray[np.int64],
    spike_unit: npt.NDArray[np.int64],
    trial_ids: npt.NDArray[np.int64],
    *,
    n_units: int,
    ends: npt.NDArray[np.float64],
) -> Array:
    """Rates in Hz, shape (units, trials, windows), counting each trial's spikes in the windows
    [end - WINDOW_S, end). ``ends`` has one row per trial, on that trial's clock."""
    ends = np.asarray(ends, dtype=float)
    out = np.zeros((n_units, trial_ids.size, ends.shape[1]))
    for j, trial in enumerate(trial_ids.tolist()):
        mine = spike_trial == trial
        times, units = spike_time[mine], spike_unit[mine]
        for u in np.unique(units).tolist():
            t = np.sort(times[units == u])
            count = np.searchsorted(t, ends[j], side="left") - np.searchsorted(
                t, ends[j] - WINDOW_S, side="left"
            )
            out[u, j] = count / WINDOW_S
    return out


def coding_direction(
    rates: Array, right: npt.NDArray[np.bool_], last: npt.NDArray[np.bool_]
) -> Array:
    """The unit vector of the right-minus-left mean rate, averaged over the windows ``last``
    (those inside the last 600 ms of the delay). ``rates`` holds the training trials only."""
    w = rates[:, right].mean(axis=1) - rates[:, ~right].mean(axis=1)
    cd: Array = w[:, last].mean(axis=1)
    norm = float(np.linalg.norm(cd))
    if norm == 0:
        raise ValueError("the coding direction has zero length")
    return cd / norm


def project(rates: Array, cd: Array) -> Array:
    """Each trial's projection onto the coding direction, shape (trials, windows)."""
    out: Array = np.einsum("utw,u->tw", rates, cd)
    return out


@dataclass(frozen=True)
class Endpoints:
    """The medians of the right and left endpoints of unperturbed correct projected trials."""

    right: float
    left: float

    def normalise(self, projection: Array) -> Array:
        """0 at the left median and 1 at the right median."""
        return (projection - self.left) / (self.right - self.left)


def endpoint_medians(endpoint: Array, right: npt.NDArray[np.bool_]) -> Endpoints:
    return Endpoints(
        right=float(np.median(endpoint[right])), left=float(np.median(endpoint[~right]))
    )


def selectivity(projection: Array, right: npt.NDArray[np.bool_]) -> Array:
    """Mean right minus mean left trial projection, per window."""
    out: Array = projection[right].mean(axis=0) - projection[~right].mean(axis=0)
    return out


def recovery_time(
    silenced: Array, control: Array, ends: Array, full_power_end: float
) -> float | None:
    """Seconds from the end of full power to the centre of the first window that starts at or
    after it and whose silenced selectivity reaches RECOVERED_SHARE of the control's, or None if
    none does by the last window."""
    for k, end in enumerate(ends.tolist()):
        if end - WINDOW_S < full_power_end - 1e-9:
            continue
        if control[k] > 0 and silenced[k] >= RECOVERED_SHARE * control[k]:
            return float(end) - WINDOW_S / 2 - full_power_end
    return None


def bootstrap_sem(values: Array, resamples: int, seed: int) -> tuple[float, float]:
    """The mean and its standard error from a bootstrap over the values."""
    rng = np.random.default_rng(seed)
    v = np.asarray(values, dtype=float)
    means = rng.choice(v, size=(resamples, v.size), replace=True).mean(axis=1)
    return float(v.mean()), float(means.std(ddof=1))
