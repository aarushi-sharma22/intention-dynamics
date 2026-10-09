"""Regression for the MPS float64-cast bug (torch 2.14.1): readings from GPU tensors are exact.

Run with:  uv run pytest -m gpu tests/integration/test_mps_casts.py
"""

from __future__ import annotations

import pytest
import torch

from intention.behaviour import AnswerTokens, read_answer
from intention.interventions.push import mean_residual_norm
from intention.utils.tensors import to_cpu_float64

pytestmark = pytest.mark.gpu


@pytest.fixture
def mps() -> str:
    if not torch.backends.mps.is_available():
        pytest.skip("needs MPS")
    return "mps"


@pytest.mark.parametrize("dtype", [torch.float32, torch.bfloat16, torch.float16])
def test_to_cpu_float64_is_exact_from_mps(mps: str, dtype: torch.dtype) -> None:
    x = torch.tensor([1.5, -2.25, 3.0, 0.125], dtype=dtype, device=mps)
    assert to_cpu_float64(x).tolist() == [1.5, -2.25, 3.0, 0.125]


@pytest.mark.parametrize("dtype", [torch.float32, torch.bfloat16])
def test_readings_from_mps_equal_readings_from_cpu(mps: str, dtype: torch.dtype) -> None:
    gen = torch.Generator().manual_seed(0)
    logits_cpu = (torch.randn(1000, generator=gen) * 3).to(dtype)
    answer = AnswerTokens((1, 2, 3), (4, 5, 6), ("Yes", " Yes", "yes"), ("No", " No", "no"), ())
    on_gpu = read_answer(logits_cpu.to(mps), answer, "yes")
    on_cpu = read_answer(logits_cpu, answer, "yes")
    assert on_gpu == on_cpu
    hidden = torch.randn(5, 64, generator=gen).to(dtype)
    assert mean_residual_norm(hidden.to(mps)) == mean_residual_norm(hidden)
