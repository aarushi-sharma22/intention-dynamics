"""Sampling with common random numbers (brief §6.1; design §10).

A token is drawn by the Gumbel-max rule, ``argmax(logits / T + g)``, which samples exactly
from ``softmax(logits / T)``. The noise ``g`` comes from a CPU generator seeded by
``stable_hash(key)``. The key names the draw, for example (variant, seed, turn, part, step),
and never the condition. So every condition of a variant sees the same noise at the same
draw, and text differs between conditions only where their logits differ.

Logits are moved to the CPU in float64 first (``to_cpu_float64``), so the draw depends on the
device only through the logits themselves.
"""

from __future__ import annotations

from collections.abc import Callable

import torch

from intention.utils.hashing import stable_hash
from intention.utils.tensors import to_cpu_float64

DrawKey = tuple[str | int, ...]
#: Picks the next token from the last position's logits; the key names the draw.
Sampler = Callable[[torch.Tensor, DrawKey], int]


def gumbel_noise(key: DrawKey, size: int) -> torch.Tensor:
    """Standard Gumbel noise of length ``size``, a pure function of ``key`` (CPU, float64)."""
    gen = torch.Generator(device="cpu").manual_seed(int(stable_hash(list(key)), 16))
    u = torch.rand(size, generator=gen, dtype=torch.float64)
    u = u.clamp_min(torch.finfo(torch.float64).tiny)  # log(0) would give -inf noise
    noise: torch.Tensor = -torch.log(-torch.log(u))
    return noise


def sample_token(logits: torch.Tensor, key: DrawKey, temperature: float) -> int:
    """Draw one token id from 1-D ``logits``; ``temperature == 0`` is greedy."""
    if logits.dim() != 1:
        raise ValueError(f"expected 1-D logits, got shape {tuple(logits.shape)}")
    if temperature < 0:
        raise ValueError(f"temperature must be >= 0, got {temperature}")
    x = to_cpu_float64(logits)
    if temperature == 0:
        return int(torch.argmax(x))
    return int(torch.argmax(x / temperature + gumbel_noise(key, x.shape[0])))


def crn_sampler(temperature: float) -> Sampler:
    """The default sampler: Gumbel-max with noise keyed by the draw."""

    def sample(logits: torch.Tensor, key: DrawKey) -> int:
        return sample_token(logits, key, temperature)

    return sample
