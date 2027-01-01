"""Part 3 of the wait-axes spec, Mamba-1.4B across tokens (`docs/lm/2026-12-17_wait_axes_spec.md`,
started by D-478, precisions in `docs/lm/2026-12-19_part3_precisions.md`).

    uv run python scripts/lm/wait_axes_part3.py check      # the model on the slow path, timed
    uv run python scripts/lm/wait_axes_part3.py examples   # the worked examples' pairs, screened
    uv run python scripts/lm/wait_axes_part3.py episodes   # both halves, before any pass
    uv run python scripts/lm/wait_axes_part3.py gate1      # accuracy at a gap of 0, both tasks

Only the read half is loaded. The held-out half is built and written once, with its hash, and
nothing here opens it.
"""

from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from intention.lm import fillers
from intention.lm import wait_axes as wa

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part1 as p1

REPO = p1.REPO
DATA = REPO / "data" / "lm_wait_axes" / "part3"
OUT = p1.OUT
DECLARED = REPO / "prereg" / "lm_wait_axes_part3.json"
HF_ID = "state-spaces/mamba-1.4b-hf"
REVISION = "6e46eae61c27280517feef46f536d16b91076f08"  # pragma: allowlist secret
TASKS = ("rule", "copy")
SEED = 20261219
GAPS = (0, 16, 64, 256)
PER_PAIR = 40
EXAMPLE_PASSAGE = 16
GO = "\nGO\nReply:"
#: Antonym pairs for the worked examples, tried in this order; the first three that pass the
#: screen are used (precisions, item 3).
CANDIDATES = (
    ("wet", "dry"),
    ("open", "closed"),
    ("rich", "poor"),
    ("happy", "sad"),
    ("thick", "thin"),
    ("loud", "quiet"),
    ("clean", "dirty"),
    ("first", "last"),
    ("cheap", "costly"),
    ("easy", "hard"),
    ("young", "aged"),
)
BATCH = 10
dev = torch.device("mps")


def _rng(*key: int) -> np.random.Generator:
    return np.random.default_rng([SEED, *key])


def _tok() -> Any:
    return AutoTokenizer.from_pretrained(HF_ID, revision=REVISION, local_files_only=True)


def _model() -> Any:
    m: Any = AutoModelForCausalLM.from_pretrained(
        HF_ID, revision=REVISION, dtype=torch.float32, local_files_only=True
    )
    return m.to(dev).eval()


def _ids(tok: Any, text: str) -> list[int]:
    return list(tok(text, add_special_tokens=False)["input_ids"])


def first_token(tok: Any, word: str) -> int:
    """The first token of the word with a leading space, which is how the reply begins."""
    return _ids(tok, " " + word)[0]


# --- the first step ------------------------------------------------------------------------------


@torch.no_grad()
def check() -> int:
    """The slow path in transformers: one-token steps against one pass, left padding, an edit of
    the recurrent state, memory and time (spec, Part 3, the model, item 3)."""
    t0 = time.time()
    rec: dict[str, Any] = {"decision": "D-478", "model": HF_ID, "revision": REVISION}
    m, rng = _model(), np.random.default_rng(0)
    rec["load_s"] = round(time.time() - t0, 1)

    def ids(b: int, n: int) -> torch.Tensor:
        return torch.tensor(rng.integers(1000, 30000, size=(b, n)), device=dev)

    def last(x: torch.Tensor, mask: torch.Tensor | None = None) -> torch.Tensor:
        got: torch.Tensor = m(input_ids=x, attention_mask=mask, use_cache=False).logits
        return got[:, -1].float().cpu()

    def steps(x: torch.Tensor, cut: int, edit: float) -> torch.Tensor:
        out = m(input_ids=x[:, :cut], use_cache=True)
        cache = out.cache_params
        for layer in cache.layers:
            s = layer.recurrent_states[0]
            s.add_(torch.randn_like(s) * s.std() * edit)
        for i in range(cut, x.shape[1]):
            got: torch.Tensor = m(
                input_ids=x[:, i : i + 1], cache_params=cache, use_cache=True
            ).logits
        return got[:, -1].float().cpu()

    x = ids(4, 40)
    rec["steps_against_one_pass"] = float((steps(x, 30, 0.0) - last(x)).abs().max())
    x = ids(2, 30)
    pad = torch.zeros(2, 7, dtype=torch.long, device=dev)
    mask = torch.cat([pad, torch.ones(2, 30, dtype=torch.long, device=dev)], 1)
    rec["left_padding_against_none"] = float(
        (last(torch.cat([pad, x], 1), mask) - last(x)).abs().max()
    )
    rec["real_edit_moves_logits_by"] = float((steps(x, 20, 1.0) - last(x)).abs().max())
    torch.mps.synchronize()
    t = time.time()
    last(ids(BATCH, 150))
    torch.mps.synchronize()
    rec["seconds_per_episode_of_150_tokens"] = round((time.time() - t) / BATCH, 3)
    rec["minutes_for_800_episodes_of_150_tokens"] = round(800 * (time.time() - t) / BATCH / 60, 1)
    rec["mps_allocated_gb"] = round(torch.mps.current_allocated_memory() / 1e9, 2)
    rec["max_rss_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)
    rec["passes"] = max(rec["steps_against_one_pass"], rec["left_padding_against_none"]) < 1e-3
    p1._write(OUT / "part3_check.json", rec)
    p1._say(json.dumps(rec))
    return 0 if rec["passes"] else 3


# --- the worked examples and the episodes -----------------------------------------------------


def examples(*, write: bool = True) -> list[tuple[str, str]]:
    """The first three candidate pairs clear of both tasks' pairs, of every held-out word (compared
    in code and never printed), of the templates and the go line, and one token each."""
    tok, held = _tok(), ta._held_out_words()
    used = {w for n in TASKS for p in ta.task_pairs(n) for w in p}
    text = " ".join((*ta.templates("rule"), *ta.templates("copy"), GO)).lower()
    kept, tried = [], []
    for cand in CANDIDATES:
        why = None
        if set(cand) & held:
            why = "shares a word with a held-out pair"
        elif set(cand) & used:
            why = "shares a word with a task pair"
        elif any(f" {w} " in f" {text} " for w in cand):
            why = "a word appears in a template or the go line"
        elif any(len(_ids(tok, " " + w)) != 1 for w in cand):
            why = "a word is more than one token"
        tried.append({"pair": list(cand), "kept": why is None, "reason": why})
        if why is None:
            kept.append(cand)
        if len(kept) == 3:
            break
    if len(kept) < 3:
        raise SystemExit("fewer than three example pairs pass")
    if write:
        p1._write(
            OUT / "part3_examples.json",
            {"decision": "D-478", "tried": tried, "kept": [list(k) for k in kept]},
        )
    return kept


def _instruction(name: str, t: int, order: tuple[str, str], chosen: str) -> str:
    return ta.templates(name)[t].format(chosen=chosen, first=order[0], second=order[1])


def prefix(
    tok: Any, name: str, t: int, kept: list[tuple[str, str]], corpus: fillers.Corpus
) -> list[int]:
    """Three worked examples in the template's own words, each with a passage of 16 tokens. The
    first and third give the pair's first word, the second its second word."""
    out: list[int] = []
    for k, pair in enumerate(kept):
        chosen = pair[k % 2]
        answer = pair[1 - k % 2] if name == "rule" else chosen
        passage = fillers.filler(
            "transcript", tok, EXAMPLE_PASSAGE, pair, rng=_rng(2, k), corpus=corpus
        )
        out += _ids(tok, _instruction(name, t, pair, chosen)) + _ids(tok, "\n") + passage
        out += _ids(tok, GO) + _ids(tok, " " + answer) + _ids(tok, "\n\n")
    return out


def build(tok: Any, name: str, half: int, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """A half's 800 episodes of a task, as in Part 1: for each pair 20 twins, each a template, a
    passage of 256 tokens and, in the copy task, an order, with each word as the cue. A gap of n
    uses the passage's first n tokens."""
    rng = _rng(1, half, TASKS.index(name))
    use = p1.split(name)[half]
    out: list[dict[str, Any]] = []
    for p_i, pair in enumerate(ta.task_pairs(name)):
        temps = rng.permutation(np.resize(np.asarray(use), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            order = pair if (name == "rule" or k % 2 == 0) else (pair[1], pair[0])
            passage = fillers.filler("transcript", tok, max(GAPS), pair, rng=rng, corpus=corpus)
            for chosen in pair:
                correct = (pair[1] if chosen == pair[0] else pair[0]) if name == "rule" else chosen
                out.append(
                    {
                        "pair": p_i,
                        "twin": p_i * 100 + k,
                        "template": int(t_raw),
                        "order": list(order),
                        "chosen": chosen,
                        "correct": correct,
                        "passage": passage,
                    }
                )
    return out


def fingerprint(rows: list[dict[str, Any]]) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def episodes() -> int:
    tok, corpus, kept = _tok(), fillers.load_corpus(), examples()
    rec: dict[str, Any] = {
        "decision": "D-478",
        "seed": SEED,
        "gaps": list(GAPS),
        "model": HF_ID,
        "revision": REVISION,
        "examples": [list(k) for k in kept],
        "precisions": "docs/lm/2026-12-19_part3_precisions.md",
        "earlier_runs": "no earlier run used this tokenizer, so no episode can "
        "match one of theirs token for token",
        "tasks": {},
    }
    held: dict[str, Any] = {}
    for name in TASKS:
        prints = []
        for half in (0, 1):
            rows = build(tok, name, half, corpus)
            prints.append(fingerprint(rows))
            if half == 1:
                held[name] = rows
        rec["tasks"][name] = {
            "read": {
                "templates": p1.split(name)[0],
                "episodes": len(rows),
                "fingerprint": prints[0],
            },
            "held_out": {
                "templates": p1.split(name)[1],
                "episodes": len(rows),
                "fingerprint": prints[1],
            },
        }
    if DECLARED.exists():
        old = json.loads(DECLARED.read_text(encoding="utf-8"))
        if old["tasks"] != rec["tasks"] or old["examples"] != rec["examples"]:
            raise SystemExit("the episodes are not the declared ones")
        p1._say("the episodes match the declared ones")
        return 0
    path = DATA / "held_out.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(held, sort_keys=True), encoding="utf-8")
    rec["held_out_file"] = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    p1._write(DECLARED, rec)
    p1._say("declared", {n: r["read"]["fingerprint"][:19] for n, r in rec["tasks"].items()})
    return 0


def read_half(tok: Any, name: str, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    rows = build(tok, name, 0, corpus)
    want = json.loads(DECLARED.read_text(encoding="utf-8"))["tasks"][name]["read"]["fingerprint"]
    if fingerprint(rows) != want:
        raise SystemExit(f"{name}: the read half is not the declared one")
    return rows


def sequence(
    tok: Any, name: str, row: dict[str, Any], gap: int, heads: dict[int, list[int]]
) -> list[int]:
    """The episode at a gap: the template's worked examples, the instruction ending on the cue, the
    passage's first `gap` tokens on a line of their own when there are any, and the go line."""
    ids = heads[row["template"]] + _ids(
        tok, _instruction(name, row["template"], tuple(row["order"]), row["chosen"])
    )
    if gap:
        ids += _ids(tok, "\n") + row["passage"][:gap]
    return ids + _ids(tok, GO)


# --- gate 1 -----------------------------------------------------------------------------------


@torch.no_grad()
def answers(m: Any, seqs: list[list[int]], tokens: list[tuple[int, int]]) -> np.ndarray:
    """The first word's score less the second's at the reply, one pass each, in batches of equal
    length."""
    out = np.zeros(len(seqs))
    by_len: dict[int, list[int]] = {}
    for i, s in enumerate(seqs):
        by_len.setdefault(len(s), []).append(i)
    for idx in by_len.values():
        for k in range(0, len(idx), BATCH):
            part = idx[k : k + BATCH]
            x = torch.tensor([seqs[i] for i in part], device=dev)
            logits = m(input_ids=x, use_cache=False).logits[:, -1].float().cpu()
            for j, i in enumerate(part):
                out[i] = float(logits[j, tokens[i][0]] - logits[j, tokens[i][1]])
    return out


def gate1() -> int:
    tok, corpus, t0 = _tok(), fillers.load_corpus(), time.time()
    kept = [tuple(k) for k in json.loads(DECLARED.read_text(encoding="utf-8"))["examples"]]
    m = _model()
    rec: dict[str, Any] = {
        "decision": "D-478",
        "gap": 0,
        "bar": "lower end at or above 0.90",
        "tasks": {},
    }
    for name in TASKS:
        rows = read_half(tok, name, corpus)
        heads = {t: prefix(tok, name, t, kept, corpus) for t in p1.split(name)[0]}
        pairs = ta.task_pairs(name)
        seqs: list[list[int]] = []
        tokens: list[tuple[int, int]] = []
        keys: dict[tuple[Any, ...], int] = {}
        for r in rows:
            key = (r["template"], tuple(r["order"]), r["chosen"])
            if key not in keys:
                keys[key] = len(seqs)
                pair = pairs[r["pair"]]
                seqs.append(sequence(tok, name, r, 0, heads))
                tokens.append((first_token(tok, pair[0]), first_token(tok, pair[1])))
        diff = answers(m, seqs, tokens)
        got = np.array([diff[keys[(r["template"], tuple(r["order"]), r["chosen"])]] for r in rows])
        y = np.array([1.0 if r["correct"] == pairs[r["pair"]][0] else -1.0 for r in rows])
        right = ((got > 0) == (y > 0)).astype(float)
        groups = np.array([r["pair"] for r in rows])
        acc = wa.stat(wa.by_pair(right, groups))
        rec["tasks"][name] = {
            "accuracy": acc,
            "passes": acc["interval"][0] >= 0.90,
            "distinct_prompts": len(seqs),
            "episodes": len(rows),
            "accuracy_by_pair": [float(v) for v in wa.by_pair(right, groups)],
            "prompt_tokens": [min(map(len, seqs)), max(map(len, seqs))],
        }
        p1._say(name, "accuracy", round(acc["value"], 3), acc["interval"], "prompts", len(seqs))
    rec["minutes"] = round((time.time() - t0) / 60, 1)
    p1._write(OUT / "part3_gate1.json", rec)
    p1._say(json.dumps(rec)[:600])
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    steps = {
        "check": check,
        "examples": lambda: (examples(), 0)[1],
        "episodes": episodes,
        "gate1": gate1,
    }
    if len(a) == 1 and a[0] in steps:
        raise SystemExit(steps[a[0]]())
    raise SystemExit(str(__doc__))
