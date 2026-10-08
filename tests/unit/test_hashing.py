from __future__ import annotations

from intention.utils.hashing import canonical_json, run_id, stable_hash


def test_canonical_json_ignores_key_order() -> None:
    assert canonical_json({"b": 1, "a": [1, 2]}) == canonical_json({"a": [1, 2], "b": 1})


def test_stable_hash_is_deterministic_and_sensitive() -> None:
    assert stable_hash({"x": 1}) == stable_hash({"x": 1})
    assert stable_hash({"x": 1}) != stable_hash({"x": 2})
    assert len(stable_hash({"x": 1}, length=12)) == 12


def test_run_id_depends_on_each_part() -> None:
    base = run_id("cfg", "v001", 0)
    assert base == run_id("cfg", "v001", 0)
    assert base != run_id("cfg2", "v001", 0)
    assert base != run_id("cfg", "v002", 0)
    assert base != run_id("cfg", "v001", 1)
