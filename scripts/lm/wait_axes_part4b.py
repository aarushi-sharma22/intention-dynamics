"""Part 4b of the wait-axes spec, Huginn with eight worked examples in front (D-493, with the form,
the pilot and the gates in `docs/lm/2026-12-20_part4b_spec.md`).

    uv run python scripts/lm/wait_axes_part4b.py declare   # the form's texts, before any pass
    uv run python scripts/lm/wait_axes_part4b.py check     # the shared start against whole texts
    uv run python scripts/lm/wait_axes_part4b.py pilot     # the 8 outside pairs, cue in view
    uv run python scripts/lm/wait_axes_part4b.py gate2     # the read half, cue in view
    uv run python scripts/lm/wait_axes_part4b.py gate3     # the read half, cut, to 64 iterations

Only the read half is loaded, and nothing here opens the held-out half. `gate3` prints and reports
the wait of 4 alone. The longer waits and the states go to the data folder unread.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import torch

from intention.lm import fillers, task
from intention.lm import huginn as hg
from intention.lm import wait_axes as wa

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part1 as p1
import wait_axes_part3 as p3
import wait_axes_part3b as p3b
import wait_axes_part4 as p4

OUT = p4.OUT
DATA = p4.DATA.parent / "part4b"
DECLARED = p4.ROOT / "prereg" / "lm_wait_axes_part4b.json"
SPEC = "docs/lm/2026-12-20_part4b_spec.md"
BATCH = 16
#: The starting state of a template's examples comes from this number plus the template's.
START_SEED = 2_000_000
PILOT_SEED = 3_000_000
OPEN, CUT = (p4.GATE2_STEPS,), (20, 24, 32, 48, 64)
KEEP = (16, 17, 20, 24, 32, 48, 64)
AGREE = 0.25
dev = torch.device("mps")
Pair = tuple[str, str]


def _examples() -> tuple[list[Pair], list[Pair]]:
    rec = json.loads((OUT / "part3b_examples.json").read_text(encoding="utf-8"))
    ex, pi = ([(a, b) for a, b in rec[k]] for k in ("examples", "pilot"))
    if {w for p in (*ex, *pi) for w in p} & ta._held_out_words():
        raise SystemExit("an example or pilot pair holds a held-out word")
    return ex, pi


def scored(tok: Any, pairs: list[Pair]) -> tuple[dict[str, list[int]], dict[str, list[str]]]:
    """Each word's scored tokens: the spellings that are one token for both words of its pair
    after "Reply:" (D-493 item 2)."""
    base = p4._tokens(tok, p3.GO)

    def one(form: str) -> int | None:
        got = p4._tokens(tok, p3.GO + form)
        return got[-1] if got[: len(base)] == base and len(got) == len(base) + 1 else None

    words: dict[str, list[int]] = {}
    kept: dict[str, list[str]] = {}
    for a, b in pairs:
        got = [(n, one(f(a)), one(f(b))) for n, f in p4.FORMS]
        use = [(n, x, y) for n, x, y in got if x is not None and y is not None and x != y]
        if not use:
            raise SystemExit(f"no spelling of {a} and {b} is one token for both")
        kept[f"{a} {b}"] = [n for n, _, _ in use]
        words[a], words[b] = [x for _, x, _ in use], [y for _, _, y in use]
    return words, kept


def starts(tok: Any, corpus: fillers.Corpus) -> dict[int, list[int]]:
    """For each read-half template, the begin token and Part 3b's eight worked examples."""
    ex, _ = _examples()
    return {
        t: [int(tok.bos_token_id), *p3b.prefix(tok, p4.TASK, t, ex, corpus)]
        for t in p1.split(p4.TASK)[0]
    }


def _own(tok: Any, t: int, pair: Pair, chosen: str, passage: list[int]) -> dict[str, Any]:
    """An episode's own tokens: the instruction ending on the cue, the passage on a line of its
    own, the line GO and "Reply:", with the cue word's span."""
    template = ta.templates(p4.TASK)[t]
    text = p3._instruction(p4.TASK, t, pair, chosen)
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    a = len(template.split("{chosen}", 1)[0].format(first=pair[0], second=pair[1]))
    hit = [i for i, (s, e) in enumerate(enc["offset_mapping"]) if s < a + len(chosen) and e > a]
    ins = list(enc["input_ids"])
    if hit[-1] != len(ins) - 1:
        raise SystemExit("the cue word is not the last token of the instruction")
    ids = ins + p4._tokens(tok, "\n") + passage + p4._tokens(tok, p3.GO)
    return {"template": t, "ids": ids, "word": [hit[0], len(ins)], "chosen": chosen,
            "correct": pair[1] if chosen == pair[0] else pair[0]}  # fmt: skip


def read_rows(tok: Any, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """Part 4's declared read half, each episode's template, cue and passage put in this form."""
    frm, _ = p4.frame(tok)
    rows = p4.build(tok, frm, 0, corpus)
    want = json.loads(p4.DECLARED.read_text(encoding="utf-8"))["read"]["fingerprint"]
    if p4.fingerprint(rows) != want:
        raise SystemExit("the read half is not the declared one")
    sep = len(p4._tokens(tok, task.SEP))
    end = sep + len(p4._tokens(tok, task.GO)) + len(frm.post)
    out = []
    for r in rows:
        passage = r["ids"][-end - p4.GAP : -end]
        if len(r["ids"]) != r["word"][1] + sep + p4.GAP + end:
            raise SystemExit("an episode does not split into its parts")
        own = _own(tok, r["template"], ta.task_pairs(p4.TASK)[r["pair"]], r["chosen"], passage)
        out.append(own | {"pair": r["pair"], "twin": r["twin"], "seed": r["seed"]})
    return out


def pilot_rows(tok: Any, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """The 8 outside pairs with each read-half template and each word as the cue, 48 texts. The two
    cues of a pair and template share a passage."""
    rng = np.random.default_rng([p4.SEED, 3])
    out: list[dict[str, Any]] = []
    for p_i, pair in enumerate(_examples()[1]):
        for t in p1.split(p4.TASK)[0]:
            fill = fillers.filler("transcript", tok, p4.GAP, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                own = _own(tok, t, pair, chosen, fill)
                out.append(own | {"pair": p_i, "twin": 0, "seed": PILOT_SEED + len(out)})
    return out


def declare() -> dict[str, Any]:
    tok, corpus = p4.load_tokenizer(), fillers.load_corpus()
    heads, read, pil = starts(tok, corpus), read_rows(tok, corpus), pilot_rows(tok, corpus)
    ex, pi = _examples()
    whole = [len(heads[r["template"]]) + len(r["ids"]) for r in read]
    rec: dict[str, Any] = {
        "decision": "D-493, D-494",
        "spec": SPEC,
        "model": p4.REPO,
        "revision": p4.REVISION,
        "examples": [list(p) for p in ex],
        "pilot_pairs": [list(p) for p in pi],
        "scored_spellings": scored(tok, ta.task_pairs(p4.TASK))[1],
        "scored_spellings_pilot": scored(tok, pi)[1],
        "starts": {str(t): {"tokens": len(h), "fingerprint": _hash(h)} for t, h in heads.items()},
        "read": {
            "episodes": len(read),
            "tokens": [min(whole), max(whole)],
            "fingerprint": _hash(read),
        },
        "pilot": {"texts": len(pil), "fingerprint": _hash(pil)},
        "held_out": "the held-out half of Part 4, not opened and not put in this form",
    }
    if DECLARED.exists():
        if json.loads(DECLARED.read_text(encoding="utf-8")) != rec:
            raise SystemExit("the texts are not the declared ones")
        return {"matches_the_declared_texts": True}
    DECLARED.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return rec


def _hash(what: Any) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(what, sort_keys=True).encode()).hexdigest()


# --- the passes ----------------------------------------------------------------------------------


def _ready() -> tuple[Any, Any, dict[int, list[int]], fillers.Corpus]:
    declare()
    tok, corpus = p4.load_tokenizer(), fillers.load_corpus()
    _, model, _ = p4.load()
    hg.dense_attention(model)
    return tok, model, starts(tok, corpus), corpus


def record(model: Any, head: list[int], t: int, reads: tuple[int, ...]) -> hg.Shared:
    """A template's examples run once, alone, from their own starting state."""
    shared = hg.Shared(len(head))
    hg.run(model, torch.tensor([head], device=dev), torch.tensor([len(head) - 1], device=dev),
           hg.start(model, [len(head)], [START_SEED + t], len(head)), reads, prelude=None,
           block=lambda _k: None, coda=lambda _n: None, shared=shared)  # fmt: skip
    shared.recording = False
    return shared


def one_pass(model: Any, part: list[dict[str, Any]], head: list[int], shared: hg.Shared | None,
             *, arm: str) -> dict[str, dict[int, torch.Tensor]]:  # fmt: skip
    """Episodes of one template, on its shared start or, without one, as whole texts from the same
    starting states. "open" keeps the cue in view in the block, "cut" cuts the slot from it."""
    at, n = len(head), [len(r["ids"]) for r in part]
    width = max(n)
    pad = int(model.config.pad_token_id)
    ids = torch.tensor([r["ids"] + [pad] * (width - len(r["ids"])) for r in part], device=dev)
    slot = torch.tensor([at + k - 1 for k in n], device=dev)
    span = torch.tensor([[at + r["word"][0], at + r["word"][1]] for r in part], device=dev)
    state = hg.start(model, n, [r["seed"] for r in part], width)
    m = hg.masks(slot, span, at + width)
    q, k = torch.arange(at + width, device=dev)[:, None], torch.arange(at + width, device=dev)
    m["open"] = (k <= q)[None, None].expand(len(part), 1, -1, -1)
    if shared is None:
        ids = torch.cat([torch.tensor([head] * len(part), device=dev), ids], dim=1)
        front = hg.start(model, [at], [START_SEED + part[0]["template"]], at)
        state = torch.cat([front.expand(len(part), -1, -1), state], dim=1)
    else:
        slot = slot - at
        m = {name: v[:, :, at:] for name, v in m.items()}
    late = m["cut"] if arm == "cut" else m["open"]
    return hg.run(model, ids, slot, state, CUT if arm == "cut" else OPEN, prelude=m["prelude"],
                  block=lambda s: late if s >= hg.OPEN_STEPS else m["open"],
                  coda=lambda d: late if d > hg.OPEN_STEPS else m["open"],
                  keep=KEEP if arm == "cut" else (), shared=shared)  # fmt: skip


def walk(
    model: Any,
    rows: list[dict[str, Any]],
    heads: dict[int, list[int]],
    arm: str,
    *,
    done: np.ndarray,
) -> Iterator[tuple[list[int], dict[str, dict[int, torch.Tensor]]]]:
    """Every batch not yet done, template by template, each on its template's shared start."""
    for t, head in heads.items():
        left = [i for i, r in enumerate(rows) if r["template"] == t and not done[i]]
        if not left:
            continue
        shared = record(model, head, t, CUT if arm == "cut" else OPEN)
        for k in range(0, len(left), BATCH):
            part = left[k : k + BATCH]
            yield part, one_pass(model, [rows[i] for i in part], head, shared, arm=arm)
        del shared
        torch.mps.empty_cache()


def check() -> dict[str, Any]:
    """The shared start against whole texts from the same starting states, on the first pair of the
    pilot with each template, in both arms. Differences between scores only: no answer is read."""
    tok, model, heads, corpus = _ready()
    t0, rows = time.time(), pilot_rows(tok, corpus)
    out: dict[str, dict[str, Any]] = {}
    largest = 0.0
    for arm in ("open", "cut"):
        worst: dict[str, float] = {}
        for t, head in heads.items():
            part = [r for r in rows if r["template"] == t][:2]
            whole = one_pass(model, part, head, None, arm=arm)
            shared = record(model, head, t, CUT if arm == "cut" else OPEN)
            quick = one_pass(model, part, head, shared, arm=arm)
            for n, w in whole["scores"].items():
                d = float((w - quick["scores"][n]).abs().max())
                worst[str(n)] = max(worst.get(str(n), 0.0), d)
                largest = max(largest, d)
            spread = float(next(iter(whole["scores"].values())).std())
            del shared
            torch.mps.empty_cache()
        out[arm] = {"largest_score_difference_by_iterations": worst, "score_spread": spread}
    return {"decision": "D-493 item 3", "texts": 2 * len(heads), "bar": AGREE, "arms": out,
            "largest": largest, "passes": largest <= AGREE,
            "gpu_gb_peak": round(torch.mps.driver_allocated_memory() / 1e9, 2),
            "wall_s": round(time.time() - t0, 1)}  # fmt: skip


def _need(name: str) -> None:
    if not json.loads((OUT / f"part4b_{name}.json").read_text(encoding="utf-8"))["passes"]:
        raise SystemExit(f"{name} did not pass")


def _right(diff: np.ndarray, rows: list[dict[str, Any]], pairs: list[Pair]) -> np.ndarray:
    first = np.array([r["correct"] == pairs[r["pair"]][0] for r in rows])
    return np.asarray(((diff > 0) == first).astype(float))


def _diff(scores: torch.Tensor, r: dict[str, Any], pairs: list[Pair],
          words: dict[str, list[int]]) -> float:  # fmt: skip
    a, b = pairs[r["pair"]]
    return float(wa.difference(scores[None], words[a], words[b])[0])


def pilot() -> dict[str, Any]:
    _need("check")
    tok, model, heads, corpus = _ready()
    rows, pairs = pilot_rows(tok, corpus), _examples()[1]
    words, _ = scored(tok, pairs)
    held = {w.lower() for w in ta._held_out_words()}
    t0, diff = time.time(), np.full(len(rows), np.nan)
    top: list[dict[str, str]] = [{} for _ in rows]
    for part, got in walk(model, rows, heads, "open", done=np.zeros(len(rows), bool)):
        for j, i in enumerate(part):
            x, r = got["scores"][OPEN[0]][j], rows[i]
            diff[i] = _diff(x, r, pairs, words)
            best = int(x.argmax())
            word = tok.decode([best])
            other = "cue" if best in words[r["chosen"]] else "neither"
            kind = "answer" if best in words[r["correct"]] else other
            shown = "withheld" if word.strip().lower() in held else word
            top[i] = {"cue": r["chosen"], "template": str(r["template"]), "top": shown,
                      "kind": kind}  # fmt: skip
    pair = np.array([r["pair"] for r in rows])
    per = wa.by_pair(_right(diff, rows, pairs), pair)
    acc = wa.stat(per)
    return {
        "decision": "D-493 item 3, D-494 item 1",
        "iterations": OPEN[0],
        "texts": len(rows),
        "accuracy": acc,
        "bar": "lower end at or above 0.90, over the 8 pairs",
        "passes": acc["interval"][0] >= p4.GATE2_BAR,
        "accuracy_by_pair": {f"{a} {b}": float(per[i]) for i, (a, b) in enumerate(pairs)},
        "top_word_kinds": {
            k: sum(v["kind"] == k for v in top) for k in ("answer", "cue", "neither")
        },
        "top_words": {
            f"{a} {b}": [v for v, p in zip(top, pair, strict=True) if p == i]
            for i, (a, b) in enumerate(pairs)
        },
        "wall_s": round(time.time() - t0, 1),
    }


def _half(arm: str, name: str) -> tuple[np.ndarray, list[dict[str, Any]], float]:
    """The read half in an arm. Scores are kept as they come, so a stopped run goes on."""
    tok, model, heads, corpus = _ready()
    rows, pairs = read_rows(tok, corpus), ta.task_pairs(p4.TASK)
    words, _ = scored(tok, pairs)
    reads = CUT if arm == "cut" else OPEN
    DATA.mkdir(parents=True, exist_ok=True)
    partial, kept = DATA / f"{name}_partial.npz", DATA / f"{name}_states.npy"
    diff = (
        np.load(partial)["diff"] if partial.exists() else np.full((len(rows), len(reads)), np.nan)
    )
    states = None
    if arm == "cut":
        shape = (len(rows), len(KEEP), int(model.config.n_embd))
        mode: Any = "r+" if kept.exists() and partial.exists() else "w+"
        states = np.lib.format.open_memmap(kept, mode=mode, dtype=np.float16, shape=shape)
    t0 = time.time()
    for seen, (part, got) in enumerate(
        walk(model, rows, heads, arm, done=~np.isnan(diff).any(1)), 1
    ):
        for j, i in enumerate(part):
            diff[i] = [_diff(got["scores"][n][j], rows[i], pairs, words) for n in reads]
            if states is not None:
                states[i] = torch.stack([got["states"][n][j] for n in KEEP]).numpy()
        if seen % 10 == 0:
            if states is not None:
                states.flush()
            np.savez(partial, diff=diff)
            print(
                time.strftime("%H:%M:%S"),
                int((~np.isnan(diff).any(1)).sum()),
                "episodes",
                flush=True,
            )
    if states is not None:
        states.flush()
    np.savez(partial, diff=diff)
    np.savez(DATA / f"{name}.npz", diff=diff, reads=np.array(reads),
             pair=np.array([r["pair"] for r in rows]), twin=np.array([r["twin"] for r in rows]),
             template=np.array([r["template"] for r in rows]))  # fmt: skip
    return diff, rows, round(time.time() - t0, 1)


def gate2() -> dict[str, Any]:
    _need("pilot")
    diff, rows, wall = _half("open", "gate2")
    right = _right(diff[:, 0], rows, ta.task_pairs(p4.TASK))
    per = wa.by_pair(right, np.array([r["pair"] for r in rows]))
    acc = wa.stat(per)
    temps = np.array([r["template"] for r in rows])
    return {"decision": "D-493 item 3, D-494 item 1", "iterations": OPEN[0], "episodes": len(rows),
            "accuracy": acc, "bar": "lower end at or above 0.90",
            "passes": acc["interval"][0] >= p4.GATE2_BAR,
            "accuracy_by_pair": [float(v) for v in per],
            "accuracy_by_template": {str(t): float(right[temps == t].mean())
                                     for t in np.unique(temps)},
            "wall_s": wall}  # fmt: skip


def gate3() -> dict[str, Any]:
    _need("gate2")
    diff, rows, wall = _half("cut", "gate3")
    right = _right(diff[:, 0], rows, ta.task_pairs(p4.TASK))
    margin = wa.stat(wa.by_pair(right, np.array([r["pair"] for r in rows])) - 0.5)
    return {"decision": "D-490 item 4, D-494 item 2", "wait": 4, "iterations": CUT[0],
            "episodes": len(rows), "margin": margin, "bar": "lower end at or above 0.10",
            "passes": margin["interval"][0] >= ta.SELECT_AT,
            "waits_written_and_not_read": [n - hg.OPEN_STEPS for n in CUT[1:]],
            "wall_s": wall}  # fmt: skip


def main() -> None:
    step = sys.argv[1]
    steps = {"declare": declare, "check": check, "pilot": pilot, "gate2": gate2, "gate3": gate3}
    if step not in steps:
        raise SystemExit(f"unknown step {step}")
    out = steps[step]()
    if step != "declare":
        (OUT / f"part4b_{step}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
