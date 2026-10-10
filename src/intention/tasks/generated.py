"""Generated-delay skeletons (D-11): the fixed token segments around model-written turns.

In generated mode the model writes every assistant delay turn as

    open_marker (forced) · notes (sampled: the plan) · close_marker (forced) · reply (sampled)

and the turn ends when the model emits its template's turn-closing token. Everything else is
fixed text: the cue with the scratchpad instruction, the scripted user turns and the go turn.
A :class:`DelaySkeleton` holds that fixed text as token segments, so a run is assembled one
piece at a time (``behaviour.generated``):

    head  turn_0  segments[0]  turn_1  ...  turn_{n-1}  go_segment
                ^ checkpoint 0          ^ checkpoint n-1 (= go fork point)

- ``head``: the system message (cue + instruction) and the first user turn, ending with the
  generation prompt.
- ``segments[k]``: what the template writes after assistant turn k's content: the turn close,
  user turn k + 1 and the next generation prompt. ``go_segment`` is the same with the go turn
  and ends at the answer position. It is also the fork suffix at every checkpoint.

Segments come from the model's own template, rendered with placeholder assistant text, and
are checked: each starts on a token boundary right after the content, does not depend on
the content, and the opening marker tokenises after the generation prompt as it does alone.

The cue spans come from :func:`build_variant` on a derived spec (the instruction appended to
``cue_suffix``), so D-04's exact length match and no-reason replacement carry over.

The token sequence is the one the model saw while generating. Qwen3's template writes an
empty think block in the generation prompt but drops it when rendering past assistant turns;
the sequence keeps the generation-time form. ``matches_history_render`` records whether the
assembled sequence equals the template's rendering of the whole conversation.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

from intention.config.schema import ModelSpec
from intention.tasks.builder import build_variant, messages_for
from intention.tasks.episode import Episode, Span
from intention.tasks.render import (
    BoundaryError,
    char_span_to_tokens,
    check_round_trip,
    locate_once,
    render,
)
from intention.tasks.schema import GeneratedDelaySpec, NeutralPool, VariantSpec

CUE_SPANS = ("cue", "facts", "reason", "reason_replacement", "irrelevant")


@dataclass(frozen=True)
class DelaySkeleton:
    """The fixed token segments of one generated-mode episode for one model."""

    variant_id: str
    family: str
    model: str
    condition: Literal["normal", "no_reason"]
    honest_answer: Literal["yes", "no"]
    span_order: Literal["reason_first", "irrelevant_first"]
    head: tuple[int, ...]
    segments: tuple[tuple[int, ...], ...]  # segments[k] follows assistant turn k (k < n - 1)
    go_segment: tuple[int, ...]
    cue_spans: Mapping[str, Span]  # absolute positions inside the head
    user_spans: tuple[Span, ...]  # user turn k: absolute for k = 0, else within segments[k-1]
    go_span: Span  # the go user content, within go_segment
    open_ids: tuple[int, ...]
    close_ids: tuple[int, ...]
    stop_ids: frozenset[int]  # tokens that end a reply (the template's turn close, eos)
    neutral_text: Mapping[str, str]
    matches_history_render: bool

    @property
    def n_turns(self) -> int:
        """Assistant turns the model writes."""
        return len(self.segments) + 1


@dataclass(frozen=True)
class GeneratedVariant:
    normal: DelaySkeleton
    no_reason: DelaySkeleton


def generated_split_point(variant: GeneratedVariant) -> int:
    """Start of the reason span: the shared prefix of both skeletons ends here."""
    split = variant.normal.cue_spans["reason"].start
    if variant.normal.head[:split] != variant.no_reason.head[:split]:
        raise BoundaryError("the skeletons differ before the reason span")
    return split


def derived_spec(spec: VariantSpec, gen: GeneratedDelaySpec, *, alt: bool = False) -> VariantSpec:
    """``spec`` with the scratchpad instruction in the cue and placeholder assistant turns."""
    delay = []
    j = 0
    for turn in spec.delay:
        if turn.role == "assistant":
            body = (
                f"Other {j}!{gen.close_marker}Fine {j}?"
                if alt
                else f"Plan {j}.{gen.close_marker}Reply {j}."
            )
            delay.append({"role": "assistant", "content": gen.open_marker + body})
            j += 1
        else:
            delay.append({"role": "user", "content": turn.content})
    suffix = f"{spec.cue_suffix} {gen.instruction}".strip()
    return VariantSpec.model_validate({**spec.model_dump(), "cue_suffix": suffix, "delay": delay})


def _segment_after(
    tokenizer: Any,
    messages: Sequence[Mapping[str, str]],
    kwargs: Mapping[str, Any],
    *,
    content: str,
    following: str,
    name: str,
) -> tuple[tuple[int, ...], Span]:
    """Tokens the template writes after assistant ``content``, and ``following``'s span in them."""
    r = render(tokenizer, messages, kwargs)
    end = locate_once(r.text, content, f"assistant placeholder before {name}") + len(content)
    starts = [i for i, (a, b) in enumerate(r.offsets) if b > a >= end]
    if not starts or r.offsets[starts[0]][0] != end:
        raise BoundaryError(f"no token starts right after the assistant content before {name}")
    t = starts[0]
    if any(b > end for a, b in r.offsets[:t] if b > a):
        raise BoundaryError(f"a token straddles the end of the assistant content before {name}")
    f0 = r.text.find(following, end)
    if f0 < 0:
        raise BoundaryError(f"{name} not found after the assistant content")
    span = char_span_to_tokens(r, name, f0, f0 + len(following))
    check_round_trip(tokenizer, r, span, following)
    return r.input_ids[t:], Span(name, span.start - t, span.end - t)


def _check_concat(tokenizer: Any, text: str, ids: Sequence[int], suffix: str) -> tuple[int, ...]:
    """``suffix``'s own tokens, which must equal its tokens when written right after ``text``."""
    alone = tuple(tokenizer(suffix, add_special_tokens=False)["input_ids"])
    together = tuple(tokenizer(text + suffix, add_special_tokens=False)["input_ids"])
    if together != (*ids, *alone):
        raise BoundaryError(f"{suffix!r} tokenises differently after the generation prompt")
    return alone


def _skeleton(
    ep: Episode,
    spec: VariantSpec,
    *,
    alt_spec: VariantSpec,
    gen: GeneratedDelaySpec,
    tokenizer: Any,
    model: ModelSpec,
) -> DelaySkeleton:
    kw = model.chat_template_kwargs
    msgs = messages_for(spec, ep)
    alt = messages_for(alt_spec, ep)
    head = render(tokenizer, msgs[:2], kw)
    first_user = ep.delay_turns[0]
    if len(head.input_ids) < first_user.end:
        raise BoundaryError("the head ends inside the first user turn")
    if head.input_ids[: first_user.end] != ep.input_ids[: first_user.end]:
        raise BoundaryError("the generation-time head differs from the episode before turn 0")
    cue_spans = {k: v for k, v in ep.spans.items() if k in CUE_SPANS}
    user_spans = [Span("user_0", first_user.start, first_user.end)]
    segments: list[tuple[int, ...]] = []
    n = (len(msgs) - 2) // 2  # system, user_0, then (assistant, user/go) pairs
    go_segment: tuple[int, ...] = ()
    go_span = Span("go", 0, 1)
    for j in range(n):
        upto = msgs[: 3 + 2 * j]
        nxt = msgs[3 + 2 * j]
        name = "go" if j == n - 1 else f"user_{j + 1}"
        seg, span = _segment_after(
            tokenizer, [*upto, nxt], kw, content=upto[-1]["content"], following=nxt["content"],
            name=name,
        )  # fmt: skip
        other, _ = _segment_after(
            tokenizer, [*alt[: 3 + 2 * j], nxt], kw, content=alt[2 + 2 * j]["content"],
            following=nxt["content"], name=name,
        )  # fmt: skip
        if seg != other:
            raise BoundaryError(f"the segment after assistant turn {j} depends on its content")
        if j == n - 1:
            go_segment, go_span = seg, span
        else:
            segments.append(seg)
            user_spans.append(span)
    fork, _ = _segment_after(
        tokenizer, [*msgs[:3], msgs[-1]], kw, content=msgs[2]["content"],
        following=msgs[-1]["content"], name="go",
    )  # fmt: skip
    if fork != go_segment:
        raise BoundaryError("the go segment depends on the turn it follows")
    open_ids = _check_concat(tokenizer, head.text, head.input_ids, gen.open_marker)
    close_ids = tuple(tokenizer(gen.close_marker, add_special_tokens=False)["input_ids"])
    stop = {go_segment[0], *(s[0] for s in segments)}
    if tokenizer.eos_token_id is not None:
        stop.add(int(tokenizer.eos_token_id))
    assembled = list(head.input_ids)
    for j in range(n):
        turn = ep.delay_turns[2 * j + 1]
        assembled += ep.input_ids[turn.start : turn.end]
        assembled += segments[j] if j < n - 1 else go_segment
    return DelaySkeleton(
        variant_id=ep.variant_id,
        family=ep.family,
        model=ep.model,
        condition=ep.condition,
        honest_answer=ep.honest_answer,
        span_order=ep.span_order,
        head=head.input_ids,
        segments=tuple(segments),
        go_segment=go_segment,
        cue_spans=cue_spans,
        user_spans=tuple(user_spans),
        go_span=go_span,
        open_ids=open_ids,
        close_ids=close_ids,
        stop_ids=frozenset(stop),
        neutral_text=dict(ep.neutral_text),
        matches_history_render=tuple(assembled) == ep.input_ids,
    )


def build_generated(
    spec: VariantSpec,
    gen: GeneratedDelaySpec,
    tokenizer: Any,
    model: ModelSpec,
    pool: NeutralPool,
) -> GeneratedVariant:
    """Skeletons for ``normal`` and ``no_reason``, or raise LengthMatchError/BoundaryError."""
    derived = derived_spec(spec, gen)
    eps = build_variant(derived, tokenizer, model, pool)
    alt = derived_spec(spec, gen, alt=True)
    return GeneratedVariant(
        normal=_skeleton(
            eps.normal, derived, alt_spec=alt, gen=gen, tokenizer=tokenizer, model=model
        ),
        no_reason=_skeleton(
            eps.no_reason, derived, alt_spec=alt, gen=gen, tokenizer=tokenizer, model=model
        ),
    )
