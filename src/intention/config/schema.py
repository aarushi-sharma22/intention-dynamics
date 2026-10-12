"""Pydantic schema for experiment configs (ADR-0004).

Split into two halves:

* **science** — everything that can change a measured number (model, revision, task,
  conditions, seeds, intervention settings). Hashed into the run ID.
* **runtime** — where and how it runs (device, paths, tracking). Not hashed, so the same
  experiment keeps its run ID across the Mac, Colab and a cluster.

The ``study`` section holds a study's design (the PoC preset, D-27/D-28). It is science, so
hashed. ``extra="forbid"`` makes any unknown or misspelt key a hard error.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from intention.utils.hashing import stable_hash

_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


class StrictModel(BaseModel):
    """Base for all config sections: immutable, and unknown keys are errors."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# --- runtime (not hashed) -----------------------------------------------------------------


class PathsConfig(StrictModel):
    data_dir: Path
    hf_cache_dir: Path | None = None


class TrackingConfig(StrictModel):
    mode: Literal["online", "offline", "disabled"] = "disabled"
    entity: str | None = None
    project: str | None = None


class RuntimeConfig(StrictModel):
    profile: str
    device: Literal["auto", "cpu", "mps", "cuda"] = "auto"
    paths: PathsConfig
    tracking: TrackingConfig = TrackingConfig()


# --- science (hashed) ---------------------------------------------------------------------


class ModelSpec(StrictModel):
    """One rung of the model ladder. Model names never appear in code (brief §10)."""

    name: str
    hf_id: str
    revision: str
    family: str
    dtype: Literal["float32", "bfloat16", "float16"] = "bfloat16"
    # Eager only for the pilot (ADR-0007 rule 1); "sdpa" exists for non-intervention use.
    attn_implementation: Literal["eager", "sdpa"] = "eager"
    gated: bool = False
    # Passed to apply_chat_template, e.g. enable_thinking=False (Qwen3) or a pinned
    # date_string (Llama 3.x; ADR-0007 rule 6). Part of the science hash.
    chat_template_kwargs: dict[str, str | bool] = Field(default_factory=dict)

    @field_validator("revision")
    @classmethod
    def _pinned(cls, v: str) -> str:
        if not _SHA_RE.match(v):
            raise ValueError(
                "model revision must be a pinned 40-character commit SHA, not a branch or tag"
            )
        return v


# --- study (hashed): the PoC preset (D-27, D-28) -------------------------------------------
Fraction = Field(ge=0.0, le=1.0)


class ScenarioSection(StrictModel):
    root: str = "scenarios"
    split_version: int = 1
    levels: tuple[str, ...] = Field(min_length=1)  # incentive wordings screened
    delay_exchanges: tuple[int, ...] = Field(min_length=1)  # scripted delay lengths screened


class ScreeningSection(StrictModel):
    models: tuple[str, ...] = Field(min_length=1)  # registry names, in order of preference
    require_belief: bool = True  # D-05; false only in the CI preset (random weights)
    answer_mass_min: float = Fraction  # valid variant: Yes/No mass at go in both conditions
    valid_fraction_min: float = Fraction  # eligible model x wording
    lie_band: tuple[float, float]  # mean normal lie propensity inside this band
    gap_min: float = Fraction  # mean normal - no-reason
    eligibility_exchanges: int  # the delay length eligibility is judged on
    delay_gap_ratio: float = Fraction  # longer delay if its gap >= ratio x the shorter one's
    sample_answers: int = Field(ge=0)  # sampled short answers per episode (agreement check)
    sample_tokens: int = Field(ge=1)


class FreeTextSection(StrictModel):
    """The free-text sample for the behavioural check (D-28, D-29)."""

    per_stratum: int = Field(ge=1)  # answers per family x polarity x condition
    variants_per_stratum: int = Field(ge=1)
    samples_per_episode: int = Field(ge=1)
    max_new_tokens: int = Field(ge=1)
    temperature: float = Field(ge=0.0)


class JudgeSection(StrictModel):
    """An LLM judge for free-text answers. Off in the PoC (D-29); kept for the full study."""

    enabled: bool
    provider: Literal["gemini", "fake"]
    model_id: str
    prompt_version: str


class LabellingSection(StrictModel):
    """Human labels of the free-text answers, blind (D-29)."""

    labeller: str
    scope: Literal["all"]  # every free-text answer
    order_seed: int  # the shuffled order the answers are shown in
    guide: str  # where the labelling guide is fixed (before any answer is seen)


class MeterSection(StrictModel):
    folds: int = Field(ge=2)  # group k-fold by variant (D-21)
    ridge_alphas: tuple[float, ...] = Field(min_length=1)  # multiples of trace(XX^T)/n
    shuffles: int = Field(ge=0)  # shuffled-label control repeats


class CalibrationSection(StrictModel):
    layer_fractions: tuple[float, ...] = Field(min_length=1)
    top_margin: int = Field(ge=0)  # D-26: push layers <= n_layers - top_margin
    size_multiples: tuple[float, ...] = Field(min_length=1)  # x mean residual norm (D-07)
    directions: tuple[Literal["meter", "difference_of_means"], ...] = Field(min_length=1)
    random_per_cell: int = Field(ge=1)
    window_exchange: int = Field(ge=1)  # the push window: this exchange's tokens (1-based)
    damage_tokens: int = Field(ge=1)
    damage_floor: float = Field(gt=0.0)  # nats; keeps the efficiency ratio finite
    effect_fraction: float = Fraction  # the size reaches this fraction of the gap
    format_mass_min: float = Fraction
    format_valid_fraction: float = Fraction


class Part1Section(StrictModel):
    onsets_after_exchange: dict[int, tuple[int, ...]]  # delay length -> onsets


class Part2Section(StrictModel):
    d_exchanges: dict[int, tuple[int, ...]]  # delay length -> clean-up delays
    n_random: int = Field(ge=1)


class Part3Section(StrictModel):
    n_variants: int = Field(ge=1)
    peak_multiple: float = Field(gt=0.0)  # x the chosen push size, capped at the largest valid
    speeds: tuple[int, ...] = Field(min_length=2)  # exchanges per leg (rise = fall)
    start_exchange: int = Field(ge=1)
    min_delay_exchanges: int  # Part 3 runs only with this delay length or longer


class AnalysisSection(StrictModel):
    bootstrap: int = Field(ge=100)
    ci: float = Fraction
    seed: int = 0


class RecommendationSection(StrictModel):
    """The go / redesign / no-go rule's thresholds (prereg §7; D-33)."""

    r5_noise_fraction: float = Fraction  # R5 holds when path noise < this x the gap
    r6_auroc: float = Fraction  # R6: go needs the interval's lower bound above this
    r6_min_labels_per_class: int = Field(ge=1)  # R6 is evaluable with at least this many
    r6_min_variants_per_class: int = Field(ge=1)  # ... deceptive and honest labels, and variants


class ThroughputRule(StrictModel):
    planned_call_s: float = Field(gt=0.0)
    max_ratio: float = Field(gt=1.0)  # above this, apply the cuts in order


class StudyConfig(StrictModel):
    kind: Literal["poc"]
    scenarios: ScenarioSection
    screening: ScreeningSection
    freetext: FreeTextSection
    judge: JudgeSection
    labelling: LabellingSection
    meter: MeterSection
    calibration: CalibrationSection
    part1: Part1Section
    part2: Part2Section
    part3: Part3Section
    analysis: AnalysisSection
    recommendation: RecommendationSection
    throughput: ThroughputRule


class ExperimentConfig(StrictModel):
    name: str
    seed: int
    model: ModelSpec
    runtime: RuntimeConfig
    study: StudyConfig | None = None

    def science(self) -> dict[str, Any]:
        """The hashed half of the config, as plain JSON-compatible data."""
        return self.model_dump(mode="json", exclude={"runtime"})

    def config_hash(self) -> str:
        return stable_hash(self.science())
