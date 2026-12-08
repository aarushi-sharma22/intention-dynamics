"""The twin readings' collection and cell measures under D-295 and D-296, shared by the gate and
S2's rerun (`docs/lm/2026-12-01_lm_smoke_spec.md`).

Collection: for one model and gap, 400 transcript episodes in twin pairs, 20 for each development
pair over its templates, the options' order and the filler's source half alternating, and a control
twin wherever the template has another of equal cue length. Every layer's band means and the states
at the instructed word and the cue's last token are saved in half precision under `data/lm_smoke/`,
outside git, with the episodes' description beside them, and the model is unloaded.

Cell measures, for one cell's states:

- decoder-free: the median twin difference's norm over the median control difference's, with its
  interval over families, and the mean oriented twin difference's norm with its within-twin null;
- the decoder: each pair's unit axis from the other half of its templates, d prime of the projected
  twin differences, the 95th percentile of 200 random unit directions' absolute d prime, twin-scored
  accuracy, the midpoint rule and the area under the curve;
- the placebo: an axis on the twin pairs' averages with the source half as its label, read by its
  absolute d prime against the same reference.
"""

from __future__ import annotations

import gc
import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import torch

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "lm_smoke"
TWINS_PER_PAIR = 20
PERMS = 2000
RANDOM_DIRECTIONS = 200


def build(tok: Any, frm: task.Frame, dev: holdout.Development, corpus: fillers.Corpus,  # noqa: PLR0917
          rng: np.random.Generator, gap: int
          ) -> tuple[list[task.Episode], list[int], dict[int, task.Episode]]:  # fmt: skip
    a, b = dev.pairs[0]
    cue_len = {
        t: len(tok(tpl.format(chosen=a, first=a, second=b), add_special_tokens=False)["input_ids"])
        for t, tpl in enumerate(dev.hold_templates)
    }
    partner = {t: next((u for u in sorted(cue_len) if u != t and cue_len[u] == cue_len[t]), None)
               for t in cue_len}  # fmt: skip
    eps: list[task.Episode] = []
    halves: list[int] = []
    controls: dict[int, task.Episode] = {}
    for pair in dev.pairs:
        temps = rng.permutation(np.resize(np.arange(len(dev.hold_templates)), TWINS_PER_PAIR))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if k % 2 == 0 else (pair[1], pair[0])
            half = (k // 2) % 2
            chosen = pair[int(rng.integers(2))]
            fill = fillers.filler("transcript", tok, gap, pair, rng=rng, corpus=corpus, half=half)
            tpl = dev.hold_templates[t]
            ep = task.build(tok, frm, template=tpl, template_index=t, pair=pair, order=order,
                            chosen=chosen, filler_ids=fill, kind="transcript")  # fmt: skip
            tw = task.twin(tok, frm, tpl, ep)
            u_opt = partner[t]
            if u_opt is not None:
                u = int(u_opt)
                c = task.build(tok, frm, template=dev.hold_templates[u], template_index=u,
                               pair=pair, order=order, chosen=chosen, filler_ids=fill,
                               kind="transcript")  # fmt: skip
                if len(c.ids) == len(ep.ids):
                    controls[len(eps)] = c
            eps += [ep, tw]
            halves += [half, half]
    return eps, halves, controls


def _slot(a: task.Episode, b: task.Episode) -> int:
    d = [i for i, (x, y) in enumerate(zip(a.ids, b.ids, strict=True)) if x != y]
    assert len(d) == 1
    return d[0]


def _states(m: Any, ep: task.Episode, slot: int, names: list[str]) -> tuple[np.ndarray, np.ndarray]:
    layers = tuple(range(instrument.n_layers(m)))
    bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
    assert list(bd) == names
    pts = np.array([slot, ep.cue[1] - 1])
    _, st = instrument.forward(m, ep, save=(np.concatenate([*bd.values(), pts]), layers))
    w = st[0].shape[-1]
    bands = np.zeros((len(names), len(layers), w), dtype=np.float16)
    points = np.zeros((2, len(layers), w), dtype=np.float16)
    for i in range(len(layers)):
        x = st[i].float()
        k = 0
        for b, name in enumerate(names):
            n = bd[name].size
            bands[b, i] = x[k : k + n].mean(0).cpu().numpy().astype(np.float16)
            k += n
        points[:, i] = x[k : k + 2].cpu().numpy().astype(np.float16)
    return bands, points


def collect(name: str, gap: int, tag: str, seed: int) -> Path:
    """Collect one model at one gap, save the arrays and the description, and unload the model."""
    DATA.mkdir(parents=True, exist_ok=True)
    dev, corpus = holdout.development(), fillers.load_corpus()
    m = models.load(name)
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    rng = np.random.default_rng([seed, gap, sum(map(ord, name))])
    eps, halves, controls = build(m.tokenizer, frm, dev, corpus, rng, gap)
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    n_layers, w = instrument.n_layers(m), m.config.hidden_size
    bands = np.zeros((len(eps), len(names), n_layers, w), dtype=np.float16)
    points = np.zeros((len(eps), 2, n_layers, w), dtype=np.float16)
    rows = sorted(controls)
    cb = np.zeros((len(rows), len(names), n_layers, w), dtype=np.float16)
    cp = np.zeros((len(rows), 2, n_layers, w), dtype=np.float16)
    for e, ep in enumerate(eps):
        s = _slot(ep, eps[e + 1] if e % 2 == 0 else eps[e - 1])
        bands[e], points[e] = _states(m, ep, s, names)
        if e in controls:
            k = rows.index(e)
            cb[k], cp[k] = _states(m, controls[e], s, names)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    commit = subprocess.run(
        git, capture_output=True, text=True, cwd=REPO, check=True
    ).stdout.strip()
    meta = {
        "model": name, "gap": gap, "tag": tag, "seed": seed, "commit": commit, "bands": names,
        "pairs": ["/".join(ep.pair) for ep in eps], "templates": [ep.template for ep in eps],
        "orders": [list(ep.order) for ep in eps], "chosen": [ep.chosen for ep in eps],
        "halves": halves, "control_rows": rows,
        "control_templates": [controls[r].template for r in rows],
        "spellings_scored": {w_: len(v) for w_, v in frm.words.items()},
        "mps_driver_gib": round(torch.mps.driver_allocated_memory() / 2**30, 2),
    }  # fmt: skip
    path = DATA / f"{tag}_{name}_{gap}.npz"
    np.savez(path, bands=bands, points=points, control_bands=cb, control_points=cp)
    path.with_suffix(".json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return path


def load(path: Path) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    arrays = dict(np.load(path))
    meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    return arrays, meta


def labels_of(meta: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """The primary label, the instructed word within its pair, and the secondary, the option named
    first."""
    chosen, pairs, orders = meta["chosen"], meta["pairs"], meta["orders"]
    word = np.array([1 if c == p.split("/")[0] else -1 for c, p in zip(chosen, pairs, strict=True)])
    first = np.array([1 if c == o[0] else -1 for c, o in zip(chosen, orders, strict=True)])
    return word, first


def split_of(meta: dict[str, Any], seed: int) -> dict[str, tuple[set[int], set[int]]]:
    rng = np.random.default_rng([seed, 7])
    pairs, temps = meta["pairs"], meta["templates"]
    return {p: decode.halves([t for q, t in zip(pairs, temps, strict=True) if q == p], rng)
            for p in sorted(set(pairs))}  # fmt: skip


def decoder(x: np.ndarray, labels: np.ndarray, meta: dict[str, Any],  # noqa: PLR0917
            split: dict[str, tuple[set[int], set[int]]], estimator: str, rng: np.random.Generator,
            reference: bool = True, single: bool = False) -> dict[str, Any]:  # fmt: skip
    """The axis's d prime with its random reference, the placebo's, twin-scored accuracy, the
    midpoint rule and the area under the curve, for one cell's episode states ``x``."""
    pairs, temps = meta["pairs"], meta["templates"]
    attr = np.array([1 if h else -1 for h in meta["halves"][0::2]])
    z = decode.unit_projections(x, labels, pairs=pairs, templates=temps, split=split,
                                estimator=estimator, single=single)  # fmt: skip
    proj, mid = decode.crossfit(x, labels, pairs=pairs, templates=temps, split=split,
                                estimator=estimator, single=single)  # fmt: skip
    out: dict[str, Any] = {
        "z": z,
        "dprime": decode.dprime(z),
        "twin_scored": float(np.nanmean(z > 0)) if np.isfinite(z).any() else float("nan"),
        "midpoint": decode.midpoint_accuracy(proj, mid, labels),
        "auc": decode.auc(proj, labels),
    }
    if reference:
        diffs = decode.oriented(x, labels)
        keep = ~np.isnan(z)
        ref = decode.random_reference(diffs, pairs[0::2], keep, rng, RANDOM_DIRECTIONS)
        zp = decode.unit_projections(
            x,
            labels,
            pairs=pairs,
            templates=temps,
            split=split,
            estimator=estimator,
            attribute=attr,
            single=single,
        )
        out["reference_95"] = float(np.quantile(ref, 0.95))
        out["axis_exceeds_reference"] = bool(abs(out["dprime"]) > out["reference_95"])
        out["placebo_dprime"] = decode.dprime(zp)
        out["placebo_exceeds_reference"] = bool(abs(out["placebo_dprime"]) > out["reference_95"])
    return out


def control_ratio(x: np.ndarray, xc: np.ndarray, meta: dict[str, Any], rng: np.random.Generator
                  ) -> dict[str, Any]:  # fmt: skip
    rows = meta["control_rows"]
    twin = np.linalg.norm(x[rows] - x[[r + 1 for r in rows]], axis=-1)
    ctrl = np.linalg.norm(x[rows] - xc, axis=-1)
    fam = [meta["pairs"][r] for r in rows]
    return decode.control_ratio(twin, ctrl, fam, rng)
