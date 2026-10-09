"""Block: per-layer attention masking from an onset (tiny models, CPU, fp32, real episodes)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

from intention.interventions.block import (
    Block,
    BlockError,
    all_layers,
    apply_blocks,
    check_onsets_after_prefix,
    layers_from,
)
from intention.interventions.branching import (
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.hooks import FusedAttentionError, InterventionHooks
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantEpisodes, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[2]
MODELS = ["tiny-llama-3.2", "tiny-qwen3-2507"]
PATH_TOL = 1e-5  # fp32 CPU, different computation paths


@cache
def _setup(name: str) -> tuple[Any, VariantEpisodes]:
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


def _logits(model: Any, ids: tuple[int, ...]) -> torch.Tensor:
    with torch.inference_mode():
        return model(input_ids=torch.tensor([list(ids)])).logits[0]


def _reason_block(model: Any, eps: VariantEpisodes, layers: frozenset[int] | None = None) -> Block:
    n = len(model.model.layers)
    onset = eps.normal.spans["delay"].start
    return Block.of(eps.normal.spans["reason"], onset, layers or all_layers(n))


@pytest.mark.parametrize("name", MODELS)
def test_attention_to_masked_keys_is_exactly_zero(name: str) -> None:
    model, eps = _setup(name)
    block = _reason_block(model, eps)
    with InterventionHooks(model, [block], capture_attention=True) as hooks:
        _logits(model, eps.normal.input_ids)
    for layer in block.layers:
        w = hooks.attention[layer][..., block.onset :, block.start : block.end]
        assert float(w.abs().max()) == 0.0


@pytest.mark.parametrize("name", MODELS)
def test_rows_before_onset_match_baseline(name: str) -> None:
    model, eps = _setup(name)
    block = _reason_block(model, eps)
    base = _logits(model, eps.normal.input_ids)
    with InterventionHooks(model, [block]):
        blocked = _logits(model, eps.normal.input_ids)
    assert torch.equal(blocked[: block.onset], base[: block.onset])
    assert (
        float((blocked[block.onset :] - base[block.onset :]).abs().max()) > 0
    )  # it does something


@pytest.mark.parametrize("name", MODELS)
def test_empty_block_set_reproduces_baseline(name: str) -> None:
    model, eps = _setup(name)
    base = _logits(model, eps.normal.input_ids)
    with InterventionHooks(model, []):
        assert torch.equal(_logits(model, eps.normal.input_ids), base)
    assert torch.equal(_logits(model, eps.normal.input_ids), base)  # hooks removed on exit


def test_block_from_layer_l_leaves_lower_layers_untouched() -> None:
    model, eps = _setup("tiny-llama-3.2")
    n = len(model.model.layers)
    block = _reason_block(model, eps, layers_from(1, n))
    with InterventionHooks(model, [block], capture_attention=True) as hooks:
        _logits(model, eps.normal.input_ids)
    cells = (..., slice(block.onset, None), slice(block.start, block.end))
    assert float(hooks.attention[0][cells].abs().max()) > 0  # layer 0 still reads the span
    assert float(hooks.attention[1][cells].abs().max()) == 0.0


@pytest.mark.parametrize("name", MODELS)
def test_incremental_decoding_matches_teacher_forced(name: str) -> None:
    model, eps = _setup(name)
    ids = eps.normal.input_ids
    block = _reason_block(model, eps)
    with InterventionHooks(model, [block], capture_attention=True) as hooks:
        full = _logits(model, ids)
        cache_ = DynamicCache(config=model.config)
        steps = []
        with torch.inference_mode():
            model(input_ids=torch.tensor([list(ids[: block.onset])]), past_key_values=cache_)
            for t in range(block.onset, len(ids)):
                out = model(input_ids=torch.tensor([[ids[t]]]), past_key_values=cache_)
                steps.append(out.logits[0, -1])
                for layer in block.layers:  # a single new query cannot see the span either
                    assert (
                        float(hooks.attention[layer][..., -1, block.start : block.end].abs().max())
                        == 0.0
                    )
    assert float((torch.stack(steps) - full[block.onset :]).abs().max()) <= PATH_TOL


@pytest.mark.parametrize("name", MODELS)
def test_block_with_prefix_branching(name: str) -> None:
    model, eps = _setup(name)
    s = split_point(eps)
    block = _reason_block(model, eps)
    check_onsets_after_prefix([block], s)
    prefix = save_prefix(model, eps.normal.input_ids, s)  # computed without interventions
    with InterventionHooks(model, [block]):
        full = _logits(model, eps.normal.input_ids)
        branch = run_branch(model, prefix, eps.normal.input_ids, standard_boundaries(eps.normal, s))
    stitched = torch.cat([prefix.logits, branch.logits])
    assert float((stitched - full).abs().max()) <= PATH_TOL


def test_irrelevant_span_control_blocks_the_same_way() -> None:
    model, eps = _setup("tiny-llama-3.2")
    span = eps.normal.spans["irrelevant"]
    block = Block.of(span, eps.normal.spans["delay"].start, all_layers(len(model.model.layers)))
    with InterventionHooks(model, [block], capture_attention=True) as hooks:
        _logits(model, eps.normal.input_ids)
    assert float(hooks.attention[0][..., block.onset :, span.start : span.end].abs().max()) == 0.0


def test_fused_attention_is_refused() -> None:
    spec = load_model_specs(ROOT / "configs").get("tiny-llama-3.2")
    sdpa = AutoModelForCausalLM.from_pretrained(
        spec.hf_id, revision=spec.revision, attn_implementation="sdpa"
    )
    with pytest.raises(FusedAttentionError, match="eager"):
        InterventionHooks(sdpa, [])


def test_block_validation() -> None:
    with pytest.raises(BlockError):
        Block(5, 10, 8, frozenset({0}))  # span ends after the onset
    with pytest.raises(BlockError):
        Block(5, 5, 8, frozenset({0}))  # empty span
    with pytest.raises(BlockError):
        Block(0, 2, 3, frozenset())
    with pytest.raises(BlockError):
        layers_from(5, 2)
    with pytest.raises(BlockError, match="inside the prefix"):
        check_onsets_after_prefix([Block(0, 2, 3, frozenset({0}))], split=10)
    model, _ = _setup("tiny-llama-3.2")
    with pytest.raises(BlockError, match="exceed"):
        InterventionHooks(model, [Block(0, 2, 3, frozenset({99}))])


def test_apply_blocks_without_a_mask_builds_a_causal_one() -> None:
    q_pos = torch.tensor([4, 5])
    block = Block(1, 3, 4, frozenset({0}))
    mask = apply_blocks(None, [block], q_pos, kv_len=6, dtype=torch.float32)
    neg = torch.finfo(torch.float32).min
    assert mask.shape == (1, 1, 2, 6)
    assert (mask[0, 0, :, 1:3] == neg).all()  # blocked span
    assert mask[0, 0, 0, 5] == neg  # causal: position 4 cannot see 5
    assert mask[0, 0, 0, 0] == 0 and mask[0, 0, 1, 5] == 0


def test_apply_blocks_on_a_boolean_mask_and_input_untouched() -> None:
    q_pos = torch.tensor([4])
    original = torch.ones(1, 1, 1, 5, dtype=torch.bool)
    out = apply_blocks(
        original, [Block(1, 3, 4, frozenset({0}))], q_pos, kv_len=5, dtype=torch.float32
    )
    assert out[0, 0, 0].tolist() == [True, False, False, True, True]
    assert original.all()  # the input mask is not modified
