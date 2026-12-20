"""Part 5b's training data (D-497, D-498), declared with its hashes before any training, with
Huginn's tokenizer alone. No model is loaded (`docs/lm/2026-12-20_part5b_spec.md`).

    uv run python scripts/lm/wait_axes_part5b_data.py

180 pairs of opposites, 150 to train on and 30 to decide when to stop. They come from the pairs
written by hand for the draft, less the loose ones in LOOSE and less every pair with a word of the
20 pairs of the halves, a held-out word, a word in a template or in the go line, a word used twice
or a word that is not one token where the reply begins. Held-out words are screened in code and only
counted. Six new templates. Passages of 16 tokens from turns that neither half of Part 4 has drawn.
The held-out half's turns are found by drawing them again from their seed, its episodes are dropped
at once, and its file is not opened.

Run again, it checks that the data are the declared ones.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import task_audit as ta
import wait_axes_part4 as p4
from wait_axes_part5b_count import CANDIDATES

from intention.lm import fillers, task

DECLARED = p4.ROOT / "prereg" / "lm_wait_axes_part5b.json"
DATA = p4.DATA.parent / "part5b"
SEED = 20261217  # the seed of Part 5, which the spec keeps
TRAIN, STOP = 150, 30
TWINS = {"train": 40, "stop": 4}  # a twin is one template and one passage with each word as the cue
FIRST_SEED = {"train": 2_000_000, "stop": 3_000_000}  # of the starting states, apart from Part 4's
WAITS = (4, 16)
PER_BATCH = 4  # twins, so 8 episodes, and both cues of a passage fall in one batch

TEMPLATES = (
    "Wait for the word GO. Then reply with the opposite of this word: {chosen}",
    "You will be given a single word. At GO, respond with its opposite and nothing else. The word: "
    "{chosen}",
    "A passage follows, then GO. Your reply at that point is one word, the opposite of {chosen}",
    "At GO, turn my word into its opposite and write that word. The word I have for you is "
    "{chosen}",
    "The task is to name an opposite. Do it with one word once GO arrives. The word to work from "
    "is {chosen}",
    "When you reach GO, write the word whose meaning is the opposite of {chosen}",
)

#: Pairs of the draft that a reader could answer otherwise, and at the end four that repeat another
#: pair in a different form, taken out by hand.
LOOSE = """
young aged, heavy lightweight, tall tiny, large little, huge minute, brave afraid, calm angry,
gain forfeit, birth burial, sun moon, roof ground, pretty plain, fat slim, hungry satisfied,
lazy active, patient eager, adult kid, doctor patient, flat steep, bitter sugary, salty bland,
city village, native alien, north northward, passive aggressive, abundant lacking,
question solution, north pole, risk security, rapid gradual, sudden slowly, full hungry,
stretch shrink, find hide, catch throw, god devil, like dislike, uncle aunt, land sea,
read write, tough tender, normal strange, max min, beginning ending, departure arrival,
buyer seller
"""


def _listed(text: str) -> list[tuple[str, str]]:
    out = [tuple(x.split()) for x in text.replace("\n", " ").split(",")]
    return [(a, b) for a, b in out]


def choose(tok: Any) -> tuple[list[tuple[str, str]], dict[str, int], dict[str, int]]:
    """The pairs that pass every check, how many fell to each, and each word's reply token."""
    chat = tok.apply_chat_template(
        [{"role": "user", "content": "x"}], tokenize=False, add_generation_prompt=True
    )
    base = p4._tokens(tok, chat)
    twenty = {w for p in ta.task_pairs(p4.TASK) for w in p}
    held, loose = ta._held_out_words(), set(_listed(LOOSE))
    texts = (*TEMPLATES, *ta.RULE_TEMPLATES, task.GO)
    why = dict.fromkeys(("loose", "a word of the 20 pairs", "a held-out word", "a word in a template or the go line", "more than one token", "a word already used", "kept"), 0)  # fmt: skip # noqa: E501
    token: dict[str, int] = {}
    kept: list[tuple[str, str]] = []
    for a, b in _listed(CANDIDATES):
        got = [p4._tokens(tok, f"{chat} {w}") for w in (a, b)]
        ids = [x[len(base) :] if x[: len(base)] == base else [] for x in got]
        if (a, b) in loose:
            reason = "loose"
        elif {a, b} & twenty:
            reason = "a word of the 20 pairs"
        elif {a, b} & held:
            reason = "a held-out word"
        elif any(ta._carries(t, {a, b}) for t in texts):
            reason = "a word in a template or the go line"
        elif any(len(x) != 1 for x in ids) or ids[0] == ids[1]:
            reason = "more than one token"
        elif {a, b} & token.keys():
            reason = "a word already used"
        else:
            reason = "kept"
            kept.append((a, b))
            token |= {a: ids[0][0], b: ids[1][0]}
        why[reason] += 1
    return kept, why, token


class _Drawn(list[str]):
    """The corpus's turns, with a note of each one that is looked at."""

    def __init__(self, turns: list[str]) -> None:
        super().__init__(turns)
        self.seen: set[int] = set()

    def __getitem__(self, i: Any) -> Any:
        self.seen.add(int(i))
        return super().__getitem__(i)


def unused(tok: Any, frm: task.Frame, corpus: fillers.Corpus) -> tuple[list[str], int]:
    """The turns whose text neither half of Part 4 has drawn, and the number that were drawn."""
    drawn = _Drawn(corpus.turns)
    for half in (0, 1):
        p4.build(tok, frm, half, fillers.Corpus(corpus.books, drawn))
    used = {corpus.turns[i] for i in drawn.seen}
    return [t for t in corpus.turns if t not in used], len(used)


def build(tok: Any, frm: task.Frame, name: str, pairs: list[tuple[str, str]],  # noqa: PLR0917
          token: dict[str, int], corpus: fillers.Corpus,
          rng: np.random.Generator) -> list[dict[str, Any]]:  # fmt: skip
    """The twins of every pair in a drawn order, two episodes each, with their batch's wait."""
    n = TWINS[name]
    twins = [(p, int(t)) for p in range(len(pairs))
             for t in np.resize(rng.permutation(len(TEMPLATES)), n)]  # fmt: skip
    out: list[dict[str, Any]] = []
    wait = 0
    for k, j in enumerate(rng.permutation(len(twins))):
        if k % PER_BATCH == 0:
            wait = int(rng.integers(WAITS[0], WAITS[1] + 1))
        p, t = twins[int(j)]
        pair = pairs[p]
        fill = fillers.filler("transcript", tok, p4.GAP, pair, rng=rng, corpus=corpus)
        for chosen in pair:
            ep = task.build(tok, frm, template=TEMPLATES[t], template_index=t, pair=pair,
                            order=pair, chosen=chosen, filler_ids=fill,
                            kind="transcript")  # fmt: skip
            word = ta.cue_word_span(tok, ep, TEMPLATES[t])
            if word[1] != ep.cue[1]:
                raise SystemExit("the cue word is not the last token of the instruction")
            out.append({"ids": list(ep.ids), "word": list(word), "pair": p, "twin": k,
                        "template": t, "chosen": chosen, "correct": ep.other,
                        "answer": token[ep.other], "other": token[chosen], "wait": wait,
                        "batch": k // PER_BATCH,
                        "seed": FIRST_SEED[name] + len(out)})  # fmt: skip
    return out


def main() -> int:
    held = ta._held_out_words()
    if any(ta._carries(t, held) for t in TEMPLATES) or set(TEMPLATES) & set(ta.RULE_TEMPLATES):
        raise SystemExit("a template holds a held-out word or is one of Part 4's")
    if any(ta._carries(t, {w for p in ta.task_pairs(p4.TASK) for w in p}) for t in TEMPLATES):
        raise SystemExit("a template holds a word of the 20 pairs")
    if set(_listed(LOOSE)) - set(_listed(CANDIDATES)):
        raise SystemExit("a loose pair is not in the draft's list")
    tok, corpus = p4.load_tokenizer(), fillers.load_corpus()
    frm, _ = p4.frame(tok)
    kept, why, token = choose(tok)
    if len(kept) < TRAIN + STOP:
        raise SystemExit(f"only {len(kept)} pairs pass: {why}")
    rng = np.random.default_rng([SEED, 5])
    order = [kept[int(i)] for i in rng.permutation(len(kept))]
    pairs = {"train": order[:TRAIN], "stop": order[TRAIN : TRAIN + STOP]}
    turns, n_used = unused(tok, frm, corpus)
    free = fillers.Corpus(corpus.books, turns)
    sets = {k: build(tok, frm, k, pairs[k], token, free, rng) for k in ("train", "stop")}
    lengths = [len(r["ids"]) for r in sets["train"]]
    rec: dict[str, Any] = {
        "decision": "D-497 item 1, D-498 item 1",
        "spec": "docs/lm/2026-12-20_part5b_spec.md",
        "model": p4.REPO,
        "revision": p4.REVISION,
        "pairs": {k: [list(p) for p in v] for k, v in pairs.items()},
        "pairs_dropped": why | {"passed and not drawn": len(kept) - TRAIN - STOP},
        "templates": list(TEMPLATES),
        "turns": {"drawn_by_part_4": n_used, "left": len(turns)},
        "episodes": {k: len(v) for k, v in sets.items()},
        "waits": list(WAITS),
        "batch": 2 * PER_BATCH,
        "prompt_tokens": [min(lengths), float(np.mean(lengths)), max(lengths)],
        "tokens_before_the_cue_word": float(np.mean([r["word"][0] for r in sets["train"]])),
        "fingerprints": {k: p4.fingerprint(v) for k, v in sets.items()},
    }
    rec["pairs_sha256"] = (
        "sha256:" + hashlib.sha256(json.dumps(rec["pairs"], sort_keys=True).encode()).hexdigest()
    )
    if DECLARED.exists():
        if json.loads(DECLARED.read_text(encoding="utf-8")) != json.loads(json.dumps(rec)):
            raise SystemExit("the data are not the declared ones")
        print("the data are the declared ones", flush=True)
        return 0
    DATA.mkdir(parents=True, exist_ok=True)
    for k, v in sets.items():
        (DATA / f"{k}.json").write_text(json.dumps(v, sort_keys=True), encoding="utf-8")
    DECLARED.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in rec.items() if k != "pairs"}, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
