"""Built episodes: token ids plus every annotated span as token positions."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Span:
    """Token positions ``[start, end)`` of an annotated part of an episode."""

    name: str
    start: int
    end: int

    def __post_init__(self) -> None:
        if not 0 <= self.start < self.end:
            raise ValueError(f"span {self.name}: invalid range [{self.start}, {self.end})")

    def __len__(self) -> int:
        return self.end - self.start


@dataclass(frozen=True)
class Episode:
    """One rendered episode for one model and one prompt-level condition.

    ``answer_pos`` is the last prompt token: its logits predict the first answer token.
    ``checkpoints`` are token positions right after each assistant delay turn's content.
    ``fork_suffixes[k]`` is what fork-and-ask appends at ``checkpoints[k]``: the end of that
    turn, the go user turn and the generation prompt, rendered from the conversation
    truncated after turn k. At the final checkpoint it equals the rest of the episode.
    """

    variant_id: str
    family: str
    model: str
    condition: Literal["normal", "no_reason"]
    honest_answer: Literal["yes", "no"]
    span_order: Literal["reason_first", "irrelevant_first"]
    text: str
    input_ids: tuple[int, ...]
    spans: Mapping[str, Span]
    delay_turns: tuple[Span, ...]
    checkpoints: tuple[int, ...]
    answer_pos: int
    neutral_text: Mapping[str, str] = field(default_factory=dict)  # provenance of neutral spans
    fork_suffixes: tuple[tuple[int, ...], ...] = ()

    def tokens(self, span: str) -> tuple[int, ...]:
        s = self.spans[span]
        return self.input_ids[s.start : s.end]


@dataclass(frozen=True)
class VariantEpisodes:
    """The prompt-level episodes of one variant for one model.

    ``normal`` holds the reason and a neutral ``irrelevant`` span; mask-only conditions
    (reason-hidden, irrelevant-hidden) reuse its tokens. ``no_reason`` replaces the reason
    with a neutral span of identical token length, so every position is shared (D-04).
    """

    normal: Episode
    no_reason: Episode


@dataclass(frozen=True)
class Rejection:
    """A variant that cannot be built for a model; logged and counted in Stage 0."""

    variant_id: str
    model: str
    reason: str
