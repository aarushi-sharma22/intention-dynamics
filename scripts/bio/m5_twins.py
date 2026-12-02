"""M5's twins for the fly (`prereg/bio_measure_m5.md`), before registration: simulated datasets at a
subset's published size, read as the protocol reads, and the primary lag they pick.

Four regimes, each at the recorded read of the subset's dataset:
- free diffusion, where E must be near 1 and the kurtosis near 3,
- a valley at the scene's measured pull on the offset, 0.935 per s (`fly.compass.scene`, grade B),
  where E must fall below 1,
- persistent drift, changes drawn from D-282's sizes at the goal's 4.39 a minute, borrowed and
  labelled so, each completed over a ramp of 1 to 3 s, where E must rise above 1,
- jumps, the same changes made at once, where the kurtosis must exceed 3.

The primary lag is the shortest lag of 5 frames or more at which the valley's E is at most 0.8, the
95% interval is no wider than 0.4 in at least 80% of twins, and every animal keeps 50 pairs. The
kurtosis is read at it under free diffusion, jumps and drift, and its target is an interval that
excludes 3 in at least 80% of jump twins.
Every regime records, at every lag, the share of twins whose interval lies wholly above 1 and wholly
below 1.

    uv run python scripts/bio/m5_twins.py SUBSET [DATASETS]

M1, Kim 2017 visual shifting: 10 flies, 64 jumps a fly, the 5 s of closed loop before each, volumes
of 0.126 s, D-273's dark-trial read, sqrt R 1.8 degrees and sigma 12.0 a root second, 0.60 of reads
unreadable. M3, Kim 2019 OFFSET10, each condition: 10 flies, 8 showings of 120 s a fly, read from
the 2nd s of each, from the files' trial lengths read for this under the instrument check Aarushi
allowed, volumes of 0.102 s, `fly.read.kim2019_natural_scene`'s sqrt R 6.81 degrees and 0.462
unreadable, and `fly.compass.sigma.kim2019_natural_scene`'s 8.34 a root second.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure_m5 as m5

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "m5_twins"
SEED = 20261201
#: D-282's goal-change sizes, the quantiles of `fly.goal.changes`, borrowed for the twins.
SIZES = [-170.8, -76.0, -58.8, -52.7, -48.7, -46.5, -45.0, -44.1, -43.0, -42.2, -41.4,
         41.4, 42.3, 43.6, 44.7, 46.0, 48.0, 51.8, 59.3, 73.0, 177.0]  # fmt: skip
RATE_PER_S = 4.394 / 60.0
PULL = 0.9352
M3 = {"animals": 10, "stretches": 8, "frames": int(119.0 / 0.102), "dt": 0.102,
      "sqrt_r": 6.81, "sigma": 8.34, "unreadable": 0.462, "max_lag": 80}  # fmt: skip
SUBSETS: dict[str, dict[str, Any]] = {
    "m1": {"animals": 10, "stretches": 64, "frames": 40, "dt": 0.126, "sqrt_r": 1.8,
           "sigma": 12.0, "unreadable": 0.60, "max_lag": 39},
    "m3_janelia": M3,
    "m3_unreliable": M3,
}  # fmt: skip
REGIMES = ("free", "valley", "drift", "jumps")


def changes(rng: np.random.Generator, n: int, t: np.ndarray, ramp: bool) -> np.ndarray:
    """The changes' path for n stretches at times t, events at the borrowed rate from 3 s before
    the stretch, each a size from D-282's quantiles, at once or over a ramp of 1 to 3 s."""
    lead = 3.0
    span = t[-1] + lead
    out = np.zeros((n, t.size))
    for i in range(n):
        k = rng.poisson(RATE_PER_S * span)
        t0 = rng.uniform(-lead, t[-1], k)
        q = np.interp(rng.random(k), np.linspace(0, 1, len(SIZES)), SIZES)
        for a, b in zip(t0, q, strict=True):
            if ramp:
                u = rng.uniform(1.0, 3.0)
                out[i] += b * np.clip((t - a) / u, 0.0, 1.0)
            else:
                out[i] += b * (t >= a)
    return out


def simulate(p: dict[str, Any], regime: str, rng: np.random.Generator) -> list[m5.Sums]:
    dt, frames, n = p["dt"], p["frames"], p["stretches"]
    t = np.arange(frames) * dt
    sd = p["sigma"] * np.sqrt(dt)
    animals = []
    for _ in range(p["animals"]):
        steps = rng.normal(0.0, sd, (n, frames))
        if regime == "valley":
            a = np.exp(-PULL * dt)
            scale = np.sqrt((1 - a**2) / (2 * PULL * dt))
            x = np.empty((n, frames))
            x[:, 0] = rng.normal(0.0, p["sigma"] / np.sqrt(2 * PULL), n)
            for j in range(1, frames):
                x[:, j] = x[:, j - 1] * a + steps[:, j] * scale
        else:
            x = np.cumsum(steps, axis=1) - steps[:, :1]
            if regime in ("drift", "jumps"):
                x = x + changes(rng, n, t, ramp=regime == "drift")
        read = x + rng.normal(0.0, p["sqrt_r"], x.shape)
        read[rng.random(x.shape) < p["unreadable"]] = np.nan
        animals.append(m5.stretch_sums(list(read), p["max_lag"], circular=True))
    return animals


def run(name: str, datasets: int) -> dict[str, Any]:
    p = SUBSETS[name]
    rng = np.random.default_rng([SEED, sum(map(ord, name))])
    res: dict[str, Any] = {"subset": name, "params": p, "datasets": datasets, "regimes": {}}
    sims: dict[str, list[list[m5.Sums]]] = {}
    for regime in REGIMES:
        es, ws, ps, los, his = [], [], [], [], []
        sims[regime] = []
        for _ in range(datasets):
            animals = simulate(p, regime, rng)
            e, pairs = m5.dataset_ratio(animals, p["dt"])
            ci = m5.interval(animals, p["dt"], rng, resamples=500)
            es.append(e)
            ws.append(ci[1] - ci[0])
            los.append(ci[0])
            his.append(ci[1])
            ps.append(pairs)
            sims[regime].append(animals)
        e_all, widths, pairs_all = np.array(es), np.array(ws), np.array(ps)
        lo_all, hi_all = np.array(los), np.array(his)
        res["regimes"][regime] = {
            "e_median": np.nanmedian(e_all, axis=0).round(4).tolist(),
            "e_q05_q95": np.nanpercentile(e_all, [5, 95], axis=0).round(4).tolist(),
            "share_width_ok": (widths <= 0.4).mean(axis=0).round(3).tolist(),
            "share_interval_above_1": (lo_all > 1).mean(axis=0).round(3).tolist(),
            "share_interval_below_1": (hi_all < 1).mean(axis=0).round(3).tolist(),
            "least_pairs_median": np.median(pairs_all, axis=0).tolist(),
        }
        print(f"{name} {regime} done", flush=True)
    res["lag_s"] = [round((k + 1) * p["dt"], 3) for k in range(p["max_lag"])]
    v = res["regimes"]["valley"]
    lag = None
    for k in range(4, p["max_lag"]):
        good = v["share_width_ok"][k] >= 0.8 and v["least_pairs_median"][k] >= 50
        if v["e_median"][k] <= 0.8 and good:
            lag = k
            break
    res["primary_lag_s"] = None if lag is None else res["lag_s"][lag]
    if lag is not None:
        kur: dict[str, Any] = {}
        for regime in ("free", "jumps", "drift"):
            vals, lows, highs = [], [], []
            for animals in sims[regime]:
                k_med, k_ci = m5.dataset_kurtosis(animals, rng, resamples=500)
                vals.append(k_med[lag])
                lows.append(k_ci[0][lag])
                highs.append(k_ci[1][lag])
            lo, hi = np.array(lows), np.array(highs)
            kur[regime] = {
                "median": round(float(np.nanmedian(vals)), 3),
                "q05_q95": np.nanpercentile(vals, [5, 95]).round(3).tolist(),
                "share_excluding_3": round(float(((lo > 3) | (hi < 3)).mean()), 3),
            }
        res["kurtosis_at_primary_lag"] = kur
    return res


def main(argv: list[str]) -> int:
    name = argv[1] if len(argv) > 1 else "m1"
    datasets = int(argv[2]) if len(argv) > 2 else 1000
    res = run(name, datasets)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    r = res["regimes"]
    for k in range(4, len(res["lag_s"]), max(1, len(res["lag_s"]) // 10)):
        print(
            f"lag {res['lag_s'][k]:5.2f} s: E free {r['free']['e_median'][k]:.3f}, valley "
            f"{r['valley']['e_median'][k]:.3f}, drift {r['drift']['e_median'][k]:.3f}, jumps "
            f"{r['jumps']['e_median'][k]:.3f}, width ok {r['valley']['share_width_ok'][k]:.2f}, "
            f"pairs {r['valley']['least_pairs_median'][k]:.0f}"
        )
    print("primary lag", res["primary_lag_s"], "kurtosis", res.get("kurtosis_at_primary_lag"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
