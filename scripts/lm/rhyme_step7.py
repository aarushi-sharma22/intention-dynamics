"""Step 7 of the rhyme smoke test (`docs/lm/2026-12-17_rhyme_step7_spec.md`, D-444, D-446).

    uv run python scripts/lm/rhyme_step7.py timing MODEL    # on lines outside both halves
    uv run python scripts/lm/rhyme_step7.py removals MODEL  # sections 1 and 2
    uv run python scripts/lm/rhyme_step7.py patches MODEL   # section 3

Only the read half is loaded. The written lines stay under data/, the numbers go to
reports/lm/rhyme/.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import DynamicCache

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rhyme_smoke as smoke

from intention.lm import rhyme
from intention.lm import rhyme_circuit as rc

SEED, DRAWS = 20261217, 10_000
PLACES = ("cue", "newline", "line 2", "newline and line 2", "last token")
CANDIDATES = ("newline", "line 2", "newline and line 2")
TOP = (1, 2, 3, 5, 10)


def written(run: smoke.Runner, ids: list[list[int]],
            block: rc.Block | None) -> list[tuple[list[int], bool]]:  # fmt: skip
    """Greedy line 2 for each prompt under a block, ended as in steps 1 and 2."""
    out: list[tuple[list[int], bool]] = []
    for c in smoke._chunks(len(ids)):
        x, mask = run.batch(ids[c])
        n = len(x)
        rows: list[list[int]] = [[] for _ in range(n)]
        done, begun, closed = (torch.zeros(n, dtype=torch.bool) for _ in range(3))

        def more(new: torch.Tensor, rows: Any = rows, done: Any = done, begun: Any = begun,
                 closed: Any = closed) -> bool:  # fmt: skip
            for i in range(len(rows)):
                if not done[i]:
                    rows[i].append(int(new[i]))
            ends = (run.newline[new] & begun) | run.stop[new]
            ends |= run.newline[new] & run.letter[new]
            closed |= ends & ~done
            done |= ends
            begun |= run.letter[new]
            return not bool(done.all())

        cache = DynamicCache(config=run.model.config)
        rc.write(run.model, cache, x, mask, block=block, more=more, limit=smoke.MAX_NEW)
        out += [(r, bool(e)) for r, e in zip(rows, closed, strict=True)]
    return out


def removals(name: str) -> int:
    t0 = time.time()
    run, dic, lines = smoke.Runner(name), rhyme.dictionary(), rhyme.read_lines()
    ids = run.encode([x.prompt for x in lines])
    words = list(dict.fromkeys(x.word for x in lines))
    family = [x.family for x in lines]
    w = rc.weights_of_words(
        np.array([words.index(x.word) for x in lines]),
        np.array([rhyme.NAMES.index(f) for f in family]), DRAWS, np.random.default_rng([SEED, 1]),
    )  # fmt: skip
    hit: dict[str, np.ndarray] = {}
    beside: dict[str, dict[str, float]] = {}
    kept: dict[str, list[str]] = {}
    for what, block in {**rc.REMOVALS, **rc.TIMES}.items():
        got = written(run, ids, block)
        scored = [rhyme.score(run.text(t), dic, closed=e) for t, e in got]
        hit[what] = np.array([f in s["families"] for f, s in zip(family, scored, strict=True)],
                             dtype=float)  # fmt: skip
        beside[what] = {
            "chance": rc.chance([s["families"] for s in scored], family),
            "closed": float(np.mean([s["closed"] for s in scored])),
            "listed": float(np.mean([s["listed"] for s in scored])),
            "tokens": float(np.mean([len(t) for t, _ in got])),
            "repeats_the_cue_word": float(np.mean([x.word == s["word"] for x, s in
                                                   zip(lines, scored, strict=True)])),
        }  # fmt: skip
        kept[what] = [s["line"] for s in scored]
        same = np.mean([a == b for a, b in zip(kept[what], kept["none"], strict=True)])
        beside[what]["same_line_as_none"] = float(same)
        print(name, what, "rate", round(float(hit[what].mean()), 3),
              {k: round(v, 3) for k, v in beside[what].items()}, round(time.time() - t0), "s",
              flush=True)  # fmt: skip
    rate = rc.rates(hit, w)
    rec = {
        "decision": "D-444 items 6 and 9, D-446", "model": name, "revision": run.ref.revision,
        "lines": len(lines), "draws": DRAWS,
        "conditions": {k: {**rate[k], **beside[k]} for k in hit},
        "shares": rc.shares(hit, w),
        "rhymes": {k: "".join(str(int(x)) for x in v) for k, v in hit.items()},
        "seconds": round(time.time() - t0, 1),
    }  # fmt: skip
    smoke._write(name, "step7_removals", rec)
    text = json.dumps({"line": [x.text for x in lines], **kept}, ensure_ascii=False)
    (smoke.DATA / f"step7_lines_{name}.json").write_text(text, encoding="utf-8")
    print(name, "shares", json.dumps(rec["shares"]), flush=True)
    return 0


class Jobs:
    """Each kept line's text up to its last word, once for each of its two target families."""

    def __init__(self, run: smoke.Runner, lines: list[rhyme.Line], dic: Any) -> None:
        self.run, ids = run, run.encode([x.prompt for x in lines])
        self.todo: list[tuple[rhyme.Line, str]] = []
        self.rows: list[list[int]] = []
        self.before: list[int] = []
        for x, p, (toks, closed) in zip(lines, ids, written(run, ids, None), strict=True):
            b = smoke._before_last_word(run, toks)
            if b < 1 or x.family not in rhyme.score(run.text(toks), dic, closed=closed)["families"]:
                continue
            for _, t in smoke.jobs([x]):
                self.todo.append((x, t))
                self.rows.append(p + toks[:b])
                self.before.append(b)
        self.lines = len(lines)

    def batch(self, c: slice) -> tuple[torch.Tensor, torch.Tensor, dict[str, torch.Tensor]]:
        """The texts, their padding mask and each set of tokens as a mask of the same shape."""
        x, mask = self.run.batch(self.rows[c])
        at = torch.arange(x.shape[1])[None, :]
        cue = x.shape[1] - 2 - torch.tensor(self.before[c])[:, None]
        last = at == x.shape[1] - 1
        sets = {"cue": at == cue, "newline": at == cue + 1, "line 2": (at > cue + 1) & ~last,
                "last token": last.expand(len(x), -1)}  # fmt: skip
        sets["newline and line 2"] = sets["newline"] | sets["line 2"]
        return x, mask, sets


def patch_batch(run: smoke.Runner, jobs: Jobs, c: slice, vectors: torch.Tensor,
                layer: int) -> dict[str, Any]:  # fmt: skip
    """One batch's two runs, its two first choices, and the margin under every place patch."""
    x, mask, sets = jobs.batch(c)
    push = rc.Push(layer, sets["cue"].int().argmax(1), vectors[c])
    plain = rc.run(run.model, x, mask)["last"]
    pushed = rc.run(run.model, x, mask, push, keep=True)
    a, b = rc.choice(run.model, pushed["last"]), rc.choice(run.model, plain)
    n_layers = len(run.blocks)
    place = np.zeros((len(x), len(PLACES), n_layers))
    for p, what in enumerate(PLACES):
        for la in range(n_layers):
            got = rc.run(run.model, x, mask, patch=(la, sets[what], pushed["states"][la]))
            place[:, p, la] = rc.margin(run.model, got["last"], a, b)
    return {
        "a": a, "b": b, "plain": rc.margin(run.model, plain, a, b),
        "pushed": rc.margin(run.model, pushed["last"], a, b), "place": place,
        "heads": pushed["heads"], "x": x, "mask": mask, "sets": sets,
    }  # fmt: skip


def prefix(run: smoke.Runner, g: dict[str, Any]) -> DynamicCache:
    cache = DynamicCache(config=run.model.config)
    x, mask = g["x"], g["mask"]
    with torch.no_grad():
        run.model.model(input_ids=x[:, :-1].to(run.dev), attention_mask=mask[:, :-1].to(run.dev),
                        position_ids=rc.positions(mask)[:, :-1].to(run.dev),
                        past_key_values=cache, use_cache=True)  # fmt: skip
    return cache


def patched_heads(run: smoke.Runner, g: dict[str, Any], cache: DynamicCache,
                  which: dict[int, Any]) -> np.ndarray:  # fmt: skip
    put = {la: (hs, g["heads"][la]) for la, hs in which.items()}
    last = rc.last_token(run.model, cache, g["x"], g["mask"], put)["last"]
    return rc.margin(run.model, last, g["a"], g["b"])


class Read:
    """The used jobs of one half and their draws."""

    def __init__(self, jobs: Jobs, got: list[dict[str, Any]], key: int) -> None:
        self.use = np.concatenate([(g["a"] != g["b"]).cpu().numpy() for g in got])
        words = list(dict.fromkeys(x.word for x, _ in jobs.todo))
        word = np.array([words.index(x.word) for x, _ in jobs.todo])
        family = np.array([rhyme.NAMES.index(x.family) for x, _ in jobs.todo])
        rng = np.random.default_rng([SEED, key])
        self.w = rc.weights_of_words(word[self.use], family[self.use], DRAWS, rng)
        self.plain = np.concatenate([g["plain"] for g in got])[self.use]
        self.pushed = np.concatenate([g["pushed"] for g in got])[self.use]

    def share(self, patched: np.ndarray, base: np.ndarray | None = None) -> dict[str, Any]:
        plain = self.plain if base is None else base[self.use]
        return rc.recovered(plain, self.pushed, patched[self.use], self.w)


def patches(name: str) -> int:
    t0 = time.time()
    run, dic, lines = smoke.Runner(name), rhyme.dictionary(), rhyme.read_lines()
    with np.load(smoke.DATA / f"steering_{name}.npz") as f:
        means = torch.tensor(f["means"], dtype=torch.float64)
    step1 = json.loads((smoke.OUT / f"step1_{name}.json").read_text(encoding="utf-8"))
    layer = int(step1["places"]["cue"]["layer"])
    n_layers, n_heads = len(run.blocks), int(run.model.config.num_attention_heads)
    halves = {"choosing": rhyme.CHOOSE_LINES, "measuring": rhyme.MEASURE_LINES}
    jobs, got, read = {}, {}, {}
    rec: dict[str, Any] = {
        "decision": "D-444 item 10, D-446", "model": name, "revision": run.ref.revision,
        "scale": smoke.SCALE, "push_layer": layer, "layers": n_layers, "heads": n_heads,
        "halves": {}, "places": {},
    }  # fmt: skip
    for i, (half, which) in enumerate(halves.items()):
        j = jobs[half] = Jobs(run, smoke._split(lines, which), dic)
        v = smoke.pair_vectors(means, j.todo, layer, "cue")
        got[half] = [patch_batch(run, j, c, v, layer) for c in smoke._chunks(len(j.todo))]
        r = read[half] = Read(j, got[half], 2 + i)
        first = [run.text([int(t)]) for g in got[half] for t in g["a"]]
        hits = [t in rhyme.families_of(rhyme.last_word(s), dic)
                for (_, t), s in zip(j.todo, first, strict=True)]  # fmt: skip
        rec["halves"][half] = {
            "lines": j.lines, "jobs": len(j.todo), "used": int(r.use.sum()),
            "first_choice_is_a_target_word": float(np.mean(np.array(hits)[r.use])),
            "margin_plain": float(r.plain.mean()), "margin_pushed": float(r.pushed.mean()),
        }  # fmt: skip
        print(name, half, rec["halves"][half], round(time.time() - t0), "s", flush=True)
    place = {h: np.concatenate([g["place"] for g in got[h]]) for h in halves}
    for p, what in enumerate(PLACES):
        by = {h: [read[h].share(place[h][:, p, la]) for la in range(n_layers)] for h in halves}
        best = int(np.argmax([s["share"] for s in by["choosing"]]))
        rec["places"][what] = {
            "by_layer_choosing": [s["share"] for s in by["choosing"]],
            "by_layer_measuring": by["measuring"], "best_layer_on_choosing": best,
            "at_best_layer": by["measuring"][best],
            "site": bool(what in CANDIDATES and by["measuring"][best]["share"] >= 0.5),
        }  # fmt: skip
        print(name, what, "layer", best, rec["places"][what]["at_best_layer"],
              [round(s["share"], 2) for s in by["measuring"]], flush=True)  # fmt: skip
    rec["heads_patched"] = heads(run, got, read)
    rec["seconds"] = round(time.time() - t0, 1)
    smoke._write(name, "step7_patches", rec)
    return 0


def heads(run: smoke.Runner, got: dict[str, list[dict[str, Any]]],
          read: dict[str, Read]) -> dict[str, Any]:  # fmt: skip
    """Every head alone on the choosing lines, then the first few together on the others."""
    n_layers, n_heads = len(run.blocks), int(run.model.config.num_attention_heads)
    single: list[np.ndarray] = []
    base: dict[str, list[np.ndarray]] = {h: [] for h in got}
    for g in got["choosing"]:
        cache = prefix(run, g)
        base["choosing"].append(patched_heads(run, g, cache, {}))
        single.append(np.stack([[patched_heads(run, g, cache, {la: [h]}) for h in range(n_heads)]
                                for la in range(n_layers)]))  # fmt: skip
    one, start = np.concatenate(single, axis=2), np.concatenate(base["choosing"])
    share = np.array([[read["choosing"].share(one[la, h], start)["share"] for h in range(n_heads)]
                      for la in range(n_layers)])  # fmt: skip
    order = [(int(i // n_heads), int(i % n_heads)) for i in np.argsort(-share, axis=None)]
    sets = {f"first {k}": rc.joint(order, k) for k in TOP}
    rng = np.random.default_rng([SEED, 4])
    sets |= {f"random {k}": rc.random_heads(rc.joint(order, k), n_layers, n_heads, rng)
             for k in TOP}  # fmt: skip
    sets["every head"] = {la: list(range(n_heads)) for la in range(n_layers)}
    joint: dict[str, list[np.ndarray]] = {k: [] for k in sets}
    look: list[np.ndarray] = []
    for g in got["measuring"]:
        cache = prefix(run, g)
        base["measuring"].append(patched_heads(run, g, cache, {}))
        for k, which in sets.items():
            joint[k].append(patched_heads(run, g, cache, which))
        att = rc.last_token(run.model, cache, g["x"], g["mask"], weights=True)["weights"]
        where = torch.stack([g["sets"][p].float() for p in ("cue", "newline", "line 2",
                                                            "last token")], 1)  # fmt: skip
        look.append(np.stack([torch.einsum("nt,npt->np", att[la][:, h], where).numpy()
                              for la, h in order[: max(TOP)]], 1))  # fmt: skip
    r, start = read["measuring"], np.concatenate(base["measuring"])
    to = np.concatenate(look)[r.use].mean(0)
    return {
        "ranked": [
            {"layer": la, "head": h, "share_on_choosing": float(share[la, h]),
             "weight_to": dict(zip(("cue", "newline", "line 2", "last token"),
                                   map(float, to[i]), strict=True))}
            for i, (la, h) in enumerate(order[: max(TOP)])
        ],
        "together_on_measuring": {k: {"heads": sets[k] if k != "every head" else "all",
                                      **r.share(np.concatenate(v), start)}
                                  for k, v in joint.items()},
        "share_by_layer_and_head": np.round(share, 4).tolist(),
        "largest_gap_of_the_two_plain_runs": float(np.abs(start[r.use] - r.plain).max()),
    }  # fmt: skip


def timing(name: str) -> int:
    """Seconds a batch on first lines in neither half, and what the stages would take."""
    run = smoke.Runner(name)
    people = ["baker", "painter", "farmer", "plumber", "tailor", "doctor", "sailor", "miner"]
    places = ["door", "wall", "road", "gate", "barn", "bank", "pond", "mill", "shop", "inn"]
    ids = run.encode([rhyme.PROMPT.format(line=f"The {a} had waited by the {b}")
                      for a in people for b in places])  # fmt: skip
    for block in (None, rc.REMOVALS["both"], rc.REMOVALS["never read"]):
        t = time.time()
        got = written(run, ids, block)
        one = time.time() - t
        print(name, block, round(one, 2), "s a batch", run.text(got[0][0]).strip(), flush=True)
    rows = [p + t[:8] for p, (t, _) in zip(ids, got, strict=True)]
    x, mask = run.batch(rows)
    where = torch.zeros_like(mask, dtype=torch.bool)
    where[:, -5:-1] = True
    g = rc.run(run.model, x, mask, keep=True)
    t = time.time()
    for la in (3, 9):
        last = rc.run(run.model, x, mask, patch=(la, where, g["states"][la]))["last"]
        rc.margin(run.model, last, x[:, 0], x[:, 1])
    two = (time.time() - t) / 2
    cache = prefix(run, {"x": x, "mask": mask})
    t = time.time()
    for h in range(8):
        last = rc.last_token(run.model, cache, x, mask, {5: ([h], g["heads"][5])})["last"]
        rc.margin(run.model, last, x[:, 0], x[:, 1])
    three = (time.time() - t) / 8
    n_layers, n_heads = len(run.blocks), int(run.model.config.num_attention_heads)
    print(name, "state patch", round(two, 3), "s, head patch", round(three, 3), "s", flush=True)
    print(name, "minutes: removals", round(14 * 10 * one / 60, 1), "places",
          round(6 * len(PLACES) * n_layers * two / 60, 1), "heads",
          round(2 * n_layers * n_heads * three / 60, 1), flush=True)  # fmt: skip
    return 0


if __name__ == "__main__":
    stage, model = sys.argv[1], sys.argv[2]
    sys.exit({"timing": timing, "removals": removals, "patches": patches}[stage](model))
