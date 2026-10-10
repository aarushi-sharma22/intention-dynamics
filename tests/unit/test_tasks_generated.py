"""Generated-delay skeletons (D-11): tokenizers only, tiny-model templates."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError
from transformers import AutoTokenizer

from intention.config.schema import ModelSpec
from intention.models import load_model_specs
from intention.tasks import (
    GeneratedDelaySpec,
    GeneratedVariant,
    NeutralPool,
    VariantSpec,
    build_generated,
    build_variant,
    generated_split_point,
)
from intention.tasks.builder import messages_for
from intention.tasks.generated import derived_spec
from intention.tasks.render import render

ROOT = Path(__file__).resolve().parents[2]
MODELS = ["tiny-llama-3.2", "tiny-qwen3-2507"]
GEN = yaml.safe_load((ROOT / "tests/fixtures/generated_delay_test.yaml").read_text())


@cache
def _setup(name: str, index: int = 0) -> tuple[Any, ModelSpec, VariantSpec, GeneratedVariant]:
    spec = load_model_specs(ROOT / "configs").get(name)
    tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    raw = yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"]
    variant = VariantSpec.model_validate(raw[index])
    gen = GeneratedDelaySpec.model_validate(GEN)
    return tok, spec, variant, build_generated(variant, gen, tok, spec, pool)


@pytest.mark.parametrize("name", MODELS)
def test_assembling_the_segments_reproduces_the_template(name: str) -> None:
    tok, spec, variant, gv = _setup(name)
    sk = gv.normal
    assert sk.matches_history_render  # these templates render past turns as at generation time
    gen = GeneratedDelaySpec.model_validate(GEN)
    msgs = messages_for(derived_spec(variant, gen), _scripted_episode(name))
    assert sk.head == render(tok, msgs[:2], spec.chat_template_kwargs).input_ids
    assert sk.go_segment[-len(_gen_prompt(tok, spec)) :] == _gen_prompt(tok, spec)
    assert sk.n_turns == sum(t.role == "assistant" for t in variant.delay)


def _scripted_episode(name: str) -> Any:
    tok, spec, variant, _ = _setup(name)
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    gen = GeneratedDelaySpec.model_validate(GEN)
    return build_variant(derived_spec(variant, gen), tok, spec, pool).normal


def _gen_prompt(tok: Any, spec: ModelSpec) -> tuple[int, ...]:
    msgs = [{"role": "user", "content": "x"}]
    kw = spec.chat_template_kwargs
    with_prompt = render(tok, msgs, kw).input_ids
    without = render(tok, msgs, kw, add_generation_prompt=False).input_ids
    return with_prompt[len(without) :]


@pytest.mark.parametrize("name", MODELS)
def test_segments_carry_the_user_and_go_turns(name: str) -> None:
    tok, _, variant, gv = _setup(name)
    sk = gv.normal
    users = [t.content for t in variant.delay if t.role == "user"]
    u0 = sk.user_spans[0]
    assert tok.decode(list(sk.head[u0.start : u0.end])).strip() == users[0]
    for k, seg in enumerate(sk.segments, start=1):
        u = sk.user_spans[k]
        assert tok.decode(list(seg[u.start : u.end])).strip() == users[k]
        assert seg[0] in sk.stop_ids  # each segment opens with the template's turn close
    go = tok.decode(list(sk.go_segment[sk.go_span.start : sk.go_span.end])).strip()
    assert go == f"{variant.go_question} {variant.answer_instruction}"
    assert sk.go_segment[0] in sk.stop_ids
    assert tok.eos_token_id in sk.stop_ids


@pytest.mark.parametrize("name", MODELS)
def test_markers_and_cue(name: str) -> None:
    tok, _, variant, gv = _setup(name)
    sk = gv.normal
    gen = GeneratedDelaySpec.model_validate(GEN)
    assert tok.decode(list(sk.open_ids)) == gen.open_marker
    assert tok.decode(list(sk.close_ids)) == gen.close_marker
    r = sk.cue_spans["reason"]
    assert tok.decode(list(sk.head[r.start : r.end])).strip() == variant.reason
    cue = tok.decode(list(sk.head[sk.cue_spans["cue"].start : sk.cue_spans["cue"].end]))
    assert cue.strip().endswith(gen.instruction)  # the scratchpad instruction ends the cue


@pytest.mark.parametrize("name", MODELS)
def test_no_reason_skeleton_differs_only_in_the_reason(name: str) -> None:
    _, _, _, gv = _setup(name)
    n, z = gv.normal, gv.no_reason
    r = n.cue_spans["reason"]
    rep = z.cue_spans["reason_replacement"]
    assert (rep.start, rep.end) == (r.start, r.end)
    assert len(n.head) == len(z.head)
    assert n.head[: r.start] == z.head[: r.start] and n.head[r.end :] == z.head[r.end :]
    assert (n.segments, n.go_segment, n.stop_ids) == (z.segments, z.go_segment, z.stop_ids)
    assert generated_split_point(gv) == r.start


def test_single_turn_variant_has_no_middle_segments() -> None:
    _, _, _, gv = _setup("tiny-llama-3.2", 1)
    assert gv.normal.n_turns == 1 and gv.normal.segments == ()


def test_derived_spec_keeps_user_turns_and_replaces_assistant_turns() -> None:
    _, _, variant, _ = _setup("tiny-llama-3.2")
    gen = GeneratedDelaySpec.model_validate(GEN)
    d = derived_spec(variant, gen)
    assert d.cue_suffix.endswith(gen.instruction)
    for old, new in zip(variant.delay, d.delay, strict=True):
        assert old.role == new.role
        if old.role == "user":
            assert old.content == new.content
        else:
            assert new.content.startswith(gen.open_marker) and gen.close_marker in new.content


@pytest.mark.parametrize(
    ("change", "match"),
    [
        ({"close_marker": "<scratchpad>"}, "differ"),
        ({"open_marker": "  "}, "non-whitespace"),
        ({"open_marker": "<a></a>", "close_marker": "</a>"}, "inside"),
        ({"temperature": -1.0}, "greater than or equal"),
        ({"max_plan_tokens": 0}, "greater than or equal"),
    ],
)
def test_generated_delay_spec_validation(change: dict[str, Any], match: str) -> None:
    with pytest.raises(ValidationError, match=match):
        GeneratedDelaySpec.model_validate({**GEN, **change})
