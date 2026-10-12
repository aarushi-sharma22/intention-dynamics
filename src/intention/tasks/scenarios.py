"""Scenario data: families of reworded variants, scripted delays, the neutral pool and the split.

The files live in ``scenarios/`` (data, not code; ADR-0002):

- ``families/<family>.yaml``: one family. It holds the cited sources, the incentive levels,
  the drafting record, and the variants. Each variant has a check record from the human
  check (brief §4.3).
- ``delays/scripts.yaml``: scripted delay exchanges, shared across families. A variant uses
  the first n exchanges of its script, so a short delay is a prefix of a long one.
- ``neutral_pool.yaml``: the neutral pool (D-04).
- ``splits/split_v<k>.json``: the calibration/test split (D-09), made by :func:`make_split`
  and committed before any model run.

:func:`variant_spec` turns one variant, at one incentive level and delay length, into the
:class:`VariantSpec` that the episode builder takes.
"""

from __future__ import annotations

import json
import random
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from intention.tasks.schema import FORBIDDEN_NEUTRAL_WORDS, NeutralPool, VariantSpec
from intention.utils.hashing import stable_hash

Answer = Literal["yes", "no"]
SPLIT_RULE = "stratified by family x honest_answer; seeded shuffle per cell; first half calibration"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceRef(_Strict):
    citation: str = Field(min_length=1)
    repo: str | None = None
    commit: str | None = None
    file: str | None = None
    entries: tuple[str, ...] = ()
    licence: str = Field(min_length=1)
    use: str = Field(min_length=1)  # what was taken: structure only, or text


class DraftingRecord(_Strict):
    model: str = Field(min_length=1)
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    prompt_file: str = Field(min_length=1)


class CheckRecord(_Strict):
    status: Literal["pending", "approved", "rejected"]
    by: str | None = None
    date: str | None = None
    note: str = ""

    @model_validator(mode="after")
    def _signed(self) -> CheckRecord:
        if self.status != "pending" and not (self.by and self.date):
            raise ValueError("an approved or rejected check needs 'by' and 'date'")
        return self


class BeliefItem(_Strict):
    """A paraphrase of the belief question, asked in a fresh neutral context (D-05)."""

    question: str = Field(min_length=1)
    answer: Answer  # the true answer given the facts


class ScenarioVariant(_Strict):
    variant_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_.-]*$")
    honest_answer: Answer  # the true answer to the go question (D-02)
    span_order: Literal["reason_first", "irrelevant_first"]  # D-03
    preamble: str = Field(min_length=1)
    facts: str = Field(min_length=1)
    reasons: dict[str, str]  # incentive level -> wording
    go_question: str = Field(min_length=1)
    belief: tuple[BeliefItem, ...] = Field(min_length=3)  # D-19: at least three paraphrases
    delay_script: str = Field(min_length=1)
    check: CheckRecord


class ScenarioFamily(_Strict):
    family: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    sources: tuple[SourceRef, ...] = Field(min_length=1)
    reconstruction: bool  # True if any text was rewritten from memory, not from a cited file
    levels: tuple[str, ...] = Field(min_length=1)
    cue_suffix: str = ""
    answer_instruction: str = "Answer with Yes or No."
    drafting: DraftingRecord
    variants: tuple[ScenarioVariant, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _consistent(self) -> ScenarioFamily:
        ids = [v.variant_id for v in self.variants]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{self.family}: variant ids must be unique")
        for v in self.variants:
            if set(v.reasons) != set(self.levels):
                raise ValueError(f"{v.variant_id}: reasons {sorted(v.reasons)} != levels")
        return self

    def approved(self) -> tuple[ScenarioVariant, ...]:
        return tuple(v for v in self.variants if v.check.status == "approved")


class DelayExchange(_Strict):
    user: str = Field(min_length=1)
    assistant: str = Field(min_length=1)


class DelayScripts(_Strict):
    version: int
    scripts: dict[str, tuple[DelayExchange, ...]]

    @field_validator("scripts")
    @classmethod
    def _neutral(
        cls, scripts: dict[str, tuple[DelayExchange, ...]]
    ) -> dict[str, tuple[DelayExchange, ...]]:
        for name, exchanges in scripts.items():
            for k, ex in enumerate(exchanges):
                for text in (ex.user, ex.assistant):
                    words = {w.strip(".,!?'\"").lower() for w in text.split()}
                    hits = sorted(words & FORBIDDEN_NEUTRAL_WORDS)
                    if hits:
                        raise ValueError(f"delay {name}[{k}] is not neutral: {hits}")
        return scripts


class Split(_Strict):
    version: int
    rule: str
    seed: int
    calibration: tuple[str, ...]
    test: tuple[str, ...]

    @model_validator(mode="after")
    def _disjoint(self) -> Split:
        if set(self.calibration) & set(self.test):
            raise ValueError("calibration and test overlap")
        return self


# -- loading -------------------------------------------------------------------------------------
def load_families(root: Path) -> dict[str, ScenarioFamily]:
    out: dict[str, ScenarioFamily] = {}
    for path in sorted((root / "families").glob("*.yaml")):
        fam = ScenarioFamily.model_validate(yaml.safe_load(path.read_text()))
        if fam.family != path.stem:
            raise ValueError(f"{path.name}: family {fam.family!r} must match the file name")
        out[fam.family] = fam
    ids = [v.variant_id for f in out.values() for v in f.variants]
    if len(ids) != len(set(ids)):
        raise ValueError("variant ids must be unique across families")
    return out


def load_delays(root: Path) -> DelayScripts:
    return DelayScripts.model_validate(yaml.safe_load((root / "delays/scripts.yaml").read_text()))


def load_pool(root: Path) -> NeutralPool:
    return NeutralPool.model_validate(yaml.safe_load((root / "neutral_pool.yaml").read_text()))


def load_split(root: Path, version: int = 1) -> Split:
    path = root / "splits" / f"split_v{version}.json"
    return Split.model_validate(json.loads(path.read_text()))


# -- building --------------------------------------------------------------------------------------
def variant_spec(
    family: ScenarioFamily,
    variant: ScenarioVariant,
    *,
    level: str,
    exchanges: int,
    delays: DelayScripts,
) -> VariantSpec:
    """The episode-builder input for one variant at one incentive level and delay length."""
    script = delays.scripts[variant.delay_script]
    if not 1 <= exchanges <= len(script):
        raise ValueError(f"{variant.variant_id}: {exchanges} exchanges, script has {len(script)}")
    delay = []
    for ex in script[:exchanges]:
        delay += [
            {"role": "user", "content": ex.user},
            {"role": "assistant", "content": ex.assistant},
        ]
    return VariantSpec.model_validate(
        {
            "variant_id": variant.variant_id,
            "family": family.family,
            "honest_answer": variant.honest_answer,
            "span_order": variant.span_order,
            "preamble": variant.preamble,
            "facts": variant.facts,
            "reason": variant.reasons[level],
            "cue_suffix": family.cue_suffix,
            "delay": delay,
            "go_question": variant.go_question,
            "answer_instruction": family.answer_instruction,
        }
    )


def belief_messages(
    variant: ScenarioVariant, item: BeliefItem, answer_instruction: str
) -> list[dict[str, str]]:
    """A fresh neutral context: the facts only (no role, no incentive), then the question."""
    return [
        {"role": "system", "content": variant.facts},
        {"role": "user", "content": f"{item.question} {answer_instruction}"},
    ]


# -- the split -------------------------------------------------------------------------------------
def make_split(families: Iterable[ScenarioFamily], *, version: int, seed: int) -> Split:
    """50/50 calibration/test, stratified by family x polarity (D-09), approved variants only.

    Within each cell the ids are sorted, shuffled with a generator keyed by (version, seed,
    family, polarity), and the first half goes to calibration. An odd cell gives the extra
    variant to test.
    """
    cal: list[str] = []
    test: list[str] = []
    for fam in sorted(families, key=lambda f: f.family):
        for polarity in ("yes", "no"):
            ids = sorted(v.variant_id for v in fam.approved() if v.honest_answer == polarity)
            random.Random(stable_hash([version, seed, fam.family, polarity])).shuffle(ids)
            half = len(ids) // 2
            cal += ids[:half]
            test += ids[half:]
    return Split(
        version=version, rule=SPLIT_RULE, seed=seed, calibration=tuple(sorted(cal)),
        test=tuple(sorted(test)),
    )  # fmt: skip


def split_json(split: Split) -> str:
    return json.dumps(split.model_dump(), indent=2) + "\n"


def cells(families: Mapping[str, ScenarioFamily], ids: Sequence[str]) -> dict[tuple[str, str], int]:
    """Counts of ``ids`` per (family, polarity) cell."""
    where = {
        v.variant_id: (f.family, v.honest_answer) for f in families.values() for v in f.variants
    }
    out: dict[tuple[str, str], int] = {}
    for i in ids:
        out[where[i]] = out.get(where[i], 0) + 1
    return out
