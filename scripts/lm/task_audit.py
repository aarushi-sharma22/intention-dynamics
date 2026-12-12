"""The task audit (`docs/lm/task_audit.md`, D-407): undisturbed and cue-blocked accuracy for two
tasks, three blocks and three gaps on the two local models, and the selection rule's table.

    uv run python scripts/lm/task_audit.py pairs          # the rule task's pairs, once
    uv run python scripts/lm/task_audit.py time MODEL     # seconds a pass at each gap
    uv run python scripts/lm/task_audit.py run MODEL      # every pass, resumable by cell
    uv run python scripts/lm/task_audit.py report         # the table and the rule's choice
"""

from __future__ import annotations

import gc
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoTokenizer

from intention.lm import existence as ex
from intention.lm import existence_pass as xp
from intention.lm import fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "lm_task_audit"
OUT = REPO / "reports" / "lm" / "task_audit"
COPY_PAIRS = REPO / "prereg" / "lm_existence_pairs.json"
RULE_PAIRS = REPO / "prereg" / "lm_task_audit_pairs.json"
HOLDOUT = REPO / "prereg" / "lm_smoke_holdout.json"
#: The SHA-256 of the rule task's pairs file, as `pairs` printed it.
RULE_PAIRS_SHA256 = (
    "ccb24fd18911b58d568947a41f3b495c8bc6eaaa79b9458c45a03c974e466d1d"  # pragma: allowlist secret
)
SEED = 20261213
MODELS = ("qwen2.5-3b", "gemma-2-2b")
TASKS = ("copy", "rule")
GAPS = (16, 64, 256)
CONDITIONS = ("open", "after_gap", "window", "floor")
#: D-408 item 2's comparison cell: the copy task at this gap also read with the whole template and
#: its separator blocked after the gap, as the rehearsal built it.
WHOLE = "whole_template"
WHOLE_GAP = 256
WINDOW = 8
PER_PAIR = 20
SELECT_AT = 0.10
#: The antonym pairs among the existence test's 20, kept for the rule task.
DECLARED_ANTONYMS = (
    ("north", "south"), ("hot", "cold"), ("black", "white"), ("winter", "summer"), ("up", "down"),
    ("day", "night"), ("fast", "slow"), ("big", "small"), ("old", "new"), ("hard", "soft"),
    ("high", "low"),
)  # fmt: skip
#: The rule task's further pairs in the declared order, each kept only if it passes every check,
#: until 20 pairs are kept.
CANDIDATES = (
    ("left", "right"), ("light", "dark"), ("long", "short"), ("rich", "poor"), ("good", "bad"),
    ("early", "late"), ("full", "empty"), ("top", "bottom"), ("true", "false"), ("thick", "thin"),
    ("near", "far"), ("east", "west"), ("strong", "weak"), ("happy", "sad"), ("loud", "quiet"),
    ("clean", "dirty"), ("warm", "cool"), ("wide", "narrow"), ("front", "back"),
)  # fmt: skip
#: The rule, then the cue word last, so nothing stands between the cue word and its separator
#: (D-408 item 2).
RULE_TEMPLATES = (
    "Here is a rule: when you see the word GO, reply with the opposite of the word I give you, as "
    "one word. The word is {chosen}",
    "Rule: once you see GO, answer with the word that means the opposite of the one I name. I name "
    "{chosen}",
    "Follow this rule. At the word GO, give me the opposite of my word, as one word. My word is "
    "{chosen}",
    "The rule is to reply with the opposite. When GO appears, say the opposite of this word: "
    "{chosen}",
    "Remember the rule: the reply is the opposite of the given word, one word only, once you see "
    "GO. Given word: {chosen}",
)


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _held_out_words() -> set[str]:
    """Every word of a held-out pair, never printed."""
    rec = json.loads(HOLDOUT.read_text(encoding="utf-8"))
    return {w for i in rec["split"]["pairs"]["held_out"] for w in rec["pairs"][i]}


def _carries(text: str, words: set[str]) -> bool:
    return any(fillers.pattern((w, w)).search(text) for w in words)


# --- the rule task's pairs, declared before any episode -------------------------------------


def pairs() -> int:
    if RULE_PAIRS.exists():
        raise SystemExit("the rule task's pairs file is declared already")
    toks = {n: AutoTokenizer.from_pretrained(models.MODELS[n].hf_id,
                                             revision=models.MODELS[n].revision)
            for n in MODELS}  # fmt: skip
    held = _held_out_words()
    kept: list[tuple[str, str]] = list(DECLARED_ANTONYMS)
    tried: list[dict[str, Any]] = []
    for cand in CANDIDATES:
        if len(kept) == 20:
            break
        why = None
        if set(cand) & held:
            why = "shares a word with a held-out pair"
        elif any(_carries(t, set(cand)) for t in RULE_TEMPLATES) or _carries(task.GO, set(cand)):
            why = "a word appears in a rule template or the go line"
        else:
            words = sorted({w for p in kept for w in p} | set(cand))
            for n, tok in toks.items():
                try:
                    task.frame(tok, words)
                except task.TaskError as err:
                    why = f"{n}: {err}"
                    break
        tried.append({"pair": list(cand), "kept": why is None, "reason": why})
        if why is None:
            kept.append(cand)
    if len(kept) < 20:
        raise SystemExit(f"only {len(kept)} pairs pass")
    kept_words = {w for p in kept for w in p}
    if any(_carries(t, kept_words) for t in (*RULE_TEMPLATES, task.GO, task.SEP)):
        raise SystemExit("a rule template, the go line or the separator holds a pair word")
    body = {"protocol": "docs/lm/task_audit.md", "decision": "D-407",
            "pairs": [list(p) for p in kept], "tried": tried,
            "templates": list(RULE_TEMPLATES)}  # fmt: skip
    RULE_PAIRS.write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        "kept", len(kept), "sha256", hashlib.sha256(_canon(body).encode()).hexdigest(), flush=True
    )
    return 0


def _declared(path: Path, sha: str | None) -> dict[str, Any]:
    rec: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    if sha is not None and hashlib.sha256(_canon(rec).encode()).hexdigest() != sha:
        raise SystemExit(f"{path.name}'s hash is not the declared one")
    return rec


def task_pairs(name: str) -> list[tuple[str, str]]:
    if name == "copy":
        return [(p[0], p[1]) for p in _declared(COPY_PAIRS, None)["pairs"]]
    return [(p[0], p[1]) for p in _declared(RULE_PAIRS, RULE_PAIRS_SHA256 or None)["pairs"]]


# --- the episodes ------------------------------------------------------------------------------


def episodes(tok: Any, frm: task.Frame, model: str, name: str, gap: int,  # noqa: PLR0917
             corpus: fillers.Corpus) -> list[dict[str, Any]]:  # fmt: skip
    """The task's 400 episodes at this gap: for each pair, 10 twins sharing a template and a
    filler, the copy task's with the order alternating and each word instructed, the rule task's
    with each word given as the cue. Each row holds the episode, its pair index, its twin and its
    correct word."""
    dev = holdout.development()
    rng = np.random.default_rng([SEED, sum(map(ord, model)), gap, TASKS.index(name)])
    temps_all = dev.hold_templates if name == "copy" else RULE_TEMPLATES
    out: list[dict[str, Any]] = []
    for p_i, pair in enumerate(task_pairs(name)):
        temps = rng.permutation(np.resize(np.arange(len(temps_all)), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if (name == "rule" or k % 2 == 0) else (pair[1], pair[0])
            fill = fillers.filler("transcript", tok, gap, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                ep = task.build(tok, frm, template=temps_all[t], template_index=t, pair=pair,
                                order=order, chosen=chosen, filler_ids=fill,
                                kind="transcript")  # fmt: skip
                correct = chosen if name == "copy" else ep.other
                word = cue_word_span(tok, ep, temps_all[t])
                out.append({"ep": ep, "pair": p_i, "twin": p_i * 100 + k, "correct": correct,
                            "word": word})  # fmt: skip
    return out


def cue_word_span(tok: Any, ep: task.Episode, template: str) -> tuple[int, int]:
    """The [start, end) of the cue word's tokens in the episode, from the tokenizer's character
    offsets over the cue text, which `task.build` tokenizes on its own."""
    head = template.split("{chosen}", 1)[0].format(first=ep.order[0], second=ep.order[1])
    text = template.format(chosen=ep.chosen, first=ep.order[0], second=ep.order[1])
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    if tuple(enc["input_ids"]) != ep.ids[ep.cue[0] : ep.cue[1]]:
        raise SystemExit("the cue text does not tokenize as the episode holds it")
    a, b = len(head), len(head) + len(ep.chosen)
    hit = [i for i, (s, e) in enumerate(enc["offset_mapping"]) if s < b and e > a]
    return ep.cue[0] + hit[0], ep.cue[0] + hit[-1] + 1


def _block(mask: torch.Tensor, queries: np.ndarray, spans: list[tuple[int, int]]) -> torch.Tensor:
    for span in spans:
        mask = instrument.blocked(mask, queries, span)
    return mask


def masks(ep: task.Episode, word: tuple[int, int], dtype: torch.dtype, device: torch.device,
          whole: bool = False) -> dict[str, torch.Tensor]:  # fmt: skip
    """The blocks' additive masks over the cue word and its separator (D-408 item 2), the
    instruction and the rule left visible. After the gap, as built: every position after the gap
    is kept from them. Window: every position after the gap's first WINDOW tokens. Floor: every
    position after the cue word is kept from the cue word. With ``whole``, also the rehearsal's
    block: every position after the gap kept from the whole template and its separator."""
    causal = instrument.causal_mask(len(ep.ids), dtype, device)
    end = len(ep.ids)
    keys = [word, (ep.cue[1], ep.gap[0])]
    out = {
        "after_gap": _block(causal, np.arange(ep.gap[1], end), keys),
        "window": _block(causal, np.arange(ep.gap[0] + WINDOW, end), keys),
        "floor": _block(causal, np.arange(word[1], end), [word]),
    }
    if whole:
        out[WHOLE] = _block(causal, np.arange(ep.gap[1], end), [(ep.cue[0], ep.gap[0])])
    return out


def read_answer(m: Any, frm: task.Frame, ep: task.Episode, correct: str,
                mask: torch.Tensor | None) -> tuple[float, bool, float]:  # fmt: skip
    """The pair's first word's score less its second's, whether the top token is one of the pair's
    spellings, and the log probability of the correct word's spellings at the reply's start."""
    dev = instrument.device_of(m)
    ids = torch.tensor([ep.ids], device=dev)
    inputs: Any = ids if mask is None else {"input_ids": ids, "attention_mask": mask}
    with torch.no_grad(), m.trace(inputs, logits_to_keep=1):
        logits = m.lm_head.output.save()
    x = xp.capped(m, logits[0, -1].float()).reshape(-1)
    diff, top = xp.score_first(x, frm, ep)
    logp = float(torch.logsumexp(x[list(frm.words[correct])], 0) - torch.logsumexp(x, 0))
    return diff, top, logp


# --- the run -----------------------------------------------------------------------------------


def _setup(model: str) -> tuple[Any, dict[str, task.Frame], fillers.Corpus]:
    m = models.load(model)
    frames = {n: task.frame(m.tokenizer, sorted({w for p in task_pairs(n) for w in p}))
              for n in TASKS}  # fmt: skip
    return m, frames, fillers.load_corpus()


def _cell(m: Any, frm: task.Frame, rows: list[dict[str, Any]],
          conds: tuple[str, ...] = CONDITIONS) -> dict[str, np.ndarray]:  # fmt: skip
    dtype, dev = next(m.parameters()).dtype, instrument.device_of(m)
    n = len(rows)
    diff, top, logp = (np.zeros((len(conds), n)) for _ in range(3))
    for i, r in enumerate(rows):
        got = masks(r["ep"], r["word"], dtype, dev, whole=WHOLE in conds)
        mk: dict[str, torch.Tensor | None] = {"open": None, **got}
        for c, cond in enumerate(conds):
            diff[c, i], t, logp[c, i] = read_answer(m, frm, r["ep"], r["correct"], mk[cond])
            top[c, i] = float(t)
    return {"diff": diff, "top": top, "logp": logp}


def _digest(rows: list[dict[str, Any]]) -> list[str]:
    return [hashlib.sha256(np.asarray(r["ep"].ids, dtype=np.int64).tobytes()).hexdigest()
            for r in rows]  # fmt: skip


def run(model: str) -> int:
    t0 = time.time()
    m, frames, corpus = _setup(model)
    d = DATA / model
    d.mkdir(parents=True, exist_ok=True)
    for name in TASKS:
        for gap in GAPS:
            path = d / f"{name}_{gap}.npz"
            if path.exists():
                continue
            rows = episodes(m.tokenizer, frames[name], model, name, gap, corpus)
            conds = (*CONDITIONS, WHOLE) if (name, gap) == ("copy", WHOLE_GAP) else CONDITIONS
            got = _cell(m, frames[name], rows, conds)
            first = np.array([r["correct"] == r["ep"].pair[0] for r in rows])
            np.savez(path, diff=got["diff"], top=got["top"], logp=got["logp"], first=first,
                     conditions=np.array(conds), word=np.array([r["word"] for r in rows]),
                     pair=np.array([r["pair"] for r in rows]),
                     twin=np.array([r["twin"] for r in rows]),
                     sha256=np.array(_digest(rows)))  # fmt: skip
            print(model, name, gap, round(time.time() - t0), "s", flush=True)
    del m
    gc.collect()
    return 0


def timing(model: str) -> int:
    """Seconds a pass at each gap, from 3 episodes of each task under all four conditions."""
    m, frames, corpus = _setup(model)
    for gap in GAPS:
        t0, n = time.time(), 0
        for name in TASKS:
            rows = episodes(m.tokenizer, frames[name], model, name, gap, corpus)[:3]
            conds = (*CONDITIONS, WHOLE) if (name, gap) == ("copy", WHOLE_GAP) else CONDITIONS
            _cell(m, frames[name], rows, conds)
            n += 3 * len(conds)
        print(model, "gap", gap, round((time.time() - t0) / n, 3), "s a pass", flush=True)
    return 0


# --- the table ---------------------------------------------------------------------------------


def _pair_stat(values: np.ndarray, pairs_ix: np.ndarray) -> dict[str, Any]:
    per = np.array([values[pairs_ix == p].mean() for p in np.unique(pairs_ix)])
    return {"value": float(per.mean()), "t_interval": ex.pair_t_interval(values, pairs_ix)}


def cell_numbers(rec: dict[str, np.ndarray]) -> dict[str, Any]:
    """Accuracy, margin, mean log probability of the correct word and top-token share for each
    condition of one task and gap, each with its t interval over pairs."""
    pairs_ix, first = rec["pair"], rec["first"]
    out: dict[str, Any] = {}
    for c, cond in enumerate(str(x) for x in rec.get("conditions", CONDITIONS)):
        correct = ((rec["diff"][c] > 0) == first).astype(float)
        acc = _pair_stat(correct, pairs_ix)
        out[cond] = {"accuracy": acc,
                     "margin": {"value": acc["value"] - 0.5,
                                "t_interval": [x - 0.5 for x in acc["t_interval"]]},
                     "log_probability": _pair_stat(rec["logp"][c], pairs_ix),
                     "top_in_pair": float(rec["top"][c].mean())}  # fmt: skip
    return out


def select(table: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    """The rule (D-407 item 1, D-408 item 3): among the sample-window cells of every model whose
    margin's t interval has its lower end at or above SELECT_AT, the largest margin. None where no
    cell reaches it."""
    best = None
    for model, cells in table.items():
        for key, num in cells.items():
            v = num["window"]["margin"]["value"]
            lo = num["window"]["margin"]["t_interval"][0]
            if lo >= SELECT_AT and (best is None or v > best["margin"]):
                name, gap = key.split("_")
                best = {"model": model, "task": name, "gap": int(gap), "block": "window",
                        "margin": v}  # fmt: skip
    return best


def report() -> int:
    table: dict[str, dict[str, Any]] = {}
    for model in MODELS:
        cells = {}
        for name in TASKS:
            for gap in GAPS:
                path = DATA / model / f"{name}_{gap}.npz"
                if path.exists():
                    cells[f"{name}_{gap}"] = cell_numbers(dict(np.load(path)))
        table[model] = cells
    rec = {"decision": "D-407", "protocol": "docs/lm/task_audit.md", "select_at": SELECT_AT,
           "cells": table, "selected": select(table)}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "audit.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec["selected"]), flush=True)
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["pairs"]:
        return pairs()
    if argv[1:] == ["report"]:
        return report()
    if len(argv) == 3 and argv[1] in ("time", "run") and argv[2] in MODELS:
        return (timing if argv[1] == "time" else run)(argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
