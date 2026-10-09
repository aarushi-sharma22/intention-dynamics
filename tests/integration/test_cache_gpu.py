"""Cache surgery on a real model in bf16 on a GPU (OLMo-2 1B; slow, opt-in).

Run with:  uv run pytest -m "gpu and slow" tests/integration/test_cache_gpu.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch
import yaml

from intention.interventions.branching import (
    branch,
    continue_chunks,
    refine_boundaries,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.cache import clean_memory, copy_cache
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import Direction, Push, constant
from intention.models import load_model, load_model_specs
from intention.models.hardware import resolve_device
from intention.tasks import NeutralPool, VariantSpec, build_variant

pytestmark = [pytest.mark.gpu, pytest.mark.slow, pytest.mark.network]
ROOT = Path(__file__).resolve().parents[2]


def test_cache_surgery_in_bf16_on_gpu() -> None:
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
    turn = next(t for t in eps.normal.delay_turns if t.name.endswith("assistant"))
    w0, w1, d = turn.start, turn.end, 3
    s = split_point(eps)
    bounds = refine_boundaries(standard_boundaries(eps.normal, s), w0, w1, w1 + d)
    prefix = save_prefix(model, ids, s)
    push = Push(Direction.random(model.config.hidden_size, 4, seed=1), constant(w0, w1, 30.0))

    def arm(p: Push | None, d_: int | None) -> torch.Tensor:
        c = branch(prefix)
        with InterventionHooks(model, pushes=[p] if p else []):
            continue_chunks(model, c, ids, [b for b in bounds if b <= w1])
        if d_:
            continue_chunks(model, c, ids, [b for b in bounds if b <= w1 + d_])
        if d_ is not None:
            clean_memory(model, c, ids, start=w0, end=w1)
        return continue_chunks(model, c, ids, bounds)[-1]

    # Cleaning an unpushed run is bit-identical with shared chunking.
    c = branch(prefix)
    continue_chunks(model, c, ids, bounds)
    before = copy_cache(c)
    clean_memory(model, c, ids, start=w0, end=w1)
    assert all(torch.equal(a.keys, b.keys) for a, b in zip(c.layers, before.layers, strict=True))
    # d = 0: nothing carries the push forward; d = 3: the later tokens do.
    assert torch.equal(arm(push, 0), arm(None, 0))
    assert float((arm(push, d) - arm(None, d)).abs().max()) > 0
