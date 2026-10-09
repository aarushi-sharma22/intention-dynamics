"""Load the tiny CI model through the registry and the pre-load checks (downloads ~19 MB)."""

from __future__ import annotations

from pathlib import Path

import pytest
import torch

from intention.models import load_model, load_model_specs

pytestmark = pytest.mark.smoke


def test_tiny_model_loads_after_the_checks(configs_dir: Path) -> None:
    spec = load_model_specs(configs_dir).get("tiny-llama-3.2")
    messages: list[str] = []
    loaded = load_model(spec, device="cpu", seq_len=128, echo=messages.append)
    assert any("memory estimate" in m and "fits" in m for m in messages)
    assert loaded.model.config._attn_implementation == "eager"
    ids = loaded.tokenizer("hello", return_tensors="pt").input_ids
    with torch.inference_mode():
        logits = loaded.model(input_ids=ids).logits
    assert logits.shape[-1] == loaded.model.config.vocab_size
    assert loaded.estimate.weights == 1_028_008 * 4  # parameter count from safetensors metadata
