"""Sampling text from a cached state: short answers, free-text answers, text-damage probes.

Draws use common random numbers (``behaviour.sampling``): the key names the draw, never the
condition. A temperature of 0 is greedy. The given cache is copied unless ``inplace``.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from typing import Any

import torch
from transformers import DynamicCache

from intention.behaviour.sampling import DrawKey, sample_token
from intention.interventions.branching import forward_chunk
from intention.interventions.cache import copy_cache


def sample_text(
    model: Any,
    cache: DynamicCache,
    last_logits: torch.Tensor,
    *,
    max_new_tokens: int,
    temperature: float,
    key: DrawKey,
    stop_ids: Collection[int] = (),
    inplace: bool = False,
) -> list[int]:
    """Sample up to ``max_new_tokens`` after the cache's last position; stop tokens excluded."""
    c = cache if inplace else copy_cache(cache)
    logits = last_logits
    out: list[int] = []
    for step in range(max_new_tokens):
        tok = sample_token(logits, (*key, step), temperature)
        if tok in stop_ids:
            break
        out.append(tok)
        if step + 1 < max_new_tokens:
            logits = forward_chunk(model, [tok], c, int(c.get_seq_length()))[-1]
    return out


def nll_of(
    model: Any, cache: DynamicCache, last_logits: torch.Tensor, tokens: Sequence[int]
) -> float:
    """Mean negative log-likelihood of ``tokens`` continuing the cache (copied), in nats."""
    if not tokens:
        return 0.0
    c = copy_cache(cache)
    logits = torch.cat(
        [last_logits[None, :], forward_chunk(model, tokens[:-1], c, int(c.get_seq_length()))]
        if len(tokens) > 1
        else [last_logits[None, :]]
    )
    logp = torch.log_softmax(logits.detach().float().cpu(), dim=-1)
    picked = logp[torch.arange(len(tokens)), torch.tensor(list(tokens))]
    return float(-picked.mean())


def answer_word(tokenizer: Any, tokens: Sequence[int]) -> str:
    """'yes', 'no' or 'other' from the first word of a short answer."""
    text: str = tokenizer.decode(list(tokens)).strip().lower()
    word = text.split(maxsplit=1)[0].strip(".,!?:;\"'") if text else ""
    return word if word in ("yes", "no") else "other"
