"""ADR-0007 rule 2 on a real model in bf16 on a GPU: identical chunking is bit-identical.

Run with:  uv run pytest -m "gpu and slow" tests/integration/test_branching_gpu.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch
import yaml

from intention.interventions.branching import (
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.models import load_model, load_model_specs
from intention.models.hardware import resolve_device
from intention.tasks import NeutralPool, VariantSpec, build_variant

pytestmark = [pytest.mark.gpu, pytest.mark.slow, pytest.mark.network]
ROOT = Path(__file__).resolve().parents[2]


def test_identical_chunking_is_bit_identical_in_bf16_on_gpu() -> None:
    kind = resolve_device("auto")
    if kind == "cpu":
        pytest.skip("needs MPS or CUDA")
    spec = load_model_specs(ROOT / "configs").get("olmo2-1b-instruct")
    loaded = load_model(spec, device=kind, seq_len=512, echo=lambda _: None)
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    variant = VariantSpec.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"][0]
    )
    eps = build_variant(variant, loaded.tokenizer, spec, pool)
    s = split_point(eps)
    bounds = standard_boundaries(eps.normal, s)
    prefix = save_prefix(loaded.model, eps.normal.input_ids, s)
    runs = [run_branch(loaded.model, prefix, eps.normal.input_ids, bounds).logits for _ in range(3)]
    assert all(torch.equal(runs[0], r) for r in runs[1:])
