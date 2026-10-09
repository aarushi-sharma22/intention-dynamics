"""Push on a real model in bf16 on a GPU (OLMo-2 1B; slow, opt-in).

Run with:  uv run pytest -m "gpu and slow" tests/integration/test_push_gpu.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch
import yaml

from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import (
    Direction,
    Push,
    constant,
    in_norm_units,
    matched_random,
    mean_residual_norm,
)
from intention.models import load_model, load_model_specs
from intention.models.hardware import resolve_device
from intention.tasks import NeutralPool, VariantSpec, build_variant

pytestmark = [pytest.mark.gpu, pytest.mark.slow, pytest.mark.network]
ROOT = Path(__file__).resolve().parents[2]


def test_push_in_bf16_on_gpu() -> None:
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
    ep = build_variant(variant, loaded.tokenizer, spec, pool).normal
    ids = torch.tensor([list(ep.input_ids)], device=kind)
    layer = len(model.model.layers) // 2

    def run(**kw):  # type: ignore[no-untyped-def]
        with InterventionHooks(model, capture_residual=True, **kw) as h, torch.inference_mode():
            logits = model(input_ids=ids).logits[0]
        return logits, h

    base_logits, base = run()
    turn = next(t for t in ep.delay_turns if t.name.endswith("assistant"))
    size = in_norm_units(4.0, mean_residual_norm(base.residual[layer][0]))
    push = Push(
        Direction.random(model.config.hidden_size, layer, seed=1),
        constant(turn.start, turn.end, size),
    )
    zero = Push(push.direction, constant(turn.start, turn.end, 0.0))

    zero_logits, _ = run(pushes=[zero])
    assert torch.equal(zero_logits, base_logits)
    logits, pushed = run(pushes=[push])
    for earlier in range(layer):
        assert torch.equal(pushed.residual[earlier], base.residual[earlier])
    assert torch.equal(pushed.residual_before_push[layer], base.residual[layer])
    assert torch.equal(logits[: turn.start], base_logits[: turn.start])
    assert float((logits[turn.start :] - base_logits[turn.start :]).abs().max()) > 0
    _, ctrl = run(pushes=[matched_random(push, seed=2)])
    d_push = (pushed.residual[layer] - pushed.residual_before_push[layer])[0, turn.start : turn.end]
    d_ctrl = (ctrl.residual[layer] - ctrl.residual_before_push[layer])[0, turn.start : turn.end]
    # Equal L2 displacement up to bf16 rounding of the add.
    assert torch.allclose(d_push.float().norm(dim=-1), d_ctrl.float().norm(dim=-1), rtol=2e-2)
