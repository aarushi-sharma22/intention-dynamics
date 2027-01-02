"""The contraction rate, the second reading of tier 2 for quiet systems, under the ruling numbered
D-521, item 2.

    uv run python scripts/bio/sim_contraction.py twins TASK
    uv run python scripts/bio/sim_contraction.py read TASK

The state is the position along each line in (b)'s option units, the two options at plus and minus
1, and its spread is (b)'s curve: in each 50 ms bin from the stimulus's end, the variance across the
trials of one side less the block's reading noise r^2, pooled over blocks and sides with the
forward model's weights. The contraction rate c is the one rate in V(t) = V_end + A exp(-2 c t), t
from the first bin's centre, fitted by weighted least squares with (b)'s weights, one over the
square of the variance read. V_end and A are free at each c, and c runs on 2,001 steps even in log
from 0.02 to 100 per second. A deviation from a side's mean then shrinks as exp(-c t), which is the
rate the two-well form's k gives near a well, where its drift is k times the distance back. The
free V_end takes up any constant left by r^2. c is given per step, c times the declared step of
25 ms, and per second. A c at either end of its steps is unreadable.

twins: each network's fitting set over the span every fitting trial's wait covers gives its own c,
V_end and first bin, and its noise sigma^2 = 2 c V_end, 0 where V_end is not above 0. Twins plant a
deviation from each side's mean that follows dx = -c x dt + sigma dW at each of Chen 2021's 1.47,
3.38 and 6.10 per second with the network's sigma, starting at the variance of its first bin, in
exact steps of 25 ms, a position being the mean of its bin's two steps. Reading noise at the
fitting set's mean r^2, where that is above 0, is added, and the trials per block and side are the
contraction set's at L. 200 twins a rate. A twin recovers when its c is not at an end and lies
within a factor of 1.5 of the planted rate. A network's twins pass when 80% or more recover at
each of the three rates.

read: once, on each network whose twins pass, on the contraction rate's own set, key 21, 4,096
trials at the training length L, drawn after training and never read before. Both lines together
is the reading, and each monkey line apart is description. As for the animals' k, a network's c is
readable only where 200 twins planted at its own c, sigma and first bin, with that set's r^2 and
counts, recover it in 80% or more. The record over networks is section 14's, the mean over the
readable networks with its 95% t interval, with 3 readable networks or more. The records are
`reports/bio/sim/contraction_twins_TASK.json` and `reports/bio/sim/contraction_TASK.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_networks as sn
import sim_readings as sr
import sim_twins as st

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.floating[Any]]
KEY = 21
C_GRID = np.geomspace(0.02, 100.0, 2001)
CHEN_K = (1.47, 3.38, 6.10)
TWINS = 200
SEED = 521  # with the task's trial seed, a stream no set or run uses
RECOVER = 0.8
FACTOR = 1.5
RESAMPLES = 1000


def fit_rate(parts: list[ff.Session], resamples: int = RESAMPLES) -> dict[str, Any]:
    """c per second and per step, V_end and A, and the misfit in the curve's own standard errors
    over the bins after the first, with (b)'s resampling over blocks on seed 6, and c's 95%
    interval over those resamples (spec section 19 item 7)."""
    curve, total, weight = ff.pool(parts)
    raw = sum((p.raw for p in parts), np.zeros(curve.size)) / weight.sum()
    w = 1.0 / raw**2
    t = np.arange(curve.size) * sr.BIN_S
    e = np.exp(-2.0 * C_GRID[:, None] * t[None, :])
    sw, se, see = w.sum(), e @ w, (e**2) @ w
    sy, sey = w @ curve, e @ (w * curve)
    det = sw * see - se**2
    v_end = (see * sy - se * sey) / det
    amp = (sw * sey - se * sy) / det
    sse = (w * (v_end[:, None] + amp[:, None] * e - curve) ** 2).sum(axis=1)
    i = int(np.nanargmin(sse))
    model = v_end[i] + amp[i] * e[i]
    rng = np.random.default_rng(sr.B_SEED)
    n = weight.size
    draws = rng.multinomial(n, np.full(n, 1.0 / n), size=resamples).astype(float)
    boot = (draws @ total) / (draws @ weight)[:, None]
    dev = ((model - curve) / np.maximum(boot.std(axis=0), 1e-9))[1:]
    c = float(C_GRID[i])
    # each resample's c with the same weights: the residual sum of squares of the linear fit at
    # each c is sum w y^2 less V_end sum w y less A sum w e y
    by, bey = boot @ w, (e * w) @ boot.T
    bv = (see[:, None] * by[None, :] - se[:, None] * bey) / det[:, None]
    ba = (sw * bey - se[:, None] * by[None, :]) / det[:, None]
    rss = (boot**2) @ w - bv * by[None, :] - ba * bey
    c_boot = C_GRID[np.nanargmin(rss, axis=0)]
    c_ci = [float(x) for x in np.percentile(c_boot, [2.5, 97.5])]
    return {"c_per_s": c, "c_per_step": c * sn.STEP_S, "c_ci_per_s": c_ci, "v_end": float(v_end[i]),
            "amp": float(amp[i]), "first_bin": float(curve[0]),
            "sigma2": max(0.0, 2.0 * c * float(v_end[i])),
            "at_end": bool(i in (0, C_GRID.size - 1)),
            "misfit_rms": float(np.sqrt((dev**2).mean())),
            "curve": curve.tolist(), "model": model.tolist()}  # fmt: skip


def counts(task: str, seed: int, n: int, which: tuple[int, ...]) -> list[tuple[str, int, int]]:
    """The contraction set's trials per block and side for each line in ``which``."""
    ss = sr.sides(task, st.design(task, seed, KEY, n, wait=sr.L[task]))
    blocks = sr.block_of(n)
    return [(f"block{k}", int(((ss[p] > 0) & (blocks == k)).sum()),
             int(((ss[p] < 0) & (blocks == k)).sum()))
            for p in which for k in range(sr.BLOCKS)]  # fmt: skip


def twin_parts(lay: list[tuple[str, int, int]], *, c: float, sigma2: float, v0: float, r2: float,
               bins: int, rng: np.random.Generator) -> list[ff.Session]:  # fmt: skip
    """One twin set: an exact linear return at rate c in steps of 25 ms, read in 50 ms bins."""
    total = sum(r + lf for _, r, lf in lay)
    a = np.exp(-c * sn.STEP_S)
    q = sigma2 * (1.0 - a**2) / (2.0 * c)
    x = np.sqrt(max(v0, 0.0)) * rng.standard_normal(total)
    steps = np.empty((total, bins * sr.BIN))
    for j in range(steps.shape[1]):
        steps[:, j] = x
        x = a * x + np.sqrt(q) * rng.standard_normal(total)
    z = steps.reshape(total, bins, sr.BIN).mean(axis=2)
    z += np.sqrt(max(r2, 0.0)) * rng.standard_normal(z.shape)
    out, at = [], 0
    for name, right, left in lay:
        m = right + left
        side = np.concatenate([np.ones(right), -np.ones(left)]).astype(np.int8)
        y = side[:, None] + z[at : at + m]
        at += m
        part = ff.session_part(name, y, side, np.ones(m, dtype=bool), np.zeros(m, dtype=bool))
        if part is not None:
            out.append(part)
    return out


def recovery(lay: list[tuple[str, int, int]], *, c: float, sigma2: float, v0: float, r2: float,
             bins: int, rng: np.random.Generator, twins: int) -> dict[str, Any]:  # fmt: skip
    got = []
    for _ in range(twins):
        f = fit_rate(twin_parts(lay, c=c, sigma2=sigma2, v0=v0, r2=r2, bins=bins, rng=rng),
                     resamples=2)  # fmt: skip
        got.append(not f["at_end"] and 1 / FACTOR <= f["c_per_s"] / c <= FACTOR)
    return {"recovered": float(np.mean(got)), "twins": twins}


def positions_parts(net: sn.LeakyRNN, fitted: sr.Fitted, seed: int, *, key: int, n: int, bins: int,
                    wait: int | None, which: tuple[int, ...]) -> list[ff.Session]:  # fmt: skip
    pos, sd, correct, blocks = sr.wait_positions(net, fitted.task, seed, key, n,
                                                 lines=fitted.lines, wait=wait)  # fmt: skip
    keep = [s != 0 for s in sd]
    parts, _ = sr.b_parts([p[k][:, :bins] for p, k in zip(pos, keep, strict=True)],
                          [s[k] for s, k in zip(sd, keep, strict=True)],
                          [correct[k] for k in keep], [blocks[k] for k in keep],
                          lines=fitted.lines, which=which)  # fmt: skip
    return parts


def twins_net(net: sn.LeakyRNN, task: str, seed: int, *, n: int, twins: int,
              rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    span = (sn.MOUSE_L // 2 if task == "mouse" else min(sn.MONKEY_WAITS)) // sr.BIN
    bins = sr.L[task] // sr.BIN
    fitted = sr.fit_lines(net, task, seed, n)
    both = tuple(range(len(fitted.lines)))
    parts = positions_parts(net, fitted, seed, key=sr.KEYS["fit"], n=n, bins=span, wait=None,
                            which=both)  # fmt: skip
    if len(parts) < 2:
        return {"seed": seed, "reading": "under 2 blocks", "pass": False}
    own = fit_rate(parts)
    r2 = float(np.mean([p.r2 for p in parts]))
    lay = counts(task, seed, n, both)
    rec: dict[str, Any] = {"seed": seed, "span_bins": span, "bins": bins, "fitting_set": own,
                           "r2": r2, "planted": {}}  # fmt: skip
    for c in CHEN_K:
        rec["planted"][str(c)] = recovery(lay, c=c, sigma2=own["sigma2"], v0=own["first_bin"],
                                          r2=r2, bins=bins, rng=rng, twins=twins)  # fmt: skip
    rec["pass"] = all(v["recovered"] >= RECOVER for v in rec["planted"].values())
    return rec


def read_net(net: sn.LeakyRNN, task: str, seed: int, *, n: int, twins: int,
             rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    bins = sr.L[task] // sr.BIN
    fitted = sr.fit_lines(net, task, seed, n)
    both = tuple(range(len(fitted.lines)))
    fits = {"together": both}
    if len(fitted.lines) > 1:
        fits |= {f"{int(a)}/{int(b)}": (p,) for p, (a, b) in enumerate(sr.PAIRS[task])}
    rec: dict[str, Any] = {"seed": seed, "bins": bins}
    for name, which in fits.items():
        parts = positions_parts(net, fitted, seed, key=KEY, n=n, bins=bins, wait=sr.L[task],
                                which=which)  # fmt: skip
        if len(parts) < 2:
            rec[name] = {"reading": "unreadable, under 2 blocks"}
            continue
        f = fit_rate(parts)
        if name == "together":
            back = recovery(counts(task, seed, n, which), c=f["c_per_s"], sigma2=f["sigma2"],
                            v0=f["first_bin"], r2=float(np.mean([p.r2 for p in parts])),
                            bins=bins, rng=rng, twins=twins)  # fmt: skip
            f |= {"own_recovery": back["recovered"],
                  "readable": bool(not f["at_end"] and back["recovered"] >= RECOVER)}  # fmt: skip
        rec[name] = f
    return rec


def over_networks(nets: list[dict[str, Any]]) -> dict[str, Any]:
    ok = [x["together"]["c_per_s"] for x in nets if x.get("together", {}).get("readable")]
    if len(ok) < 3:
        return {"readable_networks": len(ok), "record": "unreadable, under 3 readable networks"}
    mean, lo, hi = sr.t_interval(np.array(ok))
    return {"readable_networks": len(ok), "c_per_s": [mean, lo, hi],
            "c_per_step": [v * sn.STEP_S for v in (mean, lo, hi)]}  # fmt: skip


def run(task: str, what: str, *, n: int = sr.N_SET, twins: int = TWINS) -> dict[str, Any]:
    rng = np.random.default_rng([sn.TRIAL_SEEDS[task], SEED, 2, 0 if what == "twins" else 1])
    rec: dict[str, Any] = {"task": task, "step_s": sn.STEP_S, "twins_a_rate": twins,
                           "recovery_bar": RECOVER, "factor": FACTOR, "networks": []}  # fmt: skip
    if what == "twins":
        for seed in range(1, 6):
            rec["networks"].append(twins_net(sr.load_net(task, seed), task, seed, n=n,
                                             twins=twins, rng=rng))  # fmt: skip
        return rec
    gate = json.loads((sn.RECORDS / f"contraction_twins_{task}.json").read_text(encoding="utf-8"))
    passed = {x["seed"] for x in gate["networks"] if x["pass"]}
    rec["key"] = KEY
    for seed in range(1, 6):
        if seed not in passed:
            rec["networks"].append({"seed": seed, "reading": "not run, its twins did not pass"})
            continue
        rec["networks"].append(read_net(sr.load_net(task, seed), task, seed, n=n, twins=twins,
                                        rng=rng))  # fmt: skip
    rec["record"] = over_networks(rec["networks"])
    return rec


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("twins", "read") and sys.argv[2] in sn.TRIAL_SEEDS:
        out = run(sys.argv[2], sys.argv[1])
        name = "contraction_twins" if sys.argv[1] == "twins" else "contraction"
        (sn.RECORDS / f"{name}_{sys.argv[2]}.json").write_text(
            json.dumps(out, indent=1) + "\n", encoding="utf-8"
        )
        raise SystemExit(0)
    raise SystemExit(str(__doc__))
