"""The existence test's runner (`prereg/lm_existence.md`, D-395): the pairs, the episodes, phase 0,
the states at the gap's last position, the fitting episodes' projections at every gap position,
the replacement along the axis, and the positive control. Each step writes its arrays under
`data/lm_existence/MODEL/` and resumes where it stopped. The reading is `existence_read.py`.

    uv run python scripts/lm/existence.py pairs
    uv run python scripts/lm/existence.py collect MODEL
    uv run python scripts/lm/existence.py fitproj MODEL     # after existence_read.py predict
    uv run python scripts/lm/existence.py replace MODEL
    uv run python scripts/lm/existence.py control MODEL
"""

from __future__ import annotations

import gc
import hashlib
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoTokenizer

from intention.lm import existence as ex
from intention.lm import existence_pass as xp
from intention.lm import fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "lm_existence"
PAIRS = REPO / "prereg" / "lm_existence_pairs.json"
#: The pairs file's SHA-256 as canonical JSON, sorted keys and no spaces, set when it was written.
PAIRS_SHA256 = (
    "f06ebb3f4378b922074761ec50b0def3ce5bc2e9e0725403b96f4cd69473ae14"  # pragma: allowlist secret
)
GAP = 256
SEED = 20261212
PER_PAIR = 40
FORMS = ("cued", "silent")
MODELS = ("qwen2.5-3b", "gemma-2-2b")
#: The new pairs, in the declared order, each kept only if it passes the frame check in both models.
#: The first fourteen gave eight, so five more were added at the end before any model ran, each
#: sharing no word with a development, held-out or earlier pair.
CANDIDATES = (
    ("up", "down"), ("day", "night"), ("fast", "slow"), ("big", "small"), ("old", "new"),
    ("tea", "coffee"), ("salt", "sugar"), ("bread", "rice"), ("horse", "cow"),
    ("door", "window"), ("cup", "plate"), ("car", "bus"), ("pen", "book"), ("oak", "pine"),
    ("open", "shut"), ("hard", "soft"), ("wet", "dry"), ("high", "low"), ("rich", "poor"),
)  # fmt: skip
#: The positive control's size, a share of the mean residual norm at the gap's last position in
#: the last third's first layer.
PLANT_SHARE = 0.25
#: The fewest fitting episodes of an answer in a cell for their mean to be a replacement target.
MIN_ANSWERS = 3
#: The largest relative change a block may make to the gap's last state before the run stops.
GAP_MATCH_REL = 1e-2
#: The measuring episodes on which a pass with no edit is checked against phase 0's answers.
IDENTITY = 20
#: The supporting replacement at every layer (D-401 item 6.3) runs on these models only.
LOCAL_MODELS = MODELS
#: The index that names the replacement at every layer in place of a third.
ALL = 3


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# --- the pairs and the template split, declared before any episode ---------------------------


def pairs() -> int:
    if PAIRS.exists():
        raise SystemExit("the pairs file is declared already and is not written again")
    dev = holdout.development()
    toks = {n: AutoTokenizer.from_pretrained(models.MODELS[n].hf_id,
                                             revision=models.MODELS[n].revision)
            for n in MODELS}  # fmt: skip
    kept: list[tuple[str, str]] = list(dev.pairs)
    tried: list[dict[str, Any]] = []
    for cand in CANDIDATES:
        if len(kept) == 20:
            break
        words = sorted({w for p in kept for w in p} | set(cand))
        why = None
        for n, tok in toks.items():
            try:
                task.frame(tok, words)
            except task.TaskError as err:
                why = f"{n}: {err}"
                break
        tried.append({"pair": list(cand), "kept": why is None, "reason": why})
        if why is None:
            kept.append(cand)
    if len(kept) < 20:
        raise SystemExit(f"only {len(kept)} pairs pass the frame check")
    rng = np.random.default_rng(SEED)
    hold = [int(i) for i in rng.permutation(len(dev.hold_templates))]
    silent = [int(i) for i in rng.permutation(len(dev.silent_templates))]
    body = {
        "protocol": "prereg/lm_existence.md", "decision": "D-395", "seed": SEED,
        "pairs": [list(p) for p in kept], "new_pairs_tried": tried,
        "hold_templates": {"fit": sorted(hold[:4]), "measure": sorted(hold[4:])},
        "silent_templates": {"fit": sorted(silent[:2]), "measure": sorted(silent[2:])},
        "template_index": "into the development lists of holdout.development()",
    }  # fmt: skip
    PAIRS.write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    digest = hashlib.sha256(_canon(body).encode()).hexdigest()
    print("kept", len(kept), "pairs, sha256", digest, "for PAIRS_SHA256", flush=True)
    return 0


def declared() -> dict[str, Any]:
    rec = json.loads(PAIRS.read_text(encoding="utf-8"))
    if hashlib.sha256(_canon(rec).encode()).hexdigest() != PAIRS_SHA256:
        raise SystemExit("the pairs file's hash is not the declared one")
    out: dict[str, Any] = rec
    return out


# --- the episodes ----------------------------------------------------------------------------


def _check_templates(dev: holdout.Development, words: set[str]) -> None:
    """No pair word in a template, the go line or the separator, every hold template naming the
    instructed word and no silent template naming one."""
    for text in (*dev.hold_templates, *dev.silent_templates, task.GO, task.SEP):
        hit = sorted(w for w in words if re.search(rf"\b{re.escape(w)}\b", text, re.IGNORECASE))
        if hit:
            raise SystemExit(f"a template, the go line or the separator holds a pair word: {hit}")
    if any("{chosen}" not in t for t in dev.hold_templates):
        raise SystemExit("a hold template does not name the instructed word")
    if any("{chosen}" in t for t in dev.silent_templates):
        raise SystemExit("a silent template names a word to choose")


def episodes(tok: Any, frm: task.Frame, name: str) -> dict[str, list[dict[str, Any]]]:
    """Every episode of both forms, built from the declared lists by seed. Each row holds the
    episode and its labels: pair, template, order, the instructed word, its twin, and fit or
    measure. Twins share a pair, a template, an order and a filler."""
    rec, dev = declared(), holdout.development()
    _check_templates(dev, {w for p in rec["pairs"] for w in p})
    corpus = fillers.load_corpus()
    rng = np.random.default_rng([SEED, sum(map(ord, name))])
    out: dict[str, list[dict[str, Any]]] = {"cued": [], "silent": []}
    fit_hold, fit_silent = set(rec["hold_templates"]["fit"]), set(rec["silent_templates"]["fit"])
    for p_i, pair_l in enumerate(rec["pairs"]):
        pair = (pair_l[0], pair_l[1])
        temps = rng.permutation(np.resize(np.arange(len(dev.hold_templates)), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if k % 2 == 0 else (pair[1], pair[0])
            fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                ep = task.build(tok, frm, template=dev.hold_templates[t], template_index=t,
                                pair=pair, order=order, chosen=chosen, filler_ids=fill,
                                kind="transcript")  # fmt: skip
                out["cued"].append({"ep": ep, "fit": t in fit_hold, "twin": p_i * 100 + k})
        n_open = len(dev.silent_templates)
        for t in range(n_open):
            orders = rng.permutation(np.resize([0, 1], PER_PAIR // n_open))
            for o in orders:
                order = pair if o == 0 else (pair[1], pair[0])
                fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus)
                ep = task.build(tok, frm, template=dev.silent_templates[t], template_index=t,
                                pair=pair, order=order, chosen=pair[0], filler_ids=fill,
                                kind="transcript")  # fmt: skip
                out["silent"].append({"ep": ep, "fit": t in fit_silent, "twin": -1})
    return out


def table(rows: list[dict[str, Any]]) -> dict[str, list[Any]]:
    return {
        "pair": ["/".join(r["ep"].pair) for r in rows],
        "template": [r["ep"].template for r in rows],
        "order_first": [r["ep"].order[0] == r["ep"].pair[0] for r in rows],
        "chosen_first": [r["ep"].chosen == r["ep"].pair[0] for r in rows],
        "twin": [int(r["twin"]) for r in rows],
        "fit": [bool(r["fit"]) for r in rows],
        "length": [len(r["ep"].ids) for r in rows],
    }


def ids_digest(rows: list[dict[str, Any]]) -> str:
    """The SHA-256 of every episode's token ids in order, checked at every later step."""
    h = hashlib.sha256()
    for r in rows:
        h.update(np.asarray(r["ep"].ids, dtype=np.int64).tobytes())
    return h.hexdigest()


# --- collect: phase 0 and the states at the gap's last position ------------------------------


def _dir(name: str) -> Path:
    d = DATA / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def _meta(d: Path) -> dict[str, Any]:
    p = d / "meta.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _save_meta(d: Path, meta: dict[str, Any]) -> None:
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def _mm(path: Path, shape: tuple[int, ...], dtype: Any = np.float64) -> np.memmap[Any, Any]:
    mode = "r+" if path.exists() else "w+"
    arr: np.memmap[Any, Any] = np.lib.format.open_memmap(path, mode=mode, dtype=dtype, shape=shape)
    return arr


_FRAMES: dict[int, task.Frame] = {}


def _frame(m: Any) -> task.Frame:
    key = id(m)
    if key not in _FRAMES:
        words = sorted({w for p in declared()["pairs"] for w in p})
        _FRAMES[key] = task.frame(m.tokenizer, words)
    return _FRAMES[key]


def _setup(name: str) -> tuple[Any, task.Frame, dict[str, list[dict[str, Any]]]]:
    m = models.load(name)
    frm = _frame(m)
    eps = episodes(m.tokenizer, frm, name)
    meta = _meta(DATA / name)
    for form in FORMS:
        want = meta.get(f"{form}_ids_sha256")
        if want is not None and ids_digest(eps[form]) != want:
            raise SystemExit(f"the {form} episodes differ from the ones collected")
    return m, frm, eps


def collect(name: str) -> int:
    """Phase 0's answers and every layer's state at the gap's last position. The cued form is read
    open, blocked from the cue and its separator, and blocked from the cue alone. A block reaches
    no gap position, so the gap's state must not move under it, and the run stops if it does."""
    t0 = time.time()
    m, frm, eps = _setup(name)
    d = _dir(name)
    n_l, width = instrument.n_layers(m), m.config.hidden_size
    meta = _meta(d)
    for form in FORMS:
        rows = eps[form]
        meta[f"{form}_ids_sha256"] = ids_digest(rows)
        conds = ("open", "blocked", "blocked_cue_only") if form == "cued" else ("open",)
        states = _mm(d / f"{form}_states.npy", (len(rows), n_l, width), np.float32)
        diffs = _mm(d / f"{form}_diffs.npy", (len(conds), len(rows)))
        top = _mm(d / f"{form}_top.npy", (len(conds), len(rows)), np.bool_)
        done = int(meta.get(f"{form}_done", 0))
        worst = float(meta.get(f"{form}_gap_match_max_rel", 0.0))
        peak = np.asarray(meta.get(f"{form}_state_max_abs", [0.0] * n_l))
        for e in range(done, len(rows)):
            ep = rows[e]["ep"]
            p = xp.run_pass(m, frm, ep)
            if not np.isfinite(p.last).all():
                raise SystemExit(f"{form} episode {e}: a state is not finite")
            states[e] = p.last
            peak = np.maximum(peak, np.abs(p.last).max(1))
            diffs[0, e], top[0, e] = p.diff, p.top
            for c, keys in ((1, "cue_sep"), (2, "cue")) if form == "cued" else ():
                pb = xp.run_pass(m, frm, ep, mask=xp.cue_block(m, ep, keys))
                diffs[c, e], top[c, e] = pb.diff, pb.top
                rel = float(np.linalg.norm(pb.last - p.last) / np.linalg.norm(p.last))
                worst = max(worst, rel)
            if e % 20 == 19 or e == len(rows) - 1 or worst > GAP_MATCH_REL:
                for arr in (states, diffs, top):
                    arr.flush()
                meta.update({f"{form}_done": e + 1, f"{form}_gap_match_max_rel": worst,
                             f"{form}_state_max_abs": peak.tolist()})  # fmt: skip
                _save_meta(d, meta)
            if worst > GAP_MATCH_REL:
                raise SystemExit(f"{form} episode {e}: the block moved the gap's state by {worst}")
            if e % 100 == 0:
                print(name, form, e, "of", len(rows), round(time.time() - t0), "s", flush=True)
        meta[f"{form}_table"] = table(rows)
        meta[f"{form}_conditions"] = list(conds)
    meta.update({"model": name, "gap": GAP, "layers": n_l, "width": width,
                 "pairs_sha256": PAIRS_SHA256[:12],
                 "collect_seconds": round(time.time() - t0, 1)})  # fmt: skip
    _save_meta(d, meta)
    _free(m)
    return 0


def _free(m: Any) -> None:
    del m
    gc.collect()
    torch.mps.empty_cache()


# --- the labels and axes the later steps share -----------------------------------------------


def labels(meta: dict[str, Any], form: str) -> dict[str, np.ndarray]:
    """The answer of the form (+1 the pair's first word), the cells (pair and order), the strata
    (pair, order and template), the twins, the instructed word and the fit mask. The cued form's
    answer is read with the cue and its separator blocked."""
    tb = meta[f"{form}_table"]
    d = np.load(DATA / meta["model"] / f"{form}_diffs.npy")
    answer = d[1] if form == "cued" else d[0]
    pair_id = np.unique(tb["pair"], return_inverse=True)[1]
    order = np.asarray(tb["order_first"], dtype=np.int64)
    cells = (pair_id * 2 + order).astype(np.int64)
    strata = (cells * 100 + np.asarray(tb["template"])).astype(np.int64)
    return {"y": np.where(answer > 0, 1.0, -1.0), "cells": cells, "strata": strata,
            "twin": np.asarray(tb["twin"], dtype=np.int64),
            "chosen_first": np.asarray(tb["chosen_first"], dtype=bool),
            "fit": np.asarray(tb["fit"], dtype=bool), "pairs": np.asarray(tb["pair"])}  # fmt: skip


def unit_axes(states: np.ndarray, lab: dict[str, np.ndarray]) -> np.ndarray:
    """Each layer's unit axis from the fitting episodes (layers x width)."""
    f = lab["fit"]
    w = ex.weights(lab["y"][f], lab["cells"][f])
    x = states[f].astype(np.float64)  # fit x layers x width
    a = np.einsum("i,ilw->lw", w, x)
    unit: np.ndarray = a / np.linalg.norm(a, axis=1, keepdims=True).clip(1e-12)
    return unit


def fitproj(name: str) -> int:
    """The fitting episodes' raw projections on each layer's unit axis at every gap position,
    from which the replacement's targets are taken. No block reaches a gap position, so the
    projections are read open."""
    t0 = time.time()
    m, _, eps = _setup(name)
    d = _dir(name)
    meta = _meta(d)
    n_l = meta["layers"]
    for form in FORMS:
        lab = labels(meta, form)
        axes = unit_axes(np.load(d / f"{form}_states.npy", mmap_mode="r"), lab)
        np.save(d / f"{form}_axes.npy", axes.astype(np.float32))
        rows = [r for r, f in zip(eps[form], lab["fit"], strict=True) if f]
        proj = _mm(d / f"{form}_fitproj.npy", (len(rows), n_l, GAP), np.float32)
        done = int(meta.get(f"{form}_fitproj_done", 0))
        ax = torch.as_tensor(axes, dtype=torch.float32)
        for e in range(done, len(rows)):
            ep = rows[e]["ep"]
            pos = np.arange(ep.gap[0], ep.gap[1])
            _, st = instrument.forward(m, ep, save=(pos, tuple(range(n_l))))
            for layer, s in enumerate(st):
                proj[e, layer] = (s.float().cpu() @ ax[layer]).numpy()
            if e % 20 == 19 or e == len(rows) - 1:
                proj.flush()
                meta[f"{form}_fitproj_done"] = e + 1
                _save_meta(d, meta)
        print(name, form, "fitproj", round(time.time() - t0), "s", flush=True)
    meta["fitproj_seconds"] = round(time.time() - t0, 1)
    _save_meta(d, meta)
    _free(m)
    return 0


def cell_target(proj: np.ndarray, y: np.ndarray, cells: np.ndarray, cell: int,
                answer: int) -> np.ndarray | None:  # fmt: skip
    """The mean raw projection, at every layer and gap position, of the fitting episodes of
    ``cell`` that gave ``answer``, or None where fewer than MIN_ANSWERS did."""
    sel = (cells == cell) & (y == answer)
    if int(sel.sum()) < MIN_ANSWERS:
        return None
    mean: np.ndarray = proj[sel].mean(0)
    return mean


# --- the replacement and the positive control ------------------------------------------------


def _mask(m: Any, ep: task.Episode, form: str) -> torch.Tensor | None:
    return xp.cue_block(m, ep) if form == "cued" else None


def _unit(rng: np.random.Generator, width: int) -> torch.Tensor:
    v = torch.as_tensor(rng.standard_normal(width), dtype=torch.float32)
    out: torch.Tensor = v / v.norm()
    return out


def _setting(ax: dict[int, torch.Tensor], src: np.ndarray) -> dict[int, xp.Edit]:
    return {la: ("set", a, torch.as_tensor(src[la])) for la, a in ax.items()}


def _identity(m: Any, frm: task.Frame, eps: list[dict[str, Any]], form: str,  # noqa: PLR0917
              lab: dict[str, np.ndarray], d: Path) -> float:  # fmt: skip
    """The largest difference between a pass with no edit and phase 0's answer, on the first
    IDENTITY measuring episodes under the form's own condition."""
    phase0 = np.load(d / f"{form}_diffs.npy")[1 if form == "cued" else 0]
    meas = np.flatnonzero(~lab["fit"])[:IDENTITY]
    gaps = [abs(xp.run_pass(m, frm, eps[i]["ep"], _mask(m, eps[i]["ep"], form)).diff
                - float(phase0[i])) for i in meas]  # fmt: skip
    return max(gaps)


def _replace_third(m: Any, frm: task.Frame, eps: list[dict[str, Any]], form: str,  # noqa: PLR0917
                   t: int, layers: list[int], d: Path, meta: dict[str, Any],
                   four: bool = True) -> None:  # fmt: skip
    """The replacement in ``layers`` for each measuring episode. ``t`` names a third, or ALL for
    the supporting reading at every layer, which runs the fitted and shuffled passes only and
    leaves the away and random rows empty."""
    lab = labels(meta, form)
    f = lab["fit"]
    meas = np.flatnonzero(~f)
    n_l, width = meta["layers"], meta["width"]
    proj = np.load(d / f"{form}_fitproj.npy")
    y_f, c_f, s_f = lab["y"][f], lab["cells"][f], lab["strata"][f]
    axes_np = np.load(d / f"{form}_axes.npy")
    ax = {la: torch.as_tensor(axes_np[la]) for la in layers}
    key = f"{form}_replace_third{t}" if t != ALL else f"{form}_replace_all"
    diffs = _mm(d / f"{key}.npy", (4, len(meas)))
    kept = _mm(d / f"{key}_kept.npy", (4, len(meas), len(layers)))
    size = _mm(d / f"{key}_size.npy", (len(meas),))
    after = _mm(d / f"{key}_after.npy", (len(meas), n_l))
    target_last = _mm(d / f"{key}_target_last.npy", (len(meas), n_l))
    arrays = (diffs, kept, size, after, target_last)
    for k in range(int(meta.get(f"{key}_done", 0)), len(meas)):
        i = int(meas[k])
        ep = eps[i]["ep"]
        cell, own = int(lab["cells"][i]), int(lab["y"][i])
        rng = np.random.default_rng([SEED, 9, FORMS.index(form), t, k])
        y_s = ex.shuffle_within(y_f, s_f, rng, 1)[:, 0]
        tg = cell_target(proj, y_f, c_f, cell, -own)
        tg_s = cell_target(proj, y_s, c_f, cell, -own)
        if tg is None or tg_s is None:  # too few of the other answer in this cell
            for arr in (diffs[:, k], kept[:, k], size[k : k + 1], after[k], target_last[k]):
                arr[...] = np.nan
        else:
            mask = _mask(m, ep, form)
            fit_p = xp.run_pass(m, frm, ep, mask, _setting(ax, tg))
            shf_p = xp.run_pass(m, frm, ep, mask, _setting(ax, tg_s))
            passes = [fit_p, shf_p]
            if four:
                amt = {la: torch.as_tensor(fit_p.asked[la]) for la in layers}
                away: dict[int, xp.Edit] = {la: ("add", ax[la], -amt[la]) for la in layers}
                r = _unit(rng, width)
                rand: dict[int, xp.Edit] = {la: ("add", r, amt[la]) for la in layers}
                passes += [xp.run_pass(m, frm, ep, mask, away),
                           xp.run_pass(m, frm, ep, mask, rand)]  # fmt: skip
            else:
                diffs[2:, k] = np.nan
                kept[2:, k] = np.nan
            for c, p in enumerate(passes):
                diffs[c, k] = p.diff
                kept[c, k] = [p.kept[la] for la in layers]
            size[k] = float(np.sqrt(np.mean([np.mean(fit_p.asked[la] ** 2) for la in layers])))
            after[k] = (fit_p.last * axes_np).sum(1)
            target_last[k] = tg[:, -1]
        if k % 20 == 19 or k == len(meas) - 1:
            for arr in arrays:
                arr.flush()
            meta[f"{key}_done"] = k + 1
            _save_meta(d, meta)


def replace(name: str) -> int:
    """For each third that predicts and each measuring episode, four passes under the form's own
    condition: the component along each layer's axis set at every gap position to the other
    answer's mean in the fitting episodes of the same cell (fitted), the same with the fitting
    answers shuffled within stratum for this episode (shuffled), the fitted pass's amounts replayed
    the other way along the axis (away), and the fitted pass's amounts replayed along one random
    unit direction drawn for this episode (random). First, a pass with no edit on the first
    IDENTITY measuring episodes checks the path against phase 0's answers."""
    t0 = time.time()
    d = _dir(name)
    meta = _meta(d)
    pred = json.loads((d / "predict.json").read_text(encoding="utf-8"))
    m, frm, eps = _setup(name)
    parts = ex.thirds(meta["layers"])
    for form in FORMS:
        lab = labels(meta, form)
        worst = _identity(m, frm, eps[form], form, lab, d)
        meta[f"{form}_identity_max_abs"] = worst
        _save_meta(d, meta)
        if worst > 1e-3:
            raise SystemExit(f"{form}: a pass with no edit differs from phase 0 by {worst}")
        for t, ok in enumerate(pred[form]["predicts"]):
            if ok:
                _replace_third(m, frm, eps[form], form, t, parts[t], d, meta)
                print(name, form, "third", t, round(time.time() - t0), "s", flush=True)
        if any(pred[form]["predicts"]) and name in LOCAL_MODELS:  # D-401 item 6.3
            _replace_third(m, frm, eps[form], form, ALL, list(range(meta["layers"])), d, meta,
                           four=False)  # fmt: skip
            print(name, form, "every layer", round(time.time() - t0), "s", flush=True)
    meta["replace_seconds"] = round(time.time() - t0, 1)
    _save_meta(d, meta)
    _free(m)
    return 0


def _control_passes(m: Any, frm: task.Frame, eps: list[dict[str, Any]], form: str,  # noqa: PLR0917
                    lab: dict[str, np.ndarray], key: str, layer: int, sizes: np.ndarray,
                    d: Path, meta: dict[str, Any]) -> None:  # fmt: skip
    """For each measuring episode, the unembedding difference of the word it did not answer less
    the word it answered, unit length, added once at every gap position of ``layer`` at the
    episode's size, and a random unit direction drawn for the episode at the same size. An episode
    whose size is not finite is left empty."""
    fi = FORMS.index(form)
    w_u = m.lm_head.weight
    meas = np.flatnonzero(~lab["fit"])
    out = _mm(d / f"{key}.npy", (2, len(meas)))
    for k in range(int(meta.get(f"{key}_done", 0)), len(meas)):
        i = int(meas[k])
        ep = eps[i]["ep"]
        if not np.isfinite(sizes[k]):
            out[:, k] = np.nan
        else:
            first = lab["y"][i] > 0
            target, own = (ep.pair[1], ep.pair[0]) if first else (ep.pair[0], ep.pair[1])
            rows = w_u[[frm.words[target][0], frm.words[own][0]]].detach().float().cpu()
            u = rows[0] - rows[1]
            u = u / u.norm()
            r = _unit(np.random.default_rng([SEED, 11, fi, layer, k]), u.shape[0])
            amount = torch.full((GAP,), float(sizes[k]))
            for c, v in enumerate((u, r)):
                p = xp.run_pass(m, frm, ep, _mask(m, ep, form), {layer: ("add", v, amount)})
                out[c, k] = p.diff
        if k % 20 == 19 or k == len(meas) - 1:
            out.flush()
            meta[f"{key}_done"] = k + 1
            _save_meta(d, meta)


def control(name: str) -> int:
    """The positive control: the unembedding difference of the word the episode did not answer
    less the word it did, unit length, added once, at every gap position of the last third's
    first layer, at PLANT_SHARE of the mean residual norm at the gap's last position in that
    layer, beside a random unit direction drawn for the episode at the same size. Then, for each
    third replaced (D-401 item 6.5), the same added once at the third's first layer at the size of
    the episode's own fitted replacement, the root mean square of its asked move. Read on the
    measuring episodes under the form's own condition."""
    t0 = time.time()
    d = _dir(name)
    meta = _meta(d)
    pred = json.loads((d / "predict.json").read_text(encoding="utf-8"))
    m, frm, eps = _setup(name)
    n_l = meta["layers"]
    parts = ex.thirds(n_l)
    layer = parts[2][0]
    for form in FORMS:
        lab = labels(meta, form)
        states = np.load(d / f"{form}_states.npy", mmap_mode="r")
        size = PLANT_SHARE * float(np.linalg.norm(np.asarray(states[:, layer]), axis=1).mean())
        n_meas = int((~lab["fit"]).sum())
        meta[f"{form}_control_size"] = size
        meta["control_layer"] = layer
        _control_passes(m, frm, eps[form], form, lab, f"{form}_control", layer,
                        np.full(n_meas, size), d, meta)  # fmt: skip
        print(name, form, "control", round(time.time() - t0), "s", flush=True)
        for t, ok in enumerate(pred[form]["predicts"]):
            key = f"{form}_replace_third{t}"
            if not ok or int(meta.get(f"{key}_done", 0)) != n_meas:
                continue
            sizes = np.load(d / f"{key}_size.npy")
            _control_passes(m, frm, eps[form], form, lab, f"{form}_control_third{t}",
                            parts[t][0], sizes, d, meta)  # fmt: skip
            print(name, form, "control at third", t, round(time.time() - t0), "s", flush=True)
    meta["control_seconds"] = round(time.time() - t0, 1)
    _save_meta(d, meta)
    _free(m)
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["pairs"]:
        return pairs()
    steps = {"collect": collect, "fitproj": fitproj, "replace": replace, "control": control}
    if len(argv) == 3 and argv[1] in steps and argv[2] in MODELS:
        return steps[argv[1]](argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
