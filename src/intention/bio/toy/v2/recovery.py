"""The recovery after the light and the depth input, for the v2 toy's landscape checks (#145).

Recovery is timed from the end of full power to the centre of the first 50 ms bin, starting at or
after it, that reaches 80% of the undisturbed drift trials' value in the same bin (D-105), read
three ways on the rescaled decode:

- signed, as the v1 results note reads it: the mean position of right trials less that of left
  trials;
- by magnitude, averaged: the mean over silenced trials of each trial's distance from zero,
  against the same mean over the undisturbed drift trials, so that a ball carried to the ridge
  that falls into either well counts as back;
- by magnitude, per trial: each silenced trial's own first bin whose distance from zero reaches
  80% of the undisturbed mean distance in that bin, given as the median over trials and the
  share of trials that never get there.

The depth input deepens two_wells over the delay, U = -a(t) z^2 / 2 + b z^4 / 4 with a(t) rising
linearly from a_start at the delay's start to a_end at its end, as v1's two_wells_deepening does,
with a_end = b so that the wells end at -1 and +1. The first toy keeps v1's a_end = b = 1. The
realistic toy fits the end depth as well (D-146), and its two_wells takes the same depth.
a_start is fitted to Inagaki's undisturbed selectivity in the v1 records, never to Chen's: the
Inagaki sessions' mean control selectivity over the delay, divided by its own mean over the last
600 ms, against the toy's taken the same way, on the ball itself under Inagaki's trial, by least
squares over the delay's bins.
"""

from __future__ import annotations

import gzip
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import score
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]
V1_FIT = REPO_ROOT / "reports" / "bio" / "inagaki_fit" / "runs" / "fit.json.gz"
#: Recovered at 80% of the undisturbed trials' value (D-105), as ``intention.bio.reproduction``
#: reads it.
RECOVERED_SHARE = 0.8


def _first(sel: Array, control: Array, starts: Array, full_end: float) -> float | None:
    """The time from full_end to the centre of the first bin at or after it whose value reaches
    80% of the control's, or None."""
    half = ss.SETTINGS.bin_s / 2
    for k, start in enumerate(starts.tolist()):
        if start < full_end - 1e-9:
            continue
        if control[k] > 0 and sel[k] >= RECOVERED_SHARE * control[k]:
            return float(start + half - full_end)
    return None


def times(
    z: Array,
    side: npt.NDArray[np.int8],
    rows: npt.NDArray[np.int64],
    control_rows: npt.NDArray[np.int64],
    *,
    starts: Array,
    full_end: float,
) -> dict[str, Any]:
    """The recovery of the silenced trials ``rows`` against the undisturbed ``control_rows``,
    signed, by magnitude averaged, and by magnitude per trial."""
    s, c = side[rows], side[control_rows]
    signed = z[rows][s == 1].mean(axis=0) - z[rows][s == -1].mean(axis=0)
    signed_control = (z[control_rows][c == 1].mean(axis=0)
                      - z[control_rows][c == -1].mean(axis=0))  # fmt: skip
    size = np.abs(z[rows])
    size_control = np.abs(z[control_rows]).mean(axis=0)
    per_trial = [_first(row, size_control, starts, full_end) for row in size]
    back = [t for t in per_trial if t is not None]
    return {
        "trials": int(rows.size),
        "signed": _first(signed, signed_control, starts, full_end),
        "magnitude": _first(size.mean(axis=0), size_control, starts, full_end),
        "per_trial_median": float(np.median(back)) if back else None,
        "per_trial_never": float(1 - len(back) / len(per_trial)) if per_trial else None,
    }


def inagaki_selectivity(path: Path = V1_FIT) -> tuple[Array, Array]:
    """Inagaki's undisturbed selectivity over the delay from the v1 records: the sessions' mean
    control selectivity divided by its own mean over the last 600 ms of the delay, and the bins'
    starts from the delay's start."""
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        fit = json.load(fh)
    st = ss.SETTINGS
    curves = [
        np.asarray(s["secondary"]["recovery"]["control"]["selectivity"], dtype=float)
        for s in fit["sessions"]
        if (s.get("secondary") or {}).get("recovery", {}).get("control")
    ]
    starts: Array = np.arange(curves[0].size, dtype=float) * st.bin_s
    return _normalised(np.array(curves), starts, ss.INAGAKI)


def _normalised(curves: Array, starts: Array, timing: ss.Timing) -> tuple[Array, Array]:
    """The sessions' mean curve over the delay, divided by its own mean over the last 600 ms.
    Averaging before dividing keeps a session whose late selectivity is near zero from
    dominating."""
    st = ss.SETTINGS
    delay = (starts >= timing.sample_s - 1e-9) & (starts + st.bin_s <= timing.go + 1e-9)
    late = (starts >= timing.go - st.window_s - 1e-9) & (starts + st.bin_s <= timing.go + 1e-9)
    mean = curves.mean(axis=0)
    return mean[delay] / mean[late].mean(), starts[delay] - timing.sample_s


def toy_selectivity(
    twins: Sequence[Twin], landscape: Landscape, config: ToyConfig
) -> tuple[Array, Array]:
    """The toy's undisturbed selectivity on the ball under Inagaki's trial, normalised and
    averaged as Inagaki's is."""
    curves = []
    for twin in twins:
        side, site = ss.layout(twin, ss.seed_of(twin.session, "layout"), {})
        z = ss.ball(landscape, ss.INAGAKI, side, site, twin.sigma, push=None,
                    seed=ss.seed_of(twin.session, "ball"), config=config)  # fmt: skip
        binned = score.binned_truth(z, ss.SETTINGS.bin_s, ss.DT_S)
        curves.append(binned[side == 1].mean(axis=0) - binned[side == -1].mean(axis=0))
    starts = np.arange(curves[0].size) * ss.SETTINGS.bin_s
    return _normalised(np.array(curves), starts, ss.INAGAKI)


def deepening(
    a_start: float, timing: ss.Timing, depth: float = 1.0, bound: float = ss.BOUND
) -> Landscape:
    """two_wells with the depth input over the trial's delay: a(t) rises from a_start times
    ``depth`` at the delay's start to ``depth`` at its end, with b = ``depth``, so the wells end at
    -1 and +1 with a barrier of depth / 4. The first toy has depth 1, v1's two_wells."""
    return Landscape(
        name="two_wells_deepening",
        params={"a_start": a_start * depth, "a_end": depth, "b": depth},
        bound=bound,
        sample_s=timing.sample_s,
        delay_s=timing.delay_s,
    )


def wells(depth: float, timing: ss.Timing, bound: float = ss.BOUND) -> Landscape:
    """two_wells at a fixed ``depth``, a = b = depth, wells at -1 and +1."""
    return Landscape(
        name="two_wells",
        params={"a": depth, "b": depth},
        bound=bound,
        sample_s=timing.sample_s,
        delay_s=timing.delay_s,
    )


def fit_depth(twins: Sequence[Twin], config: ToyConfig, grid: Sequence[float]) -> dict[str, Any]:
    """a_start on ``grid`` that brings the toy's undisturbed selectivity nearest Inagaki's, by
    the summed squared difference over the delay's bins."""
    target, at = inagaki_selectivity()
    rows = []
    for a in grid:
        mine, _ = toy_selectivity(twins, deepening(a, ss.INAGAKI), config)
        rows.append({"a_start": float(a), "sse": float(np.sum((mine - target) ** 2)),
                     "curve": mine.tolist()})  # fmt: skip
    best = min(rows, key=lambda r: r["sse"])
    return {"a_start": best["a_start"], "grid": rows, "target": target.tolist(),
            "from_delay_start_s": at.tolist()}  # fmt: skip
