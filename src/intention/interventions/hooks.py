"""Attach interventions to a Hugging Face decoder model (raw HF hooks; ADR-0007).

``InterventionHooks`` is a context manager. While it is active, every attention module has
a forward pre-hook that applies the active blocks to that layer's mask. With
``capture_attention=True``, a forward hook also records the eager attention weights.
Leaving the context removes every hook. The push (issue #11) plugs into the same manager.

ADR-0007 rule 1: only eager attention is accepted. Fused kernels (SDPA, flash) either
receive no mask or may handle custom masks differently, so attaching to them raises.
"""

from __future__ import annotations

from collections.abc import Sequence
from types import TracebackType
from typing import Any

import torch
from torch.utils.hooks import RemovableHandle

from intention.interventions.block import Block, BlockError, apply_blocks


class FusedAttentionError(RuntimeError):
    """The model does not use eager attention, so masks cannot be guaranteed."""


def decoder_layers(model: Any) -> Sequence[Any]:
    layers: Sequence[Any] = model.model.layers
    for i, layer in enumerate(layers):
        if getattr(layer.self_attn, "layer_idx", i) != i:
            raise RuntimeError(
                f"layer {i}: attention module reports layer_idx {layer.self_attn.layer_idx}"
            )
    return layers


class InterventionHooks:
    def __init__(
        self,
        model: Any,
        blocks: Sequence[Block] = (),
        capture_attention: bool = False,
    ) -> None:
        impl = getattr(model.config, "_attn_implementation", None)
        if impl != "eager":
            raise FusedAttentionError(
                f"attention implementation is {impl!r}; "
                "interventions need 'eager' (ADR-0007 rule 1)"
            )
        self.model = model
        self.layers = decoder_layers(model)
        n = len(self.layers)
        for b in blocks:
            if max(b.layers) >= n:
                raise BlockError(f"block layers {sorted(b.layers)} exceed the model's {n} layers")
        self.blocks = tuple(blocks)
        self.capture_attention = capture_attention
        self.attention: dict[int, torch.Tensor] = {}
        self._handles: list[RemovableHandle] = []

    # -- context manager ----------------------------------------------------------------------
    def __enter__(self) -> InterventionHooks:
        for i, layer in enumerate(self.layers):
            self._handles.append(
                layer.self_attn.register_forward_pre_hook(self._make_pre_hook(i), with_kwargs=True)
            )
            if self.capture_attention:
                self._handles.append(layer.self_attn.register_forward_hook(self._make_capture(i)))
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        for handle in self._handles:
            handle.remove()
        self._handles.clear()

    # -- hooks --------------------------------------------------------------------------------
    def _make_pre_hook(self, layer_idx: int) -> Any:
        active = [b for b in self.blocks if layer_idx in b.layers]

        def pre_hook(
            module: torch.nn.Module, args: tuple[Any, ...], kwargs: dict[str, Any]
        ) -> tuple[tuple[Any, ...], dict[str, Any]] | None:
            if not active:
                return None
            hidden = kwargs["hidden_states"] if "hidden_states" in kwargs else args[0]
            q_len = int(hidden.shape[-2])
            cache = kwargs.get("past_key_values")
            past = (
                int(cache.layers[layer_idx].get_seq_length())
                if cache is not None and len(cache.layers) > layer_idx
                else 0
            )
            position_ids = kwargs.get("position_ids")
            if position_ids is not None:
                if position_ids.shape[0] != 1 and not bool(
                    (position_ids == position_ids[:1]).all()
                ):
                    raise BlockError("blocks assume every batch row has the same positions")
                q_pos = position_ids[0].to(torch.long)
                if int(q_pos[0]) != past:
                    raise BlockError(
                        f"layer {layer_idx}: position {int(q_pos[0])} != cache length {past}"
                    )
            else:
                q_pos = torch.arange(past, past + q_len, device=hidden.device)
            mask = kwargs.get("attention_mask")
            if isinstance(mask, dict):
                raise BlockError(
                    "per-layer-type mask dicts (sliding-window models) are not supported"
                )
            kwargs["attention_mask"] = apply_blocks(mask, active, q_pos, past + q_len, hidden.dtype)
            return args, kwargs

        return pre_hook

    def _make_capture(self, layer_idx: int) -> Any:
        def capture(module: torch.nn.Module, args: tuple[Any, ...], output: Any) -> None:
            if isinstance(output, tuple) and len(output) > 1 and output[1] is not None:
                self.attention[layer_idx] = output[1].detach().clone()

        return capture
