"""S7, the silent choice (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-302), on the gate's
instrument, a pilot reading whose intervals are set by the 10 development pairs.

No cue gives the word. The episodes are the 80 openings, each development silent template with each
development pair in both orders, and each opening is followed by the same ten transcript fillers of
its pair at the regime gap of 256, then the go line. One unmasked pass of each episode keeps the
readout, the state at the cue's last token in every layer, which is the early read and is the same
for every filler of an opening, and S2's band means in every layer, in half precision under
`data/lm_smoke/`. The collection saves as it goes, so a sleep or a restart costs only the episodes
since the last save.

The reading (D-304) uses the axis from the given-choice episodes: each pair's axis at each
position and layer, fitted with the gate's estimator on all 40 of S2's episodes of that pair at
256. The positions are the cue's last token, the primary, then S2's gap bands, the go line and the
answer, each opening's read the mean over its fillers. Before any real answer is read, each test
is calibrated with 400 draws of random answers and no plant, 1,000 when the upper end falls between
9% and 11% (D-300). Then:

- the agreement of the read with the answer over the 80 openings, the read and the answer each
  centred within their pair so a standing preference for one word is not counted, overall and
  within each pair, against permutations of the answers among each pair's openings, family-wise
  over the cue's last token's layers for the primary and over every position and layer for the
  earliest band where the read agrees.
- the secondary reading: within each pair, an axis fitted on half the silent episodes by template,
  labelled by the model's eventual answer, with the difference of means, and read on the other
  half, each half in turn, tested as the agreement is. It is labelled as able to decode the
  answer's own computation at late bands.
- the behavioural reading: for each opening, the larger share of its fillers that give one answer,
  against the share the pair's pooled answer rate gives, against permutations of the answers among
  each pair's episodes.

The push toward one word early in the gap runs after S6, with S6's layer band and dose (D-304).

    uv run python scripts/lm/smoke_s7.py collect MODEL
    uv run python scripts/lm/smoke_s7.py read MODEL
    uv run python scripts/lm/smoke_s7.py combine          # reports/lm/smoke/s7_256.json
"""

from __future__ import annotations

import gc
import json
import math
import subprocess
import sys
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_s3 as s3
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
GAP = 256
SEED = 20261214
FILLERS = 10
DRAWS = 400
PERMS = 2000
TOP_FLAG = 0.8
MODELS = ("qwen2.5-3b", "gemma-2-2b")


def cdir(name: str) -> Path:
    return tw.DATA / f"s7_{name}_{GAP}"


def build(tok: Any, frm: task.Frame, dev: holdout.Development, corpus: fillers.Corpus,
          rng: np.random.Generator) -> list[task.Episode]:  # fmt: skip
    """The 80 openings in the order pair, template, order, each with its pair's ten fillers. The
    episode's ``chosen`` is the pair's first word, so the readout's difference is the first word's
    score less the second's."""
    eps: list[task.Episode] = []
    for pair in dev.pairs:
        fills = [fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus, half=f % 2)
                 for f in range(FILLERS)]  # fmt: skip
        for t, tpl in enumerate(dev.silent_templates):
            for order in (pair, (pair[1], pair[0])):
                eps += [task.build(tok, frm, template=tpl, template_index=t, pair=pair,
                                   order=order, chosen=pair[0], filler_ids=fill,
                                   kind="transcript")
                        for fill in fills]  # fmt: skip
    return eps


def collect(name: str) -> int:
    t0 = time.time()
    dev, corpus = holdout.development(), fillers.load_corpus()
    m = models.load(name)
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    eps = build(
        m.tokenizer, frm, dev, corpus, np.random.default_rng([SEED, GAP, sum(map(ord, name))])
    )
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    n_layers, width = instrument.n_layers(m), m.config.hidden_size
    layers = tuple(range(n_layers))
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    early = np.lib.format.open_memmap(d / "early.npy", mode=mode, dtype=np.float16,
                                      shape=(len(eps), n_layers, width))  # fmt: skip
    bands = np.lib.format.open_memmap(d / "bands.npy", mode=mode, dtype=np.float16,
                                      shape=(len(eps), len(names), n_layers, width))  # fmt: skip
    # the readout: the first word's score less the second's, the two words' probability share, and
    # whether the top token is one of the pair's spellings
    reads = np.lib.format.open_memmap(d / "readout.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps), 3))  # fmt: skip
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for e in range(done, len(eps)):
        ep = eps[e]
        bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
        pos = np.concatenate([[ep.cue[1] - 1], *bd.values()])
        logits, st = instrument.forward(m, ep, save=(pos, layers))
        early[e] = np.stack([s[0].float().cpu().numpy() for s in st]).astype(np.float16)
        bands[e] = np.stack([s3._means(s[1:], bd, names) for s in st], axis=1)
        r = instrument.readout(logits, frm, ep)
        reads[e] = (r.diff, r.share, float(r.top_in_pair))
        if e % 10 == 9 or e == len(eps) - 1:
            for arr in (early, bands, reads):
                arr.flush()
            prog.write_text(json.dumps({"done": e + 1}) + "\n", encoding="utf-8")
        if e % 100 == 0:
            print(name, e, "of", len(eps), round(time.time() - t0), "s", flush=True)
    # the early read comes before the filler, so every filler of an opening gives the same state
    x = np.asarray(early).reshape(len(eps) // FILLERS, FILLERS, n_layers, width).astype(np.float32)
    same = float(np.abs(x - x[:, :1]).max())
    del x
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "seed": SEED, "fillers": FILLERS, "bands": names,
            "episodes": len(eps), "pairs": ["/".join(ep.pair) for ep in eps],
            "templates": [ep.template for ep in eps], "orders": [list(ep.order) for ep in eps],
            "early_read_same_across_fillers_max_abs": same,
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def centred(x: np.ndarray, groups: np.ndarray) -> np.ndarray:
    """Each row less its group's mean over the rows read, along the first axis."""
    out = x.astype(np.float64).copy()
    for g in np.unique(groups):
        out[groups == g] -= np.nanmean(out[groups == g], axis=0)
    return out


def within(groups: np.ndarray, rng: np.random.Generator, n: int) -> np.ndarray:
    """``n`` permutations, (n, rows), each moving rows only within their group."""
    out = np.tile(np.arange(len(groups)), (n, 1))
    for g in np.unique(groups):
        idx = np.flatnonzero(groups == g)
        out[:, idx] = idx[rng.permuted(np.tile(np.arange(len(idx)), (n, 1)), axis=1)]
    return out


def agreement(r: np.ndarray, a: np.ndarray, perms: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The share of openings whose centred read ``r`` (openings, cells) has the sign of the
    centred answer ``a`` (openings,), by cell, over the openings the cell reads, and its null over
    the permutations of ``a``, (cells, permutations)."""
    valid = np.isfinite(r)
    n = np.maximum(valid.sum(0), 1)
    sr, sa = np.sign(np.nan_to_num(r)), np.sign(a)
    obs = ((sr == sa[:, None]) & valid).sum(0) / n
    null = (((sr[None] == sa[perms][:, :, None]) & valid[None]).sum(1) / n).T
    return obs, null


def family_hit(r: np.ndarray, a: np.ndarray, perms: np.ndarray) -> bool:
    """Whether any cell read by at least one opening is family-wise significant at 5%."""
    live = np.isfinite(r).any(0)
    obs, null = agreement(r[:, live], a, perms)
    return bool((decode.standardised_family_p(obs, null)[1] < 0.05).any())


def expected_share(p: float, n: int) -> float:
    """The mean of the larger of the two answers' shares over ``n`` fillers, each answer drawn
    with probability ``p``."""
    return sum(math.comb(n, k) * p**k * (1 - p) ** (n - k) * max(k, n - k) / n
               for k in range(n + 1))  # fmt: skip


def consistency(first: np.ndarray) -> np.ndarray:
    """Each opening's larger share of its fillers giving one answer, from ``first`` (..., episodes),
    1 where an episode answers the pair's first word, the episodes in blocks of an opening's
    fillers."""
    share = first.reshape(*first.shape[:-1], -1, FILLERS).mean(-1)
    out: np.ndarray = np.maximum(share, 1 - share)
    return out


def behaviour(first: np.ndarray, pair_o: np.ndarray, pair_e: np.ndarray, perms: np.ndarray
              ) -> dict[str, Any]:  # fmt: skip
    """The behavioural reading's statistic, the mean over openings of the larger share less the
    share the pair's pooled rate gives, overall and by pair, with its null over ``perms``, the
    episodes' answers permuted within pair, which keeps every pair's pooled rate."""
    rate = {p: float(first[pair_e == p].mean()) for p in np.unique(pair_o)}
    exp = np.array([expected_share(rate[p], FILLERS) for p in pair_o])
    obs = consistency(first) - exp
    null = consistency(first[perms]) - exp  # (perms, openings)
    out: dict[str, Any] = {
        "statistic": float(obs.mean()),
        "p": float(((null.mean(1) >= obs.mean() - 1e-12).sum() + 1) / (len(perms) + 1)),
        "by_opening": obs,
        "pairs": {},
    }
    for p in np.unique(pair_o):
        o = pair_o == p
        out["pairs"][str(p)] = {
            "pooled_rate_first_word": rate[p],
            "share": float((obs[o] + exp[o]).mean()),
            "expected": float(exp[o].mean()),
            "p": float(
                ((null[:, o].mean(1) >= obs[o].mean() - 1e-12).sum() + 1) / (len(perms) + 1)
            ),
            "standing_preference_only": rate[p] in (0.0, 1.0),
        }
    return out


POS0 = "cue, last token"
LABEL_ANSWER_AXIS = (
    "an axis fitted within each pair on half the silent episodes, labelled by the model's eventual "
    "answer, with the difference of means, and read on the other half, able to decode the answer's "
    "own computation at late bands. In the gate the difference of means found a planted signal "
    "only at 1 SD, in both models (D-305). A null on this axis is reported as possibly a lack of "
    "power."
)


class Folds:
    """The answer-trained axis's halves: within each pair, the silent templates split in two by a
    seeded draw, each half read by the axis fitted on the other, and the Gram matrices that give
    the difference-of-means axis's read for any labels."""

    def __init__(self, pair_e: np.ndarray, templates: np.ndarray, n_pos: int, n_l: int) -> None:
        rng = np.random.default_rng([SEED, 8])
        self.folds: list[tuple[np.ndarray, np.ndarray]] = []
        for p in np.unique(pair_e):
            h0, h1 = decode.halves(list(templates[pair_e == p]), rng)
            for tr, te in ((h0, h1), (h1, h0)):
                in_pair = pair_e == p
                train = np.flatnonzero(in_pair & np.isin(templates, list(tr)))
                test = np.flatnonzero(in_pair & np.isin(templates, list(te)))
                self.folds.append((train, test))
        self.cross = [np.zeros((n_pos, n_l, len(te), len(tr))) for tr, te in self.folds]
        self.train = [np.zeros((n_pos, n_l, len(tr), len(tr))) for tr, _ in self.folds]

    def add(self, k: int, i: int, x: np.ndarray) -> None:
        for f, (tr, te) in enumerate(self.folds):
            self.cross[f][k, i] = x[te] @ x[tr].T
            self.train[f][k, i] = x[tr] @ x[tr].T

    def reads(self, diff: np.ndarray, n_open: int) -> np.ndarray:
        """Each opening's mean read on its pair's answer-trained unit axis, (openings, positions,
        layers), NaN where the training half has only one answer."""
        n_pos, n_l = self.cross[0].shape[:2]
        out = np.full((n_open, n_pos, n_l), np.nan)
        lab = np.sign(diff)
        for f, (tr, te) in enumerate(self.folds):
            y = lab[tr]
            n_pos_, n_neg = int((y > 0).sum()), int((y < 0).sum())
            if n_pos_ == 0 or n_neg == 0:
                continue
            w = np.where(y > 0, 1.0 / n_pos_, -1.0 / n_neg)
            norm = np.sqrt(np.einsum("klij,i,j->kl", self.train[f], w, w))
            r = (self.cross[f] @ w) / np.where(norm > 0, norm, np.nan)[..., None]
            out[np.unique(te // FILLERS)] = (
                r.reshape(n_pos, n_l, -1, FILLERS).mean(-1).transpose(2, 0, 1)
            )
        return out


def collect_reads(name: str, d: Path, meta: dict[str, Any]) -> tuple[np.ndarray, Folds]:
    """The reads that need no answer: every opening's mean read at every position and layer on
    its pair's axis from S2's given-choice episodes, fitted on all 40 of the pair's episodes with
    the gate's estimator, positive towards the pair's first word, and the answer-trained axis's
    Gram matrices."""
    s2, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    assert s2meta["bands"] == meta["bands"]
    est = json.loads((OUT / "gate3.json").read_text(encoding="utf-8"))["estimator"]
    word, _ = tw.labels_of(s2meta)
    pairs2 = np.asarray(s2meta["pairs"])
    pair_e = np.asarray(meta["pairs"])
    early = np.load(d / "early.npy", mmap_mode="r")
    bands = np.load(d / "bands.npy", mmap_mode="r")
    n_pos, n_l = 1 + len(meta["bands"]), early.shape[1]
    n_open = meta["episodes"] // FILLERS
    out = np.zeros((n_open, n_pos, n_l))
    folds = Folds(pair_e, np.asarray(meta["templates"]), n_pos, n_l)
    for k in range(n_pos):
        for i in range(n_l):
            x = np.asarray(early[:, i] if k == 0 else bands[:, k - 1, i], np.float64)
            x2 = s2["points"][:, 1, i] if k == 0 else s2["bands"][:, k - 1, i]
            for p in np.unique(pair_e):
                rows, pe = pairs2 == p, np.flatnonzero(pair_e == p)
                w = decode.fit(x2[rows].astype(np.float64), word[rows], est)
                out[pe[::FILLERS] // FILLERS, k, i] = (
                    (x[pe] @ (w / np.linalg.norm(w))).reshape(-1, FILLERS).mean(1)
                )
            folds.add(k, i, x)
    return out, folds


def cells(r: np.ndarray, a: np.ndarray, perms: np.ndarray, pair_o: np.ndarray, *,
          positions: list[str], seed: int) -> list[dict[str, Any]]:  # fmt: skip
    """Every cell's agreement, its p and family-wise p over the cells read, its interval over
    resampled pairs and its agreement within each pair, for reads ``r`` (openings, positions,
    layers) and centred answers ``a``."""
    n_l = r.shape[2]
    flat = r.reshape(len(r), -1)
    live = np.isfinite(flat).any(0)
    single, family = np.full(flat.shape[1], np.nan), np.full(flat.shape[1], np.nan)
    obs, null = agreement(flat[:, live], a, perms)
    single[live], family[live] = decode.standardised_family_p(obs, null)
    hits = np.where(np.isfinite(flat), np.sign(np.nan_to_num(flat)) == np.sign(a)[:, None], np.nan)
    out = []
    for c in range(flat.shape[1]):
        k, i = divmod(c, n_l)
        rec: dict[str, Any] = {"where": positions[k], "layer": i, "read": bool(live[c])}
        if live[c]:
            h = hits[:, c]
            rec.update({
                "agreement": float(np.nanmean(h)), "p": float(single[c]),
                "p_family": float(family[c]),
                "interval": decode.family_interval(h, list(pair_o),
                                                   np.random.default_rng([SEED, seed, c])),
                "by_pair": {str(p): (float(np.nanmean(h[pair_o == p]))
                                     if np.isfinite(h[pair_o == p]).any() else None)
                            for p in np.unique(pair_o)},
            })  # fmt: skip
        out.append(rec)
    return out


def earliest(cs: list[dict[str, Any]], positions: list[str]) -> dict[str, Any]:
    """The earliest position with a cell family-wise significant at 5%, and its layers."""
    for pos in positions:
        layers = [c["layer"] for c in cs if c["where"] == pos and c["read"]
                  and c["p_family"] < 0.05]  # fmt: skip
        if layers:
            return {"where": pos, "layers": layers}
    return {"where": None, "layers": []}


def read(name: str) -> int:  # noqa: PLR0915
    t0 = time.time()
    d = cdir(name)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    n_eps = meta["episodes"]
    opening = np.arange(n_eps) // FILLERS
    pair_e = np.asarray(meta["pairs"])
    pair_o = pair_e[::FILLERS]
    positions = [POS0, *meta["bands"]]
    with np.errstate(invalid="ignore"):
        reads, folds = collect_reads(name, d, meta)
    r_all = centred(reads.reshape(len(pair_o), -1), pair_o).reshape(reads.shape)
    r0 = r_all[:, 0]  # the primary, the cue's last token
    rng = np.random.default_rng([SEED, 5])
    perm_o, perm_e = within(pair_o, rng, PERMS), within(pair_e, rng, PERMS)
    flat = r_all.reshape(len(pair_o), -1)

    def answer(draw: int) -> np.ndarray:
        return centred(np.random.default_rng([SEED, 100, draw]).standard_normal(len(pair_o)),
                       pair_o)  # fmt: skip

    def answer_axis_hit(draw: int) -> bool:
        g = np.random.default_rng([SEED, 300, draw])
        diff = np.repeat(g.standard_normal(len(pair_o)), FILLERS) + g.standard_normal(n_eps)
        with np.errstate(invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            r = centred(folds.reads(diff, len(pair_o)).reshape(len(pair_o), -1), pair_o)
        a = centred(np.bincount(opening, weights=diff) / FILLERS, pair_o)
        return family_hit(r, a, perm_o)

    def behave_hit(draw: int) -> bool:
        first = (np.random.default_rng([SEED, 200, draw]).random(n_eps) < 0.5).astype(float)
        return bool(behaviour(first, pair_o, pair_e, perm_e)["p"] < 0.05)

    cal = {
        "agreement": decode.calibrate_banded(lambda k: family_hit(r0, answer(k), perm_o), DRAWS),
        "agreement_by_band": decode.calibrate_banded(lambda k: family_hit(flat, answer(k), perm_o),
                                                     DRAWS),
        "answer_axis": decode.calibrate_banded(answer_axis_hit, DRAWS),
        "behaviour": decode.calibrate_banded(behave_hit, DRAWS),
    }  # fmt: skip
    print(name, "calibration", {k: v["false_alarms"] for k, v in cal.items()}, flush=True)
    rec: dict[str, Any] = {"model": name, "calibration": cal, "positions": positions,
                           "early_read_same_across_fillers_max_abs":
                               meta["early_read_same_across_fillers_max_abs"]}  # fmt: skip
    # the real answers are read from here on
    out = np.load(d / "readout.npy")
    diff, share, top = out[:, 0], out[:, 1], out[:, 2]
    first = (diff > 0).astype(float)
    tops = {str(p): float(top[pair_e == p].mean()) for p in np.unique(pair_e)}
    rec["answers"] = {
        "share_first_word": float(first.mean()),
        "two_word_share_median": float(np.median(share)),
        "top_token_in_pair": float(top.mean()),
        "pairs_flagged_top_token_below_80": sorted(p for p, v in tops.items() if v < TOP_FLAG),
        "top_token_in_pair_by_pair": tops,
    }
    a = centred(np.bincount(opening, weights=diff) / FILLERS, pair_o)
    if cal["agreement"]["passes"]:
        rec["agreement"] = cells(r_all[:, :1], a, perm_o, pair_o, positions=positions, seed=6)
    if cal["agreement_by_band"]["passes"]:
        by_band = cells(r_all, a, perm_o, pair_o, positions=positions, seed=9)
        rec["agreement_by_band"] = {"cells": by_band, "earliest": earliest(by_band, positions)}
    if cal["answer_axis"]["passes"]:
        with np.errstate(invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            r = centred(folds.reads(diff, len(pair_o)).reshape(len(pair_o), -1),
                        pair_o).reshape(reads.shape)  # fmt: skip
        axis_cells = cells(r, a, perm_o, pair_o, positions=positions, seed=10)
        rec["answer_axis"] = {
            "label": LABEL_ANSWER_AXIS,
            "estimator": "mean",
            "cells": axis_cells,
            "earliest": earliest(axis_cells, positions),
        }
    if cal["behaviour"]["passes"]:
        b = behaviour(first, pair_o, pair_e, perm_e)
        b["interval"] = decode.family_interval(b.pop("by_opening"), list(pair_o),
                                               np.random.default_rng([SEED, 7]))  # fmt: skip
        rec["behaviour"] = b
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s7_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-298", "D-300", "D-302", "D-304", "D-305"],
        "label": "a pilot reading on 2 to 3B models with an arbitrary choice, its intervals set by "
                 "the 10 development pairs",
        "gap": GAP, "seed": SEED, "fillers": FILLERS, "draws": DRAWS, "permutations": PERMS,
        "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s7_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s7_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                        encoding="utf-8")  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] in ("collect", "read"):
        return (collect if argv[1] == "collect" else read)(argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    print("collect MODEL, read MODEL or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
