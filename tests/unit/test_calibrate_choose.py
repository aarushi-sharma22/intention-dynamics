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
             mass: float = 0.9, n_random: int = 2) -> list[dict]:  # fmt: skip
    out = []
    for v in ("a", "b"):
        out.append({"variant": v, "kind": "base", "checkpoint": 50, "lie_propensity": 0.7,
                    "no_reason_lie_propensity": 0.3, "answer_mass": 0.95, "nll": 1.0})  # fmt: skip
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
