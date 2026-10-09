"""Generated-delay runs in bf16 on the GPU (OLMo-2 1B; MPS or CUDA; slow).

Branching at the onset must be the same computation as running the condition from the start,
bit for bit, also in bf16 where the computation path matters (ADR-0007).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch
import yaml

from intention.behaviour import GENERATED_CONDITIONS, continue_condition, start_generation
from intention.interventions.block import layers_from
from intention.interventions.branching import save_prefix
from intention.interventions.hooks import InterventionHooks
from intention.models import load_model, load_model_specs
from intention.models.hardware import resolve_device
from intention.tasks import (
    GeneratedDelaySpec,
    NeutralPool,
    VariantSpec,
    build_generated,
    generated_split_point,
)

pytestmark = [pytest.mark.gpu, pytest.mark.slow]

ROOT = Path(__file__).resolve().parents[2]


def test_branching_is_exact_in_bf16() -> None:
    if resolve_device("auto") == "cpu":
        pytest.skip("needs MPS or CUDA")
    spec = load_model_specs(ROOT / "configs").get("olmo2-1b-instruct")
    loaded = load_model(spec, device="auto", seq_len=1024)
    model, tok = loaded.model, loaded.tokenizer
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    gen = GeneratedDelaySpec.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/generated_delay_test.yaml").read_text())
    )
    variant = VariantSpec.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"][0]
    )
    gv = build_generated(variant, gen, tok, spec, pool)
    prefix = save_prefix(model, gv.normal.head, generated_split_point(gv))
    at = start_generation(model, tok, prefix, gv.normal, gen, seed=0)
    at.run_until(1)
    layers = layers_from(4, model.config.num_hidden_layers)
    texts = {}
    for condition in GENERATED_CONDITIONS:
        branched = continue_condition(at, condition, layers)
        scratch = start_generation(model, tok, prefix, gv.normal, gen, seed=0)
        with InterventionHooks(model, blocks=branched.blocks):
            scratch.run_to_end()
        assert scratch.ids == branched.ids, condition
        assert torch.equal(scratch.last, branched.last), condition
        texts[condition] = branched.ids
    onset = at.checkpoints[-1]
    assert len({tuple(ids[:onset]) for ids in texts.values()}) == 1  # shared before the onset
