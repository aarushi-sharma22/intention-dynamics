"""Part 2's free choice (`src/intention/lm/free_choice.py`, D-460), on a tiny random Gemma 2 and on
made-up choices with known answers."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
import torch
from transformers import Gemma2Config, Gemma2ForCausalLM

from intention.lm import free_choice as fc


class Letters:
    """A tokenizer whose token k is the word made of k letters, with a space in front."""

    pad_token_id = 0

    def __call__(self, text: str, add_special_tokens: bool = False) -> dict[str, list[int]]:
        return {"input_ids": [len(w) for w in text.split()]}

    def decode(self, ids: list[int]) -> str:
        return "".join(" " + "a" * int(i) if i % 7 else "." for i in ids)


@pytest.fixture(scope="module")
def tiny() -> Any:
    torch.manual_seed(0)
    cfg = Gemma2Config(vocab_size=30, hidden_size=32, intermediate_size=64, num_hidden_layers=3,
                       num_attention_heads=4, num_key_value_heads=2, head_dim=8)  # fmt: skip
    cfg._attn_implementation = "eager"
    model: Any = Gemma2ForCausalLM(cfg)  # type: ignore[no-untyped-call]
    return model.eval()


def test_the_text_is_cut_after_its_last_full_word() -> None:
    steps = ["The", "The sea", "The sea,", "The sea, gr", "The sea, grey", "The sea, grey and"]
    assert fc.cut_at(steps[:5], 3) is None
    assert fc.cut_at(steps, 3) == 5
    assert fc.cut_at(steps, 2) == 3


def test_a_family_is_kept_out_whole() -> None:
    class Tok:
        def __call__(self, text: str, add_special_tokens: bool = False) -> dict[str, list[int]]:
            return {"input_ids": {"red": [5], " red": [6]}.get(text, [7, 8, 9])}

    b = fc.ban(Tok(), ["red"])
    assert b.single == [5, 6]
    assert b.now([1, 7, 8]) == [5, 6, 9]
    assert b.now([7, 1, 8]) == [5, 6]


def test_writing_in_a_batch_gives_what_writing_alone_gives(tiny: Any) -> None:
    tok, prompts = Letters(), [[3, 4, 5], [2, 3, 4, 5, 6, 8], [9, 9]]
    bans = [fc.Ban([11]), fc.Ban([12]), fc.Ban([13])]
    args = {"never": [0, 1], "n_words": 4, "limit": 40}
    together = fc.write(tiny, tok, prompts, bans, **args)  # type: ignore[arg-type]
    alone = [fc.write(tiny, tok, [p], [b], **args)[0]  # type: ignore[arg-type]
             for p, b in zip(prompts, bans, strict=True)]  # fmt: skip
    assert together == alone
    assert all(t is not None and 0 not in t and 1 not in t for t in together)
    free = fc.write(tiny, tok, prompts, [fc.Ban()] * 3, **args)[0]  # type: ignore[arg-type]
    assert free is not None
    other = fc.write(tiny, tok, prompts[:1], [fc.Ban([free[0]])], **args)[0]  # type: ignore[arg-type]
    assert other is not None
    assert free[0] not in other


def test_cells_need_both_choices_and_a_fixed_taste_scores_one_half() -> None:
    cell = np.repeat(np.arange(40), 40)
    pair = cell // 2
    first = np.tile(np.arange(40) < 34, 40)
    first[cell == 3] = True
    cells = fc.kept_cells(first, cell)
    assert 3 not in cells
    assert len(cells) == 39
    always = first.astype(float)  # a guess of the first word every time
    assert fc.balanced(always, first, cell, pair, cells) == pytest.approx(0.5)
    assert fc.balanced(np.ones(1600), first, cell, pair, cells) == pytest.approx(1.0)


def test_the_classifier_finds_a_word_that_gives_the_choice_away() -> None:
    rng = np.random.default_rng(0)
    pair, template = np.repeat(np.arange(20), 80), np.tile(np.arange(4), 400)
    first = rng.random(1600) < 0.5
    plain = [" ".join(rng.choice(["sea", "tree", "bread", "road", "cup", "hat"], 4))
             for _ in first]  # fmt: skip
    cell = pair * 2 + np.tile(np.repeat([0, 1], 4), 200)
    cells = fc.kept_cells(first, cell)
    none = fc.guess_from_words(plain, first, pair, template)
    assert fc.no_leak(fc.balanced(none, first, cell, pair, cells))
    told = [t + (" moon" if f else " sun") for t, f in zip(plain, first, strict=True)]
    some = fc.guess_from_words(told, first, pair, template)
    per = fc.balanced(some, first, cell, pair, cells)
    assert per.mean() > 0.95
    assert not fc.no_leak(per)


def test_the_leak_check_loses_its_power_when_one_word_is_rare() -> None:
    cell = np.repeat(np.arange(40), 40)
    even, rare = np.tile(np.arange(40) < 20, 40), np.tile(np.arange(40) < 35, 40)
    rng = np.random.default_rng(0)
    for first, low, high in ((even, 0.9, 1.0), (rare, 0.0, 0.8)):
        got = fc.no_leak_power(first, cell, cell // 2, list(range(40)), rng, draws=200)
        assert low <= got <= high


def test_a_word_is_found_in_pieces_and_not_inside_other_words() -> None:
    find = fc.pieces(["blue", "slow"])
    for text in ("The word is **blu**e", "b l u e", "it went s-l-o-w", "Blue sky"):
        assert find.search(text), text
    for text in ("bluebird", "was low", "is low", "the glue", "slowly"):
        assert not find.search(text), text


class Spelled(Letters):
    """Token k writes k letters a, and token 15 writes the letter b, so that 1 + 15 + 1 is aba."""

    def decode(self, ids: list[int]) -> str:
        return "".join("b" if i == 15 else (" " + "a" * int(i) if i % 7 else ".") for i in ids)


def test_a_token_that_would_complete_a_word_is_passed_over(tiny: Any) -> None:
    tok, prompt = Spelled(), [[3, 4, 5]]
    args = {"never": [0], "n_words": 4, "limit": 40}
    free = fc.write(tiny, tok, prompt, [fc.Ban()], **args)[0]  # type: ignore[arg-type]
    assert free is not None
    word = tok.decode(free).split()[0]
    passed: list[int] = []
    kept = fc.write(tiny, tok, prompt, [fc.Ban()], [0], 4, 40, keep_out=[fc.pieces([word])],
                    passed=passed)[0]  # fmt: skip
    assert kept is not None
    assert not fc.pieces([word]).search(tok.decode(kept))
    assert passed


def test_no_more_than_six_tokens_in_a_row_lack_a_letter(tiny: Any) -> None:
    tok = Letters()
    letter = np.array([bool(i % 7) for i in range(30)])
    v = fc.Vocab([], np.flatnonzero(~letter).tolist(), letter)
    rows = [[3, 4, 5], [9, 9], [2, 8]]
    bans = [fc.Ban([i for i in range(30) if i % 7 and i != 1]) for _ in rows]
    got = fc.write(tiny, tok, rows, bans, [0], 3, 60, vocab_=v)
    for g in got:
        assert g is not None
        run = 0
        for t in g:
            run = 0 if letter[t] else run + 1
            assert run <= fc.MOST_WITHOUT_LETTER


def _choices(gap: float, seed: int = 0) -> tuple[Any, ...]:
    """20 pairs, two orders, 40 passages over four templates, and a reading at three layers whose
    second layer sets the two choices ``gap`` noise units apart."""
    rng = np.random.default_rng(seed)
    cell = np.repeat(np.arange(40), 40)
    template = np.tile(np.arange(4), 400)
    first = rng.random(1600) < 0.5
    reading = rng.standard_normal((1600, 3)) + 5.0 * cell[:, None]
    reading[:, 1] += np.where(first, 0.5, -0.5) * gap
    return reading, first, cell, template, cell // 2, list(range(40))


def _early(gap: float, sizes: tuple[float, ...]) -> dict[str, Any]:
    reading, first, cell, template, pair, cells = _choices(gap)
    rng = np.random.default_rng(1)
    return fc.early(
        reading, first, cell, template, pair, cells, rng, draws=40, plants=10, sizes=sizes
    )


def test_the_early_reading_finds_the_choice_and_its_layer() -> None:
    got = _early(1.5, (0.1, 1.0))
    assert got["layer"] == 1
    assert got["passes"]
    assert abs(got["rate"] - 0.77) < 0.03  # the rate of two unit normals 1.5 apart
    assert abs(got["separation"] - 1.5) < 0.15
    assert got["bound"] == 1.0


def test_the_early_reading_does_not_pass_where_there_is_no_choice_to_read() -> None:
    got = _early(0.0, (1.0,))
    assert not got["passes"]
    assert got["over_half"][0] < 0.10


def test_the_early_reading_calls_nothing_from_a_taste_for_one_word() -> None:
    reading, first, cell, template, _pair, _cells = _choices(0.0)
    first[:] = template == 0
    hit = fc.called(reading, first, cell, template)
    assert np.isnan(hit[template == 0]).all()  # the other templates lack the first word
    assert not np.isnan(hit[template == 1]).any()
