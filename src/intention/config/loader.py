"""Compose YAML config files and validate them into an :class:`ExperimentConfig`.

Composition rules (ADR-0004):

1. A file may list ``defaults:`` — paths relative to the configs root, without ``.yaml``.
   They are merged in order, then the file's own keys are merged on top.
2. Extra defaults passed by the caller (for example ``runtime/colab``) are merged next.
3. ``key.sub=value`` overrides are applied last; values are parsed as YAML.

Mappings merge recursively; lists and scalars replace.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

import yaml

from intention.config.schema import ExperimentConfig

CONFIGS_DIRNAME = "configs"


class ConfigError(ValueError):
    """Raised for malformed config files or overrides."""


def find_configs_root(path: Path) -> Path:
    """The nearest ancestor directory named ``configs``, else the file's own directory."""
    for parent in path.resolve().parents:
        if parent.name == CONFIGS_DIRNAME:
            return parent
    return path.resolve().parent


def deep_merge(base: Mapping[str, Any], update: Mapping[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = dict(base)
    for key, value in update.items():
        if isinstance(value, Mapping) and isinstance(merged.get(key), Mapping):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"config file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ConfigError(f"top level of {path} must be a mapping")
    return data


def _compose(path: Path, root: Path, seen: tuple[Path, ...] = ()) -> dict[str, Any]:
    path = path.resolve()
    if path in seen:
        chain = " -> ".join(str(p) for p in (*seen, path))
        raise ConfigError(f"circular defaults: {chain}")
    data = _read_yaml(path)
    defaults = data.pop("defaults", []) or []
    if not isinstance(defaults, list):
        raise ConfigError(f"'defaults' in {path} must be a list")
    merged: dict[str, Any] = {}
    for name in defaults:
        merged = deep_merge(merged, _compose(root / f"{name}.yaml", root, (*seen, path)))
    return deep_merge(merged, data)


def apply_override(data: dict[str, Any], override: str) -> dict[str, Any]:
    """Apply one ``a.b.c=value`` override, parsing ``value`` as YAML."""
    if "=" not in override:
        raise ConfigError(f"override must look like key.path=value, got {override!r}")
    dotted, raw = override.split("=", 1)
    keys = [k for k in dotted.strip().split(".") if k]
    if not keys:
        raise ConfigError(f"empty key in override {override!r}")
    nested: Any = yaml.safe_load(raw)
    for key in reversed(keys):
        nested = {key: nested}
    return deep_merge(data, nested)


def compose_config(
    path: str | Path,
    extra_defaults: Iterable[str] = (),
    overrides: Iterable[str] = (),
) -> dict[str, Any]:
    """Return the fully composed raw mapping (before validation)."""
    path = Path(path)
    root = find_configs_root(path)
    data = _compose(path, root)
    for name in extra_defaults:
        data = deep_merge(data, _compose(root / f"{name}.yaml", root))
    for override in overrides:
        data = apply_override(data, override)
    return data


def load_config(
    path: str | Path,
    extra_defaults: Iterable[str] = (),
    overrides: Iterable[str] = (),
) -> ExperimentConfig:
    """Compose and validate. Validation errors name the offending key."""
    return ExperimentConfig.model_validate(compose_config(path, extra_defaults, overrides))
