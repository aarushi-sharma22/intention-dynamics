"""Part 3c of the wait-axes spec on Mamba-1.4B (D-485): Part 3b's form with the four worked examples
that carry a passage given passages of 64 tokens in place of 16, read to gate 2.

Steps:
    check     the stepped path against one pass with the new examples, before gate 1
    gate1     gate 1 on the read half at a gap of 0, both tasks, the rule task deciding
    gate2     gate 2 on the read half's rule episodes at a gap of 64
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

from intention.lm import fillers
from intention.lm import wait_axes as wa

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part1 as p1
import wait_axes_part3 as p3
import wait_axes_part3b as p3b

OUT = p3.OUT
EXAMPLE_PASSAGE = 64


def _rng(*key: int) -> np.random.Generator:
    """Part 3b's seed with 3 in front of every key, for Part 3c."""
    return np.random.default_rng([p3b.SEED, 3, *key])


def prefix(
    tok: Any, name: str, t: int, examples: list[tuple[str, str]], corpus: fillers.Corpus
) -> list[int]:
    """Part 3b's eight worked examples, laid out by its table, with passages of 64 tokens."""
    out: list[int] = []
    for k, pair in enumerate(examples):
        cue_i, flip, passage = p3b.shape(k)
        chosen = pair[cue_i]
        answer = pair[1 - cue_i] if name == "rule" else chosen
        order = (pair[1], pair[0]) if (flip and name == "copy") else pair
        out += p3._ids(tok, p3._instruction(name, t, order, chosen))
        if passage:
            out += p3._ids(tok, "\n") + fillers.filler(
                "transcript", tok, EXAMPLE_PASSAGE, pair, rng=_rng(2, k), corpus=corpus
            )
        out += p3._ids(tok, p3.GO) + p3._ids(tok, " " + answer) + p3._ids(tok, "\n\n")
    return out


def _texts(tok: Any, name: str, rows: list[dict[str, Any]]) -> dict[tuple[Any, ...], list[int]]:
    """Gate 1's distinct texts after the examples, keyed by template, order and cue: the
    instruction ending on the cue and the go line."""
    out: dict[tuple[Any, ...], list[int]] = {}
    for r in rows:
        key = (r["template"], tuple(r["order"]), r["chosen"])
        if key not in out:
            ins = p3._instruction(name, r["template"], tuple(r["order"]), r["chosen"])
            out[key] = p3._ids(tok, ins) + p3._ids(tok, p3.GO)
    return out


@torch.no_grad()
def check() -> int:
    """The stepped path against one pass over the whole text: two gate 1 texts of each read-half
    template of both tasks, by their scores, and two rule episodes of each rule template at a gap
    of 64, by their scores and the state after each layer."""
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, _ = p3b.screen(write=False)
    m = p3._model()
    rec: dict[str, Any] = {"decision": "D-485", "texts": []}
    worst_logit, worst_state = 0.0, 0.0
    for name in p3.TASKS:
        rows = p3.read_half(tok, name, corpus)
        texts = _texts(tok, name, rows)
        for t in p1.split(name)[0]:
            head = prefix(tok, name, t, examples, corpus)
            some = [v for k, v in texts.items() if k[0] == t][:2]
            cases = [("gap 0", np.array(some))]
            if name == "rule":
                mine = [r for r in rows if r["template"] == t][:2]
                cases.append(
                    (f"gap {p3b.GAP}", np.array([p3b._suffix(tok, r, p3b.GAP) for r in mine]))
                )
            for label, ids in cases:
                whole = torch.tensor([head + list(x) for x in ids], device=p3.dev)
                out = m(input_ids=whole, use_cache=False, output_hidden_states=True)
                h_one = torch.stack(out.hidden_states[: p3b.LAYERS], 1)[:, :, -1].float().cpu()
                l_one = out.logits[:, -1].float().cpu()
                h_step, l_step = p3b._walk(m, p3b._spread(p3b._base(m, head), len(ids)), ids)
                d_logit = float((l_one - l_step).abs().max())
                d_state = float(((h_one - h_step).norm(dim=-1) / h_one.norm(dim=-1)).max())
                worst_logit, worst_state = max(worst_logit, d_logit), max(worst_state, d_state)
                rec["texts"].append(
                    {"task": name, "template": t, "case": label, "tokens": whole.shape[1],
                     "logits": d_logit, "states": d_state}
                )  # fmt: skip
                p1._say(name, t, label, "logits", d_logit, "states", d_state)
    rec["largest_logit_difference"] = worst_logit
    rec["largest_relative_state_difference"] = worst_state
    rec["agree"] = worst_logit < 1e-3 and worst_state < 1e-3
    rec["minutes"] = round((time.time() - t0) / 60, 1)
    p1._write(OUT / "part3c_check.json", rec)
    return 0


def _agrees() -> None:
    got = json.loads((OUT / "part3c_check.json").read_text(encoding="utf-8"))
    if not got["agree"]:
        raise SystemExit("the stepped path does not agree with one pass, see the precisions")


@torch.no_grad()
def gate1() -> int:
    """Gate 1 at a gap of 0 on the read half, both tasks, each distinct text stepped once from its
    template's examples. The rule task decides (D-481, D-485)."""
    _agrees()
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, _ = p3b.screen(write=False)
    m = p3._model()
    rec: dict[str, Any] = {"decision": "D-485", "gap": 0, "bar": "lower end at or above 0.90"}
    rec["tasks"] = {}
    for name in p3.TASKS:
        rows = p3.read_half(tok, name, corpus)
        pairs = ta.task_pairs(name)
        texts = _texts(tok, name, rows)
        keys = list(texts)
        diff: dict[tuple[Any, ...], float] = {}
        for t in p1.split(name)[0]:
            base = p3b._base(m, prefix(tok, name, t, examples, corpus))
            mine = [k for k in keys if k[0] == t]
            for j in range(0, len(mine), p3b.STEP_BATCH):
                part = mine[j : j + p3b.STEP_BATCH]
                ids = np.array([texts[k] for k in part])
                _, scores = p3b._walk(m, p3b._spread(base, len(part)), ids)
                for i, k in enumerate(part):
                    pair = next(pairs[r["pair"]] for r in rows if k[1] == tuple(r["order"])
                                and r["chosen"] == k[2])  # fmt: skip
                    a, b = p3.first_token(tok, pair[0]), p3.first_token(tok, pair[1])
                    diff[k] = float(scores[i, a] - scores[i, b])
        got = np.array([diff[(r["template"], tuple(r["order"]), r["chosen"])] for r in rows])
        y = np.array([1.0 if r["correct"] == pairs[r["pair"]][0] else -1.0 for r in rows])
        right = ((got > 0) == (y > 0)).astype(float)
        per = wa.by_pair(right, np.array([r["pair"] for r in rows]))
        acc = wa.stat(per)
        rec["tasks"][name] = {
            "accuracy": acc,
            "passes": acc["interval"][0] >= 0.90,
            "distinct_texts": len(keys),
            "episodes": len(rows),
            "accuracy_by_pair": [float(v) for v in per],
        }
        p1._say(name, "accuracy", round(acc["value"], 3), acc["interval"], "texts", len(keys))
    passes = rec["tasks"]["rule"]["passes"]
    rec["outcome"] = (
        "the rule task passes and Part 3c goes on to gate 2"
        if passes
        else "the rule task fails, Part 3c stops and Part 3b's record stands"
    )
    rec["minutes"] = round((time.time() - t0) / 60, 1)
    p1._write(OUT / "part3c_gate1.json", rec)
    p1._say(rec["outcome"], rec["minutes"])
    return 0


@torch.no_grad()
def gate2() -> int:
    """Gate 2 as in Part 3b, with Part 3c's examples in front."""
    _agrees()
    first = json.loads((OUT / "part3c_gate1.json").read_text(encoding="utf-8"))
    if not first["tasks"]["rule"]["passes"]:
        raise SystemExit("gate 1 failed in the rule task, so gate 2 is not run")
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, _ = p3b.screen(write=False)
    rows = p3.read_half(tok, "rule", corpus)
    m = p3._model()
    states = np.zeros((len(rows), p3b.LAYERS, m.config.hidden_size), dtype=np.float32)
    for t in p1.split("rule")[0]:
        base = p3b._base(m, prefix(tok, "rule", t, examples, corpus))
        mine = [i for i, r in enumerate(rows) if r["template"] == t]
        for k in range(0, len(mine), p3b.STEP_BATCH):
            part = mine[k : k + p3b.STEP_BATCH]
            ids = np.array([p3b._suffix(tok, rows[i], p3b.GAP) for i in part])
            hidden, _ = p3b._walk(m, p3b._spread(base, len(part)), ids)
            states[part] = hidden.numpy()
    np.save(p3.DATA / "part3c_gate2_states.npy", states)
    lab = p3b.labels(rows)
    reading = p3b.crossfit(states, lab["y"], lab["pair"], lab["twin"])
    got = wa.read_layers(reading, lab["y"], lab["pair"], lab["cell"], lab["twin"], _rng(5))
    passing = [i + 1 for i, ok in enumerate(got["passes"]) if ok]
    rec: dict[str, Any] = {
        "decision": "D-485",
        "gap": p3b.GAP,
        "episodes": len(rows),
        "passes": bool(passing),
        "layers_passing": passing,
        "last_layer": {k: got[k][-1] for k in ("share", "separation", "bound", "passes")},
        "line": got["line"],
        "by_layer": {k: got[k] for k in ("share", "separation", "bound", "passes")},
        "found": got["found"],
        "separations": got["separations"],
        "minutes": round((time.time() - t0) / 60, 1),
    }
    p1._write(OUT / "part3c_gate2.json", rec)
    p1._say("gate 2", "passes" if passing else "fails", passing, rec["minutes"])
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    steps = {"check": check, "gate1": gate1, "gate2": gate2}
    if len(a) == 1 and a[0] in steps:
        raise SystemExit(steps[a[0]]())
    raise SystemExit(str(__doc__))
