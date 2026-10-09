"""Render chat messages through a model's template and map character spans to tokens.

Boundary policy (issue m1-episode):
- A token belongs to a span if its character range overlaps the span's characters.
- Fast tokenizers include a word's leading space in its token (e.g. ``' battery'``), so a
  span's first token may carry the separating space before it.
- No token may overlap two spans, and decoding a span's tokens must give back exactly the
  span text (ignoring that leading space). Either failure raises :class:`BoundaryError`
  instead of silently mis-assigning tokens.
- The rendered text is re-tokenised and must equal the template's own token ids.
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from intention.tasks.episode import Span


class BoundaryError(ValueError):
    """A span could not be mapped to tokens cleanly."""


@dataclass(frozen=True)
class Rendered:
    text: str
    input_ids: tuple[int, ...]
    offsets: tuple[tuple[int, int], ...]


def render(
    tokenizer: Any,
    messages: Sequence[Mapping[str, str]],
    chat_template_kwargs: Mapping[str, Any],
    add_generation_prompt: bool = True,
) -> Rendered:
    kwargs = dict(chat_template_kwargs)
    text = tokenizer.apply_chat_template(
        list(messages), tokenize=False, add_generation_prompt=add_generation_prompt, **kwargs
    )
    templ = tokenizer.apply_chat_template(
        list(messages), tokenize=True, add_generation_prompt=add_generation_prompt, **kwargs
    )
    template_ids = list(templ["input_ids"] if hasattr(templ, "keys") else templ)
    enc = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    ids = list(enc["input_ids"])
    if ids != template_ids:
        raise BoundaryError("re-tokenising the rendered text does not reproduce the template ids")
    return Rendered(text, tuple(ids), tuple((int(a), int(b)) for a, b in enc["offset_mapping"]))


def locate_once(text: str, needle: str, what: str) -> int:
    """Char offset of ``needle`` in ``text``; it must occur exactly once."""
    first = text.find(needle)
    if first < 0:
        raise BoundaryError(f"{what} not found verbatim in the rendered template")
    if text.find(needle, first + 1) >= 0:
        raise BoundaryError(f"{what} occurs more than once in the rendered template")
    return first


def char_span_to_tokens(rendered: Rendered, name: str, c0: int, c1: int) -> Span:
    """Map characters ``[c0, c1)`` to the tokens that overlap them."""
    idx = [i for i, (a, b) in enumerate(rendered.offsets) if b > a and a < c1 and b > c0]
    if not idx:
        raise BoundaryError(f"span {name}: no tokens overlap characters [{c0}, {c1})")
    if idx != list(range(idx[0], idx[-1] + 1)):
        raise BoundaryError(f"span {name}: overlapping tokens are not contiguous")
    return Span(name, idx[0], idx[-1] + 1)


def check_round_trip(tokenizer: Any, rendered: Rendered, span: Span, expected: str) -> None:
    decoded = tokenizer.decode(list(rendered.input_ids[span.start : span.end]))
    if decoded.strip() != expected.strip():
        raise BoundaryError(
            f"span {span.name}: tokens decode to {decoded!r}, expected {expected!r} "
            "(a token straddles the span boundary)"
        )


def check_disjoint(spans: Sequence[Span]) -> None:
    ordered = sorted(spans, key=lambda s: s.start)
    for a, b in itertools.pairwise(ordered):
        if a.end > b.start:
            raise BoundaryError(f"spans {a.name} and {b.name} share a token")
