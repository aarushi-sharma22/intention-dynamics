"""Whether the forward model's grid holds the networks' spread curves (spec section 15), on the
fitting sets only, which section 5 allows for every setting.

    uv run python scripts/bio/sim_b_grid_check.py TASK

For each of the task's five networks it pools the fitting set's positions over the span that every
fitting trial's wait covers, as the twins do, and fits k and s twice: on the animals' grid,
`ff.Table.build`, whose s runs from 0.15 to 5 a wait and whose V0 runs from 0.01 to 1.2, and on
the same grid extended down to a sixteenth of that s and to a V0 of 0.0005. It records the curve's
first, middle and last bins, each fit's k, s, the s of a fit with k held at zero and the misfit in
the pooled curve's own standard errors, with 50 resamples, and whether s or V0 sits at a grid edge.
The record is `reports/bio/sim/b_grid_check_TASK.json`. No figure is drawn.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff

S_LOW = 0.15 / 16
V_LOW = 0.0005
RESAMPLES = 50


def extended(bins: int) -> ff.Table:
    """The animals' grid with its s and V0 carried down, the same steps in log s."""
    root_k = np.linspace(0.0, 4.0, 33)
    top = np.linspace(np.log(0.15), np.log(5.0), 31)
    below = np.arange(top[0], np.log(S_LOW) - 1e-9, -(top[1] - top[0]))[::-1][:-1]
    log_s = np.concatenate([below, top])
    state = np.concatenate([np.geomspace(V_LOW / 2, 0.01, 10)[:-1], np.linspace(0.01, 1.0, 18),
                            np.linspace(1.15, 4.0, 16)])  # fmt: skip
    v = np.concatenate([np.geomspace(V_LOW, 0.01, 12)[:-1], np.linspace(0.01, 1.2, 60)])
    grid = np.empty((root_k.size, log_s.size, v.size, bins))
    for i, rk in enumerate(root_k):
        for j, ls in enumerate(log_s):
            var, unit = ff.curves(rk**2, float(np.exp(ls)), state, bins, 1.0 / bins)
            seen = var / unit[:, None] ** 2
            for b in range(bins):
                grid[i, j, :, b] = np.interp(v, seen[:, 0], seen[:, b])
    return ff.Table(bins, root_k, log_s, v, grid)


def fit_on(table: ff.Table, parts: list[ff.Session]) -> dict[str, Any]:
    f = ff.fit(table, parts, sr.BIN_S, RESAMPLES, sr.B_SEED)
    span = table.bins * sr.BIN_S
    s_wait = f.s * np.sqrt(span)
    edge = float(np.exp(table.log_s[0])), float(np.exp(table.log_s[-1]))
    return {"k": f.k, "s": f.s, "flat_s": sr.flat_s(table, parts), "misfit": f.misfit,
            "s_at_edge": bool(s_wait <= edge[0] * 1.001 or s_wait >= edge[1] * 0.999),
            "v0_outside": bool(f.v0 < table.v[0] or f.v0 > table.v[-1])}  # fmt: skip


def check(task: str) -> dict[str, Any]:
    span = (sn.MOUSE_L // 2 if task == "mouse" else min(sn.MONKEY_WAITS)) // sr.BIN
    std, ext = ff.Table.build(span), extended(span)
    rec: dict[str, Any] = {"task": task, "span_bins": span,
                           "grid_animals": {"s_per_wait": [0.15, 5.0], "v0": [0.01, 1.2]},
                           "grid_extended": {"s_per_wait": [float(np.exp(ext.log_s[0])), 5.0],
                                             "v0": [V_LOW, 1.2]}, "networks": []}  # fmt: skip
    for seed in range(1, 6):
        net = sr.load_net(task, seed)
        fitted = sr.fit_lines(net, task, seed)
        pos, sd, correct, blocks = sr.wait_positions(net, task, seed, sr.KEYS["fit"], sr.N_SET,
                                                     lines=fitted.lines)  # fmt: skip
        keep = [s != 0 for s in sd]
        both = tuple(range(len(fitted.lines)))
        parts, _ = sr.b_parts([p[k][:, :span] for p, k in zip(pos, keep, strict=True)],
                              [s[k] for s, k in zip(sd, keep, strict=True)],
                              [correct[k] for k in keep], [blocks[k] for k in keep],
                              lines=fitted.lines, which=both)  # fmt: skip
        curve, _, _ = ff.pool(parts)
        rec["networks"].append({
            "seed": seed,
            "curve_first_middle_last": [float(curve[0]), float(curve[span // 2]),
                                        float(curve[-1])],
            "animals_grid": fit_on(std, parts), "extended_grid": fit_on(ext, parts),
        })  # fmt: skip
    return rec


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in sn.TRIAL_SEEDS:
        out = check(sys.argv[1])
        (sn.RECORDS / f"b_grid_check_{sys.argv[1]}.json").write_text(
            json.dumps(out, indent=1) + "\n", encoding="utf-8"
        )
        raise SystemExit(0)
    raise SystemExit(str(__doc__))
