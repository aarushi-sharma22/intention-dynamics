"""Tests of the Finkelstein fit and its scoring's pieces (D-188), on synthetic trials."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

from intention.bio.fit import finkelstein as fz
from intention.bio.toy.routes import filtered, tuned
from intention.bio.toy.v2 import finkelstein_path as fp


def test_each_trial_type_takes_its_class() -> None:
    assert fz.class_of("") == 0
    assert [fz.class_of(f"l_-{o}{p}") for o in ("1.6", "0.8") for p in ("Full", "Mini")] == [
        1,
        2,
        3,
        4,
    ]
    for other in ("l_-3.8Full", "r_-2.5FullX2", "l_-2.5Mini(FullX0.5)", "r_NoAudCue"):
        assert fz.class_of(other) == -1


def _session(kinds: list[tuple[int, str, str, bool, float, int]]) -> Any:
    trials = np.array(
        [
            (t, side, label, perturbed, delay, units, 5.0)
            for t, side, label, perturbed, delay, units in kinds
        ],
        dtype=[
            ("trial_id", "<i8"),
            ("lick_side_instructed", "<U8"),
            ("perturbation_label_raw", "<U24"),
            ("perturbed", "?"),
            ("delay_length_s", "<f8"),
            ("units_recording", "<i8"),
            ("t_go", "<f8"),
        ],
    )
    return SimpleNamespace(sidecar=SimpleNamespace(session_id="s"), trials=trials)


KINDS = [
    (1, "left", "", False, 2.0, 50),
    (2, "left", "l_-1.6Full", True, 2.0, 50),
    (3, "left", "l_-1.6Full", True, 2.0, 50),
    (4, "right", "r_-0.8Mini", True, 2.4, 50),
    (5, "right", "r_-0.8Mini", True, 2.0, 30),
    (6, "left", "l_-3.8Full", True, 2.0, 50),
    (7, "right", "r_-0.8Mini", True, 2.0, 50),
]


def test_the_fit_half_holds_no_score_half_trial_and_counts_each_step() -> None:
    halves = {2: "fit", 3: "score", 4: "fit", 5: "fit", 6: "fit", 7: "score"}
    rows, codes, removed = fz.half_rows(_session(KINDS), halves, "fit")
    assert rows.tolist() == [1]
    assert codes.tolist() == [1]
    assert removed == {"onset": 1, "delay": 1, "decision 5": 1, "side or go cue": 0}
    rows, codes, _ = fz.half_rows(_session(KINDS), halves, "score")
    assert rows.tolist() == [2, 6] and codes.tolist() == [1, 4]


def test_a_lock_that_disagrees_with_the_perturbed_field_is_refused() -> None:
    with pytest.raises(ValueError, match="disagree"):
        fz.half_rows(_session(KINDS), {2: "fit"}, "fit")


def test_a_record_that_reads_a_score_half_trial_is_caught() -> None:
    record = {"sessions": [{"session": "s", "trial_ids": {"plain": [1], "fit": [2, 3]}}]}
    assert fz.touched_score_half(record, {"s": {2: "fit", 3: "score"}}) == ["s/3"]
    assert fz.touched_score_half(record, {"s": {1: "fit", 2: "fit", 3: "fit"}}) == ["s/1"]
    assert fz.touched_score_half(record, {"s": {2: "fit", 3: "fit"}}) == []


def test_the_gate_passes_only_on_both_parts() -> None:
    clear = {"gate": {"interval": [1.0, 5.0]}}
    spans = {"gate": {"interval": [-1.0, 5.0]}}
    falling, rising = {"gain": [3.0, 1.0]}, {"gain": [1.0, 3.0]}
    assert fz.gate_passes(clear, falling)["passes"]
    assert not fz.gate_passes(clear, rising)["passes"]
    assert not fz.gate_passes(spans, falling)["passes"]


def test_the_posterior_at_an_onset_is_the_filter_run_to_it() -> None:
    rng = np.random.default_rng(0)
    grid = np.linspace(-2.0, 2.0, 41)
    step = tuned.transition(grid, -1.0 * grid, np.full(grid.size, 0.8), fz.BIN_S)
    e = rng.normal(size=(3, 10, grid.size))
    first = fz.posterior_at(e, [step] * 9, 1)
    w = np.exp(e[:, 0] - e[:, 0].max(axis=1, keepdims=True))
    np.testing.assert_allclose(first, w / w.sum(axis=1, keepdims=True))
    later = fz.posterior_at(e, [step] * 9, 6)
    np.testing.assert_allclose(later.sum(axis=1), 1.0)
    alpha = first
    for t in range(1, 6):
        joint = (alpha @ step) * np.exp(e[:, t] - e[:, t].max(axis=1, keepdims=True))
        alpha = joint / joint.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(later, alpha)


def test_the_prediction_follows_the_push() -> None:
    grid = np.linspace(-3.0, 3.0, 61)
    emissions = np.full((1, 40, grid.size), -50.0)
    emissions[:, :, np.argmin(np.abs(grid + 1.0))] = 0.0  # every bin says the trial sits at -1
    session = fp.Session(
        "s",
        grid,
        0.1,
        (emissions, np.zeros(1, dtype=np.int8)),
        (emissions, np.zeros(1, dtype=np.int8)),
        {},
    )
    beta = filtered._nearest(np.zeros_like, -2.0, 2.0, fp.COEFFICIENTS)
    codes = np.array([1], dtype=np.int8)

    def share(gain: float) -> float:
        gate = {"beta": beta.tolist(), "ratio": 1.0, "gain": [gain, gain]}
        got = fz.predicted_right(
            session, codes, emissions, gate, lo=-2.0, hi=2.0, latency=0.0, seed=1
        )
        return got["early"][0]

    assert share(0.0) < 0.05
    assert share(20.0) > 0.95
