"""The Hugging Face token must never appear in any output."""

from __future__ import annotations

import pytest

from intention.config.schema import ModelSpec
from intention.models import auth, plan
from intention.models.hardware import DeviceInfo
from intention.models.memory import GIB, ArchInfo

FAKE_TOKEN = "not-a-real-token-for-tests-0000"  # pragma: allowlist secret
ARCH = ArchInfo(1_000, 2, 8, 2, 2, 4, 16, 100)
INFO = DeviceInfo("cpu", "mock", 4 * GIB, "mocked", bf16_ok=True)


def _spec(gated: bool) -> ModelSpec:
    return ModelSpec(name="m", hf_id="org/m", revision="0" * 40, family="test", gated=gated)


def test_token_source_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HF_TOKEN", FAKE_TOKEN)
    assert auth.hf_token_source() == "env"


def test_missing_token_blocks_a_gated_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.setattr(auth.huggingface_hub, "get_token", lambda: None)
    with pytest.raises(auth.MissingTokenError, match="hf auth login"):
        plan(_spec(gated=True), arch=ARCH, info=INFO, echo=lambda _: None)


def test_token_is_never_printed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("HF_TOKEN", FAKE_TOKEN)
    lines: list[str] = []
    plan(_spec(gated=True), arch=ARCH, info=INFO, echo=lines.append)
    captured = capsys.readouterr()
    assert lines  # the estimate was reported
    assert all(FAKE_TOKEN not in line for line in lines)
    assert FAKE_TOKEN not in captured.out + captured.err
