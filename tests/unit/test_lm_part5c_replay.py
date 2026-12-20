"""Part 5c's replays take Part 5b's step, read the bar of D-505, and run once each in order."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import wait_axes_part5b_train as tr
import wait_axes_part5c_replay as rp

NAMES = ["prelude.0.attn.Wqkv.first", "core.0.mlp.fc.second", "core.3.attn.proj.first",
         "coda.1.mlp.proj.second"]  # fmt: skip


def tiny() -> tuple[Any, dict[str, torch.nn.Parameter], torch.optim.Optimizer]:
    g = torch.Generator().manual_seed(3)
    weights = {n: torch.nn.Parameter(torch.randn(6, 5, generator=g)) for n in NAMES}
    return None, weights, torch.optim.AdamW(weights.values(), lr=tr.RATE)


def fake_scores(weights: dict[str, torch.nn.Parameter]) -> Any:
    def scores(model: Any, part: list[dict[str, Any]], wait: int) -> torch.Tensor:
        x = torch.tensor([[float(r["x"] + j) for j in range(6)] for r in part])
        out = x @ weights[NAMES[0]]
        for n in NAMES[1:]:
            out = torch.tanh(out @ weights[n].T @ weights[n] / 10) * 4
        return out * wait

    return scores


PART = [{"x": 0.3, "answer": 1}, {"x": -1.1, "answer": 4}]


def test_the_rate_rises_to_part_5bs_by_step_100() -> None:
    assert rp.rate("plain", 1) == rp.rate("plain", 77) == 1e-4
    assert [rp.rate("warmup", k) for k in (1, 50, 100, 150)] == pytest.approx(
        [1e-6, 5e-5, 1e-4, 1e-4]
    )


def test_the_step_is_part_5bs_and_the_parts_add_up(monkeypatch: pytest.MonkeyPatch) -> None:
    _, mine, opt = tiny()
    _, theirs, opt2 = tiny()
    monkeypatch.setattr(tr, "scores", fake_scores(mine))
    loss, size, split = rp.one(None, mine, opt, PART, 3)
    monkeypatch.setattr(tr, "scores", fake_scores(theirs))
    assert tr.one_step(None, theirs, opt2, PART, 3) == (loss, size)
    for n in NAMES:
        assert torch.equal(mine[n], theirs[n])
    assert size > 1
    assert sum(split[g] for g in rp.PARTS) ** 0.5 == pytest.approx(size, rel=1e-5)
    assert split["core"] == pytest.approx(split["core.0"] + split["core.3"])
    assert sum(rp.shares(split)[g] for g in rp.PARTS) == pytest.approx(1)


def test_the_share_is_read_over_steps_26_to_50() -> None:
    rows = [{"share": {"core": 1.0 if k <= 25 else 0.004}} for k in range(1, 51)]
    assert rp.over(rows)["core"] == pytest.approx(0.004)


@pytest.mark.parametrize(
    ("plain", "warmup", "said"),
    [
        (0.01, 0.5, "not borne out"),
        (0.2, 0.0, "not borne out"),
        (0.009, 0.01, "warmup is adopted"),
        (0.0, 0.0099, "warmup is not adopted"),
    ],
)
def test_what_d_505_reads(plain: float, warmup: float, said: str) -> None:
    arms = {"plain": {"core_over_steps_26_to_50": plain},
            "warmup": {"core_over_steps_26_to_50": warmup}}  # fmt: skip
    assert said in str(rp.says(arms))
    assert rp.says({"plain": arms["plain"]}) is None


@pytest.fixture
def replays(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[list[float]]:
    """The replays on the tiny model, with block one's log taken from a plain replay of it."""
    rows: list[dict[str, Any]] = [{"x": k / 7 - 3, "answer": k % 5, "wait": 4 + k % 3}
                                  for k in range(rp.STEPS * 8)]  # fmt: skip
    monkeypatch.setattr(rp, "OUT", tmp_path / "replay.json")
    monkeypatch.setattr(tr, "SIZE", 8)
    monkeypatch.setattr(tr, "episodes", lambda name: rows)
    monkeypatch.setattr(tr, "declared", dict)
    monkeypatch.setattr(tr, "hold", lambda keep=None: None)
    monkeypatch.setattr(tr, "may_go_on", lambda began=None: None)

    def ready() -> tuple[Any, dict[str, torch.nn.Parameter], torch.optim.Optimizer]:
        model, weights, opt = tiny()
        monkeypatch.setattr(tr, "scores", fake_scores(weights))
        return model, weights, opt

    monkeypatch.setattr(tr, "ready", ready)
    _, weights, opt = ready()
    log = [list(tr.one_step(None, weights, opt, rows[k : k + 8], rows[k]["wait"]))
           for k in range(0, len(rows), 8)]  # fmt: skip
    monkeypatch.setattr(rp, "log", lambda: log)
    return log


def test_the_replays_run_once_in_order(replays: list[list[float]]) -> None:
    with pytest.raises(SystemExit, match="plain replay runs first"):
        rp.replay("warmup")
    rec = rp.replay("plain")
    against = rec["arms"]["plain"]["against_block_one"]
    assert against["largest_relative_difference_length"] == 0
    assert against["largest_relative_difference_loss"] == 0
    assert rec["says"] is None
    with pytest.raises(SystemExit, match="has been read"):
        rp.replay("plain")
    rec = rp.replay("warmup")
    assert [s["rate"] for s in rec["arms"]["warmup"]["steps"]][:2] == pytest.approx([1e-6, 2e-6])
    assert rec["says"] == rp.says(rec["arms"])
    assert json.loads(rp.OUT.read_text())["says"] == rec["says"]
    with pytest.raises(SystemExit, match="has been read"):
        rp.replay("warmup")


def test_a_first_step_unlike_block_ones_stops_the_replay(replays: list[list[float]]) -> None:
    replays[0][1] *= 1.02
    with pytest.raises(SystemExit, match="not block one's"):
        rp.replay("plain")
    assert not rp.OUT.exists()
