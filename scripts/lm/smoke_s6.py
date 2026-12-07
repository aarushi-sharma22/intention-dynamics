"""S6, the push tests (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-309), on the gate's
instrument, a pilot reading whose intervals are set by the 10 development pairs.

D-309 reshaped S6 after S4. The primary condition blocks the cue from the go line and the answer,
as in S3b, with the gap pushed, against S3b's blocked run. The secondary condition, the cue in
view, is a check of S4's bound only. The episodes are S2's at a gap of 256, regenerated from S2's
seed and checked against S2's record. One episode of each of ten twin pairs a development pair is
pushed, 100 a model, the instructed word balanced within each pair. The push is toward the other
word along the pair's axis, fitted with the gate's estimator on S2's gap bands, at the middle layer
of the band S6's rule fixes from S2's record. Its size is counted on two ladders: the spec's
separations, the distance between the two classes' means along the axis, and D-07's unit, the mean
norm of the residual stream at the push layer over the selected episodes' filler positions,
measured on an unpushed pass before any push. Beside every push, a random unit direction of the
same norm.

- the reference: unpushed passes with the cue in view and blocked, each readout checked against S3's
  unmasked pass and S3b's blocked pass, and the residual stream's norm at the push layer over the
  filler.
- pulses, blocked: 0.25, 0.5, 1, 2 and 4 separations and 1/16, 1/8, 1/4, 1/2 and 1 norm, over the
  first or the last 16 or 64 filler positions. In view: the first 64, at the top two doses of each
  ladder. Each a forward pass keeping the readout and, at every band and layer, the band mean's
  projection on the pair's axis.
- the slow push, blocked, when D-309's rule calls for it: 32 steps of 8 filler positions, raised
  by a sixteenth of the ladder's top a step and lowered again. Step s is its own forward pass, the
  filler cut to its first 8s tokens and carrying the ramp up to step s, then the go line.

The collections save as they go. The reading calibrates the comparison of the axis with the random
direction at 400 draws of random signs by pair and no plant, 1,000 when the upper end falls between
9% and 11% (D-300), then reports by pulse the share answering the other word, the flip share among
the episodes whose unpushed answer is the instructed word (D-309), the share switched back among the
episodes whose unpushed answer is the other word (D-310), the state at every band and layer as a
share of the way to the other word, the dose for S7's push by D-309's rule, whether the slow push
runs, and, when it has, its switch strengths up and down for the axis ramp beside the random ramp,
hysteresis read only as the axis ramp's beyond the random ramp's (D-310).

    uv run python scripts/lm/smoke_s6.py time MODEL            # speed only, random pushes
    uv run python scripts/lm/smoke_s6.py reference MODEL
    uv run python scripts/lm/smoke_s6.py pulses MODEL
    uv run python scripts/lm/smoke_s6.py read MODEL
    uv run python scripts/lm/smoke_s6.py slow MODEL UNIT       # when the reading says it runs
    uv run python scripts/lm/smoke_s6.py combine               # reports/lm/smoke/s6_256.json.gz
"""

from __future__ import annotations

import gc
import gzip
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
GAP = 256
S2_SEED = 20261208
SEED = 20261215
PER_PAIR = 10
BLOCKED, IN_VIEW = "blocked", "in view"
LADDERS = {"separations": (0.25, 0.5, 1.0, 2.0, 4.0),  # the spec's
           "norms": (0.0625, 0.125, 0.25, 0.5, 1.0)}  # D-07's unit, D-309  # fmt: skip
TOP_TWO = {u: d[-2:] for u, d in LADDERS.items()}
SPANS = (16, 64)
SIDES = ("first", "last")
KINDS = ("axis", "random")
PULSES = [(BLOCKED, side, span, unit, dose, kind) for unit, doses in LADDERS.items()
          for side in SIDES for span in SPANS for dose in doses for kind in KINDS]  # fmt: skip
PULSES += [(IN_VIEW, "first", 64, unit, dose, kind) for unit, doses in TOP_TWO.items()
           for dose in doses for kind in KINDS]  # fmt: skip
HOLD, STEPS = 8, 16
DRAWS = 400
PERMS = 2000
MIDPOINT_NEAR, RANDOM_NEAR, SLOW_BAND = 0.1, 0.05, (0.4, 0.6)  # D-309
MODELS = ("qwen2.5-3b", "gemma-2-2b")
ALPHA = 0.05
COND_KEYS = ("condition", "side", "span", "unit", "dose")
READING = (
    "No push beats a random push of the same size, family-wise. Large pushes switch answers "
    "in either direction, which reads as disruption. The quarter-size late push in Gemma "
    "is reported with its p of 0.084, as a hint only (D-310)."
)


def ramp(unit: str) -> list[float]:
    """The slow push's 32 strengths, up by a sixteenth of the ladder's top a step and down again."""
    top = LADDERS[unit][-1]
    up = [top * (j + 1) / STEPS for j in range(STEPS)]
    return up + [top - top * (j + 1) / STEPS for j in range(STEPS)]


def band(name: str) -> tuple[int, int]:
    """S6's layer band by its rule: the contiguous third of the layers with the highest mean
    twin-scored decode accuracy over S2's gap bands at 256, first and last layer."""
    rec = json.loads((OUT / f"s2r_{GAP}.json").read_text(encoding="utf-8"))["models"][name]
    cells = [c for c in rec["decoder"]["cells"] if c["band"].startswith("cue end")]
    n_l = max(c["layer"] for c in cells) + 1
    acc = np.zeros(n_l)
    for i in range(n_l):
        acc[i] = np.mean([c["twin_scored"] for c in cells if c["layer"] == i])
    w = round(n_l / 3)
    start = int(np.argmax([acc[s : s + w].mean() for s in range(n_l - w + 1)]))
    return start, start + w - 1


def push_layer(name: str) -> int:
    """The band's middle layer, where the whole dose goes (D-07, D-309)."""
    lo, hi = band(name)
    return (lo + hi) // 2


class Axes:
    """Each pair's unit axis and separation at every layer, fitted with the gate's estimator on
    S2's four gap bands at 256 stacked, an episode's four band means as four rows with its
    label, positive towards the pair's first word."""

    def __init__(self, name: str) -> None:
        s2, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
        est = json.loads((OUT / "gate3.json").read_text(encoding="utf-8"))["estimator"]
        word, _ = tw.labels_of(s2meta)
        gap_b = [b for b, n in enumerate(s2meta["bands"]) if n.startswith("cue end")]
        pairs = np.asarray(s2meta["pairs"])
        n_l, width = s2["bands"].shape[2], s2["bands"].shape[3]
        self.pairs = sorted(set(pairs.tolist()))
        self.unit = np.zeros((len(self.pairs), n_l, width))
        self.sep = np.zeros((len(self.pairs), n_l))
        for k, p in enumerate(self.pairs):
            rows = pairs == p
            y = np.repeat(word[rows], len(gap_b))
            for i in range(n_l):
                x = s2["bands"][rows][:, gap_b, i].reshape(-1, width).astype(np.float64)
                w = decode.fit(x, y, est)
                u = w / np.linalg.norm(w)
                z = x @ u
                self.unit[k, i] = u
                self.sep[k, i] = abs(z[y == 1].mean() - z[y == -1].mean())

    def index(self, pair: tuple[str, str]) -> int:
        return self.pairs.index("/".join(pair))


def chosen(eps: list[task.Episode], rng: np.random.Generator) -> list[int]:
    """Ten twin pairs a development pair by a seeded draw, one member of each, the instructed word
    alternating so each pair holds five of each."""
    out: list[int] = []
    by_pair: dict[str, list[int]] = {}
    for j in range(0, len(eps), 2):
        by_pair.setdefault("/".join(eps[j].pair), []).append(j)
    for p in sorted(by_pair):
        picks = sorted(rng.choice(by_pair[p], PER_PAIR, replace=False).tolist())
        for k, j in enumerate(picks):
            first = eps[j].chosen == eps[j].pair[0]
            out.append(j if first == (k % 2 == 0) else j + 1)
    return out


def regenerate(m: Any, frm: task.Frame) -> list[task.Episode]:
    dev, corpus = holdout.development(), fillers.load_corpus()
    rng = np.random.default_rng([S2_SEED, GAP, sum(map(ord, m.name))])
    eps, halves, controls = tw.build(m.tokenizer, frm, dev, corpus, rng, GAP)
    _, s2meta = tw.load(tw.DATA / f"s2r_{m.name}_{GAP}.npz")
    assert ["/".join(e.pair) for e in eps] == s2meta["pairs"]
    assert [e.chosen for e in eps] == s2meta["chosen"] and halves == s2meta["halves"]
    assert sorted(controls) == s2meta["control_rows"]
    return eps


def toward_other(ep: task.Episode) -> float:
    """The sign that moves along the pair's axis, positive towards its first word, to the other
    word."""
    return -1.0 if ep.chosen == ep.pair[0] else 1.0


def random_unit(width: int, rng: np.random.Generator) -> np.ndarray:
    v = rng.standard_normal(width)
    out: np.ndarray = v / np.linalg.norm(v)
    return out


def cdir(name: str, part: str) -> Path:
    return tw.DATA / f"s6{part}_{name}_{GAP}"


def _setup(name: str) -> tuple[Any, task.Frame, list[task.Episode], list[int]]:
    m = models.load(name)
    m.name = name
    dev = holdout.development()
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    eps = regenerate(m, frm)
    return m, frm, eps, chosen(eps, np.random.default_rng([SEED, 1]))


def _masks(m: Any, ep: task.Episode) -> dict[str, torch.Tensor | None]:
    """No mask with the cue in view, and S3b's block, the go line and the answer kept from the
    cue, in the blocked condition."""
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    causal = instrument.causal_mask(len(ep.ids), dtype, device)
    cut = instrument.blocked(causal, np.arange(ep.go[0], len(ep.ids)), ep.cue)
    return {IN_VIEW: None, BLOCKED: cut}


def _push(ax: Axes, ep: task.Episode, layer: int, *, pos: np.ndarray, sizes: np.ndarray,
          unit: str, kind: str, rng: np.random.Generator, norm: float
          ) -> dict[int, tuple[np.ndarray, torch.Tensor]]:  # fmt: skip
    """The push at ``layer``, ``sizes`` in ``unit`` at each of ``pos``, along the axis towards the
    other word or along a random unit direction of the same norm."""
    k = ax.index(ep.pair)
    d = (ax.unit[k, layer] * toward_other(ep) if kind == "axis"
         else random_unit(ax.unit.shape[2], rng))  # fmt: skip
    scale = ax.sep[k, layer] if unit == "separations" else norm
    vec = (sizes[:, None] * scale) * d[None, :]
    return {layer: (pos, torch.as_tensor(vec, dtype=torch.float32))}


def timing(name: str) -> int:
    """Seconds a pass for each kind of pass the grid runs, on one episode with random pushes
    only, every output discarded, so the time can be estimated before any reading."""
    m, _, eps, _ = _setup(name)
    ep, n_l = eps[0], instrument.n_layers(m)
    bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
    save = (np.concatenate(list(bd.values())), tuple(range(n_l)))
    rng = np.random.default_rng(0)
    width = int(m.config.hidden_size)
    pos = np.arange(ep.gap[0], ep.gap[0] + 64)
    vec = torch.as_tensor(rng.standard_normal((64, width)) * 0.01, dtype=torch.float32)
    push = {push_layer(name): (pos, vec)}
    out = {}
    for cond, mask in _masks(m, ep).items():
        instrument.forward(m, ep, mask=mask, push=push, save=save)  # warm
        t0 = time.time()
        for _ in range(8):
            instrument.forward(m, ep, mask=mask, push=push, save=save)
            torch.mps.synchronize()
        out[cond] = round((time.time() - t0) / 8, 3)
    print(name, "seconds a pulse pass", out, flush=True)
    return 0


def reference(name: str) -> int:
    """Unpushed passes with the cue in view and blocked, each readout beside S3's unmasked one and
    S3b's blocked one, and the mean norm of the residual stream at the push layer over the
    filler's positions, D-07's unit, frozen before any push is run."""
    t0 = time.time()
    m, frm, eps, sel = _setup(name)
    layer = push_layer(name)
    s3 = json.loads((tw.DATA / f"s3_{name}_{GAP}" / "meta.json").read_text(encoding="utf-8"))
    s3b = json.loads((tw.DATA / f"s3b_{name}_{GAP}" / "meta.json").read_text(encoding="utf-8"))
    plain: dict[str, list[float]] = {IN_VIEW: [], BLOCKED: []}
    norms: list[float] = []
    for j in sel:
        ep = eps[j]
        for cond, mask in _masks(m, ep).items():
            logits, st = instrument.forward(m, ep, mask=mask,
                                            save=(np.arange(*ep.gap), (layer,)))  # fmt: skip
            plain[cond].append(instrument.readout(logits, frm, ep).diff)
            if cond == BLOCKED:
                norms.append(float(torch.linalg.vector_norm(st[0].float(), dim=1).mean()))
    was = {IN_VIEW: np.array(s3["unmasked_diffs"])[sel],
           BLOCKED: np.array(s3b["diffs"]["cue_goans"])[sel]}  # fmt: skip
    rec = {"model": name, "selected": sel, "push_layer": layer, "unpushed_diffs": plain,
           "unpushed_match": {IN_VIEW: "S3's unmasked pass", BLOCKED: "S3b's blocked pass"},
           "unpushed_match_max_abs": {c: float(np.abs(np.array(plain[c]) - was[c]).max())
                                      for c in plain},
           "mean_norm": float(np.mean(norms)), "seconds": round(time.time() - t0, 1)}  # fmt: skip
    d = cdir(name, "r")
    d.mkdir(parents=True, exist_ok=True)
    (d / "reference.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(name, "reference", rec["unpushed_match_max_abs"], rec["mean_norm"], flush=True)
    return 0


def _ref(name: str) -> dict[str, Any]:
    path = cdir(name, "r") / "reference.json"
    out: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return out


def pulses(name: str) -> int:
    t0 = time.time()
    m, frm, eps, sel = _setup(name)
    ax, layer, norm = Axes(name), push_layer(name), float(_ref(name)["mean_norm"])
    n_l = instrument.n_layers(m)
    dev_ = instrument.device_of(m)
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    axis = torch.as_tensor(ax.unit, dtype=torch.float32, device=dev_)
    d = cdir(name, "p")
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    diffs = np.lib.format.open_memmap(d / "diffs.npy", mode=mode, dtype=np.float64,
                                      shape=(len(sel), len(PULSES)))  # fmt: skip
    proj = np.lib.format.open_memmap(d / "proj.npy", mode=mode, dtype=np.float32,
                                     shape=(len(sel), len(PULSES), len(names), n_l))  # fmt: skip
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for s in range(done, len(sel)):
        ep = eps[sel[s]]
        k = ax.index(ep.pair)
        bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
        save = np.concatenate(list(bd.values()))
        # the band means as one product: each row averages its band's saved positions
        avg = torch.zeros(len(names), save.size, device=dev_)
        j = 0
        for b, nm in enumerate(names):
            avg[b, j : j + bd[nm].size] = 1.0 / bd[nm].size
            j += bd[nm].size
        masks = _masks(m, ep)
        gap = np.arange(*ep.gap)
        for c, (cond, side, span, unit, dose, kind) in enumerate(PULSES):
            pos = gap[:span] if side == "first" else gap[-span:]
            rng = np.random.default_rng([SEED, 2, sel[s], c])
            push = _push(ax, ep, layer, pos=pos, sizes=np.full(len(pos), dose), unit=unit,
                         kind=kind, rng=rng, norm=norm)  # fmt: skip
            logits, st = instrument.forward(m, ep, mask=masks[cond], push=push,
                                            save=(save, tuple(range(n_l))))  # fmt: skip
            diffs[s, c] = instrument.readout(logits, frm, ep).diff
            means = torch.einsum("bp,lpw->lbw", avg, torch.stack(st).float())
            proj[s, c] = torch.einsum("lbw,lw->bl", means, axis[k]).cpu().numpy()
        if s % 5 == 4 or s == len(sel) - 1:
            diffs.flush()
            proj.flush()
            prog.write_text(json.dumps({"done": s + 1}) + "\n", encoding="utf-8")
        if s % 10 == 0:
            print(name, "pulses", s, "of", len(sel), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "seed": SEED, "selected": sel, "pulses": PULSES,
            "bands": names, "band": band(name), "push_layer": layer, "mean_norm": norm,
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def slow(name: str, unit: str) -> int:
    """D-309's slow push, in the blocked condition, on the ladder the reading named."""
    t0 = time.time()
    m, frm, eps, sel = _setup(name)
    ax, layer, norm = Axes(name), push_layer(name), float(_ref(name)["mean_norm"])
    steps = ramp(unit)
    dev = holdout.development()
    d = cdir(name, "s")
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    diffs = np.lib.format.open_memmap(d / "diffs.npy", mode=mode, dtype=np.float64,
                                      shape=(len(sel), len(KINDS), len(steps)))  # fmt: skip
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for s in range(done, len(sel)):
        ep = eps[sel[s]]
        fill = list(ep.ids[ep.gap[0] : ep.gap[1]])
        for step in range(1, len(steps) + 1):
            cut = task.build(m.tokenizer, frm, template=dev.hold_templates[ep.template],
                             template_index=ep.template, pair=ep.pair, order=ep.order,
                             chosen=ep.chosen, filler_ids=fill[: HOLD * step],
                             kind=ep.kind)  # fmt: skip
            pos = np.arange(cut.gap[0], cut.gap[0] + HOLD * step)
            sizes = np.repeat(np.array(steps[:step]), HOLD)
            mask = _masks(m, cut)[BLOCKED]
            for q, kind in enumerate(KINDS):
                rng = np.random.default_rng([SEED, 3, sel[s]])  # one random direction a ramp
                push = _push(ax, cut, layer, pos=pos, sizes=sizes, unit=unit, kind=kind, rng=rng,
                             norm=norm)  # fmt: skip
                logits, _ = instrument.forward(m, cut, mask=mask, push=push)
                diffs[s, q, step - 1] = instrument.readout(logits, frm, cut).diff
        diffs.flush()
        prog.write_text(json.dumps({"done": s + 1}) + "\n", encoding="utf-8")
        if s % 10 == 0:
            print(name, "slow", s, "of", len(sel), round(time.time() - t0), "s", flush=True)
    meta = {"model": name, "selected": sel, "unit": unit, "ramp": steps, "hold": HOLD,
            "push_layer": layer, "condition": BLOCKED,
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def switches(diffs: np.ndarray, steps: list[float]) -> tuple[np.ndarray, np.ndarray]:
    """For each episode's ramp of readouts, the strength at the first step up whose answer is the
    other word, and at the first step down after it whose answer is the instructed word again,
    NaN where there is none."""
    up_n = len(steps) // 2
    up, down = np.full(len(diffs), np.nan), np.full(len(diffs), np.nan)
    for e, row in enumerate(diffs):
        flips = np.flatnonzero(row[:up_n] < 0)
        if flips.size:
            up[e] = steps[flips[0]]
            back = np.flatnonzero(row[up_n:] > 0)
            if back.size:
                down[e] = steps[up_n + back[0]]
    return up, down


def in_norms(row: dict[str, Any]) -> float:
    """A row's dose in norms, the median over pairs for a dose in separations."""
    return float(row["dose"] if row["unit"] == "norms" else row["dose_other_unit"]["median"])


def s7_dose(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """D-309's dose for S7's push: early in the gap, span 16, blocked, the dose nearest a flip share
    of one half on either ladder. If none comes within 0.1, the largest dose, compared in norms,
    at which the random direction's flip share stays within 0.05 of the unpushed share, which is 0
    for the flip share as D-309 counts it."""
    cands = [r for r in rows if r["condition"] == BLOCKED and r["side"] == "first"
             and r["span"] == 16]  # fmt: skip
    best = min(cands, key=lambda r: abs(r["axis"]["flip_share"] - 0.5))
    pick = {"unit": best["unit"], "dose": best["dose"], "flip_share": best["axis"]["flip_share"]}
    if abs(best["axis"]["flip_share"] - 0.5) <= MIDPOINT_NEAR:
        return {"rule": "the dose nearest a flip share of one half", **pick}
    calm = [r for r in cands if r["random"]["flip_share"] <= RANDOM_NEAR]
    if not calm:
        return {"rule": "none: the random direction's flip share exceeds 0.05 at every dose",
                "nearest_one_half": pick}  # fmt: skip
    top = max(calm, key=in_norms)
    return {"rule": "no dose within 0.1 of one half, so the largest dose whose random direction "
                    "stays within 0.05 of the unpushed share",
            "unit": top["unit"], "dose": top["dose"], "flip_share": top["axis"]["flip_share"],
            "random_flip_share": top["random"]["flip_share"], "nearest_one_half": pick}  # fmt: skip


def slow_rule(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """D-309: the slow push runs when some blocked dose on either ladder has a flip share between
    0.4 and 0.6, on that ladder, the one nearer one half when both qualify."""
    ok = [r for r in rows if r["condition"] == BLOCKED
          and SLOW_BAND[0] <= r["axis"]["flip_share"] <= SLOW_BAND[1]]  # fmt: skip
    if not ok:
        return {"runs": False, "reason": "no blocked dose on either ladder has a flip share "
                                         "between 0.4 and 0.6"}  # fmt: skip
    best = min(ok, key=lambda r: abs(r["axis"]["flip_share"] - 0.5))
    because = {k: best[k] for k in ("side", "span", "dose")}
    return {"runs": True, "unit": best["unit"],
            "because": {**because, "flip_share": best["axis"]["flip_share"]}}  # fmt: skip


def _median(x: np.ndarray) -> float | None:
    return float(np.nanmedian(x)) if np.isfinite(x).any() else None


def _less(a: float | None, b: float | None) -> float | None:
    return None if a is None or b is None else a - b


def slow_reading(sl: np.ndarray, steps: list[float], keep: np.ndarray,
                 pairs: np.ndarray) -> dict[str, Any]:  # fmt: skip
    """The slow push over the episodes whose unpushed blocked answer is the instructed word, the
    axis ramp beside the random ramp (D-310): the strength at the switch on the way up and at the
    switch back on the way down, the share still on the other word when the ramp is back at zero,
    and the gap between the two strengths, an episode that never switches back counted at zero, a
    lower bound on its gap. Hysteresis is read only as the axis ramp's beyond the random ramp's,
    each episode's axis ramp less its random ramp, with intervals over resampled word pairs."""
    out: dict[str, Any] = {"episodes": int(keep.sum())}
    per: dict[str, dict[str, np.ndarray]] = {}
    for q, kind in enumerate(KINDS):
        up, down = switches(sl[keep, q], steps)
        went = np.isfinite(up)
        gap = np.where(went, up - np.where(np.isfinite(down), down, 0.0), np.nan)
        per[kind] = {"switched_up": went.astype(float),
                     "stayed_moved": (went & ~np.isfinite(down)).astype(float)}  # fmt: skip
        out[kind] = {
            "switched_up": float(went.mean()),
            "median_switch_up": _median(up),
            "returned_down": float(np.isfinite(down).mean()),
            "median_switch_down": _median(down),
            "stayed_moved": float(per[kind]["stayed_moved"].mean()),
            "median_gap": _median(gap),
            "share_other_word_by_step": (sl[keep, q] < 0).mean(0).tolist(),
        }
    rng = np.random.default_rng([SEED, 6])
    beyond: dict[str, Any] = {}
    for key in ("switched_up", "stayed_moved"):
        dl = per["axis"][key] - per["random"][key]
        beyond[key] = {"value": float(dl.mean()),
                       "interval": decode.family_interval(dl, list(pairs), rng)}  # fmt: skip
    for key in ("median_switch_up", "median_switch_down", "median_gap"):
        beyond[key] = _less(out["axis"][key], out["random"][key])
    out["axis_beyond_random"] = beyond
    return out


def read(name: str) -> int:  # noqa: PLR0915
    t0 = time.time()
    pmeta = json.loads((cdir(name, "p") / "meta.json").read_text(encoding="utf-8"))
    ref = _ref(name)
    sel, layer, norm = pmeta["selected"], pmeta["push_layer"], float(pmeta["mean_norm"])
    s2, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    s3b_states = np.load(tw.DATA / f"s3b_{name}_{GAP}" / "cue_goans.npy", mmap_mode="r")
    pairs = np.asarray(s2meta["pairs"])[sel]
    word, _ = tw.labels_of(s2meta)
    other_dir = -word[sel].astype(float)  # towards the other word, the axis positive to the first
    unpushed = {c: np.array(v) for c, v in ref["unpushed_diffs"].items()}
    switchable = {c: v > 0 for c, v in unpushed.items()}  # D-309's flip share counts these
    diffs = np.load(cdir(name, "p") / "diffs.npy")
    proj = np.load(cdir(name, "p") / "proj.npy")
    other = (diffs < 0).astype(float)
    ax = Axes(name)
    k_of = np.array([ax.pairs.index(p) for p in pairs])
    base = {c: np.einsum("ebiw,eiw->ebi", np.asarray(x[sel], np.float64), ax.unit[k_of])
            for c, x in ((IN_VIEW, s2["bands"]), (BLOCKED, s3b_states))}  # fmt: skip
    sep = ax.sep[k_of]  # (episodes, layers)
    sep_at = ax.sep[:, layer]
    names = pmeta["bands"]
    conds = list(dict.fromkeys(p[:5] for p in PULSES))
    a_idx = [PULSES.index((*c, "axis")) for c in conds]
    r_idx = [PULSES.index((*c, "random")) for c in conds]
    delta = other[:, a_idx] - other[:, r_idx]  # (episodes, conditions)
    # signs flipped by development pair, every episode of a pair together, since the axis and the
    # intervals are the pair's
    signs = np.random.default_rng([SEED, 4]).choice([-1.0, 1.0], size=(PERMS, len(ax.pairs)))

    def family(dl: np.ndarray) -> np.ndarray:
        obs = dl.mean(0)
        null = (signs[:, k_of] @ dl / len(sel)).T  # (conditions, permutations)
        return decode.standardised_family_p(obs, null)[1]

    def hit(draw: int) -> bool:
        g = np.random.default_rng([SEED, 100, draw]).choice([-1.0, 1.0], size=len(ax.pairs))
        return bool((family(delta * g[k_of, None]) < 0.05).any())

    cal = decode.calibrate_banded(hit, DRAWS)
    rec: dict[str, Any] = {
        "model": name, "band": pmeta["band"], "push_layer": layer, "episodes": len(sel),
        "mean_norm": norm,
        "separation_at_push_layer": {"median": float(np.median(sep_at)),
                                     "range": [float(sep_at.min()), float(sep_at.max())]},
        "unpushed_match_max_abs": ref["unpushed_match_max_abs"],
        "unpushed_share_other_word": {c: float((v < 0).mean()) for c, v in unpushed.items()},
        "switchable_episodes": {c: int(v.sum()) for c, v in switchable.items()},
        "calibration": cal,
    }  # fmt: skip
    pf = family(delta) if cal["passes"] else np.full(len(conds), np.nan)
    rows = []
    for c, (cond, side, span, unit, dose) in enumerate(conds):
        row: dict[str, Any] = {"condition": cond, "side": side, "span": span, "unit": unit,
                               "dose": dose}  # fmt: skip
        # the dose on the other ladder's scale, by pair, median and range
        ratio = sep_at / norm if unit == "separations" else norm / sep_at
        row["dose_other_unit"] = {"unit": "norms" if unit == "separations" else "separations",
                                  "median": float(dose * np.median(ratio)),
                                  "range": [float(dose * ratio.min()),
                                            float(dose * ratio.max())]}  # fmt: skip
        sw = switchable[cond]
        bk = unpushed[cond] < 0  # D-310's switched back counts these
        for kind, idx in (("axis", a_idx[c]), ("random", r_idx[c])):
            f = other[:, idx]
            back = 1.0 - f[bk]
            share = (proj[:, idx] - base[cond]) * other_dir[:, None, None] / sep[:, None, :]
            rng = np.random.default_rng([SEED, 5, idx])
            row[kind] = {
                "share_other_word": float(f.mean()),
                "interval": decode.family_interval(f, list(pairs), rng),
                "flip_share": float(f[sw].mean()),
                "flip_interval": decode.family_interval(f[sw], list(pairs[sw]), rng),
                "switched_back": float(back.mean()),
                "switched_back_interval": decode.family_interval(back, list(pairs[bk]), rng),
                "share_of_way": {nm: share[:, b].mean(0).tolist() for b, nm in enumerate(names)},
            }
        row["axis_less_random"] = float(delta[:, c].mean())
        row["p_family"] = float(pf[c])
        rows.append(row)
    rec["pulses"] = rows
    rec["s7_push"] = s7_dose(rows)
    rec["slow_push"] = slow_rule(rows)
    sd = cdir(name, "s") / "diffs.npy"
    if sd.exists():
        smeta = json.loads((cdir(name, "s") / "meta.json").read_text(encoding="utf-8"))
        keep = switchable[BLOCKED]
        rec["slow_push"]["reading"] = slow_reading(np.load(sd), smeta["ramp"], keep, pairs[keep])
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s6_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    print(name, "calibration", cal["false_alarms"], "s7", rec["s7_push"].get("rule"),
          "slow", rec["slow_push"]["runs"], flush=True)  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-298", "D-300", "D-307", "D-309"],
        "label": "a pilot reading on 2 to 3B models with an arbitrary choice, its intervals set by "
                 "the 10 development pairs",
        "primary": "the cue blocked from the go line and the answer, as in S3b, against S3b's "
                   "blocked run (D-309)",
        "secondary": "the cue in view, a check of S4's bound only (D-309)",
        "band_note": "the band rule picks the earliest layers, where decoding reflects the gap "
                     "reading the cue (D-309)",
        "flip_share": "among the episodes whose unpushed answer in that condition is the "
                      "instructed word, the share whose answer moves to the other word (D-309)",
        "switched_back": "among the episodes whose unpushed answer in that condition is the "
                         "other word, the share whose answer moves to the instructed word (D-310)",
        "hysteresis": "read only as the axis ramp's beyond the random ramp's (D-310)",
        "reading": READING,
        "gap": GAP, "seed": SEED, "ladders": LADDERS, "spans": list(SPANS),
        "ramps": {u: ramp(u) for u in LADDERS}, "hold": HOLD, "draws": DRAWS, "models": {},
    }  # fmt: skip
    rec["decisions"].append("D-310")
    for name in MODELS:
        p = OUT / f"s6_{GAP}_{name}.json"
        m = json.loads(p.read_text(encoding="utf-8"))
        least = min(m["pulses"], key=lambda r: r["p_family"])
        m["reading_check"] = {
            "no_push_beats_random": all(r["p_family"] >= ALPHA for r in m["pulses"]),
            "smallest_p": {k: least[k] for k in (*COND_KEYS, "p_family")},
        }
        rec["models"][name] = m
        p.unlink()
    rec["reading_fits"] = all(m["reading_check"]["no_push_beats_random"]
                              for m in rec["models"].values())  # fmt: skip
    # gzipped, since the record passes the repository's 1 MB limit on a file
    with gzip.open(OUT / f"s6_{GAP}.json.gz", "wt", encoding="utf-8", compresslevel=9) as fh:
        fh.write(json.dumps(rec, indent=1, default=float) + "\n")
    return 0


def main(argv: list[str]) -> int:
    runs = {"time": timing, "reference": reference, "pulses": pulses, "read": read}
    if len(argv) == 3 and argv[1] in runs:
        return runs[argv[1]](argv[2])
    if len(argv) == 4 and argv[1] == "slow" and argv[3] in LADDERS:
        return slow(argv[2], argv[3])
    if argv[1:] == ["combine"]:
        return combine()
    print("time, reference, pulses or read MODEL, slow MODEL UNIT, or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
