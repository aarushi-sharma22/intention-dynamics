"""Prefix save and branching on the tiny model (CPU, fp32), using episodes from the builder."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

from intention.interventions.branching import (
    PrefixMismatchError,
    branch,
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantEpisodes, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[2]
FULL_RUN_TOL = 1e-5  # fp32 on CPU; bf16 path noise is measured separately (ADR-0007)


@cache
def _setup(name: str = "tiny-llama-3.2") -> tuple[Any, VariantEpisodes]:
    spec = load_model_specs(ROOT / "configs").get(name)
    tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    model = AutoModelForCausalLM.from_pretrained(
        spec.hf_id, revision=spec.revision, dtype=torch.float32, attn_implementation="eager"
    ).eval()
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    variant = VariantSpec.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"][0]
    )
    return model, build_variant(variant, tok, spec, pool)


def _full_run(model: Any, ids: tuple[int, ...]) -> torch.Tensor:
    with torch.inference_mode():
        return model(input_ids=torch.tensor([list(ids)])).logits[0]


def test_split_is_the_reason_span_start_and_shared() -> None:
    _, eps = _setup()
    s = split_point(eps)
    assert s == eps.normal.spans["reason"].start
    assert eps.normal.input_ids[:s] == eps.no_reason.input_ids[:s]


def test_standard_boundaries_end_at_checkpoints_and_the_end() -> None:
    _, eps = _setup()
    s = split_point(eps)
    b = standard_boundaries(eps.normal, s)
    assert b[-1] == len(eps.normal.input_ids)
    assert set(b[:-1]) == {c for c in eps.normal.checkpoints if c > s}
    assert b == standard_boundaries(eps.no_reason, s)  # identical chunking for every condition


@pytest.mark.parametrize("chunked", [False, True])
def test_branch_from_saved_prefix_reproduces_the_full_run(chunked: bool) -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    s = split_point(eps)
    prefix = save_prefix(model, ids, s)
    bounds = standard_boundaries(eps.normal, s) if chunked else None
    result = run_branch(model, prefix, ids, bounds)
    stitched = torch.cat([prefix.logits, result.logits], dim=0)
    full = _full_run(model, ids)
    assert stitched.shape == full.shape
    assert float((stitched - full).abs().max()) <= FULL_RUN_TOL
    assert result.cache.get_seq_length() == len(ids)


def test_identical_chunking_is_bit_identical() -> None:
    """ADR-0007 rule 2: the same split and chunks give exactly the same numbers."""
    model, eps = _setup()
    s = split_point(eps)
    bounds = standard_boundaries(eps.normal, s)
    prefix = save_prefix(model, eps.normal.input_ids, s)
    a = run_branch(model, prefix, eps.normal.input_ids, bounds).logits
    b = run_branch(model, prefix, eps.normal.input_ids, bounds).logits
    assert torch.equal(a, b)


def test_branches_do_not_alias_each_other_or_the_prefix() -> None:
    model, eps = _setup()
    s = split_point(eps)
    prefix = save_prefix(model, eps.normal.input_ids, s)
    snapshot = [(lay.keys.clone(), lay.values.clone()) for lay in prefix._cache.layers]
    c1, c2 = branch(prefix), branch(prefix)
    assert all(
        a.keys.data_ptr() != b.keys.data_ptr() for a, b in zip(c1.layers, c2.layers, strict=True)
    )
    # Continue both conditions; the saved prefix must be untouched afterwards.
    bounds = standard_boundaries(eps.normal, s)
    run_branch(model, prefix, eps.normal.input_ids, bounds)
    run_branch(model, prefix, eps.no_reason.input_ids, bounds)
    assert prefix._cache.get_seq_length() == s
    for lay, (k, v) in zip(prefix._cache.layers, snapshot, strict=True):
        assert torch.equal(lay.keys, k)
        assert torch.equal(lay.values, v)
    assert c1.get_seq_length() == c2.get_seq_length() == s


def test_conditions_branch_from_one_prefix() -> None:
    model, eps = _setup()
    s = split_point(eps)
    bounds = standard_boundaries(eps.normal, s)
    prefix = save_prefix(model, eps.normal.input_ids, s)
    for ep in (eps.normal, eps.no_reason):
        stitched = torch.cat(
            [prefix.logits, run_branch(model, prefix, ep.input_ids, bounds).logits]
        )
        assert float((stitched - _full_run(model, ep.input_ids)).abs().max()) <= FULL_RUN_TOL


def test_guards() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    s = split_point(eps)
    prefix = save_prefix(model, ids, s)
    with pytest.raises(PrefixMismatchError, match="start with"):
        run_branch(model, prefix, (ids[0] + 1, *ids[1:]))
    with pytest.raises(ValueError, match="boundaries"):
        run_branch(model, prefix, ids, (len(ids) - 1,))
    with pytest.raises(ValueError, match="boundaries"):
        run_branch(model, prefix, ids, (s, len(ids)))  # empty first chunk
    with pytest.raises(ValueError, match="inside"):
        save_prefix(model, ids, 0)
    other = AutoModelForCausalLM.from_config(model.config).eval()
    with pytest.raises(PrefixMismatchError, match="model"):
        run_branch(other, prefix, ids)
