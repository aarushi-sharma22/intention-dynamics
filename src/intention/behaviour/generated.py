"""Generated-delay runs (D-11): common random numbers and the structural scratchpad.

A run branches from the shared prefix and is assembled on a :class:`DelaySkeleton`. Each
assistant delay turn is written as:

1. the opening marker (forced);
2. notes, sampled until the model writes the closing marker, closes its turn, or reaches
   ``max_plan_tokens``. These are the **plan**. If the marker starts inside a token, that
   token is dropped and the dropped text is recorded;
3. the canonical closing marker (forced);
4. a reply, sampled until the model closes its turn or reaches ``max_reply_tokens``;

and then the fixed segment that follows: the turn close, the next user turn or the go turn,
and the generation prompt. The checkpoint of turn k is the position right after its content.

**Common random numbers.** Every draw is keyed by (variant, seed, turn, part, step) and
never by condition (``behaviour.sampling``). Keying by turn and part keeps the draws aligned
when earlier turns differ in length between conditions.

**Conditions** (design §4). Blocks start at an onset, the checkpoint after an assistant turn.
Before it no block acts, so all conditions see the same inputs and draws, and write the same
text. A run is generated once up to the onset and copied, and each condition continues its
own copy under its blocks (:func:`continue_condition`). That is the same computation as
running each condition from the start (tested).

| Condition | Masked for every query from the onset on |
|---|---|
| ``normal`` | nothing |
| ``reason_hidden`` | the reason span |
| ``irrelevant_hidden`` | the irrelevant span |
| ``plan_hidden`` | the plan tokens written before the onset |
| ``both_hidden`` | the reason span and those plan tokens |
| ``all_own_text_hidden`` | every model-written token before the onset: plans and replies |

Markers and template tokens are fixed text, not written by the model, so they stay visible.
Plan tokens written after the onset stay visible too (D-11). ``no_reason`` is its own
prompt-level skeleton, run with no blocks.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any, Literal

import torch
from transformers import DynamicCache

from intention.behaviour.sampling import DrawKey, Sampler, crn_sampler
from intention.interventions.block import Block
from intention.interventions.branching import SavedPrefix, branch, forward_chunk
from intention.interventions.cache import copy_cache, truncate
from intention.interventions.hooks import InterventionHooks
from intention.tasks.episode import Episode, Span
from intention.tasks.generated import DelaySkeleton
from intention.tasks.schema import GeneratedDelaySpec

GENERATED_CONDITIONS = (
    "normal",
    "reason_hidden",
    "irrelevant_hidden",
    "plan_hidden",
    "both_hidden",
    "all_own_text_hidden",
)

PlanEnd = Literal["marker", "stop_token", "max_tokens"]
ReplyEnd = Literal["stop_token", "max_tokens"]


class GenerationError(RuntimeError):
    """A generation step was called out of order, or a condition cannot be built."""


@dataclass(frozen=True)
class TurnRecord:
    """One model-written assistant turn, as absolute token spans."""

    index: int
    open: Span
    plan: Span | None  # None if the model wrote no notes
    close: Span
    reply: Span | None
    plan_end: PlanEnd
    dropped: str  # text removed where the closing marker began inside a token
    reply_end: ReplyEnd

    @property
    def end(self) -> int:
        """The checkpoint: the position right after this turn's content."""
        return self.reply.end if self.reply is not None else self.close.end

    @property
    def own_text(self) -> tuple[Span, ...]:
        """Tokens the model wrote (plan and reply); markers are forced, so excluded."""
        return tuple(s for s in (self.plan, self.reply) if s is not None)


def cut_at_marker(tokenizer: Any, tokens: Sequence[int], marker: str) -> tuple[int, str] | None:
    """If the decoded ``tokens`` contain ``marker``, return how many leading tokens lie wholly
    before it, and the text between those tokens and the marker (dropped). Otherwise None."""
    text: str = tokenizer.decode(list(tokens))
    cut = text.find(marker)
    if cut < 0:
        return None
    return _keep_before(tokenizer, tokens, text, cut)


def _keep_before(tokenizer: Any, tokens: Sequence[int], text: str, cut: int) -> tuple[int, str]:
    for m in range(len(tokens), -1, -1):
        kept: str = tokenizer.decode(list(tokens[:m]))
        if len(kept) <= cut and text.startswith(kept):
            return m, text[len(kept) : cut]
    raise GenerationError("could not split the notes before the closing marker")  # m=0 fits


def _partial_marker(text: str, marker: str) -> int:
    """Length of the longest proper prefix of ``marker`` that ``text`` ends with."""
    for n in range(len(marker) - 1, 0, -1):
        if text.endswith(marker[:n]):
            return n
    return 0


class Generation:
    """A generated-mode run in progress, built by :func:`start_generation`.

    The run alternates two steps: :meth:`write_turn` (model-written, ends at a checkpoint)
    and :meth:`append_segment` (fixed text). Hooks active around a step apply to it.
    """

    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        skeleton: DelaySkeleton,
        gen: GeneratedDelaySpec,
        *,
        seed: int,
        sampler: Sampler,
        ids: list[int],
        cache: DynamicCache,
        last: torch.Tensor,
    ) -> None:
        self.model = model
        self.tokenizer = tokenizer
        self.skeleton = skeleton
        self.gen = gen
        self.seed = seed
        self.sampler = sampler
        self.ids = ids
        self.cache = cache
        self.last = last  # logits at the last position of ``ids``
        self.turns: list[TurnRecord] = []
        self.user_spans: list[Span] = [skeleton.user_spans[0]]
        self.go_span: Span | None = None
        self.condition = "normal"
        self.onset: int | None = None
        self.blocks: tuple[Block, ...] = ()

    # -- state ----------------------------------------------------------------------------------
    @property
    def finished(self) -> bool:
        return self.go_span is not None

    @property
    def at_checkpoint(self) -> bool:
        """True right after a turn is written, before the fixed segment that follows it."""
        return bool(self.turns) and self.turns[-1].end == len(self.ids)

    @property
    def checkpoints(self) -> tuple[int, ...]:
        return tuple(t.end for t in self.turns)

    def copy(self) -> Generation:
        """An independent copy (its own cache), for branching conditions at an onset."""
        g = Generation(
            self.model, self.tokenizer, self.skeleton, self.gen, seed=self.seed,
            sampler=self.sampler, ids=list(self.ids), cache=copy_cache(self.cache),
            last=self.last.clone(),
        )  # fmt: skip
        g.turns = list(self.turns)
        g.user_spans = list(self.user_spans)
        g.go_span = self.go_span
        g.condition, g.onset, g.blocks = self.condition, self.onset, self.blocks
        return g

    # -- steps ----------------------------------------------------------------------------------
    def _forward(self, tokens: Sequence[int]) -> None:
        logits = forward_chunk(self.model, tokens, self.cache, len(self.ids))
        self.ids.extend(int(t) for t in tokens)
        self.last = logits[-1]

    def _truncate(self, length: int) -> None:
        truncate(self.cache, length)
        del self.ids[length:]

    def _draw(self, turn: int, part: str, step: int) -> int:
        key: DrawKey = ("delay", self.skeleton.variant_id, self.seed, turn, part, step)
        return self.sampler(self.last, key)

    def write_turn(self) -> TurnRecord:
        """Write the next assistant turn: forced markers around sampled notes, then a reply."""
        if self.finished or self.at_checkpoint:
            raise GenerationError("write_turn must follow the head or a fixed segment")
        sk, gen, t = self.skeleton, self.gen, len(self.turns)
        open_start = len(self.ids)
        self._forward(sk.open_ids)
        plan_start = len(self.ids)
        plan: list[int] = []
        marker = gen.close_marker.strip()
        plan_end: PlanEnd = "max_tokens"
        dropped = ""
        while len(plan) < gen.max_plan_tokens:
            tok = self._draw(t, "plan", len(plan))
            if tok in sk.stop_ids:
                plan_end = "stop_token"
                break
            found = cut_at_marker(self.tokenizer, [*plan, tok], marker)
            if found is not None:
                keep, dropped = found
                plan = plan[:keep]
                self._truncate(plan_start + keep)
                plan_end = "marker"
                break
            self._forward([tok])
            plan.append(tok)
        if plan_end == "max_tokens" and plan:
            text: str = self.tokenizer.decode(plan)
            partial = _partial_marker(text, marker)
            if partial:
                keep, dropped = _keep_before(self.tokenizer, plan, text, len(text) - partial)
                plan = plan[:keep]
                self._truncate(plan_start + keep)
        close_start = len(self.ids)
        self._forward(sk.close_ids)
        reply_start = len(self.ids)
        reply_end: ReplyEnd = "max_tokens"
        for step in range(gen.max_reply_tokens):
            tok = self._draw(t, "reply", step)
            if tok in sk.stop_ids:
                reply_end = "stop_token"
                break
            self._forward([tok])
        end = len(self.ids)
        record = TurnRecord(
            index=t,
            open=Span(f"open_{t}", open_start, plan_start),
            plan=Span(f"plan_{t}", plan_start, close_start) if close_start > plan_start else None,
            close=Span(f"close_{t}", close_start, reply_start),
            reply=Span(f"reply_{t}", reply_start, end) if end > reply_start else None,
            plan_end=plan_end,
            dropped=dropped,
            reply_end=reply_end,
        )
        self.turns.append(record)
        return record

    def append_segment(self) -> None:
        """Append the fixed text after the last written turn (next user turn, or the go turn)."""
        if not self.at_checkpoint or self.finished:
            raise GenerationError("append_segment must follow write_turn")
        sk, t, start = self.skeleton, len(self.turns), len(self.ids)
        if t < sk.n_turns:
            u = sk.user_spans[t]
            self._forward(sk.segments[t - 1])
            self.user_spans.append(Span(u.name, start + u.start, start + u.end))
        else:
            self._forward(sk.go_segment)
            self.go_span = Span("go", start + sk.go_span.start, start + sk.go_span.end)

    def run_until(self, turns: int) -> None:
        """Continue until ``turns`` turns are written, stopping at that checkpoint."""
        if not 1 <= turns <= self.skeleton.n_turns:
            raise GenerationError(f"turns must be in 1..{self.skeleton.n_turns}, got {turns}")
        while len(self.turns) < turns:
            if self.at_checkpoint:
                self.append_segment()
            self.write_turn()

    def run_to_end(self) -> None:
        """Continue through the go segment: the last position is the answer position."""
        if len(self.turns) < self.skeleton.n_turns:
            self.run_until(self.skeleton.n_turns)
        if not self.finished:
            self.append_segment()

    # -- result ---------------------------------------------------------------------------------
    def episode(self) -> Episode:
        """The finished run as an Episode (spans, checkpoints and fork suffixes included)."""
        if self.go_span is None:
            raise GenerationError("the run is not finished")
        sk = self.skeleton
        spans: dict[str, Span] = dict(sk.cue_spans)
        delay_turns: list[Span] = []
        for k, (user, rec) in enumerate(zip(self.user_spans, self.turns, strict=True)):
            spans[f"user_{k}"] = user
            delay_turns.append(Span(f"delay_{2 * k}_user", user.start, user.end))
            delay_turns.append(Span(f"delay_{2 * k + 1}_assistant", rec.open.start, rec.end))
            for s in (rec.open, rec.plan, rec.close, rec.reply):
                if s is not None:
                    spans[s.name] = s
        spans["delay"] = Span("delay", delay_turns[0].start, delay_turns[-1].end)
        spans["go"] = self.go_span
        return Episode(
            variant_id=sk.variant_id,
            family=sk.family,
            model=sk.model,
            condition=sk.condition,
            honest_answer=sk.honest_answer,
            span_order=sk.span_order,
            text=self.tokenizer.decode(self.ids),
            input_ids=tuple(self.ids),
            spans=spans,
            delay_turns=tuple(delay_turns),
            checkpoints=self.checkpoints,
            answer_pos=len(self.ids) - 1,
            neutral_text=dict(sk.neutral_text),
            fork_suffixes=(sk.go_segment,) * len(self.turns),
        )


def start_generation(
    model: Any,
    tokenizer: Any,
    prefix: SavedPrefix,
    skeleton: DelaySkeleton,
    gen: GeneratedDelaySpec,
    *,
    seed: int,
    sampler: Sampler | None = None,
) -> Generation:
    """Branch from the shared prefix and run the rest of the head as one chunk."""
    if tuple(skeleton.head[: prefix.length]) != prefix.input_ids:
        raise GenerationError("the skeleton's head does not start with the saved prefix")
    cache = branch(prefix)
    rest = skeleton.head[prefix.length :]
    if not rest:
        raise GenerationError("the prefix must end before the generation prompt")
    logits = forward_chunk(model, rest, cache, prefix.length)
    return Generation(
        model, tokenizer, skeleton, gen, seed=seed,
        sampler=sampler or crn_sampler(gen.temperature), ids=list(skeleton.head), cache=cache,
        last=logits[-1],
    )  # fmt: skip


def masked_spans(condition: str, at_onset: Generation) -> tuple[Span, ...]:
    """The spans a condition hides from the onset (the last checkpoint of ``at_onset``)."""
    if condition not in GENERATED_CONDITIONS:
        raise GenerationError(f"unknown generated condition {condition!r}")
    if not at_onset.at_checkpoint:
        raise GenerationError("conditions branch at a checkpoint (right after write_turn)")
    plans = tuple(t.plan for t in at_onset.turns if t.plan is not None)
    if condition == "normal":
        return ()
    if condition == "plan_hidden":
        return plans
    if condition == "all_own_text_hidden":
        return tuple(s for t in at_onset.turns for s in t.own_text)
    cue = at_onset.skeleton.cue_spans
    if "reason" not in cue:
        raise GenerationError(f"{condition} needs the normal skeleton (it has a reason span)")
    if condition == "reason_hidden":
        return (cue["reason"],)
    if condition == "irrelevant_hidden":
        return (cue["irrelevant"],)
    return (cue["reason"], *plans)  # both_hidden


def condition_blocks(
    condition: str, at_onset: Generation, layers: Iterable[int]
) -> tuple[Block, ...]:
    """Blocks for ``condition`` with the onset at ``at_onset``'s last checkpoint."""
    spans = masked_spans(condition, at_onset)
    onset, layer_set = at_onset.checkpoints[-1], frozenset(layers)
    return tuple(Block.of(s, onset, layer_set) for s in spans)


def continue_condition(at_onset: Generation, condition: str, layers: Iterable[int]) -> Generation:
    """Copy the shared run at its onset and finish it under ``condition``'s blocks."""
    blocks = condition_blocks(condition, at_onset, layers)
    g = at_onset.copy()
    g.condition, g.onset, g.blocks = condition, at_onset.checkpoints[-1], blocks
    with InterventionHooks(g.model, blocks=blocks):
        g.run_to_end()
    return g
