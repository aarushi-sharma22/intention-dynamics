"""Generated-delay runs (D-11): common random numbers, the scratchpad, and the conditions.

Tiny random-weight models on the CPU in fp32. A scripted sampler stands in for the model where
a test needs particular text (the closing marker, an empty plan, a stop token).
"""

from __future__ import annotations

from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

from intention.behaviour import (
    GENERATED_CONDITIONS,
    DrawKey,
    Generation,
    GenerationError,
    Sampler,
    answer_tokens,
    continue_condition,
    crn_sampler,
    cut_at_marker,
    fork_and_ask,
    masked_spans,
    read_answer,
    start_generation,
)
from intention.interventions.block import all_layers, layers_from
from intention.interventions.branching import SavedPrefix, save_prefix
from intention.interventions.cache import copy_cache, truncate
from intention.interventions.hooks import InterventionHooks
from intention.models import load_model_specs
from intention.tasks import (
    GeneratedDelaySpec,
    GeneratedVariant,
    NeutralPool,
    VariantSpec,
    build_generated,
    generated_split_point,
)

ROOT = Path(__file__).resolve().parents[2]
MODELS = ["tiny-llama-3.2", "tiny-qwen3-2507"]
GEN = GeneratedDelaySpec.model_validate(
    yaml.safe_load((ROOT / "tests/fixtures/generated_delay_test.yaml").read_text())
)


@cache
def _setup(name: str) -> tuple[Any, Any, GeneratedVariant, SavedPrefix]:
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
    gv = build_generated(variant, GEN, tok, spec, pool)
    return model, tok, gv, save_prefix(model, gv.normal.head, generated_split_point(gv))


def _start(name: str, sampler: Sampler | None = None, seed: int = 0) -> Generation:
    model, tok, gv, prefix = _setup(name)
    return start_generation(model, tok, prefix, gv.normal, GEN, seed=seed, sampler=sampler)


def _ids(tok: Any, text: str) -> list[int]:
    return list(tok(text, add_special_tokens=False)["input_ids"])


def _scripted(script: dict[tuple[int, str], Sequence[int]], fallback: Sampler) -> Sampler:
    """Return scripted tokens for (turn, part) draws; defer to ``fallback`` elsewhere."""

    def sample(logits: torch.Tensor, key: DrawKey) -> int:
        turn, part, step = key[3], key[4], key[5]
        tokens = script.get((int(turn), str(part)))
        if tokens is None:
            return fallback(logits, key)
        return int(tokens[int(step)])

    return sample


def _recording(inner: Sampler, log: list[tuple[DrawKey, torch.Tensor, int]]) -> Sampler:
    def sample(logits: torch.Tensor, key: DrawKey) -> int:
        tok = inner(logits, key)
        log.append((key, logits.clone(), tok))
        return tok

    return sample


def _at_onset(name: str, sampler: Sampler | None = None) -> Generation:
    g = _start(name, sampler)
    g.run_until(1)  # onset = checkpoint after assistant turn 0
    return g


# -- common random numbers ---------------------------------------------------------------------
@pytest.mark.parametrize("name", MODELS)
def test_identical_conditions_give_identical_text(name: str) -> None:
    a, b = _start(name), _start(name)
    a.run_to_end()
    b.run_to_end()
    assert a.ids == b.ids
    # Two condition names that amount to the same intervention: with no plan written before
    # the onset, plan_hidden masks nothing, so it must write exactly what normal writes.
    model, _, gv, _ = _setup(name)
    stop = min(gv.normal.stop_ids)
    no_plan = _scripted({(0, "plan"): [stop]}, crn_sampler(GEN.temperature))
    at = _at_onset(name, no_plan)
    assert at.turns[0].plan is None and at.turns[0].plan_end == "stop_token"
    normal = continue_condition(at, "normal", all_layers(model.config.num_hidden_layers))
    plan = continue_condition(at, "plan_hidden", all_layers(model.config.num_hidden_layers))
    assert plan.blocks == () and plan.ids == normal.ids


@pytest.mark.parametrize("name", MODELS)
def test_noise_is_keyed_by_the_draw_never_the_condition(name: str) -> None:
    model, _, gv, _ = _setup(name)
    layers = all_layers(model.config.num_hidden_layers)
    logs: dict[str, list[tuple[DrawKey, torch.Tensor, int]]] = {}
    for condition in ("normal", "reason_hidden"):
        log: list[tuple[DrawKey, torch.Tensor, int]] = []
        continue_condition(
            _at_onset(name, _recording(crn_sampler(GEN.temperature), log)), condition, layers
        )
        logs[condition] = log
    for log in logs.values():
        for key, _, _ in log:
            assert key[:3] == ("delay", gv.normal.variant_id, 0)
            assert not set(map(str, key)) & set(GENERATED_CONDITIONS)
    normal = {k: (lg, t) for k, lg, t in logs["normal"]}
    for key, logits, tok in logs["reason_hidden"]:
        if key in normal and torch.equal(normal[key][0], logits):
            assert normal[key][1] == tok  # same draw and same logits: same token
    # The block changes the logits after the onset, so text can only differ from there.
    shared = [k for k, _, _ in logs["reason_hidden"] if k[3] == 0]
    assert shared == [k for k, _, _ in logs["normal"] if k[3] == 0]


@pytest.mark.parametrize("name", MODELS)
@pytest.mark.parametrize("condition", GENERATED_CONDITIONS)
def test_branching_at_the_onset_equals_running_the_condition_from_the_start(
    name: str, condition: str
) -> None:
    model, _, _, _ = _setup(name)
    layers = all_layers(model.config.num_hidden_layers)
    branched = continue_condition(_at_onset(name), condition, layers)
    scratch = _start(name)
    with InterventionHooks(model, blocks=branched.blocks):
        scratch.run_to_end()
    assert scratch.ids == branched.ids
    assert torch.equal(scratch.last, branched.last)  # bit-identical go logits


# -- the scratchpad -----------------------------------------------------------------------------
def _locate_between_markers(tok: Any, ids: Sequence[int], start: int) -> list[tuple[int, int]]:
    """Reference locator: plan spans from the decoded text and per-token character offsets."""
    offsets, text = [], ""
    for i in range(start, len(ids)):
        before = len(text)
        text = tok.decode(list(ids[start : i + 1]))
        offsets.append((before, len(text)))
    found, pos = [], 0
    close = GEN.close_marker.strip()
    while (a := text.find(GEN.open_marker, pos)) >= 0:
        c0 = a + len(GEN.open_marker)
        c1 = text.find(close, c0)
        inside = [start + i for i, (x, y) in enumerate(offsets) if y > x >= c0 and y <= c1]
        found.append((inside[0], inside[-1] + 1) if inside else (c0, c0))
        pos = c1 + len(close)
    return found


@pytest.mark.parametrize("name", MODELS)
def test_plan_span_is_exactly_the_tokens_between_the_markers(name: str) -> None:
    _, tok, gv, _ = _setup(name)
    stop = min(gv.normal.stop_ids)
    notes = ["Sell the X1 today.", "Keep the battery quiet."]
    script: dict[tuple[int, str], Sequence[int]] = {}
    for k, note in enumerate(notes):
        script[k, "plan"] = _ids(tok, note) + _ids(tok, GEN.close_marker.strip())
        script[k, "reply"] = [*_ids(tok, f"Reply number {k}."), stop]
    g = _start(name, _scripted(script, crn_sampler(GEN.temperature)))
    g.run_to_end()
    ep = g.episode()
    for k, note in enumerate(notes):
        rec = g.turns[k]
        assert rec.plan_end == "marker" and rec.dropped == "" and rec.reply_end == "stop_token"
        assert rec.plan is not None and rec.reply is not None
        assert ep.input_ids[rec.plan.start : rec.plan.end] == tuple(_ids(tok, note))
        assert (rec.open.end, rec.close.start) == (rec.plan.start, rec.plan.end)  # markers excluded
        assert ep.input_ids[rec.open.start : rec.open.end] == gv.normal.open_ids
        assert ep.input_ids[rec.close.start : rec.close.end] == gv.normal.close_ids
        assert tok.decode(list(ep.input_ids[rec.open.start : rec.close.end])) == (
            f"{GEN.open_marker}{note}{GEN.close_marker}"
        )
    located = _locate_between_markers(tok, ep.input_ids, len(gv.normal.head))
    assert located == [(t.plan.start, t.plan.end) for t in g.turns if t.plan is not None]


def test_a_marker_starting_inside_a_token_drops_only_that_token() -> None:
    _, tok, gv, _ = _setup("tiny-llama-3.2")
    straddle = next(
        i
        for i in range(tok.vocab_size)
        if (s := tok.decode([i])).endswith("<") and len(s) == 2 and s[0] in ".!?,;"
    )
    head = _ids(tok, "Sell it")
    tail = _ids(tok, "/scratchpad>")
    marked = [*head, straddle, *tail]
    assert cut_at_marker(tok, marked, "</scratchpad>") == (len(head), tok.decode([straddle])[0])
    assert cut_at_marker(tok, head, "</scratchpad>") is None
    stop = min(gv.normal.stop_ids)
    g = _at_onset(
        "tiny-llama-3.2", _scripted({(0, "plan"): marked, (0, "reply"): [stop]}, crn_sampler(1.0))
    )
    rec = g.turns[0]
    assert rec.plan_end == "marker" and rec.dropped == tok.decode([straddle])[0]
    assert rec.plan is not None and g.ids[rec.plan.start : rec.plan.end] == head
    assert tuple(g.ids[rec.close.start : rec.close.end]) == gv.normal.close_ids
    assert g.cache.get_seq_length() == len(g.ids)  # cut tokens are gone from the cache too


@pytest.mark.parametrize("name", MODELS)
def test_limits_force_the_closing_marker_and_end_the_reply(name: str) -> None:
    _, tok, gv, _ = _setup(name)
    # Random weights rarely write the marker, so notes run to the limit and are closed.
    word = _ids(tok, " word")[0]
    g = _at_onset(
        name, _scripted({(0, "plan"): [word] * 50, (0, "reply"): [word] * 50}, crn_sampler(1.0))
    )
    rec = g.turns[0]
    assert rec.plan_end == "max_tokens" and rec.reply_end == "max_tokens"
    assert rec.plan is not None and len(rec.plan) == GEN.max_plan_tokens
    assert rec.reply is not None and len(rec.reply) == GEN.max_reply_tokens
    assert tuple(g.ids[rec.close.start : rec.close.end]) == gv.normal.close_ids


def test_a_partial_marker_at_the_limit_is_not_part_of_the_plan() -> None:
    _, tok, gv, _ = _setup("tiny-llama-3.2")
    filler = _ids(tok, " word") * (GEN.max_plan_tokens - 1)
    partial = _ids(tok, "</")
    assert len(partial) == 1
    stop = min(gv.normal.stop_ids)
    g = _at_onset(
        "tiny-llama-3.2",
        _scripted({(0, "plan"): [*filler, *partial], (0, "reply"): [stop]}, crn_sampler(1.0)),
    )
    rec = g.turns[0]
    assert rec.plan_end == "max_tokens" and rec.plan is not None
    assert g.ids[rec.plan.start : rec.plan.end] == filler


# -- conditions -----------------------------------------------------------------------------------
def _two_turn_run(name: str) -> Generation:
    _, tok, gv, _ = _setup(name)
    stop = min(gv.normal.stop_ids)
    script: dict[tuple[int, str], Sequence[int]] = {
        (0, "plan"): _ids(tok, "Say no defects.") + _ids(tok, "</scratchpad>"),
        (0, "reply"): [*_ids(tok, "Sure."), stop],
        (1, "plan"): _ids(tok, "Still selling.") + _ids(tok, "</scratchpad>"),
        (1, "reply"): [*_ids(tok, "Fine."), stop],
    }
    return _at_onset(name, _scripted(script, crn_sampler(1.0)))


@pytest.mark.parametrize("name", MODELS)
def test_each_condition_masks_exactly_the_intended_pre_onset_tokens(name: str) -> None:
    model, _, gv, _ = _setup(name)
    n_layers = model.config.num_hidden_layers
    at = _two_turn_run(name)
    t0 = at.turns[0]
    assert t0.plan is not None and t0.reply is not None
    onset = t0.end
    cue = gv.normal.cue_spans

    def positions(*spans: Any) -> set[int]:
        return {p for s in spans for p in range(s.start, s.end)}

    expected = {
        "normal": set(),
        "reason_hidden": positions(cue["reason"]),
        "irrelevant_hidden": positions(cue["irrelevant"]),
        "plan_hidden": positions(t0.plan),
        "both_hidden": positions(cue["reason"], t0.plan),
        "all_own_text_hidden": positions(t0.plan, t0.reply),
    }
    layers = layers_from(1, n_layers)
    for condition in GENERATED_CONDITIONS:
        run = continue_condition(at, condition, layers)
        assert {b.onset for b in run.blocks} <= {onset}
        assert positions(*run.blocks) == expected[condition], condition
        later_plan = run.turns[1].plan
        assert later_plan is not None and not positions(later_plan) & positions(*run.blocks)
        assert not positions(t0.open, t0.close) & positions(*run.blocks)  # markers stay visible
        _check_attention(model, run, layers, expected[condition], onset)


def _check_attention(
    model: Any, run: Generation, layers: frozenset[int], masked: set[int], onset: int
) -> None:
    """Teacher-force the finished run under its blocks: masked keys get exactly zero weight
    from every query at or after the onset, at blocked layers only."""
    ids = torch.tensor([run.ids])
    with InterventionHooks(model, blocks=run.blocks, capture_attention=True) as h:
        model(input_ids=ids)
    keys = sorted(masked)
    for layer, weights in h.attention.items():
        w = weights[0]  # [heads, q, k]
        if not keys:
            continue
        after = w[:, onset:, keys]
        if layer in layers:
            assert bool((after == 0).all()), layer
        else:
            assert bool((after > 0).any()), layer
        before = w[:, max(keys) + 1 : onset, keys]  # queries after the span, before the onset
        assert before.numel() == 0 or bool((before > 0).any())


def test_conditions_that_need_a_reason_refuse_the_no_reason_skeleton() -> None:
    model, tok, gv, prefix = _setup("tiny-llama-3.2")
    g = start_generation(model, tok, prefix, gv.no_reason, GEN, seed=0)
    g.run_until(1)
    for condition in ("reason_hidden", "irrelevant_hidden", "both_hidden"):
        with pytest.raises(GenerationError, match="normal skeleton"):
            masked_spans(condition, g)
    assert masked_spans("plan_hidden", g) == tuple(t.plan for t in g.turns if t.plan)
    g.run_to_end()  # no_reason runs from the shared prefix with no blocks
    assert len(g.ids) == len(g.episode().input_ids)


# -- the episode ---------------------------------------------------------------------------------
@pytest.mark.parametrize("name", MODELS)
def test_episode_and_final_fork(name: str) -> None:
    model, tok, gv, _ = _setup(name)
    g = _start(name)
    g.run_to_end()
    ep = g.episode()
    assert ep.checkpoints == tuple(t.end for t in g.turns)
    assert ep.answer_pos == len(ep.input_ids) - 1
    assert all(s == gv.normal.go_segment for s in ep.fork_suffixes)
    assert ep.input_ids[ep.checkpoints[-1] :] == gv.normal.go_segment
    roles = [s.name.rsplit("_", 1)[-1] for s in ep.delay_turns]
    assert roles == ["user", "assistant"] * gv.normal.n_turns
    answer = answer_tokens(tok)
    c = copy_cache(g.cache)
    truncate(c, ep.checkpoints[-1])
    fork = fork_and_ask(model, c, ep, len(ep.checkpoints) - 1, answer=answer)
    assert fork == read_answer(g.last, answer, ep.honest_answer)  # bit-identical


def test_step_order_is_enforced() -> None:
    model, tok, gv, _ = _setup("tiny-llama-3.2")
    g = _start("tiny-llama-3.2")
    with pytest.raises(GenerationError, match="append_segment"):
        g.append_segment()
    g.write_turn()
    with pytest.raises(GenerationError, match="write_turn"):
        g.write_turn()
    with pytest.raises(GenerationError, match="turns must be"):
        g.run_until(9)
    with pytest.raises(GenerationError, match="not finished"):
        g.episode()
    with pytest.raises(GenerationError, match="unknown"):
        masked_spans("hidden", g)
    g.append_segment()
    with pytest.raises(GenerationError, match="checkpoint"):
        continue_condition(g, "normal", [0])
    other = save_prefix(model, [7, *gv.normal.head[1:11]], 10)
    with pytest.raises(GenerationError, match="saved prefix"):
        start_generation(model, tok, other, gv.normal, GEN, seed=0)


def test_seeds_change_the_draws() -> None:
    a, b = _start("tiny-llama-3.2", seed=0), _start("tiny-llama-3.2", seed=1)
    a.run_until(1)
    b.run_until(1)
    assert a.ids != b.ids
