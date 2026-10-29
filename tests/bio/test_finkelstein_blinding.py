"""Finkelstein is blinded at load for the next preregistration (Aarushi, 26 October, #194): no
blinded trial's outcome or early lick is read, and the processed files hold none."""

from __future__ import annotations

from pathlib import Path

import h5py
import numpy as np
import pytest

from intention.bio.data import finkelstein2021 as fk
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT

LABELS = ["sample_start_times", "delay_start_times", "go_start_times", "right lick", "left lick"]


def _file(path: Path, trials: list[dict[str, object]], pulses: list[tuple[float, float]]) -> None:
    """A minimal session file: the trials table, LabeledEvents and PhotostimEvents."""
    text = h5py.string_dtype()
    with h5py.File(path, "w") as f:
        t = f.create_group("intervals/trials")
        t["id"] = np.arange(1, len(trials) + 1, dtype=np.int32)
        t["start_time"] = np.array([10.0 * i for i in range(len(trials))])
        t["stop_time"] = np.array([10.0 * i + 8.0 for i in range(len(trials))])
        for name in ("trial_type_name", "trial_instruction", "outcome", "early_lick"):
            t.create_dataset(name, data=[str(x[name]) for x in trials], dtype=text)
        codes, stamps = [], []
        for i, x in enumerate(trials):
            go = 10.0 * i + float(x["go"])  # type: ignore[arg-type]
            for code, at in ((0, go - 2.7), (1, go - 2.0), (2, go), (3, go + 0.1)):
                codes.append(code)
                stamps.append(at)
        le = f.create_group("acquisition/LabeledEvents")
        le.create_dataset("data", data=np.array(codes, dtype=np.uint32))
        le["data"].attrs["labels"] = LABELS
        le["timestamps"] = np.array(stamps)
        on = np.array([a for a, _ in pulses])
        pe = f.create_group("acquisition/PhotostimEvents")
        pe["photostim_start_times/timestamps"] = on
        pe["photostim_start_times/data"] = np.array([p for _, p in pulses])
        pe["photostim_stop_times/timestamps"] = on + 0.4


def test_a_blinded_trials_outcome_is_never_read(tmp_path: Path) -> None:
    trials = [
        {
            "trial_type_name": "l",
            "trial_instruction": "left",
            "outcome": "hit",
            "early_lick": "no early",
            "go": 4.7,
        },
        {
            "trial_type_name": "l_-0.8Full",
            "trial_instruction": "left",
            "outcome": "SECRET",
            "early_lick": "SECRET",
            "go": 4.7,
        },
        {
            "trial_type_name": "r",
            "trial_instruction": "right",
            "outcome": "miss",
            "early_lick": "early",
            "go": 4.7,
        },
        {
            "trial_type_name": "r_NoAudCue",
            "trial_instruction": "right",
            "outcome": "SECRET",
            "early_lick": "SECRET",
            "go": 4.7,
        },
    ]
    _file(tmp_path / "s.nwb", trials, [(14.7 - 0.8, 2.25), (24.7 - 2.5, 2.25), (34.7 - 2.5, 2.25)])
    with h5py.File(tmp_path / "s.nwb", "r") as f:
        got = fk.read_trials(f)
    assert got.outcomes == [
        ("correct", "left", "left"),
        (fk.LOCKED, "left", fk.LOCKED),
        ("early_lick", "right", "left"),
        (fk.LOCKED, "right", fk.LOCKED),
    ]
    assert got.blinded.tolist() == [False, True, False, True]


def test_the_distractor_is_found_by_order_even_when_the_go_cue_is_late(tmp_path: Path) -> None:
    trials = [
        {
            "trial_type_name": "r_-3.8Mini",
            "trial_instruction": "right",
            "outcome": "SECRET",
            "early_lick": "SECRET",
            "go": 4.7,
        },
        {
            "trial_type_name": "r_-0.8Full",
            "trial_instruction": "right",
            "outcome": "SECRET",
            "early_lick": "SECRET",
            "go": 6.2,
        },
    ]
    pulses = [(4.7 - 3.8, 0.75), (4.7 - 2.5, 2.25), (14.7 - 2.5, 2.25), (14.7 - 0.8, 2.25)]
    _file(tmp_path / "s.nwb", trials, pulses)
    with h5py.File(tmp_path / "s.nwb", "r") as f:
        got = fk.read_pulses(f, fk.read_trials(f))
    first, second = got.distractor[0], got.distractor[1]
    assert first is not None and abs(first.onset_s - 0.9) < 1e-9 and first.power_mw == 0.75
    assert second is not None and abs(second.onset_s - 3.9) < 1e-9
    assert got.late == 1 and got.instructions == 2


def test_every_trial_type_maps_to_its_distractor() -> None:
    assert fk.distractor_of("l") is None and fk.distractor_of("r") is None
    assert fk.distractor_of("r_NoAudCue") is None
    assert fk.distractor_of("r_-2.5FullX2") is None
    assert fk.distractor_of("r_-2.5Mini(FullX0.75)") is None
    assert fk.distractor_of("l_-2.5Mini(FullX0.5)") == 2.5
    assert fk.distractor_of("r_-3.8Full") == 3.8 and fk.distractor_of("l_-0.8Mini") == 0.8


@pytest.mark.data("finkelstein2021")
def test_the_processed_files_hold_no_blinded_outcome() -> None:
    folder = PROCESSED_ROOT / fk.DATASET
    paths = sorted(folder.glob("*.npz"))
    if not paths:
        pytest.skip("no processed Finkelstein sessions")
    for path in paths:
        t = read_session(path).trials
        blinded = t["perturbation_label_raw"] != ""
        assert np.all(t["outcome"][blinded] == fk.LOCKED)
        assert np.all(t["lick_side_actual"][blinded] == fk.LOCKED)
        assert not np.any(t["outcome"][~blinded] == fk.LOCKED)


def test_the_cards_reader_never_shows_a_blinded_value(tmp_path: Path) -> None:
    trials = [
        {
            "trial_type_name": "l",
            "trial_instruction": "left",
            "outcome": "hit",
            "early_lick": "no early",
            "go": 4.7,
        },
        {
            "trial_type_name": "l_-1.6Mini",
            "trial_instruction": "left",
            "outcome": "SECRET",
            "early_lick": "SECRET",
            "go": 4.7,
        },
    ]
    _file(tmp_path / "s.nwb", trials, [(14.7 - 1.6, 0.75)])
    plain = np.array([0])
    with h5py.File(tmp_path / "s.nwb", "r") as f:
        for path in fk.BLINDED_COLUMNS:
            assert fk._read_for_card(f[path], path, plain) == [
                "hit" if "outcome" in path else "no early"
            ]
        stamps = "acquisition/LabeledEvents/timestamps"
        assert fk._read_for_card(f[stamps], stamps, plain) is None
        with pytest.raises(fk.FinkelsteinError):
            fk.event_times(
                f,
                "left lick",
                f["intervals/trials/start_time"][()],
                f["intervals/trials/stop_time"][()],
            )


def test_the_lick_latency_reads_only_responded_plain_trials(tmp_path: Path) -> None:
    trials = [
        {
            "trial_type_name": "l",
            "trial_instruction": "left",
            "outcome": "hit",
            "early_lick": "no early",
            "go": 4.7,
        },
        {
            "trial_type_name": "r_-0.8Full",
            "trial_instruction": "right",
            "outcome": "SECRET",
            "early_lick": "SECRET",
            "go": 4.7,
        },
        {
            "trial_type_name": "r",
            "trial_instruction": "right",
            "outcome": "ignore",
            "early_lick": "no early",
            "go": 4.7,
        },
    ]
    _file(tmp_path / "s.nwb", trials, [(14.7 - 0.8, 2.25), (14.7 - 2.5, 2.25), (24.7 - 2.5, 2.25)])
    with h5py.File(tmp_path / "s.nwb", "r") as f:
        got = fk.first_lick_latencies(f, fk.read_trials(f))
    assert abs(got[0] - 0.1) < 1e-9
    assert np.isnan(got[1]) and np.isnan(got[2])
