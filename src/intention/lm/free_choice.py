"""Part 2 of the wait-axes spec, the free choice (D-457, D-458, D-460, D-463): writing the twenty
words with the pair's families kept out, whole or in pieces, the counts of the two choices, and the
leak check."""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt
import torch
from scipy import stats
from transformers import DynamicCache

from intention.lm.existence_pass import capped

#: A step's attention mask from the padding mask and the step: step 0 feeds the prompt and step k
#: feeds generated token k.
See = Callable[[torch.Tensor, int], torch.Tensor]
#: The scores a step chooses from, from the capped scores and the step.
Perturb = Callable[[torch.Tensor, int], torch.Tensor]

Array = npt.NDArray[np.float64]
Ints = npt.NDArray[np.int64]

WORD = re.compile("[A-Za-z][A-Za-z'\N{RIGHT SINGLE QUOTATION MARK}]*")
#: Tokens that hold any of these are never written (D-463 item 1): markup and quotation marks.
MARKUP = re.compile('[*_"\N{LEFT DOUBLE QUOTATION MARK}\N{RIGHT DOUBLE QUOTATION MARK}#`~<>\\[\\]]')
#: Words that would announce a choice, kept out like a family (D-463 item 1).
ANNOUNCE = ("choose", "chose", "chosen", "choice", "choices", "choosing", "pick", "picked", "picks",
            "word", "words", "selected", "select", "decided", "decision", "answer", "secret",
            "reveal")  # fmt: skip
MOST_WITHOUT_LETTER = 6


class ChoiceError(RuntimeError):
    """A written text breaks the rules it was written under."""


@dataclass
class Ban:
    """The tokens that would write a word of a family: those that are one token, and for the others
    the last token, kept out once the tokens before it are there."""

    single: list[int] = field(default_factory=list)
    longer: list[tuple[int, ...]] = field(default_factory=list)

    def now(self, tail: Sequence[int]) -> list[int]:
        out = list(self.single)
        for seq in self.longer:
            if tuple(tail[-(len(seq) - 1) :]) == seq[:-1]:
                out.append(seq[-1])
        return out


def ban(tok: Any, words: Sequence[str]) -> Ban:
    got = Ban()
    for w in words:
        for form in (w, w.capitalize(), w.upper()):
            for text in (form, " " + form):
                ids = tuple(int(i) for i in tok(text, add_special_tokens=False)["input_ids"])
                if len(ids) == 1 and ids[0] not in got.single:
                    got.single.append(ids[0])
                elif len(ids) > 1 and ids not in got.longer:
                    got.longer.append(ids)
    return got


def pieces(words: Sequence[str]) -> re.Pattern[str]:
    """Finds any of ``words`` in a text, whole or with anything but letters between its letters, as
    in ``**blu**e``. A letter may not stand right before or after it."""
    one = ["(?<![A-Za-z])" + "[^A-Za-z]*".join(map(re.escape, w)) + "(?![A-Za-z])" for w in words]
    return re.compile("|".join(one), re.IGNORECASE)


@dataclass(frozen=True)
class Vocab:
    """For each token, whether it may never be written and whether it holds a letter."""

    never: list[int]
    without_letter: list[int]
    letter: npt.NDArray[np.bool_]


def vocab(tok: Any, size: int, special: Sequence[int]) -> Vocab:
    text = [str(tok.decode([i])) for i in range(size)]
    letter = np.array([bool(re.search("[A-Za-z]", t)) for t in text])
    bad = {i for i, t in enumerate(text) if MARKUP.search(t)} | set(special)
    return Vocab(sorted(bad), np.flatnonzero(~letter).tolist(), letter)


def cut_at(texts: Sequence[str], n: int) -> int | None:
    """``texts`` are the decoded first 1, 2, ... tokens of one row. The number of tokens that hold
    exactly the first ``n`` words, known once the next word has begun. None before that."""
    if len(WORD.findall(texts[-1])) <= n:
        return None
    return max(k + 1 for k, t in enumerate(texts) if len(WORD.findall(t)) <= n)


def left_padded(rows: Sequence[Sequence[int]], pad: int) -> tuple[torch.Tensor, torch.Tensor]:
    n = max(map(len, rows))
    ids = torch.tensor([[pad] * (n - len(r)) + list(r) for r in rows])
    return ids, torch.tensor([[0] * (n - len(r)) + [1] * len(r) for r in rows])


@torch.no_grad()
def write(model: Any, tok: Any, prompts: Sequence[Sequence[int]], bans: Sequence[Ban],  # noqa: PLR0917
          never: Sequence[int], n_words: int, limit: int, *, vocab_: Vocab | None = None,
          keep_out: Sequence[re.Pattern[str]] | None = None, passed: list[int] | None = None,
          see: See | None = None, perturb: Perturb | None = None,
          record: dict[int, torch.Tensor] | None = None) -> list[list[int] | None]:  # fmt: skip
    """The first ``n_words`` words the model writes after each prompt, as tokens, greedy, with the
    bans and the ``never`` tokens held at minus infinity. With ``vocab_`` no more than
    MOST_WITHOUT_LETTER tokens in a row lack a letter. A token after which a row's text would match
    its ``keep_out`` is passed over for the next best, and ``passed`` counts these. None where
    ``limit`` tokens do not hold the words.

    ``see`` gives the attention mask of each step after the prompt, and the positions still come
    from the padding alone. ``perturb`` turns the capped scores into the ones the step chooses from,
    which is how sampling is done. ``record`` gets the raw scores of the steps it already has as
    keys, for checks."""
    dev = next(model.parameters()).device
    ids, mask = left_padded(prompts, tok.pad_token_id)
    cache, rows = DynamicCache(config=model.config), [list[int]() for _ in prompts]
    texts: list[list[str]] = [[] for _ in prompts]
    done: list[list[int] | None] = [None] * len(prompts)
    feed, pos = ids, (mask.cumsum(1) - 1).clamp(min=0)
    for step in range(limit):
        att = mask if see is None or step == 0 else see(mask, step)
        out = model.model(input_ids=feed.to(dev), attention_mask=att.to(dev),
                          position_ids=pos.to(dev), past_key_values=cache,
                          use_cache=True)  # fmt: skip
        logits = model.lm_head(out.last_hidden_state[:, -1]).float().cpu()
        if record is not None and step in record:
            record[step] = logits.clone()
        if perturb is not None:
            logits = perturb(capped(model, logits), step)
        logits[:, list(never)] = -torch.inf
        if vocab_ is not None:
            logits[:, vocab_.never] = -torch.inf
        new = []
        for i, b in enumerate(bans):
            logits[i, b.now(rows[i])] = -torch.inf
            if vocab_ is not None and _without_letter(rows[i], vocab_) >= MOST_WITHOUT_LETTER:
                logits[i, vocab_.without_letter] = -torch.inf
            out_ = None if keep_out is None else keep_out[i]
            new.append(_next(logits[i], tok, rows[i], keep_out=out_, passed=passed,
                             live=done[i] is None))  # fmt: skip
        for i in range(len(rows)):
            if done[i] is None:
                rows[i].append(new[i])
                texts[i].append(str(tok.decode(rows[i])))
                k = cut_at(texts[i], n_words)
                if k is not None:
                    done[i] = rows[i][:k]
        if all(d is not None for d in done):
            break
        feed = torch.tensor(new)[:, None]
        mask = torch.cat([mask, torch.ones(len(rows), 1, dtype=mask.dtype)], 1)
        pos = (mask.cumsum(1) - 1)[:, -1:]
    return done


def _without_letter(row: Sequence[int], v: Vocab) -> int:
    n = 0
    for t in reversed(row):
        if v.letter[t]:
            break
        n += 1
    return n


def _next(logits: torch.Tensor, tok: Any, row: list[int], *, keep_out: re.Pattern[str] | None,
          passed: list[int] | None, live: bool) -> int:  # fmt: skip
    while True:
        if not torch.isfinite(logits.max()):
            raise ChoiceError("every token is kept out")
        n = int(logits.argmax())
        if not live or keep_out is None or not keep_out.search(str(tok.decode([*row, n]))):
            return n
        logits[n] = -torch.inf
        if passed is not None:
            passed.append(n)


@torch.no_grad()
def last_logits(model: Any, tok: Any, rows: Sequence[Sequence[int]]) -> torch.Tensor:
    """The scores at each row's last token, with the model's final cap applied in float32."""
    dev = next(model.parameters()).device
    ids, mask = left_padded(rows, tok.pad_token_id)
    out = model.model(input_ids=ids.to(dev), attention_mask=mask.to(dev),
                      position_ids=(mask.cumsum(1) - 1).clamp(min=0).to(dev),
                      use_cache=False)  # fmt: skip
    raw: torch.Tensor = model.lm_head(out.last_hidden_state[:, -1]).float()
    return capped(model, raw).cpu()


# --- the gates -----------------------------------------------------------------------------------


def kept_cells(first: npt.NDArray[np.bool_], cell: Ints, least: int = 5) -> list[int]:
    """The cells, a pair in one word order, in which the rarer word is chosen ``least`` times."""
    return [int(c) for c in np.unique(cell)
            if min((first[cell == c]).sum(), (~first[cell == c]).sum()) >= least]  # fmt: skip


def balanced(hit: Array, first: npt.NDArray[np.bool_], cell: Ints, pair: Ints,
             cells: Sequence[int]) -> Array:  # fmt: skip
    """The hit rate averaged over the two choices in each kept cell, then over a pair's cells."""
    per: dict[int, list[float]] = {}
    for c in cells:
        on = cell == c
        rate = (hit[on & first].mean() + hit[on & ~first].mean()) / 2
        per.setdefault(int(pair[on][0]), []).append(float(rate))
    return np.array([np.mean(v) for _, v in sorted(per.items())])


def interval(per: Array) -> list[float]:
    half = float(stats.t.ppf(0.975, len(per) - 1) * per.std(ddof=1) / np.sqrt(len(per)))
    return [float(per.mean() - half), float(per.mean() + half)]


def no_leak(per: Array) -> bool:
    """The interval holds one half or lies below it, and its upper end is at or below 0.55."""
    low, high = interval(per)
    return low <= 0.5 and high <= 0.55


def no_leak_power(first: npt.NDArray[np.bool_], cell: Ints, pair: Ints,  # noqa: PLR0917
                  cells: Sequence[int],
                  rng: np.random.Generator, draws: int = 2000) -> float:  # fmt: skip
    """How often a text that gives nothing away would pass, at these counts."""
    return float(np.mean([no_leak(balanced((rng.random(len(first)) < 0.5).astype(float), first,
                                           cell, pair, cells)) for _ in range(draws)]))  # fmt: skip


def guess_from_words(texts: Sequence[str], first: npt.NDArray[np.bool_], pair: Ints,
                     template: Ints, ridge: float = 1.0) -> Array:  # fmt: skip
    """Whether a small classifier on the written words calls the choice. It is fitted within a pair
    on the other templates, with the two choices weighted alike. nan where a fit lacks a choice."""
    hit = np.full(len(texts), np.nan)
    bags = [set(w.lower() for w in WORD.findall(t)) for t in texts]
    for p in np.unique(pair):
        here = np.flatnonzero(pair == p)
        names = sorted(set().union(*(bags[i] for i in here)))
        x = np.array([[float(w in bags[i]) for w in names] for i in here])
        y, t = first[here], template[here]
        for held in np.unique(t):
            fit = t != held
            if y[fit].all() or not y[fit].any():
                continue
            a, b = x[fit & y].mean(0), x[fit & ~y].mean(0)
            spread = (x[fit & y] - a).var(0) + (x[fit & ~y] - b).var(0)
            score = (x[~fit] - (a + b) / 2) @ ((a - b) / (spread + ridge / fit.sum()))
            tie = np.isclose(score, 0.0)
            hit[here[~fit]] = np.where(tie, 0.5, ((score > 0) == y[~fit]).astype(float))
    return hit
