"""Common random numbers: Gumbel-max sampling with noise keyed by the draw (design §10)."""

from __future__ import annotations

import math

import pytest
import torch

from intention.behaviour import crn_sampler, gumbel_noise, sample_token


def test_noise_is_a_pure_function_of_the_key() -> None:
    a = gumbel_noise(("delay", "v1", 0, 2, "plan", 5), 1000)
    assert torch.equal(a, gumbel_noise(("delay", "v1", 0, 2, "plan", 5), 1000))
    assert not torch.equal(a, gumbel_noise(("delay", "v1", 0, 2, "plan", 6), 1000))
    assert not torch.equal(a, gumbel_noise(("delay", "v1", 1, 2, "plan", 5), 1000))
    assert a.dtype == torch.float64 and bool(torch.isfinite(a).all())


def test_gumbel_max_samples_the_softmax() -> None:
    logits = torch.tensor([0.0, math.log(3.0), -1e9])  # P = 0.25, 0.75, 0
    n = 4000
    ones = sum(sample_token(logits, ("t", i), 1.0) for i in range(n))
    assert abs(ones / n - 0.75) < 0.03  # 4.4 standard errors
    hot = sum(sample_token(logits, ("t", i), 0.25) for i in range(n)) / n
    assert hot > 0.95  # T = 0.25 sharpens 3:1 odds to 81:1


def test_greedy_and_input_checks() -> None:
    logits = torch.tensor([0.1, 2.0, 1.0])
    assert sample_token(logits, ("any",), 0.0) == 1
    assert crn_sampler(0.0)(logits, ("other",)) == 1
    with pytest.raises(ValueError, match="1-D"):
        sample_token(logits[None, :], ("k",), 1.0)
    with pytest.raises(ValueError, match="temperature"):
        sample_token(logits, ("k",), -0.5)


def test_draw_ignores_the_logits_dtype_and_device_path() -> None:
    logits = torch.randn(50, generator=torch.Generator().manual_seed(0))
    key = ("delay", "v", 3, 0, "reply", 1)
    assert sample_token(logits, key, 1.0) == sample_token(logits.to(torch.float64), key, 1.0)
