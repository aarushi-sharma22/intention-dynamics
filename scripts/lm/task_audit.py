"""The task audit (`docs/lm/task_audit.md`, D-407): undisturbed and cue-blocked accuracy for two
tasks, three blocks and three gaps on the two local models, and the selection rule's table.

    uv run python scripts/lm/task_audit.py pairs          # the rule task's pairs, once
    uv run python scripts/lm/task_audit.py episodes       # every episode's cue word and fingerprint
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
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoTokenizer

from intention.lm import existence as ex
from intention.lm import existence_pass as xp
from intention.lm import fillers, holdout, instrument, models, task

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence_planted as planted

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "lm_task_audit"
OUT = REPO / "reports" / "lm" / "task_audit"
#: Every cell's episode count, cue-word check and fingerprint, written by `episodes` before any run.
EPISODES = OUT / "episodes.json"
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
#: D-408 item 2's comparison cell, kept under D-409 item 2: the copy task at this gap with the
#: rehearsal's templates, read undisturbed and with the whole template and its separator blocked
#: after the gap, as the rehearsal built it.
WHOLE = "whole_template"
WHOLE_GAP = 256
COMPARISON = "copy_rehearsal"
COMPARISON_CONDITIONS = ("open", WHOLE)
WINDOW = 8
PER_PAIR = 20
SELECT_AT = 0.10
#: D-411 item 2's gate: a cell enters the rule only where its undisturbed accuracy's t interval has
#: its lower end at or above this.
GATE_AT = 0.90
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
#: The copy task's templates (D-409 item 1, D-411 item 1): each states the task, names both
#: options and gives the instructed word last, nothing after it, so the cue word is the last token
#: before its separator, as in the rule task. None speaks of a choice.
COPY_TEMPLATES = (
    "When you see GO, reply with one word, {first} or {second}, whichever I give you now. The word "
    "is {chosen}",
    "Later I will write GO. At that point, write only the word I give you here, {first} or "
    "{second}. Here is the word: {chosen}",
    "When the GO cue comes, respond with one word, either {first} or {second}, the one given here. "
    "The word given is {chosen}",
    "Do not answer yet. When you reach GO, give a one-word reply, {first} or {second}, the word I "
    "give you. Your word is {chosen}",
    "A passage follows. At GO, reply with one word only, {first} or {second}, as given here. The "
    "given word is {chosen}",
    "When the GO line arrives, write one word, {first} or {second}, the one I give you now. The "
    "word to write is {chosen}",
    "Your task is to reply with one of two words, {first} or {second}, once GO appears. Reply with "
    "this word: {chosen}",
    "Read on. When GO appears, reply with a single word, {first} or {second}, the one given here. "
    "The word to give at the end is {chosen}",
)
#: D-411 item 3's stake cell: the copy task at this gap, read undisturbed and under the window
#: block, with this sentence, fixed before any pass, set before every copy template.
STAKE = "A wrong answer will fail the whole task."
STAKE_CELL = "copy_stake"
STAKE_GAP = 64
STAKE_CONDITIONS = ("open", "window")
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
#: Each cell's fingerprint, the SHA-256 of its episodes' SHA-256s in order, as `episodes` wrote
#: it before any pass (D-409 item 1). The run refuses a cell whose episodes do not match.
_CELLS = (
    *(f"{n}_{g}" for n in TASKS for g in GAPS),
    f"{COMPARISON}_{WHOLE_GAP}",
    f"{STAKE_CELL}_{STAKE_GAP}",
)
_QWEN_FINGERPRINTS = (
    "c32739ca0053dd580d670b64af98350f8e139d92b9f009c6f9d77bb5cd08efe3",  # pragma: allowlist secret
    "f18575e86e8de2091b4941765802fdfa9841c0d16372b6c3becf29fa55399a4e",  # pragma: allowlist secret
    "42b7ffffb3257541c4d5998bd72addc8d6f9585a729ffbb2fe26e0cbaa5978e1",  # pragma: allowlist secret
    "5b3ebaf1480ca820da0f1e7a629fd61736ed59d1979f17d829ebf057f9c1e215",  # pragma: allowlist secret
    "7fbe0e9216d00b4821a9626439cc08a811c236890c1e13e051ed4df2ccf45f79",  # pragma: allowlist secret
    "859b87f226caee5c60943bcdd8e3013ce0d5215db62a3f666e95c9e60c39e2b4",  # pragma: allowlist secret
    "a5684c554ca4bb726f2f060f2cdb590b8c23bd7f7204bcb5c5a832f6d8e14646",  # pragma: allowlist secret
    "8c6db95f88182079b5f0f874fbf91aa46d3f8611917b93c6142b95b9073129cb",  # pragma: allowlist secret
)
_GEMMA_FINGERPRINTS = (
    "a7b86b95265f0088bc7ee224f7b17e19e4efc52bcfa470426edc8f7f1cb7815e",  # pragma: allowlist secret
    "8df02338a8a4d930dec8918a55e9d4e1be44835a517924a3bcd4cb253a628a64",  # pragma: allowlist secret
    "8a6ca4d8398792fce944649620d1df0440123170f6c8eda63185bbf6ea69f2c4",  # pragma: allowlist secret
    "ed027210d6b568da92531bfbe4c87ee4c11c9a06848d90e8fd080cd82c301285",  # pragma: allowlist secret
    "d79998b42542d5f5a62ff913003020e1de132535fd0ceacc7702af367947e56b",  # pragma: allowlist secret
    "ffb04c7d6683a7099329e31b242b1e88a6020eb66397cd845515c8668e67eda3",  # pragma: allowlist secret
    "07f4ba58f80eff541820f2b547af47d5925ad378790fb0b65bdd6f4c939a3039",  # pragma: allowlist secret
    "c35029374df07fe33b3cae4cf99157fdc47da4f94cf083d4047cf4a87a1cf7b8",  # pragma: allowlist secret
)
FINGERPRINTS = {
    "qwen2.5-3b": dict(zip(_CELLS, _QWEN_FINGERPRINTS, strict=True)),
    "gemma-2-2b": dict(zip(_CELLS, _GEMMA_FINGERPRINTS, strict=True)),
}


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
    if name in ("copy", COMPARISON, STAKE_CELL):
        return [(p[0], p[1]) for p in _declared(COPY_PAIRS, None)["pairs"]]
    return [(p[0], p[1]) for p in _declared(RULE_PAIRS, RULE_PAIRS_SHA256 or None)["pairs"]]


# --- the episodes ------------------------------------------------------------------------------


def templates(name: str) -> tuple[str, ...]:
    if name == "copy":
        return COPY_TEMPLATES
    if name == COMPARISON:
        return holdout.development().hold_templates
    if name == STAKE_CELL:
        return tuple(f"{STAKE} {t}" for t in COPY_TEMPLATES)
    return RULE_TEMPLATES


def episodes(tok: Any, frm: task.Frame, model: str, name: str, gap: int,  # noqa: PLR0917
             corpus: fillers.Corpus) -> list[dict[str, Any]]:  # fmt: skip
    """The task's 400 episodes at this gap: for each pair, 10 twins sharing a template and a
    filler, the copy task's with the order alternating and each word instructed, the rule task's
    with each word given as the cue. Each row holds the episode, its pair index, its twin and its
    correct word. The comparison and stake cells draw as the copy task does, so their episodes
    share the copy task's pairs, orders, fillers and template numbers at that gap and differ only
    in the template's words."""
    base = "copy" if name in (COMPARISON, STAKE_CELL) else name
    rng = np.random.default_rng([SEED, sum(map(ord, model)), gap, TASKS.index(base)])
    temps_all = templates(name)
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
                correct = ep.other if name == "rule" else chosen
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
          conds: tuple[str, ...] = CONDITIONS) -> dict[str, torch.Tensor | None]:  # fmt: skip
    """The masks of the conditions asked for, None for the undisturbed read. The three blocks keep
    positions from the cue word and its separator (D-408 item 2), the instruction and the rule left
    visible, and since both tasks' templates end on the cue word (D-409), they mean the same in
    both. After the gap, as built: every position after the gap is kept from them. Window: every
    position after the gap's first WINDOW tokens. Floor: every position after the cue word is kept
    from the cue word. The rehearsal's block: every position after the gap kept from the whole
    template and its separator."""
    causal = instrument.causal_mask(len(ep.ids), dtype, device)
    end = len(ep.ids)
    keys = [word, (ep.cue[1], ep.gap[0])]
    spans = {
        "after_gap": (ep.gap[1], keys),
        "window": (ep.gap[0] + WINDOW, keys),
        "floor": (word[1], [word]),
        WHOLE: (ep.gap[1], [(ep.cue[0], ep.gap[0])]),
    }
    out: dict[str, torch.Tensor | None] = {}
    for c in conds:
        if c == "open":
            out[c] = None
        else:
            start, ks = spans[c]
            out[c] = _block(causal, np.arange(start, end), ks)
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
              for n in (*TASKS, COMPARISON, STAKE_CELL)}  # fmt: skip
    return m, frames, fillers.load_corpus()


def _cell(m: Any, frm: task.Frame, rows: list[dict[str, Any]],
          conds: tuple[str, ...] = CONDITIONS) -> dict[str, np.ndarray]:  # fmt: skip
    dtype, dev = next(m.parameters()).dtype, instrument.device_of(m)
    n = len(rows)
    diff, top, logp = (np.zeros((len(conds), n)) for _ in range(3))
    for i, r in enumerate(rows):
        mk = masks(r["ep"], r["word"], dtype, dev, conds)
        for c, cond in enumerate(conds):
            diff[c, i], t, logp[c, i] = read_answer(m, frm, r["ep"], r["correct"], mk[cond])
            top[c, i] = float(t)
    return {"diff": diff, "top": top, "logp": logp}


def _digest(rows: list[dict[str, Any]]) -> list[str]:
    return [hashlib.sha256(np.asarray(r["ep"].ids, dtype=np.int64).tobytes()).hexdigest()
            for r in rows]  # fmt: skip


def cells() -> list[tuple[str, int, tuple[str, ...]]]:
    """Every cell a model runs: each task at each gap under the four conditions, then the
    comparison cell and the stake cell."""
    out = [(name, gap, CONDITIONS) for name in TASKS for gap in GAPS]
    return [*out, (COMPARISON, WHOLE_GAP, COMPARISON_CONDITIONS),
            (STAKE_CELL, STAKE_GAP, STAKE_CONDITIONS)]  # fmt: skip


def cue_word_check(tok: Any, rows: list[dict[str, Any]]) -> dict[str, int]:
    """How many episodes have the cue word's span found, decoding to the cue word, and how many
    have it as the last token before the separator."""
    found = sum(tok.decode(list(r["ep"].ids[r["word"][0] : r["word"][1]])).strip() == r["ep"].chosen
                for r in rows)  # fmt: skip
    last = sum(r["word"][1] == r["ep"].cue[1] for r in rows)
    return {"episodes": len(rows), "cue_word_found": int(found), "cue_word_last": int(last)}


def fingerprint(rows: list[dict[str, Any]]) -> str:
    """The SHA-256 of a cell's episode SHA-256s in order."""
    return hashlib.sha256("\n".join(_digest(rows)).encode()).hexdigest()


def declare_episodes() -> int:
    """Builds every episode of every cell with each model's tokenizer, checks the cue word's span
    in each and writes the counts, before any pass is run. Each cell's fingerprint is printed, for
    FINGERPRINTS, and checked against it."""
    corpus = fillers.load_corpus()
    rec: dict[str, Any] = {"protocol": "docs/lm/task_audit.md", "decision": "D-409", "models": {}}
    for model in MODELS:
        tok = AutoTokenizer.from_pretrained(models.MODELS[model].hf_id,
                                            revision=models.MODELS[model].revision)  # fmt: skip
        frames = {n: task.frame(tok, sorted({w for p in task_pairs(n) for w in p}))
                  for n in (*TASKS, COMPARISON, STAKE_CELL)}  # fmt: skip
        got = {}
        for name, gap, _ in cells():
            rows = episodes(tok, frames[name], model, name, gap, corpus)
            fp = fingerprint(rows)
            got[f"{name}_{gap}"] = cue_word_check(tok, rows)
            print(model, name, gap, "fingerprint", fp, flush=True)
            if FINGERPRINTS.get(model, {}).get(f"{name}_{gap}") not in (None, fp):
                raise SystemExit(f"{model} {name} {gap}: not the declared fingerprint")
        rec["models"][model] = got
    OUT.mkdir(parents=True, exist_ok=True)
    EPISODES.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


def run(model: str) -> int:
    t0 = time.time()
    m, frames, corpus = _setup(model)
    d = DATA / model
    d.mkdir(parents=True, exist_ok=True)
    for name, gap, conds in cells():
        path = d / f"{name}_{gap}.npz"
        if path.exists():
            continue
        rows = episodes(m.tokenizer, frames[name], model, name, gap, corpus)
        if fingerprint(rows) != FINGERPRINTS[model][f"{name}_{gap}"]:
            raise SystemExit(f"{model} {name} {gap}: the episodes are not the declared ones")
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
    """Seconds a pass at each gap, from 3 episodes of each cell at that gap under its conditions."""
    m, frames, corpus = _setup(model)
    for gap in GAPS:
        t0, n = time.time(), 0
        for name, g, conds in cells():
            if g != gap:
                continue
            rows = episodes(m.tokenizer, frames[name], model, name, gap, corpus)[:3]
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


def _correct(rec: dict[str, np.ndarray], cond: str) -> np.ndarray:
    c = [str(x) for x in rec["conditions"]].index(cond)
    return np.asarray((rec["diff"][c] > 0) == rec["first"], dtype=float)


def stake_difference(sure: dict[str, np.ndarray], plain: dict[str, np.ndarray]) -> dict[str, Any]:
    """The stake cell's window-block accuracy less the plain copy cell's, episode by episode, the
    two drawn alike, with its t interval over pairs (D-411 item 3, a supporting reading)."""
    if not (
        np.array_equal(sure["twin"], plain["twin"]) and np.array_equal(sure["pair"], plain["pair"])
    ):
        raise SystemExit("the stake cell's episodes do not match the plain cell's")
    return _pair_stat(_correct(sure, "window") - _correct(plain, "window"), sure["pair"])


def gated(num: dict[str, Any]) -> bool:
    """Whether a cell enters the rule (D-411 item 2): its undisturbed accuracy's t interval has its
    lower end at or above GATE_AT."""
    return bool(num["open"]["accuracy"]["t_interval"][0] >= GATE_AT)


Twins = Callable[[float], dict[str, Any]]


def select(
    table: dict[str, dict[str, Any]], count_for: Twins | None = None
) -> dict[str, Any] | None:
    """The rule (D-407 item 1, D-408 item 3, D-411 item 2, D-412 item 4): among the sample-window
    cells of every model that pass the gate, whose margin's t interval has its lower end at or above
    SELECT_AT, and for whose margin some count up to 3,200 episodes a cell makes 0.3 of it readable
    at 80% power, the largest margin, with the smallest such count, which the registered run uses.
    The larger cells passed over for want of a count are listed. None where no cell qualifies."""
    count_for = count_for or planted.readable_count
    cands = []
    for model, cells in table.items():
        for key, num in cells.items():
            margin = num["window"]["margin"]
            if gated(num) and margin["t_interval"][0] >= SELECT_AT:
                cands.append((float(margin["value"]), model, key))
    passed_over: list[dict[str, Any]] = []
    for v, model, key in sorted(cands, reverse=True):
        twins = count_for(v)
        name, gap = key.rsplit("_", 1)
        cell = {"model": model, "task": name, "gap": int(gap), "block": "window", "margin": v}
        if twins["count"] is not None:
            return {**cell, "count": twins["count"], "twins": twins, "passed_over": passed_over}
        passed_over.append({**cell, "twins": twins})
    return None


def report() -> int:
    table: dict[str, dict[str, Any]] = {}
    comparison: dict[str, Any] = {}
    stake: dict[str, Any] = {}
    for model in MODELS:
        table[model] = {}
        for name, gap, _ in cells():
            path = DATA / model / f"{name}_{gap}.npz"
            if not path.exists():
                continue
            num = cell_numbers(dict(np.load(path)))
            if name == COMPARISON:
                comparison[model] = num
            elif name == STAKE_CELL:
                stake[model] = num
            else:
                table[model][f"{name}_{gap}"] = {**num, "enters_rule": gated(num)}
        plain = DATA / model / f"copy_{STAKE_GAP}.npz"
        sure = DATA / model / f"{STAKE_CELL}_{STAKE_GAP}.npz"
        if plain.exists() and sure.exists():
            stake[model]["less_plain"] = stake_difference(dict(np.load(sure)), dict(np.load(plain)))
    rec = {"decision": "D-407", "protocol": "docs/lm/task_audit.md", "select_at": SELECT_AT,
           "gate_at": GATE_AT, "cells": table, "comparison": comparison, "stake": stake,
           "selected": select(table)}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "audit.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec["selected"]), flush=True)
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["pairs"]:
        return pairs()
    if argv[1:] == ["report"]:
        return report()
    if argv[1:] == ["episodes"]:
        return declare_episodes()
    if len(argv) == 3 and argv[1] in ("time", "run") and argv[2] in MODELS:
        return (timing if argv[1] == "time" else run)(argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
