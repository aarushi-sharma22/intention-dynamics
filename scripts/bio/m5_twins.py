"""M5's twins (`prereg/bio_measure_m5.md`), before registration: simulated datasets at a subset's
published size, read the way the protocol reads, in three regimes, and the primary lag they pick.

The regimes: free diffusion, where the estimator must give E near 1, a valley at the measured
restoring rate, where it must give E below 1, and diffusion with changes at the measured rate, where
it must give E above 1. The primary lag is the shortest lag of 5 frames or more at which the valley
twin's E is at most 0.8, the 95% interval is no wider than 0.4 in at least 80% of twins, and every
animal has at least 50 pairs.

    uv run python scripts/bio/m5_twins.py m1 [DATASETS]

M1 is Kim 2017's visual shifting: 10 flies, 64 jumps a fly, each read on the 5 s of closed loop
before its jump, a volume of 0.126 s, the read error and sigma of D-273's dark trials, sqrt R 1.8
degrees and sigma 12.0 degrees a root second, 0.60 of reads unreadable, the scene's pull of 0.935
per s as the valley (`fly.compass.scene`, grade B), and goal changes at 4.39 a minute with their
measured sizes (`fly.goal.changes`), borrowed from the goal and labelled so.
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

SUBSETS: dict[str, dict[str, Any]] = {
    "m1": {
        "animals": 10, "stretches": 64, "frames": 40, "dt": 0.126, "sqrt_r": 1.8, "sigma": 12.0,
        "unreadable": 0.60, "pull": 0.9352, "circular": True,
        "changes_per_min": 4.394,
        "sizes": [-170.8, -76.0, -58.8, -52.7, -48.7, -46.5, -45.0, -44.1, -43.0, -42.2, -41.4,
                  41.4, 42.3, 43.6, 44.7, 46.0, 48.0, 51.8, 59.3, 73.0, 177.0],
    },
}  # fmt: skip


def simulate(
    p: dict[str, Any],
    regime: str,
    rng: np.random.Generator,
    sqrt_r: float | None = None,
    unreadable: float | None = None,
) -> list[m5.Sums]:
    dt, frames = p["dt"], p["frames"]
    r = p["sqrt_r"] if sqrt_r is None else sqrt_r
    miss = p["unreadable"] if unreadable is None else unreadable
    sd = p["sigma"] * np.sqrt(dt)
    animals = []
    for _ in range(p["animals"]):
        x = np.zeros((p["stretches"], frames))
        x[:, 0] = rng.normal(0.0, p["sigma"] / np.sqrt(2 * p["pull"]), p["stretches"]) \
            if regime == "valley" else 0.0  # fmt: skip
        for t in range(1, frames):
            step = rng.normal(0.0, sd, p["stretches"])
            if regime == "valley":
                x[:, t] = x[:, t - 1] * np.exp(-p["pull"] * dt) + step * np.sqrt(
                    (1 - np.exp(-2 * p["pull"] * dt)) / (2 * p["pull"] * dt)
                )
            else:
                x[:, t] = x[:, t - 1] + step
            if regime == "changes":
                hit = rng.random(p["stretches"]) < p["changes_per_min"] / 60.0 * dt
                q = np.interp(rng.random(hit.sum()), np.linspace(0, 1, len(p["sizes"])), p["sizes"])
                x[hit, t] += q
        read = x + rng.normal(0.0, r, x.shape)
        read[rng.random(x.shape) < miss] = np.nan
        animals.append(m5.stretch_sums(list(read), frames - 1, p["circular"]))
    return animals


def run(name: str, datasets: int) -> dict[str, Any]:
    p = SUBSETS[name]
    rng = np.random.default_rng([SEED, sum(map(ord, name))])
    out: dict[str, Any] = {"subset": name, "params": p, "datasets": datasets, "regimes": {}}
    for regime in ("free", "valley", "changes"):
        es, ws, ps = [], [], []
        for _ in range(datasets):
            animals = simulate(p, regime, rng)
            e, pairs = m5.dataset_ratio(animals, p["dt"])
            ci = m5.interval(animals, p["dt"], rng, resamples=500)
            es.append(e)
            ws.append(ci[1] - ci[0])
            ps.append(pairs)
        e_all, widths, pairs_all = np.array(es), np.array(ws), np.array(ps)
        out["regimes"][regime] = {
            "lag_s": [round((k + 1) * p["dt"], 3) for k in range(e_all.shape[1])],
            "e_median": np.nanmedian(e_all, axis=0).round(4).tolist(),
            "e_q05_q95": np.nanpercentile(e_all, [5, 95], axis=0).round(4).tolist(),
            "share_width_ok": (widths <= 0.4).mean(axis=0).round(3).tolist(),
            "least_pairs_median": np.median(pairs_all, axis=0).tolist(),
        }
        print(f"{name} {regime} done", flush=True)
    v = out["regimes"]["valley"]
    chosen = None
    for k in range(4, len(v["lag_s"])):
        if (
            v["e_median"][k] <= 0.8
            and v["share_width_ok"][k] >= 0.8
            and v["least_pairs_median"][k] >= 50
        ):
            chosen = k
            break
    out["primary_lag_s"] = None if chosen is None else v["lag_s"][chosen]
    return out


def main(argv: list[str]) -> int:
    name = argv[1] if len(argv) > 1 else "m1"
    datasets = int(argv[2]) if len(argv) > 2 else 200
    res = run(name, datasets)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    v = res["regimes"]
    for k in range(4, len(v["valley"]["lag_s"]), 4):
        e = {g: v[g]["e_median"][k] for g in ("free", "valley", "changes")}
        ok = {g: v[g]["share_width_ok"][k] for g in ("free", "valley")}
        print(
            f"lag {v['valley']['lag_s'][k]:5.2f} s: E free {e['free']:.3f}, valley "
            f"{e['valley']:.3f}, changes {e['changes']:.3f}, width ok free {ok['free']:.2f}, "
            f"valley {ok['valley']:.2f}, pairs {v['valley']['least_pairs_median'][k]:.0f}"
        )
    print("primary lag", res["primary_lag_s"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
