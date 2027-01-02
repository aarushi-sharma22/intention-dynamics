"""The bar of the ruling of 1 January numbered D-520, item 1, on the fitting sets only: whether each
network's free fit of k and s lies inside the forward model's grid extended downwards and within 3
standard errors of its curve.

    uv run python scripts/bio/sim_b_bar.py TASK

The grid is `sim_b_grid_check.extended`, chosen on the fitting sets only and recorded as apparatus.
The curve is each network's fitting set over the span every fitting trial's wait covers, both lines
together as (b) reads them, with each line apart beside it as description. The fit is the reading's,
1,000 resamples on seed 6. Inside the grid means s at neither edge, V0 inside the grid's V0 and k
below the grid's top. The distance from the curve is given two ways, because the ruling's words fit
both: the root mean square over the bins after the first in the curve's own standard errors, which
is the forward model's misfit, and the largest single bin. The record is
`reports/bio/sim/b_bar_TASK.json`. No scoring set is read.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_b_grid_check as gc
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff

BAR = 3.0
RESAMPLES = 1000


def judge(table: ff.Table, parts: list[ff.Session]) -> dict[str, Any]:
    f = ff.fit(table, parts, sr.BIN_S, RESAMPLES, sr.B_SEED)
    curve, total, weight = ff.pool(parts)
    rng = np.random.default_rng(sr.B_SEED)
    n = weight.size
    draws = rng.multinomial(n, np.full(n, 1.0 / n), size=RESAMPLES).astype(float)
    boot = (draws @ total) / (draws @ weight)[:, None]
    se = np.maximum(boot.std(axis=0), 1e-9)
    worst = float(np.max(np.abs((f.model - curve) / se)[1:]))
    span = table.bins * sr.BIN_S
    s_wait, k_wait = f.s * np.sqrt(span), f.k * span
    lo, hi = float(np.exp(table.log_s[0])), float(np.exp(table.log_s[-1]))
    inside = bool(lo * 1.001 < s_wait < hi * 0.999 and table.v[0] <= f.v0 <= table.v[-1]
                  and k_wait < float(table.root_k[-1] ** 2) * 0.999)  # fmt: skip
    return {"k": f.k, "s": f.s, "v0": f.v0, "misfit_rms": f.misfit, "misfit_largest_bin": worst,
            "inside_grid": inside, "passes_rms": bool(inside and f.misfit <= BAR),
            "passes_every_bin": bool(inside and worst <= BAR)}  # fmt: skip


def bar(task: str) -> dict[str, Any]:
    span = (sn.MOUSE_L // 2 if task == "mouse" else min(sn.MONKEY_WAITS)) // sr.BIN
    table = gc.extended(span)
    rec: dict[str, Any] = {"task": task, "span_bins": span, "bar_standard_errors": BAR,
                           "resamples": RESAMPLES, "networks": []}  # fmt: skip
    for seed in range(1, 6):
        net = sr.load_net(task, seed)
        fitted = sr.fit_lines(net, task, seed)
        pos, sd, correct, blocks = sr.wait_positions(net, task, seed, sr.KEYS["fit"], sr.N_SET,
                                                     lines=fitted.lines)  # fmt: skip
        keep = [s != 0 for s in sd]
        args = ([p[k][:, :span] for p, k in zip(pos, keep, strict=True)],
                [s[k] for s, k in zip(sd, keep, strict=True)],
                [correct[k] for k in keep], [blocks[k] for k in keep])  # fmt: skip
        fits = {"together": tuple(range(len(fitted.lines)))}
        if len(fitted.lines) > 1:
            fits |= {f"{int(a)}/{int(b)}": (p,) for p, (a, b) in enumerate(sr.PAIRS[task])}
        got: dict[str, Any] = {"seed": seed}
        for name, which in fits.items():
            parts, _ = sr.b_parts(*args, lines=fitted.lines, which=which)
            got[name] = judge(table, parts) if len(parts) >= 2 else {"reading": "under 2 blocks"}
        rec["networks"].append(got)
    return rec


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in sn.TRIAL_SEEDS:
        out = bar(sys.argv[1])
        (sn.RECORDS / f"b_bar_{sys.argv[1]}.json").write_text(
            json.dumps(out, indent=1) + "\n", encoding="utf-8"
        )
        raise SystemExit(0)
    raise SystemExit(str(__doc__))
