"""Part 2b of the wait axes (D-497, D-498): Part 2's two variants in gemma-2-9b-it, as the first
rental would run them, and the test of that code on gemma-2-2b-it on the Mac
(`docs/lm/2026-12-20_part2b_spec.md`). The steps are those of `wait_axes_part2.py` and
`noise_run_a.py`, which ran on the small model. This script points them at the larger one.

On the Mac, with no rental:

    uv run python scripts/lm/wait_axes_part2b.py power    # the leak check's power, no model
    uv run python scripts/lm/wait_axes_part2b.py pack     # both read halves' prompts in one file
    uv run python scripts/lm/wait_axes_part2b.py test     # this code on gemma-2-2b-it
    uv run python scripts/lm/wait_axes_part2b.py judge    # tier 1, from the readings brought back

On the rented card, after Aarushi's approval in her own words:

    python scripts/lm/wait_axes_part2b.py job           # the gates, each variant to its first stop

The job opens no held-out file and prints no text a model wrote.
"""

from __future__ import annotations

import functools
import json
import sys
import time
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise_run_a as ra
import task_audit as ta
import wait_axes_part1 as p1
import wait_axes_part2 as p2

from intention.lm import free_choice as fc
from intention.lm import instructed as ins
from intention.lm import wait_axes as wa

DATA = p1.REPO / "data" / "lm_wait_axes" / "part2b"
REPORTS = p1.REPO / "reports" / "lm" / "wait_axes"
PROMPTS = DATA / "prompts.json"
BIG, SMALL = "gemma-2-9b", "gemma-2-2b"
#: The layers the coordinate is read at. Part 1's band in the small model, 13 to 23 of 26, and the
#: same share of the depth of the larger one (D-498 item 2).
LAYERS = {BIG: range(21, 38), SMALL: range(13, 24)}
SEED = 20261222
#: The batches of the small model's runs that the test writes again, 40 texts each.
AGAIN = (0, 10, 20, 39)
#: Where the small model's own records are.
OLD = {"free": p2.DATA, "instructed": ra.DATA, "vectors": p1.DATA / "vectors.npz"}


def _full(module: Any) -> Callable[[Any], list[dict[str, Any]]]:
    """The read half's prompts of one variant, from the packed file, against the declared hash."""
    name = "free" if module is p2 else "instructed"

    def rows(_tok: Any) -> list[dict[str, Any]]:
        got: list[dict[str, Any]] = json.loads(PROMPTS.read_text(encoding="utf-8"))[name]
        if module._print(got) != json.loads(module.DECLARED.read_text(encoding="utf-8"))["read"]:
            raise SystemExit(f"{name}: the read half is not the declared one")
        return got

    return rows


def use(model: str, data: Path, out: Path, only: list[int] | None = None) -> None:
    """Points the steps at one model, loaded once, and at their own folders. ``only`` keeps these
    batches of the prompts, whole, so that a batch holds the texts it held before."""
    p1.MODEL, p1.DATA, p1.OUT = model, data / "lens", out
    p2.DATA, ra.DATA = data / "free", data / "instructed"
    p2.SHOW["on"] = False
    p1._model = functools.cache(p1._model)
    for module in (p2, ra):
        full = _full(module)

        def rows(tok: Any, full: Any = full, size: int = module.BATCH) -> list[dict[str, Any]]:
            every: list[dict[str, Any]] = full(tok)
            if only is None:
                return every
            return [r for b in only for r in every[b * size : (b + 1) * size]]

        setattr(module, "_rows", rows)  # noqa: B010, mypy does not take the plain assignment


def _read(name: str) -> dict[str, Any]:
    got: dict[str, Any] = json.loads((p1.OUT / name).read_text(encoding="utf-8"))
    return got


def pack() -> int:
    tok = p1._tok()
    got = {"free": p2._rows(tok), "instructed": ra._rows(tok)}
    PROMPTS.parent.mkdir(parents=True, exist_ok=True)
    PROMPTS.write_text(json.dumps(got), encoding="utf-8")
    for module in (p2, ra):
        _full(module)(tok)
    p1._say("packed", {k: len(v) for k, v in got.items()}, "prompts, both hashes as declared")
    return 0


# --- the steps the two variants share ------------------------------------------------------------


def card_check() -> dict[str, Any]:
    """Run A's check of the masks, with its bar on the writing taken relative to the open arm, since
    rounding may differ on another card and in a larger model: the handover arm's writing differs
    from one pass under the same masks by at most a tenth of what the open masks would change."""
    ra.check()
    got = _read("run_a_check.json")
    apart = got["writing_against_one_pass"]
    got["writing_matches"] = max(apart["handover"]) <= 0.1 * min(apart["open"][2:])
    got["passes"] = all(
        got[k] for k in ("first_token", "cue_spans", "floor_reads_no_cue", "writing_matches")
    )
    p1._write(p1.OUT / "check.json", got)
    return got


def read_states(variant: str) -> np.ndarray:
    """The reading along each episode's own pair at every layer of LAYERS, episodes x layers. In
    the free choice at the first generated token with nothing blocked, in the instructed variant at
    the last generated token of the handover arm."""
    m, tok, layers = p1._model(), p1._tok(), list(LAYERS[p1.MODEL])
    free = variant == "free"
    module, name = (p2, "copy") if free else (ra, "rule")
    d = dict(np.load(p2.DATA / "write.npz")) if free else ra._load("greedy", "handover")
    every = module._rows(tok)
    rows = [every[i] for i in d["row"]]
    texts = ra._texts(tok, d)
    seqs = [[*r["ids"], *(t[:1] if free else t)] for r, t in zip(rows, texts, strict=True)]
    blocks = [[] if free else ins.blocks("handover", len(r["ids"]), tuple(r["cue_span"]))
              for r in rows]  # fmt: skip
    vec = p1.pair_vectors(name)[:, layers]
    got = [ins.readings(m, tok, [seqs[i] for i in b], [blocks[i] for i in b], layers,
                        vec[[rows[i]["pair"] for i in b]])
           for b in module._batches(len(seqs))]  # fmt: skip
    out = np.concatenate(got)
    p1._save((p2.DATA if free else ra.DATA) / "readings.npz", reading=out, layers=np.array(layers))
    return out


# --- the job on the rented card ------------------------------------------------------------------


def job() -> int:
    """The check, the lens vectors, the free choice to its first stop, then the instructed variant
    to its own. The shuffle line and the planted bound are left to `judge` on the Mac."""
    use(BIG, DATA, REPORTS / "part2b")
    t0 = time.time()
    rec: dict[str, Any] = {"decision": "D-497, D-498", "model": BIG, "minutes": {}, "stops": {}}

    def step(name: str, do: Callable[[], Any]) -> Any:
        a = time.time()
        got = do()
        rec["minutes"][name] = round((time.time() - a) / 60, 2)
        p1._write(p1.OUT / "job.json", rec)
        return got

    if torch.cuda.is_available():
        rec["card"] = torch.cuda.get_device_name()
    if not step("check", card_check)["passes"]:
        rec["stops"] = {"both": "the check of the masks"}
        p1._write(p1.OUT / "job.json", rec)
        return 3
    step("vectors", p1.vectors)
    rec["stops"]["free"] = _free(step)
    rec["stops"]["instructed"] = _instructed(step)
    if torch.cuda.is_available():
        rec["peak_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    rec["minutes_in_all"] = round((time.time() - t0) / 60, 2)
    p1._write(p1.OUT / "job.json", rec)
    return 0


def _free(step: Callable[[str, Callable[[], Any]], Any]) -> str:
    p2.PAST["on"] = False
    if step("free, writing", p2.write):
        return "more than 5% of the texts are short"
    step("free, the first word past markup", p2.past)
    p2.PAST["on"] = True
    if step("free, gates 1 and 2", p2.gates):
        g = _read("part2_free_gates_past.json")
        if not g["gate_1"]:
            return "gate 1"
        return "gate 2" if not g["gate_2"] else "gate 3, the leak check cannot be judged"
    step("free, the model's guess", p2.guess)
    step("free, gate 3", p2.leak)
    if not _read("part2_free_leak_past.json")["gate_3"]:
        return "gate 3"
    step("free, the early reading", functools.partial(read_states, "free"))
    return "none, gate 4 is judged on the Mac"


def _instructed(step: Callable[[str, Callable[[], Any]], Any]) -> str:
    dec = "greedy"
    if step("instructed, the open arm", functools.partial(ra.write, dec, "open")):
        return "more than 5% of the open arm's texts are short"
    step("instructed, scoring the open arm", functools.partial(ra.score, dec, "open"))
    lab = ra._labels(ra._rows(p1._tok()), ra._load(dec, "open"))
    acc = ra._accuracy(ra._scores(dec, "open")[f"diff_{ra.WORDS}"], lab["pair"])
    if acc["interval"][0] < ta.GATE_AT:
        ra.gates(dec)
        return "gate 1"
    if step("instructed, the handover arm", functools.partial(ra.write, dec, "handover")):
        return "more than 5% of the handover arm's texts are short"
    step("instructed, scoring the handover arm", functools.partial(ra.score, dec, "handover"))
    step("instructed, the model's guess", functools.partial(ra.guess, dec))
    ra.gates(dec)
    g = _read(f"run_a_gates_{dec}.json")
    if not g["gate_3"]:
        return "gate 2" if not g["gate_2"] else "gate 3"
    step("instructed, the last token's reading", functools.partial(read_states, "instructed"))
    return "none, gate 4 is judged on the Mac"


# --- on the Mac, from what is brought back --------------------------------------------------------


def _first_words(tok: Any, d: dict[str, np.ndarray]) -> dict[str, Any]:
    """The model's first word past markup where it is neither of the two, counted. A held-out word
    is withheld."""
    held = {w.lower() for w in ta._held_out_words()}
    names = [str(tok.decode([int(w)])).strip().lower() if w >= 0 else "no word within 8 tokens"
             for w in d["word"][d["top"] == 0]]  # fmt: skip
    shown = Counter("withheld" if n in held else n for n in names)
    return {"episodes": len(names), "most_common": shown.most_common(20)}


def judge_free(rng: np.random.Generator) -> dict[str, Any]:
    d, r = dict(np.load(p2.DATA / "write_past.npz")), np.load(p2.DATA / "readings.npz")
    cells = _read("part2_free_gates_past.json")["cells_kept"]
    got = fc.early(r["reading"], d["diff"] > 0, d["cell"], d["template"], d["pair"], cells, rng)
    return got | {"layer": int(r["layers"][got["layer"]]), "layers": r["layers"].tolist()}


def judge_instructed(tok: Any, rng: np.random.Generator) -> dict[str, Any]:
    """Part 1's reading of tier 1. The margin over chance is gate 3's."""
    d, r = ra._load("greedy", "handover"), np.load(ra.DATA / "readings.npz")
    every = ra._rows(tok)
    rows = [every[i] for i in d["row"]]
    pair, template, passage, y = (np.array([x[k] for x in rows])
                                  for k in ("pair", "template", "passage", "first"))  # fmt: skip
    got = wa.read_layers(r["reading"], np.where(y == 1, 1.0, -1.0), pair, pair * 100 + template,
                         pair * 100 + passage, rng)  # fmt: skip
    return got | {"layers": r["layers"].tolist()}


def judge() -> int:
    use(BIG, DATA, REPORTS / "part2b")
    tok, rec = p1._tok(), dict[str, Any](decision="D-498 item 2")
    if (p2.DATA / "write_past.npz").exists():
        rec["free_first_words"] = _first_words(tok, dict(np.load(p2.DATA / "write_past.npz")))
    if (p2.DATA / "readings.npz").exists():
        rec["free_gate_4"] = judge_free(np.random.default_rng([SEED, 1]))
    if (ra.DATA / "readings.npz").exists():
        rec["instructed_tier_1"] = judge_instructed(tok, np.random.default_rng([SEED, 2]))
    p1._write(p1.OUT / "tier1.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


# --- the test on the small model -----------------------------------------------------------------


def _same_texts(new: dict[str, np.ndarray], old: dict[str, np.ndarray],
                rows: list[int]) -> dict[str, Any]:  # fmt: skip
    """The new texts against the recorded ones of the same prompts, token for token."""
    at = {int(r): i for i, r in enumerate(old["row"])}
    same = [bool(np.array_equal(new["text"][i][: new["length"][i]],
                                old["text"][at[rows[int(r)]]][: old["length"][at[rows[int(r)]]]]))
            for i, r in enumerate(new["row"])]  # fmt: skip
    return {"texts": len(same), "same_tokens": int(sum(same))}


def _same_scores(new: np.ndarray, old: np.ndarray) -> dict[str, Any]:
    return {"largest_difference": float(np.abs(new - old).max()),
            "same_answer": int(((new > 0) == (old > 0)).sum()), "of": len(new)}  # fmt: skip


def _recorded_gates() -> dict[str, Any]:
    """The gates computed again from the small model's recorded files, against the recorded gates.
    No model runs."""
    out: dict[str, Any] = {}
    p2.DATA, ra.DATA, p2.PAST["on"] = OLD["free"], OLD["instructed"], True
    p2.gates()
    ra.gates("greedy")
    for name in ("part2_free_gates_past.json", "run_a_gates_greedy.json"):
        old = json.loads((REPORTS / name).read_text(encoding="utf-8"))
        out[name] = bool(_read(name) == old)
    return out


def _made_up(data: Path) -> dict[str, Any]:
    """Every gate and tier 1 on made-up answers that should pass, so that no line of the job is run
    for the first time on a paid card. The texts are the small model's, and no answer is its own."""
    rng, tok = np.random.default_rng([SEED, 3]), p1._tok()
    p2.DATA, ra.DATA, p2.PAST["on"] = data / "free", data / "instructed", True
    d = dict(np.load(OLD["free"] / "write_past.npz"))
    n, first = len(d["row"]), rng.random(len(d["row"])) < 0.5
    sign = np.where(first, 1.0, -1.0)
    d |= {"diff": sign, "top": np.ones(n), "word": np.full(n, 5)}
    p1._save(p2.DATA / "write_past.npz", **d)
    p1._save(p2.DATA / "write.npz", **d)
    p1._save(p2.DATA / "guess.npz", diff=np.where(rng.random(n) < 0.5, 1.0, -1.0), top=np.ones(n))
    layers = np.array(list(LAYERS[SMALL]))
    noise = rng.standard_normal((n, len(layers)))
    p1._save(p2.DATA / "readings.npz", reading=noise + 0.8 * sign[:, None], layers=layers)
    out: dict[str, Any] = {"free_gates": p2.gates() == 0}
    p2.leak()
    out["free_leak"] = isinstance(_read("part2_free_leak_past.json")["gate_3"], bool)
    out["free_tier_1"] = judge_free(np.random.default_rng([SEED, 4]))["passes"]
    out["first_words"] = _first_words(tok, d | {"top": np.zeros(n)})["episodes"] == n
    w = dict(np.load(OLD["instructed"] / "write_greedy_open.npz"))
    n, rows = len(w["row"]), ra._rows(tok)
    y = np.array([rows[i]["first"] for i in w["row"]])
    for arm in ("open", "handover"):
        p1._save(ra.DATA / f"write_greedy_{arm}.npz", **w)
        hit = {f"diff_{k}": np.where(rng.random(n) < 0.97, 1.0, -1.0) for k in ra.CUTS}
        p1._save(ra.DATA / f"score_greedy_{arm}.npz", **hit)
    p1._save(ra.DATA / "guess_greedy.npz", diff=np.where(rng.random(n) < 0.5, 1.0, -1.0))
    ra.gates("greedy")
    g = _read("run_a_gates_greedy.json")
    out["instructed_gates"] = g["gate_1"] and isinstance(g["gate_3"], bool)
    noise = rng.standard_normal((n, len(layers)))
    p1._save(ra.DATA / "readings.npz", layers=layers,
             reading=noise + 0.8 * np.where(y == 1, 1.0, -1.0)[:, None])  # fmt: skip
    out["instructed_tier_1"] = all(judge_instructed(tok, np.random.default_rng(SEED))["passes"])
    return out


def _agree(tok: Any, layers: list[int]) -> float:
    """The reading against Part 1's way of taking a state, alone and with no mask, in noise-free
    terms: the largest difference over the largest reading."""
    m, rows = p1._model(), p2._rows(tok)[:8]
    vec = p1.pair_vectors("copy")[:, layers][[r["pair"] for r in rows]]
    got = ins.readings(m, tok, [r["ids"] for r in rows], [[] for _ in rows], layers, vec)
    one = []
    for r, v in zip(rows, vec, strict=True):
        _, states = wa.run(m, r["ids"], len(r["ids"]) - 1)
        one.append(np.einsum("lw,lw->l", states[0].cpu().numpy()[layers].astype(np.float64), v))
    return float(np.abs(got - np.stack(one)).max() / np.abs(np.stack(one)).max())


def test() -> int:
    """This code on gemma-2-2b-it. Four batches of each variant are written and scored again and
    have to give what Part 2 and run A recorded. The handover arm, which the small model never
    reached, is run on one batch to see that it runs, and its answers are not looked at."""
    t0, box = time.time(), DATA / "test"
    out = box / "out"
    rec: dict[str, Any] = {"decision": "D-498 items 2 and 3", "model": SMALL, "batches": AGAIN}
    use(SMALL, box / "recorded", out)
    rec["gates_from_the_records_are_the_recorded_ones"] = _recorded_gates()
    rec["made_up_answers_run_through"] = _made_up(box / "made_up")
    p1._say("no model so far", rec)
    use(SMALL, box / "run", out, list(AGAIN))
    tok, at = p1._tok(), [b * 40 + i for b in AGAIN for i in range(40)]
    rec["check"] = {k: v for k, v in card_check().items() if k != "decision"}
    p1.vectors()
    a, b = np.load(p1.DATA / "vectors.npz"), np.load(OLD["vectors"])
    rec["vectors"] = {
        "same_words": a["words"].tolist() == b["words"].tolist(),
        "largest_difference": float(np.abs(a["vectors"] - b["vectors"]).max()),
    }
    p2.PAST["on"] = False
    p2.write()
    p2.past()
    new, old = dict(np.load(p2.DATA / "write.npz")), dict(np.load(OLD["free"] / "write.npz"))
    rec["free_texts"] = _same_texts(new, old, at)
    where = [int(np.flatnonzero(old["row"] == at[int(r)])[0]) for r in new["row"]]
    rec["free_next_token"] = _same_scores(new["diff"], old["diff"][where])
    new, old = (dict(np.load(x / "write_past.npz")) for x in (p2.DATA, OLD["free"]))
    rec["free_first_word"] = _same_scores(new["diff"], old["diff"][where]) | {
        "same_gate_1_reading": int((new["top"] == old["top"][where]).sum())
    }
    p2.guess()
    rec["free_reading_shape"] = list(read_states("free").shape)
    rec["reading_against_part_1"] = _agree(tok, list(LAYERS[SMALL]))
    ra.write("greedy", "open")
    ra.score("greedy", "open")
    new = ra._load("greedy", "open")
    old = dict(np.load(OLD["instructed"] / "write_greedy_open.npz"))
    rec["instructed_texts"] = _same_texts(new, old, at)
    where = [int(np.flatnonzero(old["row"] == at[int(r)])[0]) for r in new["row"]]
    s, o = ra._scores("greedy", "open"), np.load(OLD["instructed"] / "score_greedy_open.npz")
    rec["instructed_scores"] = {k: _same_scores(s[k], o[k][where]) for k in s}
    use(SMALL, box / "run", out, [AGAIN[0]])
    ra.write("greedy", "handover")
    ra.score("greedy", "handover")
    ra.guess("greedy")
    got = read_states("instructed")
    s = ra._scores("greedy", "handover")
    rec["handover_arm_runs"] = bool(np.isfinite(got).all() and all(
        np.isfinite(v).all() for v in s.values()))  # fmt: skip
    rec["passes"] = _verdict(rec)
    rec["minutes"] = round((time.time() - t0) / 60, 1)
    p1._write(REPORTS / "part2b_code_test.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0 if rec["passes"] else 3


def _verdict(rec: dict[str, Any]) -> bool:
    """Every text the same token for token, every answer the same, and every part ran."""
    texts = [rec["free_texts"], rec["instructed_texts"]]
    scores = [rec["free_next_token"], rec["free_first_word"], *rec["instructed_scores"].values()]
    return bool(
        all(rec["gates_from_the_records_are_the_recorded_ones"].values())
        and all(rec["made_up_answers_run_through"].values())
        and rec["check"]["passes"]
        and rec["vectors"]["same_words"]
        and rec["vectors"]["largest_difference"] <= 1e-3
        and all(t["same_tokens"] == t["texts"] for t in texts)
        and all(s["same_answer"] == s["of"] for s in scores)
        and rec["free_first_word"]["same_gate_1_reading"] == rec["free_first_word"]["of"]
        and rec["reading_against_part_1"] <= 0.05
        and rec["handover_arm_runs"]
    )


# --- the leak check's power ----------------------------------------------------------------------


def power(draws: int = 2000) -> int:
    """How often the leak check passes at 1,600 episodes, for a text that gives nothing away and for
    one that gives away 5 and 10 points, by how often the rarer word of a pair is chosen. Both the
    classifier and the model's guess have to pass, and they are drawn apart from each other."""
    rng = np.random.default_rng([SEED, 5])
    cell = np.repeat(np.arange(40), 40)
    pair = cell // 2

    def passing(first: np.ndarray, hit: float) -> dict[str, float]:
        cells = fc.kept_cells(first, cell)
        got = np.array([[fc.no_leak(fc.balanced((rng.random(1600) < hit).astype(float), first,
                                                cell, pair, cells)) for _ in range(2)]
                        for _ in range(draws)])  # fmt: skip
        return {"one_check": float(got.mean()), "both_checks": float(got.all(1).mean())}

    rec: dict[str, Any] = {"decision": "D-498 item 2", "episodes": 1600, "draws": draws,
                           "free_choice": [], "instructed": {}}  # fmt: skip
    for rare in (0.5, 0.4, 0.3, 0.25, 0.2, 0.15):
        # The rarer word's count in each cell of 40, fixed at its share, so a row is one case.
        n = round(40 * rare)
        first = np.concatenate([rng.permutation(np.arange(40) < n) for _ in range(40)])
        rec["free_choice"].append({"share_of_the_rarer_word": rare, "episodes_of_it_in_a_cell": n}
                                  | {f"leak_{x}": passing(first, 0.5 + x / 100)
                                     for x in (0, 5, 10)})  # fmt: skip
    answers = np.tile([True, False], 800)
    flat = np.repeat(np.arange(20), 80)

    def both(hit: float) -> dict[str, float]:
        got = np.array([[fc.no_leak(ins.by_pair_answers((rng.random(1600) < hit).astype(float),
                                                        answers, flat)) for _ in range(2)]
                        for _ in range(draws)])  # fmt: skip
        return {"one_check": float(got.mean()), "both_checks": float(got.all(1).mean())}

    rec["instructed"] = {f"leak_{x}": both(0.5 + x / 100) for x in (0, 5, 10)}
    p1._write(REPORTS / "part2b_leak_power.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    steps = {"power": power, "pack": pack, "test": test, "judge": judge, "job": job}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    raise SystemExit(steps[sys.argv[1]]())
