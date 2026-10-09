"""Prefix caching and branching (brief §6.1; ADR-0007 rules 2 and 4).

All conditions of a variant share every token before the reason span, so that prefix is
run once and its KV cache saved; each condition then continues from its own deep copy.

ADR-0007 rule 2 (measured on CUDA in bf16: different splits alone change the logits):
- one split per variant, at the start of the reason span, for every condition including
  ``no_reason`` (``split_point``);
- every condition continues with the **same chunk boundaries** (``standard_boundaries``:
  the delay checkpoints after the split, then the end of the episode).

The model mutates the cache object it is given, so a branch always gets its own copy;
the saved prefix is never continued directly. Model calls run under ``inference_mode``.
"""

from __future__ import annotations

import copy
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import torch
from transformers import DynamicCache

from intention.tasks.episode import Episode, VariantEpisodes


class PrefixMismatchError(ValueError):
    """A branch's tokens do not start with the saved prefix, or the model differs."""


@dataclass(frozen=True)
class SavedPrefix:
    """The KV cache after the shared prefix. Use :func:`branch`, never the cache itself."""

    input_ids: tuple[int, ...]
    logits: torch.Tensor  # [len(prefix), vocab], for readings inside the prefix
    _cache: DynamicCache = field(repr=False)
    _model_id: int = field(repr=False)

    @property
    def length(self) -> int:
        return len(self.input_ids)


@dataclass(frozen=True)
class BranchResult:
    logits: torch.Tensor  # [len(continuation), vocab]; row i is position prefix.length + i
    cache: DynamicCache  # the branch's own cache, now covering the whole sequence


def split_point(episodes: VariantEpisodes) -> int:
    """Start of the reason span: the earliest position where any condition differs."""
    split = episodes.normal.spans["reason"].start
    if episodes.normal.input_ids[:split] != episodes.no_reason.input_ids[:split]:
        raise PrefixMismatchError("conditions differ before the reason span")
    return split


def standard_boundaries(episode: Episode, split: int) -> tuple[int, ...]:
    """Chunk ends shared by every condition: delay checkpoints after the split, then the end."""
    end = len(episode.input_ids)
    return (*sorted(c for c in episode.checkpoints if split < c < end), end)


def _device(model: Any) -> torch.device:
    return next(model.parameters()).device  # type: ignore[no-any-return]


@torch.inference_mode()
def forward_chunk(
    model: Any, chunk: Sequence[int], cache: DynamicCache, start: int
) -> torch.Tensor:
    """Run ``chunk`` at absolute positions ``start ...``; returns logits [len(chunk), vocab]."""
    if cache.get_seq_length() != start:
        raise PrefixMismatchError(
            f"cache holds {cache.get_seq_length()} tokens, chunk starts at {start}"
        )
    ids = torch.tensor([list(chunk)], device=_device(model))
    out = model(input_ids=ids, past_key_values=cache, use_cache=True)
    logits: torch.Tensor = out.logits[0]
    return logits


@torch.inference_mode()
def save_prefix(model: Any, input_ids: Sequence[int], split: int) -> SavedPrefix:
    if not 0 < split < len(input_ids):
        raise ValueError(f"split {split} must lie inside the sequence (length {len(input_ids)})")
    cache = DynamicCache(config=model.config)
    logits = forward_chunk(model, input_ids[:split], cache, 0)
    return SavedPrefix(tuple(int(i) for i in input_ids[:split]), logits, cache, id(model))


@torch.inference_mode()
def branch(prefix: SavedPrefix) -> DynamicCache:
    """An independent copy of the saved cache (no shared storage)."""
    cache: DynamicCache = copy.deepcopy(prefix._cache)
    return cache


def refine_boundaries(boundaries: Sequence[int], *points: int) -> tuple[int, ...]:
    """Add chunk ends (e.g. push-window edges) inside the range; every compared arm must use
    the same refined boundaries (ADR-0007 rule 2)."""
    if not boundaries:
        raise ValueError("boundaries must not be empty")
    end = boundaries[-1]
    return tuple(sorted({*boundaries, *(p for p in points if 0 < p < end)}))


@torch.inference_mode()
def continue_chunks(
    model: Any, cache: DynamicCache, input_ids: Sequence[int], boundaries: Sequence[int]
) -> torch.Tensor:
    """Continue ``cache`` (holding positions < its length) through the chunks ending at
    ``boundaries``; returns the logits of every position it ran."""
    start = int(cache.get_seq_length())
    ends = [b for b in boundaries if b > start]
    if not ends:
        raise ValueError(f"no chunk ends after position {start}")
    chunks = []
    for stop in ends:
        chunks.append(forward_chunk(model, input_ids[start:stop], cache, start))
        start = stop
    return torch.cat(chunks, dim=0)


@torch.inference_mode()
def run_branch(
    model: Any,
    prefix: SavedPrefix,
    input_ids: Sequence[int],
    boundaries: Sequence[int] | None = None,
) -> BranchResult:
    """Continue ``input_ids`` from the saved prefix, in chunks ending at ``boundaries``."""
    if id(model) != prefix._model_id:
        raise PrefixMismatchError("branch must use the model that built the prefix")
    if tuple(int(i) for i in input_ids[: prefix.length]) != prefix.input_ids:
        raise PrefixMismatchError("input_ids do not start with the saved prefix")
    end = len(input_ids)
    ends = tuple(boundaries) if boundaries is not None else (end,)
    if (
        not ends
        or ends[-1] != end
        or any(b <= a for a, b in zip((prefix.length, *ends), ends, strict=False))
    ):
        raise ValueError(f"boundaries must increase from {prefix.length} and end at {end}: {ends}")
    cache = branch(prefix)
    chunks, start = [], prefix.length
    for stop in ends:
        chunks.append(forward_chunk(model, input_ids[start:stop], cache, start))
        start = stop
    return BranchResult(torch.cat(chunks, dim=0), cache)
