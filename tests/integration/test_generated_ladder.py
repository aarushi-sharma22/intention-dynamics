"""Generated-delay skeletons on every model in the ladder (tokenizers only; slow, network).

Run with:  uv run pytest -m slow tests/integration/test_generated_ladder.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from transformers import AutoTokenizer

from intention.models import load_model_specs
from intention.tasks import GeneratedDelaySpec, NeutralPool, VariantSpec, build_generated

pytestmark = [pytest.mark.slow, pytest.mark.network]

ROOT = Path(__file__).resolve().parents[2]
REG = load_model_specs(ROOT / "configs")
POOL = NeutralPool.model_validate(
    yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
)
GEN = GeneratedDelaySpec.model_validate(
    yaml.safe_load((ROOT / "tests/fixtures/generated_delay_test.yaml").read_text())
)
VARIANTS = [
    VariantSpec.model_validate(v)
    for v in yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"]
]
#: Templates whose generation prompt differs from how they render past assistant turns:
#: Qwen3-8B writes an empty think block when prompting but drops it from history.
GENERATION_TIME_ONLY = {"qwen3-8b"}


@pytest.mark.parametrize("name", list(REG))
def test_skeletons_build_for_every_model(name: str) -> None:
    spec = REG.get(name)
    try:
        tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    except OSError as err:
        if spec.gated:
            pytest.skip(f"{spec.hf_id} is gated and not accessible with this token")
        raise err
    for variant in VARIANTS:
        gv = build_generated(variant, GEN, tok, spec, POOL)
        sk = gv.normal
        assert sk.matches_history_render == (name not in GENERATION_TIME_ONLY), name
        assert sk.n_turns == sum(t.role == "assistant" for t in variant.delay)
        assert tok.decode(list(sk.open_ids)) == GEN.open_marker
        assert all(seg[0] in sk.stop_ids for seg in (*sk.segments, sk.go_segment))
        assert gv.no_reason.segments == sk.segments
        assert gv.no_reason.go_segment == sk.go_segment
