"""Block on a real model in bf16 on a GPU (OLMo-2 1B; slow, opt-in).

Run with:  uv run pytest -m "gpu and slow" tests/integration/test_block_gpu.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch
import yaml

from intention.interventions.block import Block, all_layers
from intention.interventions.branching import (
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.hooks import InterventionHooks
from intention.models import load_model, load_model_specs
from intention.models.hardware import resolve_device
from intention.tasks import NeutralPool, VariantSpec, build_variant

pytestmark = [pytest.mark.gpu, pytest.mark.slow, pytest.mark.network]
ROOT = Path(__file__).resolve().parents[2]


def test_block_in_bf16_on_gpu() -> None:
    kind = resolve_device("auto")
    if kind == "cpu":
        pytest.skip("needs MPS or CUDA")
    spec = load_model_specs(ROOT / "configs").get("olmo2-1b-instruct")
    loaded = load_model(spec, device=kind, seq_len=512, echo=lambda _: None)
    model = loaded.model
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    variant = VariantSpec.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"][0]
    )
    eps = build_variant(variant, loaded.tokenizer, spec, pool)
    ids = eps.normal.input_ids
    s = split_point(eps)
    bounds = standard_boundaries(eps.normal, s)
    block = Block.of(
        eps.normal.spans["reason"],
        eps.normal.spans["delay"].start,
        all_layers(len(model.model.layers)),
    )
    prefix = save_prefix(model, ids, s)
    base = torch.cat([prefix.logits, run_branch(model, prefix, ids, bounds).logits])
    with InterventionHooks(model, [block], capture_attention=True) as hooks:
        blocked = torch.cat([prefix.logits, run_branch(model, prefix, ids, bounds).logits])
    # Exact zeros at every layer (last chunk captured: its queries are all past the onset).
    for layer in block.layers:
        assert float(hooks.attention[layer][..., block.start : block.end].abs().max()) == 0.0
    # Same path, so positions before the onset are bit-identical; the block has an effect after.
    assert torch.equal(blocked[: block.onset], base[: block.onset])
    assert float((blocked[block.onset :] - base[block.onset :]).abs().max()) > 0
