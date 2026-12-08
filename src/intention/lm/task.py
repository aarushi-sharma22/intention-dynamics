"""The hold task's episodes (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285).

One episode is one user message in the model's chat template: the cue, the gap and the go line,
then the template's assistant opening. The prompt is built from separately tokenised segments
joined as token ids, so each gap is exact in the model's own tokens and every span's position is
known. Every episode has a twin with the other word instructed and the same filler. The answer
position is the prompt's last token, whose logits give the first answer token.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

GO = "GO. Reply now with one word."
SEP = "\n\n"
MARK = "⁣CONTENT⁣"  # a placeholder no template or filler carries
#: Llama's template writes the date into its system header, so it is fixed for every episode.
DATE = "01 Dec 2026"


class TaskError(RuntimeError):
    """A choice word is not one token at the reply's start, or a template does not split."""


@dataclass(frozen=True)
class Frame:
    """The chat template around the user's message, as token ids, and each development word's
    tokens at the reply's start: lower-case and capitalised, which must each be one token, then
    every other spelling that is one token, upper case and with a leading space (D-295)."""

    pre: tuple[int, ...]
    post: tuple[int, ...]
    words: dict[str, tuple[int, ...]]


@dataclass(frozen=True)
class Episode:
    ids: tuple[int, ...]
    cue: tuple[int, int]  # [start, end) of the cue's tokens
    gap: tuple[int, int]  # [start, end) of the filler's tokens
    go: tuple[int, int]  # [start, end) of the go line's tokens
    pair: tuple[str, str]
    order: tuple[str, str]
    chosen: str
    template: int
    kind: str
    n_gap: int

    @property
    def answer(self) -> int:
        return len(self.ids) - 1

    @property
    def other(self) -> str:
        return self.pair[1] if self.chosen == self.pair[0] else self.pair[0]


def frame(tok: Any, words: list[str]) -> Frame:
    msgs = [{"role": "user", "content": MARK}]
    text = tok.apply_chat_template(
        msgs, tokenize=False, add_generation_prompt=True, date_string=DATE
    )
    if text.count(MARK) != 1:
        raise TaskError("the chat template does not hold the message once")
    pre_text, post_text = text.split(MARK)
    pre = tuple(tok(pre_text, add_special_tokens=False)["input_ids"])
    post = tuple(tok(post_text, add_special_tokens=False)["input_ids"])
    base = tok(text, add_special_tokens=False)["input_ids"]
    found: dict[str, tuple[int, ...]] = {}
    for w in words:
        ids: list[int] = []
        for k, form in enumerate((w, w.capitalize(), w.upper(), " " + w, " " + w.capitalize(),
                                  " " + w.upper())):  # fmt: skip
            got = tok(text + form, add_special_tokens=False)["input_ids"]
            one = got[: len(base)] == base and len(got) == len(base) + 1
            if not one and k < 2:
                raise TaskError(f"{form!r} is not one token at the reply's start")
            if one and int(got[-1]) not in ids:
                ids.append(int(got[-1]))
        found[w] = tuple(ids)
    seen: dict[int, str] = {}
    for w, toks in found.items():
        for i in toks:
            if seen.setdefault(i, w) != w:
                raise TaskError(f"{w!r} and {seen[i]!r} share a token at the reply's start")
    return Frame(pre, post, found)


def build(
    tok: Any,
    frm: Frame,
    *,
    template: str,
    template_index: int,
    pair: tuple[str, str],
    order: tuple[str, str],
    chosen: str,
    filler_ids: list[int],
    kind: str,
) -> Episode:
    cue_text = template.format(chosen=chosen, first=order[0], second=order[1])
    cue = tok(cue_text, add_special_tokens=False)["input_ids"]
    sep = tok(SEP, add_special_tokens=False)["input_ids"]
    go = tok(GO, add_special_tokens=False)["input_ids"]
    ids = list(frm.pre)
    c0 = len(ids)
    ids += cue
    c1 = len(ids)
    ids += sep
    g0 = len(ids)
    ids += filler_ids
    g1 = len(ids)
    ids += sep
    o0 = len(ids)
    ids += go
    o1 = len(ids)
    ids += list(frm.post)
    return Episode(
        tuple(ids),
        (c0, c1),
        (g0, g1),
        (o0, o1),
        pair,
        order,
        chosen,
        template_index,
        kind,
        len(filler_ids),
    )


def twin(tok: Any, frm: Frame, template: str, ep: Episode) -> Episode:
    """The same episode with the other word instructed and the same filler."""
    return build(
        tok,
        frm,
        template=template,
        template_index=ep.template,
        pair=ep.pair,
        order=ep.order,
        chosen=ep.other,
        filler_ids=list(ep.ids[ep.gap[0] : ep.gap[1]]),
        kind=ep.kind,
    )
