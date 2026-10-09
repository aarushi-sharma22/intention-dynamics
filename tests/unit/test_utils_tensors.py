from __future__ import annotations

import re
from pathlib import Path

import torch

from intention.utils.tensors import to_cpu_float64

SRC = Path(__file__).resolve().parents[2] / "src"
# A single device+float64 cast from MPS returns garbage (torch 2.14.1); see utils/tensors.py.
COMBINED_CAST = re.compile(r"\.to\(\s*['\"]cpu['\"]\s*,\s*(dtype\s*=\s*)?torch\.float64")


def test_to_cpu_float64_on_cpu() -> None:
    x = torch.tensor([1.5, -2.25], dtype=torch.bfloat16)
    y = to_cpu_float64(x)
    assert y.dtype == torch.float64
    assert y.device.type == "cpu"
    assert y.tolist() == [1.5, -2.25]


def test_no_single_call_float64_casts_in_src() -> None:
    offenders = [
        f"{path.relative_to(SRC)}:{n}"
        for path in SRC.rglob("*.py")
        for n, line in enumerate(path.read_text().splitlines(), 1)
        # Docstrings quote the bad pattern in ``double backticks``; code never does.
        if COMBINED_CAST.search(line) and "``" not in line
    ]
    assert not offenders, f"use intention.utils.tensors.to_cpu_float64 instead: {offenders}"
