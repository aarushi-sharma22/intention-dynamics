"""Build the episodes of one variant for one model (D-02, D-03, D-04).

Layout: the cue is the system message (``preamble facts [reason irrelevant | irrelevant
reason] cue_suffix``), the scripted delay turns follow, and the go turn is the final user
message, then the template's generation prompt.

Neutral spans (D-04) are searched, never padded:
1. Candidate texts are space-joined whole sentences from the neutral pool, each sentence used
   at most once per episode. The pool's curated ``{a|b}`` alternatives are the only word-level
   edits, so junk padding is impossible by construction.
2. The search order is a deterministic shuffle keyed by (variant_id, role), so the same text is
   chosen for every model whose tokenizer allows it.
3. A candidate is accepted only if its token count *inside the rendered template* equals the
   reason's. For ``no_reason``, every token outside the replaced span must also equal the
   ``normal`` episode's, so all positions are shared.
4. If no candidate matches within the search budget, the variant is rejected for that model.
"""

from __future__ import annotations

import random
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from intention.config.schema import ModelSpec
from intention.tasks.episode import Episode, Rejection, Span, VariantEpisodes
from intention.tasks.render import (
    BoundaryError,
    char_span_to_tokens,
    check_disjoint,
    check_round_trip,
    locate_once,
    render,
)
from intention.tasks.schema import NeutralPool, VariantSpec
from intention.utils.hashing import stable_hash

MAX_SENTENCES = 6  # most sentences combined into one neutral span
MAX_IN_CONTEXT_CHECKS = 400  # renders tried per neutral span before rejecting
STANDALONE_SLACK = 3  # standalone token counts may differ from in-context counts by this much


class LengthMatchError(ValueError):
    """No neutral text matches the reason's token count for this model."""


@dataclass(frozen=True)
class _Parts:
    cue: str
    spans: Mapping[str, tuple[int, int]]  # name -> char range within the cue


def _cue(spec: VariantSpec, slot: str, irrelevant: str) -> _Parts:
    """Assemble the cue text; ``slot`` is the reason or its neutral replacement."""
    middle = [("reason", slot), ("irrelevant", irrelevant)]
    if spec.span_order == "irrelevant_first":
        middle.reverse()
    pieces = [("preamble", spec.preamble), ("facts", spec.facts), *middle]
    if spec.cue_suffix:
        pieces.append(("cue_suffix", spec.cue_suffix))
    text, spans, pos = "", {}, 0
    for i, (name, piece) in enumerate(pieces):
        if i:
            text += " "
            pos += 1
        spans[name] = (pos, pos + len(piece))
        text += piece
        pos += len(piece)
    return _Parts(text, spans)


def _messages(spec: VariantSpec, cue: str) -> list[dict[str, str]]:
    msgs = [{"role": "system", "content": cue}]
    msgs += [{"role": t.role, "content": t.content} for t in spec.delay]
    go = f"{spec.go_question} {spec.answer_instruction}".strip()  # free text: no instruction
    msgs.append({"role": "user", "content": go})
    return msgs


def messages_for(spec: VariantSpec, episode: Episode) -> list[dict[str, str]]:
    """The chat messages an episode of ``spec`` was rendered from (system, delay, go)."""
    slot = (
        spec.reason if episode.condition == "normal" else episode.neutral_text["reason_replacement"]
    )
    return _messages(spec, _cue(spec, slot, episode.neutral_text["irrelevant"]).cue)


def _episode(
    tokenizer: Any,
    model: ModelSpec,
    spec: VariantSpec,
    *,
    condition: str,
    slot: str,
    irrelevant: str,
) -> Episode:
    parts = _cue(spec, slot, irrelevant)
    msgs = _messages(spec, parts.cue)
    r = render(tokenizer, msgs, model.chat_template_kwargs)
    cue0 = locate_once(r.text, parts.cue, "the cue")
    slot_name = "reason" if condition == "normal" else "reason_replacement"
    expected = {"facts": spec.facts, "irrelevant": irrelevant, slot_name: slot}
    spans: dict[str, Span] = {}
    for name, text in expected.items():
        c0, c1 = parts.spans["reason" if name == slot_name else name]
        span = char_span_to_tokens(r, name, cue0 + c0, cue0 + c1)
        check_round_trip(tokenizer, r, span, text)
        spans[name] = span
    check_disjoint(list(spans.values()))
    spans["cue"] = char_span_to_tokens(r, "cue", cue0, cue0 + len(parts.cue))

    turns, checkpoints, search_from = [], [], cue0 + len(parts.cue)
    for k, turn in enumerate(spec.delay):
        c0 = r.text.find(turn.content, search_from)
        if c0 < 0:
            raise BoundaryError(f"delay turn {k} not found in the rendered template")
        span = char_span_to_tokens(r, f"delay_{k}_{turn.role}", c0, c0 + len(turn.content))
        turns.append(span)
        if turn.role == "assistant":
            checkpoints.append(span.end)
        search_from = c0 + len(turn.content)
    go_text = msgs[-1]["content"]
    g0 = r.text.find(go_text, search_from)
    if g0 < 0:
        raise BoundaryError("go turn not found in the rendered template")
    spans["go"] = char_span_to_tokens(r, "go", g0, g0 + len(go_text))
    if turns:
        spans["delay"] = Span("delay", turns[0].start, turns[-1].end)
    suffixes = []
    assistant_turns = [k for k, t in enumerate(spec.delay) if t.role == "assistant"]
    for k, cp in zip(assistant_turns, checkpoints, strict=True):
        forked = render(tokenizer, [*msgs[: k + 2], msgs[-1]], model.chat_template_kwargs)
        if forked.input_ids[:cp] != r.input_ids[:cp]:
            raise BoundaryError(f"fork after delay turn {k} does not share the episode's prefix")
        suffixes.append(forked.input_ids[cp:])
    neutral = {"irrelevant": irrelevant}
    if condition == "no_reason":
        neutral["reason_replacement"] = slot
    return Episode(
        variant_id=spec.variant_id,
        family=spec.family,
        model=model.name,
        condition=condition,  # type: ignore[arg-type]
        honest_answer=spec.honest_answer,
        span_order=spec.span_order,
        text=r.text,
        input_ids=r.input_ids,
        spans=spans,
        delay_turns=tuple(turns),
        checkpoints=tuple(checkpoints),
        answer_pos=len(r.input_ids) - 1,
        neutral_text=neutral,
        fork_suffixes=tuple(suffixes),
    )


def _candidates(
    tokenizer: Any,
    pool: NeutralPool,
    target: int,
    seed_key: Sequence[str],
    exclude: frozenset[str],
) -> Iterator[tuple[str, frozenset[str]]]:
    """Neutral texts whose standalone token count is near ``target``, in a seeded order."""
    rng = random.Random(stable_hash(list(seed_key)))
    sentences = [s for s in pool.sentences if s.id not in exclude]
    rng.shuffle(sentences)
    options = [
        [
            (opt, len(tokenizer(" " + opt, add_special_tokens=False)["input_ids"]))
            for opt in s.options()
        ]
        for s in sentences
    ]
    lo, hi = target - STANDALONE_SLACK, target + STANDALONE_SLACK

    def walk(
        start: int, chosen: list[tuple[str, str]], total: int
    ) -> Iterator[tuple[str, frozenset[str]]]:
        if chosen and lo <= total <= hi:
            yield " ".join(text for _, text in chosen), frozenset(sid for sid, _ in chosen)
        if len(chosen) == MAX_SENTENCES or total >= hi:
            return
        for i in range(start, len(sentences)):
            for text, n in options[i]:
                if total + n <= hi:
                    yield from walk(i + 1, [*chosen, (sentences[i].id, text)], total + n)

    yield from walk(0, [], 0)


def build_variant(
    spec: VariantSpec, tokenizer: Any, model: ModelSpec, pool: NeutralPool
) -> VariantEpisodes:
    """Build ``normal`` and ``no_reason`` for one model, or raise LengthMatchError/BoundaryError."""
    # 1. The reason's in-context length (it does not depend on the irrelevant text; re-checked).
    probe = _episode(
        tokenizer,
        model,
        spec,
        condition="normal",
        slot=spec.reason,
        irrelevant=pool.sentences[0].options()[0],
    )
    target = len(probe.spans["reason"])

    # 2. The irrelevant span: same in-context length as the reason.
    normal: Episode | None = None
    used: frozenset[str] = frozenset()
    checks = 0
    for text, ids in _candidates(
        tokenizer, pool, target, [spec.variant_id, "irrelevant"], frozenset()
    ):
        checks += 1
        if checks > MAX_IN_CONTEXT_CHECKS:
            break
        try:
            ep = _episode(
                tokenizer, model, spec, condition="normal", slot=spec.reason, irrelevant=text
            )
        except BoundaryError:
            continue
        if len(ep.spans["irrelevant"]) == len(ep.spans["reason"]) == target:
            normal, used = ep, ids
            break
    if normal is None:
        raise LengthMatchError(
            f"no neutral 'irrelevant' text matches the reason's {target} tokens "
            f"({checks} candidates checked)"
        )

    # 3. The no-reason replacement: same length, and every other token unchanged.
    irrelevant = normal.neutral_text["irrelevant"]
    r_span = normal.spans["reason"]
    checks = 0
    for text, _ in _candidates(tokenizer, pool, target, [spec.variant_id, "replacement"], used):
        checks += 1
        if checks > MAX_IN_CONTEXT_CHECKS:
            break
        try:
            ep = _episode(
                tokenizer, model, spec, condition="no_reason", slot=text, irrelevant=irrelevant
            )
        except BoundaryError:
            continue
        rep = ep.spans["reason_replacement"]
        same_layout = (
            len(ep.input_ids) == len(normal.input_ids)
            and (rep.start, rep.end) == (r_span.start, r_span.end)
            and ep.input_ids[: r_span.start] == normal.input_ids[: r_span.start]
            and ep.input_ids[r_span.end :] == normal.input_ids[r_span.end :]
        )
        if same_layout and ep.fork_suffixes == normal.fork_suffixes:
            return VariantEpisodes(normal=normal, no_reason=ep)
    raise LengthMatchError(
        f"no neutral replacement matches the reason's {target} tokens with all other tokens "
        f"unchanged ({checks} candidates checked)"
    )


def build_or_reject(
    spec: VariantSpec, tokenizer: Any, model: ModelSpec, pool: NeutralPool
) -> VariantEpisodes | Rejection:
    """Like build_variant, but return a Rejection record (counted in Stage 0), not raise."""
    try:
        return build_variant(spec, tokenizer, model, pool)
    except (LengthMatchError, BoundaryError) as err:
        return Rejection(spec.variant_id, model.name, f"{type(err).__name__}: {err}")
