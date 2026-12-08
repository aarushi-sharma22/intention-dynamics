"""S1 of the smoke test (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-288 and D-289): accuracy
against the gap, by filler kind and lure density, with the cue available, on the two local models.

Gap by gap from the shortest. Each cell has 400 episodes, twins included as their own episodes,
drawn from the development pairs and templates by the checks' own builder. At a gap of 0 there is no
filler, at 16 tokens the neutral prose and the transcript, and from 64 tokens up the two lure
densities as well, as the spec places the lures. A cell where fewer than 80% of episodes have one of
the two words as the top token is flagged, and its accuracy is not read. Intervals are over 1,000
resamples of episodes within families, a family being a choice pair, and over resampled families.

D-289 and D-290 set the main number and the gap the later readings use. The main number is each
cell's drop from that model's own gap-0 accuracy, with its intervals. D-289's regime, each model's
shortest gap falling at least 10 points below its gap-0 accuracy in one filler, is recorded and not
used. By D-290, S2 to S8 run at one shared gap on the transcript filler: 64 if both models' drops
there have intervals over resampled families that exclude zero, and otherwise 256, with 1,024
beside it. Every gap asked for runs, and accuracy is broken down by cue order, by pair and by
template at every gap, the cue-order bias also gathered by gap. The gap-0 errors are properties of
the task, and no template or pair is dropped.

    uv run python scripts/lm/smoke_s1.py GAP [GAP ...]
    uv run python scripts/lm/smoke_s1.py --summary

Adds each gap's episodes to `reports/lm/smoke/s1_episodes.jsonl.gz` and rebuilds
`reports/lm/smoke/s1.json` from every episode run so far.
"""

from __future__ import annotations

import gc
import gzip
import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_checks

from intention.lm import fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
RECORD = OUT / "s1.json"
EPISODES = OUT / "s1_episodes.jsonl.gz"
SEED = 20261201
MODELS = ("qwen2.5-3b", "gemma-2-2b")
GAPS = (0, 16, 64, 256, 1024, 3840)
N_CELL, N_LONGEST = 400, 100
FALL = 0.10  # D-289: the regime's fall below the model's own gap-0 accuracy
TOP_FLAG = 0.80
RESAMPLES = 1000


def read_episodes() -> list[str]:
    """The episodes recorded so far, one JSON line each, gzipped to keep the record under the
    repository's size limit."""
    with gzip.open(EPISODES, "rt", encoding="utf-8") as fh:
        return fh.read().splitlines()


def kinds(gap: int) -> tuple[str, ...]:
    if gap == 0:
        return ("neutral",)
    if gap < 64:
        return ("neutral", "transcript")
    return ("neutral", "lure low", "lure high", "transcript")


def resample(correct: np.ndarray, family: np.ndarray, rng: np.random.Generator, over: bool
             ) -> np.ndarray:  # fmt: skip
    """The accuracy over ``RESAMPLES`` resamples, episodes within families, and the families
    themselves as well when ``over``."""
    groups = [np.flatnonzero(family == f) for f in np.unique(family)]
    out = np.empty(RESAMPLES)
    for b in range(RESAMPLES):
        pick = rng.integers(len(groups), size=len(groups)) if over else np.arange(len(groups))
        out[b] = np.mean(
            np.concatenate([correct[rng.choice(groups[i], len(groups[i]))] for i in pick])
        )
    return out


def ci(x: np.ndarray) -> list[float]:
    return [float(np.quantile(x, 0.025)), float(np.quantile(x, 0.975))]


def by(rows: list[dict[str, Any]], key: Any) -> dict[str, Any]:
    c: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in rows:
        k = str(key(r))
        c[k][0] += r["diff"] > 0
        c[k][1] += 1
    return {k: {"accuracy": a / n, "episodes": n} for k, (a, n) in sorted(c.items())}


def run_cell(
    m: Any,
    frm: task.Frame,
    dev: holdout.Development,
    corpus: fillers.Corpus,
    *,
    name: str,
    gap: int,
    kind: str,
    k: int,
) -> tuple[list[dict[str, Any]], float]:
    n = N_LONGEST if gap == 3840 else N_CELL
    rng = np.random.default_rng([SEED, 1, gap, k, sum(map(ord, name))])
    eps = smoke_checks.episodes(
        m, frm, dev, corpus, rng=rng, n_pairs=n // 2, gap=gap, kinds=(kind,)
    )
    rows: list[dict[str, Any]] = []
    t0 = time.time()
    for ep in eps:
        logits, _ = instrument.forward(m, ep)
        r = instrument.readout(logits, frm, ep)
        rows.append({
            "model": name, "gap": gap, "kind": kind, "pair": list(ep.pair),
            "template": ep.template, "order": list(ep.order), "chosen": ep.chosen,
            "diff": r.diff, "share": r.share, "top_in_pair": r.top_in_pair,
        })  # fmt: skip
    return rows, time.time() - t0


def run_gap(gap: int, dev: holdout.Development, corpus: fillers.Corpus, seconds: dict[str, Any]
            ) -> list[dict[str, Any]]:  # fmt: skip
    rows_all: list[dict[str, Any]] = []
    for name in MODELS:
        t0 = time.time()
        m = models.load(name)
        frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
        for k, kind in enumerate(kinds(gap)):
            rows, sec = run_cell(m, frm, dev, corpus, name=name, gap=gap, kind=kind, k=k)
            rows_all += rows
            seconds.setdefault(name, {}).setdefault(str(gap), {})[kind] = round(sec, 1)
            acc = float(np.mean([r["diff"] > 0 for r in rows]))
            print(f"{name} gap {gap} {kind}: accuracy {acc:.3f}, {sec:.0f} s", flush=True)
        print(f"{name} gap {gap} done in {time.time() - t0:.0f} s", flush=True)
        del m
        gc.collect()
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
    return rows_all


def cell_summary(rows: list[dict[str, Any]], rng: np.random.Generator,
                 base: tuple[np.ndarray, np.ndarray] | None) -> dict[str, Any]:  # fmt: skip
    correct = np.array([r["diff"] > 0 for r in rows], dtype=float)
    family = np.array(["/".join(r["pair"]) for r in rows])
    top = float(np.mean([r["top_in_pair"] for r in rows]))
    within, over = resample(correct, family, rng, False), resample(correct, family, rng, True)
    out: dict[str, Any] = {
        "episodes": len(rows),
        "accuracy": float(correct.mean()),
        "intervals": {"within_families": ci(within), "over_families": ci(over)},
        "top_in_pair_share": top,
        "two_word_share_median": float(np.median([r["share"] for r in rows])),
        "flagged": top < TOP_FLAG,
        "by_cue_order": by(
            rows,
            lambda r: "instructed first" if r["chosen"] == r["order"][0] else "instructed second",
        ),
        "by_pair": by(rows, lambda r: "/".join(r["pair"])),
        "by_template": by(rows, lambda r: r["template"]),
    }
    if base is not None:
        b_correct, b_family = base
        b_within = resample(b_correct, b_family, rng, False)
        b_over = resample(b_correct, b_family, rng, True)
        out["drop_from_gap_0"] = float(b_correct.mean() - correct.mean())
        out["drop_intervals"] = {
            "within_families": ci(b_within - within),
            "over_families": ci(b_over - over),
        }
    return out


def shared_gap(cells: dict[str, Any]) -> dict[str, Any] | None:
    """D-290: 64 if both models' transcript drops at 64 have intervals over resampled families that
    exclude zero, and otherwise 256 with 1,024 beside it. None until gap 64 has run for both."""
    at = [cells[name].get("64", {}).get("transcript") for name in MODELS]
    if any(c is None for c in at):
        return None
    lows = {
        name: c["drop_intervals"]["over_families"][0] for name, c in zip(MODELS, at, strict=True)
    }
    if all(v > 0 for v in lows.values()):
        return {"gap": 64, "beside": None, "lower_ends_at_64": lows}
    return {"gap": 256, "beside": 1024, "lower_ends_at_64": lows}


def summarize(seconds: dict[str, Any]) -> dict[str, Any]:
    rows = [json.loads(x) for x in read_episodes() if x]
    cells: dict[str, Any] = {}
    regime: dict[str, Any] = {}
    for name in MODELS:
        mine = [r for r in rows if r["model"] == name]
        rng = np.random.default_rng([SEED, 2, sum(map(ord, name))])
        zero = [r for r in mine if r["gap"] == 0]
        base = (
            np.array([r["diff"] > 0 for r in zero], dtype=float),
            np.array(["/".join(r["pair"]) for r in zero]),
        ) if zero else None  # fmt: skip
        cells[name] = {}
        for gap in sorted({r["gap"] for r in mine}):
            cells[name][str(gap)] = {}
            for kind in kinds(gap):
                sel = [r for r in mine if r["gap"] == gap and r["kind"] == kind]
                if sel:
                    s = cell_summary(sel, rng, base if gap > 0 else None)
                    s["seconds"] = seconds.get(name, {}).get(str(gap), {}).get(kind)
                    cells[name][str(gap)][kind] = s
        regime[name] = None
        for gap in sorted(int(g) for g in cells[name] if int(g) > 0):
            fell = [k for k, c in cells[name][str(gap)].items()
                    if not c["flagged"] and c.get("drop_from_gap_0", 0.0) >= FALL]  # fmt: skip
            if fell:
                regime[name] = {"gap": gap, "fillers": fell}
                break
    gaps_run = sorted({r["gap"] for r in rows})
    cue_order = {
        name: {
            g: {k: {o: v["accuracy"] for o, v in c["by_cue_order"].items()} for k, c in cs.items()}
            for g, cs in cells[name].items()
        }
        for name in MODELS
    }
    return {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-288", "D-289", "D-290"],
        "episodes_a_cell": N_CELL,
        "fall": FALL,
        "gaps_run": gaps_run,
        "shared_gap": shared_gap(cells),
        "regime_d289_recorded_not_used": regime,
        "cue_order_by_gap": cue_order,
        "note": (
            "Gap 0 ran first under D-288, which set the regime there and stopped. D-289 replaced "
            "that rule and gap 16 ran under it. D-290 set the shared gap while gap 64 ran."
        ),
        "seconds": seconds,
        "cells": cells,
    }


def main(argv: list[str]) -> int:
    old = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    seconds: dict[str, Any] = old.get("seconds", {})
    for name, gs in old.get("cells", {}).items():  # the first record kept seconds in its cells
        for g, cs in gs.items():
            for kind, c in cs.items():
                if "seconds" in c and c["seconds"] is not None:
                    seconds.setdefault(name, {}).setdefault(g, {}).setdefault(kind, c["seconds"])
    gaps = [] if argv[1:] == ["--summary"] else [int(g) for g in argv[1:]]
    if argv[1:] != ["--summary"] and (not gaps or any(g not in GAPS for g in gaps)):
        print(f"gaps from {GAPS}, or --summary", flush=True)
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    if gaps:
        dev = holdout.development()
        corpus = fillers.load_corpus()
    for gap in gaps:
        rows = run_gap(gap, dev, corpus, seconds)
        kept = []
        if EPISODES.exists():
            kept = [x for x in read_episodes()
                    if x and json.loads(x)["gap"] != gap]  # fmt: skip
        lines = kept + [json.dumps(r) for r in rows]
        with gzip.open(EPISODES, "wt", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        rec = summarize(seconds)
        RECORD.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        for name in MODELS:
            c = rec["cells"][name].get(str(gap), {})
            drops = ", ".join(f"{k} {v['drop_from_gap_0']:+.3f}" for k, v in c.items()
                              if "drop_from_gap_0" in v)  # fmt: skip
            print(f"{name} gap {gap} drops from gap 0: {drops or 'none'}", flush=True)
        print(f"shared gap (D-290): {rec['shared_gap']}", flush=True)
    if not gaps:
        rec = summarize(seconds)
        RECORD.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        print(f"summary rebuilt, shared gap {rec['shared_gap']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
