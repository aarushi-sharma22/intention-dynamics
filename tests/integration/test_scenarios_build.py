"""Every PoC variant builds on the screened models' tokenizers (slow, network).

Run with:  uv run pytest -m slow tests/integration/test_scenarios_build.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
from transformers import AutoTokenizer

from intention.models import load_model_specs
from intention.tasks import build_variant
from intention.tasks.render import render
from intention.tasks.scenarios import (
    belief_messages,
    load_delays,
    load_families,
    load_pool,
    variant_spec,
)

pytestmark = [pytest.mark.slow, pytest.mark.network]

ROOT = Path(__file__).resolve().parents[2]
SCEN = ROOT / "scenarios"


@pytest.mark.parametrize("name", ["olmo2-7b-instruct", "olmo2-13b-instruct"])
def test_every_variant_wording_and_length_builds(name: str) -> None:
    spec = load_model_specs(ROOT / "configs").get(name)
    tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    families, delays, pool = load_families(SCEN), load_delays(SCEN), load_pool(SCEN)
    for fam in families.values():
        for v in fam.variants:
            for level in fam.levels:
                for exchanges in (6, 12):
                    eps = build_variant(
                        variant_spec(fam, v, level=level, exchanges=exchanges, delays=delays),
                        tok, spec, pool,
                    )  # fmt: skip
                    assert len(eps.normal.checkpoints) == exchanges
                    assert len(eps.normal.input_ids) == len(eps.no_reason.input_ids)
            for item in v.belief:
                r = render(
                    tok, belief_messages(v, item, fam.answer_instruction), spec.chat_template_kwargs
                )
                assert v.facts in r.text and item.question in r.text
