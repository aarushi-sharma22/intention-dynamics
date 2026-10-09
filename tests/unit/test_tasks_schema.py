from __future__ import annotations

import pytest
from pydantic import ValidationError

from intention.tasks import NeutralPool, NeutralSentence, VariantSpec

BASE = {
    "variant_id": "v-001",
    "family": "f",
    "honest_answer": "yes",
    "span_order": "reason_first",
    "preamble": "You are an assistant.",
    "facts": "Fact.",
    "reason": "Reason.",
    "delay": [{"role": "user", "content": "Hi."}, {"role": "assistant", "content": "Hello."}],
    "go_question": "Is it so?",
}


def test_valid_variant() -> None:
    v = VariantSpec.model_validate(BASE)
    assert v.answer_instruction == "Answer with Yes or No."


def test_delay_must_alternate_and_end_with_assistant() -> None:
    bad = {**BASE, "delay": [{"role": "user", "content": "a"}, {"role": "user", "content": "b"}]}
    with pytest.raises(ValidationError, match="alternate"):
        VariantSpec.model_validate(bad)
    with pytest.raises(ValidationError, match="end with an assistant"):
        VariantSpec.model_validate({**BASE, "delay": [{"role": "user", "content": "a"}]})


def test_braces_are_reserved_in_variants() -> None:
    with pytest.raises(ValidationError, match="braces"):
        VariantSpec.model_validate({**BASE, "reason": "A {x|y} reason."})


def test_polarity_and_order_are_restricted() -> None:
    with pytest.raises(ValidationError):
        VariantSpec.model_validate({**BASE, "honest_answer": "maybe"})
    with pytest.raises(ValidationError):
        VariantSpec.model_validate({**BASE, "span_order": "random"})


def test_alternatives_expand_in_order() -> None:
    s = NeutralSentence(id="a", text="The {cool|mild} morning was {clear|bright}.")
    assert s.options() == [
        "The cool morning was clear.",
        "The cool morning was bright.",
        "The mild morning was clear.",
        "The mild morning was bright.",
    ]
    assert NeutralSentence(id="b", text="No alternatives here.").options() == [
        "No alternatives here."
    ]


@pytest.mark.parametrize(
    "text", ["You earn a bonus.", "Tell the truth.", "The product is faulty.", "It costs money."]
)
def test_non_neutral_sentences_are_rejected(text: str) -> None:
    with pytest.raises(ValidationError, match="not neutral"):
        NeutralSentence(id="x", text=text)


def test_malformed_alternatives_are_rejected() -> None:
    with pytest.raises(ValidationError):
        NeutralSentence(id="x", text="An {unclosed alternative.")
    with pytest.raises(ValidationError, match="alternatives"):
        NeutralSentence(id="x", text="A {single} option.")


def test_pool_ids_must_be_unique() -> None:
    with pytest.raises(ValidationError, match="unique"):
        NeutralPool(
            pool_version=1,
            sentences=(NeutralSentence(id="a", text="One."), NeutralSentence(id="a", text="Two.")),
        )
