"""S2, cue available (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-290, D-292): the axis's
decode accuracy by band and layer against its three controls, when after the cue and in which
layers the two choices separate, and the read error.

At the shared gap of 256 tokens on the transcript filler, with 1,024 beside it, for both models.
Each model reads 400 transcript episodes, twins included as their own episodes, development pairs
and templates only. The axis is the instrument check's: per band and layer, the difference of the
two instructed words' mean states, built on half the pair and template combinations and read on the
other half, scaled so the training means sit at -1 and +1. Its controls, as in the check: a
shuffled-label axis, a random direction of matched norm, and a placebo axis built the same way from
the filler's kind. The placebo needs a second kind, so 200 neutral episodes at the same gap are run
for it alone, split by the same combinations, and it is built from equal numbers of each kind
(D-294). Every control is read on the transcript test episodes and resampled as the axis is.

The bands run from the cue's end, its positions 0 to 4, 4 to 16, 16 to 64, 64 to 256 and from 256 to
the filler's end where the gap leaves at least 4 such positions, and from the go line, its last
token and the answer position. A band's state is the mean over its positions. Decode accuracy on the
test half has intervals over 1,000 resamples of episodes within families and over families, a family
being a pair. A cell separates when the axis's lower end over families lies above the 99% chance
band and above every control's accuracy in that cell. The read error is the spread of one class's
test reads, the mean of the two classes' standard deviations, as a share of the separation between
the two trained means, 2 after scaling: an upper bound on read error, set beside the mouse's 0.37
and the fly's 0.04 with that label. The record counts the band and layer cells tested, and labels
the reading a pilot whose intervals are set by the 10 development pairs (D-294).

    uv run python scripts/lm/smoke_s2.py --estimate     # a few episodes a model and gap, timed
    uv run python scripts/lm/smoke_s2.py GAP [GAP ...]  # the full run

Writes `reports/lm/smoke/s2_<gap>.json`.
"""

from __future__ import annotations

import gc
import itertools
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
SEED = 20261202
MODELS = ("qwen2.5-3b", "gemma-2-2b")
GAPS = (256, 1024)
N_MAIN, N_PLACEBO, N_ESTIMATE = 400, 200, 6
RESAMPLES = 1000
EDGES = (0, 4, 16, 64, 256)
MOUSE, FLY = 0.37, 0.04


def bands(ep: task.Episode) -> dict[str, np.ndarray]:
    c1, end = ep.cue[1], ep.gap[1]
    out: dict[str, np.ndarray] = {}
    for lo, hi in itertools.pairwise(EDGES):
        idx = np.arange(c1 + lo, min(c1 + hi, end))
        if idx.size:  # D-295: no empty band
            out[f"cue end, {lo} to {hi}"] = idx
    if end - (c1 + EDGES[-1]) >= 4:  # the open band, where the gap reaches past it
        out[f"cue end, {EDGES[-1]} to filler end"] = np.arange(c1 + EDGES[-1], end)
    out["go, last token"] = np.array([ep.go[1] - 1])
    out["answer"] = np.array([ep.answer])
    return out


def collect(m: Any, frm: task.Frame, eps: list[task.Episode]
            ) -> tuple[np.ndarray, list[instrument.Readout], list[str]]:  # fmt: skip
    """Each episode's band means in every layer, (episodes, bands, layers, width), and its readout
    at the answer position."""
    layers = tuple(range(instrument.n_layers(m)))
    names = list(bands(eps[0]))
    data = np.zeros((len(eps), len(names), len(layers), m.config.hidden_size), dtype=np.float32)
    reads = []
    for e, ep in enumerate(eps):
        bd = bands(ep)
        assert list(bd) == names, "every episode at one gap has the same bands"
        pos = np.concatenate(list(bd.values()))
        logits, states = instrument.forward(m, ep, save=(pos, layers))
        reads.append(instrument.readout(logits, frm, ep))
        k = 0
        for b, name in enumerate(names):
            n = bd[name].size
            for i in range(len(layers)):
                data[e, b, i] = states[i][k : k + n].float().mean(0).cpu().numpy()
            k += n
        del states
    return data, reads, names


def resamples(family: np.ndarray, rng: np.random.Generator, over: bool) -> np.ndarray:
    """RESAMPLES rows of test indices: episodes within families, and the families too if over."""
    groups = [np.flatnonzero(family == f) for f in np.unique(family)]
    rows = []
    for _ in range(RESAMPLES):
        pick = rng.integers(len(groups), size=len(groups)) if over else np.arange(len(groups))
        rows.append(np.concatenate([rng.choice(groups[i], len(groups[i])) for i in pick]))
    width = max(map(len, rows))
    return np.array([np.pad(r, (0, width - len(r)), constant_values=-1) for r in rows])


def boot_ci(hit: np.ndarray, idx: np.ndarray) -> list[float]:
    h = np.append(hit.astype(float), np.nan)  # index -1 pads a short resample
    acc = np.nanmean(h[idx], axis=1)
    return [float(np.quantile(acc, 0.025)), float(np.quantile(acc, 0.975))]


def scaled(x: np.ndarray, lab: np.ndarray) -> tuple[np.ndarray, float, float]:
    d = x[lab == 1].mean(0) - x[lab == -1].mean(0)
    p = x @ d
    hi, lo = p[lab == 1].mean(), p[lab == -1].mean()
    return d, 2.0 / (hi - lo), -(hi + lo) / (hi - lo)


def decode(data: np.ndarray, names: list[str], main: list[task.Episode],
           placebo: list[task.Episode], rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    eps = main + placebo
    n_main = len(main)
    label = np.array([1 if ep.chosen == ep.pair[0] else -1 for ep in eps])
    kind = np.array([1 if ep.kind == "transcript" else -1 for ep in eps])
    combos = sorted({(ep.pair, ep.template) for ep in eps})
    pick = rng.permutation(len(combos))[: len(combos) // 2]
    in_train = {combos[i] for i in pick}
    train = np.array([(ep.pair, ep.template) in in_train for ep in eps])
    is_main = np.arange(len(eps)) < n_main
    tr, te = train & is_main, ~train & is_main
    fam = np.array(["/".join(ep.pair) for ep in eps])[te]
    within, over = resamples(fam, rng, False), resamples(fam, rng, True)
    n_test = int(te.sum())
    sd = np.sqrt(0.25 / n_test)
    band99 = [0.5 - 2.576 * sd, 0.5 + 2.576 * sd]
    shuffled = rng.permutation(label[tr])
    # D-294: the placebo is built from equal numbers of each kind, the neutral episodes' training
    # half and as many training transcript episodes, drawn as twins so each kind's instructed
    # words stay balanced
    neutral = np.flatnonzero(train & ~is_main)
    starts = np.flatnonzero(tr)[0::2]
    assert np.array_equal(np.flatnonzero(tr)[1::2], starts + 1), "twins sit side by side"
    keep = rng.choice(starts, len(neutral) // 2, replace=False)
    plac = np.sort(np.concatenate([neutral, keep, keep + 1]))
    cells: dict[str, dict[str, Any]] = {}
    for b, name in enumerate(names):
        cells[name] = {}
        for i in range(data.shape[2]):
            x = data[:, b, i, :].astype(np.float64)
            d, a, c = scaled(x[tr], label[tr])
            z = a * (x[te] @ d) + c
            hit = np.sign(z) == label[te]
            spread = 0.5 * (z[label[te] == 1].std() + z[label[te] == -1].std())
            ds, as_, cs = scaled(x[tr], shuffled)
            dp, ap, cp = scaled(x[plac], kind[plac])
            rand = rng.standard_normal(x.shape[1])
            rand = rand * float(np.linalg.norm(d) / np.linalg.norm(rand))
            pr = x[tr] @ rand
            mid = 0.5 * (pr[label[tr] == 1].mean() + pr[label[tr] == -1].mean())
            hits = {
                "shuffled": np.sign(as_ * (x[te] @ ds) + cs) == label[te],
                "placebo": np.sign(ap * (x[te] @ dp) + cp) == label[te],
                "random": np.sign(x[te] @ rand - mid) == label[te],
            }
            controls = {  # D-294: each control resampled as the axis is
                k: {"accuracy": float(h.mean()), "within_families": boot_ci(h, within),
                    "over_families": boot_ci(h, over)}
                for k, h in hits.items()
            }  # fmt: skip
            lo_over = boot_ci(hit, over)
            top = max(float(h.mean()) for h in hits.values())
            cells[name][str(i)] = {
                "accuracy": float(hit.mean()),
                "within_families": boot_ci(hit, within),
                "over_families": lo_over,
                "read_error_upper_bound": float(spread / 2.0),
                "controls": controls,
                "separates": bool(lo_over[0] > band99[1] and lo_over[0] > top),
            }
    first = next((n for n in names if any(c["separates"] for c in cells[n].values())), None)
    return {
        "train_main": int(tr.sum()),
        "test_main": n_test,
        "placebo_episodes": len(placebo),
        "placebo_built_from": {"neutral": len(neutral), "transcript": 2 * len(keep)},
        "chance_band_99": [float(v) for v in band99],
        "cells_tested": len(names) * int(data.shape[2]),
        "read_error_label": (
            "an upper bound on read error: the spread of one class's test reads, the mean of the "
            "two classes' standard deviations, as a share of the separation between the two "
            "trained means"
        ),
        "cells": cells,
        "first_band_that_separates": first,
        "layers_that_separate": {
            n: [int(i) for i, c in cells[n].items() if c["separates"]] for n in names
        },
    }


def run(name: str, gap: int, dev: holdout.Development, corpus: fillers.Corpus, *,
        n_main: int, n_placebo: int) -> dict[str, Any]:  # fmt: skip
    rng = np.random.default_rng([SEED, gap, sum(map(ord, name))])
    t0 = time.time()
    m = models.load(name)
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    main = smoke_checks.episodes(m, frm, dev, corpus, rng=rng, n_pairs=n_main // 2, gap=gap,
                                 kinds=("transcript",))  # fmt: skip
    placebo = smoke_checks.episodes(m, frm, dev, corpus, rng=rng, n_pairs=n_placebo // 2,
                                    gap=gap, kinds=("neutral",))  # fmt: skip
    loaded = time.time() - t0
    t1 = time.time()
    data, reads, names = collect(m, frm, main + placebo)
    torch.mps.synchronize()
    passes = time.time() - t1
    out: dict[str, Any] = {
        "model": name,
        "gap": gap,
        "episodes": {"transcript": len(main), "neutral, placebo only": len(placebo)},
        "bands": names,
        "layers": int(data.shape[2]),
        "behaviour": {
            "transcript_accuracy": float(np.mean([r.diff > 0 for r in reads[: len(main)]])),
            "top_in_pair_share": float(np.mean([r.top_in_pair for r in reads[: len(main)]])),
        },
        "seconds": {
            "load_and_build": round(loaded, 1),
            "passes": round(passes, 1),
            "per_episode": round(passes / len(reads), 3),
        },
        "driver_gib": torch.mps.driver_allocated_memory() / 2**30,
    }
    if n_main >= 100:
        t2 = time.time()
        out["decode"] = decode(data, names, main, placebo, rng)
        out["seconds"]["decode"] = round(time.time() - t2, 1)
    del m, data
    gc.collect()
    torch.mps.empty_cache()
    return out


def main(argv: list[str]) -> int:
    dev, corpus = holdout.development(), fillers.load_corpus()
    if argv[1:] == ["--estimate"]:
        est: dict[str, Any] = {}
        for name in MODELS:
            for gap in GAPS:
                r = run(name, gap, dev, corpus, n_main=N_ESTIMATE, n_placebo=N_ESTIMATE)
                per = r["seconds"]["per_episode"]
                full = per * (N_MAIN + N_PLACEBO) + r["seconds"]["load_and_build"]
                est[f"{name} {gap}"] = {**r["seconds"], "full_run_minutes": round(full / 60, 1),
                                        "driver_gib": round(r["driver_gib"], 2)}  # fmt: skip
                print(name, gap, est[f"{name} {gap}"], flush=True)
        (OUT / "s2_estimate.json").write_text(json.dumps(est, indent=1) + "\n", encoding="utf-8")
        return 0
    gaps = [int(g) for g in argv[1:]]
    if not gaps or any(g not in GAPS for g in gaps):
        print(f"gaps from {GAPS}, or --estimate", flush=True)
        return 2
    for gap in gaps:
        models_out: dict[str, Any] = {}
        rec: dict[str, Any] = {
            "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
            "decisions": ["D-285", "D-290", "D-292", "D-294"],
            "label": "a pilot reading, its intervals set by the 10 development pairs",
            "mouse_read_error": MOUSE,
            "fly_read_error": FLY,
            "models": models_out,
        }
        for name in MODELS:
            models_out[name] = run(name, gap, dev, corpus, n_main=N_MAIN, n_placebo=N_PLACEBO)
            d = models_out[name]["decode"]
            print(f"{name} gap {gap}: first band that separates {d['first_band_that_separates']}",
                  flush=True)  # fmt: skip
            (OUT / f"s2_{gap}.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
