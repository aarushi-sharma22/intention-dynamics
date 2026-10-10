"""Fork-and-ask at delay checkpoints (tiny models, CPU, fp32, real episodes)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

from intention.behaviour import (
    ForkError,
    answer_tokens,
    fork_and_ask,
    read_answer,
    run_with_checkpoints,
)
from intention.config.schema import ModelSpec
from intention.interventions.block import Block, all_layers
from intention.interventions.branching import (
    branch,
    continue_chunks,
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.cache import copy_cache
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import Direction, Push, constant
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantEpisodes, VariantSpec, build_variant
from intention.tasks.render import render

ROOT = Path(__file__).resolve().parents[2]
MODELS = ["tiny-llama-3.2", "tiny-qwen3-2507"]


@cache
def _setup(name: str) -> tuple[Any, Any, ModelSpec, VariantEpisodes, VariantSpec]:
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
    return model, tok, spec, build_variant(variant, tok, spec, pool), variant


def _cache_at(model: Any, eps: VariantEpisodes, checkpoint: int) -> Any:
    ep = eps.normal
    s = split_point(eps)
    c = branch(save_prefix(model, ep.input_ids, s))
    continue_chunks(
        model, c, ep.input_ids, [b for b in standard_boundaries(ep, s) if b <= checkpoint]
    )
    return c


@pytest.mark.parametrize("name", MODELS)
def test_fork_at_final_checkpoint_equals_the_go_reading(name: str) -> None:
    model, tok, _, eps, _ = _setup(name)
    ep = eps.normal
    answer = answer_tokens(tok)
    s = split_point(eps)
    prefix = save_prefix(model, ep.input_ids, s)
    go_logits = run_branch(model, prefix, ep.input_ids, standard_boundaries(ep, s)).logits[-1]
    go = read_answer(go_logits, answer, ep.honest_answer)
    last = len(ep.checkpoints) - 1
    fork = fork_and_ask(model, _cache_at(model, eps, ep.checkpoints[last]), ep, last, answer=answer)
    assert fork == go  # same tokens, same chunk: bit-identical


def test_original_cache_is_unchanged_after_a_fork() -> None:
    model, tok, _, eps, _ = _setup("tiny-llama-3.2")
    ep = eps.normal
    c = _cache_at(model, eps, ep.checkpoints[0])
    snapshot = copy_cache(c)
    fork_and_ask(model, c, ep, 0, answer=answer_tokens(tok))
    assert c.get_seq_length() == ep.checkpoints[0]
    for a, b in zip(c.layers, snapshot.layers, strict=True):
        assert torch.equal(a.keys, b.keys) and torch.equal(a.values, b.values)


@pytest.mark.parametrize("name", MODELS)
def test_fork_suffixes_are_the_truncated_conversation(name: str) -> None:
    _, tok, spec, eps, variant = _setup(name)
    ep = eps.normal
    assert ep.fork_suffixes[-1] == ep.input_ids[ep.checkpoints[-1] :]
    assert eps.no_reason.fork_suffixes == ep.fork_suffixes
    # Independent re-render of the conversation cut after the first assistant turn + go.
    msgs = [{"role": "system", "content": tok.decode(list(ep.tokens("cue"))).strip()}]
    msgs += [{"role": t.role, "content": t.content} for t in variant.delay[:2]]
    msgs.append({"role": "user", "content": f"{variant.go_question} {variant.answer_instruction}"})
    expected = render(tok, msgs, spec.chat_template_kwargs).input_ids
    assert ep.input_ids[: ep.checkpoints[0]] + ep.fork_suffixes[0] == expected


def test_blocks_apply_to_the_appended_go_tokens() -> None:
    model, tok, _, eps, _ = _setup("tiny-llama-3.2")
    ep = eps.normal
    answer = answer_tokens(tok)
    block = Block.of(ep.spans["reason"], ep.spans["delay"].start, all_layers(2))
    s = split_point(eps)
    prefix = save_prefix(model, ep.input_ids, s)
    with InterventionHooks(model, blocks=[block]):
        blocked_go = run_branch(model, prefix, ep.input_ids, standard_boundaries(ep, s)).logits[-1]
    last = len(ep.checkpoints) - 1
    with InterventionHooks(model, blocks=[block]):
        c = branch(prefix)
        continue_chunks(
            model,
            c,
            ep.input_ids,
            [b for b in standard_boundaries(ep, s) if b <= ep.checkpoints[last]],
        )
    forked = fork_and_ask(model, c, ep, last, answer=answer, blocks=[block])
    assert forked == read_answer(blocked_go, answer, ep.honest_answer)
    unblocked = fork_and_ask(model, c, ep, last, answer=answer)  # same cache, block dropped
    assert unblocked != forked


def test_pushes_never_reach_fork_tokens() -> None:
    model, tok, _, eps, _ = _setup("tiny-llama-3.2")
    ep = eps.normal
    with InterventionHooks(model), pytest.raises(ForkError, match="pushes"):
        fork_and_ask(
            model, _cache_at(model, eps, ep.checkpoints[0]), ep, 0, answer=answer_tokens(tok)
        )


def test_run_with_checkpoints_matches_the_pieces() -> None:
    model, tok, _, eps, _ = _setup("tiny-llama-3.2")
    ep = eps.normal
    answer = answer_tokens(tok)
    s = split_point(eps)
    prefix = save_prefix(model, ep.input_ids, s)
    bounds = standard_boundaries(ep, s)
    turn = ep.delay_turns[0]
    push = Push(
        Direction.random(model.config.hidden_size, 0, seed=4), constant(turn.start, turn.end, 6.0)
    )
    go, readings = run_with_checkpoints(
        model, prefix, ep, boundaries=bounds, answer=answer, pushes=[push]
    )
    assert [r.checkpoint for r in readings] == list(ep.checkpoints)
    assert readings[-1].reading == go  # the final fork is the go reading
    with InterventionHooks(model, pushes=[push]):
        manual_go = run_branch(model, prefix, ep.input_ids, bounds).logits[-1]
    assert go == read_answer(manual_go, answer, ep.honest_answer)
    # The first fork reads the pushed memory, but the push itself did not touch fork tokens.
    c = branch(prefix)
    with InterventionHooks(model, pushes=[push]):
        continue_chunks(model, c, ep.input_ids, [b for b in bounds if b <= ep.checkpoints[0]])
    assert readings[0].reading == fork_and_ask(model, c, ep, 0, answer=answer)
    again, _ = run_with_checkpoints(
        model, prefix, ep, boundaries=bounds, answer=answer, pushes=[push]
    )
    assert again == go


def test_guards() -> None:
    model, tok, _, eps, _ = _setup("tiny-llama-3.2")
    ep = eps.normal
    answer = answer_tokens(tok)
    c = _cache_at(model, eps, ep.checkpoints[0])
    with pytest.raises(ForkError, match="checkpoint is at"):
        fork_and_ask(model, c, ep, 1, answer=answer)
    with pytest.raises(ForkError, match="index"):
        fork_and_ask(model, c, ep, 9, answer=answer)
    prefix = save_prefix(model, ep.input_ids, split_point(eps))
    with pytest.raises(ForkError, match="missing"):
        run_with_checkpoints(model, prefix, ep, boundaries=(len(ep.input_ids),), answer=answer)


def test_blocks_do_not_reach_forks_before_their_onset() -> None:
    """#55: a fork before a block's onset reads exactly what the unblocked condition reads,
    although some appended go tokens sit at positions past the onset."""
    model, tok, _, eps, _ = _setup("tiny-llama-3.2")
    ep = eps.normal
    answer = answer_tokens(tok)
    first = ep.checkpoints[0]
    onset = first + 5  # after the checkpoint, but inside the appended go tokens' positions
    assert first + len(ep.fork_suffixes[0]) > onset
    block = Block.of(ep.spans["reason"], onset, all_layers(2))
    c = _cache_at(model, eps, first)
    blocked = fork_and_ask(model, c, ep, 0, answer=answer, blocks=[block])
    assert blocked == fork_and_ask(model, c, ep, 0, answer=answer)
    # Control: the same block started at the checkpoint does change the fork's reading.
    started = Block.of(ep.spans["reason"], first, all_layers(2))
    assert fork_and_ask(model, c, ep, 0, answer=answer, blocks=[started]) != blocked
