"""Gates 2 and 3 of Part 5b run in their order, once each, on a training that reached its bar."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import wait_axes_part5b_gates as ga

ROWS = [{"pair": p, "word": k} for p in range(20) for k in range(8)]


@pytest.fixture
def record(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, Any]:
    """A finished training of two blocks, as `block` leaves it."""
    rec = {"said": "reached", "blocks": [{}, {}], "stop_episodes": "s", "trained_on": "4000"}
    monkeypatch.setattr(ga.p4, "OUT", tmp_path)
    monkeypatch.setattr(ga.tr, "WEIGHTS", tmp_path)
    monkeypatch.setattr(ga.tr, "declared", lambda: {"stop": "s"})
    monkeypatch.setattr(ga.tr, "episodes", lambda name: list(range(12_000)))
    monkeypatch.setattr(ga.p4, "fingerprint", lambda rows: str(len(rows)))
    monkeypatch.setattr(ga.tr, "record", lambda: rec)
    return rec


def test_the_weights_are_those_of_the_last_check(record: dict[str, Any]) -> None:
    assert ga.trained()[1].name == "weights_4000.pt"


@pytest.mark.parametrize(
    ("change", "match"),
    [
        ({"said": None}, "not reached"),
        ({"said": "limit"}, "not reached"),
        ({"stop_episodes": "other"}, "reread"),
        ({"trained_on": "other"}, "dropped"),
    ],
)
def test_no_gate_on_an_unfinished_or_changed_training(
    record: dict[str, Any], change: dict[str, Any], match: str
) -> None:
    record.update(change)
    with pytest.raises(SystemExit, match=match):
        ga.trained()


def test_gate_3_waits_for_a_pass_and_each_gate_is_read_once(
    record: dict[str, Any], tmp_path: Path
) -> None:
    with pytest.raises(SystemExit, match="gate 2 has passed"):
        ga.gate3()
    (tmp_path / "part5b_gate2.json").write_text(json.dumps({"passes": False}))
    with pytest.raises(SystemExit, match="gate 2 has passed"):
        ga.gate3()
    with pytest.raises(SystemExit, match="read once"):
        ga.gate2()


def test_gate_3_reads_the_wait_of_4_alone(
    record: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Right at the first reading in 3 of 4 episodes and wrong at every later one."""
    pairs = ga.ta.task_pairs(ga.p4.TASK)
    rows = [r | {"correct": pairs[r["pair"]][r["word"] % 2]} for r in ROWS]
    sign = np.array([1.0 if r["word"] % 2 == 0 else -1.0 for r in rows])
    diff = -np.repeat(sign[:, None], 5, axis=1)
    diff[:, 0] = sign * np.where(np.array([r["word"] for r in rows]) < 6, 1.0, -1.0)
    monkeypatch.setattr(ga, "scores", lambda *a, **k: (SimpleNamespace(), rows, diff, {}))
    (tmp_path / "part5b_gate2.json").write_text(json.dumps({"passes": True}))
    got = ga.gate3()
    assert got["margin"]["value"] == pytest.approx(0.25)
    assert got["passes"]
    assert got["iterations"] == 20
