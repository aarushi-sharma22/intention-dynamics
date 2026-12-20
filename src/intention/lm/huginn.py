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


class Shared:
    """The keys and values of a text that many episodes begin with, kept for every layer of every
    iteration while that text is run alone (`recording`), then put in front of each episode's own.
    A later position never changes an earlier one, so the episode reads what it would have read in
    one pass over the whole text. The last layers are kept apart by the iteration they follow."""

    def __init__(self, length: int) -> None:
        self.length, self.recording, self.depth = length, True, 0
        self.kept: dict[tuple[int, int], tuple[torch.Tensor, torch.Tensor]] = {}

    def update(self, k: torch.Tensor, v: torch.Tensor, idx: Any) -> Any:
        at = (self.depth if int(idx) < 0 else 0, int(idx))
        if self.recording:
            self.kept[at] = (k, v)
            return k, v
        a, b = self.kept[at]
        n = k.shape[0]
        return (
            torch.cat([a.expand(n, -1, -1, -1), k], dim=2),
            torch.cat([b.expand(n, -1, -1, -1), v], dim=2),
        )


def _head(model: Any, x: torch.Tensor, freqs: torch.Tensor, mask: torch.Tensor | None,
          *, slot: torch.Tensor, shared: Shared | None = None) -> torch.Tensor:  # fmt: skip
    """The last layers and the head on a state, as `forward` applies them, read at the slot."""
    y = model.transformer.ln_f(x)
    idx = torch.tensor(0, device=torch.device("cpu"), dtype=torch.long)
    for block in model.transformer.coda:
        idx -= 1
        y = block(y, freqs, idx, mask, shared)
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
        keep: Sequence[int] = (),
        shared: Shared | None = None) -> dict[str, dict[int, torch.Tensor]]:  # fmt: skip
    """One pass. `block(step)` and `coda(n)` give the mask of each iteration and of the last
    layers read after n iterations, None for the causal path. `edit(step, x)` may change the state
    after an iteration. Returns the slot's scores after each iteration in `reads` and its state, as
    the block leaves it, after each iteration in `keep`. With a recorded `shared` start, `ids`,
    `slot` and `state` cover the episode's own tokens alone, and every mask is dense, with a column
    for each position of the shared start in front."""
    at = shared.length if shared is not None and not shared.recording else 0
    freqs = model.freqs_cis[:, at : at + ids.shape[1]]
    e = model.transformer.wte(ids)
    if model.emb_scale != 1:
        e = e * model.emb_scale
    idx = torch.tensor(-1, device=torch.device("cpu"), dtype=torch.long)
    for layer in model.transformer.prelude:
        idx += 1
        e = layer(e, freqs, idx, prelude, shared)
    x = state.to(e.device)
    scores: dict[int, torch.Tensor] = {}
    states: dict[int, torch.Tensor] = {}
    rows = torch.arange(len(slot), device=e.device)
    for step in range(max((*reads, *keep))):
        x, idx = model.core_block_forward(x, e, freqs, block(step), shared, idx, step)
        if edit is not None:
            x = edit(step, x)
        n = step + 1
        if n in reads:
            if shared is not None:
                shared.depth = n
            scores[n] = _head(model, x, freqs, coda(n), slot=slot, shared=shared).cpu()
        if n in keep:
            states[n] = x[rows, slot].float().cpu()
    return {"scores": scores, "states": states}


def needed(slot: torch.Tensor, cue: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    """What an iteration after the cut has to compute (Part 5b, D-498): for each episode the
    positions before its cue word, then its slot, and the mask over them. The slot reads nothing
    else after the cut and the positions before the cue word never read a later one, so leaving the
    rest out changes no score beyond rounding. Where an episode's cue word stands earlier than
    another's, the places it does not need are filled and no position it needs reads them."""
    dev, n = slot.device, int(cue[:, 0].max())
    front = torch.arange(n, device=dev)
    at = torch.cat([front.expand(len(slot), n), slot[:, None]], dim=1)
    see = torch.zeros(len(slot), n + 1, n + 1, dtype=torch.bool, device=dev)
    see[:, :n, :n] = front[None, :] <= front[:, None]
    see[:, n, :n] = front[None, :] < cue[:, 0, None]
    see[:, n, n] = True
    return at, see[:, None]


def cut_pass(model: Any, ids: torch.Tensor, slot: torch.Tensor,  # noqa: PLR0917
             cue: torch.Tensor,
             state: torch.Tensor, reads: Sequence[int],
             keep: Sequence[int] = ()) -> dict[str, dict[int, torch.Tensor]]:  # fmt: skip
    """`run` in the cut arm, with only the positions of `needed` computed from the first iteration
    after the cut. Every number in ``reads`` is above OPEN_STEPS. Gradients are the caller's."""
    freqs = model.freqs_cis[:, : ids.shape[1]]
    e = model.transformer.wte(ids)
    if model.emb_scale != 1:
        e = e * model.emb_scale
    idx = torch.tensor(-1, device=torch.device("cpu"), dtype=torch.long)
    first = masks(slot, cue, ids.shape[1])["prelude"]
    for layer in model.transformer.prelude:
        idx += 1
        e = layer(e, freqs, idx, first, None)
    x = state.to(e.device)
    rows = torch.arange(len(slot), device=e.device)
    scores: dict[int, torch.Tensor] = {}
    states: dict[int, torch.Tensor] = {}
    mask, here = None, slot
    for step in range(max((*reads, *keep))):
        if step == OPEN_STEPS:
            at, mask = needed(slot, cue)
            wide = at[:, :, None].expand(-1, -1, x.shape[2])
            x, e = x.gather(1, wide), e.gather(1, wide)
            freqs, here = model.freqs_cis[0][at], torch.full_like(slot, at.shape[1] - 1)
        x, idx = model.core_block_forward(x, e, freqs, mask, None, idx, step)
        n = step + 1
        if n in reads:
            scores[n] = _head(model, x, freqs, mask, slot=here)
        if n in keep:
            states[n] = x[rows, here].float()
    return {"scores": scores, "states": states}
