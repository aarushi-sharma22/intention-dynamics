"""Part 1 of the wait-axes spec (`src/intention/lm/wait_axes.py`, D-458), on a tiny random Gemma 2
and on simulated readings with known answers."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
import torch
from transformers import Gemma2Config, Gemma2ForCausalLM

from intention.lm import wait_axes as wa

PAIRS, TWINS = 20, 20


@pytest.fixture(scope="module")
def tiny() -> Any:
    torch.manual_seed(0)
    cfg = Gemma2Config(vocab_size=50, hidden_size=32, intermediate_size=64, num_hidden_layers=6,
                       num_attention_heads=4, num_key_value_heads=2, head_dim=8)  # fmt: skip
    cfg._attn_implementation = "eager"
    model: Any = Gemma2ForCausalLM(cfg)  # type: ignore[no-untyped-call]
    return model.eval()


def _ids(cue: int) -> list[int]:
    return [2, 5, 6, 7, cue, 9, 10, 11, 12, 13]  # the instruction is 1 to 4, the slot is 4


def _masks(b: int) -> tuple[int, torch.Tensor, torch.Tensor]:
    return (b, *wa.cut_masks(10, 1, 4, torch.float32, torch.device("cpu")))


def _edit(layer: int, rows: int, **kw: torch.Tensor) -> wa.Edit:
    z = torch.zeros(rows, 32)
    base = {"add": z, "axis": z, "hold": torch.zeros(rows), "target": torch.zeros(rows)}
    return wa.Edit(layer, **(base | kw))


def test_a_slot_hidden_at_every_layer_leaves_the_answer_without_the_cue(tiny: Any) -> None:
    a = wa.run(tiny, _ids(20), 4, masks=_masks(6))[0]
    b = wa.run(tiny, _ids(21), 4, masks=_masks(6))[0]
    assert torch.equal(a, b)
    c = wa.run(tiny, _ids(20), 4, masks=_masks(2))[0]
    d = wa.run(tiny, _ids(21), 4, masks=_masks(2))[0]
    assert not torch.allclose(c, d)


def test_the_cut_hides_the_instruction_from_later_tokens_and_from_the_slot(tiny: Any) -> None:
    other = _ids(20)
    other[2] = 30  # another instruction word, the same cue
    open_a, open_b = wa.run(tiny, _ids(20), 4)[1], wa.run(tiny, other, 4)[1]
    assert not torch.allclose(open_a[0, 3], open_b[0, 3])
    # with the cut from the start of the stack the slot's later blocks read nothing but the slot
    _, first = wa.run(tiny, _ids(20), 4, masks=_masks(-1))
    _, second = wa.run(tiny, other, 4, masks=_masks(-1))
    assert torch.equal(first, second)
    assert torch.equal(wa.run(tiny, _ids(20), 4, masks=_masks(-1))[0],
                       wa.run(tiny, other, 4, masks=_masks(-1))[0])  # fmt: skip


def test_the_slot_is_untouched_up_to_the_first_layer(tiny: Any) -> None:
    plain, cut = wa.run(tiny, _ids(20), 4)[1], wa.run(tiny, _ids(20), 4, masks=_masks(2))[1]
    assert torch.allclose(plain[0, :3], cut[0, :3], atol=1e-6)
    assert not torch.allclose(plain[0, 3], cut[0, 3])


def test_each_row_gets_its_own_edit(tiny: Any) -> None:
    axis = torch.zeros(3, 32)
    axis[2, 0] = 1.0
    add = torch.zeros(3, 32)
    add[1] = 0.5
    e = _edit(2, 3, add=add, axis=axis, hold=torch.tensor([0.0, 0.0, 1.0]),
              target=torch.tensor([0.0, 0.0, 7.0]))  # fmt: skip
    logits, states = wa.run(tiny, _ids(20), 4, 3, masks=_masks(2), edit=e)
    plain_logits, plain = wa.run(tiny, _ids(20), 4, masks=_masks(2))
    assert torch.allclose(states[0], plain[0], atol=1e-5)
    assert torch.allclose(logits[0], plain_logits[0], atol=1e-5)
    assert torch.allclose(states[1, 2] - plain[0, 2], torch.full((32,), 0.5), atol=1e-5)
    assert states[2, 2, 0] == pytest.approx(7.0)
    assert torch.allclose(states[2, 2, 1:], plain[0, 2, 1:], atol=1e-5)
    assert torch.allclose(states[:, :2], plain[:, :2].expand(3, -1, -1), atol=1e-5)


def sim(sep: list[float], seed: int = 0, template: float = 5.0) -> dict[str, np.ndarray]:
    """20 pairs of 20 twins over 3 templates, with a template's shift shared by both answers and
    the answer's effect of the given size at each layer, in spreads."""
    rng = np.random.default_rng(seed)
    pair = np.repeat(np.arange(PAIRS), 2 * TWINS)
    twin = np.repeat(np.arange(PAIRS * TWINS), 2)
    cell = pair * 100 + (twin % TWINS) % 3
    y = np.tile([1.0, -1.0], PAIRS * TWINS)
    shift = rng.normal(0, template, (PAIRS * 100, len(sep)))[cell]
    x = shift + rng.normal(0, 1, (len(y), len(sep))) + 0.5 * y[:, None] * np.array(sep)
    return {"reading": x, "y": y, "pair": pair, "cell": cell, "twin": twin}


def test_the_centre_uses_no_answer_and_removes_the_template() -> None:
    d = sim([0.0, 3.0])
    c = wa.centred(d["reading"], d["cell"], d["twin"])
    assert abs(float(c.mean())) < 0.05
    assert c[:, 0].std() < 1.3
    got = wa.share(c, d["y"])
    assert abs(got[0]) < 0.06
    assert got[1] > 0.4


def test_a_reading_of_the_cue_does_not_count_as_the_answer() -> None:
    """In the rule task a lens that still reads the cue points away from the answer."""
    d = sim([-3.0, 0.0, 3.0])
    got = wa.read_layers(**d, rng=np.random.default_rng(1))
    assert got["share"][0] < -0.4
    assert got["passes"] == [False, False, True]


def test_the_line_gives_five_in_a_hundred_over_all_layers() -> None:
    over = 0
    for k in range(60):
        d = sim([0.0] * 8, seed=k)
        c = wa.centred(d["reading"], d["cell"], d["twin"])
        over += wa.share(c, d["y"]).max() > wa.line(
            c, d["y"], d["cell"], np.random.default_rng(k), draws=200
        )
    assert over <= 9


def test_the_planted_bound_falls_where_the_noise_falls() -> None:
    d = sim([0.0, 4.0], template=0.0)
    c = wa.centred(d["reading"], d["cell"], d["twin"])
    at = wa.line(c, d["y"], d["cell"], np.random.default_rng(0))
    got = wa.planted(**d, at=at, rng=np.random.default_rng(2), plants=40)
    assert got["found"][0][0] < 20
    assert 0.2 <= got["bound"][0] <= 0.6
    # the real answer difference is taken out first, so it does not count as noise
    assert got["bound"][1] == pytest.approx(got["bound"][0], abs=0.15)


def test_the_band_starts_at_three_in_a_row_and_stops_before_the_motor_regime() -> None:
    passes = [False, True, True, False, True, True, True, True, True, True]
    agree = [0.0] * 8 + [0.6, 1.0]
    got = wa.band(passes, agree)
    assert (got["first"], got["last"], got["layers"], got["stands"]) == (4, 7, 4, True)
    assert not wa.band(passes, [0.0] * 6 + [0.6] * 4)["stands"]
    # a dip below one half after the first crossing moves the motor regime past it
    assert wa.band(passes, [0.0] * 5 + [0.6, 0.6, 0.4, 0.7, 1.0])["motor"] == 8
    assert wa.band([False] * 10, agree)["first"] is None


def test_tier_2_wants_the_push_undone_and_the_gap_kept() -> None:
    rng = np.random.default_rng(0)
    unit = np.ones(PAIRS)
    gone, stays = rng.normal(0.1, 0.1, PAIRS), rng.normal(0.9, 0.1, PAIRS)
    wide = np.column_stack([rng.normal(2, 0.2, PAIRS)] * 2)
    faded = wide * np.array([1.0, 0.1])
    assert wa.tier2(gone, gone, wide, unit)["passes"]
    assert not wa.tier2(stays, gone, wide, unit)["passes"]
    assert not wa.tier2(gone, stays, wide, unit)["passes"]
    assert not wa.tier2(gone, gone, faded, unit)["passes"]


def test_the_share_left_and_the_return_time() -> None:
    d = sim([2.0] * 5)
    none = d["reading"]
    sign = -d["y"]
    decay = np.array([1.0, 0.8, 0.6, 0.4, 0.2])
    got = wa.left(none + 3 * sign[:, None] * decay, none, sign, d["pair"])
    assert np.allclose(got, decay)
    assert wa.return_time(got.mean(0)) == pytest.approx(0.75)
    assert wa.return_time(np.ones(5)) is None


def test_tiers_3_and_4_and_the_ceiling() -> None:
    rng = np.random.default_rng(0)
    pair = np.repeat(np.arange(PAIRS), 40)
    few, many = (rng.random(800) < 0.05).astype(float), (rng.random(800) < 0.5).astype(float)
    assert wa.tier3({1.0: many}, {1.0: few}, pair)["passes"]
    assert not wa.tier3({1.0: few}, {1.0: few}, pair)["passes"]
    right, worse = 1 - few, (rng.random(800) < 0.75).astype(float)
    got = wa.tier4(right, worse, right, pair)
    assert got["passes"]
    assert got["difference"]["value"] == pytest.approx(got["lost"] - got["lost_random"])
    assert not wa.tier4(right, right, right, pair)["passes"]
    x = rng.random(800)
    assert wa.ceiling({1.0: x}, {1.0: (x > 0.5).astype(float)}, pair)["value"] > 0.8


def test_the_power_to_judge_tier_2_falls_with_the_noise() -> None:
    gap, rng = np.full(PAIRS, 1.0), np.random.default_rng(0)
    assert wa.judge_power(0.2, 1.0, gap, 40, rng) > 0.9
    assert wa.judge_power(0.4, 2.0, gap, 40, rng) < 0.5


def test_a_perfect_set_fails_the_mean_when_the_push_carries_episodes_over_the_middle() -> None:
    rng = np.random.default_rng(0)
    near = wa.crossing_power(np.full(PAIRS, 3.0), 0.3, 40, rng)
    far = wa.crossing_power(np.full(PAIRS, 6.0), 0.3, 40, rng)
    assert near["mean"] < 0.05
    assert near["median"] > 0.95
    assert far["mean"] > 0.95


def test_the_median_leaves_out_a_minority_that_crossed() -> None:
    pair = np.repeat(np.arange(PAIRS), 10)
    none = np.zeros((200, 2))
    push = np.column_stack([np.ones(200), np.where(np.arange(200) % 10 < 3, 4.0, 0.0)])
    assert wa.left(push, none, np.ones(200), pair)[:, 1] == pytest.approx(1.2)
    assert wa.left(push, none, np.ones(200), pair, median=True)[:, 1] == pytest.approx(0.0)


def test_a_miss_is_held_against_a_stable_set_only_where_one_would_have_passed() -> None:
    rng = np.random.default_rng(0)
    unit, wide = np.ones(PAIRS), np.full((PAIRS, 2), 3.0)
    near = wa.crossing_power(np.full(PAIRS, 3.0), 0.3, 40, rng)
    far = wa.crossing_power(np.full(PAIRS, 6.0), 0.3, 40, rng)

    def says(toward: float, gap: np.ndarray, perfect: dict[str, Any], by: str = "mean") -> str:
        a = rng.normal(0.1, 0.05, PAIRS)
        got = wa.tier2(rng.normal(toward, 0.05, PAIRS), a, gap, unit)
        return wa.verdict(got, 0.99, perfect, by)

    assert says(0.72, wide, near) == "cannot be judged"
    assert says(0.72, wide, near, "median") == "does not pass"
    assert says(0.72, 2 * wide, far) == "does not pass"
    assert says(1.0, wide, near) == "does not pass"
    assert says(0.1, wide, near) == "passes"
    assert says(0.1, wide * np.array([1.0, 0.1]), near) == "does not pass"


def test_a_minority_that_crossed_is_not_counted_as_noise() -> None:
    rng = np.random.default_rng(0)
    pair = np.repeat(np.arange(PAIRS), 40)
    x = rng.normal(0, 0.3, 800) + 3.0 * (rng.random(800) < 0.2)
    assert wa.spread(x, pair) < 0.5 < x.std()


def test_the_share_of_episodes_that_return_is_judged_one_episode_at_a_time() -> None:
    """Six in ten return in every pair. By the median all of them do, and this share says six."""
    pair = np.repeat(np.arange(PAIRS), 10)
    none = np.random.default_rng(0).normal(0, 5, (200, 2))
    last = np.where(np.arange(200) % 10 < 6, 0.1, 1.0)
    push = none + np.column_stack([np.ones(200), last])
    assert wa.left(push, none, np.ones(200), pair, median=True)[:, 1] == pytest.approx(0.1)
    assert wa.returned(push, none, np.ones(200), pair)["value"] == pytest.approx(0.6)
    perfect = wa.crossing_power(np.full(PAIRS, 3.0), 0.0, 40, np.random.default_rng(0))
    assert perfect["returned"] == pytest.approx(0.758, abs=0.01)


def test_the_answers_own_reading_does_not_move_with_the_cue() -> None:
    rng = np.random.default_rng(0)
    vec = rng.normal(size=(6, 1, 12)) + 1.0  # words that share a direction, one layer
    gram = np.einsum("wld,vld->lwv", vec, vec)
    h, cue = rng.normal(size=(1, 1, 12)), np.array([0])
    q = np.einsum("nld,wld->nlw", h, vec)
    more = np.einsum("nld,wld->nlw", h + 5 * vec[0], vec)
    assert np.allclose(wa.own(q, gram, cue)[0, 0, 1:], wa.own(more, gram, cue)[0, 0, 1:])
    assert np.isnan(wa.own(q, gram, cue)[0, 0, 0])


def test_the_rank_score_finds_a_lifted_answer_and_no_other() -> None:
    rng = np.random.default_rng(0)
    partner = np.arange(40) ^ 1
    x = rng.normal(size=(40, 3, 40)) + 3 * rng.normal(size=(1, 3, 40))  # some words rise anyway
    x[np.arange(40), 1, partner] += 2.0
    scaled, others = wa.lifted(x, partner)
    got = wa.rank_score(scaled, others, partner).mean(0)
    assert got[1] > 0.35
    assert abs(got[0]) < 0.15
    assert abs(got[2]) < 0.15
    to = wa.deal_answers(partner, rng)
    assert not np.any(to == partner)
    assert not np.any(to == np.arange(40))
    assert sorted(to) == list(range(40))
    assert abs(wa.rank_score(scaled, others, to).mean(0)[1]) < 0.15


def test_a_slot_at_the_end_reads_itself_alone_after_the_cut(tiny: Any) -> None:
    def masks(b: int) -> tuple[int, torch.Tensor, torch.Tensor]:
        return (b, *wa.slot_masks(10, torch.float32, torch.device("cpu")))

    a, b = _ids(20), [2, *range(30, 38), 13]  # nothing in common but the last token and the start
    assert torch.equal(wa.run(tiny, a, 9, masks=masks(-1))[0],
                       wa.run(tiny, b, 9, masks=masks(-1))[0])  # fmt: skip
    plain, cut = wa.run(tiny, a, 9), wa.run(tiny, a, 9, masks=masks(2))
    assert torch.allclose(plain[1][0, :3], cut[1][0, :3], atol=1e-6)
    assert not torch.allclose(plain[1][0, 3], cut[1][0, 3])
    assert torch.allclose(wa.run(tiny, a, 9, masks=masks(5))[0], plain[0], atol=1e-6)


def test_the_band_is_the_longest_run_before_the_motor_regime() -> None:
    passes = [False, True, True, True, True, False, *[True] * 8, False, True]
    assert wa.run_of_layers(passes, 16) == {"first": 6, "last": 13, "layers": 8, "stands": True}
    assert wa.run_of_layers(passes, 10)["first"] == 6  # four and four, so the later one
    assert wa.run_of_layers(passes, 9) == {"first": 1, "last": 4, "layers": 4, "stands": True}
    assert not wa.run_of_layers([True] * 3 + [False] * 5, 8)["stands"]
    assert wa.run_of_layers([False] * 5, 5)["first"] is None


def test_a_move_changes_one_own_reading_and_leaves_the_other() -> None:
    rng = np.random.default_rng(0)
    vec = rng.normal(size=(40, 24)) + 1.0
    pair, y = np.repeat(np.arange(20), 8), np.tile([1.0, -1.0], 80)
    h = rng.normal(size=(160, 24))
    f = wa.two_words(vec, h, y, pair)
    by = np.tile([0.7, 0.0], (160, 1))
    after = wa.two_words(vec, h + f.move(by, pair), y, pair).now
    assert np.allclose(after - f.now, by)
    back = f.ends.mean(1)[pair] - f.now
    assert np.allclose(wa.two_words(vec, h + f.move(back, pair), y, pair).now, f.ends.mean(1)[pair])


def test_a_carried_push_keeps_its_whole_share_while_the_words_overlap_changes() -> None:
    rng = np.random.default_rng(0)
    layers = 5
    word, other = np.full((6, layers), -2.0), np.full((6, layers), 3.0)
    part = rng.uniform(0.2, 0.8, (6, layers))
    assert np.allclose(wa.share_of_carried(word, other, part), 1.0)
    fade = np.linspace(1, 0.2, layers)
    flat = np.full((6, layers), 0.5)
    assert np.allclose(wa.share_of_carried(word * fade, other * fade, flat), fade)


def test_the_answer_is_found_when_the_cue_stands_above_it() -> None:
    """The cue is far stronger, and the copy task calls up the opposite as well."""
    rng = np.random.default_rng(0)
    partner, cue = np.arange(40) ^ 1, np.repeat(np.arange(40), 12)
    vec = rng.normal(size=(40, 3, 60))
    vec += 0.3 * vec[partner]
    gram = np.einsum("wld,vld->lwv", vec, vec)
    h = rng.normal(size=(2, len(cue), 3, 60)) + vec[cue][None] + 0.1 * vec[partner[cue]][None]
    h[0, :, 1] += 0.2 * vec[partner[cue], 1]
    q = np.einsum("tnld,wld->tnlw", h, vec)
    got = wa.answer_reading(q, gram, cue, partner, rng, draws=100, plants=30)
    assert got["passes"] == [False, True, False]
    assert got["score_copy_alone"][1] > 0.1


def test_the_plane_cosine_tells_a_strengthening_step_from_a_restoring_one() -> None:
    rng = np.random.default_rng(0)
    vec, pair = rng.normal(size=(8, 30)), np.repeat(np.arange(4), 5)
    basis = wa.planes(vec)
    assert np.allclose(np.einsum("pwk,pwj->pkj", basis, basis), np.eye(2))
    x = rng.normal(size=(20, 30))
    off = rng.normal(size=(20, 30))  # whatever lies outside the plane changes nothing
    off -= np.einsum("iwk,ivk,iv->iw", basis[pair], basis[pair], off)
    for share, want in ((0.3, 1.0), (-0.3, -1.0)):
        cos, size = wa.plane_cosine(x, share * x + 9 * off, basis, pair)
        assert np.allclose(cos, want)
        assert np.allclose(size, 0.3)
    u, v = vec[2 * pair], vec[2 * pair + 1]
    turned = v - (u * v).sum(1, keepdims=True) / (u * u).sum(1, keepdims=True) * u
    assert np.allclose(wa.plane_cosine(u, turned, basis, pair)[0], 0.0)
    assert np.allclose(wa.by_pair_median(np.arange(20.0), pair), [2, 7, 12, 17])
