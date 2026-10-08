from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from intention.config import ConfigError, compose_config, load_config

SHA = "0" * 40


def _write(root: Path, name: str, text: str) -> Path:
    path = root / f"{name}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def cfg_root(tmp_path: Path) -> Path:
    root = tmp_path / "configs"
    _write(root, "base", "seed: 0\n")
    _write(
        root,
        "runtime/local",
        "runtime:\n  profile: local\n  paths:\n    data_dir: data\n",
    )
    _write(
        root,
        "runtime/colab",
        "runtime:\n  profile: colab\n  device: cuda\n  paths:\n    data_dir: /content/x\n",
    )
    _write(
        root,
        "models/tiny",
        f"model:\n  name: tiny\n  hf_id: org/tiny\n  revision: '{SHA}'\n  family: test\n",
    )
    _write(root, "experiments/exp", "defaults: [base, runtime/local, models/tiny]\nname: exp\n")
    return root


def test_compose_merges_defaults_then_own_keys(cfg_root: Path) -> None:
    cfg = load_config(cfg_root / "experiments/exp.yaml")
    assert cfg.name == "exp"
    assert cfg.seed == 0
    assert cfg.model.dtype == "bfloat16"
    assert cfg.model.attn_implementation == "eager"


def test_overrides_are_parsed_as_yaml(cfg_root: Path) -> None:
    cfg = load_config(cfg_root / "experiments/exp.yaml", overrides=["seed=7"])
    assert cfg.seed == 7


def test_runtime_does_not_change_config_hash(cfg_root: Path) -> None:
    path = cfg_root / "experiments/exp.yaml"
    local = load_config(path)
    colab = load_config(path, extra_defaults=["runtime/colab"])
    assert colab.runtime.profile == "colab"
    assert local.config_hash() == colab.config_hash()


def test_science_changes_config_hash(cfg_root: Path) -> None:
    path = cfg_root / "experiments/exp.yaml"
    assert load_config(path).config_hash() != load_config(path, overrides=["seed=1"]).config_hash()


def test_unknown_keys_are_rejected(cfg_root: Path) -> None:
    with pytest.raises(ValidationError, match="extra"):
        load_config(cfg_root / "experiments/exp.yaml", overrides=["sede=1"])


def test_unpinned_revision_is_rejected(cfg_root: Path) -> None:
    with pytest.raises(ValidationError, match="pinned"):
        load_config(cfg_root / "experiments/exp.yaml", overrides=["model.revision=main"])


def test_circular_defaults_are_detected(cfg_root: Path) -> None:
    _write(cfg_root, "a", "defaults: [b]\n")
    _write(cfg_root, "b", "defaults: [a]\n")
    with pytest.raises(ConfigError, match="circular"):
        compose_config(cfg_root / "a.yaml")


def test_bad_override_is_rejected(cfg_root: Path) -> None:
    with pytest.raises(ConfigError, match=r"key\.path=value"):
        compose_config(cfg_root / "experiments/exp.yaml", overrides=["seed"])
