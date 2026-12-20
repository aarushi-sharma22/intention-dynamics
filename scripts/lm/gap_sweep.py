"""Gemma's gap sweep (D-431 item 2): the cue-blocked margin of the copy task at thirteen gaps, a
behavioural measurement on fresh episodes, with no gap state read.

    uv run python scripts/lm/gap_sweep.py time      # seconds a pass at three gaps, and the total
    uv run python scripts/lm/gap_sweep.py run       # every gap, resumable by gap
    uv run python scripts/lm/gap_sweep.py report    # margins, the half-way gaps and the case

The model is gemma-2-2b-it. The task is the copy task, the audit cell with Gemma's highest
undisturbed accuracy (copy at gap 16, 0.952). Each gap has 800 episodes, 40 for each of the 20
copy pairs, 20 twin pairs a pair, from a seed of their own, so none is an audit episode, which the
run checks against the audit's records before any pass. The block is the audit's sample window: the
first min(8, gap) gap tokens read the cue word and its separator, and every later position, the
answer included, is kept from them. Below a gap of 8 the window is the whole gap, so the block is
the audit's block after the gap. At gap 0 it keeps every position after the cue's separator from
the cue word and the separator, so gap 0 is the floor control, reported on its own. The half-way
gap is measured from the gap-1 margin, and again from the largest margin over gaps 1 to 256
(D-432 item 1). The three cases are read at gap 1, and the report opens with gap 0: near zero the
block holds, well above zero it leaks (D-433).
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

from intention.lm import existence as ex
from intention.lm import fillers, instrument, models, task

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta

MODEL = "gemma-2-2b"
TASK = "copy"
GAPS = (0, 1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 128, 256)
WINDOW = ta.WINDOW
PER_PAIR = 40
SEED = 20261214
BOOT = 2000
BOOT_SEED = 20261215
FLOOR = 0.10  # the 10-point margin of the selection rule
DATA = ta.REPO / "data" / "lm_gap_sweep" / MODEL
OUT = ta.REPO / "reports" / "lm" / "gap_sweep"


def window(gap: int) -> int:
    """The window is 8 gap tokens at gaps of 8 or more and the whole gap below 8 (D-431, 2.4)."""
    return min(WINDOW, gap)


def episodes(tok: Any, frm: task.Frame, gap: int, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    """The copy task's 800 episodes at this gap, drawn as the audit draws its copy cells but with
    PER_PAIR episodes a pair and a seed of their own."""
    rng = np.random.default_rng([SEED, sum(map(ord, MODEL)), gap])
    temps_all = ta.templates(TASK)
    out: list[dict[str, Any]] = []
    for p_i, pair in enumerate(ta.task_pairs(TASK)):
        temps = rng.permutation(np.resize(np.arange(len(temps_all)), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if k % 2 == 0 else (pair[1], pair[0])
            fill = fillers.filler("transcript", tok, gap, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                ep = task.build(tok, frm, template=temps_all[t], template_index=t, pair=pair,
                                order=order, chosen=chosen, filler_ids=fill,
                                kind="transcript")  # fmt: skip
                out.append({"ep": ep, "pair": p_i, "twin": p_i * 100 + k, "correct": chosen,
                            "word": ta.cue_word_span(tok, ep, temps_all[t])})  # fmt: skip
    return out


def mask(ep: task.Episode, word: tuple[int, int], gap: int, dtype: torch.dtype,
         device: torch.device) -> torch.Tensor:  # fmt: skip
    """Every position from the window's end on is kept from the cue word and its separator."""
    causal = instrument.causal_mask(len(ep.ids), dtype, device)
    keys = [word, (ep.cue[1], ep.gap[0])]
    return ta._block(causal, np.arange(ep.gap[0] + window(gap), len(ep.ids)), keys)


def _setup() -> tuple[Any, task.Frame, fillers.Corpus]:
    m = models.load(MODEL)
    frm = task.frame(m.tokenizer, sorted({w for p in ta.task_pairs(TASK) for w in p}))
    return m, frm, fillers.load_corpus()


def _fresh(rows: list[dict[str, Any]], gap: int) -> None:
    """Refuses a gap whose episodes include an audit episode of the same gap."""
    path = ta.DATA / MODEL / f"{TASK}_{gap}.npz"
    if not path.exists():
        return
    seen = {str(s) for s in np.load(path)["sha256"]}
    both = seen.intersection(ta._digest(rows))
    if both:
        raise SystemExit(f"gap {gap}: {len(both)} episodes are audit episodes")


def _gap(m: Any, frm: task.Frame, rows: list[dict[str, Any]], gap: int) -> dict[str, np.ndarray]:
    dtype, dev = next(m.parameters()).dtype, instrument.device_of(m)
    diff, top, logp = (np.zeros(len(rows)) for _ in range(3))
    for i, r in enumerate(rows):
        mk = mask(r["ep"], r["word"], gap, dtype, dev)
        diff[i], t, logp[i] = ta.read_answer(m, frm, r["ep"], r["correct"], mk)
        top[i] = float(t)
    return {"diff": diff, "top": top, "logp": logp}


def run() -> int:
    t0 = time.time()
    m, frm, corpus = _setup()
    DATA.mkdir(parents=True, exist_ok=True)
    for gap in GAPS:
        path = DATA / f"gap_{gap}.npz"
        if path.exists():
            continue
        rows = episodes(m.tokenizer, frm, gap, corpus)
        _fresh(rows, gap)
        got = _gap(m, frm, rows, gap)
        first = np.array([r["correct"] == r["ep"].pair[0] for r in rows])
        np.savez(path, diff=got["diff"], top=got["top"], logp=got["logp"], first=first,
                 window=window(gap), word=np.array([r["word"] for r in rows]),
                 pair=np.array([r["pair"] for r in rows]),
                 twin=np.array([r["twin"] for r in rows]),
                 sha256=np.array(ta._digest(rows)))  # fmt: skip
        print(MODEL, "gap", gap, "window", window(gap), round(time.time() - t0), "s", flush=True)
    del m
    gc.collect()
    return 0


def timing() -> int:
    """Seconds a pass at gaps 0, 64 and 256 from 4 episodes each, and the run's total from a line
    through them, by gap, over every gap's 800 episodes."""
    m, frm, corpus = _setup()
    secs = {}
    for gap in (0, 64, 256):
        rows = episodes(m.tokenizer, frm, gap, corpus)[:4]
        _gap(m, frm, rows[:1], gap)
        t0 = time.time()
        _gap(m, frm, rows, gap)
        secs[gap] = (time.time() - t0) / len(rows)
        print(MODEL, "gap", gap, round(secs[gap], 3), "s a pass", flush=True)
    slope = (secs[256] - secs[0]) / 256
    total = sum(len(ta.task_pairs(TASK)) * PER_PAIR * (secs[0] + slope * g) for g in GAPS)
    print(MODEL, "estimate", round(total / 60, 1), "min for", len(GAPS), "gaps", flush=True)
    return 0


def _margins(correct: dict[int, np.ndarray], pairs_ix: dict[int, np.ndarray]) -> dict[int, Any]:
    return {g: {"value": float(correct[g].mean() - 0.5),
                "t_interval": [x - 0.5 for x in ex.pair_t_interval(correct[g], pairs_ix[g])]}
            for g in GAPS}  # fmt: skip


CURVE = GAPS[1:]  # from gap 1 on the window rule is the same at every gap (D-432 item 1)


def half_way(values: dict[int, float], ref_gap: int) -> int | None:
    """The first gap after ``ref_gap`` at which the margin is at or below half its value there,
    None if it never falls that far within 256 or the reference margin is not above zero."""
    ref = values[ref_gap]
    if ref <= 0:
        return None
    return next((g for g in CURVE if g > ref_gap and values[g] <= ref / 2), None)


def peak(values: dict[int, float]) -> int:
    """The gap from 1 to 256 with the largest margin, the smallest such gap on a tie."""
    return max(CURVE, key=lambda g: (values[g], -g))


def case(values: dict[int, float]) -> str:
    """D-431 item 2.7's three cases, read at gap 1, since gap 0 is the floor control (D-433)."""
    if values[1] < FLOOR:
        return "one: the margin at gap 1 is under 10 points, so the block costs the task"
    below = next((g for g in CURVE if values[g] < FLOOR), None)
    if below is not None and below <= 4:
        return (
            f"two: the margin falls below 10 points by gap {below}, so nothing is held past a "
            "few tokens"
        )
    return "three: the margin falls more slowly, and the half-way gap is Gemma's decay length"


def floor_control(margin: dict[str, Any]) -> dict[str, Any]:
    """Gap 0, read before anything else (D-433): the block leaks if the margin there is above zero
    with its t interval's lower end above zero, and otherwise it holds."""
    leaks = margin["t_interval"][0] > 0
    return {
        "margin": margin,
        "block": "leaks" if leaks else "holds",
        "note": "no position after the cue's separator can read the cue word or the separator, "
        "so the margin here should be zero",
    }


def _interval(found: list[int]) -> list[int] | None:
    if not found:
        return None
    return [
        int(np.percentile(found, 2.5, method="lower")),
        int(np.percentile(found, 97.5, method="higher")),
    ]


def report() -> int:
    correct, pairs_ix = {}, {}
    for gap in GAPS:
        rec = np.load(DATA / f"gap_{gap}.npz")
        correct[gap] = np.asarray((rec["diff"] > 0) == rec["first"], dtype=float)
        pairs_ix[gap] = rec["pair"]
    margins = _margins(correct, pairs_ix)
    floor = floor_control(margins[0])
    point = {g: margins[g]["value"] for g in GAPS}
    rng = np.random.default_rng(BOOT_SEED)
    from_one, from_peak = [], []
    for _ in range(BOOT):
        vals = {g: float(correct[g][rng.integers(0, len(correct[g]), len(correct[g]))].mean() - 0.5)
                for g in GAPS}  # fmt: skip
        from_one.append(half_way(vals, 1))
        from_peak.append(half_way(vals, peak(vals)))
    one = [b for b in from_one if b is not None]
    top = [b for b in from_peak if b is not None]
    hw1, top_gap = half_way(point, 1), peak(point)
    hwp = half_way(point, top_gap)
    rec_out = {
        "floor_control_gap_0": floor,
        "decision": "D-431 item 2, D-432 item 1, D-433", "model": MODEL, "task": TASK,
        "gaps": list(GAPS), "windows": {g: window(g) for g in GAPS},
        "episodes_a_gap": len(correct[GAPS[0]]), "seed": SEED, "margins": margins,
        "half_way_from_gap_1": {
            "gap": hw1, "interval": _interval(one), "draws_without": BOOT - len(one)},
        "largest_margin_gap": top_gap,
        "largest_margin_at_gap_1": top_gap == 1,
        "half_way_from_largest": {
            "gap": hwp, "interval": _interval(top), "draws_without": BOOT - len(top)},
        "the_two_agree": hw1 == hwp,
        "bootstrap": {"draws": BOOT, "seed": BOOT_SEED, "over": "episodes, within each gap"},
        "case": case(point),
    }  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sweep.json").write_text(json.dumps(rec_out, indent=1) + "\n", encoding="utf-8")
    print(f"floor control, gap 0: margin {point[0]:.3f}, the block {floor['block']}")
    for g in GAPS:
        lo, hi = margins[g]["t_interval"]
        print(f"gap {g:>3} window {window(g)} margin {point[g]:.3f} ({lo:.3f} to {hi:.3f})")
    print("half-way from gap 1", hw1, _interval(one), "from the largest margin at gap", top_gap,
          hwp, _interval(top), "agree", hw1 == hwp, "case", rec_out["case"])  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "time":
        return timing()
    if cmd == "run":
        return run()
    if cmd == "report":
        return report()
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
