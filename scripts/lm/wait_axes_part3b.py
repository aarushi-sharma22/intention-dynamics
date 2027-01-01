"""Part 3b of the wait-axes spec: the second attempt on Mamba-1.4B after Part 3 stopped at gate 1
(D-479), with a pilot of the new form on pairs outside both halves first (D-480).

The new form puts eight worked examples in front of each text, from eight screened pairs outside
both halves. The cue falls on each word of a pair in four examples, the listed order of the copy
task is reversed in four, and four carry a passage of 16 tokens, so that neither the cue's place,
the order nor the passage goes with the answer. The pilot reads the new form and Part 3's form on
eight further screened pairs at a gap of 0 with the read half's templates. It touches neither half.

Decided before the pilot runs: if the new form's lower end is at or above 0.90 in both tasks on the
pilot pairs, the form goes into Part 3b's spec unchanged. If not, the numbers are reported and no
second form is tried without Aarushi's word.

Steps:
    screen    the candidate pairs, the first eight kept as examples and the next eight for the pilot
    pilot     both forms on the pilot pairs at a gap of 0
    gate1     gate 1 on the read half with the new form, once (D-481)
    steps_check  the stepped path against one pass, before gate 2 (D-482)
    gate2     gate 2 on the read half's rule episodes at a gap of 64
    control   after gate 2 was read: the readout one token after the cue
    trace     after gate 2 was read: the cue's trace in the saved states
    margin    the margin at 64 as description, under D-483 item 3
"""

from __future__ import annotations

import copy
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

OUT = p3.OUT
SEED = 20261220
EXAMPLES = 8
#: Batches of 10 texts of about 420 tokens overflow the GPU's memory, so a batch holds at most
#: this many tokens. The size of a batch does not change the scores.
TOKENS_PER_BATCH = 1500
#: Pairs for the worked examples and the pilot, tried in this order. Rejected pairs are counted and
#: not named, since a reason could name a held-out word.
CANDIDATES = (
    ("wet", "dry"),
    ("open", "closed"),
    ("rich", "poor"),
    ("happy", "sad"),
    ("thick", "thin"),
    ("loud", "quiet"),
    ("clean", "dirty"),
    ("first", "last"),
    ("easy", "hard"),
    ("sweet", "sour"),
    ("early", "late"),
    ("full", "empty"),
    ("fast", "slow"),
    ("strong", "weak"),
    ("hot", "cold"),
    ("big", "small"),
    ("high", "low"),
    ("long", "short"),
    ("good", "bad"),
    ("true", "false"),
    ("win", "lose"),
    ("buy", "sell"),
    ("alive", "dead"),
    ("near", "far"),
    ("safe", "unsafe"),
    ("wide", "narrow"),
    ("deep", "shallow"),
    ("soft", "loud"),
    ("sharp", "dull"),
    ("brave", "afraid"),
    ("heavy", "light"),
    ("friend", "enemy"),
    ("start", "finish"),
    ("sunny", "rainy"),
    ("calm", "angry"),
)


def _rng(*key: int) -> np.random.Generator:
    return np.random.default_rng([SEED, *key])


def screen(*, write: bool = True) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """The first sixteen candidate pairs clear of both tasks' pairs, of every held-out word
    (compared in code and never printed), of the templates and the go line, and of each other,
    with each word one token. The first eight are the examples and the next eight the pilot's."""
    tok, held = p3._tok(), ta._held_out_words()
    used = {w for n in p3.TASKS for p in ta.task_pairs(n) for w in p}
    text = " ".join((*ta.templates("rule"), *ta.templates("copy"), p3.GO)).lower()
    kept: list[tuple[str, str]] = []
    words: set[str] = set()
    rejected = 0
    for cand in CANDIDATES:
        ok = not (set(cand) & (held | used | words))
        ok = ok and not any(f" {w} " in f" {text} " for w in cand)
        ok = ok and all(len(p3._ids(tok, " " + w)) == 1 for w in cand)
        if ok:
            kept.append(cand)
            words |= set(cand)
        else:
            rejected += 1
        if len(kept) == 2 * EXAMPLES:
            break
    if len(kept) < 2 * EXAMPLES:
        raise SystemExit("fewer than sixteen pairs pass")
    examples, pilot = kept[:EXAMPLES], kept[EXAMPLES:]
    if write:
        p1._write(
            OUT / "part3b_examples.json",
            {
                "decision": "D-480",
                "examples": [list(k) for k in examples],
                "pilot": [list(k) for k in pilot],
                "rejected_before_sixteen_kept": rejected,
            },
        )
    return examples, pilot


#: For each example: the cue (0 for the pair's first word), whether the copy task's order is
#: reversed, and whether it carries a passage. Each of the eight combinations appears once, so each
#: is on in four examples, and in the copy task the cue is listed first in four, two of them with a
#: passage.
SHAPES = (
    (0, False, True),
    (1, True, False),
    (1, False, True),
    (0, True, False),
    (1, False, False),
    (0, True, True),
    (0, False, False),
    (1, True, True),
)


def shape(k: int) -> tuple[int, bool, bool]:
    return SHAPES[k]


def prefix(
    tok: Any, name: str, t: int, examples: list[tuple[str, str]], corpus: fillers.Corpus
) -> list[int]:
    """Eight worked examples in the template's own words."""
    out: list[int] = []
    for k, pair in enumerate(examples):
        cue_i, flip, passage = shape(k)
        chosen = pair[cue_i]
        answer = pair[1 - cue_i] if name == "rule" else chosen
        order = (pair[1], pair[0]) if (flip and name == "copy") else pair
        out += p3._ids(tok, p3._instruction(name, t, order, chosen))
        if passage:
            out += p3._ids(tok, "\n") + fillers.filler(
                "transcript", tok, p3.EXAMPLE_PASSAGE, pair, rng=_rng(2, k), corpus=corpus
            )
        out += p3._ids(tok, p3.GO) + p3._ids(tok, " " + answer) + p3._ids(tok, "\n\n")
    return out


def pilot() -> int:
    """Both forms on the pilot pairs at a gap of 0: for each pair, each read-half template, each
    order in the copy task and each word as the cue. Accuracy by pair, with the t interval over the
    eight pairs."""
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, pairs = screen(write=False)
    old = [tuple(k) for k in json.loads(p3.DECLARED.read_text(encoding="utf-8"))["examples"]]
    m = p3._model()
    rec: dict[str, Any] = {"decision": "D-480", "gap": 0, "pairs": len(pairs), "forms": {}}
    for form in ("new", "part3"):
        rec["forms"][form] = {}
        for name in p3.TASKS:
            temps = p1.split(name)[0]
            if form == "new":
                heads = {t: prefix(tok, name, t, examples, corpus) for t in temps}
            else:
                heads = {t: p3.prefix(tok, name, t, old, corpus) for t in temps}
            seqs: list[list[int]] = []
            tokens: list[tuple[int, int]] = []
            y: list[float] = []
            group: list[int] = []
            for p_i, pair in enumerate(pairs):
                orders = [pair] if name == "rule" else [pair, (pair[1], pair[0])]
                for t in temps:
                    for order in orders:
                        for chosen in pair:
                            ins = p3._instruction(name, t, order, chosen)
                            seqs.append(heads[t] + p3._ids(tok, ins) + p3._ids(tok, p3.GO))
                            tokens.append(
                                (p3.first_token(tok, pair[0]), p3.first_token(tok, pair[1]))
                            )
                            right = (
                                (pair[1] if chosen == pair[0] else pair[0])
                                if name == "rule"
                                else chosen
                            )
                            y.append(1.0 if right == pair[0] else -1.0)
                            group.append(p_i)
            p3.BATCH = max(1, TOKENS_PER_BATCH // max(map(len, seqs)))
            got = p3.answers(m, seqs, tokens)
            hit = ((got > 0) == (np.array(y) > 0)).astype(float)
            per = wa.by_pair(hit, np.array(group))
            acc = wa.stat(per)
            rec["forms"][form][name] = {
                "accuracy": acc,
                "meets_gate_bar": acc["interval"][0] >= 0.90,
                "favours_other_word": float(np.mean((got > 0) != (np.array(y) > 0)))
                if name == "copy"
                else float(np.mean((got > 0) == (np.array(y) > 0))),
                "accuracy_by_pair": [float(v) for v in per],
                "texts": len(seqs),
                "tokens": [min(map(len, seqs)), max(map(len, seqs))],
            }
            p1._say(form, name, round(acc["value"], 3), acc["interval"], "texts", len(seqs))
    rec["minutes"] = round((time.time() - t0) / 60, 1)
    p1._write(OUT / "part3b_pilot.json", rec)
    return 0


def gate1() -> int:
    """Gate 1 on the read half at a gap of 0 with the new form, once (D-481). The episodes are Part
    3's read half. The rule task decides: if it fails, Part 3b stops and Mamba-1.4B is recorded as
    unable to do the task (D-479 item 4), whatever the copy task gives."""
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, _ = screen(write=False)
    m = p3._model()
    rec: dict[str, Any] = {
        "decision": "D-481",
        "gap": 0,
        "bar": "lower end at or above 0.90",
        "tasks": {},
    }
    for name in p3.TASKS:
        rows = p3.read_half(tok, name, corpus)
        heads = {t: prefix(tok, name, t, examples, corpus) for t in p1.split(name)[0]}
        pairs = ta.task_pairs(name)
        seqs: list[list[int]] = []
        tokens: list[tuple[int, int]] = []
        keys: dict[tuple[Any, ...], int] = {}
        for r in rows:
            key = (r["template"], tuple(r["order"]), r["chosen"])
            if key not in keys:
                keys[key] = len(seqs)
                pair = pairs[r["pair"]]
                seqs.append(p3.sequence(tok, name, r, 0, heads))
                tokens.append((p3.first_token(tok, pair[0]), p3.first_token(tok, pair[1])))
        p3.BATCH = max(1, TOKENS_PER_BATCH // max(map(len, seqs)))
        diff = p3.answers(m, seqs, tokens)
        got = np.array([diff[keys[(r["template"], tuple(r["order"]), r["chosen"])]] for r in rows])
        y = np.array([1.0 if r["correct"] == pairs[r["pair"]][0] else -1.0 for r in rows])
        right = ((got > 0) == (y > 0)).astype(float)
        groups = np.array([r["pair"] for r in rows])
        per = wa.by_pair(right, groups)
        acc = wa.stat(per)
        rec["tasks"][name] = {
            "accuracy": acc,
            "passes": acc["interval"][0] >= 0.90,
            "distinct_prompts": len(seqs),
            "episodes": len(rows),
            "accuracy_by_pair": [float(v) for v in per],
            "prompt_tokens": [min(map(len, seqs)), max(map(len, seqs))],
        }
        p1._say(name, "accuracy", round(acc["value"], 3), acc["interval"], "prompts", len(seqs))
    rule_passes = rec["tasks"]["rule"]["passes"]
    rec["outcome"] = (
        "the rule task passes and Part 3b goes on"
        if rule_passes
        else "the rule task fails, Part 3b stops and Mamba-1.4B is unable to do the task (D-479)"
    )
    rec["minutes"] = round((time.time() - t0) / 60, 1)
    p1._write(OUT / "part3b_gate1.json", rec)
    p1._say(rec["outcome"], rec["minutes"])
    return 0


# --- gate 2 ------------------------------------------------------------------------------------

GAP = 64
LAYERS = 48
STEP_BATCH = 100


def _base(m: Any, ids: list[int]) -> Any:
    """The cache after one pass over a template's worked examples, for one row."""
    return m(input_ids=torch.tensor([ids], device=p3.dev), use_cache=True).cache_params


def _spread(base: Any, rows: int) -> Any:
    """A copy of a one-row cache for ``rows`` rows."""
    cache = copy.deepcopy(base)
    idx = torch.zeros(rows, dtype=torch.long, device=p3.dev)
    for layer in cache.layers:
        layer.reorder_cache(idx)
    return cache


def _suffix(tok: Any, row: dict[str, Any], gap: int) -> list[int]:
    """The episode after the worked examples, up to the last token of the gap."""
    ins = p3._instruction("rule", row["template"], tuple(row["order"]), row["chosen"])
    return p3._ids(tok, ins) + p3._ids(tok, "\n") + list(row["passage"][:gap])


@torch.no_grad()
def _walk(m: Any, cache: Any, ids: np.ndarray) -> tuple[torch.Tensor, torch.Tensor]:
    """One token at a time through ``ids`` (rows x tokens) from ``cache``. The residual stream
    after each of the 48 layers at the last token (rows x 48 x width) and the scores there."""
    for i in range(ids.shape[1]):
        last = i == ids.shape[1] - 1
        out = m(
            input_ids=torch.tensor(ids[:, i : i + 1], device=p3.dev),
            cache_params=cache,
            use_cache=True,
            output_hidden_states=last,
        )
    states = torch.stack(out.hidden_states[:LAYERS], 1)[:, :, -1].float().cpu()
    return states, out.logits[:, -1].float().cpu()


@torch.no_grad()
def steps_check() -> int:
    """The path gate 2 takes, a template's examples run once and the episode stepped one token at a
    time, against one pass over the whole text, on two episodes of each read-half template."""
    tok, corpus = p3._tok(), fillers.load_corpus()
    examples, _ = screen(write=False)
    rows = p3.read_half(tok, "rule", corpus)
    m = p3._model()
    rec: dict[str, Any] = {"decision": "D-482", "gap": GAP, "templates": {}}
    worst_logit, worst_state = 0.0, 0.0
    for t in p1.split("rule")[0]:
        head = prefix(tok, "rule", t, examples, corpus)
        mine = [r for r in rows if r["template"] == t][:2]
        ids = np.array([_suffix(tok, r, GAP) for r in mine])
        whole = torch.tensor([head + list(x) for x in ids], device=p3.dev)
        out = m(input_ids=whole, use_cache=False, output_hidden_states=True)
        h_one = torch.stack(out.hidden_states[:LAYERS], 1)[:, :, -1].float().cpu()
        l_one = out.logits[:, -1].float().cpu()
        h_step, l_step = _walk(m, _spread(_base(m, head), len(mine)), ids)
        d_logit = float((l_one - l_step).abs().max())
        d_state = float(((h_one - h_step).norm(dim=-1) / h_one.norm(dim=-1)).max())
        worst_logit, worst_state = max(worst_logit, d_logit), max(worst_state, d_state)
        rec["templates"][str(t)] = {"tokens": whole.shape[1], "logits": d_logit, "states": d_state}
        p1._say("template", t, "logits", d_logit, "states, relative", d_state)
    rec["largest_logit_difference"] = worst_logit
    rec["largest_relative_state_difference"] = worst_state
    rec["agree"] = worst_logit < 1e-3 and worst_state < 1e-3
    p1._write(OUT / "part3b_steps_check.json", rec)
    return 0


def crossfit(states: np.ndarray, y: np.ndarray, pair: np.ndarray, twin: np.ndarray) -> np.ndarray:
    """Each episode's reading at each layer (episodes x layers): its state's product with the
    difference between the mean states of its pair's two answers, scaled to length one, fitted on
    the pair's other twins, so that no reading uses its own episode's answer."""
    out = np.zeros(states.shape[:2])
    for p in np.unique(pair):
        rows = np.flatnonzero(pair == p)
        x, yy, tw = states[rows].astype(np.float64), y[rows], twin[rows]
        for t in np.unique(tw):
            held, kept = tw == t, tw != t
            d = x[kept & (yy > 0)].mean(0) - x[kept & (yy < 0)].mean(0)
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            out[rows[held]] = np.einsum("nld,ld->nl", x[held], d)
    return out


def labels(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    pairs = ta.task_pairs("rule")
    return {
        "y": np.array([1.0 if r["correct"] == pairs[r["pair"]][0] else -1.0 for r in rows]),
        "pair": np.array([r["pair"] for r in rows]),
        "cell": np.array([r["pair"] * 10 + r["template"] for r in rows]),
        "twin": np.array([r["twin"] for r in rows]),
    }


@torch.no_grad()
def gate2() -> int:
    """Gate 2 on the read half's 800 rule episodes: the coordinate at the last token of a gap of
    64, at each of the 48 layers, above the shuffle line and the planted bound."""
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    check = json.loads((OUT / "part3b_steps_check.json").read_text(encoding="utf-8"))
    if not check["agree"]:
        raise SystemExit("the stepped path does not agree with one pass, see the precisions")
    examples, _ = screen(write=False)
    rows = p3.read_half(tok, "rule", corpus)
    m = p3._model()
    states = np.zeros((len(rows), LAYERS, m.config.hidden_size), dtype=np.float32)
    for t in p1.split("rule")[0]:
        base = _base(m, prefix(tok, "rule", t, examples, corpus))
        mine = [i for i, r in enumerate(rows) if r["template"] == t]
        for k in range(0, len(mine), STEP_BATCH):
            part = mine[k : k + STEP_BATCH]
            ids = np.array([_suffix(tok, rows[i], GAP) for i in part])
            hidden, _ = _walk(m, _spread(base, len(part)), ids)
            states[part] = hidden.numpy()
            p1._say("template", t, "episodes", k + len(part), "of", len(mine))
    np.save(p3.DATA / "part3b_gate2_states.npy", states)
    lab = labels(rows)
    reading = crossfit(states, lab["y"], lab["pair"], lab["twin"])
    got = wa.read_layers(reading, lab["y"], lab["pair"], lab["cell"], lab["twin"], _rng(5))
    passing = [i + 1 for i, ok in enumerate(got["passes"]) if ok]
    rec: dict[str, Any] = {
        "decision": "D-482",
        "gap": GAP,
        "episodes": len(rows),
        "passes": bool(passing),
        "layers_passing": passing,
        "last_layer": {
            "share": got["share"][-1],
            "separation": got["separation"][-1],
            "bound": got["bound"][-1],
            "passes": got["passes"][-1],
        },
        "line": got["line"],
        "by_layer": {k: got[k] for k in ("share", "separation", "bound", "passes")},
        "found": got["found"],
        "separations": got["separations"],
        "minutes": round((time.time() - t0) / 60, 1),
    }
    p1._write(OUT / "part3b_gate2.json", rec)
    p1._say("gate 2", "passes" if passing else "fails", passing, rec["minutes"])
    return 0


# --- described after gate 2 was read -------------------------------------------------------------


@torch.no_grad()
def control() -> int:
    """An apparatus check written after gate 2 was read: the same readout one token after the cue,
    the line break that ends the instruction, where the cue should read at every layer."""
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, _ = screen(write=False)
    rows = p3.read_half(tok, "rule", corpus)
    m = p3._model()
    states = np.zeros((len(rows), LAYERS, m.config.hidden_size), dtype=np.float32)
    for t in p1.split("rule")[0]:
        base = _base(m, prefix(tok, "rule", t, examples, corpus))
        mine = [i for i, r in enumerate(rows) if r["template"] == t]
        for k in range(0, len(mine), STEP_BATCH):
            part = mine[k : k + STEP_BATCH]
            ids = np.array([_suffix(tok, rows[i], 0) for i in part])
            hidden, _ = _walk(m, _spread(base, len(part)), ids)
            states[part] = hidden.numpy()
    lab = labels(rows)
    reading = crossfit(states, lab["y"], lab["pair"], lab["twin"])
    got = wa.read_layers(reading, lab["y"], lab["pair"], lab["cell"], lab["twin"], _rng(5))
    rec = {
        "decision": "D-482",
        "what": "apparatus check after gate 2 was read, the readout one token after the cue",
        "layers_passing": int(sum(got["passes"])),
        "line": got["line"],
        "by_layer": {k: got[k] for k in ("share", "separation", "bound", "passes")},
        "minutes": round((time.time() - t0) / 60, 1),
    }
    p1._write(OUT / "part3b_gate2_control.json", rec)
    p1._say("control", rec["layers_passing"], "layers pass", rec["minutes"])
    return 0


def trace() -> int:
    """Described after gate 2 was read, from its saved states with no model run: for each twin,
    the state with the first word's answer less the state with the second's, at each layer. Its
    length beside the states' mean length, and the mean cosine between twins of one pair beside
    the mean cosine between twins of different pairs."""
    tok, corpus = p3._tok(), fillers.load_corpus()
    rows = p3.read_half(tok, "rule", corpus)
    lab = labels(rows)
    states = np.load(p3.DATA / "part3b_gate2_states.npy")
    y, pair, twin = lab["y"], lab["pair"], lab["twin"]
    diff, of = [], []
    for t in np.unique(twin):
        r = np.flatnonzero(twin == t)
        diff.append(states[r[y[r] > 0][0]].astype(np.float64) - states[r[y[r] < 0][0]])
        of.append(pair[r[0]])
    d, pr = np.array(diff), np.array(of)
    size = (np.linalg.norm(d, axis=2) / np.linalg.norm(states, axis=2).mean(0)).mean(0)
    u = d / np.linalg.norm(d, axis=2, keepdims=True)
    same = pr[:, None] == pr[None, :]
    np.fill_diagonal(same, False)
    other = pr[:, None] != pr[None, :]
    within, across = [], []
    for la in range(LAYERS):
        c = u[:, la] @ u[:, la].T
        within.append(float(c[same].mean()))
        across.append(float(c[other].mean()))
    rec = {
        "decision": "D-482",
        "what": "described after gate 2 was read, from its saved states",
        "change_over_length_by_layer": size.tolist(),
        "cosine_within_pair_by_layer": within,
        "cosine_across_pairs_by_layer": across,
    }
    p1._write(OUT / "part3b_gate2_trace.json", rec)
    return 0


@torch.no_grad()
def margin() -> int:
    """Described under D-483 item 3, deciding nothing: the margin at a gap of 64 on the read half's
    800 rule episodes, the share right less 0.5 with the t interval over the 20 pairs, beside its
    random line, the 95th percentile of the margin over 400 dealings of the answers within each
    pair and template. Above chance means the interval lies above zero, as the spec reads it."""
    tok, corpus, t0 = p3._tok(), fillers.load_corpus(), time.time()
    examples, _ = screen(write=False)
    rows = p3.read_half(tok, "rule", corpus)
    pairs = ta.task_pairs("rule")
    go = p3._ids(tok, p3.GO)
    m = p3._model()
    diff = np.zeros(len(rows))
    for t in p1.split("rule")[0]:
        base = _base(m, prefix(tok, "rule", t, examples, corpus))
        mine = [i for i, r in enumerate(rows) if r["template"] == t]
        for k in range(0, len(mine), STEP_BATCH):
            part = mine[k : k + STEP_BATCH]
            ids = np.array([_suffix(tok, rows[i], GAP) + go for i in part])
            _, scores = _walk(m, _spread(base, len(part)), ids)
            for j, i in enumerate(part):
                w = pairs[rows[i]["pair"]]
                first, second = p3.first_token(tok, w[0]), p3.first_token(tok, w[1])
                diff[i] = float(scores[j, first] - scores[j, second])
            p1._say("template", t, "episodes", k + len(part), "of", len(mine))
    lab = labels(rows)
    y, pair = lab["y"], lab["pair"]
    right = ((diff > 0) == (y > 0)).astype(float)
    got = wa.stat(wa.by_pair(right, pair) - 0.5)
    dealt = wa.dealt(y, lab["cell"], _rng(6), 400)
    null = ((diff[:, None] > 0) == (dealt > 0)).mean(0) - 0.5
    above = got["interval"][0] > 0
    rec = {
        "decision": "D-483",
        "what": "described after Part 3b stopped at gate 2, deciding nothing",
        "gap": GAP,
        "episodes": len(rows),
        "margin": got,
        "random_line": float(np.quantile(null, 0.95)),
        "above_chance": bool(above),
        "margin_by_pair": (wa.by_pair(right, pair) - 0.5).tolist(),
        "gate_1_accuracy_at_gap_0": 1.0,
        "proposal": (
            "the answers still follow the cue at 64, so the cue is held in a form the fitted "
            "coordinate does not read"
            if above
            else "the answers no longer follow the cue at 64, so Mamba-1.4B does not hold the cue "
            "across the gap"
        ),
        "minutes": round((time.time() - t0) / 60, 1),
    }
    np.save(p3.DATA / "part3b_margin64_scores.npy", diff)
    p1._write(OUT / "part3b_margin64.json", rec)
    p1._say("margin", got, "line", rec["random_line"], rec["minutes"])
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    steps = {
        "screen": lambda: (screen(), 0)[1],
        "pilot": pilot,
        "gate1": gate1,
        "steps_check": steps_check,
        "gate2": gate2,
        "control": control,
        "trace": trace,
        "margin": margin,
    }
    if len(a) == 1 and a[0] in steps:
        raise SystemExit(steps[a[0]]())
    raise SystemExit(str(__doc__))
