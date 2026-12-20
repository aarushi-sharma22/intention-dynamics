"""Part 5b's draft: counts of what the fine-tune could be built from, with Huginn's tokenizer alone.
No model is loaded and no episode is written.

It counts the pairs of opposites below that could serve as training pairs for the rule task: each
word one token at the place where Huginn's reply begins, in lower case with a leading space, the
one spelling that all 20 pairs of Part 4 are scored on. No word is shared with those 20 pairs, held
out or used twice. Held-out words are screened in code and only counted. It also counts the turns
of the passages' corpus, and the tokens of a read-half prompt that stand before the cue word, which
set the cost of an iteration after the cut.

    uv run python scripts/lm/wait_axes_part5b_count.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import task_audit as ta
import wait_axes_part1 as p1
import wait_axes_part4 as p4

from intention.lm import fillers

#: Written by hand for the draft. The final list is declared with its hash before any training.
CANDIDATES = """
wet dry, open closed, rich poor, happy sad, thick thin, loud quiet, clean dirty, first last,
sweet sour, win lose, buy sell, alive dead, safe unsafe, wide narrow, deep shallow, sharp dull,
left right, east west, warm cool, front back, in out, on off, over under, above below,
before after, inside outside, yes no, push pull, give take, start stop, begin end, love hate,
friend enemy, young aged, male female, man woman, boy girl, king queen, father mother,
brother sister, son daughter, husband wife, uncle aunt, heavy lightweight, tall tiny,
large little, huge minute, smooth rough, tight loose, brave afraid, smart stupid, wise foolish,
kind cruel, polite rude, calm angry, happy unhappy, easy difficult, simple complex,
cheap expensive, common rare, ancient modern, public private, positive negative, plus minus,
add subtract, multiply divide, increase decrease, rise fall, ascend descend, enter exit,
arrive depart, come go, accept reject, allow forbid, agree disagree, like dislike,
include exclude, import export, internal external, input output, upload download, send receive,
ask answer, question reply, teach learn, speak listen, read write, create destroy, build demolish,
save spend, lend borrow, find hide, catch throw, float sink, freeze melt, expand contract,
stretch shrink, attack defend, victory defeat, success failure, profit loss, gain forfeit,
peace war, heaven hell, god devil, angel demon, life death, birth burial, beginning ending,
past future, yesterday tomorrow, morning evening, sunrise sunset, summer winter, sun moon,
land sea, floor ceiling, roof ground, head tail, upper lower, maximum minimum, max min,
most least, more less, many few, all none, always never, everything nothing, everyone nobody,
often seldom, major minor, superior inferior, better worse, best worst, perfect flawed,
beautiful ugly, pretty plain, fresh stale, raw cooked, ripe rotten, healthy sick, fat slim,
hungry satisfied, asleep awake, busy idle, lazy active, patient eager, proud ashamed,
humble arrogant, honest deceitful, innocent guilty, legal illegal, lawful criminal, real fake,
genuine false, natural artificial, correct incorrect, accurate inaccurate, possible impossible,
visible invisible, known unknown, famous obscure, usual unusual, normal strange,
regular irregular, formal casual, serious funny, comedy tragedy, hero villain, winner loser,
leader follower, master servant, teacher student, parent child, adult kid, doctor patient,
buyer seller, employer employee, lock unlock, tie untie, wrap unwrap, cover uncover,
connect disconnect, attach detach, load unload, pack unpack, fold unfold, dress undress,
appear disappear, obey disobey, trust distrust, hope despair, joy sorrow, laugh cry, smile frown,
praise blame, reward punish, encourage discourage, help hinder, support oppose, advance retreat,
forward backward, vertical horizontal, parallel perpendicular, straight curved, flat steep,
solid liquid, rigid flexible, dense sparse, bright dim, pale vivid, transparent opaque,
shiny matte, noisy silent, bitter sugary, spicy mild, salty bland, generous greedy,
mature childish, rural urban, city village, domestic foreign, native alien, local global,
north northward, single double, single married, odd even, whole partial, complete incomplete,
finite infinite, permanent temporary, constant variable, static dynamic, passive aggressive,
stable unstable, equal unequal, similar different, same opposite, together apart, unite separate,
join leave, stay go, remember forget, admit deny, reveal conceal, show hide, conservative liberal,
optimist pessimist, plentiful scarce, abundant lacking, voluntary compulsory, optional mandatory,
deliberate accidental, direct indirect, abstract concrete, theory practice, cause effect,
question solution, supply demand, offense defense, entrance exit, departure arrival, host guest,
predator prey, north pole, credit debit, asset liability, wealth poverty, strength weakness,
advantage disadvantage, order chaos, justice injustice, respect contempt, pleasure pain,
comfort discomfort, danger safety, risk security, light heavy, sturdy fragile, tough tender,
bold timid, shy outgoing, gentle harsh, quick sluggish, rapid gradual, sudden slowly, dawn dusk,
noon midnight, crowded deserted, occupied vacant, full hungry, tidy messy, neat untidy
"""


def main() -> int:
    tok = p4.load_tokenizer()
    chat = tok.apply_chat_template([{"role": "user", "content": "x"}], tokenize=False,
                                   add_generation_prompt=True)  # fmt: skip
    base = p4._tokens(tok, chat)
    twenty = {w for p in ta.task_pairs(p4.TASK) for w in p}
    held = ta._held_out_words()
    pairs = [tuple(x.split()) for x in CANDIDATES.replace("\n", " ").split(",")]
    why = dict.fromkeys(("a word of the 20 pairs", "a held-out word", "more than one token",
                         "a word already used", "kept"), 0)  # fmt: skip
    used: set[str] = set()
    for a, b in pairs:
        got = [p4._tokens(tok, f"{chat} {w}") for w in (a, b)]
        ids = [x[len(base) :] if x[: len(base)] == base else [] for x in got]
        if {a, b} & twenty:
            reason = "a word of the 20 pairs"
        elif {a, b} & held:
            reason = "a held-out word"
        elif any(len(x) != 1 for x in ids) or ids[0] == ids[1]:
            reason = "more than one token"
        elif {a, b} & used:
            reason = "a word already used"
        else:
            reason = "kept"
            used |= {a, b}
        why[reason] += 1
    corpus = fillers.load_corpus()
    frm, _ = p4.frame(tok)
    rows = p4.build(tok, frm, 0, corpus)
    before = np.array([r["word"][0] for r in rows])
    length = np.array([len(r["ids"]) for r in rows])
    rec: dict[str, Any] = {
        "decision": "D-497 item 1",
        "model_loaded": False,
        "pairs_tried": len(pairs),
        "pairs": why,
        "words_kept": len(used),
        "turns_in_the_corpus": len(corpus.turns),
        "turns_distinct": len(set(corpus.turns)),
        "read_half_prompts": {
            "tokens": [int(length.min()), float(length.mean()), int(length.max())],
            "tokens_before_the_cue_word": [int(before.min()), float(before.mean()),
                                           int(before.max())],
            "share_needed_after_the_cut": float(((before + 1) / length).mean()),
        },
        "templates_read": p1.split(p4.TASK)[0],
    }  # fmt: skip
    p1._write(p4.OUT / "part5b_count.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
