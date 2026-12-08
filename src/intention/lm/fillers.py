"""The gap's three kinds of filler, each exactly n tokens of the model's own tokenizer
(`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285).

- Neutral prose: a window of a Project Gutenberg book, drawn again if any word of the episode's pair
  appears in it, in any case.
- Prose with lures: a neutral window with the pair's two words placed in short carrier sentences,
  equal in number for the two words, at one mention per 128 tokens (low) or per 32 (high), from a
  gap of 64 tokens up, at least one mention of each word.
- A transcript: question and answer turns from SQuAD 1.1's validation set, written as "Q:" and "A:"
  lines, a turn drawn again if it carries a word of the pair. With a source half given, every turn
  comes from that half of the turns, the placebo's attribute (D-295).

Since D-295 a window or turn is also drawn again when any of its tokens is a pair word in any
spelling, which a whole-word match on the text misses inside longer words such as "Coldplay".

The sources are read from `data/raw/lm_smoke/` and checked against the hashes in the listing
`reports/lm/smoke/sources.md` before any is used.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SOURCES = REPO / "reports" / "lm" / "smoke" / "sources.md"
BOOKS = (
    "gutenberg_1342.txt",
    "gutenberg_84.txt",
    "gutenberg_1661.txt",
    "gutenberg_98.txt",
    "gutenberg_2701.txt",
)
SQUAD = "squad_v1.1_dev.json"
DENSITY = {"low": 1 / 128, "high": 1 / 32}
CARRIERS = (
    "The note read {w}.",
    "Someone said {w} once.",
    "A sign showed the word {w}.",
    "The label said {w}.",
)
MAX_DRAWS = 500


class FillerError(RuntimeError):
    """A source differs from its recorded hash, or no window clear of the pair's words was found."""


@dataclass
class Corpus:
    """The books' bodies and the transcript's turns, with each tokenizer's ids kept once made."""

    books: list[str]
    turns: list[str]
    _ids: dict[int, list[np.ndarray]] = field(default_factory=dict)
    _vocab: dict[int, dict[str, set[int]]] = field(default_factory=dict)

    def word_ids(self, tok: Any, pair: tuple[str, str]) -> set[int]:
        """Every token whose text, less spaces and the SentencePiece marker, is a word of the
        pair in any case."""
        key = id(tok)
        if key not in self._vocab:
            table: dict[str, set[int]] = {}
            for i in range(len(tok)):
                t = tok.decode([i]).strip().replace("\u2581", "").lower()
                if t.isalpha():
                    table.setdefault(t, set()).add(i)
            self._vocab[key] = table
        return self._vocab[key].get(pair[0], set()) | self._vocab[key].get(pair[1], set())

    def book_ids(self, tok: Any) -> list[np.ndarray]:
        key = id(tok)
        if key not in self._ids:
            self._ids[key] = [
                np.asarray(tok(b, add_special_tokens=False)["input_ids"], dtype=np.int64)
                for b in self.books
            ]
        return self._ids[key]


def body(text: str) -> str:
    """A Gutenberg file's text between its START and END lines."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.startswith("*** START OF")), -1)
    end = next((i for i, ln in enumerate(lines) if ln.startswith("*** END OF")), len(lines))
    return "\n".join(lines[start + 1 : end]).strip()


def listed_hashes() -> dict[str, str]:
    """File name to SHA-256, from the sources' markdown listing."""
    out = {}
    for line in SOURCES.read_text(encoding="utf-8").splitlines():
        cells = [c.strip(" `") for c in line.split("|")]
        if len(cells) > 5 and cells[1].endswith((".txt", ".json")):
            out[cells[1]] = cells[5].split()[0].strip("`")
    return out


def load_corpus(root: Path | None = None) -> Corpus:
    root = root or REPO / "data" / "raw" / "lm_smoke"
    rec = listed_hashes()
    for name in (*BOOKS, SQUAD):
        got = hashlib.sha256((root / name).read_bytes()).hexdigest()
        if got != rec.get(name):
            raise FillerError(f"{name} differs from its recorded SHA-256")
    books = [body((root / b).read_text(encoding="utf-8-sig")) for b in BOOKS]
    squad = json.loads((root / SQUAD).read_text(encoding="utf-8"))
    turns = []
    for article in squad["data"]:
        for para in article["paragraphs"]:
            for qa in para["qas"]:
                answer = qa["answers"][0]["text"] if qa["answers"] else ""
                turns.append(f"Q: {qa['question'].strip()}\nA: {answer.strip()}\n")
    return Corpus(books, turns)


def pattern(pair: tuple[str, str]) -> re.Pattern[str]:
    return re.compile(r"\b(" + "|".join(map(re.escape, pair)) + r")\b", re.IGNORECASE)


def neutral(
    tok: Any, n: int, pair: tuple[str, str], rng: np.random.Generator, corpus: Corpus
) -> list[int]:
    if n == 0:
        return []
    pat = pattern(pair)
    books = corpus.book_ids(tok)
    bad = corpus.word_ids(tok, pair)
    for _ in range(MAX_DRAWS):
        ids = books[int(rng.integers(len(books)))]
        start = int(rng.integers(0, ids.size - n))
        window = ids[start : start + n]
        if not pat.search(tok.decode(window)) and not bad.intersection(window.tolist()):
            return [int(i) for i in window]
    raise FillerError(f"no neutral window of {n} tokens clear of {pair}")


def lure(
    tok: Any,
    n: int,
    pair: tuple[str, str],
    density: str,
    *,
    rng: np.random.Generator,
    corpus: Corpus,
) -> list[int]:
    """A neutral window with carrier sentences for both words, equal in number, spread evenly."""
    each = max(1, round(n * DENSITY[density] / 2))
    words = [pair[0]] * each + [pair[1]] * each
    rng.shuffle(words)
    carriers = [
        tok(
            " " + CARRIERS[int(rng.integers(len(CARRIERS)))].format(w=w) + " ",
            add_special_tokens=False,
        )["input_ids"]
        for w in words
    ]
    room = n - sum(len(c) for c in carriers)
    if room < 0:
        raise FillerError(f"{len(carriers)} carriers do not fit in {n} tokens")
    base = neutral(tok, room, pair, rng, corpus)
    cuts = np.linspace(0, room, len(carriers) + 2)[1:-1].round().astype(int)
    out: list[int] = []
    last = 0
    for cut, c in zip(cuts, carriers, strict=True):
        out += base[last:cut] + list(c)
        last = int(cut)
    out += base[last:]
    assert len(out) == n
    return out


def transcript(
    tok: Any,
    n: int,
    pair: tuple[str, str],
    rng: np.random.Generator,
    corpus: Corpus,
    *,
    half: int | None = None,
) -> list[int]:
    if n == 0:
        return []
    pat = pattern(pair)
    bad = corpus.word_ids(tok, pair)
    mid = len(corpus.turns) // 2
    lo, hi = (
        (0, len(corpus.turns))
        if half is None
        else ((0, mid) if half == 0 else (mid, len(corpus.turns)))
    )
    out: list[int] = []
    for _ in range(MAX_DRAWS * 20):
        turn = corpus.turns[int(rng.integers(lo, hi))]
        if pat.search(turn):
            continue
        ids = tok(turn, add_special_tokens=False)["input_ids"]
        if bad.intersection(ids):
            continue
        out += ids
        if len(out) >= n:
            return [int(i) for i in out[:n]]
    raise FillerError(f"no transcript of {n} tokens clear of {pair}")


def filler(
    kind: str,
    tok: Any,
    n: int,
    pair: tuple[str, str],
    *,
    rng: np.random.Generator,
    corpus: Corpus,
    half: int | None = None,
) -> list[int]:
    if kind == "neutral":
        return neutral(tok, n, pair, rng, corpus)
    if kind in ("lure low", "lure high"):
        return lure(tok, n, pair, kind.split()[1], rng=rng, corpus=corpus)
    if kind == "transcript":
        return transcript(tok, n, pair, rng, corpus, half=half)
    raise FillerError(f"no filler kind {kind!r}")
