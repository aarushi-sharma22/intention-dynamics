"""Tensor helpers shared across packages."""

from __future__ import annotations

import torch


def to_cpu_float64(t: torch.Tensor) -> torch.Tensor:
    """Detach, move to the CPU, *then* cast to float64: always in two steps.

    Measured 2026-10-09 (torch 2.14.1): on MPS, a single ``t.to("cpu", torch.float64)``
    returns zeros or NaN for float32, bf16 and fp16 tensors. Moving first and then casting
    is correct. Every other device/dtype combination between MPS and the CPU was checked
    and is correct. ``tests/unit/test_utils_tensors.py`` forbids the single-call form in
    ``src/``.
    """
    return t.detach().cpu().to(torch.float64)
