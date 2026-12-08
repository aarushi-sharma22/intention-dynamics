"""The language-model smoke test's task and instrument (`docs/lm/2026-12-01_lm_smoke_spec.md`,
D-285), on the tiny random-weight model and a made-up corpus: the holdout's hash and development
lists, an episode's spans and its twin, the lure filler's balance, and the instrument's no-op
checks, the mask allowing all, a run patched from itself and a zero push."""

from __future__ import annotations

import re
from typing import Any

import numpy as np
import pytest
import torch

from intention.lm import fillers, holdout, instrument, models, task

PAIR = ("red", "blue")
TEXT = (
    "The road ran along the water for a long way, and the town lay beyond the hill where the old "
    "mill stood. People walked there in the morning and spoke of the weather and of the harvest. "
) * 60


@pytest.fixture(scope="module")
def tiny() -> Any:
    return models.load("tiny-qwen3", dtype=torch.float32)


@pytest.fixture(scope="module")
def corpus() -> fillers.Corpus:
    turns = [f"Q: How many stones were in pile {k}?\nA: {k + 3}\n" for k in range(200)]
    return fillers.Corpus(books=[TEXT, TEXT[::-1]], turns=turns)


def _episode(
    tiny: Any, corpus: fillers.Corpus, n: int, kind: str = "neutral"
) -> tuple[task.Frame, task.Episode, str]:
    tok = tiny.tokenizer
    frm = task.frame(tok, list(PAIR))
    template = holdout.development().hold_templates[0]
    rng = np.random.default_rng(0)
    fill = fillers.filler(kind, tok, n, PAIR, rng=rng, corpus=corpus)
    ep = task.build(
        tok,
        frm,
        template=template,
        template_index=0,
        pair=PAIR,
        order=PAIR,
        chosen="red",
        filler_ids=fill,
        kind=kind,
    )
    return frm, ep, template


def test_the_holdout_gives_the_development_lists_and_checks_its_hash() -> None:
    dev = holdout.development()
    assert (len(dev.pairs), len(dev.hold_templates), len(dev.silent_templates)) == (10, 8, 4)
    assert ("left", "right") not in dev.pairs and ("red", "blue") in dev.pairs


def test_an_episode_has_exact_spans_and_its_twin_differs_only_in_the_cue(
    tiny: Any, corpus: fillers.Corpus
) -> None:
    frm, ep, template = _episode(tiny, corpus, 37)
    assert ep.n_gap == 37 and ep.gap[1] - ep.gap[0] == 37
    assert ep.cue[0] < ep.cue[1] < ep.gap[0] < ep.gap[1] < ep.go[0] < ep.go[1] <= ep.answer
    assert ep.answer == len(ep.ids) - 1 and ep.other == "blue"
    tw = task.twin(tiny.tokenizer, frm, template, ep)
    assert tw.chosen == "blue" and tw.ids[tw.gap[0] : tw.gap[1]] == ep.ids[ep.gap[0] : ep.gap[1]]
    assert len(tw.ids) == len(ep.ids)
    differ = [k for k, (a, b) in enumerate(zip(ep.ids, tw.ids, strict=True)) if a != b]
    assert differ and all(ep.cue[0] <= k < ep.cue[1] for k in differ)


def test_the_lure_filler_is_exact_and_balanced(tiny: Any, corpus: fillers.Corpus) -> None:
    tok = tiny.tokenizer
    ids = fillers.filler("lure high", tok, 128, PAIR, rng=np.random.default_rng(1), corpus=corpus)
    assert len(ids) == 128
    text = tok.decode(ids).lower()
    counts = [len(re.findall(rf"\b{w}\b", text)) for w in PAIR]
    assert counts[0] == counts[1] == 2


def test_the_instrument_changes_nothing_where_it_should(tiny: Any, corpus: fillers.Corpus) -> None:
    frm, ep, _ = _episode(tiny, corpus, 24)
    dev, dtype = instrument.device_of(tiny), next(tiny.parameters()).dtype
    base, states = instrument.forward(
        tiny, ep, save=(np.arange(*ep.gap), tuple(range(instrument.n_layers(tiny))))
    )
    causal = instrument.causal_mask(len(ep.ids), dtype, dev)
    allow, _ = instrument.forward(tiny, ep, mask=causal)
    assert float((allow - base).abs().max()) <= 1e-5
    patch = {i: (np.arange(*ep.gap), s) for i, s in enumerate(states)}
    assert torch.equal(instrument.forward(tiny, ep, patch=patch)[0], base)
    zero = torch.zeros(tiny.config.hidden_size)
    assert torch.equal(instrument.forward(tiny, ep, push={0: (np.arange(*ep.gap), zero)})[0], base)
    cut = instrument.blocked(causal, np.arange(ep.cue[1], len(ep.ids)), ep.cue)
    assert float((instrument.forward(tiny, ep, mask=cut)[0] - base).abs().max()) > 0
    r = instrument.readout(base, frm, ep)
    assert 0.0 <= r.share <= 1.0


def test_no_trace_records_a_gradient(tiny: Any, corpus: fillers.Corpus) -> None:
    """Gradients are off in the code (D-288): every parameter is frozen at load, and a trace run
    with gradients enabled outside the instrument still records none."""
    assert not any(p.requires_grad for p in tiny.parameters())
    _, ep, _ = _episode(tiny, corpus, 16)
    logits, states = instrument.forward(tiny, ep, save=(np.arange(*ep.gap), (0,)))
    assert not logits.requires_grad and logits.grad_fn is None
    assert all(not s.requires_grad for s in states)
    ids = torch.tensor([ep.ids], device=instrument.device_of(tiny))
    with torch.enable_grad(), tiny.trace(ids, logits_to_keep=1):
        raw = tiny.lm_head.output.save()
    assert not raw.requires_grad and raw.grad_fn is None


def test_every_single_token_spelling_is_scored_and_lower_and_capitalised_come_first(
    tiny: Any,
) -> None:
    """D-295: every spelling that is one token at the reply's start enters the score."""
    tok = tiny.tokenizer
    frm = task.frame(tok, list(PAIR))
    for w in PAIR:
        ids = frm.words[w]
        assert len(ids) >= 2 and len(set(ids)) == len(ids)
        assert tok.decode([ids[0]]) == w and tok.decode([ids[1]]) == w.capitalize()
        assert all(tok.decode([i]).strip().lower() == w for i in ids)
    assert not set(frm.words["red"]) & set(frm.words["blue"])


def test_logits_are_capped_where_the_model_caps_them(tiny: Any, corpus: fillers.Corpus) -> None:
    """D-295: a model with a final logit cap is read through it, as Gemma 2 is."""
    _, ep, _ = _episode(tiny, corpus, 16)
    base, _ = instrument.forward(tiny, ep)
    tiny.config.final_logit_softcapping = 2.0
    try:
        capped, _ = instrument.forward(tiny, ep)
    finally:
        tiny.config.final_logit_softcapping = None
    assert torch.allclose(capped, 2.0 * torch.tanh(base / 2.0), atol=1e-6)
    assert float(capped.abs().max()) <= 2.0


def test_the_transcript_keeps_to_its_source_half(tiny: Any, corpus: fillers.Corpus) -> None:
    """D-295: the placebo's attribute, every turn from one half of the turns."""
    tok = tiny.tokenizer
    for half, ok in ((0, range(100)), (1, range(100, 200))):
        ids = fillers.filler("transcript", tok, 200, PAIR, rng=np.random.default_rng(6),
                             corpus=corpus, half=half)  # fmt: skip
        piles = {int(m) for m in re.findall(r"pile (\d+)", tok.decode(ids))}
        assert piles and piles <= set(ok)


def test_a_pair_word_inside_a_longer_word_is_drawn_again(tiny: Any) -> None:
    """D-295: the scan by token id catches what a whole-word match on the text lets through."""
    tok = tiny.tokenizer

    def pieces(w: str) -> set[str]:
        return {
            tok.decode([i]).strip().lower() for i in tok(w, add_special_tokens=False)["input_ids"]
        }

    hit = next(
        w for w in ("Coldplay", "Redwood", "Fredrick", "redness") if pieces(w) & {"red", "cold"}
    )
    bad = fillers.Corpus(books=[TEXT], turns=[f"Q: Who was {hit}?\nA: no one\n"] * 50 + [
        "Q: Where is the mill?\nA: by the hill\n"] * 50)  # fmt: skip
    pair = ("red", "blue") if "red" in hit.lower() else ("hot", "cold")
    ids = fillers.filler("transcript", tok, 64, pair, rng=np.random.default_rng(7), corpus=bad)
    assert hit not in tok.decode(ids)
