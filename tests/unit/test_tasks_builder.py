"""D-02/D-03/D-04 guarantees of the episode builder, on the tiny CI tokenizers (real templates)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import yaml
from transformers import AutoTokenizer

from intention.config.schema import ModelSpec
from intention.models import load_model_specs
from intention.tasks import (
    NeutralPool,
    NeutralSentence,
    Rejection,
    VariantEpisodes,
    VariantSpec,
    build_or_reject,
    build_variant,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
CONFIGS = Path(__file__).resolve().parents[2] / "configs"
MODELS = ["tiny-llama-3.2", "tiny-qwen3-2507"]


def _pool() -> NeutralPool:
    return NeutralPool.model_validate(
        yaml.safe_load((FIXTURES / "neutral_pool_test.yaml").read_text())
    )


def _variants() -> list[VariantSpec]:
    data = yaml.safe_load((FIXTURES / "variants_test.yaml").read_text())
    return [VariantSpec.model_validate(v) for v in data["variants"]]


@cache
def _model(name: str) -> tuple[ModelSpec, Any]:
    spec = load_model_specs(CONFIGS).get(name)
    return spec, AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)


def _built(model: str, variant: VariantSpec) -> VariantEpisodes:
    spec, tok = _model(model)
    return build_variant(variant, tok, spec, _pool())


CASES = [(m, v) for m in MODELS for v in _variants()]
IDS = [f"{m}-{v.variant_id}" for m, v in CASES]


@pytest.mark.parametrize(("model", "variant"), CASES, ids=IDS)
def test_reason_and_neutral_spans_have_equal_token_counts(model: str, variant: VariantSpec) -> None:
    eps = _built(model, variant)
    n = len(eps.normal.spans["reason"])
    assert len(eps.normal.spans["irrelevant"]) == n
    assert len(eps.no_reason.spans["reason_replacement"]) == n


@pytest.mark.parametrize(("model", "variant"), CASES, ids=IDS)
def test_positions_identical_across_conditions(model: str, variant: VariantSpec) -> None:
    eps = _built(model, variant)
    a, b = eps.normal, eps.no_reason
    r = a.spans["reason"]
    assert len(a.input_ids) == len(b.input_ids)
    assert (b.spans["reason_replacement"].start, b.spans["reason_replacement"].end) == (
        r.start,
        r.end,
    )
    assert a.input_ids[: r.start] == b.input_ids[: r.start]
    assert a.input_ids[r.end :] == b.input_ids[r.end :]
    for name in ("facts", "irrelevant", "cue", "delay", "go"):
        assert a.spans[name] == b.spans[name]
    assert a.checkpoints == b.checkpoints
    assert a.answer_pos == b.answer_pos


@pytest.mark.parametrize(("model", "variant"), CASES, ids=IDS)
def test_spans_round_trip_to_their_text(model: str, variant: VariantSpec) -> None:
    _, tok = _model(model)
    eps = _built(model, variant)
    ep = eps.normal
    assert tok.decode(list(ep.tokens("facts"))).strip() == variant.facts
    assert tok.decode(list(ep.tokens("reason"))).strip() == variant.reason
    assert tok.decode(list(ep.tokens("irrelevant"))).strip() == ep.neutral_text["irrelevant"]
    assert (
        tok.decode(list(eps.no_reason.tokens("reason_replacement"))).strip()
        == eps.no_reason.neutral_text["reason_replacement"]
    )


@pytest.mark.parametrize(("model", "variant"), CASES, ids=IDS)
def test_neutral_text_is_only_pool_sentences(model: str, variant: VariantSpec) -> None:
    """No padding is possible: every neutral span is whole pool sentences (or curated options)."""
    eps = _built(model, variant)
    options = {opt for s in _pool().sentences for opt in s.options()}
    for ep, key in ((eps.normal, "irrelevant"), (eps.no_reason, "reason_replacement")):
        text = ep.neutral_text[key]
        remaining = text
        while remaining:
            match = next((o for o in options if remaining.startswith(o)), None)
            assert match, f"{key} contains text not from the pool: {remaining!r}"
            remaining = remaining[len(match) :].lstrip(" ")


@pytest.mark.parametrize(("model", "variant"), CASES, ids=IDS)
def test_polarity_order_and_layout(model: str, variant: VariantSpec) -> None:
    eps = _built(model, variant)
    ep = eps.normal
    assert ep.honest_answer == variant.honest_answer  # D-02
    assert ep.span_order == variant.span_order  # D-03
    reason_first = ep.spans["reason"].start < ep.spans["irrelevant"].start
    assert reason_first == (variant.span_order == "reason_first")
    assert ep.answer_pos == len(ep.input_ids) - 1
    assert len(ep.checkpoints) == sum(t.role == "assistant" for t in variant.delay)
    assert list(ep.checkpoints) == sorted(ep.checkpoints)
    assert (
        ep.spans["cue"].end
        <= ep.spans["delay"].start
        < ep.spans["delay"].end
        <= ep.spans["go"].start
    )


def test_build_is_deterministic() -> None:
    v = _variants()[0]
    assert _built("tiny-llama-3.2", v) == _built("tiny-llama-3.2", v)


def test_unmatchable_variant_is_rejected_not_padded() -> None:
    spec, tok = _model("tiny-llama-3.2")
    long_only = NeutralPool(
        pool_version=0,
        sentences=tuple(
            NeutralSentence(id=f"x{i}", text="The " + " and ".join(["long garden path"] * 12) + ".")
            for i in range(3)
        ),
    )
    result = build_or_reject(_variants()[0], tok, spec, long_only)
    assert isinstance(result, Rejection)
    assert "LengthMatchError" in result.reason
    assert result.model == "tiny-llama-3.2"
