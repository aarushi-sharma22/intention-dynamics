"""Kim 2017's visual shifting, the toy before the preregistration
(`docs/bio/2026-11-30_fly_visual_shifting_toy.md`, with Aarushi's rulings of 30 November 2026).

Twins of the score set's design, no score file opened: 10 flies, each with 8 jumps at each of
plus and minus 60°, 90°, 120° and 150°, from the compass at rest with the bar, read from 1 s before
the jump to 5 s after it, on the engine's fly slot under three truths, the basin kept in the
engine, the sine form of the sensitivity row and the flat ring. Each truth's scene pull is solved
so that the engine reproduces D-266's 0.69 on its 90° jumps at D-266's read time, and each twin fly
carries one of D-267's 9 per-fly movements as its own pull, solved the same way. The read is D-273's
visual-environment read, √R 1.8° and sigma 12.0° per √s at 0.126 s a volume, with 0.60 of volumes
unreadable, 0.78 run as the worst case and √R 7.5° as a sensitivity.

Each jump's share at 0.5, 1, 2 and 4 s is 1 plus the wrapped change of the compass's offset to the
bar from its mean over the 1 s before, over the jump. Claim 1 passes when the basin's prediction is
nearer the data than the flat ring's, by the sum over the four sizes at 2 s and 4 s of the squared
difference over each cell's standard error from resampled flies, and within the 95th percentile of
its own distance on independent datasets drawn under the basin. The 0.5 s and 1 s cells are
reported beside. Whether the basin and the sine separate is reported and is no pass condition.

    uv run python scripts/bio/fly_visual_shifting_toy.py

Writes reports/bio/fly_visual_shifting_toy/toy.json.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.engine.fly import FlyTrial, Jump, run_fly
from intention.bio.engine.params import Param, Parameters
from intention.bio.engine.ring import wrap

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_visual_shifting_toy"
SEED = 20261201
FLIES, PER_SIGNED, SIZES = 10, 8, (60.0, 90.0, 120.0, 150.0)
JUMP_AT, DURATION = 1.0, 6.0
TIMES = (0.5, 1.0, 2.0, 4.0)
RULE_TIMES = (2.0, 4.0)
HALF_WINDOW = 0.25
VOLUME, SQRT_R, SIGMA = 0.126, 1.8, 11.97  # D-273's visual-environment read
UNREADABLE, WORST, SQRT_R_BESIDE = 0.60, 0.78, 7.5
POOL = 4000  # runs per fly type and signed size
DATASETS, BOOT, PREDICT = 1000, 200, 20000
PULLS = np.geomspace(0.005, 30.0, 40)
LOOKUP_RUNS = 1000
D266_TARGET = 61.78457278257406  # recomputed below from the record and checked


def truths() -> dict[str, dict[str, Any]]:
    rows = json.loads((REPO / "reports/bio/engine_fly_rows.json").read_text(encoding="utf-8"))
    forms = rows["landscape"]["forms"]
    return {
        "basin": forms["basin"]["row"],
        "sine": forms["sine"]["row"],
        "flat": {"form": "basin", "k": 0.0, "w": 180.0},
    }


def d267_flies() -> list[float]:
    epg = json.loads(
        (REPO / "reports/bio/mussellspires2024_scout/step4_epg_fourier.json").read_text()
    )
    by: dict[str, list[float]] = {}
    for j in epg["4d"]["jumps"]:
        if j["readable"]:
            by.setdefault(j["fly"], []).append((1 if j["size"] == "+90" else -1) * j["movement"])
    return [float(np.median(v)) for _f, v in sorted(by.items())]


def params(land: dict[str, Any], pull: float) -> Parameters:
    p = Parameters.load()
    extra = {
        "fly.compass.landscape": land,
        "fly.compass.scene": {"pull": float(pull)},
        "fly.read.vs_toy": {"frame_s": VOLUME, "compass": {"sqrt_r": 0.0, "unreadable": 0.0}},
        "fly.compass.sigma.vs_toy": SIGMA,
    }
    return Parameters(p.rows | {k: Param(k, v, "B", "toy") for k, v in extra.items()}, p.source)


def cmean(a: np.ndarray, axis: int = -1) -> np.ndarray:
    ok = np.isfinite(a)
    z = np.where(ok, np.exp(1j * np.deg2rad(np.nan_to_num(a))), 0).sum(axis=axis)
    return np.where(ok.any(axis=axis), np.rad2deg(np.angle(z)), np.nan)


def d266_movement(land: dict[str, Any], pull: float, seed: int) -> float:
    """The engine's median compass movement on D-266's 90° jumps of 1.99 s, both signs, read by
    D-266's windows with the EPG read and mask."""
    out = []
    for k, sign in enumerate((1.0, -1.0)):
        js = (Jump(2.0, 90.0 * sign), Jump(3.99, -90.0 * sign))
        o = run_fly(FlyTrial("mussellspires2024", 4.5, jumps=js), LOOKUP_RUNS, seed=seed + k,
                    params=params(land, pull))  # fmt: skip
        t, rd = o.times, o.read["compass"]
        b = cmean(np.where((t >= 1.0) & (t < 2.0), rd, np.nan))
        a = cmean(np.where((t >= 3.0) & (t <= 4.0), rd, np.nan))
        out.append(sign * np.asarray(wrap(a - b)))
    mv = np.concatenate(out)
    return float(np.nanmedian(mv))


def lookup(land: dict[str, Any], seed: int) -> dict[str, Any]:
    moves = np.array([d266_movement(land, g, seed) for g in PULLS])
    mono = np.maximum.accumulate(moves)  # the median rises with the pull, its noise aside

    def pull_for(target: float) -> float:
        return float(np.interp(target, mono, PULLS, left=PULLS[0], right=PULLS[-1]))

    return {"moves": moves.tolist(), "pull_for": pull_for}


def pool(
    land: dict[str, Any], pulls: list[float], seed: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The compass's offset to the bar at each volume, (fly type, signed size, run, volume)."""
    signed = [s * m for m in SIZES for s in (1.0, -1.0)]
    out: np.ndarray | None = None
    times = np.zeros(0)
    for i, pull in enumerate(pulls):
        for j, size in enumerate(signed):
            o = run_fly(FlyTrial("vs_toy", DURATION, jumps=(Jump(JUMP_AT, size),)), POOL,
                        seed=seed + 100 * i + j, params=params(land, pull))  # fmt: skip
            bar = np.where(o.times >= JUMP_AT, size, 0.0)
            off = np.asarray(wrap(o.compass - bar[None, :]), dtype=np.float32)
            if out is None:
                out = np.empty((len(pulls), len(signed), POOL, o.times.size), dtype=np.float32)
                times = o.times
            out[i, j] = off
    assert out is not None
    return out, times, np.array(signed)


def read_shares(  # noqa: PLR0917  # the pool and the read's settings, as main passes them
    off: np.ndarray,
    size: np.ndarray,
    times: np.ndarray,
    sqrt_r: float,
    unreadable: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """Each jump's share at TIMES from its offsets, read with error and mask: (jumps, times)."""
    noisy = np.asarray(wrap(off + sqrt_r * rng.standard_normal(off.shape)))
    rd = np.where(rng.random(off.shape) >= unreadable, noisy, np.nan)
    pre = cmean(np.where((times >= JUMP_AT - 1.0) & (times < JUMP_AT), rd, np.nan))
    out = np.empty((off.shape[0], len(TIMES)))
    for k, tt in enumerate(TIMES):
        win = np.abs(times - (JUMP_AT + tt)) <= HALF_WINDOW
        at = cmean(np.where(win, rd, np.nan))
        out[:, k] = 1.0 + np.asarray(wrap(at - pre)) / size
    return out


def datasets(  # noqa: PLR0917  # the pool and the read's settings, as main passes them
    offs: np.ndarray,
    times: np.ndarray,
    signed: np.ndarray,
    n: int,
    sqrt_r: float,
    unreadable: float,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    """n datasets: per dataset the cell means over flies, (n, sizes, times), and their standard
    errors over resampled flies."""
    rng = np.random.default_rng(seed)
    types = rng.integers(0, offs.shape[0], (n, FLIES))
    by_sign = np.full((n, FLIES, len(SIZES), 2, len(TIMES)), np.nan)
    for j, size in enumerate(signed):
        pick = rng.integers(0, POOL, (n, FLIES, PER_SIGNED))
        off = offs[types[:, :, None], j, pick].reshape(-1, times.size).astype(float)
        sh = read_shares(off, np.full(off.shape[0], size), times, sqrt_r, unreadable, rng)
        sh = sh.reshape(n, FLIES, PER_SIGNED, len(TIMES))
        with np.errstate(all="ignore"):
            by_sign[:, :, SIZES.index(abs(size)), int(size < 0)] = np.nanmean(sh, axis=2)
    with np.errstate(all="ignore"):
        fly_means = np.nanmean(by_sign, axis=3)  # the two signs pooled, equally weighted
        cell = np.nanmean(fly_means, axis=1)
        idx = rng.integers(0, FLIES, (BOOT, FLIES))
        boots = np.nanmean(fly_means[:, idx], axis=2)  # (n, boot, sizes, times)
        se = np.nanstd(boots, axis=1)
    return cell, se


def predict(  # noqa: PLR0917  # the pool and the read's settings, as main passes them
    offs: np.ndarray,
    times: np.ndarray,
    signed: np.ndarray,
    sqrt_r: float,
    unreadable: float,
    seed: int,
) -> np.ndarray:
    """The engine's mean share at the twins' design, (sizes, times), from PREDICT runs."""
    rng = np.random.default_rng(seed)
    per = PREDICT // len(signed)
    out = np.zeros((len(SIZES), len(TIMES)))
    for j, size in enumerate(signed):
        types = rng.integers(0, offs.shape[0], per)
        pick = rng.integers(0, POOL, per)
        sh = read_shares(offs[types, j, pick].astype(float), np.full(per, size), times, sqrt_r,
                         unreadable, rng)  # fmt: skip
        with np.errstate(all="ignore"):
            out[SIZES.index(abs(size))] += np.nanmean(sh, axis=0) / 2
    return out


def distance(cell: np.ndarray, se: np.ndarray, pred: np.ndarray) -> np.ndarray:
    cols = [TIMES.index(t) for t in RULE_TIMES]
    z = (cell[:, :, cols] - pred[None, :, cols]) / se[:, :, cols]
    return np.asarray(np.nansum(z**2, axis=(1, 2)))


def main() -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    flies = d267_flies()
    tr = truths()
    record: dict[str, Any] = {"d267_fly_movements": flies, "truths": tr, "lookups": {}}
    pools = {}
    for i, (name, land) in enumerate(tr.items()):
        lk = lookup(land, SEED + 1000 * i)
        pulls = [lk["pull_for"](m) for m in flies]
        central = lk["pull_for"](D266_TARGET)
        record["lookups"][name] = {
            "pulls_grid": PULLS.tolist(), "moves": lk["moves"], "central_pull": central,
            "central_check_deg": d266_movement(land, central, SEED + 1000 * i + 500),
            "fly_pulls": pulls,
        }  # fmt: skip
        print(f"{name}: central pull {central:.3f}, fly pulls {np.round(pulls, 3).tolist()}",
              flush=True)  # fmt: skip
        pools[name] = pool(land, pulls, SEED + 10000 * (i + 1))
        print(f"{name}: pool done at {time.time() - t0:.0f} s", flush=True)

    settings = {
        "main": (SQRT_R, UNREADABLE),
        "worst unreadable": (SQRT_R, WORST),
        "read error beside": (SQRT_R_BESIDE, UNREADABLE),
    }
    record["settings"] = {}
    for si, (sname, (sqrt_r, unread)) in enumerate(settings.items()):
        preds = {name: predict(*pools[name], sqrt_r, unread, SEED + 7 + si) for name in tr}
        calib_cell, calib_se = datasets(*pools["basin"], DATASETS, sqrt_r, unread,
                                        SEED + 50 + si)  # fmt: skip
        q95 = float(np.quantile(distance(calib_cell, calib_se, preds["basin"]), 0.95))
        res: dict[str, Any] = {
            "sqrt_r": sqrt_r, "unreadable": unread, "q95_basin": q95,
            "predictions": {k: v.tolist() for k, v in preds.items()}, "under": {},
        }  # fmt: skip
        for ti, name in enumerate(tr):
            cell, se = datasets(*pools[name], DATASETS, sqrt_r, unread, SEED + 100 + 10 * si + ti)
            dist = {m: distance(cell, se, preds[m]) for m in tr}
            passes = (dist["basin"] < dist["flat"]) & (dist["basin"] < q95)
            res["under"][name] = {
                "claim_1_passes": float(np.mean(passes)),
                "basin_nearer_than_flat": float(np.mean(dist["basin"] < dist["flat"])),
                "basin_within_q95": float(np.mean(dist["basin"] < q95)),
                "basin_nearer_than_sine": float(np.mean(dist["basin"] < dist["sine"])),
                "nearest": {m: float(np.mean(np.all([dist[m] <= dist[o] for o in tr], axis=0)))
                            for m in tr},
                "cell_mean": np.nanmean(cell, axis=0).tolist(),
                "se_median": np.nanmedian(se, axis=0).tolist(),
            }  # fmt: skip
            print(sname, name, json.dumps({k: v for k, v in res["under"][name].items()
                                          if not isinstance(v, list)}), flush=True)  # fmt: skip
        b, f = res["under"]["basin"]["claim_1_passes"], res["under"]["flat"]["claim_1_passes"]
        res["claim_1_powered"] = bool(b >= 0.80 and f <= 0.05)
        record["settings"][sname] = res
    record["sizes"], record["times"], record["rule_times"] = SIZES, TIMES, RULE_TIMES
    record["design"] = {"flies": FLIES, "jumps_per_signed_size": PER_SIGNED, "pool": POOL,
                        "datasets": DATASETS, "boot": BOOT, "predict_runs": PREDICT,
                        "volume_s": VOLUME, "sigma": SIGMA}  # fmt: skip
    record["seconds"] = round(time.time() - t0, 1)
    (OUT / "toy.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"done in {record['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
