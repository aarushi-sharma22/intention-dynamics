"""Which trials move around the go cue, from made-up tracking."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio import go_cue
from intention.bio.data import map2024

STEP = map2024.FRAME_S


def track(seed: int, jaw_at: float | None = None, size: float = 3.0, frames: int = 500):
    """A jaw that rests with a small jitter and moves away at ``jaw_at`` seconds from the cue."""
    rng = np.random.default_rng(seed)
    when = -0.2 + STEP * np.arange(frames)
    xy = np.array([100.0, 50.0]) + 0.05 * rng.standard_normal((frames, 2))
    if jaw_at is not None:
        xy[when >= jaw_at, 1] += size
    return -0.2, np.column_stack([xy, np.ones(frames)])


def tongue(at: float | None, frames: int = 500, lasts: int = 20):
    when = -0.2 + STEP * np.arange(frames)
    like = np.full(frames, 0.01)
    if at is not None:
        k = int(np.argmax(when >= at - 1e-9))
        like[k : k + lasts] = 0.99
    return -0.2, np.column_stack([np.zeros((frames, 2)), like])


def test_a_still_trial_is_kept_and_a_moving_one_dropped():
    tongues = [tongue(0.25), tongue(0.25), tongue(0.05), tongue(0.25), tongue(None)]
    jaws = [track(0, 0.2), track(1, 0.1), track(2), track(3, -0.1), track(4)]
    m = go_cue.moves(tongues, jaws)
    assert m.still.tolist() == [True, False, False, False, True]
    assert m.licks.tolist() == [True, True, True, True, False]
    assert m.tongue[0] == pytest.approx(0.25, abs=STEP)
    assert m.jaw[0] == pytest.approx(0.2, abs=STEP)


def test_one_frame_is_not_a_movement():
    m = go_cue.moves([tongue(0.05, lasts=1), tongue(0.05, lasts=2)], [track(0), track(1)])
    assert m.still.tolist() == [True, False]


def test_a_jaw_step_under_five_jitters_is_rest():
    jaws = [track(0, 0.05, size=0.1), track(1, 0.05, size=2.0)]
    assert go_cue.moves([tongue(0.3)] * 2, jaws).still.tolist() == [True, False]


def test_missing_frames_are_not_judged_and_not_kept():
    bad = track(0)
    bad[1][3, 0] = np.nan
    m = go_cue.moves([tongue(0.3), tongue(0.3), None], [bad, None, track(1)])
    assert not m.judged.any()
    assert not m.still.any()


def test_a_session_remains_with_enough_trials_on_each_side():
    side = np.array([1, -1] * 10, dtype=np.int8)
    train = np.arange(20) < 8
    still = np.ones(20, dtype=bool)
    assert go_cue.remains(still, side, train)
    still[:4] = False
    assert not go_cue.remains(still, side, train)


def test_frame_blocks_are_checked_against_the_trials():
    """Three trials: one sound, one whose frames end early, one whose frames begin elsewhere."""
    start, end = np.array([0.0, 5.0, 10.0]), np.array([3.4, 8.4, 13.4])
    pieces = [start[0] + STEP * np.arange(1000), start[1] + STEP * np.arange(900),
              start[2] + 0.5 + STEP * np.arange(1000)]  # fmt: skip
    first, size = map2024.frame_blocks(np.concatenate(pieces), start, end)
    assert first.tolist() == [0, -1, -1]
    assert size.tolist() == [1000, 0, 0]


def test_a_block_may_run_past_the_next_trials_start():
    start, end = np.array([0.0, 3.0]), np.array([3.4, 6.4])
    times = np.concatenate([s + STEP * np.arange(1000) for s in start])
    first, size = map2024.frame_blocks(times, start, end)
    assert first.tolist() == [0, 1000]
    assert size.tolist() == [1000, 1000]
