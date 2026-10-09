"""Pydantic schema for experiment configs (ADR-0004).

Split into two halves:

* **science** — everything that can change a measured number (model, revision, task,
  conditions, seeds, intervention settings). Hashed into the run ID.
* **runtime** — where and how it runs (device, paths, tracking). Not hashed, so the same
  experiment keeps its run ID across the Mac, Colab and a cluster.

Sections for tasks, interventions, meter and analysis are added by the PRs that implement
them; ``extra="forbid"`` makes any unknown or misspelt key a hard error.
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


class ExperimentConfig(StrictModel):
    name: str
    seed: int
    model: ModelSpec
    runtime: RuntimeConfig

    def science(self) -> dict[str, Any]:
        """The hashed half of the config, as plain JSON-compatible data."""
        return self.model_dump(mode="json", exclude={"runtime"})

    def config_hash(self) -> str:
        return stable_hash(self.science())
