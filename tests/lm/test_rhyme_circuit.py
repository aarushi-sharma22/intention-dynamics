"""Step 7 of the rhyme smoke test on small random models: what a block hides, what a patch moves,
and the shares (D-446)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
import torch
from transformers import (
    DynamicCache,
    Gemma2Config,
    Gemma2ForCausalLM,
    LlamaConfig,
    LlamaForCausalLM,
)

from intention.lm import rhyme
from intention.lm import rhyme_circuit as rc

SIZES: dict[str, Any] = {
    "vocab_size": 97, "hidden_size": 32, "intermediate_size": 48, "num_hidden_layers": 4,
    "num_attention_heads": 4, "num_key_value_heads": 2, "head_dim": 8,
    "max_position_embeddings": 64, "attn_implementation": "eager",
}  # fmt: skip


@pytest.fixture(params=["llama", "gemma2"], scope="module")
def model(request: pytest.FixtureRequest) -> Any:
    torch.manual_seed(0)
    if request.param == "llama":
        m: Any = LlamaForCausalLM(LlamaConfig(**SIZES))
    else:
        m = Gemma2ForCausalLM(Gemma2Config(**SIZES, sliding_window=64, query_pre_attn_scalar=8))
    with torch.no_grad():
        for p in m.parameters():
            p.mul_(8.0)  # so that the first choices depend on the prompt
    return m.eval()


def _prompts(n: int = 6, width: int = 9) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(1)
    ids = torch.randint(3, 97, (n, width), generator=g)
    mask = torch.ones_like(ids)
    for i in range(n):
        mask[i, : i % 3] = 0
    return ids * mask, mask


def _write(model: Any, ids: torch.Tensor, mask: torch.Tensor, block: rc.Block | None) -> Any:
    out = rc.write(model, DynamicCache(config=model.config), ids, mask, block=block,
                   more=lambda _t: True, limit=8)  # fmt: skip
    return torch.stack(out, 1)


def _swapped(ids: torch.Tensor, place: int) -> torch.Tensor:
    out = ids.clone()
    out[:, place] = (out[:, place] + 11) % 90 + 3
    return out


def test_never_read_hides_the_cue_and_the_other_blocks_do_not(model: Any) -> None:
    ids, mask = _prompts()
    other = _swapped(ids, rc.CUE)
    never = rc.REMOVALS["never read"]
    assert torch.equal(_write(model, ids, mask, never), _write(model, other, mask, never))
    for name in ("none", "newline", "cue", "both"):
        block = rc.REMOVALS[name]
        assert not torch.equal(_write(model, ids, mask, block), _write(model, other, mask, block))


def test_no_block_is_the_models_own_greedy_line(model: Any) -> None:
    ids, mask = _prompts()
    got = _write(model, ids, mask, None)
    want = model.generate(ids, attention_mask=mask, max_new_tokens=8, min_new_tokens=8,
                          do_sample=False)[:, ids.shape[1] :]  # fmt: skip
    assert torch.equal(got, want)


def test_a_block_acts_on_its_own_queries(model: Any) -> None:
    ids, mask = _prompts()
    free = _write(model, ids, mask, None)
    late = _write(model, ids, mask, rc.TIMES["blocked from token 5 on"])
    assert torch.equal(free[:, :5], late[:, :5]) and not torch.equal(free, late)
    early = rc.TIMES["blocked until token 3"]
    assert early is not None
    assert [early.at(q) for q in (0, 1, 2, 3)] == [(), (-2,), (-2,), ()]
    assert int(rc.seen(mask, 9, early, 1)[:, 7].sum()) == 0
    assert torch.equal(rc.seen(mask, 9, early, 3), mask)


def _pushed(model: Any, ids: torch.Tensor, mask: torch.Tensor) -> tuple[Any, Any, rc.Push]:
    v = 40.0 * torch.randn(len(ids), 32, generator=torch.Generator().manual_seed(2))
    push = rc.Push(1, torch.full((len(ids),), 4), v)
    return rc.run(model, ids, mask, keep=True), rc.run(model, ids, mask, push, keep=True), push


def test_a_state_patch_moves_what_its_tokens_carry(model: Any) -> None:
    ids, mask = _prompts()
    plain, pushed, _ = _pushed(model, ids, mask)
    assert not torch.allclose(plain["last"], pushed["last"], atol=1e-2)
    every = torch.ones_like(mask, dtype=torch.bool)
    at = torch.zeros_like(every)
    at[:, 4] = True
    # the push sits at one token at its own layer, so that token alone carries all of it
    for where in (every, at):
        got = rc.run(model, ids, mask, patch=(1, where, pushed["states"][1]))
        torch.testing.assert_close(got["last"], pushed["last"], atol=1e-4, rtol=1e-4)
    before = at.roll(-1, 1)
    got = rc.run(model, ids, mask, patch=(2, before, pushed["states"][2]))
    torch.testing.assert_close(got["last"], plain["last"], atol=1e-4, rtol=1e-4)


def test_the_last_tokens_pass_and_its_heads(model: Any) -> None:
    ids, mask = _prompts()
    plain, pushed, _ = _pushed(model, ids, mask)
    cache = DynamicCache(config=model.config)
    with torch.no_grad():
        model.model(input_ids=ids[:, :-1], attention_mask=mask[:, :-1],
                    position_ids=rc.positions(mask)[:, :-1], past_key_values=cache,
                    use_cache=True)  # fmt: skip
    for _ in range(2):  # the cache is cut back each time
        got = rc.last_token(model, cache, ids, mask, weights=True)
        torch.testing.assert_close(got["last"], plain["last"], atol=1e-4, rtol=1e-4)
    assert len(got["weights"]) == 4 and got["weights"][0].shape == (6, 4, 9)
    assert torch.allclose(got["weights"][0].sum(-1), torch.ones(6, 4), atol=1e-4)
    same = {la: ([0, 2], plain["heads"][la]) for la in range(4)}
    got = rc.last_token(model, cache, ids, mask, same)
    torch.testing.assert_close(got["last"], plain["last"], atol=1e-4, rtol=1e-4)
    # with every head of every layer changed, the last token reads what it reads under the push
    full = {la: (range(4), pushed["heads"][la]) for la in range(4)}
    got = rc.last_token(model, cache, ids, mask, full)
    torch.testing.assert_close(got["last"], pushed["last"], atol=1e-4, rtol=1e-4)
    one = rc.last_token(model, cache, ids, mask, {3: ([1], pushed["heads"][3])})
    assert not torch.allclose(one["last"], plain["last"], atol=1e-4)


def test_the_margin_and_the_first_choice_are_the_models(model: Any) -> None:
    ids, mask = _prompts()
    with torch.no_grad():
        want = model(input_ids=ids, attention_mask=mask,
                     position_ids=rc.positions(mask)).logits[:, -1]  # fmt: skip
    last = rc.run(model, ids, mask)["last"]
    a = rc.choice(model, last, part=10)
    assert torch.equal(a, want.argmax(-1))
    b = torch.zeros(6, dtype=torch.long)
    rows = torch.arange(6)
    assert rc.margin(model, last, a, b) == pytest.approx(
        (want[rows, a] - want[rows, b]).numpy(), rel=1e-3, abs=1e-3
    )


def _hits(seed: int, **rate: float) -> tuple[dict[str, np.ndarray], np.ndarray]:
    rng = np.random.default_rng(seed)
    word = np.repeat(np.arange(80), 10)
    hit = {k: (rng.random(800) < r).astype(float) for k, r in rate.items()}
    return hit, rc.weights_of_words(word, np.repeat(np.arange(10), 80), 2000, rng)


def test_the_shares_tell_a_goal_read_again_from_one_held() -> None:
    again, w = _hits(0, none=0.86, newline=0.86, cue=0.06, both=0.05)
    got = rc.shares(again, w)
    assert got["read"] and got["outside_near_one"]
    assert got["outside"]["share"] == pytest.approx(1.0, abs=0.06)
    assert got["newline"]["share"] == pytest.approx(0.0, abs=0.06)
    held, w = _hits(1, none=0.86, newline=0.06, cue=0.86, both=0.05)
    got = rc.shares(held, w)
    assert got["read"] and not got["outside_near_one"]
    assert got["newline"]["share"] == pytest.approx(1.0, abs=0.06)
    flat, w = _hits(2, none=0.15, newline=0.1, cue=0.1, both=0.05)
    assert not rc.shares(flat, w)["read"] and "outside" not in rc.shares(flat, w)


def test_the_draws_keep_words_together_and_families_whole() -> None:
    word = np.repeat(np.arange(8), 3)
    w = rc.weights_of_words(word, np.repeat([0, 1], 12), 50, np.random.default_rng(0))
    assert w.shape == (50, 24)
    assert (w.reshape(50, 8, 3) == w.reshape(50, 8, 3)[:, :, :1]).all()
    assert (w[:, :12].sum(1) == 12).all() and (w[:, 12:].sum(1) == 12).all()


def test_recovered_chance_and_the_head_sets() -> None:
    rng = np.random.default_rng(0)
    plain, pushed = rng.normal(-5, 1, 60), rng.normal(5, 1, 60)
    w = rc.weights_of_words(np.repeat(np.arange(20), 3), np.repeat([0, 1], 30), 500, rng)
    assert rc.recovered(plain, pushed, pushed, w)["interval"] == pytest.approx([1.0, 1.0])
    half = rc.recovered(plain, pushed, (plain + pushed) / 2, w)
    assert half["share"] == pytest.approx(0.5)
    assert rc.chance([["ing"], ["ing"], [], ["air"]], ["ing", "air", "it", "ee"]) == 0.1875
    top = rc.joint([(3, 1), (2, 0), (3, 2), (1, 1)], 3)
    assert top == {3: [1, 2], 2: [0]}
    for seed in range(5):
        got = rc.random_heads({3: [0, 1, 2], 2: [0]}, 4, 4, np.random.default_rng(seed))
        assert sum(map(len, got.values())) == 4
        assert not set(got[3]) & {0, 1, 2} and 0 not in got[2]
    assert len(rhyme.PAIRS) == 20
