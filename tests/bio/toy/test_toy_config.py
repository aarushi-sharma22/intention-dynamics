"""The configuration and the record every toy run carries."""

from __future__ import annotations

from intention.bio.toy.config import ToyConfig, load_config, run_record


def test_the_hash_follows_the_settings(config: ToyConfig) -> None:
    assert load_config().config_hash() == load_config().config_hash()
    changed = config.model_copy(update={"dt_s": 0.002})
    assert changed.config_hash() != config.config_hash()
    assert config.steps == 3000


def test_a_run_records_its_seed_commit_and_hash(config: ToyConfig) -> None:
    record = run_record(config, 7, landscape="two_wells", sigma=0.15)
    assert record["seed"] == 7 and record["config_hash"] == config.config_hash()
    assert record["commit"] and record["landscape"] == "two_wells"
