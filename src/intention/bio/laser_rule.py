"""Rule C6: the light's timing, peak and rises, read from one trial's laser-power trace.

The Li 2016 loader applies the rule with the working defaults of prereg decision 9 (D-66,
D-81). The toy mouse applies it to fake traces and sweeps its four thresholds (D-84). Both
import it from here, so the toy tests the code the loader runs without importing the
loader.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt


@dataclass(frozen=True)
class Thresholds:
    """The four thresholds of rule C6.

    ``edge`` is the share of the trial's peak at or above which light counts as on, ``full``
    the share at or above which it counts as at full power, ``floor_mw`` the peak below
    which a trial holds no light, and ``min_dip_s`` the time below the edge line that a rise
    needs before it (T-L25).
    """

    edge: float = 0.1
    full: float = 0.9
    floor_mw: float = 0.1
    min_dip_s: float = 0.002


DEFAULTS = Thresholds()


def derive_light(
    rel: npt.NDArray[np.float64],
    power: npt.NDArray[np.float64],
    thresholds: Thresholds = DEFAULTS,
) -> tuple[float, ...] | str:
    """Onset, full-power duration, ramp duration, peak, rises and rise rate of one trace.

    Takes the trial's sample times in seconds from trial start, sorted, and the laser power
    in mW. Onset is the first sample at or above the edge share of the peak, the end of full
    power the last sample at or above the full share, and light off the last sample at or
    above the edge share. A rise is a sample at or above the edge after at least
    ``min_dip_s`` below it, or the first sample when it is already at or above. Light off
    counts only when the trace then stays below the edge for longer than the longest pause
    between rises, or for any time at all when the light rises once (T-L26).

    Returns the six values, with the rise rate NaN when the light rises at most once and
    all but the onset NaN when the trace stops before the light is known to be off, or the
    reason code when the trace yields none of them.
    """
    if rel.size == 0:
        return "trace_missing"
    finite = np.isfinite(power)
    if not finite.any():
        return "trace_not_finite"
    t, p = rel[finite], power[finite]
    peak = float(p.max())
    if peak < thresholds.floor_mw:
        return "no_light_in_trace"
    lit = p >= thresholds.edge * peak
    on = t[lit]
    step = np.diff(lit.astype(np.int8))
    up, down = t[1:][step == 1], t[1:][step == -1]
    before = np.searchsorted(down, up) - 1  # the last fall before each rise, or -1
    below = np.full(up.size, np.inf)  # time below the line before each rise
    below[before >= 0] = up[before >= 0] - down[before[before >= 0]]
    counted = below >= thresholds.min_dip_s
    pause = float(below[counted & np.isfinite(below)].max(initial=0.0))
    if lit[-1] or t[-1] - on[-1] <= pause:  # the trace may stop between two rises
        return float(on[0]), *(float("nan"),) * 5
    full = t[p >= thresholds.full * peak]
    onset, full_end, off = float(on[0]), float(full[-1]), float(on[-1])
    rises = int(counted.sum() + int(lit[0]))
    rate = rises / (off - onset) if rises >= 2 and off > onset else float("nan")
    return onset, full_end - onset, off - full_end, peak, float(rises), rate
