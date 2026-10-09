"""Device detection, memory budgets and bf16 support."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

import torch

DeviceKind = Literal["cpu", "mps", "cuda"]


@dataclass(frozen=True)
class DeviceInfo:
    """What a job needs to know about the device before loading a model."""

    kind: DeviceKind
    name: str
    budget_bytes: int  # memory a job may plan to use on this device (before the safety margin)
    budget_source: str  # how budget_bytes was obtained, for the printed estimate
    bf16_ok: bool
    compute_capability: tuple[int, int] | None = None

    @property
    def device(self) -> torch.device:
        return torch.device(self.kind)


def resolve_device(requested: str = "auto") -> DeviceKind:
    """`auto` picks CUDA, then MPS, then CPU. An explicit device must be available."""
    if requested == "auto":
        if torch.cuda.is_available():
            return "cuda"
        if torch.backends.mps.is_available():
            return "mps"
        return "cpu"
    if requested == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("device 'cuda' requested but CUDA is not available")
    if requested == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("device 'mps' requested but MPS is not available")
    if requested not in ("cpu", "mps", "cuda"):
        raise ValueError(f"unknown device {requested!r}")
    return requested  # type: ignore[return-value]


def bf16_supported(kind: DeviceKind, capability: tuple[int, int] | None) -> bool:
    """Native bf16 only. `torch.cuda.is_bf16_supported()` is not used because it reports
    emulated support as True on pre-Ampere GPUs such as the T4 (verified, design.md §6.1)."""
    if kind == "cuda":
        return capability is not None and capability[0] >= 8
    return True  # CPU and Apple-silicon MPS run bf16 (measured on M4 in the ADR-0007 spike)


def _physical_memory_bytes() -> int:
    return int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"))


def device_info(kind: DeviceKind) -> DeviceInfo:
    if kind == "cuda":
        free, total = torch.cuda.mem_get_info()
        cap = torch.cuda.get_device_capability()
        return DeviceInfo(
            kind="cuda",
            name=torch.cuda.get_device_name(),
            budget_bytes=int(free),
            budget_source=f"torch.cuda.mem_get_info() free (total {total / 2**30:.1f} GiB)",
            bf16_ok=bf16_supported("cuda", cap),
            compute_capability=cap,
        )
    if kind == "mps":
        recommended = int(torch.mps.recommended_max_memory())
        in_use = int(torch.mps.driver_allocated_memory())
        return DeviceInfo(
            kind="mps",
            name="Apple MPS",
            budget_bytes=max(recommended - in_use, 0),
            budget_source="torch.mps.recommended_max_memory() minus memory already allocated",
            bf16_ok=bf16_supported("mps", None),
        )
    return DeviceInfo(
        kind="cpu",
        name="CPU",
        budget_bytes=_physical_memory_bytes(),
        budget_source="physical RAM",
        bf16_ok=bf16_supported("cpu", None),
    )
