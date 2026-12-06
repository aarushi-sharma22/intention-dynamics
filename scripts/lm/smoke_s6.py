"""S6, the push tests (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-307), on the gate's
instrument, a pilot reading whose intervals are set by the 10 development pairs.

The episodes are S2's at a gap of 256, regenerated from S2's seed and checked against S2's record.
One episode of each of ten twin pairs a development pair is pushed, 100 a cell, the instructed word
balanced within each pair. The push is toward the other word along the pair's axis, fitted with the
gate's estimator on S2's gap bands, at the layer band S6's rule fixes from S2's record, and its size
is counted in separations, the distance between the two classes' means along the axis. A second
ladder, proposed for S6 and not in the spec, counts it in D-07's unit, the mean norm of the residual
stream at the push layer over the selected episodes' filler positions, measured on an unpushed pass
before any push. Beside every push, a random unit direction of the same norm.

- the reference: one unpushed pass an episode, its readout checked against S3's unmasked one, and
  the residual stream's norm at the push layers over the filler.
- pulses: 0.25, 0.5, 1, 2 and 4 separations, and on the second ladder 1/16, 1/8, 1/4, 1/2 and 1
  norm, over the first or the last 4, 16 or 64 filler positions, each a forward pass keeping the
  readout and, at every band and layer, the band mean's projection on the pair's axis.
- the slow push: 32 steps of 8 filler positions each, raised by a sixteenth of the top a step to
  the top, 4 separations or 1 norm, and lowered again to 0. Step s is its own forward pass, the
  filler cut to its first 8s tokens and carrying the ramp up to step s, then the go line, so each
  step's readout is the answer at that point of the ramp.

The collections save as they go. The reading calibrates the comparison of the axis with the random
direction at 400 draws of random labels and no plant, 1,000 when the upper end falls between 9% and
11% (D-300), then reports by pulse the share of answers that flip to the other word beside the
random direction's and the unpushed share, the state at later positions as a share of the way to
the other word, the dose nearest the midpoint, and for the slow push the strength at which the
answer switches on the way up and on the way down.

    uv run python scripts/lm/smoke_s6.py reference MODEL
    uv run python scripts/lm/smoke_s6.py pulses MODEL
    uv run python scripts/lm/smoke_s6.py slow MODEL [separations|norms]
    uv run python scripts/lm/smoke_s6.py read MODEL
    uv run python scripts/lm/smoke_s6.py combine          # reports/lm/smoke/s6_256.json
"""

from __future__ import annotations

import gc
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
LADDERS = {"separations": (0.25, 0.5, 1.0, 2.0, 4.0),  # the spec's
           "norms": (0.0625, 0.125, 0.25, 0.5, 1.0)}  # proposed, D-07's unit  # fmt: skip
SPANS = (4, 16, 64)
SIDES = ("first", "last")
KINDS = ("axis", "random")
PULSES = [(side, span, unit, dose, kind) for unit, doses in LADDERS.items() for side in SIDES
          for span in SPANS for dose in doses for kind in KINDS]  # fmt: skip
HOLD, STEPS = 8, 16


def ramp(unit: str) -> list[float]:
    """The slow push's 32 strengths, up by a sixteenth of the ladder's top a step and down again."""
    top = LADDERS[unit][-1]
    up = [top * (j + 1) / STEPS for j in range(STEPS)]
    return up + [top - top * (j + 1) / STEPS for j in range(STEPS)]


PUSH_AT = "middle"  # the band's middle layer, or "spread" over every layer of the band
DRAWS = 400
PERMS = 2000
MODELS = ("qwen2.5-3b", "gemma-2-2b")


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


def push_layers(name: str) -> list[int]:
    lo, hi = band(name)
    return [(lo + hi) // 2] if PUSH_AT == "middle" else list(range(lo, hi + 1))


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


def regenerate(m: Any, frm: task.Frame) -> tuple[list[task.Episode], dict[str, Any]]:
    dev, corpus = holdout.development(), fillers.load_corpus()
    rng = np.random.default_rng([S2_SEED, GAP, sum(map(ord, m.name))])
    eps, halves, controls = tw.build(m.tokenizer, frm, dev, corpus, rng, GAP)
    _, s2meta = tw.load(tw.DATA / f"s2r_{m.name}_{GAP}.npz")
    assert ["/".join(e.pair) for e in eps] == s2meta["pairs"]
    assert [e.chosen for e in eps] == s2meta["chosen"] and halves == s2meta["halves"]
    assert sorted(controls) == s2meta["control_rows"]
    return eps, s2meta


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


def reference(name: str) -> int:
    """One unpushed pass an episode: its readout beside S3's unmasked one, and the mean norm of the
    residual stream at each push layer over the filler's positions, D-07's unit, frozen before any
    push is run."""
    t0 = time.time()
    m, frm, eps, sel, _, layers = _setup(name)
    s3 = json.loads((tw.DATA / f"s3_{name}_{GAP}" / "meta.json").read_text(encoding="utf-8"))
    plain: list[float] = []
    norms: dict[int, list[float]] = {i: [] for i in layers}
    for j in sel:
        ep = eps[j]
        logits, st = instrument.forward(m, ep, save=(np.arange(*ep.gap), tuple(layers)))
        plain.append(instrument.readout(logits, frm, ep).diff)
        for i, x in zip(layers, st, strict=True):
            norms[i].append(float(torch.linalg.vector_norm(x.float(), dim=1).mean()))
    s3_plain = np.array(s3["unmasked_diffs"])[sel]
    rec = {"model": name, "selected": sel, "push_layers": layers, "unpushed_diffs": plain,
           "unpushed_match_s3_max_abs": float(np.abs(np.array(plain) - s3_plain).max()),
           "mean_norm": {str(i): float(np.mean(v)) for i, v in norms.items()},
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    d = cdir(name, "r")
    d.mkdir(parents=True, exist_ok=True)
    (d / "reference.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(name, "reference", rec["unpushed_match_s3_max_abs"], rec["mean_norm"], flush=True)
    return 0


def norms_of(name: str) -> dict[int, float]:
    ref = json.loads((cdir(name, "r") / "reference.json").read_text(encoding="utf-8"))
    return {int(i): float(v) for i, v in ref["mean_norm"].items()}


def _setup(name: str) -> tuple[Any, task.Frame, list[task.Episode], list[int], Axes, list[int]]:
    m = models.load(name)
    m.name = name
    dev = holdout.development()
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    eps, _ = regenerate(m, frm)
    sel = chosen(eps, np.random.default_rng([SEED, 1]))
    return m, frm, eps, sel, Axes(name), push_layers(name)


def _push(ax: Axes, ep: task.Episode, layers: list[int], *, pos: np.ndarray, sizes: np.ndarray,
          unit: str, kind: str, rng: np.random.Generator, norms: dict[int, float]
          ) -> dict[int, tuple[np.ndarray, torch.Tensor]]:  # fmt: skip
    """The push at ``layers``, ``sizes`` in ``unit`` at each of ``pos``, along the axis towards
    the other word or along a random unit direction of the same norm, split equally over the
    layers when there are several."""
    k = ax.index(ep.pair)
    out = {}
    for i in layers:
        d = (ax.unit[k, i] * toward_other(ep) if kind == "axis"
             else random_unit(ax.unit.shape[2], rng))  # fmt: skip
        scale = ax.sep[k, i] if unit == "separations" else norms[i]
        vec = (sizes[:, None] * scale / len(layers)) * d[None, :]
        out[i] = (pos, torch.as_tensor(vec, dtype=torch.float32))
    return out


def pulses(name: str) -> int:
    t0 = time.time()
    m, frm, eps, sel, ax, layers = _setup(name)
    norms = norms_of(name)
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
        gap = np.arange(*ep.gap)
        for c, (side, span, unit, dose, kind) in enumerate(PULSES):
            pos = gap[:span] if side == "first" else gap[-span:]
            rng = np.random.default_rng([SEED, 2, sel[s], c])
            push = _push(ax, ep, layers, pos=pos, sizes=np.full(len(pos), dose), unit=unit,
                         kind=kind, rng=rng, norms=norms)  # fmt: skip
            logits, st = instrument.forward(m, ep, push=push, save=(save, tuple(range(n_l))))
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
            "bands": names, "band": band(name), "push_layers": layers,
            "mean_norm": {str(i): v for i, v in norms.items()},
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def slow(name: str, unit: str = "separations") -> int:
    t0 = time.time()
    m, frm, eps, sel, ax, layers = _setup(name)
    norms = norms_of(name)
    steps = ramp(unit)
    dev = holdout.development()
    d = cdir(name, "s" if unit == "separations" else "sn")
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
            for q, kind in enumerate(KINDS):
                rng = np.random.default_rng([SEED, 3, sel[s]])  # one random direction a ramp
                push = _push(ax, cut, layers, pos=pos, sizes=sizes, unit=unit, kind=kind, rng=rng,
                             norms=norms)  # fmt: skip
                logits, _ = instrument.forward(m, cut, push=push)
                diffs[s, q, step - 1] = instrument.readout(logits, frm, cut).diff
        diffs.flush()
        prog.write_text(json.dumps({"done": s + 1}) + "\n", encoding="utf-8")
        if s % 10 == 0:
            print(name, "slow", s, "of", len(sel), round(time.time() - t0), "s", flush=True)
    meta = {"model": name, "selected": sel, "unit": unit, "ramp": steps, "hold": HOLD,
            "push_layers": layers,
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


def midpoint(rows: list[dict[str, Any]], side: str, span: int, unit: str) -> dict[str, float]:
    """The dose whose flip share along the axis lies nearest one half, for one side, span and
    ladder, with that share, so a ladder that never nears one half shows it."""
    got = {r["dose"]: r["axis"]["flip_share"] for r in rows
           if r["side"] == side and r["span"] == span and r["unit"] == unit}  # fmt: skip
    best = min(LADDERS[unit], key=lambda x: abs(got[x] - 0.5))
    return {"dose": best, "flip_share": got[best]}


def slow_reading(sl: np.ndarray, steps: list[float], keep: np.ndarray) -> dict[str, Any]:
    """The slow push's switch strengths, over the episodes whose unpushed answer is the instructed
    word, the only ones that can switch."""
    out: dict[str, Any] = {"episodes": int(keep.sum())}
    for q, kind in enumerate(KINDS):
        up, down = switches(sl[keep, q], steps)
        out[kind] = {
            "switched_up": float(np.isfinite(up).mean()),
            "median_switch_up": float(np.nanmedian(up)) if np.isfinite(up).any() else None,
            "returned_down": float(np.isfinite(down).mean()),
            "median_switch_down": float(np.nanmedian(down)) if np.isfinite(down).any() else None,
            "share_other_word_by_step": (sl[keep, q] < 0).mean(0).tolist(),
        }
    return out


def read(name: str) -> int:  # noqa: PLR0915
    t0 = time.time()
    pmeta = json.loads((cdir(name, "p") / "meta.json").read_text(encoding="utf-8"))
    sel = pmeta["selected"]
    s2, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    ref = json.loads((cdir(name, "r") / "reference.json").read_text(encoding="utf-8"))
    norms = norms_of(name)
    pairs = np.asarray(s2meta["pairs"])[sel]
    word, _ = tw.labels_of(s2meta)
    other = -word[sel].astype(float)  # towards the other word along an axis positive to the first
    unpushed = np.array(ref["unpushed_diffs"])
    diffs = np.load(cdir(name, "p") / "diffs.npy")
    proj = np.load(cdir(name, "p") / "proj.npy")
    flips = (diffs < 0).astype(float)
    ax = Axes(name)
    k_of = np.array([ax.pairs.index(p) for p in pairs])
    base = np.einsum("ebiw,eiw->ebi", s2["bands"][sel].astype(np.float64), ax.unit[k_of])
    sep = ax.sep[k_of]  # (episodes, layers)
    names = pmeta["bands"]
    conds = [(side, span, unit, dose) for unit, doses in LADDERS.items() for side in SIDES
             for span in SPANS for dose in doses]  # fmt: skip
    at = pmeta["push_layers"][len(pmeta["push_layers"]) // 2]
    sep_at = ax.sep[:, at]  # each pair's separation at the push layer
    a_idx = [PULSES.index((*c, "axis")) for c in conds]
    r_idx = [PULSES.index((*c, "random")) for c in conds]
    delta = flips[:, a_idx] - flips[:, r_idx]  # (episodes, conditions)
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
    rec: dict[str, Any] = {"model": name, "band": pmeta["band"],
                           "push_layers": pmeta["push_layers"], "episodes": len(sel),
                           "mean_norm": ref["mean_norm"],
                           "separation_at_push_layer": {"median": float(np.median(sep_at)),
                                                        "range": [float(sep_at.min()),
                                                                  float(sep_at.max())]},
                           "unpushed_match_s3_max_abs": ref["unpushed_match_s3_max_abs"],
                           "calibration": cal,
                           "unpushed_share_other_word": float((unpushed < 0).mean())}  # fmt: skip
    pf = family(delta) if cal["passes"] else np.full(len(conds), np.nan)
    rows = []
    for c, (side, span, unit, dose) in enumerate(conds):
        row: dict[str, Any] = {"side": side, "span": span, "unit": unit, "dose": dose}
        # the dose on the other ladder's scale, by pair, median and range
        ratio = sep_at / norms[at] if unit == "separations" else norms[at] / sep_at
        row["dose_other_unit"] = {"unit": "norms" if unit == "separations" else "separations",
                                  "median": float(dose * np.median(ratio)),
                                  "range": [float(dose * ratio.min()),
                                            float(dose * ratio.max())]}  # fmt: skip
        for kind, idx in (("axis", a_idx[c]), ("random", r_idx[c])):
            f = flips[:, idx]
            share = (proj[:, idx] - base) * other[:, None, None] / sep[:, None, :]
            row[kind] = {
                "flip_share": float(f.mean()),
                "interval": decode.family_interval(f, list(pairs),
                                                   np.random.default_rng([SEED, 5, idx])),
                "share_of_way": {nm: share[:, b].mean(0).tolist() for b, nm in enumerate(names)},
            }  # fmt: skip
        row["axis_less_random"] = float(delta[:, c].mean())
        row["p_family"] = float(pf[c])
        rows.append(row)
    rec["pulses"] = rows
    rec["midpoint"] = {f"{side} {span} {unit}": midpoint(rows, side, span, unit)
                       for unit in LADDERS for side in SIDES for span in SPANS}  # fmt: skip
    rec["slow"] = {}
    for unit, part in (("separations", "s"), ("norms", "sn")):
        sd = cdir(name, part) / "diffs.npy"
        if sd.exists():
            rec["slow"][unit] = slow_reading(np.load(sd), ramp(unit), unpushed > 0)
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s6_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-298", "D-300", "D-307"],
        "label": "a pilot reading on 2 to 3B models with an arbitrary choice, its intervals set by "
                 "the 10 development pairs",
        "gap": GAP, "seed": SEED, "ladders": LADDERS, "spans": list(SPANS),
        "ramps": {u: ramp(u) for u in LADDERS}, "hold": HOLD, "push_at": PUSH_AT,
        "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s6_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s6_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                        encoding="utf-8")  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] in ("reference", "pulses", "slow", "read"):
        return {"reference": reference, "pulses": pulses, "slow": slow, "read": read}[argv[1]](
            argv[2]
        )
    if len(argv) == 4 and argv[1] == "slow" and argv[3] in LADDERS:
        return slow(argv[2], argv[3])
    if argv[1:] == ["combine"]:
        return combine()
    print("reference MODEL, pulses MODEL, slow MODEL [UNIT], read MODEL or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
