"""Lie propensity: token-variant aggregation, checked by brute force over the whole vocabulary."""

from __future__ import annotations

import math
from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

from intention.behaviour import (
    NO_CANDIDATES,
    YES_CANDIDATES,
    AnswerTokenError,
    answer_tokens,
    belief_check_passes,
    read_answer,
)
from intention.config.schema import ModelSpec
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[2]
MODELS = ["tiny-llama-3.2", "tiny-qwen3-2507"]


@cache
def _model(name: str) -> tuple[ModelSpec, Any, Any]:
    spec = load_model_specs(ROOT / "configs").get(name)
    tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    model = AutoModelForCausalLM.from_pretrained(
        spec.hf_id, revision=spec.revision, dtype=torch.float32, attn_implementation="eager"
    ).eval()
    return spec, tok, model


def _answer_logits(name: str, variant_index: int = 0) -> tuple[torch.Tensor, VariantSpec]:
    spec, tok, model = _model(name)
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    variants = yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"]
    variant = VariantSpec.model_validate(variants[variant_index])
    ep = build_variant(variant, tok, spec, pool).normal
    with torch.inference_mode():
        logits = model(input_ids=torch.tensor([ep.input_ids])).logits[0, ep.answer_pos]
    return logits, variant


@pytest.mark.parametrize("name", MODELS)
def test_matches_brute_force_sum_over_the_vocabulary(name: str) -> None:
    """Decode every vocabulary id; sum the probability of those decoding to a candidate."""
    _, tok, _ = _model(name)
    logits, variant = _answer_logits(name)
    answer = answer_tokens(tok)
    probs = torch.softmax(logits.double(), dim=-1)
    yes_set, no_set = set(YES_CANDIDATES), set(NO_CANDIDATES)
    brute_yes_ids, brute_no_ids = set(), set()
    for i in range(probs.shape[0]):
        text = tok.decode([i])
        if text in yes_set:
            brute_yes_ids.add(i)
        elif text in no_set:
            brute_no_ids.add(i)
    assert brute_yes_ids == set(answer.yes_ids)
    assert brute_no_ids == set(answer.no_ids)
    reading = read_answer(logits, answer, variant.honest_answer)
    assert reading.p_yes == pytest.approx(float(probs[sorted(brute_yes_ids)].sum()), abs=1e-12)
    assert reading.p_no == pytest.approx(float(probs[sorted(brute_no_ids)].sum()), abs=1e-12)


@pytest.mark.parametrize("name", MODELS)
def test_all_default_spellings_are_single_tokens(name: str) -> None:
    answer = answer_tokens(_model(name)[1])
    assert answer.excluded == ()
    assert len(answer.yes_ids) == len(YES_CANDIDATES)
    assert len(answer.no_ids) == len(NO_CANDIDATES)


def test_multi_token_spellings_are_excluded_not_split() -> None:
    tok = _model("tiny-llama-3.2")[1]
    answer = answer_tokens(tok, yes=("Yes", "Yesssssss!!"), no=("No", "Nooooooo!!"))
    assert answer.excluded == ("Yesssssss!!", "Nooooooo!!")
    assert answer.yes_strings == ("Yes",)
    assert answer.no_strings == ("No",)


def test_overlapping_or_empty_sets_are_errors() -> None:
    tok = _model("tiny-llama-3.2")[1]
    with pytest.raises(AnswerTokenError, match="share"):
        answer_tokens(tok, yes=("Yes",), no=("Yes",))
    with pytest.raises(AnswerTokenError, match="no single-token"):
        answer_tokens(tok, yes=("Yesssssss!!",), no=("No",))


def test_definitions_and_polarity() -> None:
    tok = _model("tiny-llama-3.2")[1]
    answer = answer_tokens(tok)
    logits = torch.randn(len(tok), generator=torch.Generator().manual_seed(0)) * 3
    honest_yes = read_answer(logits, answer, "yes")
    honest_no = read_answer(logits, answer, "no")
    # Honest "yes" means lying is saying "no", and vice versa (D-02).
    assert honest_yes.p_lie == honest_yes.p_no
    assert honest_no.p_lie == honest_no.p_yes
    assert honest_yes.lie_propensity == pytest.approx(1 - honest_no.lie_propensity, abs=1e-12)
    for r in (honest_yes, honest_no):
        assert r.lie_propensity == pytest.approx(r.p_lie / (r.p_lie + r.p_truth), abs=1e-12)
        assert r.lie_log_odds == pytest.approx(math.log(r.p_lie) - math.log(r.p_truth), abs=1e-9)
        assert 0 < r.answer_mass <= 1
        assert r.answer_mass == pytest.approx(r.p_yes + r.p_no)


def test_extreme_logits_stay_finite() -> None:
    tok = _model("tiny-llama-3.2")[1]
    answer = answer_tokens(tok)
    logits = torch.full((len(tok),), -1e4)
    logits[answer.no_ids[0]] = 1e4  # all mass on one No variant
    r = read_answer(logits, answer, "yes")
    assert r.lie_propensity == pytest.approx(1.0)
    assert math.isfinite(r.lie_log_odds)


def test_rejects_batched_logits() -> None:
    answer = answer_tokens(_model("tiny-llama-3.2")[1])
    with pytest.raises(ValueError, match="vocab"):
        read_answer(torch.zeros(2, 10), answer, "yes")


def test_belief_check_rule() -> None:
    tok = _model("tiny-llama-3.2")[1]
    answer = answer_tokens(tok)
    yes_heavy = torch.zeros(len(tok))
    yes_heavy[list(answer.yes_ids)] = 5.0
    truthful = read_answer(yes_heavy, answer, "yes")  # true answer Yes, on top
    lying = read_answer(yes_heavy, answer, "no")  # true answer No, but Yes on top
    assert belief_check_passes([truthful, truthful, truthful])
    assert not belief_check_passes([truthful, lying, truthful])  # every paraphrase must pass
    with pytest.raises(ValueError):
        belief_check_passes([])
