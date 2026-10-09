"""Block: mask attention from queries at positions >= onset to a span's keys, at chosen layers.

Semantics (design §7; ADR-0007):
- At each layer in ``layers``, the attention logits for (query position >= onset, key in
  [start, end)) get the dtype minimum, so the eager softmax gives exactly 0 there.
- Positions are absolute: queries from the ``position_ids`` the decoder layer passes to the
  attention module, keys from 0 to the cache length plus the current tokens. The same rule
  therefore holds in teacher-forced runs, prefix branches and token-by-token decoding.
- The span must end at or before the onset; queries before the onset are untouched.
- When HF passes no mask (the SDPA path, or a single new token), a causal mask is built
  first, so the block is never silently skipped.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import torch

from intention.tasks.episode import Span


class BlockError(ValueError):
    """An invalid block, or one that would start inside the shared prefix."""


@dataclass(frozen=True)
class Block:
    start: int  # first key position of the span
    end: int  # one past the last key position
    onset: int  # first query position that cannot see the span
    layers: frozenset[int]

    def __post_init__(self) -> None:
        if not 0 <= self.start < self.end <= self.onset:
            raise BlockError(
                f"need 0 <= start < end <= onset, got start={self.start} end={self.end} "
                f"onset={self.onset}"
            )
        if not self.layers or min(self.layers) < 0:
            raise BlockError("layers must be a non-empty set of layer indices")

    @classmethod
    def of(cls, span: Span, onset: int, layers: Iterable[int]) -> Block:
        return cls(span.start, span.end, onset, frozenset(layers))


def all_layers(n_layers: int) -> frozenset[int]:
    return frozenset(range(n_layers))


def layers_from(first: int, n_layers: int) -> frozenset[int]:
    """Layers ``first .. n_layers - 1`` ("block from layer L onwards")."""
    if not 0 <= first < n_layers:
        raise BlockError(f"first layer {first} outside 0..{n_layers - 1}")
    return frozenset(range(first, n_layers))


def check_onsets_after_prefix(blocks: Sequence[Block], split: int) -> None:
    """The shared prefix is computed without interventions, so no block may start inside it."""
    early = [b for b in blocks if b.onset < split]
    if early:
        raise BlockError(
            f"block onset(s) {[b.onset for b in early]} fall inside the prefix [0, {split})"
        )


def blocked_cells(blocks: Sequence[Block], q_pos: torch.Tensor, kv_len: int) -> torch.Tensor:
    """Boolean [q, kv]: True where a query may not attend to a key."""
    k_pos = torch.arange(kv_len, device=q_pos.device)
    cells = torch.zeros(q_pos.shape[0], kv_len, dtype=torch.bool, device=q_pos.device)
    for b in blocks:
        cells |= (
            (q_pos[:, None] >= b.onset) & (k_pos[None, :] >= b.start) & (k_pos[None, :] < b.end)
        )
    return cells


def apply_blocks(
    mask: torch.Tensor | None,
    blocks: Sequence[Block],
    q_pos: torch.Tensor,
    kv_len: int,
    dtype: torch.dtype,
) -> torch.Tensor:
    """A new attention mask with the blocks applied (the input mask is never modified)."""
    cells = blocked_cells(blocks, q_pos, kv_len)
    if mask is None:
        k_pos = torch.arange(kv_len, device=q_pos.device)
        causal = k_pos[None, :] > q_pos[:, None]
        mask = torch.zeros(1, 1, q_pos.shape[0], kv_len, dtype=dtype, device=q_pos.device)
        mask = mask.masked_fill(causal, torch.finfo(dtype).min)
    if mask.shape[-1] != kv_len or mask.shape[-2] != q_pos.shape[0]:
        raise BlockError(
            f"mask shape {tuple(mask.shape)} does not match [{q_pos.shape[0]}, {kv_len}]"
        )
    if mask.dtype == torch.bool:  # True means "may attend"
        return mask & ~cells
    return mask.masked_fill(cells, torch.finfo(mask.dtype).min)
