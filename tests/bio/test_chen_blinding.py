"""Chen is blinded at load for the next preregistration (Aarushi, 22 October, #136): no
silenced trial's outcome leaves the reader, and the processed files hold none. The same shape as
the lock tests of the Phase 1 preregistration, section 5."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intention.bio.data import chen2021
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT

NAMES = ["HitR", "HitL", "ErrR", "ErrL", "NoLickR", "NoLickL", "LickEarly", "StimTrials"]


def _rows(*trials: tuple[str, ...]) -> np.ndarray:
    rows = np.zeros((len(NAMES), len(trials)), dtype=bool)
    for i, set_rows in enumerate(trials):
        for name in set_rows:
            rows[NAMES.index(name), i] = True
    return rows


def test_a_silenced_trials_outcome_never_leaves_the_reader() -> None:
    rows = _rows(("HitR",), ("ErrL", "StimTrials"), ("NoLickR",), ("HitL", "StimTrials"))
    silenced = np.array([False, True, False, True])
    out = chen2021._outcomes(NAMES, rows, silenced)
    assert out[0] == ("correct", "right", "right")
    assert out[2] == ("no_response", "right", "none")
    assert out[1] == (chen2021.LOCKED, "left", chen2021.LOCKED)
    assert out[3] == (chen2021.LOCKED, "left", chen2021.LOCKED)


def test_a_silenced_early_lick_is_locked_too() -> None:
    rows = _rows(("HitR", "LickEarly", "StimTrials"), ("ErrR", "LickEarly"))
    out = chen2021._outcomes(NAMES, rows, np.array([True, False]))
    assert out[0] == (chen2021.LOCKED, "right", chen2021.LOCKED)
    assert out[1] == ("early_lick", "right", "left")


def test_the_score_half_reader_returns_only_the_trials_asked_for() -> None:
    rows = _rows(("ErrL", "StimTrials"), ("NoLickR", "StimTrials"))
    ids = np.array([12, 14], dtype=np.int64)
    out = chen2021._outcomes_of(ids, NAMES, rows, [12, 14])
    assert set(out) == {12, 14}
    assert out[12] == ("incorrect", "right")
    assert out[14] == ("no_response", "none")
    assert chen2021.LOCKED not in {x for pair in out.values() for x in pair}


def test_the_score_half_reader_refuses_a_trial_not_asked_for() -> None:
    """D-397: given a column beyond the declared trials, the reader decodes none of them."""
    rows = _rows(("HitR",), ("ErrL", "StimTrials"), ("NoLickR", "StimTrials"))
    ids = np.array([11, 12, 14], dtype=np.int64)
    with pytest.raises(chen2021.ChenError, match="D-397"):
        chen2021._outcomes_of(ids, NAMES, rows, [12, 14])


@pytest.mark.slow
@pytest.mark.data("chen2021")
def test_the_processed_files_hold_no_silenced_outcome() -> None:
    files = sorted(Path(PROCESSED_ROOT / chen2021.DATASET).glob("*.npz"))
    assert files, "no processed Chen session"
    for npz in files:
        t = read_session(npz).trials
        silenced = t["perturbed"].astype(bool)
        assert np.all(t["outcome"][silenced] == chen2021.LOCKED), npz.name
        assert np.all(t["lick_side_actual"][silenced] == chen2021.LOCKED), npz.name
        assert not np.any(t["outcome"][~silenced] == chen2021.LOCKED), npz.name
