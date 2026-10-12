"""Attach interventions to a Hugging Face decoder model (raw HF hooks; ADR-0007).

``InterventionHooks`` is a context manager. While it is active:
- every attention module has a forward pre-hook that applies the active blocks to that
  layer's mask;
- every decoder layer that carries a push has a forward hook that adds alpha_t * v to its
  output (the residual stream after that layer, D-07) at the scheduled absolute positions.

Optional captures record the eager attention weights (``capture_attention``), and each
layer's output and, at pushed layers, the output before the add (``capture_residual``),
optionally only at ``capture_layers`` (to save memory on large models).
Leaving the context removes every hook.

ADR-0007 rule 1: only eager attention is accepted. Fused kernels (SDPA, flash) either
receive no mask or may handle custom masks differently, so attaching to them raises.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from types import TracebackType
from typing import Any

import torch
from torch.utils.hooks import RemovableHandle

from intention.interventions.block import Block, BlockError, apply_blocks
from intention.interventions.push import Push, PushError


class FusedAttentionError(RuntimeError):
    """The model does not use eager attention, so masks cannot be guaranteed."""


class NestedHooksError(RuntimeError):
    """Two InterventionHooks contexts on one model would apply interventions twice."""


_ACTIVE = "_intention_hooks_active"


def hooks_active(model: Any) -> bool:
    """True while an InterventionHooks context is active on ``model``."""
    return bool(getattr(model, _ACTIVE, False))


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
        pushes: Sequence[Push] = (),
        *,
        capture_attention: bool = False,
        capture_residual: bool = False,
        capture_layers: Collection[int] | None = None,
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
        hidden_size = int(model.config.hidden_size)
        for p in pushes:
            if p.layer >= n:
                raise PushError(f"push layer {p.layer} exceeds the model's {n} layers")
            if p.direction.dim != hidden_size:
                raise PushError(f"direction dim {p.direction.dim} != hidden size {hidden_size}")
        self.blocks = tuple(blocks)
        self.pushes = tuple(pushes)
        self.capture_attention = capture_attention
        self.capture_residual = capture_residual
        if capture_layers is not None and (not capture_layers or max(capture_layers) >= n):
            raise ValueError(f"capture_layers must be non-empty layer indices below {n}")
        self.capture_layers = frozenset(range(n) if capture_layers is None else capture_layers)
        self.attention: dict[int, torch.Tensor] = {}
        self.residual: dict[int, torch.Tensor] = {}  # layer output (after any push)
        self.residual_before_push: dict[int, torch.Tensor] = {}  # pushed layers only
        self._handles: list[RemovableHandle] = []

    # -- context manager ----------------------------------------------------------------------
    def __enter__(self) -> InterventionHooks:
        if hooks_active(self.model):
            raise NestedHooksError("an InterventionHooks context is already active on this model")
        setattr(self.model, _ACTIVE, True)
        for i, layer in enumerate(self.layers):
            self._handles.append(
                layer.self_attn.register_forward_pre_hook(self._make_pre_hook(i), with_kwargs=True)
            )
            if self.capture_attention:
                self._handles.append(layer.self_attn.register_forward_hook(self._make_capture(i)))
            capture = self.capture_residual and i in self.capture_layers
            if capture or any(p.layer == i for p in self.pushes):
                self._handles.append(
                    layer.register_forward_hook(self._make_layer_hook(i), with_kwargs=True)
                )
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
        setattr(self.model, _ACTIVE, False)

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

    def _make_layer_hook(self, layer_idx: int) -> Any:
        active = [p for p in self.pushes if p.layer == layer_idx]
        capture = self.capture_residual and layer_idx in self.capture_layers

        def layer_hook(
            module: torch.nn.Module, args: tuple[Any, ...], kwargs: dict[str, Any], output: Any
        ) -> Any:
            hidden = output if isinstance(output, torch.Tensor) else output[0]
            if active:
                if capture:
                    self.residual_before_push[layer_idx] = hidden.detach().clone()
                positions = _query_positions(kwargs, layer_idx, int(hidden.shape[-2]), after=True)
                for p in active:
                    alpha = p.alpha_at(positions).to(hidden.device, hidden.dtype)
                    v = p.direction.vector.to(hidden.device, hidden.dtype)
                    hidden = hidden + alpha[None, :, None] * v[None, None, :]
            if capture:
                self.residual[layer_idx] = hidden.detach().clone()
            if not active:
                return None
            return hidden if isinstance(output, torch.Tensor) else (hidden, *output[1:])

        return layer_hook

    def _make_capture(self, layer_idx: int) -> Any:
        def capture(module: torch.nn.Module, args: tuple[Any, ...], output: Any) -> None:
            if isinstance(output, tuple) and len(output) > 1 and output[1] is not None:
                self.attention[layer_idx] = output[1].detach().clone()

        return capture


def _query_positions(
    kwargs: dict[str, Any], layer_idx: int, q_len: int, after: bool
) -> torch.Tensor:
    """Absolute positions of the current tokens, from position_ids (cross-checked with the cache).

    ``after=True`` is for hooks that run after the layer has written this chunk to the cache.
    """
    cache = kwargs.get("past_key_values")
    cached = (
        int(cache.layers[layer_idx].get_seq_length())
        if cache is not None and len(cache.layers) > layer_idx
        else 0
    )
    past = cached - q_len if after and cache is not None and cached >= q_len else cached
    position_ids = kwargs.get("position_ids")
    if position_ids is None:
        return torch.arange(past, past + q_len)
    if position_ids.shape[0] != 1 and not bool((position_ids == position_ids[:1]).all()):
        raise PushError("interventions assume every batch row has the same positions")
    positions: torch.Tensor = position_ids[0].to("cpu", torch.long)
    if cache is not None and int(positions[0]) != past:
        raise PushError(f"layer {layer_idx}: position {int(positions[0])} != cache offset {past}")
    return positions
