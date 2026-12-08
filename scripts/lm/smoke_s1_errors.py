"""S1's errors by direction, its drop by cue order, and the number of word pairs the family-level
interval would need, from S1's recorded episodes (`reports/lm/smoke/s1_episodes.jsonl.gz`).

Added by Aarushi's ruling accepting S1 (D-292). At each gap and filler, an error goes to the
first-mentioned word when the instructed word came second, and to the second-mentioned word when it
came first. The share of errors going to the first-mentioned word has an interval over resampled
word pairs, episodes resampled within each. The drop from gap 0 is also read separately for
episodes where the instructed word came first and where it came second, against gap 0's episodes
of the same order, with D-290's interval over resampled families.

The pairs estimate is a proposal for the report's design-change list. Under D-290's interval the
variance of a cell's accuracy is about tau^2 / k + 2 s^2 / N, for k pairs and N episodes, tau^2
being the between-pair variance and s^2 the episode variance, since resampling families carries
each family's own episode noise and resampling episodes within adds it again. The two parts are
read from each cell's own resamples, the within-family variance giving s^2 / N and the rest giving
tau^2 / k, and the drop's width at k pairs and N episodes follows from gap 0's cell and the gap's.
The same is read with families resampled jointly across gap 0 and the gap, which removes the
between-pair spread that the two cells share.

D-308 reads the estimate again under D-295's interval, beside D-290's: word pairs resampled as units
with every twin pair kept and no inner resampling, the same pairs drawn for gap 0 and the gap. Each
family's own episode noise then enters once, so the drop's variance is about tau^2 / k + s^2 / N,
the within part read from twin pairs resampled within each family with the families kept, and the
between part as the rest. It draws from a generator of its own, so D-290's numbers are unchanged.

    uv run python scripts/lm/smoke_s1_errors.py
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
EPISODES = OUT / "s1_episodes.jsonl.gz"
RECORD = OUT / "s1_errors.json"
SEED = 20261202
RESAMPLES = 1000
MODELS = ("qwen2.5-3b", "gemma-2-2b")
Z = 3.92  # the width of a 95% interval in standard deviations
TARGET = 0.08


def load() -> list[dict[str, Any]]:
    with gzip.open(EPISODES, "rt", encoding="utf-8") as fh:
        rows = [json.loads(x) for x in fh.read().splitlines() if x]
    for r in rows:
        r["family"] = "/".join(r["pair"])
        r["correct"] = r["diff"] > 0
        r["second"] = r["chosen"] == r["order"][1]  # the instructed word came second
    return rows


def draws(rows: list[dict[str, Any]], rng: np.random.Generator, over: bool) -> list[np.ndarray]:
    """RESAMPLES index arrays: episodes within families, and the families too when ``over``."""
    fam = np.array([r["family"] for r in rows])
    groups = [np.flatnonzero(fam == f) for f in np.unique(fam)]
    out = []
    for _ in range(RESAMPLES):
        pick = rng.integers(len(groups), size=len(groups)) if over else np.arange(len(groups))
        out.append(np.concatenate([rng.choice(groups[i], len(groups[i])) for i in pick]))
    return out


def ci(x: np.ndarray) -> list[float]:
    return [float(np.nanquantile(x, 0.025)), float(np.nanquantile(x, 0.975))]


def accuracy(rows: list[dict[str, Any]], idx: list[np.ndarray]) -> np.ndarray:
    c = np.array([r["correct"] for r in rows], dtype=float)
    return np.array([c[i].mean() for i in idx])


def direction(rows: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    err = np.array([not r["correct"] for r in rows])
    to_first = np.array([r["second"] for r in rows]) & err
    with np.errstate(invalid="ignore", divide="ignore"):
        boot = np.array([to_first[i].sum() / err[i].sum() for i in draws(rows, rng, True)])
    n = int(err.sum())
    return {
        "errors": n,
        "share_to_first_mentioned": float(to_first.sum() / n) if n else None,
        "interval_over_pairs": ci(boot) if n else None,
    }


def by_order(rows: list[dict[str, Any]], base: list[dict[str, Any]], rng: np.random.Generator
             ) -> dict[str, Any]:  # fmt: skip
    out = {}
    for label, second in (("instructed first", False), ("instructed second", True)):
        mine = [r for r in rows if r["second"] == second]
        zero = [r for r in base if r["second"] == second]
        a, b = accuracy(mine, draws(mine, rng, True)), accuracy(zero, draws(zero, rng, True))
        drop = float(np.mean([r["correct"] for r in zero]) - np.mean([r["correct"] for r in mine]))
        out[label] = {"episodes": len(mine), "drop_from_gap_0": drop, "interval": ci(b - a)}
    return out


def parts(rows: list[dict[str, Any]], rng: np.random.Generator) -> tuple[float, float]:
    """The between-pair part tau^2 / k and the within part s^2 / N of a cell's accuracy variance
    under D-290's resampling."""
    v_over = float(np.var(accuracy(rows, draws(rows, rng, True))))
    v_within = float(np.var(accuracy(rows, draws(rows, rng, False))))
    return max(v_over - 2 * v_within, 0.0), v_within


def paired_width(rows: list[dict[str, Any]], base: list[dict[str, Any]], rng: np.random.Generator
                 ) -> tuple[float, float, float]:  # fmt: skip
    """The drop's 95% width with families resampled jointly across gap 0 and the gap, and its
    between-pair and within parts."""
    fams = sorted({r["family"] for r in rows} & {r["family"] for r in base})
    g = {f: np.array([r["correct"] for r in rows if r["family"] == f], dtype=float) for f in fams}
    z = {f: np.array([r["correct"] for r in base if r["family"] == f], dtype=float) for f in fams}

    def drop(pick: np.ndarray, within: bool) -> float:
        a = [rng.choice(z[fams[i]], len(z[fams[i]])) if within else z[fams[i]] for i in pick]
        b = [rng.choice(g[fams[i]], len(g[fams[i]])) if within else g[fams[i]] for i in pick]
        return float(np.concatenate(a).mean() - np.concatenate(b).mean())

    k = len(fams)
    over = np.array([drop(rng.integers(k, size=k), True) for _ in range(RESAMPLES)])
    within = np.array([drop(np.arange(k), True) for _ in range(RESAMPLES)])
    v_w = float(np.var(within))
    return (
        float(np.quantile(over, 0.975) - np.quantile(over, 0.025)),
        max(float(np.var(over)) - 2 * v_w, 0.0),
        v_w,
    )


def twin_units(rows: list[dict[str, Any]]) -> dict[str, list[np.ndarray]]:
    """Each family's twin pairs as hit arrays of two, as S1's D-295 intervals take them."""
    u: dict[str, list[np.ndarray]] = {}
    for j in range(0, len(rows), 2):
        a, b = rows[j], rows[j + 1]
        assert a["pair"] == b["pair"]
        u.setdefault(a["family"], []).append(np.array([a["correct"], b["correct"]], dtype=float))
    return u


def d295_width(rows: list[dict[str, Any]], base: list[dict[str, Any]], rng: np.random.Generator
               ) -> tuple[float, float, float]:  # fmt: skip
    """D-308: the drop's 95% width under D-295's interval, families drawn jointly for gap 0 and the
    gap with every twin pair kept, and its between-pair part and within part, the latter from twin
    pairs resampled within each family with the families kept."""
    g, z = twin_units(rows), twin_units(base)
    fams = sorted(set(g) & set(z))
    k = len(fams)

    def mean(units: dict[str, list[np.ndarray]], pick: np.ndarray, inner: bool) -> float:
        hits = []
        for i in pick:
            us = units[fams[i]]
            take = rng.integers(len(us), size=len(us)) if inner else np.arange(len(us))
            hits.append(np.concatenate([us[t] for t in take]))
        return float(np.concatenate(hits).mean())

    over = np.empty(RESAMPLES)
    within = np.empty(RESAMPLES)
    for b in range(RESAMPLES):
        pick = rng.integers(k, size=k)
        over[b] = mean(z, pick, False) - mean(g, pick, False)
        within[b] = mean(z, np.arange(k), True) - mean(g, np.arange(k), True)
    v_w = float(np.var(within))
    return (
        float(np.quantile(over, 0.975) - np.quantile(over, 0.025)),
        max(float(np.var(over)) - v_w, 0.0),
        v_w,
    )


def d295_pairs_needed(between: float, within: float, k: int, n_scale: float) -> int | None:
    """As ``pairs_needed`` under D-295's interval, where the within part enters once."""
    room = (TARGET / Z) ** 2 - within / n_scale
    if room <= 0:
        return None
    return int(np.ceil(between * k / room)) if between > 0 else k


def pairs_needed(between: float, within: float, k: int, n_scale: float) -> int | None:
    """The fewest pairs giving a width under TARGET, with episodes a cell scaled by n_scale; None if
    the within part alone is too wide."""
    room = (TARGET / Z) ** 2 - 2 * within / n_scale
    if room <= 0:
        return None
    return int(np.ceil(between * k / room)) if between > 0 else k


def main() -> int:
    rows = load()
    rng = np.random.default_rng(SEED)
    rng295 = np.random.default_rng([SEED, 295])  # D-308's, apart from D-290's draws
    out: dict[str, Any] = {"source": "reports/lm/smoke/s1_episodes.jsonl.gz", "decision": "D-292",
                           "d295_reading": "D-308",
                           "target_width": TARGET, "cells": {}, "pairs": {}}  # fmt: skip
    for name in MODELS:
        mine = [r for r in rows if r["model"] == name]
        base = [r for r in mine if r["gap"] == 0]
        k = len({r["family"] for r in base})
        b0, w0 = parts(base, rng)
        out["cells"][name] = {}
        out["pairs"][name] = {"pairs_now": k, "episodes_a_cell_now": len(base), "cells": {}}
        for gap in sorted({r["gap"] for r in mine}):
            for kind in sorted({r["kind"] for r in mine if r["gap"] == gap}):
                sel = [r for r in mine if r["gap"] == gap and r["kind"] == kind]
                cell: dict[str, Any] = {"direction": direction(sel, rng)}
                if gap > 0:
                    cell["drop_by_cue_order"] = by_order(sel, base, rng)
                    bg, wg = parts(sel, rng)
                    between, within = bg + b0, wg + w0
                    pw, pb, pwi = paired_width(sel, base, rng)
                    out["pairs"][name]["cells"][f"{gap} {kind}"] = {
                        "width_now_predicted": Z * float(np.sqrt(between + 2 * within)),
                        "between_share_of_variance": between / (between + 2 * within),
                        "pairs_needed_at_400": pairs_needed(between, within, k, 1.0),
                        "pairs_needed_at_800": pairs_needed(between, within, k, 2.0),
                        "pairs_needed_at_1600": pairs_needed(between, within, k, 4.0),
                        "paired_width_now": pw,
                        "paired_pairs_needed_at_400": pairs_needed(pb, pwi, k, 1.0),
                        "paired_pairs_needed_at_800": pairs_needed(pb, pwi, k, 2.0),
                    }
                    dw, db, dwi = d295_width(sel, base, rng295)
                    out["pairs"][name]["cells"][f"{gap} {kind}"]["d295"] = {
                        "width_now": dw,
                        "between_share_of_variance": db / (db + dwi) if db + dwi else None,
                        "pairs_needed_at_400": d295_pairs_needed(db, dwi, k, 1.0),
                        "pairs_needed_at_800": d295_pairs_needed(db, dwi, k, 2.0),
                        "pairs_needed_at_1600": d295_pairs_needed(db, dwi, k, 4.0),
                    }
                out["cells"][name].setdefault(str(gap), {})[kind] = cell
    RECORD.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("written", RECORD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
