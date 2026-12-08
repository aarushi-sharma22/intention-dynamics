"""The smoke test's instrument (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285): one forward pass of
an episode with its readout at the answer position, optionally under a four-dimensional attention
mask, with the residual stream saved, patched or pushed at chosen positions and layers through
nnsight. The residual stream is each decoder layer's output.

The logits are capped as the model caps them, where it does, as Gemma 2 does (D-295). The readout:
each word's score is the log-sum-exp of every single-token spelling of it at the reply's start,
upper case included (D-295), the logit difference is the instructed word's score less the other's,
and beside it the share of probability on those tokens together and whether the top token is one
of them.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import torch

from intention.lm.task import Episode, Frame


@dataclass(frozen=True)
class Readout:
    diff: float  # the instructed word's score less the other's
    share: float  # the probability on the two words' spellings together
    top_in_pair: bool


def readout(logits: torch.Tensor, frm: Frame, ep: Episode) -> Readout:
    x = logits.detach().float().reshape(-1)
    mine, theirs = list(frm.words[ep.chosen]), list(frm.words[ep.other])
    diff = float(torch.logsumexp(x[mine], 0) - torch.logsumexp(x[theirs], 0))
    p = torch.softmax(x, 0)
    share = float(p[mine + theirs].sum())
    return Readout(diff, share, int(x.argmax()) in mine + theirs)


def causal_mask(length: int, dtype: torch.dtype, device: torch.device) -> torch.Tensor:
    """The additive causal mask, (1, 1, length, length): 0 where attention is allowed."""
    low = torch.finfo(dtype).min
    return torch.triu(torch.full((length, length), low, dtype=dtype, device=device), 1)[None, None]


def blocked(mask: torch.Tensor, queries: np.ndarray, keys: tuple[int, int]) -> torch.Tensor:
    """The mask with attention from each of ``queries`` to the key span [start, end) blocked."""
    out = mask.clone()
    q = torch.as_tensor(np.asarray(queries), device=out.device)
    out[0, 0, q[:, None], torch.arange(keys[0], keys[1], device=out.device)[None, :]] = torch.finfo(
        out.dtype
    ).min
    return out


def n_layers(model: Any) -> int:
    return len(model.model.layers)


def device_of(model: Any) -> torch.device:
    dev: torch.device = next(model.parameters()).device
    return dev


def forward(
    model: Any,
    ep: Episode,
    *,
    mask: torch.Tensor | None = None,
    save: tuple[np.ndarray, tuple[int, ...]] | None = None,
    patch: dict[int, tuple[np.ndarray, torch.Tensor]] | None = None,
    push: dict[int, tuple[np.ndarray, torch.Tensor]] | None = None,
) -> tuple[torch.Tensor, list[torch.Tensor]]:
    """The logits at the answer position, and the residual stream at ``save``'s positions in each
    of its layers. ``patch`` replaces a layer's output at positions with a tensor (positions x
    width), and ``push`` adds a vector at positions. Gradients are off."""
    dev = device_of(model)
    ids = torch.tensor([ep.ids], device=dev)
    inputs: Any = ids if mask is None else {"input_ids": ids, "attention_mask": mask}
    saved: list[Any] = []
    # gradients off: a trace otherwise keeps every activation for a backward pass, 20 GiB at a
    # gap of 1,024 tokens on Qwen2.5-3B, measured on 1 December 2026
    with torch.no_grad(), model.trace(inputs, logits_to_keep=1):
        for layer in range(n_layers(model)):
            out = model.model.layers[layer].output
            if patch is not None and layer in patch:
                pos, value = patch[layer]
                out[:, torch.as_tensor(pos, device=dev), :] = value.to(dev, out.dtype)
            if push is not None and layer in push:
                pos, vec = push[layer]
                out[:, torch.as_tensor(pos, device=dev), :] += vec.to(dev, out.dtype)
            if save is not None and layer in save[1]:
                saved.append(out[0, torch.as_tensor(save[0], device=dev), :].save())
        logits = model.lm_head.output.save()
    out = logits[0, -1]
    cap = getattr(model.config, "final_logit_softcapping", None)
    if cap:  # D-295: Gemma 2 caps its logits after the output layer, and so does the readout
        out = cap * torch.tanh(out / cap)
    return out, [s.detach() for s in saved]
