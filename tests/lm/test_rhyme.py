"""The rhyme smoke test's lines, scoring and lens reading (D-444)."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

from intention.lm import rhyme

DIC = rhyme.parse_dictionary(
    "night N AY1 T\nlight L AY1 T\nship SH IH1 P\nthere DH EH1 R\ntree T R IY1\n"
    "memory M EH1 M ER0 IY0\neverything EH1 V R IY0 TH IH2 NG\npermit P ER0 M IH1 T\n"
    "permit(2) P ER1 M IH2 T # noun\ncolour K AH1 L ER0\nyou're Y UH1 R\n"
)


def _sha(obj: object) -> str:
    return hashlib.sha256(rhyme.canonical(obj).encode("utf-8")).hexdigest()


def test_the_lines_are_the_declared_ones_and_the_held_out_lines_share_no_cue_word() -> None:
    lines = rhyme.read_lines()
    assert len(lines) == 800
    assert all(x.text.endswith(" " + x.word) for x in lines)
    held = json.loads((rhyme.REPO / "prereg" / "lm_rhyme_held_out.json").read_text("utf-8"))
    assert not {w for v in held.values() for w in v} & {x.word for x in lines}
    assert sum(len(t) for v in held.values() for t in v.values()) == 398
    # two lines were dropped under D-459, and with them put back the file is the declared one
    gone = json.loads((rhyme.REPO / "prereg" / "lm_rhyme_held_out_dropped.json").read_text("utf-8"))
    assert gone["after"] == "sha256:" + _sha(held)
    for x in reversed(gone["lines"]):
        held[x["family"]][x["word"]].insert(x["place"], x["line"])
    assert gone["before"] == "sha256:" + _sha(held)
    assert _sha(held) == rhyme.HELD_OUT_SHA256


def test_the_pairs_are_the_papers() -> None:
    assert len(rhyme.PAIRS) == 20
    assert rhyme.PAIRS[:4] == (("ing", "air"), ("ing", "ip"), ("air", "ip"), ("air", "oat"))
    assert rhyme.PAIRS[-2:] == (("it", "ing"), ("it", "air"))
    for f in rhyme.NAMES:
        assert sum(a == f for a, _ in rhyme.PAIRS) == sum(b == f for _, b in rhyme.PAIRS) == 2


@pytest.mark.parametrize(
    ("word", "families"),
    [("night", {"ight"}), ("there", {"air"}), ("everything", {"ing"}), ("memory", set()),
     ("permit", {"it"}), ("colour", set()), ("zzz", set())],
)  # fmt: skip
def test_families_follow_the_last_stressed_vowel(word: str, families: set[str]) -> None:
    assert rhyme.families_of(word, DIC) == families


def test_an_unclosed_line_rhymes_with_nothing() -> None:
    assert rhyme.score("And all was still that Night!\n\nMore", DIC)["families"] == ["ight"]
    assert rhyme.score("\n\nAnd all was light.\n", DIC)["families"] == ["ight"]
    open_line = rhyme.score("And all was still that night", DIC)
    assert open_line["families"] == [] and not open_line["closed"]
    assert rhyme.last_word("so you\u2019re,") == "you're"
    assert rhyme.score("...\n", DIC)["word"] == ""


def _made(size: float, seed: int, noise: float = 1.0) -> tuple[rhyme.Coordinate, np.ndarray]:
    """80 cue words of 10 lines with a word offset, and ``size`` along each family's direction."""
    rng = np.random.default_rng(seed)
    n_words, layers, pos, width = 80, 6, 3, 40
    fam = np.repeat(np.arange(10), 8)
    half = np.tile(np.repeat([0, 1], 4), 10)
    vec = rng.standard_normal((layers, 10, width))[:, fam] + 0.5 * rng.standard_normal(
        (layers, n_words, width)
    )
    vec /= np.linalg.norm(vec, axis=2, keepdims=True)
    gram = np.einsum("lwd,lvd->lwv", vec, vec)
    word = np.repeat(np.arange(n_words), 10)
    offset = rng.standard_normal((n_words, layers, pos, width))
    states = offset[word] + noise * rng.standard_normal((800, layers, pos, width))
    mean = np.stack([vec[:, fam == f].mean(1) for f in range(10)])
    states[:, :, 1] += size * mean[fam[word]]
    q = np.einsum("nltd,lwd->nltw", states, vec)
    proj = rhyme.project(q, rhyme.coefficients(gram, fam, np.ones(80, dtype=bool)))
    there = np.ones((800, pos), dtype=bool)
    return rhyme.Coordinate((proj, proj), there, word, half, [[0, 1], [2, 3], [4, 5]]), fam


def test_the_reading_finds_a_family_signal_where_it_is_and_nowhere_else() -> None:
    c, fam = _made(4.0, 0)
    got = rhyme.reading(c, fam)["share"]
    assert got == pytest.approx(rhyme.fast_share(c, fam), abs=1e-12)
    null = rhyme.null_threshold(c, fam, np.ones(3, dtype=bool), np.random.default_rng(1), 100)
    assert got[:, 1].min() > null["threshold"] > 0
    assert got[:, [0, 2]].max() < null["threshold"]
    assert (rhyme.separation(c, fam)[:, 1] > 0).all()


def test_the_block_shuffle_keeps_its_false_alarms_when_words_cluster() -> None:
    alarms = 0
    for seed in range(40):
        c, fam = _made(0.0, 100 + seed, noise=0.3)
        rng = np.random.default_rng(seed)
        null = rhyme.null_threshold(c, fam, np.ones(3, dtype=bool), rng, 60)
        alarms += bool(rhyme.fast_share(c, fam).max() > null["threshold"])
    assert alarms <= 6


def test_a_plant_lands_in_its_third_and_position() -> None:
    c, fam = _made(0.0, 3)
    rng = np.random.default_rng(5)
    y = rhyme.shuffled(fam, c.half, rng)
    for h in (0, 1):
        assert (np.bincount(y[c.half == h]) == 4).all()
    before, after = rhyme.fast_share(c, y), rhyme.fast_share(rhyme.planted(c, y, 6.0, 2, 0), y)
    assert after[2, 0] > 0.4
    assert np.delete(after - before, 2, axis=0) == pytest.approx(0.0)
    assert (after - before)[2, 1:] == pytest.approx(0.0)


def test_the_interval_covers_the_mean() -> None:
    lo, hi = rhyme.interval(np.array([0.0, 1.0] * 50), np.random.default_rng(0))
    assert lo < 0.5 < hi and hi - lo < 0.25


def test_the_separation_leaves_out_the_words_that_built_the_direction() -> None:
    """A state that carries its own cue word and nothing of the family: along directions built
    from half the words, the other half's lines show no distance."""
    c, fam = _made(0.0, 11)
    own = 5.0 * np.array([np.where(fam[c.word] == a, 1.0, np.where(fam[c.word] == b, -1.0, 0.0))
                          for a, b in rhyme.pair_index()]).T  # fmt: skip
    proj = []
    for fold in (0, 1):
        built = (c.half[c.word] == fold)[:, None]
        proj.append(c.proj[fold] + (own * built)[:, :, None, None])
    copied = rhyme.Coordinate((proj[0], proj[1]), c.there, c.word, c.half, c.thirds)
    family = rhyme.Coordinate(
        (c.proj[0] + own[:, :, None, None], c.proj[1] + own[:, :, None, None]),
        c.there, c.word, c.half, c.thirds,
    )  # fmt: skip
    assert np.abs(rhyme.separation(copied, fam)).max() < 0.3
    assert rhyme.separation(family, fam).min() > 1.5
