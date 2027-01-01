"""Part 4 of the wait-axes spec on Huginn, tomg-group-umd/huginn-0125 (D-489): one block applied
again and again in depth.

Steps:
    check     size, memory and time on the Mac, the first gate of Part 4, before anything else
    driver    the model run part by part with masks, against its own forward, on the same text
    episodes  both halves of the rule task, built and declared before any pass (D-491 item 2)
    estimate  the time of gates 2 and 3 on the read half's prompts, no score read (D-490 item 3)
    gate2     accuracy after 32 iterations with the cue in view, on the read half
    plain     after a failed gate 2, the model with no mask on 160 episodes, as description

The model runs with the code of its own repository, read and pinned to REVISION before it ran. The
check and the driver use a counting sequence of digits as their text. Only the read half is loaded.
The held-out half is built and written once, with its hash, and nothing here opens it. The
precisions are in `docs/lm/2026-12-19_part4_precisions.md`.
"""

from __future__ import annotations

import hashlib
import json
import os
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import PreTrainedTokenizerFast
from transformers.dynamic_module_utils import get_class_from_dynamic_module

from intention.lm import fillers, task
from intention.lm import huginn as hg
from intention.lm import wait_axes as wa

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part1 as p1

REPO = "tomg-group-umd/huginn-0125"
REVISION = "bb6621b65e90b6a4b9b29ef88dc83866d450470c"  # pragma: allowlist secret
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "lm" / "wait_axes"
DATA = ROOT / "data" / "lm_wait_axes" / "part4"
DECLARED = ROOT / "prereg" / "lm_wait_axes_part4.json"
PRECISIONS = "docs/lm/2026-12-19_part4_precisions.md"
TASK, SEED, GAP, PER_PAIR, HELD_SEED, BATCH = "rule", 20261221, 16, 80, 1_000_000, 8
GATE2_STEPS, GATE2_BAR = 32, ta.GATE_AT
#: The six spellings of Part 1. A pair is scored on those that are one token for both words.
FORMS = (
    ("lower", lambda w: w),
    ("capitalised", str.capitalize),
    ("upper", str.upper),
    ("space lower", lambda w: " " + w),
    ("space capitalised", lambda w: " " + w.capitalize()),
    ("space upper", lambda w: " " + w.upper()),
)
TEXT = " ".join(str(n) for n in range(1, 200))
LENGTH = 64
STEPS = (32, 64)
BATCHES = (1, 8)


def load_tokenizer() -> Any:
    """The tokenizer by its standard class, which its configuration names (D-490 item 1)."""
    return PreTrainedTokenizerFast.from_pretrained(REPO, revision=REVISION, token=False)


def load() -> tuple[Any, Any, dict[str, Any]]:
    """The model in 16 bits on the Mac's GPU, from the pinned revision, offline.

    The repository's code declares its tied weights as a list, the form of transformers 4.44.
    Transformers 5 reads a mapping, so the class is given the same tie in that form before it
    loads. The repository's file is not changed. Missing and unexpected weights are returned.
    The tokenizer is loaded by its standard class, which its configuration names (D-490 item 1).
    """
    tok = load_tokenizer()
    cls: Any = get_class_from_dynamic_module(
        "raven_modeling_minimal.RavenForCausalLM", REPO, revision=REVISION, token=False
    )
    cls._tied_weights_keys = {"lm_head.weight": "transformer.wte.weight"}
    model, info = cls.from_pretrained(
        REPO, revision=REVISION, token=False, dtype=torch.bfloat16, output_loading_info=True
    )
    tied = model.lm_head.weight.data_ptr() == model.transformer.wte.weight.data_ptr()
    loading = {k: sorted(map(str, v)) for k, v in info.items()} | {"head_tied_to_embedding": tied}
    return tok, model.to("mps").eval(), loading


def _screened() -> None:
    """Stops if the text holds a held-out word. Only the count is ever shown."""
    words = {w.strip(".,").lower() for w in TEXT.split()}
    if words & {w.lower() for w in ta._held_out_words()}:
        raise SystemExit("the text holds a held-out word")


def _ids(tok: Any) -> torch.Tensor:
    """The text, cut to LENGTH tokens."""
    ids: list[int] = []
    while len(ids) < LENGTH:
        ids += tok(TEXT + " ", add_special_tokens=False)["input_ids"]
    return torch.tensor([ids[:LENGTH]])


def _rss_gb() -> float:
    """Peak resident memory of this process so far, in GB (macOS reports bytes)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9


def _pass(model: Any, ids: torch.Tensor, steps: int, seed: int, scale: float = 1.0) -> torch.Tensor:
    """One forward pass at a number of iterations, seeded, returning the last position's logits."""
    torch.manual_seed(seed)
    with torch.no_grad():
        out = model(input_ids=ids.to("mps"), num_steps=steps, init_scale=scale)
    last: torch.Tensor = out.logits[:, -1].float().cpu()
    return last


def check() -> dict[str, Any]:
    """Size, memory and time, and whether the starting state of the block changes the output."""
    snap = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    shards = sorted(
        (snap / "hub" / "models--tomg-group-umd--huginn-0125" / "snapshots" / REVISION).glob(
            "*.safetensors"
        )
    )
    _screened()
    t0 = time.time()
    tok, model, loading = load()
    torch.mps.synchronize()
    out: dict[str, Any] = {
        "repo": REPO,
        "revision": REVISION,
        "disk_bytes": sum(p.stat().st_size for p in shards),
        "parameters": sum(p.numel() for p in model.parameters()),
        "load_s": round(time.time() - t0, 1),
        "loading": loading,
        "gpu_gb_after_load": round(torch.mps.driver_allocated_memory() / 1e9, 2),
        "config": {
            k: getattr(model.config, k)
            for k in (
                "n_layers_in_prelude",
                "n_layers_in_recurrent_block",
                "n_layers_in_coda",
                "mean_recurrence",
                "n_embd",
                "test_time_noise",
                "state_init",
            )
        },
        "length": LENGTH,
    }
    ids = _ids(tok)
    _pass(model, ids, 4, 0)
    times: dict[str, float] = {}
    for b in BATCHES:
        batch = ids.repeat(b, 1)
        for n in STEPS:
            torch.mps.synchronize()
            t = time.time()
            _pass(model, batch, n, 0)
            torch.mps.synchronize()
            times[f"batch {b}, {n} iterations"] = round(time.time() - t, 2)
    out["seconds_per_pass"] = times
    out["seconds_per_episode_at_64"] = round(
        times[f"batch {BATCHES[-1]}, 64 iterations"] / BATCHES[-1], 2
    )
    same = {}
    for n in STEPS:
        a, b2 = _pass(model, ids, n, 1), _pass(model, ids, n, 1)
        c = _pass(model, ids, n, 2)
        z = _pass(model, ids, n, 1, scale=0.0)
        same[str(n)] = {
            "same_seed_max_difference": float((a - b2).abs().max()),
            "two_seeds_max_difference": float((a - c).abs().max()),
            "zero_start_against_seed_1": float((a - z).abs().max()),
            "logit_spread": float(a.std()),
            "same_top_token_two_seeds": bool(a.argmax() == c.argmax()),
        }
    out["starting_state"] = same
    out["gpu_gb_peak"] = round(torch.mps.driver_allocated_memory() / 1e9, 2)
    out["process_peak_gb"] = round(_rss_gb(), 2)
    out["wall_s"] = round(time.time() - t0, 1)
    return out


def _most(a: torch.Tensor, b: torch.Tensor) -> float:
    return float((a - b).abs().max())


def driver() -> dict[str, Any]:
    """The part by part run against the repository's forward, on the digit text. The cue is a
    stand-in span of three positions, changed to other digits where the test needs it."""
    _screened()
    t0 = time.time()
    tok, model, _ = load()
    hg.dense_attention(model)
    dev = torch.device("mps")
    text = _ids(tok)[0]
    width, short, cue = LENGTH, LENGTH - 5, (20, 23)
    other = text.clone()
    other[cue[0] : cue[1]] = text[cue[0] + 30 : cue[1] + 30]
    if torch.equal(other[cue[0] : cue[1]], text[cue[0] : cue[1]]):
        raise SystemExit("the changed cue is the same")
    pad = int(model.config.pad_token_id)

    def batch(rows: list[torch.Tensor]) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        ids = torch.full((len(rows), width), pad, dtype=torch.long)
        for i, r in enumerate(rows):
            ids[i, : len(r)] = r
        slot = torch.tensor([len(r) - 1 for r in rows])
        span = torch.tensor([cue] * len(rows))
        return ids.to(dev), slot.to(dev), span.to(dev)

    def go(rows: list[torch.Tensor], seeds: list[int], reads: tuple[int, ...], arm: str,
           cut_from: int = hg.OPEN_STEPS) -> dict[int, torch.Tensor]:  # fmt: skip
        ids, slot, span = batch(rows)
        st = hg.start(model, [len(r) for r in rows], seeds, width)
        m = hg.masks(slot, span, width) if arm != "none" else {"prelude": None, "cut": None}
        if arm == "causal":
            m = hg.masks(slot, torch.full_like(span, width), width)
        return hg.run(model, ids, slot, st, reads, prelude=m["prelude"],
                      block=lambda k: m["cut"] if k >= cut_from else None,
                      coda=lambda n: m["cut"] if n > cut_from else None)["scores"]  # fmt: skip

    out: dict[str, Any] = {"repo": REPO, "revision": REVISION, "length": width, "cue": list(cue)}
    st = hg.start(model, [width], [1], width)
    with torch.no_grad():
        ref = model(input_ids=text[None].to(dev), input_states=st.to(dev), num_steps=32)
    ref_last = ref.logits[:, -1].float().cpu()
    plain = go([text], [1], (32,), "none")[32]
    causal = go([text], [1], (32,), "causal", cut_from=0)[32]
    alone = go([text[:short]], [2], (20, 32), "masked")
    padded = go([text[:short], text], [2, 1], (20, 32), "masked")
    deep = go([text], [1], (32, 64), "masked")
    never = [go([t], [1], (20,), "masked", cut_from=0)[20] for t in (text, other)]
    seen = [go([t], [1], (20,), "masked")[20] for t in (text, other)]
    out["max_difference"] = {
        "forward_against_driver_no_mask": _most(ref_last, plain),
        "causal_dense_mask_against_no_mask": _most(plain, causal),
        "alone_against_padded_in_a_batch_at_20": _most(alone[20], padded[20][:1]),
        "alone_against_padded_in_a_batch_at_32": _most(alone[32], padded[32][:1]),
        "read_at_32_in_a_run_to_64_against_a_run_to_32": _most(
            deep[32], go([text], [1], (32,), "masked")[32]
        ),
        "cue_changed_never_read_by_the_slot": _most(never[0], never[1]),
        "cue_changed_read_for_16_iterations": _most(seen[0], seen[1]),
    }
    out["logit_spread"] = float(plain.std())
    times = {}
    rows = [text] * 8
    for arm in ("none", "masked"):
        for n in STEPS:
            torch.mps.synchronize()
            t = time.time()
            go(rows, list(range(8)), (n,), arm)
            torch.mps.synchronize()
            times[f"{arm}, batch 8, {n} iterations, per episode"] = round((time.time() - t) / 8, 2)
    out["seconds"] = times
    out["gpu_gb_peak"] = round(torch.mps.driver_allocated_memory() / 1e9, 2)
    out["wall_s"] = round(time.time() - t0, 1)
    return out


# --- the episodes --------------------------------------------------------------------------------


def _tokens(tok: Any, text: str) -> list[int]:
    return list(tok(text, add_special_tokens=False)["input_ids"])


def frame(tok: Any) -> tuple[task.Frame, dict[str, list[str]]]:
    """Huginn's chat template around the message, and each word's scored tokens: a pair is scored
    on the spellings that are one token for both its words after the blank line (D-491 item 1)."""
    text = tok.apply_chat_template(
        [{"role": "user", "content": task.MARK}], tokenize=False, add_generation_prompt=True
    )
    if text.count(task.MARK) != 1:
        raise SystemExit("the chat template does not hold the message once")
    pre, post = text.split(task.MARK)
    base = _tokens(tok, text)

    def one(form: str) -> int | None:
        got = _tokens(tok, text + form)
        return got[-1] if got[: len(base)] == base and len(got) == len(base) + 1 else None

    words: dict[str, list[int]] = {}
    kept: dict[str, list[str]] = {}
    for a, b in ta.task_pairs(TASK):
        names = []
        for name, spell in FORMS:
            x, y = one(spell(a)), one(spell(b))
            if x is not None and y is not None and x != y:
                names.append(name)
                words.setdefault(a, []).append(x)
                words.setdefault(b, []).append(y)
        if not names:
            raise SystemExit(f"no spelling of {a} and {b} is one token for both")
        kept[f"{a} {b}"] = names
    scored = {w: tuple(dict.fromkeys(v)) for w, v in words.items()}
    return task.Frame(tuple(_tokens(tok, pre)), tuple(_tokens(tok, post)), scored), kept


def build(tok: Any, frm: task.Frame, half: int, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """A half's 1,600 episodes, as in Part 1: for each pair 40 twins, each a template and a passage
    of 16 tokens, with each word as the cue. Each episode's seed is its number in the half, with
    HELD_SEED added in the held-out half."""
    rng = np.random.default_rng([SEED, 1, half])
    temps_all, use = ta.templates(TASK), p1.split(TASK)[half]
    out: list[dict[str, Any]] = []
    for p_i, pair in enumerate(ta.task_pairs(TASK)):
        temps = rng.permutation(np.resize(np.asarray(use), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                ep = task.build(tok, frm, template=temps_all[t], template_index=t, pair=pair,
                                order=pair, chosen=chosen, filler_ids=fill,
                                kind="transcript")  # fmt: skip
                word = ta.cue_word_span(tok, ep, temps_all[t])
                if word[1] != ep.cue[1]:
                    raise SystemExit("the cue word is not the last token of the instruction")
                out.append({"ids": list(ep.ids), "word": list(word), "pair": p_i,
                            "twin": p_i * 100 + k, "template": t, "chosen": chosen,
                            "correct": ep.other, "seed": len(out) + half * HELD_SEED})  # fmt: skip
    return out


def fingerprint(rows: list[dict[str, Any]]) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def episodes() -> dict[str, Any]:
    tok, corpus = load_tokenizer(), fillers.load_corpus()
    frm, kept = frame(tok)
    halves = [build(tok, frm, half, corpus) for half in (0, 1)]
    lengths = [len(r["ids"]) for r in halves[0]]
    rec: dict[str, Any] = {
        "decision": "D-489, D-490, D-491",
        "model": REPO,
        "revision": REVISION,
        "precisions": PRECISIONS,
        "task": TASK,
        "seed": SEED,
        "gap": GAP,
        "scored_spellings": kept,
        "earlier_runs": "no earlier run used this tokenizer, so no episode can "
        "match one of theirs token for token",
        "read": {
            "templates": p1.split(TASK)[0],
            "episodes": len(halves[0]),
            "fingerprint": fingerprint(halves[0]),
            "prompt_tokens": [min(lengths), max(lengths)],
        },
        "held_out": {
            "templates": p1.split(TASK)[1],
            "episodes": len(halves[1]),
            "fingerprint": fingerprint(halves[1]),
        },
    }
    if DECLARED.exists():
        old = json.loads(DECLARED.read_text(encoding="utf-8"))
        if any(old[k] != rec[k] for k in ("read", "held_out", "scored_spellings")):
            raise SystemExit("the episodes are not the declared ones")
        return {"matches_the_declared_episodes": True}
    path = DATA / "held_out.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(halves[1], sort_keys=True), encoding="utf-8")
    rec["held_out_file"] = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    DECLARED.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return rec


def read_half() -> tuple[Any, task.Frame, list[dict[str, Any]]]:
    tok, corpus = load_tokenizer(), fillers.load_corpus()
    frm, _ = frame(tok)
    rows = build(tok, frm, 0, corpus)
    want = json.loads(DECLARED.read_text(encoding="utf-8"))["read"]["fingerprint"]
    if fingerprint(rows) != want:
        raise SystemExit("the read half is not the declared one")
    return tok, frm, rows


def batches(rows: list[dict[str, Any]]) -> list[list[int]]:
    """Batches of BATCH episodes of near lengths, in a fixed order."""
    order = sorted(range(len(rows)), key=lambda i: (len(rows[i]["ids"]), i))
    return [order[k : k + BATCH] for k in range(0, len(order), BATCH)]


def passes(model: Any, rows: list[dict[str, Any]], part: list[int], reads: tuple[int, ...], *,
           arm: str, keep: tuple[int, ...] = ()) -> dict[str, dict[int, torch.Tensor]]:  # fmt: skip
    """One batch in an arm: "open" has the first layers masked and the block and the last layers
    causal throughout. "cut" adds the slot's cut from the 17th iteration on. "plain" has no mask."""
    dev = torch.device("mps")
    width = max(len(rows[i]["ids"]) for i in part)
    ids = torch.full((len(part), width), int(model.config.pad_token_id), dtype=torch.long)
    for j, i in enumerate(part):
        ids[j, : len(rows[i]["ids"])] = torch.tensor(rows[i]["ids"])
    slot = torch.tensor([len(rows[i]["ids"]) - 1 for i in part], device=dev)
    span = torch.tensor([rows[i]["word"] for i in part], device=dev)
    m = hg.masks(slot, span, width)
    state = hg.start(model, [len(rows[i]["ids"]) for i in part], [rows[i]["seed"] for i in part],
                     width)  # fmt: skip
    cut = m["cut"] if arm == "cut" else None
    prelude = None if arm == "plain" else m["prelude"]
    return hg.run(model, ids.to(dev), slot, state, reads, prelude=prelude,
                  block=lambda k: cut if k >= hg.OPEN_STEPS else None,
                  coda=lambda n: cut if n > hg.OPEN_STEPS else None, keep=keep)  # fmt: skip


def estimate() -> dict[str, Any]:
    """Times a sample of the read half's batches in gate 2's arm and in gate 3's arm to 64
    iterations, spread over the lengths. No score is read."""
    _, _, rows = read_half()
    _, model, _ = load()
    hg.dense_attention(model)
    all_b = batches(rows)
    sample = all_b[:: max(1, len(all_b) // 8)][:8]
    passes(model, rows, sample[0], (4,), arm="open")
    out: dict[str, Any] = {"decision": "D-490 item 3, D-491 item 4", "batches_timed": len(sample)}
    for name, reads, arm, keep in (
        ("gate 2", (GATE2_STEPS,), "open", ()),
        ("gate 3 to 64", (20, 24, 32, 48, 64), "cut", (16, 17, 20, 24, 32, 48, 64)),
    ):
        torch.mps.synchronize()
        t = time.time()
        for part in sample:
            passes(model, rows, part, reads, arm=arm, keep=keep)
        torch.mps.synchronize()
        per = (time.time() - t) / sum(len(p) for p in sample)
        out[name] = {"seconds_per_episode": round(per, 2),
                     "hours_for_the_read_half": round(per * len(rows) / 3600, 2)}  # fmt: skip
    return out


def gate2() -> dict[str, Any]:
    """Accuracy after 32 iterations with the cue in view. Done batches are kept in a partial file
    so that a stopped run starts again where it stopped."""
    _, frm, rows = read_half()
    _, model, _ = load()
    hg.dense_attention(model)
    t0 = time.time()
    partial = DATA / "gate2_partial.npz"
    diff = np.full(len(rows), np.nan)
    if partial.exists():
        diff = np.load(partial)["diff"]
    all_b = batches(rows)
    for k, part in enumerate(all_b):
        if not np.isnan(diff[part]).any():
            continue
        logits = passes(model, rows, part, (GATE2_STEPS,), arm="open")["scores"][GATE2_STEPS]
        for j, i in enumerate(part):
            a, b = ta.task_pairs(TASK)[rows[i]["pair"]]
            diff[i] = float(wa.difference(logits[j : j + 1], frm.words[a], frm.words[b])[0])
        if k % 20 == 19 or k == len(all_b) - 1:
            np.savez(partial, diff=diff)
            print(time.strftime("%H:%M:%S"), "batch", k + 1, "of", len(all_b), flush=True)
    pair = np.array([r["pair"] for r in rows])
    first = np.array([r["correct"] == ta.task_pairs(TASK)[r["pair"]][0] for r in rows])
    right = ((diff > 0) == first).astype(float)
    acc = wa.stat(wa.by_pair(right, pair))
    np.savez(DATA / "gate2.npz", diff=diff, right=right, pair=pair)
    return {
        "decision": "D-490 item 3, D-491 items 2 and 4",
        "iterations": GATE2_STEPS,
        "episodes": len(rows),
        "accuracy": acc,
        "passes": acc["interval"][0] >= GATE2_BAR,
        "bar": "lower end at or above 0.90",
        "wall_s": round(time.time() - t0, 1),
    }


def plain() -> dict[str, Any]:
    """After a failed gate 2, the model with no mask on the first four twins of each pair, 160
    episodes, as description (D-491 item 2), beside the masked arm's answers on the same episodes.
    The top word at the slot is counted as the cue, the answer or another token, never shown."""
    _, frm, rows = read_half()
    _, model, _ = load()
    hg.dense_attention(model)
    t0 = time.time()
    idx = [i for i, r in enumerate(rows) if r["twin"] % 100 < 4]
    sub = [rows[i] for i in idx]
    diff = np.full(len(sub), np.nan)
    top = {"cue": 0, "answer": 0, "other": 0}
    for part in batches(sub):
        logits = passes(model, sub, part, (GATE2_STEPS,), arm="plain")["scores"][GATE2_STEPS]
        for j, i in enumerate(part):
            a, b = ta.task_pairs(TASK)[sub[i]["pair"]]
            diff[i] = float(wa.difference(logits[j : j + 1], frm.words[a], frm.words[b])[0])
            best = int(logits[j].argmax())
            kind = "cue" if best in frm.words[sub[i]["chosen"]] else "other"
            top["answer" if best in frm.words[sub[i]["correct"]] else kind] += 1
    pair = np.array([r["pair"] for r in sub])
    first = np.array([r["correct"] == ta.task_pairs(TASK)[r["pair"]][0] for r in sub])
    right = ((diff > 0) == first).astype(float)
    masked = np.load(DATA / "gate2.npz")["right"][idx]
    return {
        "decision": "D-491 item 2, description only",
        "iterations": GATE2_STEPS,
        "episodes": len(sub),
        "accuracy_no_mask": wa.stat(wa.by_pair(right, pair)),
        "accuracy_masked_first_layers_same_episodes": wa.stat(wa.by_pair(masked, pair)),
        "top_token_at_the_slot_no_mask": top,
        "wall_s": round(time.time() - t0, 1),
    }


def main() -> None:
    step = sys.argv[1]
    steps = {"check": check, "driver": driver, "episodes": episodes, "estimate": estimate,
             "gate2": gate2, "plain": plain}  # fmt: skip
    if step not in steps:
        raise SystemExit(f"unknown step {step}")
    out = steps[step]()
    if step != "episodes":  # its record is the declaration in prereg
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"part4_{step}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
