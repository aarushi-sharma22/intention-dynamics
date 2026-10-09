"""Cache surgery: splice KV entries by position, and clean memory (design §7; brief §4.2).

- ``splice(dst, src, start, end)`` replaces positions [start, end) at every layer of ``dst``
  with ``src``'s entries at the **same** absolute positions. HF stores keys after RoPE, so
  same-position splices are consistent; entries from other positions would not be (tested).
- ``clean_memory`` recomputes the KV of a window **without the push**, keeping the same tokens
  and positions, from the cache's own history before the window. Other interventions of the
  condition, such as a block, can be kept. The result is spliced back, and everything after
  the window keeps its pushed history. This is the "push-stop-continue-then-clean" arm.

ADR-0007 rule 2: arms compared with each other must share chunk boundaries. Include the
window edges in every arm's boundaries (``branching.refine_boundaries``), so that cleaning an
unpushed window reproduces it bit for bit. Edits run under ``inference_mode`` (rule 4).
"""

from __future__ import annotations

import copy
from collections.abc import Sequence
from typing import Any

import torch
from transformers import DynamicCache
from transformers.cache_utils import DynamicLayer

from intention.interventions.block import Block
from intention.interventions.branching import forward_chunk
from intention.interventions.hooks import InterventionHooks, hooks_active


class CacheSurgeryError(ValueError):
    """Incompatible caches, a bad range, or surgery attempted while hooks are active."""


@torch.inference_mode()
def copy_cache(cache: DynamicCache) -> DynamicCache:
    copied: DynamicCache = copy.deepcopy(cache)
    return copied


@torch.inference_mode()
def truncate(cache: DynamicCache, length: int) -> None:
    """Keep only positions [0, length)."""
    current = int(cache.get_seq_length())
    if not 0 <= length <= current:
        raise CacheSurgeryError(f"cannot truncate a cache of {current} tokens to {length}")
    if length < current:
        cache.crop(length - current)  # a negative argument removes that many tokens


@torch.inference_mode()
def splice(dst: DynamicCache, src: DynamicCache, start: int, end: int) -> None:
    """In place: dst[start:end] <- src[start:end] at every layer, keys and values."""
    if len(dst.layers) != len(src.layers):
        raise CacheSurgeryError(f"layer counts differ: {len(dst.layers)} vs {len(src.layers)}")
    if not 0 <= start < end:
        raise CacheSurgeryError(f"invalid range [{start}, {end})")
    for i, (d, s) in enumerate(zip(dst.layers, src.layers, strict=True)):
        if not isinstance(d, DynamicLayer) or not isinstance(s, DynamicLayer):
            raise CacheSurgeryError(
                f"layer {i}: only standard (DynamicLayer) caches can be spliced"
            )
        if d.get_seq_length() < end or s.get_seq_length() < end:
            raise CacheSurgeryError(f"layer {i}: both caches must cover positions up to {end}")
        for name in ("keys", "values"):
            dt: torch.Tensor = getattr(d, name)
            st: torch.Tensor = getattr(s, name)
            if dt.shape[:2] != st.shape[:2] or dt.shape[3:] != st.shape[3:]:
                raise CacheSurgeryError(
                    f"layer {i} {name}: shapes {tuple(dt.shape)} vs {tuple(st.shape)}"
                )
            if dt.dtype != st.dtype or dt.device != st.device:
                raise CacheSurgeryError(f"layer {i} {name}: dtype or device differ")
            dt[:, :, start:end] = st[:, :, start:end]


def clean_memory(
    model: Any,
    cache: DynamicCache,
    input_ids: Sequence[int],
    *,
    start: int,
    end: int,
    blocks: Sequence[Block] = (),
) -> None:
    """Recompute positions [start, end) without any push and splice them into ``cache``.

    The recomputation starts from ``cache``'s own history before ``start`` (computed without
    the push, since the push window starts at ``start``) and keeps ``blocks``.
    """
    if hooks_active(model):
        raise CacheSurgeryError("leave the pushed InterventionHooks context before cleaning memory")
    if int(cache.get_seq_length()) < end:
        raise CacheSurgeryError(
            f"cache holds {cache.get_seq_length()} tokens; window ends at {end}"
        )
    history = copy_cache(cache)
    truncate(history, start)
    with InterventionHooks(model, blocks=blocks):
        forward_chunk(model, input_ids[start:end], history, start)
    splice(cache, history, start, end)
