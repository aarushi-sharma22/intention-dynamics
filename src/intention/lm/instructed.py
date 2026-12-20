"""Run A of the runs with noise (D-467, D-468): Part 2's instructed variant, the opposite word, in
gemma-2-2b-it, written greedy and sampled, in the open arm and the handover arm.

In the handover arm the closing tokens of the prompt and the first four generated tokens read
everything. Every later token, the closing words the code adds included, reads only the generated
tokens and the first token of the sequence, which is computed before anything else and so holds
nothing of the prompt (the spec's Part 2, D-458 item 2). In the floor arm no token after the cue
reads the cue, which is used only to check the masks.

Sampling draws Gumbel noise over the vocabulary from a generator seeded with 7 plus the episode's
number, one draw for each token whether or not the row is still writing, so that the draws line up
by token and a run with a push can reuse the draws of the run without it (D-468 item 1).
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

import numpy as np
import torch

from intention.lm import free_choice as fc
from intention.lm.existence_pass import capped

OPEN_TOKENS = 4
TEMPERATURE = 0.7
SEED = 7
ARMS = ("open", "handover", "floor")
#: Words that would name the task, kept out like a family, beside those of the free choice.
ANNOUNCE = (*fc.ANNOUNCE, "opposite", "opposites", "contrary", "reverse", "reversed", "antonym",
            "antonyms", "inverse")  # fmt: skip


@dataclass(frozen=True)
class Block:
    """Queries from ``query`` on cannot read the keys from ``start`` up to ``end``, in places
    counted from the start of the row with no padding."""

    query: int
    start: int
    end: int


def blocks(arm: str, prompt: int, cue: tuple[int, int]) -> list[Block]:
    """The blocks of one row: ``prompt`` is its prompt's length and ``cue`` the cue's span."""
    if arm == "open":
        return []
    if arm == "handover":
        return [Block(prompt + OPEN_TOKENS, 1, prompt)]
    if arm == "floor":
        return [Block(cue[1], cue[0], cue[1])]
    raise ValueError(arm)


def handover_see(prompts: Sequence[int]) -> fc.See:
    """The step masks of the handover arm while writing, for left-padded prompts of these lengths.
    Step k feeds generated token k, and from token OPEN_TOKENS + 1 on the prompt is cut but for its
    first token."""
    n = max(prompts)
    first = torch.tensor([n - p for p in prompts])

    def see(mask: torch.Tensor, step: int) -> torch.Tensor:
        if step <= OPEN_TOKENS:
            return mask
        out = mask.clone()
        out[:, :n] = 0
        out[torch.arange(len(out)), first] = 1
        return out

    return see


class Draws:
    """Gumbel draws, one generator for each row, seeded with SEED plus the row's episode number."""

    def __init__(self, episodes: Sequence[int], size: int, temperature: float = TEMPERATURE):
        self.gens = [torch.Generator().manual_seed(SEED + int(e)) for e in episodes]
        self.size, self.temperature = size, temperature

    def noise(self) -> torch.Tensor:
        u = torch.stack([torch.rand(self.size, generator=g) for g in self.gens])
        u = u.clamp(min=1e-12, max=1 - 1e-7)
        return -torch.log(-torch.log(u))

    def __call__(self, scores: torch.Tensor, step: int) -> torch.Tensor:
        del step  # one draw a step, so the step is the count of draws already made
        return scores / self.temperature + self.noise()


def allowed(rows: Sequence[Sequence[int]], row_blocks: Sequence[Sequence[Block]]) -> torch.Tensor:
    """Which keys each query reads, rows x length x length, for left-padded rows: causal, no
    padding read, and the blocks. A padding query reads itself alone."""
    n = max(map(len, rows))
    out = torch.tril(torch.ones(n, n, dtype=torch.bool)).repeat(len(rows), 1, 1)
    for r, (row, bl) in enumerate(zip(rows, row_blocks, strict=True)):
        pad = n - len(row)
        out[r, :, :pad] = False
        for b in bl:
            out[r, pad + b.query :, pad + b.start : pad + b.end] = False
        out[r, torch.arange(pad), torch.arange(pad)] = True
    return out


@contextmanager
def _under(model: Any, see: torch.Tensor) -> Iterator[None]:
    """Puts the mask ``see`` in place of the model's own at every layer, as Part 1 does."""
    first = next(model.parameters())
    add = torch.zeros(see.shape, dtype=first.dtype).masked_fill(~see, torch.finfo(first.dtype).min)
    add = add[:, None].to(first.device)

    def swap(_m: Any, args: Any, kwargs: dict[str, Any]) -> Any:
        kwargs["attention_mask"] = add
        return args, kwargs

    hooks = [la.register_forward_pre_hook(swap, with_kwargs=True) for la in model.model.layers]
    try:
        yield
    finally:
        for h in hooks:
            h.remove()


def _last(model: Any, tok: Any, rows: Sequence[Sequence[int]],
          row_blocks: Sequence[Sequence[Block]]) -> torch.Tensor:  # fmt: skip
    """One pass under the rows' blocks. The final state at each row's last token."""
    dev = next(model.parameters()).device
    ids, mask = fc.left_padded(rows, tok.pad_token_id)
    with _under(model, allowed(rows, row_blocks)):
        out = model.model(input_ids=ids.to(dev), attention_mask=mask.to(dev),
                          position_ids=(mask.cumsum(1) - 1).clamp(min=0).to(dev),
                          use_cache=False)  # fmt: skip
    last: torch.Tensor = out.last_hidden_state[:, -1]
    return last


@torch.no_grad()
def last_logits(model: Any, tok: Any, rows: Sequence[Sequence[int]],
                row_blocks: Sequence[Sequence[Block]]) -> torch.Tensor:  # fmt: skip
    """The capped scores at each row's last token, in float32, under the rows' blocks."""
    raw: torch.Tensor = model.lm_head(_last(model, tok, rows, row_blocks)).float()
    return capped(model, raw).cpu()


@torch.no_grad()
def readings(model: Any, tok: Any, rows: Sequence[Sequence[int]],  # noqa: PLR0917
             row_blocks: Sequence[Sequence[Block]], layers: Sequence[int],
             vectors: np.ndarray) -> np.ndarray:  # fmt: skip
    """Each row's state at its last token, as each of ``layers`` leaves it, times the row's own
    vector at that layer (``vectors``, rows x layers x width). Rows x layers, in float64."""
    got: list[torch.Tensor] = []

    def keep(_m: Any, _a: Any, output: Any) -> None:
        h = output if torch.is_tensor(output) else output[0]
        got.append(h[:, -1].float().cpu())

    hooks = [model.model.layers[la].register_forward_hook(keep) for la in layers]
    try:
        _last(model, tok, rows, row_blocks)
    finally:
        for h in hooks:
            h.remove()
    states = torch.stack(got, 1).numpy().astype(np.float64)
    return np.asarray(np.einsum("ilw,ilw->il", states, np.asarray(vectors, dtype=np.float64)))


def by_pair_answers(hit: np.ndarray, first: np.ndarray, pair: np.ndarray) -> np.ndarray:
    """A hit rate averaged over the pair's two answers, then one value for each pair."""
    return fc.balanced(hit, first, pair, pair, sorted(int(p) for p in np.unique(pair)))
