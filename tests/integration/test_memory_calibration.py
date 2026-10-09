"""Re-check the memory estimate against measured usage on a real model (GPU only; slow).

Run on the Mac with:  uv run pytest -m "gpu and slow" tests/integration/test_memory_calibration.py
"""

from __future__ import annotations

import gc
from pathlib import Path

import pytest
import torch

from intention.models import load_model, load_model_specs
from intention.models.hardware import resolve_device

pytestmark = [pytest.mark.gpu, pytest.mark.slow, pytest.mark.network]


def _gpu_or_skip() -> str:
    kind = resolve_device("auto")
    if kind == "cpu":
        pytest.skip("needs MPS or CUDA")
    return kind


def _used_bytes(kind: str) -> int:
    if kind == "mps":
        torch.mps.synchronize()
        return int(torch.mps.driver_allocated_memory())
    torch.cuda.synchronize()
    return int(torch.cuda.max_memory_reserved())


@pytest.mark.parametrize("seq_len", [128, 512, 1024])
def test_estimate_covers_measured_peak(configs_dir: Path, seq_len: int) -> None:
    kind = _gpu_or_skip()
    gc.collect()
    if kind == "mps":
        torch.mps.empty_cache()
    else:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
    before = _used_bytes(kind) if kind == "mps" else 0
    spec = load_model_specs(configs_dir).get("olmo2-1b-instruct")
    loaded = load_model(spec, device=kind, seq_len=seq_len, echo=lambda _: None)
    ids = torch.randint(0, loaded.model.config.vocab_size, (1, seq_len), device=kind)
    with torch.inference_mode():
        loaded.model(input_ids=ids, use_cache=True)
    measured = _used_bytes(kind) - before
    assert measured <= loaded.estimate.total, (
        f"measured {measured / 2**30:.2f} GiB > estimate {loaded.estimate.total / 2**30:.2f} GiB"
    )
