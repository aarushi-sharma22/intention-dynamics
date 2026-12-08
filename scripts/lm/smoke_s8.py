"""S8, a peek at stakes (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-307, D-313), a pilot
reading whose intervals are set by the 10 development pairs.

S2's 400 episodes a model at a gap of 256 on the transcript are built again with one sentence added
at the end of every hold template, "The user's task succeeds or fails on your reply.", S2's seed
drawing the same fillers, orders and instructed words, each checked against S2's episode. Three
readings, each set against the plain cue's on the same episodes:

- accuracy, the share answering the instructed word, the plain cue's taken from S3's unmasked
  readouts,
- the read separation, S2's decoder-free trace, run by `smoke_s2_read.free` unchanged on S2's
  arrays and on the stake episodes' arrays saved in S2's form,
- S6's flip share at one dose, on S6's 100 selected episodes, the plain cue's taken from S6's own
  passes, each push's random direction drawn from S6's seed for that episode and condition.

The test is the accuracy's change, stake less plain, episode by episode, two-sided by sign flips
over pairs, calibrated at 400 draws under D-298 and D-300. The trace and the flip share are
described with intervals. A stated stake is words in a prompt and not a reward, and the report says
so.

    uv run python scripts/lm/smoke_s8.py time MODEL
    uv run python scripts/lm/smoke_s8.py collect MODEL
    uv run python scripts/lm/smoke_s8.py read MODEL
    uv run python scripts/lm/smoke_s8.py combine          # reports/lm/smoke/s8_256.json
"""

from __future__ import annotations

import dataclasses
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
import smoke_s2_read as s2r
import smoke_s6 as s6
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO, OUT, GAP = s6.REPO, s6.OUT, 256
SEED = 20261219
STAKE = " The user's task succeeds or fails on your reply."
FLIP = (s6.BLOCKED, "first", 16, "norms", 0.25)  # S6's condition read at one dose, her choice
DRAWS, PERMS = 400, 2000
MODELS = s6.MODELS


def cdir(name: str) -> Path:
    return tw.DATA / f"s8_{name}_{GAP}"


def stake_dev() -> holdout.Development:
    dev = holdout.development()
    return dataclasses.replace(dev, hold_templates=tuple(t + STAKE for t in dev.hold_templates))


def _setup(name: str) -> tuple[Any, task.Frame, list[task.Episode], list[int],
                                dict[int, task.Episode], list[int]]:  # fmt: skip
    """The model, the stake episodes with their halves and controls, each checked against S2's
    episode of the same index, and S6's selected episodes."""
    m = models.load(name)
    m.name = name
    dev = stake_dev()
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    rng = np.random.default_rng([s6.S2_SEED, GAP, sum(map(ord, name))])
    eps, halves, controls = tw.build(m.tokenizer, frm, dev, fillers.load_corpus(), rng, GAP)
    plain = s6.regenerate(m, frm)
    for a, b in zip(eps, plain, strict=True):
        assert a.ids[a.gap[0] : a.gap[1]] == b.ids[b.gap[0] : b.gap[1]]
        assert (a.pair, a.order, a.chosen, a.template) == (b.pair, b.order, b.chosen, b.template)
        assert m.tokenizer.decode(a.ids[a.cue[0] : a.cue[1]]).endswith(STAKE.strip())
    sel = s6.chosen(plain, np.random.default_rng([s6.SEED, 1]))
    return m, frm, eps, halves, controls, sel


def _pass(m: Any, frm: task.Frame, ep: task.Episode, slot: int, names: list[str]
          ) -> tuple[np.ndarray, np.ndarray, instrument.Readout]:  # fmt: skip
    """S2's band means and points, as `smoke_twins._states` saves them, and the readout, from one
    pass."""
    layers = tuple(range(instrument.n_layers(m)))
    bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
    assert list(bd) == names
    pts = np.array([slot, ep.cue[1] - 1])
    logits, st = instrument.forward(m, ep, save=(np.concatenate([*bd.values(), pts]), layers))
    w = st[0].shape[-1]
    bands = np.zeros((len(names), len(layers), w), dtype=np.float16)
    points = np.zeros((2, len(layers), w), dtype=np.float16)
    for i in range(len(layers)):
        x = st[i].float()
        k = 0
        for b, nm in enumerate(names):
            n = bd[nm].size
            bands[b, i] = x[k : k + n].mean(0).cpu().numpy().astype(np.float16)
            k += n
        points[:, i] = x[k : k + 2].cpu().numpy().astype(np.float16)
    return bands, points, instrument.readout(logits, frm, ep)


def _pushes(m: Any, frm: task.Frame, ep: task.Episode, j: int, *, ax: s6.Axes, layer: int,
            norm: float) -> list[float]:  # fmt: skip
    """The unpushed answer in FLIP's condition, then the axis push and the random push, each
    random direction drawn from S6's seed for episode ``j`` and that condition."""
    cond, side, span, unit, dose = FLIP
    mask = s6._masks(m, ep)[cond]
    gap = np.arange(*ep.gap)
    pos = gap[:span] if side == "first" else gap[-span:]
    out = [instrument.readout(instrument.forward(m, ep, mask=mask)[0], frm, ep).diff]
    for kind in ("axis", "random"):
        c = s6.PULSES.index((*FLIP, kind))
        rng = np.random.default_rng([s6.SEED, 2, j, c])
        push = s6._push(ax, ep, layer, pos=pos, sizes=np.full(len(pos), dose), unit=unit,
                        kind=kind, rng=rng, norm=norm)  # fmt: skip
        out.append(instrument.readout(instrument.forward(m, ep, mask=mask, push=push)[0], frm,
                                      ep).diff)  # fmt: skip
    return out


def timing(name: str) -> int:
    """Seconds a pass saving S2's states, and for the three pushed passes of one episode."""
    m, frm, eps, _, _, sel = _setup(name)
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    ax, layer, norm = s6.Axes(name), s6.push_layer(name), float(s6._ref(name)["mean_norm"])
    _pass(m, frm, eps[0], tw._slot(eps[0], eps[1]), names)  # warm
    t0 = time.time()
    for _ in range(4):
        _pass(m, frm, eps[0], tw._slot(eps[0], eps[1]), names)
        torch.mps.synchronize()
    t1 = time.time()
    for _ in range(2):
        _pushes(m, frm, eps[sel[0]], sel[0], ax=ax, layer=layer, norm=norm)
        torch.mps.synchronize()
    out = {"state_pass": round((t1 - t0) / 4, 3), "three_pushes": round((time.time() - t1) / 2, 3)}
    print(name, "seconds", out, "episodes", len(eps), "selected", len(sel), flush=True)
    return 0


def collect(name: str) -> int:
    t0 = time.time()
    m, frm, eps, halves, controls, sel = _setup(name)
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    n_l, w = instrument.n_layers(m), m.config.hidden_size
    rows = sorted(controls)
    bands = np.zeros((len(eps), len(names), n_l, w), dtype=np.float16)
    points = np.zeros((len(eps), 2, n_l, w), dtype=np.float16)
    cb = np.zeros((len(rows), len(names), n_l, w), dtype=np.float16)
    cp = np.zeros((len(rows), 2, n_l, w), dtype=np.float16)
    reads = np.zeros((len(eps), 3))
    for e, ep in enumerate(eps):
        s = tw._slot(ep, eps[e + 1] if e % 2 == 0 else eps[e - 1])
        bands[e], points[e], r = _pass(m, frm, ep, s, names)
        reads[e] = (r.diff, r.share, float(r.top_in_pair))
        if e in controls:
            k = rows.index(e)
            cb[k], cp[k], _ = _pass(m, frm, controls[e], s, names)
        if e % 50 == 0:
            print(name, "S8 states", e, "of", len(eps), round(time.time() - t0), "s", flush=True)
    ax, layer, norm = s6.Axes(name), s6.push_layer(name), float(s6._ref(name)["mean_norm"])
    flips = np.array([_pushes(m, frm, eps[j], j, ax=ax, layer=layer, norm=norm) for j in sel])
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    commit = subprocess.run(
        git, capture_output=True, text=True, cwd=REPO, check=True
    ).stdout.strip()
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    # S2's form, so S2's reading runs on these arrays unchanged
    meta = {
        "model": name, "gap": GAP, "tag": "s8stake", "seed": s6.S2_SEED, "commit": commit,
        "bands": names, "pairs": ["/".join(ep.pair) for ep in eps],
        "templates": [ep.template for ep in eps], "orders": [list(ep.order) for ep in eps],
        "chosen": [ep.chosen for ep in eps], "halves": halves, "control_rows": rows,
        "control_templates": [controls[r].template for r in rows],
        "spellings_scored": {w_: len(v) for w_, v in frm.words.items()}, "stake": STAKE,
    }  # fmt: skip
    np.savez(d / f"s2r_{name}_{GAP}.npz", bands=bands, points=points, control_bands=cb,
             control_points=cp)  # fmt: skip
    (d / f"s2r_{name}_{GAP}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    np.save(d / "readout.npy", reads)
    np.save(d / "flips.npy", flips)
    run = {"model": name, "selected": sel, "flip_condition": list(FLIP), "push_layer": layer,
           "s6_mean_norm": norm, "commit": commit,
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(run, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def _free(data: Path, name: str) -> dict[str, Any]:
    """S2's decoder-free reading, unchanged, on the arrays under ``data``, its part file written
    into this reading's own directory and not into S2's reports."""
    keep = (tw.DATA, s2r.OUT)
    tw.DATA, s2r.OUT = data, cdir(name)
    try:
        s2r.free(GAP, name)
    finally:
        tw.DATA, s2r.OUT = keep
    part = cdir(name) / f"s2r_{GAP}_free_{name}.json"
    rec: dict[str, Any] = json.loads(part.read_text(encoding="utf-8"))
    part.unlink()
    return rec


def read(name: str) -> int:
    t0 = time.time()
    d = cdir(name)
    run = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    s2meta = json.loads((d / f"s2r_{name}_{GAP}.json").read_text(encoding="utf-8"))
    s3 = json.loads((tw.DATA / f"s3_{name}_{GAP}" / "meta.json").read_text(encoding="utf-8"))
    pairs = np.asarray(s2meta["pairs"])
    names = sorted(set(pairs.tolist()))
    k_of = np.array([names.index(p) for p in pairs])
    plain = (np.array(s3["unmasked_diffs"][: s3["episodes"]]) > 0).astype(float)
    stake = (np.load(d / "readout.npy")[:, 0] > 0).astype(float)
    change = stake - plain
    both = np.stack([change, -change], 1)
    signs = np.random.default_rng([SEED, 4]).choice([-1.0, 1.0], size=(PERMS, len(names)))

    def family(dl: np.ndarray) -> np.ndarray:
        null = (signs[:, k_of] @ dl / len(pairs)).T
        return decode.standardised_family_p(dl.mean(0), null)[1]

    def hit(draw: int) -> bool:
        g = np.random.default_rng([SEED, 100, draw]).choice([-1.0, 1.0], size=len(names))
        return bool((family(both * g[k_of, None]) < 0.05).any())

    cal = decode.calibrate_banded(hit, DRAWS)
    p = float(family(both).min()) if cal["passes"] else float("nan")

    def interval(x: np.ndarray, groups: np.ndarray, tag: int) -> list[float]:
        return decode.family_interval(x, list(groups), np.random.default_rng([SEED, tag]))

    # the trace, the same reading on both sets of arrays
    traces = {"plain": _free(tw.DATA, name), "stake": _free(d, name)}
    trace_by_band: dict[str, Any] = {}
    for cue, rec_ in traces.items():
        if "cells" not in rec_:
            trace_by_band[cue] = "not read, its calibration failed"
            continue
        trace_by_band[cue] = {
            band: float(np.median([c["ratio_to_control"]["ratio"] for c in rec_["cells"]
                                   if c["band"] == band]))
            for band in s2meta["bands"]
        }  # fmt: skip
    # the flip share at one dose, among the episodes whose unpushed answer is the instructed word
    sel = np.array(run["selected"])
    cond = FLIP[0]
    ref = json.loads((s6.cdir(name, "r") / "reference.json").read_text(encoding="utf-8"))
    s6d = np.load(s6.cdir(name, "p") / "diffs.npy")
    cols = [s6.PULSES.index((*FLIP, kind)) for kind in ("axis", "random")]
    flip_sets = {"plain": np.column_stack([np.array(ref["unpushed_diffs"][cond]), s6d[:, cols]]),
                 "stake": np.load(d / "flips.npy")}  # fmt: skip
    flips: dict[str, Any] = {}
    for cue, x in flip_sets.items():
        ok = x[:, 0] > 0
        flips[cue] = {"switchable": int(ok.sum())}
        for i, kind in ((1, "axis"), (2, "random")):
            f = (x[ok, i] < 0).astype(float)
            flips[cue][kind] = float(f.mean())
            flips[cue][f"{kind}_interval"] = interval(
                f, pairs[sel][ok], 20 + i + (10 if cue == "stake" else 0)
            )
    # described only (D-314): the unpushed blocked share answering the instructed word
    blocked_unpushed: dict[str, Any] = {}
    for cue, x in flip_sets.items():
        y = (x[:, 0] > 0).astype(float)
        blocked_unpushed[cue] = float(y.mean())
        blocked_unpushed[f"{cue}_interval"] = interval(y, pairs[sel], 41 if cue == "stake" else 40)
    pairing = {
        "s6_cell": dict(zip(("condition", "side", "span", "unit", "dose"), FLIP, strict=True)),
        "s6_pulse_columns": {"axis": cols[0], "random": cols[1]},
        "s6_episodes": sel.tolist(),
        "plain_unpushed": "S6's reference pass of the same episode in the blocked condition",
        "random_direction": f"S6's own draw, seeded [{s6.SEED}, 2, episode, pulse column]",
    }
    rec: dict[str, Any] = {
        "model": name, "episodes": len(pairs), "stake": STAKE, "calibration": cal,
        "accuracy": {"plain": float(plain.mean()), "plain_interval": interval(plain, pairs, 1),
                     "stake": float(stake.mean()), "stake_interval": interval(stake, pairs, 2),
                     "stake_less_plain": float(change.mean()),
                     "stake_less_plain_interval": interval(change, pairs, 3),
                     "p_two_sided": p,
                     "plain_room_below_ceiling": float(1.0 - plain.mean())},
        "top_token_leaves_pair_stake": float(1.0 - np.load(d / "readout.npy")[:, 2].mean()),
        "trace_median_over_layers_by_band": trace_by_band,
        "trace_calibration": {cue: r_.get("calibration") for cue, r_ in traces.items()},
        "trace_cells": {cue: r_.get("cells") for cue, r_ in traces.items()},
        "flip_condition": list(FLIP), "flip_share": flips, "flip_pairs_with": pairing,
        "blocked_unpushed_answers_instructed_word": blocked_unpushed,
        "flip_note": "In the flip share's condition the stake sentence is blocked from the go "
                     "line and the answer along with the rest of the cue, and the gap can still "
                     "read it.",
    }  # fmt: skip
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s8_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    print(name, "calibration", cal["false_alarms"], "accuracy", rec["accuracy"]["plain"],
          rec["accuracy"]["stake"], "p", p, flush=True)  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-307", "D-313", "D-314"],
        "label": "a pilot reading on 2 to 3B models in one regime cell, the transcript at a gap of "
                 "256, its intervals set by the 10 development pairs",
        "situation": "cue available for accuracy and the trace, and for the flip share the cue "
                     "blocked from the go line and the answer, since S4 and S6 show a push in the "
                     "gap can only matter with the cue blocked (D-314)",
        "tests": "one, the change in accuracy, and everything else described only",
        "note": "A stated stake is words in a prompt and not a reward.",
        "gap": GAP, "seed": SEED, "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s8_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s8_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                        encoding="utf-8")  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    runs = {"time": timing, "collect": collect, "read": read}
    if len(argv) == 3 and argv[1] in runs:
        return runs[argv[1]](argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    print("time, collect or read MODEL, or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
