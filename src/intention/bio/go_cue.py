"""Whether the lick is tied more strongly to the state just after the go cue than just before it
(docs/bio/2026-12-17_map_go_cue_rules.md, D-454).

This part settles from the side camera's tracking which trials move. The tongue moves when the
tracker sees it. The jaw moves when it is far from its resting place, in units of the tracker's
jitter. Times are in seconds from the go cue.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from intention.bio.data.map2024 import FRAME_S

Array = npt.NDArray[np.float64]
Bools = npt.NDArray[np.bool_]
#: A part's frames on one trial: the first frame's time from the cue, and x, y and likelihood.
Track = tuple[float, Array] | None

CONFIDENT, JITTERS, FRAMES = 0.9, 5.0, 2
#: The stretch that must be still, the rest the jaw is measured from, and how late the lick counts.
STILL_S, REST_S, LICK_S = (-0.200, 0.120), (-0.200, 0.0), 1.5
SEEN_SHARE = 0.95
#: What a session needs after the drop: training trials on each side, and trials for the result.
MIN_TRAIN, MIN_TEST, MIN_MICE = 3, 10, 15


def jitter(jaws: list[Track]) -> float:
    """The median distance the jaw moves from one frame to the next, over the session's trials."""
    steps = [np.hypot(*np.diff(j[1][:, :2], axis=0).T) for j in jaws if j is not None]
    return float(np.median(np.concatenate(steps)))


def times(track: tuple[float, Array]) -> Array:
    return track[0] + FRAME_S * np.arange(track[1].shape[0], dtype=np.float64)


def onset(flag: Bools, when: Array) -> float:
    """The first time at or after the still stretch's start from which ``flag`` holds for two
    frames running, infinity when it never does."""
    both = flag.copy()
    for k in range(1, FRAMES):
        both[:-k] &= flag[k:]
        both[-k:] = False
    at = np.flatnonzero(both & (when >= STILL_S[0] - 1e-9))
    return float(when[at[0]]) if at.size else float("inf")


def tongue_onset(track: Track) -> float:
    """When the tongue is first seen, NaN when its frames are missing."""
    if track is None or not np.isfinite(track[1]).all():
        return float("nan")
    return onset(track[1][:, 2] > CONFIDENT, times(track))


def jaw_onset(track: Track, jit: float) -> float:
    """When the jaw first leaves its resting place, NaN when its frames are missing."""
    if track is None or not np.isfinite(track[1]).all():
        return float("nan")
    when = times(track)
    rest = (when >= REST_S[0] - 1e-9) & (when < REST_S[1])
    if not rest.any():
        return float("nan")
    away = track[1][:, :2] - np.median(track[1][rest, :2], axis=0)
    return onset(np.hypot(*away.T) > JITTERS * jit, when)


@dataclass(frozen=True)
class Moves:
    """Each trial's first tongue and jaw movement, and the session's jitter."""

    tongue: Array
    jaw: Array
    jitter: float

    @property
    def judged(self) -> Bools:
        known: Bools = ~np.isnan(self.tongue) & ~np.isnan(self.jaw)
        return known & bool(np.isfinite(self.jitter))

    @property
    def still(self) -> Bools:
        """The trials kept: judged, with neither part moving in the still stretch."""
        late = np.fmin(self.tongue, self.jaw) > STILL_S[1] + 1e-9
        kept: Bools = self.judged & late
        return kept

    @property
    def licks(self) -> Bools:
        """The trials whose tongue is seen between the cue and 1.5 s after it."""
        seen: Bools = (self.tongue <= LICK_S + 1e-9) & ~np.isnan(self.tongue)
        return seen


def moves(tongue: list[Track], jaw: list[Track]) -> Moves:
    jit = jitter(jaw) if any(j is not None for j in jaw) else float("nan")
    return Moves(np.array([tongue_onset(t) for t in tongue]),
                 np.array([jaw_onset(j, jit) for j in jaw]), jit)  # fmt: skip


def remains(still: Bools, side: npt.NDArray[np.int8], train: Bools) -> bool:
    """Whether a session keeps enough trials: to set the scale on each side, and for the result."""
    sides = [int((still & train & (side == k)).sum()) for k in (1, -1)]
    return min(sides) >= MIN_TRAIN and int((still & ~train).sum()) >= MIN_TEST
