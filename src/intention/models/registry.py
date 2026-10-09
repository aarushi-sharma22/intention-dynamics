"""The model registry: every model is addressed by name; specs live in configs/models/*.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml

from intention.config.schema import ModelSpec
from intention.utils.registry import Registry


def load_model_specs(configs_dir: str | Path) -> Registry[ModelSpec]:
    """Validate every configs/models/*.yaml into a ModelSpec. Duplicate names are an error."""
    reg: Registry[ModelSpec] = Registry("model")
    for path in sorted(Path(configs_dir, "models").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if "model" not in data:
            raise ValueError(f"{path}: expected a top-level 'model' key")
        spec = ModelSpec.model_validate(data["model"])
        reg.add(spec.name, spec)
    return reg
