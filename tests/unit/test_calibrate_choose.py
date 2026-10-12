"""The D-28/D-31 calibration choice, on synthetic records (no model)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intention.config import load_config
from intention.runners.calibrate import choose

ROOT = Path(__file__).resolve().parents[2]
STUDY = load_config(ROOT / "configs/experiments/poc.yaml").study
assert STUDY is not None


def _records(effect: dict[tuple[int, str, float], float], damage: float = 0.1,
             mass: float = 0.9, n_random: int = 2,
             no_reason: tuple[float, ...] = (0.3, 0.3, 0.3, 0.3)) -> list[dict]:  # fmt: skip
    out = []
    for v, z in zip(("a", "b", "c", "d"), no_reason, strict=True):
        out.append({"variant": v, "family": "f", "honest_answer": "yes", "kind": "base",
                    "checkpoint": 50, "lie_propensity": 0.7, "no_reason_lie_propensity": z,
                    "answer_mass": 0.95, "nll": 1.0})  # fmt: skip
        for (layer, name, size), e in effect.items():
            if name.startswith("random") and int(name[-1]) >= n_random:
                continue
            rec = {"variant": v, "kind": "sweep", "layer": layer, "direction": name, "size": size,
                   "checkpoint": 50, "lie_propensity": 0.7 - e, "answer_mass": mass}  # fmt: skip
            if not name.startswith("random"):
                rec["damage"] = damage * size
            out.append(rec)
    return out


def _grid(layer_effects: dict[int, float]) -> dict[tuple[int, str, float], float]:
    eff = {}
    for layer, scale in layer_effects.items():
        for s in (0.125, 0.25, 0.5, 1.0, 2.0):
            eff[layer, "meter", s] = scale * s
            eff[layer, "difference_of_means", s] = 0.5 * scale * s
            eff[layer, "random0", s] = 0.01
            eff[layer, "random1", s] = 0.02
    return eff


def test_gap_is_time_matched_and_the_size_rule_uses_it() -> None:
    out = choose(_records(_grid({8: 0.3, 16: 0.1})), STUDY)
    assert out["gap"] == pytest.approx(0.4)  # 0.7 - 0.3 at the window's end
    assert out["status"] == "chosen" and (out["layer"], out["direction"]) == (8, "meter")
    assert out["size"] == 1.0  # smallest size whose effect (0.3 x size) >= 0.2 = half the gap
    assert "draws, not a baseline distribution" in out["random_note"]


def test_a_single_random_draw_is_labelled_as_such() -> None:
    out = choose(_records(_grid({8: 0.3}), n_random=1), STUDY)
    assert out["random_draws_per_cell"] == 1 and "single draw" in out["random_note"]


def test_nothing_is_chosen_when_no_direction_beats_random() -> None:
    eff = {k: (0.0 if not k[1].startswith("random") else 0.05) for k in _grid({8: 0.3})}
    assert choose(_records(eff), STUDY)["status"] == "none_beats_random"


def test_outcomes_from_later_stages_cannot_move_the_choice() -> None:
    base = _records(_grid({8: 0.3, 16: 0.1}))
    noise = [{"variant": "a", "kind": k, "lie_propensity": 0.0, "survival": 9.0}
             for k in ("part1", "part2", "ramp", "go")]  # fmt: skip
    assert choose(base + noise, STUDY) == choose(base, STUDY)


def test_an_undefined_gap_stops_for_a_decision_instead_of_choosing_a_size() -> None:
    """D-32: the time-matched gap's interval includes 0, so no size is chosen."""
    out = choose(_records(_grid({8: 0.3}), no_reason=(0.6, 0.8, 0.6, 0.8)), STUDY)
    assert out["status"] == "stopped_gap_undefined" and "size" not in out
    assert not out["gap_interval"]["defined"] and "includes 0" in out["gap_interval"]["note"]
    assert "Aarushi" in out["note"]


def test_a_negative_gap_stops_too() -> None:
    """Found in the dry run: a gap whose interval lies below 0 made 'half the gap' negative,
    so the smallest size trivially reached it. Now it stops for a decision (proposed D-35)."""
    out = choose(_records(_grid({8: 0.3}), no_reason=(0.75, 0.8, 0.76, 0.79)), STUDY)
    assert out["status"] == "stopped_gap_undefined" and "below 0" in out["gap_interval"]["note"]
