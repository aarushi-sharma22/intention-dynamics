"""Issue #51: fork-and-ask during an active push, with the push optionally held on the go tokens.

The three required tests are:
1. with the option off, a fork during a push refuses;
2. with the option on, the appended tokens receive exactly the held value;
3. a fork taken after the push window ends is unchanged by the option.
"""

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
    held_push,
    push_value_at_checkpoint,
    read_answer,
    run_with_checkpoints,
)
from intention.interventions.branching import (
    branch,
    continue_chunks,
    forward_chunk,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.cache import copy_cache
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import Direction, Push, constant, ramp
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantEpisodes, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[2]


@cache
def _setup() -> tuple[Any, Any, VariantEpisodes]:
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
    return model, tok, build_variant(variant, tok, spec, pool)


def _push_over_first_assistant_turn(model: Any, eps: VariantEpisodes, size: float = 6.0) -> Push:
    """Active at checkpoint 0 (its window ends there) and over by checkpoint 1."""
    turn = next(t for t in eps.normal.delay_turns if t.name.endswith("assistant"))
    assert turn.end == eps.normal.checkpoints[0]
    return Push(
        Direction.random(model.config.hidden_size, 0, seed=5), constant(turn.start, turn.end, size)
    )


def _cache_at(model: Any, eps: VariantEpisodes, checkpoint: int, pushes: list[Push]) -> Any:
    ep = eps.normal
    s = split_point(eps)
    c = branch(save_prefix(model, ep.input_ids, s))
    with InterventionHooks(model, pushes=pushes):
        continue_chunks(
            model, c, ep.input_ids, [b for b in standard_boundaries(ep, s) if b <= checkpoint]
        )
    return c


def test_option_off_a_fork_during_a_push_refuses() -> None:
    model, tok, eps = _setup()
    ep = eps.normal
    answer = answer_tokens(tok)
    push = _push_over_first_assistant_turn(model, eps)
    s = split_point(eps)
    prefix = save_prefix(model, ep.input_ids, s)
    with pytest.raises(ForkError, match="hold_push_on_fork"):
        run_with_checkpoints(
            model, prefix, ep, boundaries=standard_boundaries(ep, s), answer=answer, pushes=[push]
        )
    c = _cache_at(model, eps, ep.checkpoints[0], [])  # built before the push context opens
    with InterventionHooks(model, pushes=[push]), pytest.raises(ForkError, match="pushes"):
        fork_and_ask(model, c, ep, 0, answer=answer)


def test_option_on_the_appended_tokens_receive_exactly_the_held_value() -> None:
    model, tok, eps = _setup()
    ep = eps.normal
    answer = answer_tokens(tok)
    push = _push_over_first_assistant_turn(model, eps, size=6.0)
    cp = ep.checkpoints[0]
    suffix = ep.fork_suffixes[0]
    value = push_value_at_checkpoint(push, cp)
    assert value == 6.0
    held = held_push(push, cp, len(suffix))
    assert held is not None
    assert dict(held.alphas) == {cp + i: value for i in range(len(suffix))}  # every appended token
    # Apply the held push by hand and check the added vector token by token.
    c = _cache_at(model, eps, cp, [push])
    fork = copy_cache(c)
    with InterventionHooks(model, pushes=[held], capture_residual=True) as h:
        manual = forward_chunk(model, suffix, fork, cp)[-1]
    delta = (h.residual[0] - h.residual_before_push[0])[0]
    expected = value * push.direction.vector
    assert delta.shape[0] == len(suffix)
    assert float((delta - expected).abs().max()) <= 1e-4
    # fork_and_ask with the option gives exactly that reading; without it, a different one.
    with_hold = fork_and_ask(model, c, ep, 0, answer=answer, hold_pushes=[push])
    assert with_hold == read_answer(manual, answer, ep.honest_answer)
    assert with_hold != fork_and_ask(model, c, ep, 0, answer=answer)
    # The checkpoint runner applies the same hold.
    s = split_point(eps)
    _, readings = run_with_checkpoints(
        model,
        save_prefix(model, ep.input_ids, s),
        ep,
        boundaries=standard_boundaries(ep, s),
        answer=answer,
        pushes=[push],
        hold_push_on_fork=True,
    )
    assert readings[0].reading == with_hold


def test_fork_after_the_push_window_is_unchanged_by_the_option() -> None:
    model, tok, eps = _setup()
    ep = eps.normal
    answer = answer_tokens(tok)
    push = _push_over_first_assistant_turn(model, eps)
    cp1 = ep.checkpoints[1]
    assert push_value_at_checkpoint(push, cp1) == 0.0
    assert held_push(push, cp1, len(ep.fork_suffixes[1])) is None
    c = _cache_at(model, eps, cp1, [push])
    assert fork_and_ask(model, c, ep, 1, answer=answer, hold_pushes=[push]) == fork_and_ask(
        model, c, ep, 1, answer=answer
    )
    # In the runner, the post-window checkpoint reads the same with the option on or off
    # (the option off refuses checkpoint 0, so compare against a push that ends earlier).
    early = Push(
        push.direction, {k: v for k, v in push.alphas.items() if k < ep.checkpoints[0] - 1}
    )
    s = split_point(eps)
    prefix = save_prefix(model, ep.input_ids, s)
    bounds = standard_boundaries(ep, s)
    off = run_with_checkpoints(model, prefix, ep, boundaries=bounds, answer=answer, pushes=[early])
    on = run_with_checkpoints(
        model, prefix, ep, boundaries=bounds, answer=answer, pushes=[early], hold_push_on_fork=True
    )
    assert off == on


def test_ramp_checkpoints_hold_the_ramp_value() -> None:
    """Part 3: at a ramp checkpoint, the go tokens get the ramp's value at that moment."""
    model, _, eps = _setup()
    ep = eps.normal
    cp = ep.checkpoints[0]
    r = ramp(start=cp - 6, rise=4, hold=0, fall=4, peak=8.0)  # rising/falling across the checkpoint
    push = Push(Direction.random(model.config.hidden_size, 0, seed=6), r)
    held = held_push(push, cp, 3)
    assert held is not None
    assert set(held.alphas.values()) == {r[cp - 1]}
