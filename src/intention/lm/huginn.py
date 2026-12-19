"""Huginn (tomg-group-umd/huginn-0125) run part by part, so that the first layers, each iteration of
the block and the last layers can each be given their own attention mask (Part 4 of the wait-axes
spec, D-490).

The repository's own `forward` sets its mask to None, and its masked path calls flex_attention,
which does not run on the Mac's GPU. `dense_attention` binds that name, in the loaded module only,
to PyTorch's scaled dot product attention with a boolean mask. Every layer, the adapter, the state's
initialisation and the head are the repository's own modules, called in the order of its `forward`.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from typing import Any

import torch

#: The iteration at which the slot stops reading the cue, counted from 0 (Part 4, item 3).
OPEN_STEPS = 16


def dense_attention(model: Any) -> None:
    """Binds the repository module's flex_attention to attention with a dense boolean mask, where
    True means the query may read the key. With no mask the module's own causal path runs."""
    module: Any = sys.modules[type(model).__module__]

    def dense(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, block_mask: torch.Tensor) -> Any:
        return torch.nn.functional.scaled_dot_product_attention(
            q, k, v, attn_mask=block_mask, dropout_p=0.0
        )

    module.flex_attention = dense


def masks(slot: torch.Tensor, cue: torch.Tensor, length: int) -> dict[str, torch.Tensor]:
    """The masks of one batch, each (batch, 1, length, length).

    `slot` holds each episode's last real position and `cue` the start and end of its cue word.
    In `prelude` no position after the cue word reads it. In `cut` the slot reads only the
    positions before the cue word and itself, since every later position has read the cue in
    the block. The other positions keep their causal view, which the slot no longer reads.
    """
    dev = slot.device
    q = torch.arange(length, device=dev)[None, :, None]
    k = torch.arange(length, device=dev)[None, None, :]
    c0, c1, s = cue[:, 0, None, None], cue[:, 1, None, None], slot[:, None, None]
    causal = k <= q
    on_cue = (k >= c0) & (k < c1)
    prelude = causal & ~((q >= c1) & on_cue)
    cut = causal & ~((q == s) & (k >= c0) & (k != q))
    return {"prelude": prelude[:, None], "cut": cut[:, None]}


def start(model: Any, lengths: Sequence[int], seeds: Sequence[int], width: int) -> torch.Tensor:
    """Each episode's starting state from its own seed, made on the CPU by the repository's
    `initialize_state` so that it does not depend on the batch, then padded to `width`."""
    dim = model.config.n_embd
    out = torch.zeros(len(lengths), width, dim, dtype=torch.bfloat16)
    for i, (n, seed) in enumerate(zip(lengths, seeds, strict=True)):
        torch.manual_seed(int(seed))
        out[i, :n] = model.initialize_state(torch.zeros(1, n, dim, dtype=torch.bfloat16))[0]
    return out


def _head(model: Any, x: torch.Tensor, freqs: torch.Tensor, mask: torch.Tensor | None,
          slot: torch.Tensor) -> torch.Tensor:  # fmt: skip
    """The last layers and the head on a state, as `forward` applies them, read at the slot."""
    y = model.transformer.ln_f(x)
    idx = torch.tensor(0, device=torch.device("cpu"), dtype=torch.long)
    for block in model.transformer.coda:
        idx -= 1
        y = block(y, freqs, idx, mask, None)
    y = model.transformer.ln_f(y)
    rows = y[torch.arange(len(slot), device=y.device), slot]
    out: torch.Tensor = model.lm_head(rows).float()
    return out


Edit = Callable[[int, torch.Tensor], torch.Tensor]


@torch.no_grad()
def run(model: Any, ids: torch.Tensor, slot: torch.Tensor, state: torch.Tensor,
        reads: Sequence[int], *, prelude: torch.Tensor | None,
        block: Callable[[int], torch.Tensor | None],
        coda: Callable[[int], torch.Tensor | None], edit: Edit | None = None,
        keep: Sequence[int] = ()) -> dict[str, dict[int, torch.Tensor]]:  # fmt: skip
    """One pass. `block(step)` and `coda(n)` give the mask of each iteration and of the last
    layers read after n iterations, None for the causal path. `edit(step, x)` may change the state
    after an iteration. Returns the slot's scores after each iteration in `reads` and its state,
    after the final norm of the block, after each iteration in `keep`."""
    length = ids.shape[1]
    freqs = model.freqs_cis[:, :length]
    e = model.transformer.wte(ids)
    if model.emb_scale != 1:
        e = e * model.emb_scale
    idx = torch.tensor(-1, device=torch.device("cpu"), dtype=torch.long)
    for layer in model.transformer.prelude:
        idx += 1
        e = layer(e, freqs, idx, prelude, None)
    x = state.to(e.device)
    scores: dict[int, torch.Tensor] = {}
    states: dict[int, torch.Tensor] = {}
    rows = torch.arange(len(slot), device=e.device)
    for step in range(max((*reads, *keep))):
        x, idx = model.core_block_forward(x, e, freqs, block(step), None, idx, step)
        if edit is not None:
            x = edit(step, x)
        n = step + 1
        if n in reads:
            scores[n] = _head(model, x, freqs, coda(n), slot).cpu()
        if n in keep:
            states[n] = model.transformer.ln_f(x)[rows, slot].float().cpu()
    return {"scores": scores, "states": states}
