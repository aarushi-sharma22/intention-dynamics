"""The engine, mouse v1: its load list, its refusals and its two channels."""

from __future__ import annotations

import re

import numpy as np
import pytest

from intention.bio.engine import (
    PRESETS,
    SPECIES,
    Direct,
    Input,
    Parameters,
    Refusal,
    TrialSpec,
    run_trial,
)
from intention.bio.engine.params import GRADES, TABLE, Param


def test_every_load_list_row_parses_with_a_grade() -> None:
    p = Parameters.load()
    assert p.rows and all(r.grade in GRADES for r in p.rows.values())
    listed = len(
        re.findall(r"^\| `", TABLE.read_text(encoding="utf-8").split("load list")[1], re.M)
    )
    assert listed == len(p.rows)


def test_a_missing_row_is_refused() -> None:
    with pytest.raises(Refusal, match=r"no row for direct\.inagaki2019\.both\.0\.1"):
        run_trial(TrialSpec("inagaki2019", "right", direct=Direct("both", 0.1)), 5)


def test_a_retired_form_is_refused() -> None:
    p = Parameters.load()
    key = "direct.map2024.left.5.5"
    q = Parameters(p.rows | {key: Param(key, {"form": "force", "f": -0.52}, "D", "old")}, p.source)
    with pytest.raises(Refusal, match="retired"):
        run_trial(TrialSpec("map2024", "right", direct=Direct("left", 5.5)), 5, params=q)


def test_the_monkey_slot_is_empty_and_the_fly_slot_takes_a_fly_trial() -> None:
    assert set(SPECIES) == {"mouse", "fly", "monkey"}
    with pytest.raises(Refusal, match="the monkey slot is empty"):
        run_trial(TrialSpec("chen2021", "right", species="monkey"), 5)
    with pytest.raises(Refusal, match="the fly slot takes a FlyTrial"):
        run_trial(TrialSpec("chen2021", "right", species="fly"), 5)


def test_an_input_before_the_delay_is_refused() -> None:
    with pytest.raises(Refusal, match="gate's gain outside the delay"):
        run_trial(TrialSpec("finkelstein2021", "left", inputs=(Input(-1.8),)), 5)


def test_a_depth_without_a_row_is_refused() -> None:
    with pytest.raises(Refusal, match="deepening"):
        run_trial(TrialSpec("chen2021", "right", depth="deepening"), 5)


def test_depth_across_training_is_refused_for_animals_not_yet_trained() -> None:
    with pytest.raises(Refusal, match="same animals through learning"):
        run_trial(TrialSpec("chen2021", "right", training="naive"), 5)
    out = run_trial(TrialSpec("chen2021", "right"), 5)
    assert out.used["depth.across_trials"] == "E"


def _without_production(p: Parameters) -> Parameters:
    return Parameters(
        {k: v for k, v in p.rows.items() if not k.startswith("production.")}, p.source
    )


def test_runs_start_at_the_instructed_stable_point_and_keep_their_paths() -> None:
    p = _without_production(Parameters.load())
    out = run_trial(TrialSpec("chen2021", "left"), 20, keep_paths=True, params=p)
    assert out.paths is not None
    assert out.times[0] == 0.0
    assert np.allclose(out.paths[:, 0], p.get("store.left"), atol=1e-6)
    assert out.used["store.left"] == "B" and out.used["depth.schedule"] == "B"


def test_production_starts_at_the_sample_and_pulls_toward_the_instructed_well() -> None:
    p = _without_production(Parameters.load())
    row = Param("production.chen2021", {"k0": 5.0, "tau": 0.5,
                                        "start": {"left": [0.0, 0.1], "right": [0.0, 0.1]}},
                "B", "a test row")  # fmt: skip
    q = Parameters(p.rows | {"production.chen2021": row}, p.source)
    sample = q.get("timing.chen2021")["sample"]
    for side, sign in (("left", -1), ("right", 1)):
        out = run_trial(TrialSpec("chen2021", side), 200, keep_paths=True, params=q)
        assert out.paths is not None
        assert np.isclose(out.times[0], -sample)
        assert abs(float(out.paths[:, 0].mean())) < 0.05
        assert sign * float(out.paths[:, -1].mean()) > 0.5


def test_the_same_seed_gives_the_same_runs() -> None:
    spec = TrialSpec("finkelstein2021", "left", inputs=(Input(0.4),))
    a, b = run_trial(spec, 50, seed=3), run_trial(spec, 50, seed=3)
    assert np.array_equal(a.lick, b.lick)


def test_a_direct_push_moves_the_ball_and_the_no_opsin_light_does_not() -> None:
    lit = run_trial(TrialSpec("inagaki2019", "right", direct=Direct("both", 0.3)), 200,
                    seed=1, keep_paths=True)  # fmt: skip
    dark = run_trial(TrialSpec("inagaki2019", "right"), 200, seed=1, keep_paths=True)
    assert lit.paths is not None and dark.paths is not None
    col = 59  # 0.59 s, the light's last step at full power
    assert abs(float(lit.paths[:, col].mean())) < abs(float(dark.paths[:, col].mean())) - 0.3
    dark = run_trial(TrialSpec("map2024", "right"), 200, seed=1, keep_paths=True)
    blank = run_trial(TrialSpec("map2024", "right", direct=Direct("no_opsin", 5.5)), 200,
                      seed=1, keep_paths=True)  # fmt: skip
    assert blank.paths is not None and dark.paths is not None
    assert np.allclose(blank.paths, dark.paths)


def test_the_secondary_pulls_toward_its_reset_point() -> None:
    p = Parameters.load()
    key, reset = "direct.map2024.both.5.5", -0.6
    row = {"form": "pull to reset", "g": 200.0, "reset": reset}
    q = Parameters(p.rows | {key: Param(key, row, "C", "D-259's secondary")}, p.source)
    spec = TrialSpec("map2024", "right", direct=Direct("both", 5.5))
    lit = run_trial(spec, 200, seed=1, keep_paths=True, params=q)
    dark = run_trial(TrialSpec("map2024", "right"), 200, seed=1, keep_paths=True)
    assert lit.paths is not None and dark.paths is not None
    col = 49
    lit_gap = abs(float(lit.paths[:, col].mean()) - reset)
    assert lit_gap < abs(float(dark.paths[:, col].mean()) - reset) - 0.3


def test_every_preset_names_a_channel_and_a_measured_number() -> None:
    assert {p.channel for p in PRESETS} <= {"direct", "input", "none"}
    assert all(p.measured and p.source and p.specs for p in PRESETS)
