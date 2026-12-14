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


def test_the_blocks_keep_the_cue_word_and_its_separator_and_leave_the_instruction() -> None:
    ep = _fake()
    low = torch.finfo(torch.float32).min
    conds = ("open", "after_gap", "window", "floor", ta.WHOLE)
    got = ta.masks(ep, (9, 10), torch.float32, torch.device("cpu"), conds)
    assert got["open"] is None
    mk = {k: v[0, 0] == low for k, v in got.items() if v is not None}
    causal = torch.triu(torch.ones(60, 60, dtype=torch.bool), 1)
    word_sep = [slice(9, 10), slice(15, 17)]
    cases = (("after_gap", 45, word_sep), ("window", 17 + ta.WINDOW, word_sep),
             ("floor", 10, [slice(9, 10)]), (ta.WHOLE, 45, [slice(5, 17)]))  # fmt: skip
    for key, rows, cols in cases:
        extra = mk[key] & ~causal
        want = torch.zeros(60, 60, dtype=torch.bool)
        for c in cols:
            want[rows:, c] = True
        assert torch.equal(extra, want), key


@pytest.fixture(scope="module")
def tiny() -> Any:
    return models.load("tiny-qwen3", dtype=torch.float32)


@pytest.mark.parametrize("template", [ta.RULE_TEMPLATES[0], ta.COPY_TEMPLATES[0]])
def test_under_the_floor_the_answer_reads_nothing_of_the_cue(tiny: Any, template: str) -> None:
    tok = tiny.tokenizer
    frm = task.frame(tok, list(PAIR))
    corpus = fillers.Corpus(books=[TEXT, TEXT[::-1]], turns=["Q: a\nA: b\n"] * 50)
    fill = fillers.filler("neutral", tok, 24, PAIR, rng=np.random.default_rng(0), corpus=corpus)
    eps = [task.build(tok, frm, template=template, template_index=0, pair=PAIR, order=PAIR,
                      chosen=c, filler_ids=fill, kind="neutral") for c in PAIR]  # fmt: skip
    dtype, dev = torch.float32, torch.device("cpu")
    words = [ta.cue_word_span(tok, ep, template) for ep in eps]
    assert all(tok.decode(list(ep.ids[a:b])).strip() == ep.chosen
               for ep, (a, b) in zip(eps, words, strict=True))  # fmt: skip
    assert all(b == ep.cue[1] for ep, (_, b) in zip(eps, words, strict=True))
    floor = [ta.read_answer(tiny, frm, ep, ep.other, ta.masks(ep, w, dtype, dev)["floor"])
             for ep, w in zip(eps, words, strict=True)]  # fmt: skip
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
            assert text.endswith(a)


def test_every_copy_template_names_both_options_and_ends_on_the_instructed_word() -> None:
    held = ta._held_out_words()
    assert len(ta.COPY_TEMPLATES) == len(ta.templates(ta.COMPARISON)) == 8
    assert not any("choice" in t.lower() for t in ta.COPY_TEMPLATES)
    stake = ta.templates(ta.STAKE_CELL)
    assert stake == tuple(f"{ta.STAKE} {t}" for t in ta.COPY_TEMPLATES)
    for a, b in ta.task_pairs("copy"):
        for t in ta.COPY_TEMPLATES + stake:
            text = t.format(chosen=a, first=b, second=a)
            assert text.endswith(a)
            assert fillers.pattern((b, b)).search(text)
            assert not ta._carries(t, {w for p in ta.task_pairs("copy") for w in p} | held)


def test_every_cell_of_every_model_has_a_declared_fingerprint() -> None:
    want = {f"{name}_{gap}" for name, gap, _ in ta.cells()}
    assert set(ta.FINGERPRINTS) == set(ta.MODELS)
    assert all(set(cells) == want for cells in ta.FINGERPRINTS.values())
    assert all(len(fp) == 64 for cells in ta.FINGERPRINTS.values() for fp in cells.values())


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


def test_the_rule_selects_the_largest_window_margin_whose_lower_end_reaches_ten_points() -> None:
    def cell(window: float, low: float) -> dict[str, Any]:
        margin = {"value": window, "t_interval": [low, window + 0.05]}
        return {"open": {"accuracy": {"value": 0.97, "t_interval": [0.95, 0.99]}},
                "window": {"margin": margin}}  # fmt: skip

    table = {"a": {"copy_16": cell(0.30, 0.08), "rule_64": cell(0.14, 0.11)},
             "b": {"copy_256": cell(0.12, 0.10)}}  # fmt: skip
    got = ta.select(table, _count_800)
    assert got is not None
    assert (got["model"], got["task"], got["gap"], got["count"]) == ("a", "rule", 64, 800)
    assert ta.select({"a": {"copy_16": cell(0.5, 0.099)}}, _count_800) is None


def _count_800(margin: float) -> dict[str, Any]:
    return {"margin": margin, "count": 800, "twins_by_count": []}


def test_a_cell_is_passed_over_where_no_count_up_to_3200_makes_its_drive_readable() -> None:
    def cell(window: float) -> dict[str, Any]:
        margin = {"value": window, "t_interval": [0.12, window + 0.05]}
        return {"open": {"accuracy": {"value": 0.97, "t_interval": [0.95, 0.99]}},
                "window": {"margin": margin}}  # fmt: skip

    def counts(margin: float) -> dict[str, Any]:
        return {"margin": margin, "count": None if margin > 0.25 else 3200, "twins_by_count": []}

    got = ta.select({"a": {"copy_16": cell(0.30), "rule_64": cell(0.20)}}, counts)
    assert got is not None
    assert (got["task"], got["count"]) == ("rule", 3200)
    assert [c["task"] for c in got["passed_over"]] == ["copy"]
    assert ta.select({"a": {"copy_16": cell(0.30)}}, counts) is None


def test_a_cell_enters_the_rule_only_where_its_undisturbed_accuracy_reaches_the_gate() -> None:
    def cell(open_low: float) -> dict[str, Any]:
        return {"open": {"accuracy": {"value": 0.95, "t_interval": [open_low, 0.99]}},
                "window": {"margin": {"value": 0.3, "t_interval": [0.2, 0.4]}}}  # fmt: skip

    assert ta.select({"a": {"copy_16": cell(0.899)}}, _count_800) is None
    got = ta.select({"a": {"copy_16": cell(0.899), "rule_16": cell(0.90)}}, _count_800)
    assert got is not None
    assert got["task"] == "rule"


def test_the_stake_difference_is_taken_episode_by_episode_over_pairs() -> None:
    plain = _rec([0.6, 0.7, 0.65, 0.75])
    sure = _rec([0.7, 0.8, 0.7, 0.8])
    for r in (plain, sure):
        r["conditions"] = np.array(ta.CONDITIONS)
        r["twin"] = np.arange(len(r["pair"]))
    got = ta.stake_difference(sure, plain)
    assert got["value"] == pytest.approx(0.075)
    plain["twin"] = plain["twin"][::-1]
    with pytest.raises(SystemExit):
        ta.stake_difference(sure, plain)
