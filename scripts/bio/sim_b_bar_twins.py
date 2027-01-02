"""The twin check on the bar of the ruling numbered D-520, under the ruling numbered D-521, item 1,
on the fitting sets only.

    uv run python scripts/bio/sim_b_bar_twins.py TASK

For each of the task's five networks it reads the fitting set over the span every fitting trial's
wait covers, both lines together as (b) reads them, and fits k and s on the extended grid as the bar
does (`sim_b_bar.judge`). It then plants twins of that set, each block's trials doubled and its
reading noise kept as (b)'s twins have them, with the network's own fitted s and its first bin, at
each of Chen 2021's 1.47, 3.38 and 6.10 per second, 200 twins a rate. Each twin is fitted and judged
as the bar judges the network: the fit of the pooled curve on the extended grid, and the misfit in
standard errors from 1,000 resamples over blocks on seed 6, as the root mean square over the bins
after the first and as the largest single bin. A twin misses the 3 standard error bar in a form
when its misfit in that form is above 3. Twins whose fit leaves the grid are counted apart, since
the grid's edges are D-520's other condition and no threshold moves them.

The bar is recorded as too strict in a form if more than 5% of any network's 600 twins miss it in
that form. Then every network's bar in that form becomes the 95th percentile of its own 600 twins'
misfit in that form, the grid condition unchanged, and the record gives which networks' fitting set
fits pass it. The record is `reports/bio/sim/b_bar_twins_TASK.json`. No scoring set is read.

Two descriptions go beside the check. Each rate's recovery is the share of twins whose k and s both
come back within a factor of 1.5, as (b)'s twins count it. The chain check sets the forward model's
chain, the one its table uses, beside a direct simulation of the two-well form at the network's own
s and first bin, 20,000 trials in steps of 0.2 ms, and beside the same chain on 1,601 positions,
the state's variance at the span's first, middle and last bins.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.linalg import expm
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_b_bar as bb
import sim_b_grid_check as gc
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.floating[Any]]
CHEN_K = (1.47, 3.38, 6.10)
TWINS = 200
SEED = 521  # with the task's trial seed, a stream no set or run uses
TOO_STRICT = 0.05
LEVEL = 95.0
FORMS = ("rms", "largest_bin")
FACTOR = 1.5
CHAIN_TRIALS = 20000
CHAIN_DT = 0.0002


def draws_for(n: int, resamples: int) -> Array:
    """The bar's resampling of ``n`` blocks, the same draws `sim_b_bar.judge` makes."""
    rng = np.random.default_rng(sr.B_SEED)
    out: Array = rng.multinomial(n, np.full(n, 1.0 / n), size=resamples).astype(float)
    return out


def judge(
    table: ff.Table, parts: list[ff.Session], resamples: int = bb.RESAMPLES
) -> dict[str, Any]:
    """The bar's fit and misfits without the resampled fits, which the misfit does not use."""
    curve, total, weight = ff.pool(parts)
    raw = sum((p.raw for p in parts), np.zeros(curve.size)) / weight.sum()
    ks, ss, _ = table.fit(curve[None, :], 1.0 / raw**2)
    model = ff.table_curve(float(ks[0]), float(ss[0]), float(curve[0]), table.bins)
    draws = draws_for(weight.size, resamples)
    boot = (draws @ total) / (draws @ weight)[:, None]
    dev = ((model - curve) / np.maximum(boot.std(axis=0), 1e-9))[1:]
    span = table.bins * sr.BIN_S
    lo, hi = float(np.exp(table.log_s[0])), float(np.exp(table.log_s[-1]))
    inside = bool(lo * 1.001 < ss[0] < hi * 0.999 and table.v[0] <= curve[0] <= table.v[-1]
                  and ks[0] < float(table.root_k[-1] ** 2) * 0.999)  # fmt: skip
    return {"k": float(ks[0] / span), "s": float(ss[0] / np.sqrt(span)), "v0": float(curve[0]),
            "rms": float(np.sqrt((dev**2).mean())), "largest_bin": float(np.abs(dev).max()),
            "inside_grid": inside}  # fmt: skip


def shares(got: list[dict[str, Any]], k: float | None = None,
           s: float | None = None) -> dict[str, Any]:  # fmt: skip
    outside = [not g["inside_grid"] for g in got]
    out: dict[str, Any] = {"twins": len(got), "outside_grid": float(np.mean(outside))}
    if k is not None and s is not None:
        back = [1 / FACTOR <= g["k"] / k <= FACTOR and 1 / FACTOR <= g["s"] / s <= FACTOR
                for g in got]  # fmt: skip
        out["recovered"] = float(np.mean(back))
    for form in FORMS:
        v = np.array([g[form] for g in got])
        mid, top = np.percentile(v, [50, LEVEL])
        out[f"miss_{form}"] = float(np.mean(v > bb.BAR))
        out[f"{form}_median"], out[f"{form}_p95"] = float(mid), float(top)
    out["k_median"] = float(np.median([g["k"] for g in got]))
    return out


def chain_var(k: float, s: float, v0: float, bins: int, n: int) -> Array:
    """The state's variance by bin on the forward model's chain of ``n`` positions, k per second
    and s per root second, reaching as far as the table's does."""
    span = bins * sr.BIN_S
    kw, sw = k * span, s * np.sqrt(span)
    x = ff.positions(1.0 + 4.5 * np.sqrt(4.0 + sw**2), n)
    half = expm(ff.generator(x, kw, sw) / bins / 2.0)
    whole = half @ half
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    law = np.diff(norm.cdf(edges, 1.0, np.sqrt(v0)))
    out = np.empty(bins)
    for b in range(bins):
        if b:
            law = law @ whole
        out[b] = law @ x**2 - (law @ x) ** 2
    return out


def simulated_var(k: float, s: float, v0: float, bins: int,
                  rng: np.random.Generator) -> Array:  # fmt: skip
    x = 1.0 + np.sqrt(v0) * rng.standard_normal(CHAIN_TRIALS)
    per = round(sr.BIN_S / CHAIN_DT)
    out = np.empty(bins)
    for b in range(bins):
        out[b] = x.var()
        for _ in range(per):
            kick = s * np.sqrt(CHAIN_DT) * rng.standard_normal(x.size)
            x += 0.5 * k * (x - x**3) * CHAIN_DT + kick
    return out


def chain_check(s: float, v0: float, bins: int, rng: np.random.Generator) -> dict[str, Any]:
    at = [0, bins // 2, bins - 1]
    out: dict[str, Any] = {"bins_shown": at}
    for k in CHEN_K:
        sim = simulated_var(k, s, v0, bins, rng)
        coarse, fine = chain_var(k, s, v0, bins, 201), chain_var(k, s, v0, bins, 1601)
        gap = float(np.max(np.abs(fine / sim - 1.0)))
        out[str(k)] = {"simulated": sim[at].tolist(), "chain_201": coarse[at].tolist(),
                       "chain_1601": fine[at].tolist(),
                       "chain_201_largest_excess": float(np.max(coarse / sim - 1.0)),
                       "chain_1601_largest_gap": gap}  # fmt: skip
    return out


def check_net(net: sn.LeakyRNN, task: str, seed: int, table: ff.Table, rng: np.random.Generator,
              *, twins: int, n: int = sr.N_SET) -> dict[str, Any]:  # fmt: skip
    span = table.bins
    fitted = sr.fit_lines(net, task, seed, n)
    pos, sd, correct, blocks = sr.wait_positions(net, task, seed, sr.KEYS["fit"], n,
                                                 lines=fitted.lines)  # fmt: skip
    keep = [s != 0 for s in sd]
    parts, lay = sr.b_parts([p[k][:, :span] for p, k in zip(pos, keep, strict=True)],
                            [s[k] for s, k in zip(sd, keep, strict=True)],
                            [correct[k] for k in keep], [blocks[k] for k in keep],
                            lines=fitted.lines, which=tuple(range(len(fitted.lines))))  # fmt: skip
    if len(parts) < 2:
        return {"seed": seed, "reading": "under 2 blocks"}
    own = judge(table, parts)
    rec: dict[str, Any] = {"seed": seed, "network": own, "planted": {}}
    pooled: list[dict[str, Any]] = []
    for k in CHEN_K:
        got = []
        for _ in range(twins):
            tw = ff.twin_sessions(lay, ff.Plant(k, own["s"], own["v0"]), span, sr.BIN_S, rng)
            if len(tw) >= 2:
                got.append(judge(table, tw))
        rec["planted"][str(k)] = shares(got, k, own["s"])
        pooled += got
    rec["all"] = shares(pooled)
    rec["chain_check"] = chain_check(own["s"], own["v0"], span, rng)
    rec["twin_bar"] = {form: rec["all"][f"{form}_p95"] for form in FORMS}
    for form in FORMS:
        rec[f"network_passes_3_{form}"] = bool(own["inside_grid"] and own[form] <= bb.BAR)
        below = own[form] <= rec["twin_bar"][form]
        rec[f"network_passes_twin_bar_{form}"] = bool(own["inside_grid"] and below)
    return rec


def run(task: str, *, twins: int = TWINS) -> dict[str, Any]:
    span = (sn.MOUSE_L // 2 if task == "mouse" else min(sn.MONKEY_WAITS)) // sr.BIN
    table = gc.extended(span)
    rng = np.random.default_rng([sn.TRIAL_SEEDS[task], SEED, 1])
    rec: dict[str, Any] = {"task": task, "span_bins": span, "bar_standard_errors": bb.BAR,
                           "planted_k": list(CHEN_K), "twins_a_rate": twins,
                           "too_strict_above": TOO_STRICT, "networks": []}  # fmt: skip
    for seed in range(1, 6):
        rec["networks"].append(check_net(sr.load_net(task, seed), task, seed, table, rng,
                                         twins=twins))  # fmt: skip
    nets = [x for x in rec["networks"] if "all" in x]
    rec["too_strict_here"] = {form: any(x["all"][f"miss_{form}"] > TOO_STRICT for x in nets)
                              for form in FORMS}  # fmt: skip
    return rec


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in sn.TRIAL_SEEDS:
        out = run(sys.argv[1])
        (sn.RECORDS / f"b_bar_twins_{sys.argv[1]}.json").write_text(
            json.dumps(out, indent=1) + "\n", encoding="utf-8"
        )
        raise SystemExit(0)
    raise SystemExit(str(__doc__))
