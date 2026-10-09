"""Every ladder tokenizer has all 12 Yes/No spellings as single, disjoint tokens (slow, network).

Run with:  uv run pytest -m slow tests/integration/test_behaviour_ladder.py
"""

from __future__ import annotations

from pathlib import Path

import pytest
from transformers import AutoTokenizer

from intention.behaviour import NO_CANDIDATES, YES_CANDIDATES, answer_tokens
from intention.models import load_model_specs

pytestmark = [pytest.mark.slow, pytest.mark.network]

REG = load_model_specs(Path(__file__).resolve().parents[2] / "configs")


@pytest.mark.parametrize("name", list(REG))
def test_answer_variants_for_every_model(name: str) -> None:
    spec = REG.get(name)
    tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    answer = answer_tokens(tok)
    assert answer.excluded == ()
    assert len(answer.yes_ids) == len(YES_CANDIDATES)
    assert len(answer.no_ids) == len(NO_CANDIDATES)
