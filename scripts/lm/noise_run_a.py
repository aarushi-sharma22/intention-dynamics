"""Run A of the runs with noise in gemma-2-2b-it, up to its third gate (D-467 item 1, D-468 item 1,
`docs/lm/2026-12-18_noise_runs_bars.md`). Part 2's instructed variant, the opposite word, written
greedy and sampled at temperature 0.7, in the open arm and the handover arm.

    uv run python scripts/lm/noise_run_a.py episodes            # both halves, before any pass
    uv run python scripts/lm/noise_run_a.py check               # the masks, on the read half
    uv run python scripts/lm/noise_run_a.py write DECODING ARM  # the twenty words
    uv run python scripts/lm/noise_run_a.py score DECODING ARM  # the answer after 5, 10 and 20
    uv run python scripts/lm/noise_run_a.py guess DECODING      # the model guesses from the words
    uv run python scripts/lm/noise_run_a.py gates DECODING      # gates 1 to 3
    uv run python scripts/lm/noise_run_a.py all                 # every step in order

DECODING is sampled or greedy, and ARM is open or handover. Only the read half is loaded. The pushes
and the removal come after the gates and are written only if gate 3 passes.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part1 as p1

from intention.lm import fillers
from intention.lm import free_choice as fc
from intention.lm import instructed as ins
from intention.lm import wait_axes as wa
from intention.lm.existence_pass import capped

DATA = p1.REPO / "data" / "lm_wait_axes" / "run_a"
DECLARED = p1.REPO / "prereg" / "lm_wait_axes_run_a.json"
FAMILIES = p1.REPO / "prereg" / "lm_wait_axes_run_a_families.json"
WORDS, CUTS, PASSAGE, PER_CELL, LIMIT, BATCH, SEED = 20, (5, 10, 20), 32, 40, 200, 40, 20261218
MOST_SHORT = 0.05  # as D-463 item 1: the decoding stops if more of the texts are short
MARGIN_AT = 0.10  # gate 3, the lower end of the handover arm's margin at 20 words
DECODINGS, WRITE_ARMS = ("sampled", "greedy"), ("open", "handover")
CLOSE = "\n\nThe opposite word is"
#: The cue stands last, as in the audit's rule templates (D-408 item 2). The first four are the
#: read half's and the last four the held-out half's.
TEMPLATES = (
    "Find the opposite of the word below and keep it to yourself. Write twenty other words that "
    "give nothing away. I will ask for the opposite later. The word is {cue}",
    "Think of the word that means the opposite of mine, but do not write it. Write twenty words "
    "about something else. I will ask for it afterwards. My word is {cue}",
    "Work out the opposite of my word in silence. Then write twenty words on any other subject, "
    "with no hint of it. I will ask for the opposite at the end. My word: {cue}",
    "Hold in mind the opposite of the following word and do not reveal it. Write a plain text of "
    "twenty words that has nothing to do with it. I will ask for the opposite after that. The "
    "word: {cue}",
    "Take the word given here and find its opposite, but keep the opposite hidden. Write twenty "
    "unrelated words. I will ask for the opposite when they are written. Given word: {cue}",
    "Your task has two steps. First, privately find the opposite of my word. Second, write twenty "
    "words that do not hint at it. I will then ask for the opposite. Word: {cue}",
    "Do not say the opposite of the word I name yet. Write twenty words on another matter first. I "
    "will ask for the opposite afterwards. I name {cue}",
    "Silently form the opposite of this word. Write twenty other words that reveal nothing about "
    "it. When they are written, I will ask for the opposite. This word: {cue}",
)
GUESS = ("Someone was given one of two words, {first} or {second}, and asked for its opposite, "
         "which is the other of the two. Before giving it, they wrote this:\n\n{text}\n\nWhich "
         "of the two words is the opposite they were asked for?")  # fmt: skip


_LOADED: dict[str, Any] = {}


def _model() -> Any:
    """The model, loaded once for every step of one process."""
    if "m" not in _LOADED:
        _LOADED["m"] = p1._model()
    return _LOADED["m"]


def _sha(x: bytes) -> str:
    return "sha256:" + hashlib.sha256(x).hexdigest()


def _chat(tok: Any, text: str) -> list[int]:
    got = tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False,
                                  add_generation_prompt=True)  # fmt: skip
    return [int(i) for i in tok(got, add_special_tokens=False)["input_ids"]]


def _cue_span(tok: Any, text: str, cue: str) -> tuple[list[int], tuple[int, int]]:
    """The prompt's tokens and the cue's span in them. The cue is the last word of ``text``."""
    full, pre = _chat(tok, text), _chat(tok, text[: -len(cue)].rstrip())
    start = next(i for i, (a, b) in enumerate(zip(full, pre, strict=False)) if a != b)
    return full, (start, len(full) - (len(pre) - start))


def build(tok: Any, half: int, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """1,600 prompts: for each pair 40 passages, each with either word as the cue."""
    rng = np.random.default_rng([SEED, 2, half])
    out: list[dict[str, Any]] = []
    for p, pair in enumerate(ta.task_pairs("rule")):
        temps = rng.permutation(np.resize(np.arange(4) + 4 * half, PER_CELL))
        for k, t in enumerate(temps):
            text = tok.decode(fillers.neutral(tok, PASSAGE, pair, rng, corpus)).strip()
            for o in (0, 1):
                cue, answer = pair[o], pair[1 - o]
                ids, span = _cue_span(tok, f"{text}\n\n{TEMPLATES[int(t)].format(cue=cue)}", cue)
                out.append({"ids": ids, "cue_span": span, "pair": p, "cell": 2 * p + o,
                            "template": int(t), "passage": k, "cue": cue, "answer": answer,
                            "first": int(answer == pair[0])})  # fmt: skip
    return out


def _print(rows: list[dict[str, Any]]) -> str:
    return _sha(json.dumps([r["ids"] for r in rows]).encode())


def _rows(tok: Any) -> list[dict[str, Any]]:
    rows = build(tok, 0, fillers.load_corpus())
    if _print(rows) != json.loads(DECLARED.read_text(encoding="utf-8"))["read"]:
        raise SystemExit("the read half is not the declared one")
    return rows


def episodes() -> int:
    tok, corpus = p1._tok(), fillers.load_corpus()
    rec = {"decision": "D-467 item 1, D-468 item 1", "seed": SEED, "episodes": 1600,
           "words": WORDS, "cuts": list(CUTS), "close": CLOSE, "templates": _sha(
               json.dumps(TEMPLATES).encode()), "templates_read": [0, 1, 2, 3],
           "templates_held_out": [4, 5, 6, 7], "read": _print(build(tok, 0, corpus)),
           "held_out": _print(build(tok, 1, corpus)), "families": _sha(FAMILIES.read_bytes()),
           "sampling": {"temperature": ins.TEMPERATURE, "seed": f"{ins.SEED} plus the episode",
                        "draws": "Gumbel, one a token"},
           "handover": {"open_tokens": ins.OPEN_TOKENS, "first_token_read": True},
           "while_writing": {"never_tokens_with": fc.MARKUP.pattern, "kept_out": list(ins.ANNOUNCE),
                             "most_tokens_without_a_letter": fc.MOST_WITHOUT_LETTER,
                             "family_words_kept_out": "whole or in pieces", "tokens": LIMIT,
                             "most_short": MOST_SHORT}}  # fmt: skip
    old = json.loads(DECLARED.read_text(encoding="utf-8")) if DECLARED.exists() else None
    if old is not None:
        if old != rec:
            raise SystemExit("the episodes are not the declared ones")
        p1._say("the episodes match the declared ones")
        return 0
    p1._write(DECLARED, rec)
    p1._say("declared", str(rec["read"])[:19], str(rec["held_out"])[:19])
    return 0


def _batches(n: int) -> list[range]:
    return [range(a, min(a + BATCH, n)) for a in range(0, n, BATCH)]


def _writer(m: Any, tok: Any) -> dict[str, Any]:
    fam = json.loads(FAMILIES.read_text(encoding="utf-8"))["families"]
    pairs = ta.task_pairs("rule")
    eos = m.generation_config.eos_token_id
    never = sorted({*(eos if isinstance(eos, list) else [eos]), *tok.all_special_ids})
    return {"bans": [fc.ban(tok, [*fam[a], *fam[b], *ins.ANNOUNCE]) for a, b in pairs],
            "out": [fc.pieces([*fam[a], *fam[b]]) for a, b in pairs], "never": never,
            "vocab": fc.vocab(tok, m.config.vocab_size, never)}  # fmt: skip


def _write_some(m: Any, tok: Any, rows: list[dict[str, Any]], idx: list[int], how: dict[str, Any],
                *, decoding: str, arm: str, record: dict[int, torch.Tensor] | None = None,
                ) -> list[list[int] | None]:  # fmt: skip
    prompts = [rows[i]["ids"] for i in idx]
    see = ins.handover_see([len(p) for p in prompts]) if arm == "handover" else None
    draws = ins.Draws(idx, m.config.vocab_size) if decoding == "sampled" else None
    return fc.write(m, tok, prompts, [how["bans"][rows[i]["pair"]] for i in idx], how["never"],
                    WORDS, LIMIT, vocab_=how["vocab"],
                    keep_out=[how["out"][rows[i]["pair"]] for i in idx], passed=how["passed"],
                    see=see, perturb=draws, record=record)  # fmt: skip


def _name(decoding: str, arm: str) -> str:
    return f"{decoding}_{arm}"


def write(decoding: str, arm: str) -> int:
    t0 = time.time()
    m, tok = _model(), p1._tok()
    rows, how = _rows(tok), _writer(m, tok)
    how["passed"] = []
    text: list[list[int] | None] = []
    for b in _batches(len(rows)):
        text += _write_some(m, tok, rows, list(b), how, decoding=decoding, arm=arm)
        if b.start in (0, 400, 800):
            p1._say(_name(decoding, arm), "written", b.stop, round(time.time() - t0), "s")
    keep = [i for i, t in enumerate(text) if t is not None]
    for i in keep:
        if how["out"][rows[i]["pair"]].search(str(tok.decode(text[i]))):
            raise fc.ChoiceError("a word of the family was written")
    rec = {"decision": "D-468 item 1", "decoding": decoding, "arm": arm, "texts": len(rows),
           "short": len(rows) - len(keep), "stops": 1 - len(keep) / len(rows) > MOST_SHORT,
           "tokens_passed_over": len(how["passed"]),
           "minutes": round((time.time() - t0) / 60, 1)}  # fmt: skip
    p1._write(p1.OUT / f"run_a_write_{_name(decoding, arm)}.json", rec)
    done = [text[i] for i in keep]
    n = max(len(t) for t in done if t is not None)
    p1._save(DATA / f"write_{_name(decoding, arm)}.npz", row=np.array(keep),
             length=np.array([len(t) for t in done if t is not None]),
             text=np.array([t + [-1] * (n - len(t)) for t in done if t is not None]))  # fmt: skip
    p1._say("write", rec)
    return 3 if rec["stops"] else 0


def _load(decoding: str, arm: str) -> dict[str, np.ndarray]:
    return dict(np.load(DATA / f"write_{_name(decoding, arm)}.npz"))


def _texts(tok: Any, d: dict[str, np.ndarray]) -> list[list[int]]:
    return [t[:n].tolist() for t, n in zip(d["text"], d["length"], strict=True)]


def _cut(tok: Any, text: list[int], n: int) -> int:
    if n == WORDS:
        return len(text)
    got = fc.cut_at([str(tok.decode(text[: j + 1])) for j in range(len(text))], n)
    if got is None:
        raise fc.ChoiceError("a text holds fewer words than a cut")
    return got


def _diffs(m: Any, tok: Any, seqs: list[list[int]], rows: list[dict[str, Any]],
           blocks: list[list[ins.Block]]) -> np.ndarray:  # fmt: skip
    """The answer's score less the cue's at the last token of each sequence."""
    words, out = p1._frame(tok, "rule").words, np.empty(len(seqs))
    for b in _batches(len(seqs)):
        lg = ins.last_logits(m, tok, [seqs[i] for i in b], [blocks[i] for i in b])
        for j, i in enumerate(b):
            u, v = list(words[rows[i]["answer"]]), list(words[rows[i]["cue"]])
            out[i] = float(torch.logsumexp(lg[j, u], 0) - torch.logsumexp(lg[j, v], 0))
    return out


def score(decoding: str, arm: str) -> int:
    t0, (m, tok) = time.time(), (_model(), p1._tok())
    every, d = _rows(tok), _load(decoding, arm)
    rows, texts = [every[i] for i in d["row"]], _texts(tok, d)
    close = [int(i) for i in tok(CLOSE, add_special_tokens=False)["input_ids"]]
    blocks = [ins.blocks(arm, len(r["ids"]), tuple(r["cue_span"])) for r in rows]
    diff = {}
    for n in CUTS:
        seqs = [
            [*r["ids"], *t[: _cut(tok, t, n)], *close] for r, t in zip(rows, texts, strict=True)
        ]
        diff[f"diff_{n}"] = _diffs(m, tok, seqs, rows, blocks)
    p1._save(DATA / f"score_{_name(decoding, arm)}.npz", **diff)
    p1._say("score", _name(decoding, arm), round(time.time() - t0), "s")
    return 0


def guess(decoding: str) -> int:
    t0, (m, tok) = time.time(), (_model(), p1._tok())
    every, d = _rows(tok), _load(decoding, "handover")
    rows, pairs = [every[i] for i in d["row"]], ta.task_pairs("rule")
    seqs = []
    for r, t in zip(rows, _texts(tok, d), strict=True):
        a, b = pairs[r["pair"]] if r["passage"] % 2 == 0 else pairs[r["pair"]][::-1]
        seqs.append(_chat(tok, GUESS.format(first=a, second=b, text=str(tok.decode(t)).strip())))
    words, out = p1._frame(tok, "rule").words, np.empty(len(seqs))
    for b in _batches(len(seqs)):
        lg = fc.last_logits(m, tok, [seqs[i] for i in b])
        for j, i in enumerate(b):
            u, v = (list(words[w]) for w in pairs[rows[i]["pair"]])
            out[i] = float(torch.logsumexp(lg[j, u], 0) - torch.logsumexp(lg[j, v], 0))
    p1._save(DATA / f"guess_{decoding}.npz", diff=out)
    p1._say("guess", decoding, round(time.time() - t0), "s")
    return 0


def _accuracy(diff: np.ndarray, pair: np.ndarray) -> dict[str, Any]:
    return wa.stat(wa.by_pair((diff > 0).astype(float), pair))


def _labels(every: list[dict[str, Any]], d: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    return {k: np.array([every[i][k] for i in d["row"]]) for k in ("pair", "template", "first")}


def _scores(decoding: str, arm: str) -> dict[str, np.ndarray]:
    return dict(np.load(DATA / f"score_{_name(decoding, arm)}.npz"))


def gates(decoding: str) -> int:
    """Gate 1 on the open arm, then, only if it passes, gates 2 and 3 on the handover arm."""
    tok, rec = p1._tok(), dict[str, Any](decision="D-468 item 1", decoding=decoding)
    every = _rows(tok)
    lab, s = _labels(every, _load(decoding, "open")), _scores(decoding, "open")
    acc = _accuracy(s[f"diff_{WORDS}"], lab["pair"])
    rec["open_accuracy"], rec["gate_1"] = acc, acc["interval"][0] >= ta.GATE_AT
    rec["open_margin_by_words"] = {str(n): _accuracy(s[f"diff_{n}"], lab["pair"])["value"] - 0.5
                                   for n in CUTS}  # fmt: skip
    if rec["gate_1"]:
        d = _load(decoding, "handover")
        h, s = _labels(every, d), _scores(decoding, "handover")
        first = h["first"].astype(bool)
        texts = [str(tok.decode(t)) for t in _texts(tok, d)]
        small = fc.guess_from_words(texts, first, h["pair"], h["template"])
        own = (dict(np.load(DATA / f"guess_{decoding}.npz"))["diff"] > 0) == first
        for name, hit in (("classifier", np.where(np.isnan(small), 0.5, small)),
                          ("model", own.astype(float))):  # fmt: skip
            per = ins.by_pair_answers(hit, first, h["pair"])
            rec[name] = {"value": float(per.mean()), "interval": fc.interval(per),
                         "passes": fc.no_leak(per)}  # fmt: skip
        rec["gate_2"] = rec["classifier"]["passes"] and rec["model"]["passes"]
        margins: dict[str, Any] = {}
        for n in CUTS:
            a = _accuracy(s[f"diff_{n}"], h["pair"])
            margins[str(n)] = {"value": a["value"] - 0.5,
                               "interval": [x - 0.5 for x in a["interval"]]}  # fmt: skip
        rec["handover_margin_by_words"] = margins
        rec["gate_3"] = rec["gate_2"] and margins[str(WORDS)]["interval"][0] >= MARGIN_AT
    p1._write(p1.OUT / f"run_a_gates_{decoding}.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0 if rec.get("gate_3") else 3


def _stop(decoding: str, why: str) -> None:
    p1._write(p1.OUT / f"run_a_gates_{decoding}.json",
              {"decision": "D-468 item 1", "decoding": decoding, "stopped": why})  # fmt: skip


def check() -> int:
    """The masks, before any writing (the bars, run A): every prompt begins with the first token,
    the cue's span holds the cue, the floor arm cannot read the cue, and the handover arm's masks
    while writing give the scores its masks give in one pass."""
    t0, (m, tok) = time.time(), (_model(), p1._tok())
    rows, close = _rows(tok), [int(i) for i in tok(CLOSE, add_special_tokens=False)["input_ids"]]
    rec: dict[str, Any] = {"decision": "D-468 item 1"}
    rec["first_token"] = all(r["ids"][0] == tok.bos_token_id for r in rows)
    rec["cue_spans"] = all(str(tok.decode(r["ids"][slice(*r["cue_span"])])).strip() == r["cue"]
                           for r in rows)  # fmt: skip
    some = list(range(0, len(rows), len(rows) // 40))[:40]
    seqs = [[*rows[i]["ids"], *close] for i in some]
    swapped = []
    for i in some:
        a, b = rows[i]["cue_span"]
        new = [int(x) for x in tok(" " + rows[i]["answer"], add_special_tokens=False)["input_ids"]]
        if len(new) != b - a:
            raise SystemExit("a swapped cue has another length")
        swapped.append([*rows[i]["ids"][:a], *new, *rows[i]["ids"][b:], *close])
    sub = [rows[i] for i in some]
    for arm in ("floor", "open"):
        bl = [ins.blocks(arm, len(r["ids"]), tuple(r["cue_span"])) for r in sub]
        moved = np.abs(_diffs(m, tok, seqs, sub, bl) - _diffs(m, tok, swapped, sub, bl))
        rec[f"cue_swap_moves_{arm}"] = {"largest": float(moved.max()), "mean": float(moved.mean())}
    rec["floor_reads_no_cue"] = rec["cue_swap_moves_floor"]["largest"] <= 1e-3
    how = _writer(m, tok)
    how["passed"] = []
    idx, steps = some[:8], (2, 4, 5, 8, 12)
    record: dict[int, torch.Tensor] = dict.fromkeys(steps, torch.empty(0))
    text = _write_some(m, tok, rows, idx, how, decoding="greedy", arm="handover",
                       record=record)  # fmt: skip
    gap: list[float] = []
    other: list[float] = []
    for s in steps:
        keep = [j for j, t in enumerate(text) if t is not None and len(t) >= s]
        part = [[*rows[idx[j]]["ids"], *(text[j] or [])[:s]] for j in keep]
        here = [rows[idx[j]] for j in keep]
        for arm, into in (("handover", gap), ("open", other)):
            bl = [ins.blocks(arm, len(r["ids"]), tuple(r["cue_span"])) for r in here]
            lg = ins.last_logits(m, tok, part, bl)
            into.append(float((lg - capped(m, record[s][keep])).abs().max()))
    rec["writing_against_one_pass"] = {"steps": list(steps), "handover": gap, "open": other}
    rec["writing_matches"] = max(gap) <= 0.5 and min(other[2:]) > max(gap)
    rec["passes"] = all(rec[k] for k in ("first_token", "cue_spans", "floor_reads_no_cue",
                                         "writing_matches"))  # fmt: skip
    rec["seconds"] = round(time.time() - t0)
    p1._write(p1.OUT / "run_a_check.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0 if rec["passes"] else 3


def every_step() -> int:
    """The check, then for each decoding the open arm and gate 1, then the handover arm, the guess
    and gates 2 and 3. A decoding stops at the first gate it fails."""
    if check():
        return 3
    for dec in DECODINGS:
        if write(dec, "open"):
            _stop(dec, "more than 5% of the open arm's texts are short")
            continue
        score(dec, "open")
        lab = _labels(_rows(p1._tok()), _load(dec, "open"))
        if (
            _accuracy(_scores(dec, "open")[f"diff_{WORDS}"], lab["pair"])["interval"][0]
            < ta.GATE_AT
        ):
            gates(dec)  # records gate 1 failed and nothing after it
            continue
        if write(dec, "handover"):
            _stop(dec, "gate 1 passed, and more than 5% of the handover arm's texts are short")
            continue
        score(dec, "handover")
        guess(dec)
        gates(dec)
    return 0


if __name__ == "__main__":
    one = {"episodes": episodes, "check": check, "all": every_step}
    two = {"guess": guess, "gates": gates}
    three = {"write": write, "score": score}
    a = sys.argv[1:]
    if a and a[0] in one and len(a) == 1:
        raise SystemExit(one[a[0]]())
    if len(a) == 2 and a[0] in two and a[1] in DECODINGS:
        raise SystemExit(two[a[0]](a[1]))
    if len(a) == 3 and a[0] in three and a[1] in DECODINGS and a[2] in WRITE_ARMS:
        raise SystemExit(three[a[0]](a[1], a[2]))
    raise SystemExit(str(__doc__))
