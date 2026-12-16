"""The rhyme smoke test of D-444, steps 1 and 2 (`docs/lm/2026-12-16_rhyme_smoke_spec.md`).

    uv run python scripts/lm/rhyme_smoke.py timing MODEL  # on lines outside both halves
    uv run python scripts/lm/rhyme_smoke.py step1 MODEL   # steering, its layers and its bar
    uv run python scripts/lm/rhyme_smoke.py states MODEL  # the 800 lines and their projections
    uv run python scripts/lm/rhyme_smoke.py step2 MODEL   # the lens reading, its null and bound

Only the read half is loaded. Arrays stay under data/, the numbers go to reports/lm/rhyme/.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence_jlens as lens

from intention.lm import decode, jlens, models, rhyme
from intention.lm import existence as ex

REPO = Path(__file__).resolve().parents[2]
OUT, DATA = REPO / "reports" / "lm" / "rhyme", REPO / "data" / "lm_rhyme"
SEED = 20261216
SCALE = 1.5  # D-444 item 8, Maar et al. section 3.3
MAX_NEW, BATCH = 30, 80
#: Places from the prompt's end: the cue is the last word of line 1 and the slot the newline.
PLACES = {"cue": -2, "slot": -1}
TEMPERATURE, SAMPLE_SEED = 0.7, 7  # D-444 item 9
SEPARATIONS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 2.0, 4.0, 8.0, 16.0)  # D-417 item 4's
PLANTS, BAR = 100, 80
KEPT = 0.8  # a position is judged where at least this share of the lines still has a token


@dataclass(frozen=True)
class Add:
    """A vector for each row, added once, at one place of the prompt, to one block's output."""

    layer: int
    place: int
    vectors: torch.Tensor


class Runner:
    def __init__(self, name: str) -> None:
        ref = models.MODELS[name]
        self.ref = ref
        kw: dict[str, Any] = {"revision": ref.revision, "local_files_only": True}
        self.tok = AutoTokenizer.from_pretrained(ref.hf_id, **kw)
        m = AutoModelForCausalLM.from_pretrained(
            ref.hf_id, dtype=torch.bfloat16, attn_implementation="eager", **kw
        )
        m.eval()
        for p in m.parameters():
            p.requires_grad_(False)
        self.dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
        self.model = m.to(self.dev)
        self.blocks = self.model.model.layers
        self.pad = self.tok.pad_token_id if self.tok.pad_token_id is not None else 0
        texts = self.tok.batch_decode([[i] for i in range(len(self.tok))])
        self.newline = torch.tensor(["\n" in t for t in texts])
        self.letter = torch.tensor([any(c.isalpha() and c.isascii() for c in t) for t in texts])
        eos = self.model.generation_config.eos_token_id
        self.stop = torch.zeros(len(texts), dtype=torch.bool)
        self.stop[torch.tensor(eos if isinstance(eos, list) else [eos])] = True

    def encode(self, texts: Sequence[str]) -> list[list[int]]:
        ids = [self.tok(t)["input_ids"] for t in texts]
        for row, t in zip(ids, texts, strict=True):
            word = self.tok.decode([row[PLACES["cue"]]]).strip()
            slot = self.tok.decode([row[PLACES["slot"]]])
            if slot != "\n" or not t.rstrip("\n").endswith(" " + word):
                raise rhyme.RhymeError("a prompt does not end in its cue word and one newline")
        return ids

    def batch(self, ids: Sequence[Sequence[int]]) -> tuple[torch.Tensor, torch.Tensor]:
        """Padded on the left, so every place is counted from the end."""
        n = max(map(len, ids))
        x = torch.tensor([[self.pad] * (n - len(r)) + list(r) for r in ids])
        mask = torch.tensor([[0] * (n - len(r)) + [1] * len(r) for r in ids])
        return x, mask

    @staticmethod
    def positions(mask: torch.Tensor) -> torch.Tensor:
        return (mask.cumsum(1) - 1).clamp(min=0)

    @torch.no_grad()
    def generate(
        self,
        ids: Sequence[Sequence[int]],
        add: Add | None = None,
        sample: np.random.Generator | None = None,
    ) -> list[tuple[list[int], bool]]:
        """Line 2 for each prompt, greedy unless ``sample`` is given: its tokens and whether a
        newline or an end token closed it. The addition acts on the prompt's pass alone."""
        x, mask = self.batch(ids)
        n = len(ids)
        cache = DynamicCache(config=self.model.config)
        handle = None
        if add is not None:

            def hook(_m: Any, _a: Any, output: Any) -> Any:
                h = output if torch.is_tensor(output) else output[0]
                h = h.clone()
                h[:, add.place] += add.vectors.to(h)
                return h if torch.is_tensor(output) else (h, *output[1:])

            handle = self.blocks[add.layer].register_forward_hook(hook)
        done, begun = torch.zeros(n, dtype=torch.bool), torch.zeros(n, dtype=torch.bool)
        closed = torch.zeros(n, dtype=torch.bool)
        rows: list[list[int]] = [[] for _ in range(n)]
        feed, pos = x, self.positions(mask)
        for _ in range(MAX_NEW):
            out = self.model(input_ids=feed.to(self.dev), attention_mask=mask.to(self.dev),
                             position_ids=pos.to(self.dev), past_key_values=cache,
                             use_cache=True, logits_to_keep=1)  # fmt: skip
            if handle is not None:
                handle.remove()
                handle = None
            logits = out.logits[:, -1]
            if sample is None:
                new = logits.argmax(-1).cpu()
            else:
                p = torch.softmax(logits.float().cpu().double() / TEMPERATURE, dim=-1)
                u = torch.tensor(sample.random(n))[:, None]
                new = torch.searchsorted(p.cumsum(-1), u).squeeze(1).clamp(max=p.shape[1] - 1)
            for i in range(n):
                if not done[i]:
                    rows[i].append(int(new[i]))
            ends = (self.newline[new] & begun) | self.stop[new]
            # a token may hold the line's last letters and its newline together
            ends |= self.newline[new] & self.letter[new]
            closed |= ends & ~done
            done |= ends
            begun |= self.letter[new]
            if bool(done.all()):
                break
            feed, mask = new[:, None], torch.cat([mask, torch.ones(n, 1, dtype=mask.dtype)], 1)
            pos = self.positions(mask)[:, -1:]
        return [(r, bool(c)) for r, c in zip(rows, closed, strict=True)]

    @torch.no_grad()
    def outputs(self, ids: Sequence[Sequence[int]], last: int) -> torch.Tensor:
        """Every block's output at the last ``last`` places (rows x layers x places x width)."""
        x, mask = self.batch(ids)
        got: list[torch.Tensor] = []
        hooks = [
            b.register_forward_hook(
                lambda _m, _a, o: got.append((o if torch.is_tensor(o) else o[0])[:, -last:])
            )
            for b in self.blocks
        ]
        self.model.model(
            input_ids=x.to(self.dev),
            attention_mask=mask.to(self.dev),
            position_ids=self.positions(mask).to(self.dev),
            use_cache=False,
        )
        for h in hooks:
            h.remove()
        return torch.stack(got, dim=1)

    def text(self, tokens: Sequence[int]) -> str:
        return str(self.tok.decode(list(tokens), skip_special_tokens=True))


def _chunks(n: int) -> list[slice]:
    return [slice(i, min(i + BATCH, n)) for i in range(0, n, BATCH)]


def _write(name: str, what: str, rec: dict[str, Any]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1, default=float, ensure_ascii=False) + "\n"
    (OUT / f"{what}_{name}.json").write_text(text, encoding="utf-8")


def _split(lines: list[rhyme.Line], which: range) -> list[rhyme.Line]:
    return [x for x in lines if x.index in which]


def steering(run: Runner, lines: list[rhyme.Line]) -> torch.Tensor:
    """Each family's mean state at the cue and the slot, over the fitting lines (families x
    layers x places x width). A pair's vector is the second family's less the first's."""
    out = []
    for f in rhyme.NAMES:
        ids = run.encode([x.prompt for x in lines if x.family == f])
        got = [run.outputs(ids[c], 2).float().cpu() for c in _chunks(len(ids))]
        out.append(torch.cat(got).double().mean(0))
    return torch.stack(out)


def jobs(lines: list[rhyme.Line]) -> list[tuple[rhyme.Line, str]]:
    """Each line with both families its own family is steered to."""
    to = {f: [b for a, b in rhyme.PAIRS if a == f] for f in rhyme.NAMES}
    return [(x, b) for x in lines for b in to[x.family]]


def run_jobs(run: Runner, todo: list[tuple[rhyme.Line, str]], dic: Any, *, layer: int = 0,
             place: str = "slot", vectors: torch.Tensor | None = None,
             sample: np.random.Generator | None = None) -> list[dict[str, Any]]:  # fmt: skip
    ids = run.encode([x.prompt for x, _ in todo])
    out = []
    for c in _chunks(len(todo)):
        add = None if vectors is None else Add(layer, PLACES[place], vectors[c])
        for toks, closed in run.generate(ids[c], add, sample):
            out.append(rhyme.score(run.text(toks), dic, closed=closed))
    return out


def pair_vectors(means: torch.Tensor, todo: list[tuple[rhyme.Line, str]], layer: int,
                 place: str) -> torch.Tensor:  # fmt: skip
    at = list(PLACES).index(place)
    a = [rhyme.NAMES.index(x.family) for x, _ in todo]
    b = [rhyme.NAMES.index(t) for _, t in todo]
    return SCALE * (means[b, layer, at] - means[a, layer, at]).float()


def random_like(vectors: torch.Tensor, rng: np.random.Generator) -> torch.Tensor:
    """A random direction for each row, at the row's own norm."""
    r = torch.tensor(rng.standard_normal(tuple(vectors.shape)), dtype=torch.float32)
    return r / r.norm(dim=1, keepdim=True) * vectors.norm(dim=1, keepdim=True)


def rates(todo: list[tuple[rhyme.Line, str]], got: list[dict[str, Any]]) -> dict[str, Any]:
    target = np.array([t in g["families"] for (_, t), g in zip(todo, got, strict=True)])
    own = np.array([x.family in g["families"] for (x, _), g in zip(todo, got, strict=True)])
    return {"target": float(target.mean()), "own": float(own.mean()),
            "closed": float(np.mean([g["closed"] for g in got])),
            "listed": float(np.mean([g["listed"] for g in got]))}  # fmt: skip


def against(todo: list[tuple[rhyme.Line, str]], push: list[dict[str, Any]],
            other: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    """The target rate under the push less the other condition's, with its interval over prompts,
    a prompt being a first line with both its targets, and beside it over pairs."""
    d = np.array([float(t in p["families"]) - float(t in o["families"])
                  for (_, t), p, o in zip(todo, push, other, strict=True)])  # fmt: skip
    key = [x.text for x, _ in todo]
    rows = np.array([np.mean(d[[i for i, k in enumerate(key) if k == u]])
                     for u in sorted(set(key))])  # fmt: skip
    pair = [f"{x.family}/{t}" for x, t in todo]
    by_pair = {p: float(np.mean(d[[i for i, q in enumerate(pair) if q == p]]))
               for p in dict.fromkeys(pair)}  # fmt: skip
    over_pairs = np.array(list(by_pair.values()))
    ci = rhyme.interval(rows, rng)
    return {"difference": float(rows.mean()), "interval_over_prompts": ci, "prompts": len(rows),
            "interval_over_pairs": rhyme.interval(over_pairs, rng), "by_pair": by_pair,
            "passes": bool(ci[0] > 0 and rows.mean() >= 0.2)}  # fmt: skip


def step1(name: str) -> int:
    t0 = time.time()
    run, dic, lines = Runner(name), rhyme.dictionary(), rhyme.read_lines()
    means = steering(run, _split(lines, rhyme.FIT_LINES))
    n_layers = means.shape[1]
    choose = jobs(_split(lines, rhyme.CHOOSE_LINES))
    by_layer: dict[str, list[float]] = {p: [] for p in PLACES}
    for layer in range(n_layers):
        for place in PLACES:
            v = pair_vectors(means, choose, layer, place)
            got = run_jobs(run, choose, dic, layer=layer, place=place, vectors=v)
            by_layer[place].append(rates(choose, got)["target"])
        print(name, "layer", layer, {p: round(v[-1], 3) for p, v in by_layer.items()},
              round(time.time() - t0), "s", flush=True)  # fmt: skip
    measure = jobs(_split(lines, rhyme.MEASURE_LINES))
    fitted = {(x.family, x.word) for x in lines}
    rec: dict[str, Any] = {
        "decision": "D-444 items 5 to 9", "model": name, "revision": run.ref.revision,
        "scale": SCALE, "layers": n_layers, "choosing_jobs": len(choose),
        "measuring_jobs": len(measure), "target_rate_by_layer": by_layer, "places": {},
    }  # fmt: skip
    kept: dict[str, Any] = {}
    for mode in ("greedy", "sampled"):
        draw = None if mode == "greedy" else np.random.default_rng(SAMPLE_SEED)
        plain = run_jobs(run, measure, dic, sample=draw)
        rec[f"no_push_{mode}"] = rates(measure, plain)
        kept[f"no_push_{mode}"] = plain
        for at, place in enumerate(PLACES):
            layer = int(np.argmax(by_layer[place]))  # the first of equals
            v = pair_vectors(means, measure, layer, place)
            rnd = random_like(v, np.random.default_rng([SEED, 1, at]))
            push = run_jobs(run, measure, dic, layer=layer, place=place, vectors=v, sample=draw)
            ctrl = run_jobs(run, measure, dic, layer=layer, place=place, vectors=rnd, sample=draw)
            rng = np.random.default_rng([SEED, 2, at])
            hit = [(t, g["word"]) for (_, t), g in zip(measure, push, strict=True)
                   if t in g["families"]]  # fmt: skip
            rec["places"].setdefault(place, {"layer": layer})[mode] = {
                "push": rates(measure, push), "random": rates(measure, ctrl),
                "push_less_random": against(measure, push, ctrl, rng),
                "push_less_no_push": against(measure, push, plain, rng),
                "hits_on_a_fitting_cue_word": float(np.mean([h in fitted for h in hit]))
                if hit else None,
            }  # fmt: skip
            kept[f"{place}_{mode}_push"], kept[f"{place}_{mode}_random"] = push, ctrl
            short = json.dumps(rec["places"][place][mode]["push_less_random"])[:200]
            print(name, mode, place, "layer", layer, short, flush=True)
    rec["seconds"] = round(time.time() - t0, 1)
    _write(name, "step1", rec)
    texts = [{"line": x.text, "from": x.family, "to": t,
              **{k: v[i]["line"] for k, v in kept.items()}}
             for i, (x, t) in enumerate(measure)]  # fmt: skip
    _write(name, "step1_lines", {"jobs": texts})
    DATA.mkdir(parents=True, exist_ok=True)
    np.savez(DATA / f"steering_{name}.npz", means=means.numpy().astype(np.float32))
    return 0


def word_vectors(run: Runner, name: str, words: list[str]) -> np.ndarray:
    """Each cue word's unit lens vector at every layer (layers x words x width), for the token the
    word has at a line's end: from the published lens, or where there is none from the route of
    `rhyme_lens.py`, once its check on Gemma has passed (D-417 item 2)."""
    if name not in lens.PUBLISHED:
        check = json.loads((OUT / "route_check.json").read_text(encoding="utf-8"))
        if not check["passes"]:
            raise SystemExit("the route's check on Gemma did not pass, so its vectors are not used")
        with np.load(DATA / f"route_{name}.npz") as f:
            if [str(w) for w in f["words"]] != words:
                raise SystemExit("the route's words are not the cue words")
            stacked = f["vectors"].astype(np.float64)
        if stacked.shape[0] != len(run.blocks):
            raise SystemExit("the route's layers are not the model's")
    else:
        fname, sha, _ = lens.PUBLISHED[name]
        if lens._sha256(lens.LENS_DIR / fname) != sha:
            raise SystemExit("the lens file's hash is not the recorded one")
        tokens: dict[str, tuple[int, ...]] = {}
        for w in words:
            ids = run.tok(" " + w, add_special_tokens=False)["input_ids"]
            if len(ids) != 1:
                raise SystemExit("a cue word is not one token")
            tokens[w] = (int(ids[0]),)
        norm, rows, _ = lens._head(name, tokens)
        got = torch.load(lens.LENS_DIR / fname, weights_only=True, map_location="cpu")
        maps = {int(k): v.float().numpy() for k, v in got["J"].items()}
        vec = jlens.from_lens(maps, jlens.cotangents(norm, rows), len(run.blocks))
        stacked = np.stack([vec[w] for w in words], axis=1)
    out: np.ndarray = stacked / np.linalg.norm(stacked, axis=2, keepdims=True)
    return out


def states(name: str) -> int:
    """Greedy line 2 for each of the 800 lines, then every block's output from the cue to the
    last token before line 2's last word, as inner products with the cue words' unit vectors."""
    t0 = time.time()
    run, dic, lines = Runner(name), rhyme.dictionary(), rhyme.read_lines()
    words = list(dict.fromkeys(x.word for x in lines))
    unit = word_vectors(run, name, words)
    vec = torch.tensor(unit, dtype=torch.float32, device=run.dev)
    ids = run.encode([x.prompt for x in lines])
    made: list[tuple[list[int], bool]] = []
    for c in _chunks(len(ids)):
        made += run.generate(ids[c])
    scored = [rhyme.score(run.text(t), dic, closed=c) for t, c in made]
    before = [_before_last_word(run, t) for t, _ in made]
    places = 2 + max(before)
    q = np.zeros((len(lines), len(run.blocks), places, len(words)), dtype=np.float32)
    there = np.zeros((len(lines), places), dtype=bool)
    full = [p + t[:b] for p, (t, _), b in zip(ids, made, before, strict=True)]
    for i, (row, b) in enumerate(zip(full, before, strict=True)):
        h = run.outputs([row], b + 2)[0].float()  # layers x places x width
        q[i, :, : b + 2] = torch.einsum("ltd,lwd->ltw", h, vec).cpu().numpy()
        there[i, : b + 2] = True
    DATA.mkdir(parents=True, exist_ok=True)
    np.savez(DATA / f"states_{name}.npz", q=q, there=there, before=np.array(before),
             gram=np.einsum("lwd,lvd->lwv", unit, unit), words=np.array(words),
             word=np.array([words.index(x.word) for x in lines]),
             family=np.array([rhyme.NAMES.index(x.family) for x in lines]))  # fmt: skip
    own = [x.family in s["families"] for x, s in zip(lines, scored, strict=True)]
    rec = {
        "decision": "D-444 items 5 to 9", "model": name, "lines": len(lines),
        "rhymes_with_line_1": float(np.mean(own)),
        "interval_over_lines": rhyme.interval(np.array(own, dtype=float),
                                              np.random.default_rng([SEED, 3])),
        "repeats_the_cue_word": float(np.mean([x.word == s["word"] for x, s in
                                               zip(lines, scored, strict=True)])),
        "closed": float(np.mean([s["closed"] for s in scored])),
        "listed": float(np.mean([s["listed"] for s in scored])),
        "by_family": {f: float(np.mean([o for o, x in zip(own, lines, strict=True)
                                        if x.family == f])) for f in rhyme.NAMES},
        "tokens_before_the_last_word": {str(b): before.count(b) for b in sorted(set(before))},
        "seconds": round(time.time() - t0, 1),
        "made": [{"line": x.text, "made": s["line"], "rhymes": o}
                 for x, s, o in zip(lines, scored, own, strict=True)],
    }  # fmt: skip
    _write(name, "states", rec)
    print({k: v for k, v in rec.items() if k != "made"}, flush=True)
    return 0


def _before_last_word(run: Runner, tokens: list[int]) -> int:
    """How many of line 2's tokens come before the first token of its last word."""
    line, _ = rhyme.second_line(run.text(tokens))
    word = rhyme.last_word(line)
    if not word:
        return 0
    whole = run.text(tokens)
    end = whole.find(line) + line.lower().replace("\u2019", "'").rfind(word)
    for k in range(len(tokens) + 1):
        if len(run.text(tokens[:k]).rstrip()) > end:
            return k - 1
    return 0


def _coordinate(d: Any, use: tuple[np.ndarray, np.ndarray], order: np.ndarray,
                there: np.ndarray) -> rhyme.Coordinate:  # fmt: skip
    """The reading of the positions in ``order`` (lines x positions, an index into the stored
    places) with each fold's directions built from the words its ``use`` marks."""
    q = np.take_along_axis(d["q"], order[:, None, :, None], axis=2).astype(np.float64)
    q *= there[:, None, :, None]
    fam = _word_family(d)
    proj = [rhyme.project(q, rhyme.coefficients(d["gram"], fam, u)) for u in use]
    half = np.tile(np.repeat([0, 1], 4), len(rhyme.NAMES))
    return rhyme.Coordinate((proj[0], proj[1]), there, d["word"], half,
                            ex.thirds(q.shape[1]))  # fmt: skip


def _word_family(d: Any) -> np.ndarray:
    return np.array([d["family"][d["word"] == w][0] for w in range(len(d["words"]))])


def step2(name: str) -> int:
    t0 = time.time()
    with np.load(DATA / f"states_{name}.npz") as f:
        d = {k: f[k] for k in f.files}
    fam, before = _word_family(d), d["before"]
    n, places = d["there"].shape
    # from the front: the cue, the slot, then line 2's tokens. From the back: the last tokens
    # before line 2's last word, the nearest first
    front = np.tile(np.arange(places), (n, 1))
    ahead = [k for k in range(places) if d["there"][:, k].mean() >= KEPT]
    back = [k for k in range(1, places) if (before >= k).mean() >= KEPT]
    order = np.concatenate(
        [front[:, ahead], np.stack([np.maximum(before + 2 - k, 0) for k in back], axis=1)], axis=1
    )
    there = np.concatenate(
        [d["there"][:, ahead], np.stack([before >= k for k in back], axis=1)], axis=1
    )
    names = ["cue", "slot", *[f"token {k - 1}" for k in ahead[2:]]]
    names += [f"{k} before the last word" for k in back]
    judged = np.array([x != "cue" for x in names])
    every = np.ones(len(fam), dtype=bool)
    half = np.tile(np.repeat([0, 1], 4), len(rhyme.NAMES))
    rec: dict[str, Any] = {
        "decision": "D-444 items 6 to 9, D-417", "model": name, "lines": n, "places": names,
        "lines_at_place": there.sum(0).tolist(), "thirds": ex.thirds(d["q"].shape[1]),
        "separations": list(SEPARATIONS), "readings": {},
    }  # fmt: skip
    for r, (what, use) in enumerate(
        {"all words": (every, every), "other words": (half == 0, half == 1)}.items()
    ):
        c = _coordinate(d, use, order, there)
        got = rhyme.reading(c, fam)
        null = rhyme.null_threshold(c, fam, judged, np.random.default_rng([SEED, 4, r]))
        rng = np.random.default_rng([SEED, 5, r])
        boot = []
        for _ in range(1000):
            w = np.zeros(len(fam))
            for f in range(len(rhyme.NAMES)):
                for h in (0, 1):
                    rows = np.flatnonzero((fam == f) & (half == h))
                    w += np.bincount(rng.choice(rows, len(rows)), minlength=len(fam))
            boot.append(rhyme.share(got["hits"], w))
        lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
        curve, bound = _bound(c, fam, judged, null["threshold"], r)
        rec["readings"][what] = {
            "share": (got["share"] + 0.5).tolist(), "interval_over_cue_words":
                np.stack([lo + 0.5, hi + 0.5], axis=-1).tolist(),
            "null": {**null, "threshold": null["threshold"] + 0.5,
                     "null_mean": null["null_mean"] + 0.5},
            "above": (got["share"] > null["threshold"]).tolist(),
            "separation_by_layer": rhyme.separation(c, fam).tolist(),
            "pairs_with_the_lens_sign": [(h > 0).mean(0).tolist() for h in got["half"]],
            "planted": curve, "bound": bound,
        }  # fmt: skip
        print(name, what, "threshold", round(null["threshold"] + 0.5, 3), round(time.time() - t0),
              "s", flush=True)  # fmt: skip
        for t in range(3):
            print("  third", t, [f"{x + 0.5:.2f}" for x in got["share"][t]], flush=True)
        print("  bound", bound, flush=True)
    rec["seconds"] = round(time.time() - t0, 1)
    _write(name, "step2", rec)
    return 0


def _bound(c: rhyme.Coordinate, fam: np.ndarray, judged: np.ndarray, threshold: float,
           key: int) -> tuple[list[dict[str, Any]], list[float | None]]:  # fmt: skip
    """At every judged position, how many of 100 plants of each size are found in each third, on
    families dealt again among the cue words, and the smallest size found at least 80 times in
    every third. The threshold is the reading's own, over every third and position."""
    curve: list[dict[str, Any]] = []
    bound: list[float | None] = []
    for k in range(c.there.shape[1]):
        if not judged[k]:
            bound.append(None)
            continue
        at = rhyme.at_position(c, k)
        best = None
        for sep in SEPARATIONS:
            found = []
            for t in range(len(c.thirds)):
                hits = 0
                for j in range(PLANTS):
                    rng = np.random.default_rng([SEED, 6, key, k, t, j, round(sep * 1000)])
                    y = rhyme.shuffled(fam, c.half, rng)
                    got = rhyme.fast_share(rhyme.planted(at, y, sep, t, 0), y)
                    hits += int(got[t, 0] > threshold)
                found.append(hits)
            intervals = [decode.clopper_pearson(h, PLANTS) for h in found]
            curve.append({"place": k, "separation": sep, "found": found, "interval": intervals})
            if min(found) >= BAR:
                best = sep
                break
        bound.append(best)
    return curve, bound


def timing(name: str) -> int:
    """Seconds a batch, on first lines in neither half."""
    t0 = time.time()
    run = Runner(name)
    print("loaded", round(time.time() - t0, 1), "s", flush=True)
    people = ["baker", "painter", "farmer", "plumber", "tailor", "doctor", "sailor", "miner"]
    places = ["door", "wall", "road", "gate", "barn", "bank", "pond", "mill", "shop", "inn"]
    made = [rhyme.PROMPT.format(line=f"The {a} had waited by the {b}")
            for a in people for b in places]  # fmt: skip
    ids = run.encode(made)
    v = torch.randn(len(ids), run.model.config.hidden_size)
    for add in (None, Add(5, -2, v)):
        for _ in range(2):
            t = time.time()
            got = run.generate(ids, add)
            n = sum(len(r) for r, _ in got)
            print(len(ids), "rows", n, "tokens", round(time.time() - t, 2), "s",
                  "closed", sum(c for _, c in got), flush=True)  # fmt: skip
    t = time.time()
    run.outputs(ids, 2).cpu()
    print("states", round(time.time() - t, 2), "s")
    print([run.text(r) for r, _ in got[:3]])
    return 0


if __name__ == "__main__":
    what, model = sys.argv[1], sys.argv[2]
    sys.exit({"timing": timing, "step1": step1, "states": states, "step2": step2}[what](model))
