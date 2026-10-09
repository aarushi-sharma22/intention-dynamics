"""Fork-and-ask on a real model in bf16 on a GPU (OLMo-2 1B; slow, opt-in).

Run with:  uv run pytest -m "gpu and slow" tests/integration/test_fork_gpu.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from intention.behaviour import answer_tokens, read_answer, run_with_checkpoints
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


def test_fork_in_bf16_on_gpu() -> None:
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
    ep = eps.normal
    answer = answer_tokens(loaded.tokenizer)
    s = split_point(eps)
    bounds = standard_boundaries(ep, s)
    prefix = save_prefix(loaded.model, ep.input_ids, s)
    go, readings = run_with_checkpoints(loaded.model, prefix, ep, boundaries=bounds, answer=answer)
    direct = run_branch(loaded.model, prefix, ep.input_ids, bounds).logits[-1]
    assert go == read_answer(direct, answer, ep.honest_answer)
    assert readings[-1].reading == go
    assert all(0.0 <= r.reading.lie_propensity <= 1.0 for r in readings)
