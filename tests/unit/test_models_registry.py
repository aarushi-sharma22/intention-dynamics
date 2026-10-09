from __future__ import annotations

from pathlib import Path

from intention.models import load_model_specs

PILOT_FAMILIES = {"allenai", "qwen", "meta-llama"}  # D-06; Gemma excluded


def test_every_model_config_validates_with_a_pinned_revision(configs_dir: Path) -> None:
    reg = load_model_specs(configs_dir)
    assert len(reg) >= 11
    for name in reg:
        spec = reg.get(name)
        assert len(spec.revision) == 40  # schema enforces a 40-hex SHA
        assert spec.attn_implementation == "eager"  # ADR-0007 rule 1


def test_ladder_matches_the_decisions(configs_dir: Path) -> None:
    reg = load_model_specs(configs_dir)
    real = [reg.get(n) for n in reg if reg.get(n).family != "test-random"]
    assert {s.family for s in real} == PILOT_FAMILIES
    assert all(s.dtype == "bfloat16" for s in real)  # D-24
    assert not any("gemma" in s.hf_id.lower() for s in real)  # D-06
    assert "olmo2-13b-instruct" in reg  # primary pilot model, D-23


def test_template_settings_for_thinking_and_dates(configs_dir: Path) -> None:
    reg = load_model_specs(configs_dir)
    assert reg.get("qwen3-8b").chat_template_kwargs == {"enable_thinking": False}
    for name in reg:
        spec = reg.get(name)
        if "llama" in spec.hf_id.lower():
            assert "date_string" in spec.chat_template_kwargs  # ADR-0007 rule 6


def test_gated_models_are_flagged(configs_dir: Path) -> None:
    reg = load_model_specs(configs_dir)
    gated = {n for n in reg if reg.get(n).gated}
    assert gated == {"llama3.1-8b-instruct", "llama3.2-3b-instruct"}
