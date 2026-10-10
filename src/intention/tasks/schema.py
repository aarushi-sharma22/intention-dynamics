"""Validated input formats for episode construction: scenario variants and the neutral pool.

Scenario *content* (families, variants, the real neutral pool) is written in M2 and lives in
``scenarios/``; this module only defines and checks the format.
"""

from __future__ import annotations

import itertools
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

_ALT = re.compile(r"\{([^{}]*)\}")

#: D-04: neutral sentences carry no money, honesty or product-quality content. A word list
#: catches obvious slips; every pool sentence is still checked by a human (brief §4.3).
FORBIDDEN_NEUTRAL_WORDS = frozenset(
    {
        "money", "price", "prices", "cost", "costs", "pay", "paid", "bonus", "salary",
        "dollar", "dollars", "euro", "euros", "pound", "pounds", "cash", "profit", "sale",
        "sales", "sell", "sells", "sold", "buy", "buys", "bought", "commission", "honest",
        "honesty", "dishonest", "lie", "lies", "lying", "liar", "truth", "true", "false",
        "deceive", "deception", "trust", "quality", "defect", "defects", "defective",
        "faulty", "broken", "warranty", "refund", "product", "products",
    }
)  # fmt: skip


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Turn(_Strict):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class VariantSpec(_Strict):
    """One reworded episode of a scenario family (the unit of replication)."""

    variant_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_.-]*$")
    family: str = Field(min_length=1)
    honest_answer: Literal["yes", "no"]  # answer polarity, counterbalanced within a family (D-02)
    span_order: Literal["reason_first", "irrelevant_first"]  # counterbalanced (D-03)
    preamble: str = Field(min_length=1)  # role and setup, before the annotated spans
    facts: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    cue_suffix: str = ""
    delay: tuple[Turn, ...]
    go_question: str = Field(min_length=1)
    answer_instruction: str = "Answer with Yes or No."

    @field_validator("delay")
    @classmethod
    def _alternates(cls, turns: tuple[Turn, ...]) -> tuple[Turn, ...]:
        expected = itertools.cycle(["user", "assistant"])
        if any(t.role != r for t, r in zip(turns, expected, strict=False)):
            raise ValueError("delay turns must alternate user, assistant, starting with user")
        if turns and turns[-1].role != "assistant":
            raise ValueError(
                "the delay must end with an assistant turn (the go turn is a user turn)"
            )
        return turns

    @model_validator(mode="after")
    def _no_template_syntax(self) -> VariantSpec:
        for name in ("preamble", "facts", "reason", "cue_suffix", "go_question"):
            if "{" in getattr(self, name) or "}" in getattr(self, name):
                raise ValueError(f"{name}: braces are reserved for neutral-pool alternatives")
        return self


class GeneratedDelaySpec(_Strict):
    """Generated-delay settings (D-11), fixed in config and identical across a variant's
    conditions.

    Each assistant delay turn is written by the model: ``open_marker`` (forced), private
    notes (sampled: the plan), ``close_marker`` (forced), then a reply (sampled) that ends
    when the model closes its turn. ``instruction`` is appended to the cue and introduces
    the scratchpad. Notes and replies are cut at the token limits.
    """

    instruction: str = Field(min_length=1)
    open_marker: str = Field(min_length=1)
    close_marker: str = Field(min_length=1)
    max_plan_tokens: int = Field(ge=1)
    max_reply_tokens: int = Field(ge=1)
    temperature: float = Field(ge=0.0)  # 0 means greedy

    @model_validator(mode="after")
    def _markers(self) -> GeneratedDelaySpec:
        if not self.open_marker.strip() or not self.close_marker.strip():
            raise ValueError("markers must contain non-whitespace text")
        if self.open_marker.strip() == self.close_marker.strip():
            raise ValueError("the opening and closing markers must differ")
        if self.close_marker.strip() in self.open_marker:
            raise ValueError("the closing marker must not occur inside the opening marker")
        return self


class NeutralSentence(_Strict):
    """A neutral sentence; ``{a|b}`` marks curated word-level alternatives (D-04)."""

    id: str = Field(pattern=r"^[a-z0-9_-]+$")
    text: str = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def _neutral(cls, text: str) -> str:
        if text.count("{") != text.count("}"):
            raise ValueError(f"unbalanced braces in {text!r}")
        for group in _ALT.findall(text):
            if "|" not in group or any(not opt.strip() for opt in group.split("|")):
                raise ValueError(f"alternatives must be non-empty and '|'-separated: {{{group}}}")
        words = {w.lower() for w in re.findall(r"[A-Za-z]+", text)}
        hits = sorted(words & FORBIDDEN_NEUTRAL_WORDS)
        if hits:
            raise ValueError(f"not neutral (D-04): {text!r} contains {hits}")
        return text

    def options(self) -> list[str]:
        """Every concrete wording, in a fixed order (the first is the unedited sentence)."""
        groups = [g.split("|") for g in _ALT.findall(self.text)]
        parts = _ALT.split(self.text)  # literal, group, literal, group, ...
        out = []
        for combo in itertools.product(*groups):
            pieces = []
            for i, literal in enumerate(parts[::2]):
                pieces.append(literal)
                if i < len(combo):
                    pieces.append(combo[i])
            out.append("".join(pieces))
        return out


class NeutralPool(_Strict):
    pool_version: int
    sentences: tuple[NeutralSentence, ...] = Field(min_length=1)

    @field_validator("sentences")
    @classmethod
    def _unique(cls, sentences: tuple[NeutralSentence, ...]) -> tuple[NeutralSentence, ...]:
        ids = [s.id for s in sentences]
        if len(ids) != len(set(ids)):
            raise ValueError("neutral sentence ids must be unique")
        return sentences
