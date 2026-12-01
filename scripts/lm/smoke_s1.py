"""S1 of the smoke test (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285 and D-288): accuracy against
the gap, by filler kind and lure density, with the cue available, on the two local models.

Gap by gap from the shortest, as D-288 rules. Once a gap puts accuracy between 70% and 95% in at
least one filler on both models, the regime is set and the longer gaps are not run. Each cell has
400 episodes, twins included as their own episodes, drawn from the development pairs and templates
by the checks' own builder. At a gap of 0 there is no filler, at 16 tokens the neutral prose and the
transcript, and from 64 tokens up the two lure densities as well, as the spec places the lures. A
cell where fewer than 80% of episodes have one of the two words as the top token is flagged, and its
accuracy is not read. Intervals are over 1,000 resamples of episodes within families, a family being
a choice pair, and over resampled families.

    uv run python scripts/lm/smoke_s1.py GAP [GAP ...]

Adds each gap's cells to `reports/lm/smoke/s1.json` and its episodes to
`reports/lm/smoke/s1_episodes.jsonl`, and says whether the regime is set.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_checks

from intention.lm import fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
RECORD = OUT / "s1.json"
EPISODES = OUT / "s1_episodes.jsonl"
SEED = 20261201
MODELS = ("qwen2.5-3b", "gemma-2-2b")
GAPS = (0, 16, 64, 256, 1024, 3840)
N_CELL, N_LONGEST = 400, 100
BAND = (0.70, 0.95)
TOP_FLAG = 0.80
RESAMPLES = 1000


def kinds(gap: int) -> tuple[str, ...]:
    if gap == 0:
        return ("neutral",)
    if gap < 64:
        return ("neutral", "transcript")
    return ("neutral", "lure low", "lure high", "transcript")


def intervals(correct: np.ndarray, family: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    """95% intervals of the accuracy over episodes resampled within families, and over families
    resampled with their episodes resampled within them."""
    groups = [np.flatnonzero(family == f) for f in np.unique(family)]
    within, over = np.empty(RESAMPLES), np.empty(RESAMPLES)
    for b in range(RESAMPLES):
        within[b] = np.mean(np.concatenate([correct[rng.choice(g, len(g))] for g in groups]))
        pick = rng.integers(len(groups), size=len(groups))
        over[b] = np.mean(
            np.concatenate([correct[rng.choice(groups[i], len(groups[i]))] for i in pick])
        )
    return {
        "within_families": [float(np.quantile(within, 0.025)), float(np.quantile(within, 0.975))],
        "over_families": [float(np.quantile(over, 0.025)), float(np.quantile(over, 0.975))],
    }


def cell(
    m: Any,
    frm: task.Frame,
    dev: holdout.Development,
    corpus: fillers.Corpus,
    *,
    name: str,
    gap: int,
    kind: str,
    k: int,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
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
    seconds = time.time() - t0
    correct = np.array([r["diff"] > 0 for r in rows], dtype=float)
    family = np.array(["/".join(r["pair"]) for r in rows])
    top = float(np.mean([r["top_in_pair"] for r in rows]))
    out = {
        "episodes": len(rows),
        "accuracy": float(correct.mean()),
        "intervals": intervals(correct, family, rng),
        "top_in_pair_share": top,
        "two_word_share_median": float(np.median([r["share"] for r in rows])),
        "flagged": top < TOP_FLAG,
        "seconds": round(seconds, 1),
    }
    return out, rows


def load_record() -> dict[str, Any]:
    if RECORD.exists():
        rec: dict[str, Any] = json.loads(RECORD.read_text(encoding="utf-8"))
        return rec
    return {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-288"],
        "episodes_a_cell": N_CELL,
        "band": list(BAND),
        "cells": {name: {} for name in MODELS},
        "gaps_run": [],
        "regime": None,
    }


def in_band(cells: dict[str, Any]) -> list[str]:
    return [k for k, c in cells.items() if not c["flagged"] and BAND[0] <= c["accuracy"] <= BAND[1]]


def run_gap(gap: int, rec: dict[str, Any], dev: holdout.Development, corpus: fillers.Corpus
            ) -> list[dict[str, Any]]:  # fmt: skip
    rows_all: list[dict[str, Any]] = []
    for name in MODELS:
        t0 = time.time()
        m = models.load(name)
        frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
        cells: dict[str, Any] = {}
        for k, kind in enumerate(kinds(gap)):
            cells[kind], rows = cell(m, frm, dev, corpus, name=name, gap=gap, kind=kind, k=k)
            rows_all += rows
            c = cells[kind]
            print(f"{name} gap {gap} {kind}: accuracy {c['accuracy']:.3f}, top in pair "
                  f"{c['top_in_pair_share']:.2f}, {c['seconds']:.0f} s", flush=True)  # fmt: skip
        rec["cells"][name][str(gap)] = cells
        print(f"{name} gap {gap} done in {time.time() - t0:.0f} s", flush=True)
        del m
        gc.collect()
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
    return rows_all


def main(argv: list[str]) -> int:
    gaps = [int(g) for g in argv[1:]]
    if not gaps or any(g not in GAPS for g in gaps):
        print(f"gaps from {GAPS}", flush=True)
        return 2
    dev = holdout.development()
    corpus = fillers.load_corpus()
    rec = load_record()
    OUT.mkdir(parents=True, exist_ok=True)
    for gap in gaps:
        if rec["regime"] is not None:
            print(f"regime set at gap {rec['regime']['gap']}, gap {gap} not run", flush=True)
            break
        rows = run_gap(gap, rec, dev, corpus)
        kept = []
        if EPISODES.exists():
            for line in EPISODES.read_text(encoding="utf-8").splitlines():
                if json.loads(line)["gap"] != gap:
                    kept.append(line)
        lines = kept + [json.dumps(r) for r in rows]
        EPISODES.write_text("\n".join(lines) + "\n", encoding="utf-8")
        if gap not in rec["gaps_run"]:
            rec["gaps_run"].append(gap)
        found = {name: in_band(rec["cells"][name][str(gap)]) for name in MODELS}
        if all(found.values()):
            rec["regime"] = {"gap": gap, "fillers_in_band": found}
            print(f"regime set at gap {gap}: {found}", flush=True)
        else:
            print(f"gap {gap}: no regime yet, in band {found}", flush=True)
        RECORD.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
