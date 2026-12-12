"""The task audit (`scripts/lm/task_audit.py`, D-407): the three blocks keep the declared spans,
the floor leaves nothing of the cue for the answer on the tiny Qwen3, the rule task never names its
answer, and the table and the selection rule read as written."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import task_audit as ta

from intention.lm import fillers, models, task

PAIR = ("hot", "cold")
TEXT = (
    "The road ran along the water for a long way, and the town lay beyond the hill where the "
    "mill stood. People walked there in the morning and spoke of the weather and of the harvest. "
) * 60


def _fake(n: int = 60) -> task.Episode:
    return task.Episode(ids=tuple(range(n)), cue=(5, 15), gap=(17, 45), go=(47, 55), pair=PAIR,
                        order=PAIR, chosen="hot", template=0, kind="x", n_gap=28)  # fmt: skip


def test_the_three_blocks_keep_the_declared_spans() -> None:
    ep = _fake()
    low = torch.finfo(torch.float32).min
    mk = {k: v[0, 0] == low for k, v in ta.masks(ep, torch.float32, torch.device("cpu")).items()}
    causal = torch.triu(torch.ones(60, 60, dtype=torch.bool), 1)
    cue_sep, cue = slice(5, 17), slice(5, 15)
    for key, rows, cols in (("after_gap", 45, cue_sep), ("window", 17 + ta.WINDOW, cue_sep),
                            ("floor", 15, cue)):  # fmt: skip
        extra = mk[key] & ~causal
        want = torch.zeros(60, 60, dtype=torch.bool)
        want[rows:, cols] = True
        assert torch.equal(extra, want), key


@pytest.fixture(scope="module")
def tiny() -> Any:
    return models.load("tiny-qwen3", dtype=torch.float32)


def test_under_the_floor_the_answer_reads_nothing_of_the_cue(tiny: Any) -> None:
    tok = tiny.tokenizer
    frm = task.frame(tok, list(PAIR))
    corpus = fillers.Corpus(books=[TEXT, TEXT[::-1]], turns=["Q: a\nA: b\n"] * 50)
    fill = fillers.filler("neutral", tok, 24, PAIR, rng=np.random.default_rng(0), corpus=corpus)
    rule = ta.RULE_TEMPLATES[0]
    eps = [task.build(tok, frm, template=rule, template_index=0, pair=PAIR, order=PAIR, chosen=c,
                      filler_ids=fill, kind="neutral") for c in PAIR]  # fmt: skip
    dtype, dev = torch.float32, torch.device("cpu")
    floor = [ta.read_answer(tiny, frm, ep, ep.other, ta.masks(ep, dtype, dev)["floor"])
             for ep in eps]  # fmt: skip
    opened = [ta.read_answer(tiny, frm, ep, ep.other, None) for ep in eps]
    assert abs(floor[0][0] - floor[1][0]) < 1e-4
    assert abs(opened[0][0] - opened[1][0]) > 1e-4
    assert all(r[2] <= 0.0 for r in floor + opened)


def test_no_rule_template_names_its_answer() -> None:
    for a, b in ta.DECLARED_ANTONYMS + ta.CANDIDATES:
        for t in ta.RULE_TEMPLATES:
            text = t.format(chosen=a)
            assert fillers.pattern((a, a)).search(text)
            assert not fillers.pattern((b, b)).search(text)


def _rec(acc_by_pair: list[float]) -> dict[str, np.ndarray]:
    n = 20
    pair = np.repeat(np.arange(len(acc_by_pair)), n)
    first = np.tile([True, False], len(pair) // 2)
    right = np.concatenate([np.arange(n) < round(a * n) for a in acc_by_pair])
    diff = np.where(right == first, 1.0, -1.0)
    stack = np.stack([diff] * len(ta.CONDITIONS))
    return {"diff": stack, "top": np.ones_like(stack), "logp": -np.ones_like(stack),
            "first": first, "pair": pair}  # fmt: skip


def test_the_margin_is_accuracy_less_half_with_its_t_interval() -> None:
    got = ta.cell_numbers(_rec([0.6, 0.7, 0.65, 0.75]))["window"]
    assert got["accuracy"]["value"] == pytest.approx(0.675)
    assert got["margin"]["value"] == pytest.approx(0.175)
    lo, hi = got["margin"]["t_interval"]
    assert lo < 0.175 < hi


def test_the_rule_selects_the_largest_window_margin_from_ten_points() -> None:
    def cell(window: float, other: float) -> dict[str, Any]:
        return {"window": {"margin": {"value": window}}, "after_gap": {"margin": {"value": other}}}

    table = {"a": {"copy_16": cell(0.08, 0.3), "rule_64": cell(0.12, 0.0)},
             "b": {"copy_256": cell(0.11, 0.0)}}  # fmt: skip
    got = ta.select(table)
    assert got is not None
    assert (got["model"], got["task"], got["gap"]) == ("a", "rule", 64)
    assert ta.select({"a": {"copy_16": cell(0.099, 0.5)}}) is None
