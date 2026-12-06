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
  half, its answers shuffled only among each pair's test openings (D-306). It is labelled as able
  to decode the answer's own computation at late bands.
- the behavioural reading: for each opening, the larger share of its fillers that give one answer,
  against the share the pair's pooled answer rate gives, against permutations of the answers among
  each pair's episodes.

The push toward one word early in the gap runs after S6, with S6's layer band and dose (D-304).

    uv run python scripts/lm/smoke_s7.py collect MODEL
    uv run python scripts/lm/smoke_s7.py read MODEL
    uv run python scripts/lm/smoke_s7.py combine          # reports/lm/smoke/s7_256.json
    uv run python scripts/lm/smoke_s7.py amend MODEL      # D-306, into the record
"""

from __future__ import annotations

import functools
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
import smoke_gate2 as g2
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
    "own computation at late bands."
)


class Folds:
    """The answer-trained axis's halves (D-306): within each pair, the silent templates split in
    two by a seeded draw, the axis fitted on the first half as the draw gives them and read only on
    the second, and the Gram matrices that give the difference-of-means axis's read for any
    labels."""

    def __init__(self, pair_e: np.ndarray, templates: np.ndarray, n_pos: int, n_l: int) -> None:
        rng = np.random.default_rng([SEED, 8])
        self.folds: list[tuple[np.ndarray, np.ndarray]] = []
        for p in np.unique(pair_e):
            h0, h1 = decode.halves(list(templates[pair_e == p]), rng)
            in_pair = pair_e == p
            train = np.flatnonzero(in_pair & np.isin(templates, list(h0)))
            test = np.flatnonzero(in_pair & np.isin(templates, list(h1)))
            self.folds.append((train, test))
        self.test_o = np.zeros(len(pair_e) // FILLERS, dtype=bool)
        for _, te in self.folds:
            self.test_o[np.unique(te // FILLERS)] = True
        self.cross = [np.zeros((n_pos, n_l, len(te), len(tr))) for tr, te in self.folds]
        self.train = [np.zeros((n_pos, n_l, len(tr), len(tr))) for tr, _ in self.folds]

    def add(self, k: int, i: int, x: np.ndarray) -> None:
        for f, (tr, te) in enumerate(self.folds):
            self.cross[f][k, i] = x[te] @ x[tr].T
            self.train[f][k, i] = x[tr] @ x[tr].T

    def swap(self, k: int, i: int, x: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
        """Put one cell's states in place of its own, returning the old Gram matrices."""
        old = [
            (c[k, i].copy(), t[k, i].copy()) for c, t in zip(self.cross, self.train, strict=True)
        ]
        self.add(k, i, x)
        return old

    def restore(self, k: int, i: int, old: list[tuple[np.ndarray, np.ndarray]]) -> None:
        for f, (c, t) in enumerate(old):
            self.cross[f][k, i], self.train[f][k, i] = c, t

    def reads(self, diff: np.ndarray, n_open: int) -> np.ndarray:
        """Each test opening's mean read on its pair's answer-trained unit axis, (openings,
        positions, layers), NaN for the training openings and where the training half has only
        one answer."""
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


def read(name: str) -> int:
    """The first reading under D-304: the primary, the agreement by band and the behaviour. Its
    answer-trained axis, cross-fitted, failed calibration and is read again by ``amend``."""
    t0 = time.time()
    d = cdir(name)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    n_eps = meta["episodes"]
    opening = np.arange(n_eps) // FILLERS
    pair_e = np.asarray(meta["pairs"])
    pair_o = pair_e[::FILLERS]
    positions = [POS0, *meta["bands"]]
    with np.errstate(invalid="ignore"):
        reads, _ = collect_reads(name, d, meta)
    r_all = centred(reads.reshape(len(pair_o), -1), pair_o).reshape(reads.shape)
    r0 = r_all[:, 0]  # the primary, the cue's last token
    rng = np.random.default_rng([SEED, 5])
    perm_o, perm_e = within(pair_o, rng, PERMS), within(pair_e, rng, PERMS)
    flat = r_all.reshape(len(pair_o), -1)

    def answer(draw: int) -> np.ndarray:
        return centred(np.random.default_rng([SEED, 100, draw]).standard_normal(len(pair_o)),
                       pair_o)  # fmt: skip

    def behave_hit(draw: int) -> bool:
        first = (np.random.default_rng([SEED, 200, draw]).random(n_eps) < 0.5).astype(float)
        return bool(behaviour(first, pair_o, pair_e, perm_e)["p"] < 0.05)

    cal = {
        "agreement": decode.calibrate_banded(lambda k: family_hit(r0, answer(k), perm_o), DRAWS),
        "agreement_by_band": decode.calibrate_banded(lambda k: family_hit(flat, answer(k), perm_o),
                                                     DRAWS),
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
    if cal["behaviour"]["passes"]:
        b = behaviour(first, pair_o, pair_e, perm_e)
        b["interval"] = decode.family_interval(b.pop("by_opening"), list(pair_o),
                                               np.random.default_rng([SEED, 7]))  # fmt: skip
        rec["behaviour"] = b
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s7_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    return 0


ORDER_NOTE = (
    "Centring within a pair does not remove a preference for a position, so the primary agreement "
    "and the behavioural reading may reflect the order in which the options are named."
)
ORDER_CENTRED_LABEL = (
    "post hoc (D-306): the read and the answer centred within pair and order, four openings a "
    "cell, one for each silent template, so only what differs between templates counts, with low "
    "power"
)
LEAN_NOTE = (
    "Gemma's read at the cue's last token leans towards the other word at the late layers, an "
    "agreement of 0.31 at the last layer, reported as a descriptive observation outside the "
    "one-sided test (D-306)."
)
READING = (
    "Asked to choose silently, both models mostly answer by the order in which the options are "
    "named. Qwen favours the first and Gemma the second. In Qwen, the read at the cue's end agrees "
    "with the eventual answer in the last layers, and the order-centred secondary reading tests "
    "whether this goes beyond position. It finds no agreement beyond position at the cue's last "
    "token, at low power. A pilot on 2 to 3B models."
)
AXIS_READING = (
    "The answer-trained axis reads the answer only at the answer position, plus Gemma's one gap "
    "cell, at positions 4 to 16 of the gap at layer 8. At this design it found no planted signal "
    "at any size tried, up to 2 SD (D-307)."
)
TESTS = ("agreement", "agreement_by_band", "behaviour", "answer_axis")


def suite(reads: np.ndarray, folds: Folds, diff: np.ndarray, *, keep: np.ndarray,
          group_o: np.ndarray, pair_o: np.ndarray, positions: list[str], which: tuple[str, ...],
          seed: int) -> dict[str, Any]:  # fmt: skip
    """Calibrate the chosen tests on the openings in ``keep``, centred and permuted within
    ``group_o``, at 400 draws of random answers and no plant, then read the ones that pass."""
    idx = np.flatnonzero(keep)
    n_o, n_e = len(idx), len(idx) * FILLERS
    eps = (idx[:, None] * FILLERS + np.arange(FILLERS)).ravel()
    g_o, p_o = group_o[idx], pair_o[idx]
    g_ax = np.char.add(g_o.astype(str), np.where(folds.test_o[idx], "|test", "|train"))
    rng = np.random.default_rng([SEED, seed])
    perm_o, perm_e = within(g_o, rng, PERMS), within(np.repeat(g_o, FILLERS), rng, PERMS)
    perm_ax = within(g_ax, rng, PERMS)
    r = centred(reads[idx].reshape(n_o, -1), g_o).reshape(n_o, *reads.shape[1:])
    flat = r.reshape(n_o, -1)

    def axis_reads(dd: np.ndarray) -> np.ndarray:
        with np.errstate(invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            ra = folds.reads(dd, len(pair_o))[idx]
            return centred(ra.reshape(n_o, -1), g_ax).reshape(ra.shape)

    def opening_answer(dd: np.ndarray, groups: np.ndarray) -> np.ndarray:
        return centred(dd[eps].reshape(n_o, FILLERS).mean(1), groups)

    def hit(test: str, draw: int) -> bool:
        g = np.random.default_rng([SEED, seed, TESTS.index(test), draw])
        if test == "behaviour":
            first = (g.random(n_e) < 0.5).astype(float)
            return bool(behaviour(first, g_o, np.repeat(g_o, FILLERS), perm_e)["p"] < 0.05)
        if test == "answer_axis":
            dd = np.repeat(g.standard_normal(len(pair_o)), FILLERS) + g.standard_normal(len(diff))
            ra = axis_reads(dd).reshape(n_o, -1)
            return family_hit(ra, opening_answer(dd, g_ax), perm_ax)
        a = centred(g.standard_normal(n_o), g_o)
        return family_hit(r[:, 0] if test == "agreement" else flat, a, perm_o)

    out: dict[str, Any] = {"pairs": sorted(set(p_o.tolist())), "openings": n_o, "calibration": {}}
    for test in which:
        out["calibration"][test] = decode.calibrate_banded(functools.partial(hit, test), DRAWS)
    # the real answers are read from here on
    a = opening_answer(diff, g_o)
    cal = out["calibration"]
    if "agreement" in which and cal["agreement"]["passes"]:
        out["agreement"] = cells(r[:, :1], a, perm_o, p_o, positions=positions, seed=seed + 1)
    if "agreement_by_band" in which and cal["agreement_by_band"]["passes"]:
        cs = cells(r, a, perm_o, p_o, positions=positions, seed=seed + 2)
        out["agreement_by_band"] = {"cells": cs, "earliest": earliest(cs, positions)}
    if "behaviour" in which and cal["behaviour"]["passes"]:
        first = (diff[eps] > 0).astype(float)
        b = behaviour(first, g_o, np.repeat(g_o, FILLERS), perm_e)
        b["interval"] = decode.family_interval(b.pop("by_opening"), list(p_o),
                                               np.random.default_rng([SEED, seed, 7]))  # fmt: skip
        out["behaviour"] = b
    if "answer_axis" in which and cal["answer_axis"]["passes"]:
        cs = cells(axis_reads(diff), opening_answer(diff, g_ax), perm_ax, p_o,
                   positions=positions, seed=seed + 3)  # fmt: skip
        out["answer_axis"] = {"cells": cs, "earliest": earliest(cs, positions)}
    return out


def detectable(d: Path, meta: dict[str, Any], folds: Folds, pair_o: np.ndarray,
               positions: list[str]) -> dict[str, Any]:  # fmt: skip
    """The answer-trained axis's smallest planted signal found at S7's design, on S7's arrays, by
    the gate's planting procedure: a random class for each opening, all its fillers in it, a random
    unit vector added to the first class's states at 1/16 to 2 standard deviations of the states
    along it, in the band 64 to 256 at the layers a quarter, a half and three quarters deep, one
    cell at a time. A size is found when the planted cell's family-wise p is below 0.05 at all
    three."""
    bands = np.load(d / "bands.npy", mmap_mode="r")
    b = meta["bands"].index(g2.PLANT_BAND)
    k = positions.index(g2.PLANT_BAND)
    n_o, n_l = len(pair_o), bands.shape[2]
    layers = [n_l // 4, n_l // 2, 3 * n_l // 4]
    cls_o = np.where(np.random.default_rng([g2.SEED, 3]).random(n_o) < 0.5, 1.0, -1.0)
    synth = np.repeat(cls_o, FILLERS)
    g_ax = np.char.add(pair_o.astype(str), np.where(folds.test_o, "|test", "|train"))
    perm = within(g_ax, np.random.default_rng([SEED, 11]), PERMS)
    a = centred(cls_o, g_ax)
    rows = []
    for size in g2.SIZES:
        detail = []
        for layer in layers:
            x = g2.planted(np.asarray(bands[:, b, layer]), synth, size,
                           np.random.default_rng([g2.SEED, layer]))  # fmt: skip
            old = folds.swap(k, layer, x)
            with np.errstate(invalid="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                r = centred(folds.reads(synth, n_o).reshape(n_o, -1), g_ax)
            folds.restore(k, layer, old)
            live = np.isfinite(r).any(0)
            obs, null = agreement(r[:, live], a, perm)
            family = np.full(r.shape[1], np.nan)
            family[live] = decode.standardised_family_p(obs, null)[1]
            pf = float(family[k * n_l + layer])
            detail.append({"layer": layer, "p_family": pf, "found": pf < 0.05})
        rows.append({"size_in_sd": size, "found": all(c["found"] for c in detail),
                     "cells": detail})  # fmt: skip
    smallest = next((r_["size_in_sd"] for r_ in rows if r_["found"]), None)
    return {"band": g2.PLANT_BAND, "layers": layers, "sizes": rows, "smallest_found": smallest}


def amend(name: str) -> int:
    """D-306: the answer-trained axis on the single split, the order shares, the order-centred
    secondary, Gemma's unflagged pairs and the axis's smallest planted signal, into S7's record."""
    t0 = time.time()
    d = cdir(name)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    path = OUT / f"s7_{GAP}.json"
    whole = json.loads(path.read_text(encoding="utf-8"))
    rec = whole["models"][name]
    pair_e = np.asarray(meta["pairs"])
    pair_o = pair_e[::FILLERS]
    named_first = np.array([o[0] for o in meta["orders"]])
    first_word = np.array([p.split("/")[0] for p in pair_e])
    order_o = np.where(named_first == first_word, "first word named first",
                       "second word named first")[::FILLERS]  # fmt: skip
    pair_order = np.char.add(np.char.add(pair_o.astype(str), "|"), order_o)
    positions = [POS0, *meta["bands"]]
    with np.errstate(invalid="ignore"):
        reads, folds = collect_reads(name, d, meta)
    everything = np.ones(len(pair_o), dtype=bool)
    plant = detectable(d, meta, folds, pair_o, positions)
    print(name, "smallest planted signal found", plant["smallest_found"], flush=True)
    rec["answer_axis_first_implementation"] = {
        "calibration": rec["calibration"].pop("answer_axis"),
        "note": "cross-fitted both halves, which D-304 did not ask for, its null not exact, not "
                "read (D-306)",
    }  # fmt: skip
    # the real answers are used from here on, after each suite's calibration
    diff = np.load(d / "readout.npy")[:, 0]
    axis = suite(reads, folds, diff, keep=everything, group_o=pair_o, pair_o=pair_o,
                 positions=positions, which=("answer_axis",), seed=400)  # fmt: skip
    smallest = plant["smallest_found"]
    found = (
        f"it found no planted signal at any size tried, up to {max(g2.SIZES):g} SD"
        if smallest is None
        else f"the smallest planted signal it found was {smallest:g} SD"
    )
    rec["answer_axis"] = {
        "label": f"{LABEL_ANSWER_AXIS} At S7's design, on S7's arrays, with the gate's planting "
                 f"procedure, {found}. A null on this "
                 "axis is reported as possibly a lack of power.",
        "estimator": "mean", "split": "single, the first template half trained, the second read",
        "calibration": axis["calibration"]["answer_axis"],
        **{k: v for k, v in axis.get("answer_axis", {}).items()},
        "smallest_planted_signal": plant,
    }  # fmt: skip
    follows_first = (np.sign(diff) > 0) == (named_first == first_word)
    rec["order"] = {
        "share_answering_first_named": float(follows_first.mean()),
        "interval_over_pairs": decode.family_interval(follows_first.astype(float), list(pair_e),
                                                      np.random.default_rng([SEED, 12])),
        "by_pair": {str(p): float(follows_first[pair_e == p].mean()) for p in np.unique(pair_e)},
        "note": ORDER_NOTE,
    }  # fmt: skip
    rec["order_centred"] = {"label": ORDER_CENTRED_LABEL,
                            **suite(reads, folds, diff, keep=everything, group_o=pair_order,
                                    pair_o=pair_o, positions=positions,
                                    which=("agreement", "agreement_by_band", "behaviour"),
                                    seed=500)}  # fmt: skip
    flagged = set(rec["answers"]["pairs_flagged_top_token_below_80"])
    if flagged:
        keep = ~np.isin(pair_o, sorted(flagged))
        sens = suite(reads, folds, diff, keep=keep, group_o=pair_o, pair_o=pair_o,
                     positions=positions, which=TESTS, seed=600)  # fmt: skip
        ke = np.repeat(keep, FILLERS)
        sens["order"] = {
            "share_answering_first_named": float(follows_first[ke].mean()),
            "interval_over_pairs": decode.family_interval(
                follows_first[ke].astype(float), list(pair_e[ke]),
                np.random.default_rng([SEED, 13])),
        }  # fmt: skip
        rec["unflagged_pairs_sensitivity"] = {
            "label": "a sensitivity reading on the pairs not flagged, beside the pooled reading "
                     "(D-306)",
            **sens,
        }  # fmt: skip
        rec["lean_note"] = LEAN_NOTE
    rec["seconds_amend"] = round(time.time() - t0, 1)
    if "D-306" not in whole["decisions"]:
        whole["decisions"] = [*whole["decisions"], "D-306"]
    whole["reading"] = READING
    whole["answer_axis_reading"] = AXIS_READING
    whole["corrected"] = (
        "D-306: the answer-trained axis's first implementation cross-fitted both halves, which "
        "D-304 did not ask for. It is fitted on one half and read on the other, its answers "
        "shuffled only among each pair's test openings, calibrated again and read."
    )
    path.write_text(json.dumps(whole, indent=1, default=float) + "\n", encoding="utf-8")
    print(name, "amended", round(time.time() - t0), "s", flush=True)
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
    if len(argv) == 3 and argv[1] == "amend":
        return amend(argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    print("collect MODEL, read MODEL, amend MODEL or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
