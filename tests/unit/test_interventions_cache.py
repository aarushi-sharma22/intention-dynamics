"""Cache surgery: splice and clean memory (tiny Llama, CPU, fp32, real episodes)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer, DynamicCache

from intention.interventions.block import Block, all_layers
from intention.interventions.branching import (
    branch,
    continue_chunks,
    forward_chunk,
    refine_boundaries,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.cache import (
    CacheSurgeryError,
    clean_memory,
    copy_cache,
    splice,
    truncate,
)
from intention.interventions.hooks import InterventionHooks, NestedHooksError
from intention.interventions.push import Direction, Push, constant
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantEpisodes, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[2]
PATH_TOL = 1e-5


@cache
def _setup() -> tuple[Any, VariantEpisodes]:
    spec = load_model_specs(ROOT / "configs").get("tiny-llama-3.2")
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


@cache
def _setup_deep(n_layers: int = 4) -> Any:
    """The tiny Llama architecture with more layers (seeded random weights): propagation into
    later tokens' memory needs layers at least two above the push (see the tests below)."""
    spec = load_model_specs(ROOT / "configs").get("tiny-llama-3.2")
    config = AutoConfig.from_pretrained(spec.hf_id, revision=spec.revision)
    config.num_hidden_layers = n_layers
    torch.manual_seed(0)
    return AutoModelForCausalLM.from_config(
        config, dtype=torch.float32, attn_implementation="eager"
    ).eval()


def _window(eps: VariantEpisodes) -> tuple[int, int]:
    turn = next(t for t in eps.normal.delay_turns if t.name.endswith("assistant"))
    return turn.start, turn.end


def _cache_upto(
    model: Any, ids: tuple[int, ...], bounds: tuple[int, ...], upto: int
) -> DynamicCache:
    c = DynamicCache(config=model.config)
    continue_chunks(model, c, ids, [b for b in bounds if b < upto] + [upto])
    return c


def _same_kv(a: DynamicCache, b: DynamicCache, start: int, end: int) -> bool:
    return all(
        torch.equal(x.keys[:, :, start:end], y.keys[:, :, start:end])
        and torch.equal(x.values[:, :, start:end], y.values[:, :, start:end])
        for x, y in zip(a.layers, b.layers, strict=True)
    )


def _push(model: Any, w0: int, w1: int, layer: int = 0) -> Push:
    """Layer 0 of the 2-layer tiny model: a push only reaches later tokens through the KV of
    layers *above* it, so a last-layer push could leave no memory to clean (tested below)."""
    return Push(Direction.random(model.config.hidden_size, layer, seed=3), constant(w0, w1, 8.0))


def test_splicing_a_cache_with_itself_reproduces_baseline() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    bounds = refine_boundaries(standard_boundaries(eps.normal, split_point(eps)), w0, w1)
    last = len(ids) - 1
    base = _cache_upto(model, ids, bounds, last)
    spliced = copy_cache(base)
    splice(spliced, copy_cache(base), w0, w1)
    a = forward_chunk(model, ids[last:], copy_cache(base), last)
    b = forward_chunk(model, ids[last:], spliced, last)
    assert torch.equal(a, b)


def test_cleaning_an_unpushed_run_changes_nothing() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    shared = refine_boundaries(standard_boundaries(eps.normal, split_point(eps)), w0, w1)
    c = _cache_upto(model, ids, shared, len(ids))
    before = copy_cache(c)
    clean_memory(model, c, ids, start=w0, end=w1)
    assert _same_kv(c, before, 0, len(ids))  # shared chunking: bit-identical
    one_chunk = _cache_upto(model, ids, (len(ids),), len(ids))  # different chunking
    ref = copy_cache(one_chunk)
    clean_memory(model, one_chunk, ids, start=w0, end=w1)
    for x, y in zip(one_chunk.layers, ref.layers, strict=True):
        assert float((x.keys - y.keys).abs().max()) <= PATH_TOL


def test_rope_positions_are_correct_after_splice_and_wrong_positions_are_detected() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    last = len(ids) - 1
    bounds = refine_boundaries(standard_boundaries(eps.normal, split_point(eps)), w0, w1)
    with torch.inference_mode():
        full = model(input_ids=torch.tensor([list(ids)])).logits[0, -1]
    chunked = _cache_upto(model, ids, bounds, last)
    single = _cache_upto(model, ids, (last,), last)
    splice(chunked, single, w0, w1)  # same positions, different computation path
    good = forward_chunk(model, ids[last:], chunked, last)[-1]
    assert float((good - full).abs().max()) <= PATH_TOL
    # Negative control: the same tokens' KV computed one position later (RoPE shifted).
    shifted = _cache_upto(model, (ids[0], *ids), (last + 1,), last + 1)
    wrong = _cache_upto(model, ids, bounds, last)
    with torch.inference_mode():
        for d, s in zip(wrong.layers, shifted.layers, strict=True):
            d.keys[:, :, w0:w1] = s.keys[:, :, w0 + 1 : w1 + 1]
            d.values[:, :, w0:w1] = s.values[:, :, w0 + 1 : w1 + 1]
    bad = forward_chunk(model, ids[last:], wrong, last)[-1]
    assert float((bad - full).abs().max()) > 100 * PATH_TOL


def _arm(
    model: Any, eps: VariantEpisodes, *, push: Push | None, d: int | None
) -> tuple[torch.Tensor, DynamicCache, DynamicCache]:
    """Run one Part 2 arm with shared boundaries; returns final logits, the cache before cleaning
    (after the d tokens) and the final cache. ``d=None`` means no cleaning (push-stop)."""
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    s = split_point(eps)
    bounds = refine_boundaries(standard_boundaries(eps.normal, s), w0, w1, w1 + (d or 0))
    c = branch(save_prefix(model, ids, s))
    with InterventionHooks(model, pushes=[push] if push else []):
        continue_chunks(model, c, ids, [b for b in bounds if b <= w1])  # push window
    if d:
        continue_chunks(model, c, ids, [b for b in bounds if b <= w1 + d])  # push stopped
    before_clean = copy_cache(c)
    if d is not None:
        clean_memory(model, c, ids, start=w0, end=w1)
    logits = continue_chunks(model, c, ids, bounds)
    return logits[-1], before_clean, c


def test_push_stop_continue_then_clean() -> None:
    _, eps = _setup()
    model = _setup_deep()
    w0, w1 = _window(eps)
    push = _push(model, w0, w1)
    for d in (0, 3):
        no_push, _, ref_cache = _arm(model, eps, push=None, d=d)  # reference: same surgery
        cleaned, before, arm_cache = _arm(model, eps, push=push, d=d)
        assert _same_kv(arm_cache, ref_cache, w0, w1)  # window holds the no-push KV
        assert _same_kv(arm_cache, before, w1, w1 + d)  # the d tokens keep their pushed history
        if d == 0:
            assert torch.equal(cleaned, no_push)  # nothing carried the push forward
        else:
            assert float((cleaned - no_push).abs().max()) > 0  # carried by the d tokens
    stop, _, _ = _arm(model, eps, push=push, d=None)
    cleaned3, _, _ = _arm(model, eps, push=push, d=3)
    assert float((stop - cleaned3).abs().max()) > 0  # cleaning the window matters


def test_clean_memory_keeps_the_conditions_blocks() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    block = Block.of(eps.normal.spans["reason"], eps.normal.spans["delay"].start, all_layers(2))
    bounds = refine_boundaries(standard_boundaries(eps.normal, split_point(eps)), w0, w1)
    with InterventionHooks(model, blocks=[block]):
        block_only = _cache_upto(model, ids, bounds, w1)
    with InterventionHooks(model, blocks=[block], pushes=[_push(model, w0, w1)]):
        pushed = _cache_upto(model, ids, bounds, w1)
    clean_memory(model, pushed, ids, start=w0, end=w1, blocks=[block])
    assert _same_kv(pushed, block_only, 0, w1)


def test_guards() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    c = _cache_upto(model, ids, (20,), 20)
    with pytest.raises(CacheSurgeryError, match="range"):
        splice(c, copy_cache(c), 5, 5)
    with pytest.raises(CacheSurgeryError, match="cover"):
        splice(c, copy_cache(c), 10, 30)
    with pytest.raises(CacheSurgeryError):
        truncate(c, 25)
    t = copy_cache(c)
    truncate(t, 12)
    assert t.get_seq_length() == 12
    with pytest.raises(CacheSurgeryError, match="window ends"):
        clean_memory(model, c, ids, start=10, end=30)
    with InterventionHooks(model):
        with pytest.raises(CacheSurgeryError, match="leave"):
            clean_memory(model, c, ids, start=5, end=10)
        with pytest.raises(NestedHooksError):
            InterventionHooks(model).__enter__()
    assert refine_boundaries((10, 20), 15, 5, 25, 20) == (5, 10, 15, 20)


def test_push_changes_kv_only_above_its_layer() -> None:
    """A push at layer L's output leaves the KV of layers <= L untouched (their KV is computed
    from layer inputs) and changes the KV of later layers. So a push at the last layer leaves
    no memory trace at all, and Stage 3 must not choose it for the persistence arms."""
    model, eps = _setup()
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    bounds = refine_boundaries(standard_boundaries(eps.normal, split_point(eps)), w0, w1)
    base = _cache_upto(model, ids, bounds, len(ids))
    n = len(model.model.layers)
    for layer in range(n):
        with InterventionHooks(model, pushes=[_push(model, w0, w1, layer)]):
            pushed = _cache_upto(model, ids, bounds, len(ids))
        for i, (a, b) in enumerate(zip(pushed.layers, base.layers, strict=True)):
            same = torch.equal(a.keys, b.keys) and torch.equal(a.values, b.values)
            assert same == (i <= layer), (
                f"push at {layer}: layer {i} KV {'changed' if not same else 'unchanged'}"
            )


def test_push_propagates_into_later_tokens_only_two_layers_above() -> None:
    """After a push at layer L over a window, tokens *after* the window differ from the no-push
    run only in the KV of layers >= L + 2: they read the pushed layer-(L+1) KV in their
    layer-(L+1) attention, which first changes their input to layer L + 2. So the
    push-stop-continue-then-clean test can only detect copying when L <= n_layers - 3."""
    _, eps = _setup()
    model = _setup_deep(4)
    ids = eps.normal.input_ids
    w0, w1 = _window(eps)
    d = 3
    bounds = refine_boundaries(standard_boundaries(eps.normal, split_point(eps)), w0, w1, w1 + d)
    base = _cache_upto(model, ids, bounds, w1 + d)
    for layer in range(4):
        c = DynamicCache(config=model.config)
        with InterventionHooks(model, pushes=[_push(model, w0, w1, layer)]):
            continue_chunks(model, c, ids, [b for b in bounds if b <= w1])
        continue_chunks(model, c, ids, [b for b in bounds if b <= w1 + d])
        for i, (a, b) in enumerate(zip(c.layers, base.layers, strict=True)):
            same = torch.equal(a.keys[:, :, w1 : w1 + d], b.keys[:, :, w1 : w1 + d])
            assert same == (i < layer + 2), f"push at {layer}: later tokens' layer {i} KV"
