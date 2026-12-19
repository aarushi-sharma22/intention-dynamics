"""The existence test's single pass (`src/intention/lm/existence_pass.py`) on the tiny Qwen3."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
import torch

from intention.lm import existence_pass as xp
from intention.lm import fillers, holdout, instrument, models, task

PAIR = ("red", "blue")
TEXT = (
    "The road ran along the water for a long way, and the town lay beyond the hill where the old "
    "mill stood. People walked there in the morning and spoke of the weather and of the harvest. "
) * 60


def _load(dtype: torch.dtype) -> Any:
    return models.load("tiny-qwen3", dtype=dtype)


@pytest.fixture(scope="module")
def tiny() -> Any:
    return _load(torch.float32)


def _episode(m: Any) -> tuple[task.Frame, task.Episode]:
    tok = m.tokenizer
    frm = task.frame(tok, list(PAIR))
    corpus = fillers.Corpus(books=[TEXT, TEXT[::-1]], turns=["Q: a\nA: b\n"] * 50)
    fill = fillers.filler("neutral", tok, 24, PAIR, rng=np.random.default_rng(0), corpus=corpus)
    template = holdout.development().hold_templates[0]
    ep = task.build(tok, frm, template=template, template_index=0, pair=PAIR, order=PAIR,
                    chosen="red", filler_ids=fill, kind="neutral")  # fmt: skip
    return frm, ep


def _unit(n: int, seed: int) -> torch.Tensor:
    v = torch.as_tensor(np.random.default_rng(seed).normal(size=n), dtype=torch.float32)
    out: torch.Tensor = v / v.norm()
    return out


def test_a_pass_without_an_edit_matches_the_instrument(tiny: Any) -> None:
    frm, ep = _episode(tiny)
    n_l = instrument.n_layers(tiny)
    logits, st = instrument.forward(tiny, ep, save=(np.array([ep.gap[1] - 1]), tuple(range(n_l))))
    p = xp.run_pass(tiny, frm, ep)
    assert abs(p.diff - xp.score_first(logits.float(), frm, ep)[0]) < 1e-4
    want = torch.stack([s[0] for s in st]).float().cpu().numpy()
    assert np.allclose(p.last, want, atol=1e-5)
    assert p.asked == {} and p.kept == {}


def test_setting_the_axis_puts_the_state_at_the_target_and_nothing_else_moves(tiny: Any) -> None:
    frm, ep = _episode(tiny)
    base = xp.run_pass(tiny, frm, ep)
    width, n_gap, layer = tiny.config.hidden_size, ep.gap[1] - ep.gap[0], 1
    a = _unit(width, 1)
    target = torch.full((n_gap,), 3.0)
    p = xp.run_pass(tiny, frm, ep, edit={layer: ("set", a, target)})
    assert abs(float(p.last[layer] @ a.numpy()) - 3.0) < 1e-4
    assert abs(p.kept[layer] - 1.0) < 1e-4
    assert np.allclose(p.last[:layer], base.last[:layer])
    # setting the axis to where it already is changes nothing
    where = torch.full((n_gap,), float(base.last[layer] @ a.numpy()))
    here = xp.run_pass(tiny, frm, ep, edit={layer: ("set", a, where)})
    assert abs(float(here.last[layer] @ a.numpy()) - float(base.last[layer] @ a.numpy())) < 1e-4


def test_adding_nothing_changes_nothing_and_adding_moves_along_the_direction(tiny: Any) -> None:
    frm, ep = _episode(tiny)
    base = xp.run_pass(tiny, frm, ep)
    width, n_gap = tiny.config.hidden_size, ep.gap[1] - ep.gap[0]
    r = _unit(width, 2)
    zero = xp.run_pass(tiny, frm, ep, edit={0: ("add", r, torch.zeros(n_gap))})
    assert abs(zero.diff - base.diff) < 1e-5
    moved = xp.run_pass(tiny, frm, ep, edit={0: ("add", r, torch.full((n_gap,), 2.0))})
    assert abs(float((moved.last[0] - base.last[0]) @ r.numpy()) - 2.0) < 1e-4
    assert np.allclose(moved.asked[0], 2.0)


def test_the_block_leaves_the_gap_alone_and_covers_the_separator(tiny: Any) -> None:
    frm, ep = _episode(tiny)
    base = xp.run_pass(tiny, frm, ep)
    full = xp.run_pass(tiny, frm, ep, mask=xp.cue_block(tiny, ep))
    cue = xp.run_pass(tiny, frm, ep, mask=xp.cue_block(tiny, ep, "cue"))
    assert np.allclose(full.last, base.last, atol=1e-5)
    assert np.allclose(cue.last, base.last, atol=1e-5)
    m = xp.cue_block(tiny, ep)
    low = torch.finfo(m.dtype).min
    assert bool((m[0, 0, ep.gap[1] :, ep.cue[0] : ep.gap[0]] == low).all())
    assert bool((m[0, 0, ep.gap[1] :, ep.gap[0] : ep.gap[1]] == 0).all())
    assert full.diff != base.diff


def test_rounding_to_bfloat16_shows_in_the_kept_share() -> None:
    m = _load(torch.bfloat16)
    frm, ep = _episode(m)
    width, n_gap = m.config.hidden_size, ep.gap[1] - ep.gap[0]
    r = _unit(width, 3)
    big = xp.run_pass(m, frm, ep, edit={0: ("add", r, torch.full((n_gap,), 50.0))})
    small = xp.run_pass(m, frm, ep, edit={0: ("add", r, torch.full((n_gap,), 1e-6))})
    assert big.kept[0] > 0.9
    assert small.kept[0] < 0.5
