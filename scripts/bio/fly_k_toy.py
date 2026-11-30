"""Kim 2017's behaviour under bump shifting, the K screen before any preregistration, under
Aarushi's section 6 ruling of 30 November 2026: the claim that the fly's turning after a light takes
the sign of the sine of its pre-light heading less the compass, against turning unrelated to the
compass's displacement, powered at the subset's size with the between-fly spread carried as before.

No behaviour file is opened. The design is the supplement's (fig. S2E): the bar in closed loop
throughout, a light of 2.5 s on the compass, the turning read as its mean from 1 s to 2.5 s after
the light's onset and the compass's shift as its mean position at 1 s to 1.5 s against -1.5 s to 0
s, 47 trials kept from 10 flies, so about 5 a fly, with 20 a fly beside. The twins run the engine in
closed loop with its basin, each fly's scene pull one of D-267's nine per-fly movements solved under
the basin by the visual-shifting toy, the spread carried as before, its lights' distances drawn from
D-273's bump-shifting lights and each light's strength its distance's row, read with bump shifting's
read error and mask.

K is the engine's convention, grade E, and the turning's own noise has no row from flying flies, a
behaviour read being allowed in a registered test only. The screen runs K over a grid, 0 the rival,
and borrows the turning's noise from D-266's walking flies: the spread of the heading's change over
the 1.5 s window on their heading curve, over the window. The claim passes on a dataset when the
flies' mean share of trials whose turning takes the predicted sign has its 95% interval over
resampled flies above one half.

    uv run python scripts/bio/fly_k_toy.py

Writes reports/bio/fly_k_toy/k_toy.json.
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.engine.fly import FlyTrial, Light, run_fly
from intention.bio.engine.params import Param, Parameters
from intention.bio.engine.ring import wrap

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_k_toy"
SEED = 20261203
KS = (0.0, 0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 1.0)
PRE_S, LIGHT_S, AFTER_S = 5.0, 2.5, 1.0
TURN = (1.0, 2.5)  # the turning's window after the light's onset
SHIFT_PRE, SHIFT_POST = (-1.5, 0.0), (1.0, 1.5)
FLIES, PER_FLY, PER_FLY_BESIDE = 10, 5, 20
POOL, DATASETS, BOOT = 600, 1000, 200
BINS = {"45 to 90": "45-90", "90 to 135": "90-135", "135 to 180": "135-180"}
DS = "kim2017_bump_shifting"


def cmean(a: np.ndarray, axis: int = -1) -> np.ndarray:
    ok = np.isfinite(a)
    z = np.where(ok, np.exp(1j * np.deg2rad(np.nan_to_num(a))), 0).sum(axis=axis)
    return np.where(ok.any(axis=axis), np.rad2deg(np.angle(z)), np.nan)


def turning_noise() -> dict[str, float]:
    """The spread of the walking flies' mean turning over the window, from D-266's heading curve:
    the square root of the heading change's variance at the window's lag, over the window."""
    s4 = json.loads((REPO / "reports/bio/mussellspires2024_scout/step4.json").read_text())
    h = s4["4b"]["FC2"]
    span = TURN[1] - TURN[0]
    var = float(np.interp(span, h["lags_s"], h["heading"]["median"]))
    return {"window_s": span, "heading_change_var_deg2": var, "sd_deg_per_s": np.sqrt(var) / span}


def d273_flies() -> list[np.ndarray]:
    with gzip.open(REPO / "reports/bio/kim2017_scout/step4_lights.json.gz", "rt") as fh:
        lights = json.load(fh)
    by: dict[str, list[float]] = {}
    for r in lights:
        if r["protocol"] == "bump shifting" and r.get("classed") and r["distance_bin"] in BINS:
            by.setdefault(r["fly"], []).append(float(r["apart_deg"]))
    return [np.array(v) for _f, v in sorted(by.items())]


def pool(k: float, pull: float, apart: np.ndarray, seed: int) -> dict[str, np.ndarray]:
    """The engine's trials at turning gain ``k``, scene pull ``pull`` and the light ``apart`` from
    the compass: the mean turning over the window, and the compass's read shift."""
    p0 = Parameters.load()
    extra = {"fly.comparator": k, "fly.compass.scene": {"pull": pull}}
    rows = {key: Param(key, v, "B", "toy") for key, v in extra.items()}
    p = Parameters(p0.rows | rows, p0.source)
    turning: list[np.ndarray] = []
    pre: list[np.ndarray] = []
    post: list[np.ndarray] = []
    for db, cell in BINS.items():
        lo, hi = (float(x) for x in db.split(" to "))
        a = apart[(np.abs(apart) >= lo) & (np.abs(apart) < hi + (db == "135 to 180"))]
        if not a.size:
            continue
        spec = FlyTrial(DS, PRE_S + LIGHT_S + AFTER_S, loop="closed",
                        lights=(Light("compass", 0.0, PRE_S, PRE_S + LIGHT_S, cell),))  # fmt: skip
        st = {key: -a for key in ("compass", "anchor", "goal", "valley", "heading")}
        o = run_fly(spec, a.size, seed=seed + len(turning), params=p, starts=st)
        t = o.times - PRE_S
        w = (t >= TURN[0]) & (t <= TURN[1])
        turning.append(o.turning[:, w].mean(axis=1))
        rd = o.read["compass"]
        pre.append(cmean(np.where((t >= SHIFT_PRE[0]) & (t < SHIFT_PRE[1]), rd, np.nan)))
        post.append(cmean(np.where((t >= SHIFT_POST[0]) & (t <= SHIFT_POST[1]), rd, np.nan)))
    return {"turning": np.concatenate(turning), "pre": np.concatenate(pre),
            "post": np.concatenate(post)}  # fmt: skip


def power(
    pools: dict[int, dict[str, np.ndarray]], per_fly: int, sd: float, seed: int
) -> dict[str, float]:
    """The claim's pass rate over DATASETS datasets of FLIES flies, each with per_fly trials."""
    rng = np.random.default_rng(seed)
    passes, shares = 0, []
    for _ in range(DATASETS):
        fly_share = np.full(FLIES, np.nan)
        for f in range(FLIES):
            typ = int(rng.integers(0, len(pools)))
            pl = pools[typ]
            pick = rng.integers(0, pl["turning"].size, per_fly)
            turn = pl["turning"][pick] + sd * rng.standard_normal(per_fly)
            pred = np.sin(np.deg2rad(np.asarray(wrap(pl["pre"][pick] - pl["post"][pick]))))
            ok = np.isfinite(pred) & (pred != 0)
            if ok.any():
                fly_share[f] = float(np.mean(np.sign(turn[ok]) == np.sign(pred[ok])))
        idx = rng.integers(0, FLIES, (BOOT, FLIES))
        boots = np.nanmean(fly_share[idx], axis=1)
        lo = float(np.nanpercentile(boots, 2.5))
        passes += lo > 0.5
        shares.append(float(np.nanmean(fly_share)))
    return {"passes": passes / DATASETS, "agreement_mean": float(np.mean(shares))}


def main() -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    toy = json.loads((REPO / "reports/bio/fly_visual_shifting_toy/toy.json").read_text())
    pulls = toy["lookups"]["basin"]["fly_pulls"]
    flies = d273_flies()
    noise = turning_noise()
    rng = np.random.default_rng(SEED)
    record: dict[str, Any] = {"pulls": pulls, "turning_noise": noise, "ks": KS,
                              "d273_flies": len(flies), "by_k": {}}  # fmt: skip
    for i, k in enumerate(KS):
        pools = {}
        for j, pull in enumerate(pulls):
            # each type's trials take their distances from all of D-273's flies, and a twin fly
            # then draws its own distances through the type's pool, below
            apart = rng.choice(np.concatenate(flies), POOL)
            pools[j] = pool(k, pull, apart, SEED + 1000 * i + 10 * j)
        res = {
            "main": power(pools, PER_FLY, noise["sd_deg_per_s"], SEED + 7 + i),
            "beside, 20 a fly": power(pools, PER_FLY_BESIDE, noise["sd_deg_per_s"], SEED + 70 + i),
            "no turning noise": power(pools, PER_FLY, 0.0, SEED + 700 + i),
            "engine turning, median abs deg per s": float(
                np.median(np.abs(np.concatenate([pl["turning"] for pl in pools.values()])))
            ),
        }
        record["by_k"][f"{k:g}"] = res
        print(k, json.dumps(res), f"{time.time() - t0:.0f} s", flush=True)
    main_k = record["by_k"]
    record["rival_pass"] = main_k["0"]["main"]["passes"]
    record["powered_ks"] = [k for k, v in main_k.items() if k != "0" and v["main"]["passes"] >= 0.8]
    record["registrable_at_rows_k"] = bool(
        main_k["1"]["main"]["passes"] >= 0.8 and record["rival_pass"] <= 0.05
    )
    record["design"] = {"flies": FLIES, "per_fly": PER_FLY, "per_fly_beside": PER_FLY_BESIDE,
                        "pool": POOL, "datasets": DATASETS, "boot": BOOT, "light_s": LIGHT_S,
                        "turning_window_s": TURN,
                        "shift_windows_s": [SHIFT_PRE, SHIFT_POST]}  # fmt: skip
    record["seconds"] = round(time.time() - t0, 1)
    (OUT / "k_toy.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print("done", record["seconds"], "s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
