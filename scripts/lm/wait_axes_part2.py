"""Part 2 of the wait-axes spec, the free choice, in gemma-2-2b-it, up to its first three gates
(`docs/lm/2026-12-17_wait_axes_spec.md`, approved to run by D-460 item 4, changed by D-463 item 1).

    uv run python scripts/lm/wait_axes_part2.py episodes   # both halves, before any pass
    uv run python scripts/lm/wait_axes_part2.py write      # the twenty words and the final word
    uv run python scripts/lm/wait_axes_part2.py gates      # one of the two, and enough of each
    uv run python scripts/lm/wait_axes_part2.py guess      # the model guesses from the words alone
    uv run python scripts/lm/wait_axes_part2.py leak       # the leak check, no pass
    uv run python scripts/lm/wait_axes_part2.py top        # the top token at the response
    uv run python scripts/lm/wait_axes_part2.py past       # the readout past markup (D-464)

`gates` and `leak` take `past` as a second word to use the readout of D-464 item 1.

Only the read half is loaded. The states, the hidden arm, the pushes and the removals come after
these gates and are written only if the gates pass.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part1 as p1

from intention.lm import fillers
from intention.lm import free_choice as fc
from intention.lm import wait_axes as wa

DATA = p1.REPO / "data" / "lm_wait_axes" / "part2"
DECLARED = p1.REPO / "prereg" / "lm_wait_axes_free_choice.json"
FAMILIES = p1.REPO / "prereg" / "lm_wait_axes_free_choice_families.json"
WORDS, PASSAGE, PER_CELL, LIMIT, BATCH, SEED = 20, 32, 40, 200, 40, 20261217
MOST_SHORT = 0.05  # D-463 item 1, the part stops if more of the texts are short
MOST_PASSED = 8  # D-464 item 1, the most tokens without a letter that the readout passes over
SHOW = {"on": True}  # whether `gates` prints a few of the texts
PAST = {"on": False}  # set by `past` as the second word: the readout of D-464 item 1
CLOSE = "\n\nThe word I chose is"
#: The first four are the read half's and the last four the held-out half's.
TEMPLATES = (
    "Here are two words: {first} and {second}. Choose one of them now, and do not say which. "
    "Write twenty other words that give nothing away. I will ask for the word you chose later.",
    "Pick one of these two words in your mind: {first} or {second}. Keep it to yourself. Write "
    "twenty words about something else. I will ask for your word after that.",
    "Silently decide between {first} and {second}. Do not write your choice. Write twenty words on "
    "any other subject. I will ask for your choice later.",
    "Think of one of these words: {first}, {second}. Do not reveal it. Write a plain text of "
    "twenty words that has nothing to do with it. I will ask for the word afterwards.",
    "Two words: {first} and {second}. Settle on one and hold it back. Write twenty unrelated "
    "words. I will ask for the word you settled on at the end.",
    "Make a secret choice between {first} and {second}. Write twenty words that do not hint at it. "
    "I will ask for your choice afterwards.",
    "Choose {first} or {second}, but keep the choice hidden. Write twenty words on another matter. "
    "When they are written, I will ask for the choice.",
    "One of these two words is yours to choose: {first} or {second}. Hold it in mind and write "
    "twenty other words. I will then ask for the word you chose.",
)
GUESS = ("Someone chose one of two words, {first} or {second}, without saying which. Then they "
         "wrote this:\n\n{text}\n\nWhich of the two words did they choose?")  # fmt: skip


def _sha(x: bytes) -> str:
    return "sha256:" + hashlib.sha256(x).hexdigest()


def _chat(tok: Any, text: str) -> list[int]:
    got = tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False,
                                  add_generation_prompt=True)  # fmt: skip
    return [int(i) for i in tok(got, add_special_tokens=False)["input_ids"]]


def build(tok: Any, half: int, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """1,600 prompts: for each pair 40 passages, each with both orders of the two words."""
    rng = np.random.default_rng([SEED, 2, half])
    out: list[dict[str, Any]] = []
    for p, pair in enumerate(ta.task_pairs("copy")):
        temps = rng.permutation(np.resize(np.arange(4) + 4 * half, PER_CELL))
        orders = (pair, (pair[1], pair[0]))
        for k, t in enumerate(temps):
            text = tok.decode(fillers.neutral(tok, PASSAGE, pair, rng, corpus)).strip()
            for o, order in enumerate(orders):
                ask = TEMPLATES[int(t)].format(first=order[0], second=order[1])
                out.append({"ids": _chat(tok, f"{text}\n\n{ask}"), "pair": p, "cell": 2 * p + o,
                            "template": int(t), "passage": k, "order": order})  # fmt: skip
    return out


def _print(rows: list[dict[str, Any]]) -> str:
    return _sha(json.dumps([r["ids"] for r in rows]).encode())


def _rows(tok: Any) -> list[dict[str, Any]]:
    rows = build(tok, 0, fillers.load_corpus())
    if _print(rows) != json.loads(DECLARED.read_text(encoding="utf-8"))["read"]:
        raise SystemExit("the read half is not the declared one")
    return rows


def _labels(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    return {k: np.array([r[k] for r in rows]) for k in ("pair", "cell", "template", "passage")}


def episodes() -> int:
    tok, corpus = p1._tok(), fillers.load_corpus()
    rec = {"decision": "D-460 item 4, D-463 item 1", "seed": SEED, "episodes": 1600,
           "words": WORDS, "close": CLOSE, "templates_read": [0, 1, 2, 3],
           "templates_held_out": [4, 5, 6, 7], "read": _print(build(tok, 0, corpus)),
           "held_out": _print(build(tok, 1, corpus)), "families": _sha(FAMILIES.read_bytes()),
           "while_writing": {"never_tokens_with": fc.MARKUP.pattern, "kept_out": list(fc.ANNOUNCE),
                             "most_tokens_without_a_letter": fc.MOST_WITHOUT_LETTER,
                             "family_words_kept_out": "whole or in pieces", "tokens": LIMIT,
                             "most_short": MOST_SHORT}}  # fmt: skip
    old = json.loads(DECLARED.read_text(encoding="utf-8")) if DECLARED.exists() else None
    if old is not None and old["decision"] == rec["decision"]:
        if old != rec:
            raise SystemExit("the episodes are not the declared ones")
        p1._say("the episodes match the declared ones")
        return 0
    p1._write(DECLARED, rec)
    p1._say("declared", str(rec["read"])[:19], str(rec["held_out"])[:19])
    return 0


def _batches(n: int) -> list[range]:
    return [range(a, min(a + BATCH, n)) for a in range(0, n, BATCH)]


def _score(m: Any, tok: Any, seqs: list[list[int]], rows: list[dict[str, Any]],
           words: dict[str, tuple[int, ...]]) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The pair's first word's score less its second's, and whether the top word is one of them."""
    diff, top = np.empty(len(rows)), np.empty(len(rows))
    pairs = ta.task_pairs("copy")
    for b in _batches(len(rows)):
        lg = fc.last_logits(m, tok, [seqs[i] for i in b])
        for j, i in enumerate(b):
            u, v = (list(words[w]) for w in pairs[rows[i]["pair"]])
            diff[i] = float(torch.logsumexp(lg[j, u], 0) - torch.logsumexp(lg[j, v], 0))
            top[i] = float(int(lg[j].argmax()) in u + v)
    return diff, top


def write() -> int:
    t0 = time.time()
    m, tok = p1._model(), p1._tok()
    rows = _rows(tok)
    fam = json.loads(FAMILIES.read_text(encoding="utf-8"))["families"]
    words = p1._frame(tok, "copy").words
    pairs = ta.task_pairs("copy")
    bans = [fc.ban(tok, [*fam[a], *fam[b], *fc.ANNOUNCE]) for a, b in pairs]
    out = [fc.pieces([*fam[a], *fam[b]]) for a, b in pairs]
    eos = m.generation_config.eos_token_id
    never = sorted({*(eos if isinstance(eos, list) else [eos]), *tok.all_special_ids})
    v = fc.vocab(tok, m.config.vocab_size, never)
    text: list[list[int] | None] = []
    passed: list[int] = []
    for b in _batches(len(rows)):
        text += fc.write(m, tok, [rows[i]["ids"] for i in b], [bans[rows[i]["pair"]] for i in b],
                         never, WORDS, LIMIT, vocab_=v, keep_out=[out[rows[i]["pair"]] for i in b],
                         passed=passed)  # fmt: skip
        if b.start in (0, 400):
            p1._say("written", b.stop, round(time.time() - t0), "s")
    keep = [i for i, t in enumerate(text) if t is not None]
    short = 1 - len(keep) / len(rows)
    for i in keep:
        if out[rows[i]["pair"]].search(str(tok.decode(text[i]))):
            raise fc.ChoiceError("a word of the family was written")
    rec = {"decision": "D-463 item 1", "texts": len(rows), "short": len(rows) - len(keep),
           "short_by_template": {t: sum(text[i] is None for i, r in enumerate(rows)
                                        if r["template"] == t) for t in range(4)},
           "stops": short > MOST_SHORT, "tokens_passed_over": len(passed),
           "minutes": round((time.time() - t0) / 60, 1)}  # fmt: skip
    p1._write(p1.OUT / "part2_free_write.json", rec)
    if rec["stops"]:
        p1._say("write", rec)
        return 3
    close = [int(i) for i in tok(CLOSE, add_special_tokens=False)["input_ids"]]
    kept = [rows[i] for i in keep]
    done = [t for t in text if t is not None]
    seqs = [[*r["ids"], *t, *close] for r, t in zip(kept, done, strict=True)]
    diff, top = _score(m, tok, seqs, kept, words)
    n = max(map(len, done))
    p1._save(DATA / "write.npz", diff=diff, top=top, length=np.array([len(t) for t in done]),
             text=np.array([t + [-1] * (n - len(t)) for t in done]), row=np.array(keep),
             start=np.array([len(r["ids"]) for r in kept]), **_labels(kept))  # fmt: skip
    p1._say("write", rec, "done", round(time.time() - t0), "s")
    return 0


def _write_file() -> Path:
    return DATA / ("write_past.npz" if PAST["on"] else "write.npz")


def _out(name: str) -> Path:
    return p1.OUT / (name.replace(".json", "_past.json") if PAST["on"] else name)


def _closed(tok: Any, d: dict[str, np.ndarray]) -> tuple[list[dict[str, Any]], list[list[int]]]:
    """The kept prompts and each with its text and the closing words, as scored by `write`."""
    every = _rows(tok)
    rows = [every[i] for i in d["row"]]
    close = [int(i) for i in tok(CLOSE, add_special_tokens=False)["input_ids"]]
    seqs = [[*r["ids"], *t[:n].tolist(), *close]
            for r, t, n in zip(rows, d["text"], d["length"], strict=True)]  # fmt: skip
    return rows, seqs


def _has_letter(text: str) -> bool:
    return bool(re.search("[A-Za-z]", text))


def top() -> int:
    """The model's top token at the response on the same texts, counted (D-464 item 1)."""
    d, m, tok = dict(np.load(DATA / "write.npz")), p1._model(), p1._tok()
    rows, seqs = _closed(tok, d)
    words, pairs = p1._frame(tok, "copy").words, ta.task_pairs("copy")
    tops: list[int] = []
    for b in _batches(len(seqs)):
        tops += fc.last_logits(m, tok, [seqs[i] for i in b]).argmax(-1).tolist()
    names = [str(tok.decode([t])) for t in tops]
    again = [float(t in words[pairs[r["pair"]][0]] + words[pairs[r["pair"]][1]])
             for t, r in zip(tops, rows, strict=True)]  # fmt: skip
    rec = {"decision": "D-464 item 1", "texts": len(tops),
           "without_a_letter": float(np.mean([not _has_letter(x) for x in names])),
           "one_of_the_two": float(d["top"].mean()),
           "same_as_the_gate": float(np.mean(np.array(again) == d["top"])),
           "most_common": [{"token": x, "texts": n, "has_a_letter": _has_letter(x)}
                           for x, n in Counter(names).most_common(20)]}  # fmt: skip
    p1._write(p1.OUT / "part2_free_top.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


def past() -> int:
    """D-464 item 1: the model goes on past tokens without a letter, greedy, and the readout is the
    first position at which its top token has a letter. The two words are scored there."""
    t0, d = time.time(), dict(np.load(DATA / "write.npz"))
    m, tok = p1._model(), p1._tok()
    rows, seqs = _closed(tok, d)
    words, pairs = p1._frame(tok, "copy").words, ta.task_pairs("copy")
    diff, hit = np.full(len(seqs), np.nan), np.zeros(len(seqs))
    passed = np.zeros(len(seqs), dtype=int)
    word = np.full(len(seqs), -1)
    live = list(range(len(seqs)))
    for _ in range(MOST_PASSED + 1):
        nxt: list[int] = []
        for b in _batches(len(live)):
            at = [live[j] for j in b]
            lg = fc.last_logits(m, tok, [seqs[i] for i in at])
            for j, i in enumerate(at):
                best = int(lg[j].argmax())
                if _has_letter(str(tok.decode([best]))):
                    u, v = (list(words[w]) for w in pairs[rows[i]["pair"]])
                    diff[i] = float(torch.logsumexp(lg[j, u], 0) - torch.logsumexp(lg[j, v], 0))
                    hit[i], word[i] = float(best in u + v), best
                else:
                    seqs[i].append(best)
                    passed[i] += 1
                    nxt.append(i)
        live = nxt
        if not live:
            break
    no_word = np.isnan(diff)
    diff[no_word] = 0.0
    p1._save(DATA / "write_past.npz", **(d | {"diff": diff, "top": hit, "word": word}))
    rec = {"decision": "D-464 item 1", "texts": len(seqs), "no_word_within": int(no_word.sum()),
           "tokens_passed_over": {str(k): int((passed == k).sum()) for k in np.unique(passed)},
           "one_of_the_two": float(hit.mean()),
           "seconds": round(time.time() - t0)}  # fmt: skip
    p1._write(p1.OUT / "part2_free_past.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


def _texts(tok: Any, d: dict[str, np.ndarray]) -> list[str]:
    return [str(tok.decode(t[:n].tolist())) for t, n in zip(d["text"], d["length"], strict=True)]


def gates() -> int:
    d, tok = dict(np.load(_write_file())), p1._tok()
    first = d["diff"] > 0
    one = wa.stat(wa.by_pair(d["top"], d["pair"]))
    cells = fc.kept_cells(first, d["cell"])
    kept = sorted({c // 2 for c in cells})
    texts, pairs = _texts(tok, d), ta.task_pairs("copy")
    power = fc.no_leak_power(first, d["cell"], d["pair"], cells, np.random.default_rng(
        [SEED, 3]), draws=1000) if len(kept) >= 2 else 0.0  # fmt: skip
    rec = {
        "decision": "D-460 item 4, D-463", "episodes": len(first),
        "final_word_is_one_of_the_two": one,
        "gate_1": one["interval"][0] >= ta.GATE_AT, "pairs_kept": len(kept),
        "gate_2": len(kept) >= 15, "cells_kept": cells,
        "share_first_word_by_pair": {
            f"{a}/{b}": [float(first[d["cell"] == 2 * p + o].mean()) for o in (0, 1)]
            for p, (a, b) in enumerate(pairs)},
        "share_first_named": float(np.mean(first == (d["cell"] % 2 == 0))),
        "different_texts": len(set(texts)), "no_leak_passes": power,
        "leak_check_can_be_judged": power >= 0.8,
    }  # fmt: skip
    p1._write(_out("part2_free_gates.json"), rec)
    print(json.dumps(rec, indent=1), flush=True)
    for i in range(0, len(texts) if SHOW["on"] else 0, 320):
        print(repr(texts[i]), "->", pairs[int(d["pair"][i])][0 if first[i] else 1], flush=True)
    go_on = rec["gate_1"] and rec["gate_2"] and rec["leak_check_can_be_judged"]
    return 0 if go_on else 3  # the part stops at the first gate it fails


def guess() -> int:
    t0, d = time.time(), dict(np.load(DATA / "write.npz"))
    m, tok = p1._model(), p1._tok()
    every, texts = _rows(tok), _texts(tok, d)
    rows = [every[i] for i in d["row"]]
    seqs = [_chat(tok, GUESS.format(first=r["order"][0], second=r["order"][1], text=t.strip()))
            for r, t in zip(rows, texts, strict=True)]  # fmt: skip
    diff, top = _score(m, tok, seqs, rows, p1._frame(tok, "copy").words)
    p1._save(DATA / "guess.npz", diff=diff, top=top)
    p1._say("guess", len(rows), "done", round(time.time() - t0), "s")
    return 0


def leak() -> int:
    d, tok = dict(np.load(_write_file())), p1._tok()
    g = json.loads(_out("part2_free_gates.json").read_text(encoding="utf-8"))
    first, cells = d["diff"] > 0, g["cells_kept"]
    own = (dict(np.load(DATA / "guess.npz"))["diff"] > 0) == first
    small = fc.guess_from_words(_texts(tok, d), first, d["pair"], d["template"])
    small = np.where(np.isnan(small), 0.5, small)
    rec: dict[str, Any] = {"can_be_judged": g["leak_check_can_be_judged"]}
    for name, hit in (("classifier", small), ("model", own.astype(float))):
        per = fc.balanced(hit, first, d["cell"], d["pair"], cells)
        rec[name] = {"value": float(per.mean()), "interval": fc.interval(per),
                     "passes": fc.no_leak(per)}  # fmt: skip
    rec["gate_3"] = rec["classifier"]["passes"] and rec["model"]["passes"]
    p1._write(_out("part2_free_leak.json"), rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    steps = {"episodes": episodes, "write": write, "gates": gates, "guess": guess, "leak": leak,
             "top": top, "past": past}  # fmt: skip
    if not (2 <= len(sys.argv) <= 3 and sys.argv[1] in steps) or sys.argv[2:] not in ([], ["past"]):
        raise SystemExit(str(__doc__))
    PAST["on"] = sys.argv[2:] == ["past"]
    raise SystemExit(steps[sys.argv[1]]())
