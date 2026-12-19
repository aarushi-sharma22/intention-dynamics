"""Run A's masks and draws (D-468 item 1)."""

from __future__ import annotations

import numpy as np
import torch

from intention.lm import instructed as ins


def test_blocks_by_arm() -> None:
    assert ins.blocks("open", 10, (6, 7)) == []
    assert ins.blocks("handover", 10, (6, 7)) == [ins.Block(10 + ins.OPEN_TOKENS, 1, 10)]
    assert ins.blocks("floor", 10, (6, 7)) == [ins.Block(7, 6, 7)]


def test_allowed_is_causal_skips_padding_and_blocks() -> None:
    rows = [list(range(12)), list(range(10))]
    bl = [ins.blocks("handover", 6, (3, 4)), ins.blocks("floor", 6, (3, 4))]
    a = ins.allowed(rows, bl)
    assert a.shape == (2, 12, 12)
    assert not a[0, 3, 4] and a[0, 4, 3]  # causal
    assert a[0, 9, 5] and not a[0, 10, 5] and a[0, 10, 0] and a[0, 10, 6]  # handover from 10 on
    pad = 2
    assert not a[1, 5, 0] and a[1, 0, 0] and a[1, 1, 1] and not a[1, 1, 0]  # padding
    assert a[1, pad + 3, pad + 3] and not a[1, pad + 4, pad + 3] and a[1, pad + 4, pad + 2]


def test_handover_see_cuts_the_prompt_but_its_first_token() -> None:
    see = ins.handover_see([3, 5])
    mask = torch.tensor([[0, 0, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1, 1]])
    assert torch.equal(see(mask, ins.OPEN_TOKENS), mask)
    out = see(mask, ins.OPEN_TOKENS + 1)
    assert out[0].tolist() == [0, 0, 1, 0, 0, 1, 1, 1]
    assert out[1].tolist() == [1, 0, 0, 0, 0, 1, 1, 1]


def test_draws_repeat_and_line_up_by_token() -> None:
    a, b = ins.Draws([3, 9], 50), ins.Draws([9], 50)
    first, second = a.noise(), a.noise()
    assert not torch.equal(first, second)
    b.noise()
    assert torch.equal(b.noise()[0], second[1])  # episode 9's second draw, whatever rows run beside
    scores = torch.zeros(2, 50)
    scores[:, 7] = -torch.inf
    got = ins.Draws([3, 9], 50)(scores, 0)
    assert torch.isinf(got[:, 7]).all() and torch.isfinite(got[:, :7]).all()


def test_draws_sample_at_the_temperature() -> None:
    d = ins.Draws(list(range(4000)), 2, temperature=0.7)
    scores = torch.tensor([[0.0, 0.7]]).repeat(4000, 1)
    share = float((d(scores, 0).argmax(1) == 1).float().mean())
    assert abs(share - 1 / (1 + np.exp(-1.0))) < 0.03


def test_by_pair_answers_averages_the_two_answers() -> None:
    hit = np.array([1.0, 1.0, 1.0, 0.0, 0.0, 1.0])
    first = np.array([True, True, False, False, True, False])
    pair = np.array([0, 0, 0, 0, 1, 1])
    assert ins.by_pair_answers(hit, first, pair).tolist() == [0.75, 0.5]
