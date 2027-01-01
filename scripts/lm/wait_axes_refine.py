"""The refinement check on Part 1's read half in gemma-2-2b-it: does each layer after the cut add to
the position the slot already holds, or take from it (`docs/lm/2026-12-20_refinement_spec.md`, D-494
item 3, D-495).

    uv run python scripts/lm/wait_axes_refine.py run      # 800 episodes, three arms
    uv run python scripts/lm/wait_axes_refine.py judge    # the cosines, no pass

The episodes, the cut and the push are those of Part 1's second version. The held-out half is not
opened. `judge` refuses unless the states match the stored readings of the second version.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wait_axes_part1 as p1
import wait_axes_part1_v2 as v2

from intention.lm import wait_axes as wa

DATA = p1.REPO / "data" / "lm_wait_axes" / "refine"
OUT = p1.OUT / "refine.json"
PUSH = 2.0
ARMS = ("none", "toward 2", "away 2")
SAME = 0.999  # the least correlation with the second version's stored readings


def run() -> int:
    t0, (b, e) = time.time(), v2._cut()
    got, vec = dict(np.load(v2.DATA / "cut.npz")), v2._gram()[0]
    y, pair = got["y"], got["pair"]
    f = wa.two_words(vec[:, b], got["at_b"].astype(np.float64), y, pair)
    step = f.move(np.stack([y, -y], 1) * PUSH * f.unit[pair], pair)  # further into the answer
    add = np.stack([np.zeros_like(step), -step, step], 1).astype(np.float32)
    m, tok = p1._model(), p1._tok()
    p = next(m.parameters())
    rows = v2._pairs(tok)
    zero = torch.zeros(len(ARMS), vec.shape[2], device=p.device)
    out = np.empty((len(rows), len(ARMS), e - b + 1, vec.shape[2]), dtype=np.float32)
    for i, (r, _) in enumerate(rows):
        ids = r["ep"].ids
        edit = wa.Edit(b, torch.tensor(add[i], device=p.device), zero, zero[:, 0], zero[:, 0])
        _, st = wa.run(m, ids, len(ids) - 1, len(ARMS), edit=edit,
                       masks=(b, *wa.slot_masks(len(ids), p.dtype, p.device)))  # fmt: skip
        out[i] = st[:, b : e + 1].cpu().numpy()
        if i + 1 in (10, 100, 400):
            p1._say("run", i + 1, "episodes", round(time.time() - t0), "s")
    p1._save(DATA / "states.npz", states=out, y=y, pair=pair, seconds=time.time() - t0)
    p1._say("run", "done", round(time.time() - t0), "s")
    return 0


def _same(states: np.ndarray, vec: np.ndarray, pair: np.ndarray, b: int, e: int) -> dict[str, Any]:
    """The least correlation, over the layers and the pair's two words, of this run's lens readings
    with the second version's, in the two arms both runs hold."""
    old = dict(np.load(v2.DATA / "push.npz"))
    at = {str(r): j for j, r in enumerate(old["rows"])}
    two = np.stack([2 * pair, 2 * pair + 1], 1)
    out = {}
    for a, row in ((0, "none"), (1, "toward 2.0")):
        now = np.stack([np.einsum("iw,ikw->ik", states[:, a, la - b], vec[two, la])
                        for la in range(b, e + 1)], 1)  # fmt: skip
        was = old["q"][:, at[row], b : e + 1]
        out[ARMS[a]] = min(float(np.corrcoef(now[:, j, k], was[:, j, k])[0, 1])
                           for j in range(now.shape[1]) for k in (0, 1))  # fmt: skip
    return out


def _read(position: np.ndarray, step: np.ndarray, basis: np.ndarray,
          pair: np.ndarray) -> dict[str, Any]:  # fmt: skip
    cos, size = wa.plane_cosine(position, step, basis, pair)
    per = wa.stat(wa.by_pair_median(cos, pair))
    low, high = per["interval"]
    word = "strengthens" if low > 0 else "restoring" if high < 0 else "neither"
    return per | {"reads": word, "pairs_above_zero": int((wa.by_pair_median(cos, pair) > 0).sum()),
                  "step_over_position": float(wa.by_pair_median(size, pair).mean())}  # fmt: skip


def judge() -> int:
    b, e = v2._cut()
    got, vec = dict(np.load(DATA / "states.npz")), v2._gram()[0]
    states, y, pair = got["states"].astype(np.float64), got["y"], got["pair"]
    same = _same(states, vec, pair, b, e)
    if min(same.values()) < SAME:
        raise SystemExit(f"the states do not match the second version's readings: {same}")
    none = states[:, 0]
    mid = np.stack([np.mean([none[(pair == p) & (y == s)].mean(0) for s in (1, -1)], axis=0)
                    for p in np.unique(pair)])[pair]  # fmt: skip
    layers: dict[str, Any] = {}
    for la in range(b + 1, e + 1):
        j = la - b
        basis = wa.planes(vec[:, la])
        next_pair = np.roll(basis, -1, axis=0)
        rec: dict[str, Any] = {}
        for a, arm in enumerate(ARMS):
            x, z = states[:, a, j - 1], states[:, a, j] - states[:, a, j - 1]
            rec[arm] = {"declared": _read(x, z, basis, pair)}
            rec[arm]["from the midpoint"] = _read(
                x - mid[:, j - 1], z - (mid[:, j] - mid[:, j - 1]), basis, pair)  # fmt: skip
            rec[arm]["the next pair's plane"] = _read(x, z, next_pair, pair)
            whole = (x * z).sum(1) / (np.linalg.norm(x, axis=1) * np.linalg.norm(z, axis=1))
            rec[arm]["whole state"] = wa.stat(wa.by_pair_median(whole, pair))
            if a:
                d = states[:, a] - none
                rec[arm]["the push alone"] = _read(d[:, j - 1], d[:, j] - d[:, j - 1], basis, pair)
        layers[str(la)] = rec
    count = {arm: {w: sum(layers[k][arm]["declared"]["reads"] == w for k in layers)
                   for w in ("strengthens", "restoring", "neither")} for arm in ARMS}  # fmt: skip
    p1._write(OUT, {
        "decision": "D-494 item 3, D-495", "cut_after": b, "episodes": len(y),
        "pairs": len(np.unique(pair)), "least_correlation_with_second_version": same,
        "layers_by_reading": count, "layers": layers,
        "minutes": round(float(got["seconds"]) / 60, 1)})  # fmt: skip
    print(json.dumps(count, indent=1))
    for name, rec in layers.items():
        for arm in ARMS:
            print(name, arm, {k: [round(v["value"], 3), [round(i, 3) for i in v["interval"]]]
                            for k, v in rec[arm].items()}, flush=True)  # fmt: skip
    return 0


if __name__ == "__main__":
    steps = {"run": run, "judge": judge}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    raise SystemExit(steps[sys.argv[1]]())
