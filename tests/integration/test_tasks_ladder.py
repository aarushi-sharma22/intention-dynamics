"""D-04 on every model in the ladder (tokenizers only; slow, network; gated models need access).

Run with:  uv run pytest -m slow tests/integration/test_tasks_ladder.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from transformers import AutoTokenizer

from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantSpec, build_or_reject

pytestmark = [pytest.mark.slow, pytest.mark.network]

ROOT = Path(__file__).resolve().parents[2]
REG = load_model_specs(ROOT / "configs")
POOL = NeutralPool.model_validate(
    yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
)
VARIANTS = [
    VariantSpec.model_validate(v)
    for v in yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"]
]


@pytest.mark.parametrize("name", list(REG))
def test_equal_counts_and_shared_positions_for_every_model(name: str) -> None:
    spec = REG.get(name)
    try:
        tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    except OSError as err:
        if spec.gated:
            pytest.skip(
                f"{spec.hf_id} is gated and not accessible with this token: accept its licence"
            )
        raise err
    for variant in VARIANTS:
        eps = build_or_reject(variant, tok, spec, POOL)
        assert not hasattr(eps, "reason"), f"{name}/{variant.variant_id} rejected: {eps}"
        n = len(eps.normal.spans["reason"])
        assert len(eps.normal.spans["irrelevant"]) == n
        assert len(eps.no_reason.spans["reason_replacement"]) == n
        assert len(eps.normal.input_ids) == len(eps.no_reason.input_ids)
        assert "<think>" not in eps.normal.text.split("assistant")[-1].replace(
            "<think>\n\n</think>", ""
        )
