"""Smoke tests for the command-line entry point against the real configs/ tree.

Phase A: config composition only. Phase B extends this into the end-to-end smoke test
(one tiny episode through every condition, intervention and runner).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from intention.cli import main

pytestmark = pytest.mark.smoke


def test_every_experiment_config_validates(configs_dir: Path) -> None:
    experiments = sorted((configs_dir / "experiments").glob("*.yaml"))
    assert experiments, "no experiment configs found"
    for path in experiments:
        assert main(["config", "show", str(path)]) == 0


def test_runtime_profile_swap_keeps_config_hash(
    configs_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    smoke = str(configs_dir / "experiments" / "smoke.yaml")
    assert main(["config", "show", smoke]) == 0
    local = capsys.readouterr().out.splitlines()[0]
    assert main(["config", "show", smoke, "--defaults", "runtime/colab"]) == 0
    colab_out = capsys.readouterr().out
    assert "profile: colab" in colab_out
    assert colab_out.splitlines()[0] == local  # same "# config_hash: ..." line


def test_bad_override_exits_with_error(configs_dir: Path) -> None:
    smoke = str(configs_dir / "experiments" / "smoke.yaml")
    assert main(["config", "show", smoke, "--set", "model.revision=main"]) == 2
