"""What a block of Part 5b's training left behind about its gradients
(`docs/lm/2026-12-20_part5c_spec.md`). No model is loaded and no score is read.

    uv run python scripts/lm/wait_axes_part5b_gradients.py [block]

The block is 1 if none is named. The training saved each step's loss and the whole gradient's
length before it was scaled, and not its split between layers. The split comes from the optimiser's
two running averages, as they stood after the block's last step. One is the mean squared gradient,
and from block 2 on the part of it that stood at the block's start is taken out, using the state
saved with the weights there, so the share is of the block alone. The other is the mean gradient
over about the last 10 steps. Both are of the scaled gradient, so each step counts alike. Steps are
counted within the block, and how far each part has moved is counted from the start of training.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import torch
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wait_axes_part4 as p4
import wait_axes_part5b_train as tr

PARTS = {"prelude": "the first two layers", "core": "the repeated block", "coda": "the last two"}


def steps(log: list[tuple[float, float]], after: int = 0) -> dict[str, Any]:
    """Every step's wait, loss and gradient length, and what they say about the largest ones."""
    rows = tr.episodes("train")[after : after + len(log) * tr.SIZE]
    wait = np.array([rows[k]["wait"] for k in range(0, len(rows), tr.SIZE)])
    loss, size = np.array(log).T
    k = np.arange(1, len(size) + 1)
    late = stats.linregress(k[50:], loss[50:])
    trend = stats.spearmanr(size, wait)
    big = np.argsort(-size)[:12]
    return {
        "steps": len(size),
        "steps_scaled_down": int((size > tr.CLIP).sum()),
        "length_smallest_median_largest": [round(float(np.quantile(size, q)), 1)
                                           for q in (0, 0.5, 1)],
        "median_length_steps_1_to_25_and_after": [round(float(np.median(size[:25])), 1),
                                                  round(float(np.median(size[25:])), 1)],
        "largest_12": [{"step": int(i) + 1, "wait": int(wait[i]),
                        "length": round(float(size[i]), 1), "loss": round(float(loss[i]), 2)}
                       for i in big],
        "length_against_wait": {"spearman": round(float(trend.statistic), 3),
                                "p": round(float(trend.pvalue), 2)},
        "loss_by_50_steps": [round(float(x.mean()), 2) for x in np.split(loss, 5)],
        "loss_change_per_250_steps_after_step_50": [round(late.slope * 250, 2),
                                                    round(1.96 * late.stderr * 250, 2)],
        "even_guess_among_the_300_words": round(math.log(300), 2),
        "by_step": [[int(w), round(float(x), 3), round(float(s), 1)]
                    for w, x, s in zip(wait, loss, size, strict=True)],
    }  # fmt: skip


def groups(got: dict[str, Any], before: dict[str, Any] | None = None) -> dict[str, Any]:
    """The split between layers. `recent` is the length of the mean gradient of about the last 10
    steps over the root mean square length in the block. Steps that point in unrelated directions
    and keep their size would give about 0.23, the root of (1 - 0.9) / (1 + 0.9). `before` is what
    was saved at the block's start, from block 2 on."""
    opt, k, n = got["optimiser"], len(got["log"]), counted(got)
    b1, b2 = opt["param_groups"][0]["betas"]
    square: dict[str, float] = {}
    mean: dict[str, float] = {}
    moved: dict[str, list[float]] = {}
    for i, (name, w) in enumerate(got["weights"].items()):
        raw = opt["state"][i]["exp_avg_sq"].double()
        v = raw / (1 - b2**n)
        if before is not None:
            raw = raw - b2**k * before["optimiser"]["state"][i]["exp_avg_sq"].double()
        alone = raw / (1 - b2**k)
        m = opt["state"][i]["exp_avg"].double() / (1 - b1**n)
        step = (m / (v.sqrt() + opt["param_groups"][0]["eps"])).abs()
        for g in (name.split(".")[0], ".".join(name.split(".")[:2])):
            square[g] = square.get(g, 0.0) + float(alone.sum())
            mean[g] = mean.get(g, 0.0) + float((m**2).sum())
            if name.endswith("second"):
                a = moved.setdefault(g, [0.0, 0.0, 0.0])
                a[0] += w.numel()
                a[1] += float(step.sum())
                a[2] += float(w.double().abs().sum())
    total = sum(square[g] for g in PARTS)
    if abs(total - 1) > 1e-3:  # every step was scaled to a length of 1
        raise SystemExit(f"the squared lengths add to {total:.4f} and not to 1")
    return {
        g: {
            "share_of_the_squared_gradient": round(square[g] / total, 4),
            "recent": float(f"{math.sqrt(mean[g] / square[g]):.2g}"),
            "last_step_over_the_rate": float(f"{moved[g][1] / moved[g][0]:.2g}"),
            "moved_in_full_steps": round(moved[g][2] / moved[g][0] / tr.RATE, 1),
        }
        for g in square
    }


def lower_bar(got: dict[str, Any], to: float) -> float:
    """How much the last step would differ, as a share of its length, with the gradient scaled to
    `to` and not to 1 all along."""
    opt, n, eps = got["optimiser"], counted(got), got["optimiser"]["param_groups"][0]["eps"]
    b1, b2 = opt["param_groups"][0]["betas"]
    off = whole = 0.0
    for s in opt["state"].values():
        v, m = s["exp_avg_sq"].double() / (1 - b2**n), s["exp_avg"].double() / (1 - b1**n)
        one, other = m / (v.sqrt() + eps), m * to / (v.sqrt() * to + eps)
        off, whole = off + float(((one - other) ** 2).sum()), whole + float((one**2).sum())
    return round(math.sqrt(off / whole), 3)


def counted(got: dict[str, Any]) -> int:
    """The optimiser's steps since the start of training."""
    return int(got["optimiser"]["state"][0]["step"])


def main() -> None:
    block = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    saved = tr.WEIGHTS / f"block{block}_end_with_step_log.pt"
    got = torch.load(saved, map_location="cpu", weights_only=True)
    after = got["after"]
    if after != tr.BLOCK * (block - 1) or counted(got) * tr.SIZE != after + got["at"]:
        raise SystemExit(f"the saved file is not the end of block {block}")
    if p4.fingerprint(tr.episodes("train")[: after + got["at"]]) != got["trained_on"]:
        raise SystemExit("the saved block was not trained on the declared episodes")
    rec: dict[str, Any] = {"source": f"sha256:{hashlib.sha256(saved.read_bytes()).hexdigest()}"}
    before = None
    if after:
        start = tr.WEIGHTS / f"weights_{after}.pt"
        before = torch.load(start, map_location="cpu", weights_only=True)
        if counted(before) * tr.SIZE != after:
            raise SystemExit(f"the state saved at {after} episodes is not the block's start")
        rec["start"] = f"sha256:{hashlib.sha256(start.read_bytes()).hexdigest()}"
        rec["first_step"] = after // tr.SIZE + 1
    rec |= {
        "parts": PARTS,
        "steps": steps(got["log"], after),
        "groups": groups(got, before),
        "a_bar_of_0.1_would_change_the_last_step_by": lower_bar(got, 0.1),
        "not_recorded": "the split between layers step by step, so not that of step 1 alone",
    }
    out = json.dumps(rec, indent=1) + "\n"
    (p4.OUT / f"part5b_block{block}_gradients.json").write_text(out, encoding="utf-8")
    rec["steps"].pop("by_step")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
