"""S1 under D-295, from its records with no rerun: the intervals recomputed with twin pairs as units
and families only, gap 0 and the gap resampled on the same families for the drop, beside the old
ones; a sensitivity analysis dropping the twin pairs whose filler carries a pair word's token; and
the size of the change capping makes to Gemma's shares, from the audit's 100 episodes, since S1's
records keep the logit difference and the share but not the token logits that capping needs.

The affected episodes are found by regenerating S1's episodes from their seeds with the filler code
as it stood when S1 ran, so this runs before the filler scan of D-295 enters the code. A neutral or
transcript filler is affected when any of its tokens is a pair word in any spelling. A lure filler
carries the pair's words on purpose, so it is affected only when such a token sits inside a longer
word.

    uv run python scripts/lm/smoke_s1_d295.py

Writes `reports/lm/smoke/s1_d295.json`.
"""

from __future__ import annotations

import gzip
import json
import string
import sys
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
from transformers import AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_checks
import smoke_s1

from intention.lm import fillers, holdout, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
SEED = 20261205
RESAMPLES = 1000
LETTERS = set(string.ascii_letters)


def word_tokens(tok: Any, words: list[str]) -> dict[str, set[int]]:
    vocab = [tok.decode([i]) for i in range(len(tok))]
    out: dict[str, set[int]] = {w: set() for w in words}
    for i, t in enumerate(vocab):
        s = t.strip().replace("▁", "").lower()
        if s in out:
            out[s].add(i)
    return out


def affected(tok: Any, ep: task.Episode, ids: dict[str, set[int]]) -> bool:
    f = ep.ids[ep.gap[0] : ep.gap[1]]
    bad = ids[ep.pair[0]] | ids[ep.pair[1]]
    for j, x in enumerate(f):
        if x not in bad:
            continue
        if not ep.kind.startswith("lure"):
            return True
        s = tok.decode([x])
        prev = tok.decode([f[j - 1]]) if j > 0 else " "
        nxt = tok.decode([f[j + 1]]) if j + 1 < len(f) else " "
        if (s and not s[0].isspace() and prev and prev[-1] in LETTERS) or (
            nxt and nxt[0] in LETTERS
        ):
            return True
    return False


def boot(units: dict[str, list[np.ndarray]], rng: np.random.Generator, over: bool,
         paired_picks: np.ndarray | None = None) -> np.ndarray:  # fmt: skip
    """Accuracy over resamples. ``units`` maps a family to its twin pairs' hit arrays (2 each).
    Over families: families resampled, every twin pair kept. Within: each family's twin pairs
    resampled as units, families kept."""
    fams = sorted(units)
    out = np.empty(RESAMPLES)
    for b in range(RESAMPLES):
        if over:
            pick = (
                paired_picks[b]
                if paired_picks is not None
                else rng.integers(len(fams), size=len(fams))
            )
            hits = np.concatenate([np.concatenate(units[fams[i]]) for i in pick])
        else:
            hits = np.concatenate([
                np.concatenate([units[f][k] for k in rng.integers(len(units[f]), size=len(units[f]))])  # noqa: E501
                for f in fams
            ])  # fmt: skip
        out[b] = hits.mean()
    return out


def ci(x: np.ndarray) -> list[float]:
    return [float(np.quantile(x, 0.025)), float(np.quantile(x, 0.975))]


def units_of(
    rows: list[dict[str, Any]], keep: np.ndarray | None = None
) -> dict[str, list[np.ndarray]]:
    u: dict[str, list[np.ndarray]] = defaultdict(list)
    for k in range(0, len(rows), 2):
        if keep is not None and not keep[k // 2]:
            continue
        a, b = rows[k], rows[k + 1]
        u["/".join(a["pair"])].append(np.array([a["diff"] > 0, b["diff"] > 0], dtype=float))
    return dict(u)


def cell_stats(cell: dict[str, list[np.ndarray]], base: dict[str, list[np.ndarray]] | None,
               rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    acc = float(np.concatenate([np.concatenate(v) for v in cell.values()]).mean())
    out: dict[str, Any] = {
        "twin_pairs": sum(map(len, cell.values())),
        "accuracy": acc,
        "within_families": ci(boot(cell, rng, False)),
        "over_families": ci(boot(cell, rng, True)),
    }
    if base is not None:
        fams = sorted(set(cell) & set(base))
        cell_f = {f: cell[f] for f in fams}
        base_f = {f: base[f] for f in fams}
        picks = rng.integers(len(fams), size=(RESAMPLES, len(fams)))
        b0 = float(np.concatenate([np.concatenate(v) for v in base.values()]).mean())
        out["drop_from_gap_0"] = b0 - acc
        out["drop_within_families"] = ci(boot(base, rng, False) - boot(cell, rng, False))
        out["drop_over_families_paired"] = ci(
            boot(base_f, rng, True, picks) - boot(cell_f, rng, True, picks)
        )
    return out


def main() -> int:
    dev, corpus = holdout.development(), fillers.load_corpus()
    words = sorted({w for p in dev.pairs for w in p})
    with gzip.open(OUT / "s1_episodes.jsonl.gz", "rt", encoding="utf-8") as fh:
        rows = [json.loads(x) for x in fh.read().splitlines() if x]
    old = json.loads((OUT / "s1.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(SEED)
    rec: dict[str, Any] = {"decision": "D-295", "seed": SEED, "resamples": RESAMPLES,
                           "source": "reports/lm/smoke/s1_episodes.jsonl.gz",
                           "models": {}}  # fmt: skip
    for name in smoke_s1.MODELS:
        ref = models.MODELS[name]
        tok = AutoTokenizer.from_pretrained(ref.hf_id, revision=ref.revision)
        frm = task.frame(tok, words)
        ids = word_tokens(tok, words)
        mine = [r for r in rows if r["model"] == name]
        cells: dict[tuple[int, str], list[dict[str, Any]]] = defaultdict(list)
        for r in mine:
            cells[(r["gap"], r["kind"])].append(r)
        flags: dict[tuple[int, str], np.ndarray] = {}
        for (gap, kind), rs in cells.items():
            k = smoke_s1.kinds(gap).index(kind)
            g = np.random.default_rng([smoke_s1.SEED, 1, gap, k, sum(map(ord, name))])
            eps = smoke_checks.episodes(SimpleNamespace(tokenizer=tok), frm, dev, corpus, rng=g,
                                        n_pairs=len(rs) // 2, gap=gap, kinds=(kind,))  # fmt: skip
            for ep, r in zip(eps, rs, strict=True):
                assert (
                    list(ep.pair) == r["pair"]
                    and ep.chosen == r["chosen"]
                    and ep.template == r["template"]
                )
            flags[(gap, kind)] = np.array(
                [affected(tok, eps[j], ids) for j in range(0, len(eps), 2)]
            )
        base_all = units_of(cells[(0, "neutral")])
        base_kept = units_of(cells[(0, "neutral")], ~flags[(0, "neutral")])
        out: dict[str, Any] = {}
        for (gap, kind), rs in sorted(cells.items()):
            key = f"{gap} {kind}"
            fl = flags[(gap, kind)]
            o = old["cells"][name][str(gap)][kind]
            new = cell_stats(units_of(rs), base_all if gap > 0 else None, rng)
            kept = cell_stats(units_of(rs, ~fl), base_kept if gap > 0 else None, rng)
            out[key] = {
                "old": {"accuracy": o["accuracy"],
                        "within_families": o["intervals"]["within_families"],
                        "over_families": o["intervals"]["over_families"],
                        **({"drop_from_gap_0": o["drop_from_gap_0"],
                            "drop_within_families": o["drop_intervals"]["within_families"],
                            "drop_over_families": o["drop_intervals"]["over_families"]}
                           if "drop_from_gap_0" in o else {})},
                "new": new,
                "affected_twin_pairs": int(fl.sum()),
                "without_affected": kept,
            }  # fmt: skip
        rec["models"][name] = {"cells": out}
        print(name, "done", flush=True)
    # D-290's rule read again under the paired family interval, as a check only: S1's shared gap
    # stays as D-292 accepted it
    lows = {n: rec["models"][n]["cells"]["64 transcript"]["new"]["drop_over_families_paired"][0]
            for n in smoke_s1.MODELS}  # fmt: skip
    gap = 64 if all(v > 0 for v in lows.values()) else 256
    rec["d290_rule_under_new_intervals"] = {
        "lower_ends_at_64": lows,
        "gap_the_rule_would_give": gap,
    }
    audit = json.loads((OUT / "audit" / "softcap_gemma.json").read_text(encoding="utf-8"))
    keys = (
        "sign_changes",
        "top_in_pair_changes",
        "median_ratio_uncapped_to_capped",
        "share_median_uncapped",
        "share_median_capped",
        "share_min_uncapped",
        "share_min_capped",
    )
    rec["gemma_capping"] = {
        "recomputable_from_records": False,
        "reason": "S1's records keep each episode's logit difference and share, not the token "
        "logits capping needs",
        "from_the_audit_100_episodes": {k: audit[k] for k in keys},
    }
    (OUT / "s1_d295.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
