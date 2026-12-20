"""The low-rank weights and the stopping rule of Huginn's fine-tune (Part 5b)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
import torch

from intention.lm import huginn_train as ht


def _model() -> torch.nn.Module:
    def block() -> torch.nn.Module:
        b = torch.nn.Module()
        b.attn, b.mlp = torch.nn.Module(), torch.nn.Module()
        b.attn.Wqkv, b.attn.proj = torch.nn.Linear(4, 12), torch.nn.Linear(4, 4)
        b.mlp.fc, b.mlp.proj = torch.nn.Linear(4, 8), torch.nn.Linear(4, 4)
        return b

    m = torch.nn.Module()
    m.transformer = torch.nn.Module()
    m.transformer.prelude = torch.nn.ModuleList([block()])
    m.transformer.core_block = torch.nn.ModuleList([block(), block()])
    m.transformer.coda = torch.nn.ModuleList([block()])
    m.transformer.adapter = torch.nn.Linear(8, 4)
    return m


def test_the_low_rank_weights_start_as_no_change_and_alone_are_trained() -> None:
    model, x = _model(), torch.randn(2, 4)
    before = model.transformer.core_block[0].attn.Wqkv(x)
    weights = ht.add_low_rank(model, 2, 0)
    layer = model.transformer.core_block[0].attn.Wqkv
    assert torch.equal(layer(x), before)
    assert len(weights) == 4 * 4 * 2
    trained = {id(p) for p in model.parameters() if p.requires_grad}
    assert trained == {id(p) for p in weights.values()}
    weights["core.0.attn.Wqkv.second"].data.fill_(1.0)
    added = (x @ layer.first.T).sum(-1, keepdim=True).expand(-1, 12)
    assert torch.allclose(layer(x) - before, added, atol=1e-5)


def test_the_same_seed_gives_the_same_weights() -> None:
    a, b = (ht.add_low_rank(_model(), 2, 7) for _ in range(2))
    assert all(torch.equal(a[k], b[k]) for k in a)


def test_the_training_stops_at_two_checks_in_a_row_or_at_the_limit() -> None:
    def said(shares: list[float], done: int) -> str | None:
        return ht.stops(shares, done, bar=0.95, limit=12_000)

    assert said([], 0) is None
    assert said([0.96], 2000) is None
    assert said([0.96, 0.94], 4000) is None
    assert said([0.96, 0.94, 0.95], 6000) is None
    assert said([0.5, 0.95, 0.96], 6000) == "reached"
    assert said([0.5] * 6, 12_000) == "limit"
    assert said([0.5, 0.5, 0.5, 0.5, 0.95, 0.95], 12_000) == "reached"


def test_a_reading_before_the_cut_is_refused() -> None:
    empty = torch.zeros(1, 1, dtype=torch.long)
    with pytest.raises(ValueError, match="after the cut"):
        ht.scores_at(SimpleNamespace(), empty, empty[0], empty, empty, 16)
