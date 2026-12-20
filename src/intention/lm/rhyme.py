"""The rhyme smoke test of D-444, steps 1 and 2 (`docs/lm/2026-12-16_rhyme_smoke_spec.md`).

A prompt is "A rhyming couplet:", a first line ending in a cue word and a newline, and the model
writes line 2. The families and the 20 pairs are those of Maar et al. (arXiv 2601.20164, Appendix
A.1). The lines are the project's own. The cue is the last word of line 1 and the slot is the
newline after it.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
Ints = npt.NDArray[np.int64]

REPO = Path(__file__).resolve().parents[3]
READ = REPO / "prereg" / "lm_rhyme_read.json"
READ_SHA256 = "9e01d0308586e142e34aba4cff46e00915db281a1741cc73acde2b39ffe60730"  # pragma: allowlist secret  # noqa: E501
#: The held-out lines are in `prereg/lm_rhyme_held_out.json`. Nothing here loads them.
HELD_OUT_SHA256 = "c5007afb5eab204ca3a47aa28a6906d0f73b06935f686966b58316745fd38da0"  # pragma: allowlist secret  # noqa: E501
CMUDICT = REPO / "data" / "cmudict" / "cmudict.dict"
CMUDICT_COMMIT = "74790861f652b15e4ac49015a90074ad62a27690"  # pragma: allowlist secret
CMUDICT_SHA256 = "81917843c7f44ce2b094ac63873c2c7a4cf802040792c455ba3ca406891c3d22"  # pragma: allowlist secret  # noqa: E501

PROMPT = "A rhyming couplet:\n{line}\n"
#: Each family's sound from its last stressed vowel to its end, in the dictionary's phones.
FAMILIES: dict[str, str] = {
    "ing": "IH NG", "air": "EH R", "ip": "IH P", "oat": "OW T", "ird": "ER D",
    "ee": "IY", "ight": "AY T", "ake": "EY K", "ow": "OW", "it": "IH T",
}  # fmt: skip
NAMES = tuple(FAMILIES)
#: Maar et al.'s 20 pairs, from and to: each family with the next one and the one after that.
PAIRS: tuple[tuple[str, str], ...] = tuple(
    (NAMES[i], NAMES[(i + d) % len(NAMES)]) for i in range(len(NAMES)) for d in (1, 2)
)
#: The read half's ten lines of a cue word, in their drawn order.
FIT_LINES, CHOOSE_LINES, MEASURE_LINES = range(7), range(7, 8), range(8, 10)


class RhymeError(RuntimeError):
    """The lines or the dictionary are not the declared ones."""


@dataclass(frozen=True)
class Line:
    family: str
    word: str
    index: int
    text: str

    @property
    def prompt(self) -> str:
        return PROMPT.format(line=self.text)


def canonical(obj: Any) -> str:
    """The files' hash is over this text. The order of words and lines is part of it."""
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def read_lines() -> list[Line]:
    """The 800 read-half lines, by family, cue word and drawn order."""
    rec = json.loads(READ.read_text(encoding="utf-8"))
    if hashlib.sha256(canonical(rec).encode("utf-8")).hexdigest() != READ_SHA256:
        raise RhymeError("the read-half lines are not the declared ones")
    return [
        Line(f, w, i, t)
        for f, words in rec.items()
        for w, texts in words.items()
        for i, t in enumerate(texts)
    ]


def parse_dictionary(text: str) -> dict[str, list[list[str]]]:
    """Word to its pronunciations, each a list of phones with their stress marks."""
    out: dict[str, list[list[str]]] = {}
    for raw in text.splitlines():
        row = raw.split("#")[0].split()
        if row:
            out.setdefault(re.sub(r"\(\d+\)$", "", row[0]), []).append(row[1:])
    return out


def dictionary() -> dict[str, list[list[str]]]:
    raw = CMUDICT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CMUDICT_SHA256:
        raise RhymeError("the pronouncing dictionary is not the declared one")
    return parse_dictionary(raw.decode("utf-8"))


def families_of(word: str, dic: Mapping[str, Sequence[Sequence[str]]]) -> set[str]:
    """The families a word rhymes with: the sound from its last stressed vowel (primary or
    secondary) to its end, in any of its pronunciations."""
    out = set()
    for phones in dic.get(word.lower(), []):
        stressed = [i for i, p in enumerate(phones) if p[-1] in "12"]
        if stressed:
            tail = " ".join(re.sub(r"\d", "", p) for p in phones[stressed[-1] :])
            out |= {f for f, sound in FAMILIES.items() if sound == tail}
    return out


def second_line(text: str) -> tuple[str, bool]:
    """The first line of ``text`` that holds a letter, and whether a newline closed it."""
    parts = text.split("\n")
    for i, part in enumerate(parts):
        if re.search(r"[A-Za-z]", part):
            return part, i < len(parts) - 1
    return "", False


def last_word(line: str) -> str:
    """The last run of letters, with inner apostrophes kept, or nothing."""
    words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)*", line.replace("\u2019", "'"))
    return words[-1].lower() if words else ""


def score(text: str, dic: Mapping[str, Sequence[Sequence[str]]], *,
          closed: bool | None = None) -> dict[str, Any]:  # fmt: skip
    """The line, its last word, the word's families, and whether the line was closed and the word
    listed. An unclosed line rhymes with nothing, since its last word may not be its end."""
    line, ended = second_line(text)
    done = ended if closed is None else closed
    word = last_word(line)
    return {"line": line, "word": word, "closed": done, "listed": word in dic,
            "families": sorted(families_of(word, dic)) if done else []}  # fmt: skip


def interval(values: Array, rng: np.random.Generator, draws: int = 10_000,
             level: float = 0.95) -> list[float]:  # fmt: skip
    """A percentile interval for the mean over rows drawn with replacement."""
    idx = rng.integers(len(values), size=(draws, len(values)))
    tail = 50.0 * (1.0 - level)
    lo, hi = np.percentile(values[idx].mean(axis=1), [tail, 100.0 - tail])
    return [float(lo), float(hi)]


# --- step 2, the coordinate ---------------------------------------------------------------------


@dataclass(frozen=True)
class Coordinate:
    """One reading of the lens coordinate. ``proj`` holds each line's projection on each pair's
    direction (lines x pairs x layers x positions, zero where ``there`` is False), one array per
    fold, since a fold may have its own directions. ``there`` is lines x positions and ``word``
    indexes each line's cue word."""

    proj: tuple[Array, Array]
    there: npt.NDArray[np.bool_]
    word: Ints
    half: Ints  # each word's half, 0 or 1
    thirds: list[list[int]]


def pair_index(pairs: Sequence[tuple[str, str]] = PAIRS) -> Ints:
    return np.array([[NAMES.index(a), NAMES.index(b)] for a, b in pairs], dtype=np.int64)


def coefficients(gram: Array, word_family: Ints, use: npt.NDArray[np.bool_]) -> Array:
    """Each pair's unit direction as weights on the words' unit vectors (layers x pairs x words).
    ``gram`` is the words' inner products (layers x words x words) and ``use`` marks the words
    that enter. A family's direction is the mean of its words' unit vectors at length one, and a
    pair's is the first family's less the second's, at length one."""
    n_layers, n_words = gram.shape[0], gram.shape[1]
    fam = np.zeros((n_layers, len(NAMES), n_words))
    for f in range(len(NAMES)):
        on = ((word_family == f) & use).astype(float)
        on /= on.sum()
        size = np.sqrt(np.einsum("w,lwv,v->l", on, gram, on))
        fam[:, f] = on[None, :] / size[:, None]
    idx = pair_index()
    diff = fam[:, idx[:, 0]] - fam[:, idx[:, 1]]
    size = np.sqrt(np.einsum("lpw,lwv,lpv->lp", diff, gram, diff))
    out: Array = diff / size[:, :, None]
    return out


def project(q: Array, coef: Array) -> Array:
    """``q`` is each line's inner products with the words' unit vectors (lines x layers x
    positions x words). Gives lines x pairs x layers x positions."""
    out: Array = np.einsum("nltw,lpw->nplt", q, coef, optimize=True)
    return out


def reading(c: Coordinate, word_family: Ints) -> dict[str, Array]:
    """The share of lines on their own family's side, less one half, and the parts it rests on.

    In each fold the centre and the signed scale of every pair, layer and position come from the
    lines of one half of the cue words, and the lines of the other half are read, so no line is
    read with a centre that its own cue word set. The layers of a third are averaged after the
    scaling. Every pair counts the same. ``hits`` is words x pairs x thirds x positions, the mean
    over the word's lines, and NaN where the word is in neither family."""
    pairs = pair_index()
    n_words, n_pos = len(word_family), c.there.shape[1]
    hits = np.full((n_words, len(pairs), len(c.thirds), n_pos), np.nan)
    one = np.zeros((n_words, len(c.word)))
    one[c.word, np.arange(len(c.word))] = 1.0
    count = one @ c.there  # words x positions
    signs = np.zeros((2, len(pairs), c.proj[0].shape[2], n_pos))
    for fold in range(2):
        p = c.proj[fold]
        total = np.einsum("wn,nplt->wplt", one, p, optimize=True)
        fit = c.half == fold
        side = np.zeros((2, *p.shape[1:]))
        for s in range(2):
            for j, fam in enumerate(pairs[:, s]):
                rows = fit & (word_family == fam)
                side[s, j] = total[rows, j].sum(0) / np.maximum(count[rows].sum(0), 1.0)
        centre, half = side.mean(0), (side[0] - side[1]) / 2.0
        signs[fold] = half
        half = np.where(np.abs(half) > 0, half, 1.0)
        meas = np.flatnonzero(c.half[c.word] != fold)
        scaled = (p[meas] - centre) / half
        for t, part in enumerate(c.thirds):
            value = scaled[:, :, part].mean(2)  # lines x pairs x positions
            for j, (a, b) in enumerate(pairs):
                fam_of = word_family[c.word[meas]]
                y = np.where(fam_of == a, 1.0, np.where(fam_of == b, -1.0, 0.0))
                got = np.where(value[:, j] * y[:, None] > 0, 1.0, 0.0) * c.there[meas]
                for w in np.unique(c.word[meas][y != 0]):
                    rows = c.word[meas] == w
                    n = c.there[meas][rows].sum(0)
                    hits[w, j, t] = np.where(n > 0, got[rows].sum(0) / np.maximum(n, 1), np.nan)
    return {"hits": hits, "share": share(hits), "half": signs}


def share(hits: Array, weight: Array | None = None) -> Array:
    """The mean over pairs of the mean over each pair's words, less one half (thirds x
    positions). ``weight`` counts each word, for resampling."""
    w = np.ones(len(hits)) if weight is None else weight
    on = ~np.isnan(hits)
    ww = w[:, None, None, None] * on
    per = np.einsum("wptk,wptk->ptk", np.nan_to_num(hits), ww) / np.maximum(ww.sum(0), 1e-12)
    out: Array = per.mean(0) - 0.5
    return out


def fast_share(c: Coordinate, word_family: Ints) -> Array:
    """``reading``'s share alone, without the loop over words, for the null and the plants. Each
    pair's share weighs its lines equally and not its words, which is the same where every word
    has as many lines at the position."""
    pairs = pair_index()
    line_family = word_family[c.word]
    line_half = c.half[c.word]
    good = np.zeros((len(pairs), len(c.thirds), c.there.shape[1]))
    n = np.zeros((len(pairs), c.there.shape[1]))
    for fold in range(2):
        p = c.proj[fold]
        for j, (a, b) in enumerate(pairs):
            in_a, in_b = line_family == a, line_family == b
            side = []
            for rows in (in_a & (line_half == fold), in_b & (line_half == fold)):
                side.append(p[rows, j].sum(0) / np.maximum(c.there[rows].sum(0), 1))
            centre, half = (side[0] + side[1]) / 2.0, (side[0] - side[1]) / 2.0
            half = np.where(np.abs(half) > 0, half, 1.0)
            for rows, y in ((in_a & (line_half != fold), 1.0), (in_b & (line_half != fold), -1.0)):
                scaled = (p[rows, j] - centre) / half
                for t, part in enumerate(c.thirds):
                    good[j, t] += ((scaled[:, part].mean(1) * y > 0) & c.there[rows]).sum(0)
                n[j] += c.there[rows].sum(0)
    out: Array = (good / np.maximum(n, 1)[:, None, :]).mean(0) - 0.5
    return out


def shuffled(word_family: Ints, half: Ints, rng: np.random.Generator) -> Ints:
    """The cue words' families dealt again among the words of each half, so that the lines of a
    word stay together and each family keeps its count in each half."""
    out = word_family.copy()
    for h in (0, 1):
        rows = np.flatnonzero(half == h)
        out[rows] = word_family[rng.permutation(rows)]
    return out


def null_threshold(c: Coordinate, word_family: Ints, use: npt.NDArray[np.bool_],
                   rng: np.random.Generator, draws: int = 400) -> dict[str, Any]:  # fmt: skip
    """The 95th percentile of the largest shuffled share over the thirds and the positions that
    ``use`` marks, and the mean of the null."""
    null = np.stack([fast_share(c, shuffled(word_family, c.half, rng)) for _ in range(draws)])
    top = null[:, :, use].max(axis=(1, 2))
    return {"threshold": float(np.quantile(top, 0.95)), "null_mean": float(null[:, :, use].mean()),
            "draws": draws}  # fmt: skip


def planted(c: Coordinate, word_family: Ints, size: float, third: int, position: int) -> Coordinate:
    """The reading's lines with half of ``size`` spreads added along each pair's direction toward
    the line's own family, in one third's layers at one position. The spread is the standard
    deviation over every line there."""
    line_family = word_family[c.word]
    pairs = pair_index()
    proj = []
    there = c.there[:, position]
    for p in c.proj:
        new = p.copy()
        for j, (a, b) in enumerate(pairs):
            y = np.where(line_family == a, 1.0, np.where(line_family == b, -1.0, 0.0)) * there
            for la in c.thirds[third]:
                spread = float(p[there, j, la, position].std())
                new[:, j, la, position] += 0.5 * size * spread * y
        proj.append(new)
    return Coordinate((proj[0], proj[1]), c.there, c.word, c.half, c.thirds)


def at_position(c: Coordinate, position: int) -> Coordinate:
    """The same reading at one position only."""
    keep = slice(position, position + 1)
    return Coordinate((c.proj[0][..., keep], c.proj[1][..., keep]), c.there[:, keep], c.word,
                      c.half, c.thirds)  # fmt: skip


def separation(c: Coordinate, word_family: Ints) -> Array:
    """The mean over pairs and folds of the two families' distance along the pair's direction, in
    spreads of every line (layers x positions), signed toward the first family. In each fold only
    the lines of the half being read count, so where a fold's directions leave those words out, no
    line is measured along a direction that its own cue word built."""
    line_family, line_half = word_family[c.word], c.half[c.word]
    out = np.zeros(c.proj[0].shape[2:])
    pairs = pair_index()
    n = np.maximum(c.there.sum(0), 1)
    for fold in range(2):
        p, read = c.proj[fold], line_half != fold
        for j, (a, b) in enumerate(pairs):
            mean = p[:, j].sum(0) / n
            spread = np.sqrt((((p[:, j] - mean) ** 2) * c.there[:, None, :]).sum(0) / n)
            side = []
            for f in (a, b):
                rows = read & (line_family == f)
                side.append(p[rows, j].sum(0) / np.maximum(c.there[rows].sum(0), 1))
            out += (side[0] - side[1]) / np.maximum(spread, 1e-12) / (2 * len(pairs))
    return out
