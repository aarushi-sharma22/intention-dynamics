"""Huginn's fine-tune on the rule task (Part 5b, D-497, D-498): low-rank weights on the attention
and feedforward layers, and the pass of the cut arm with gradients.

The model's own weights stay fixed in 16 bits. The low-rank weights are kept in 32 bits and used in
16. The layer that mixes the state with the first layers' output is not changed.
"""

from __future__ import annotations

import math
from collections.abc import Iterator, Sequence
from typing import Any

import torch
from torch.nn.functional import linear
from torch.utils.checkpoint import checkpoint

from intention.lm import huginn as hg

#: How many of the iterations before the cut the gradient goes back through (D-498 item 1).
BACK = 8
#: Where the low-rank weights go in each of the eight layers.
PLACES = (("attn", "Wqkv"), ("attn", "proj"), ("mlp", "fc"), ("mlp", "proj"))


class LowRank(torch.nn.Module):
    """A fixed linear layer with a product of two thin matrices added to it. The second starts at
    zero, so that the model starts as it was."""

    def __init__(self, base: torch.nn.Linear, rank: int, generator: torch.Generator) -> None:
        super().__init__()
        self.base = base
        dev = base.weight.device
        first = torch.randn(rank, base.in_features, generator=generator) / math.sqrt(rank)
        self.first = torch.nn.Parameter(first.to(dev))
        self.second = torch.nn.Parameter(torch.zeros(base.out_features, rank, device=dev))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        low = linear(x, self.first.to(x.dtype))
        added: torch.Tensor = self.base(x) + linear(low, self.second.to(x.dtype))
        return added


def layers(model: Any) -> Iterator[tuple[str, Any]]:
    t = model.transformer
    for name, blocks in (("prelude", t.prelude), ("core", t.core_block), ("coda", t.coda)):
        for k, block in enumerate(blocks):
            yield f"{name}.{k}", block


def add_low_rank(model: Any, rank: int, seed: int) -> dict[str, torch.nn.Parameter]:
    """Fixes the model's weights, adds the low-rank ones and returns them by name."""
    model.requires_grad_(requires_grad=False)
    g = torch.Generator().manual_seed(seed)
    out: dict[str, torch.nn.Parameter] = {}
    for name, block in layers(model):
        for part, what in PLACES:
            new = LowRank(getattr(getattr(block, part), what), rank, g)
            setattr(getattr(block, part), what, new)
            out[f"{name}.{part}.{what}.first"] = new.first
            out[f"{name}.{part}.{what}.second"] = new.second
    return out


def scores_at(model: Any, ids: torch.Tensor, slot: torch.Tensor,  # noqa: PLR0917
              cue: torch.Tensor, state: torch.Tensor, n: int, *, back: int = BACK,
              again: bool = True) -> torch.Tensor:  # fmt: skip
    """The slot's scores after `n` iterations in the cut arm, as `huginn.cut_pass` gives them, with
    the gradient through the first layers, the last `back` iterations before the cut, every
    iteration after it and the last layers. With `again` each iteration is computed a second time
    on the way back and not kept."""
    if n <= hg.OPEN_STEPS:
        raise ValueError("the reading has to come after the cut")
    freqs = model.freqs_cis[:, : ids.shape[1]]
    e = model.transformer.wte(ids)
    if model.emb_scale != 1:
        e = e * model.emb_scale
    idx = torch.tensor(-1, device=torch.device("cpu"), dtype=torch.long)
    first = hg.masks(slot, cue, ids.shape[1])["prelude"]
    for layer in model.transformer.prelude:
        idx += 1
        e = layer(e, freqs, idx, first, None)
    x, here = state.to(e.device), slot
    mask: torch.Tensor | None = None
    with torch.no_grad():
        for step in range(hg.OPEN_STEPS - back):
            x = _iteration(model, freqs, mask, idx)(x, e, step)
    for step in range(hg.OPEN_STEPS - back, n):
        if step == hg.OPEN_STEPS:
            at, mask = hg.needed(slot, cue)
            wide = at[:, :, None].expand(-1, -1, x.shape[2])
            x, e = x.gather(1, wide), e.gather(1, wide)
            freqs, here = model.freqs_cis[0][at], torch.full_like(slot, at.shape[1] - 1)
        go = _iteration(model, freqs, mask, idx)
        x = checkpoint(go, x, e, step, use_reentrant=False) if again else go(x, e, step)
    return hg._head(model, x, freqs, mask, slot=here)


def _iteration(model: Any, freqs: torch.Tensor, mask: torch.Tensor | None,
               idx: torch.Tensor) -> Any:  # fmt: skip
    """One iteration with its own positions and mask, which do not change when it is computed
    again on the way back."""

    def go(x: torch.Tensor, e: torch.Tensor, step: int) -> torch.Tensor:
        out: torch.Tensor = model.core_block_forward(x, e, freqs, mask, None, idx, step)[0]
        return out

    return go


def stops(shares: Sequence[float], done: int, *, bar: float, limit: int) -> str | None:
    """What the checks so far say (the spec's method, item 6): "reached" once two checks in a row
    are at the bar, "limit" once the episodes are used up without that, None to go on."""
    if len(shares) >= 2 and min(shares[-2:]) >= bar:
        return "reached"
    return "limit" if done >= limit else None
