"""Why three of D-442's fits sit at the edge of the search, checked on the same read-half curves.

    uv run python scripts/bio/forward_fit_check.py DATA_RAW

Run after the fits were seen, so nothing here changes a fitted value, a line or the rule. For the
compass cells, the goal cells and Kim 2017 it gives two things.

1. How the angle's spread changes from the first fifth of the wait to the last fifth, with a 95%
   interval over flies, on all trials and again on only the trials that last the whole wait.
2. The fit on a wider search, k times the span up to 400 and s per wait from 0.01 to 5, on both
   curves together and on each alone, with the misfit of each.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forward_bars as mouse
import forward_bars_fly as fly

from intention.bio import forward_ring as fr

NAMES = ("mussells_epg", "mussells_fc2", "kim2017")
ROOT_K = np.linspace(0.0, 20.0, 41)
LOG_S = np.linspace(np.log(0.01), np.log(5.0), 38)
DRAWS = 1000


def parts_of(recs: list[dict[str, Any]], whole: bool) -> list[fr.Part]:
    out = []
    for g in recs:
        here = np.isfinite(g["angle"]).any(axis=1)
        if whole:
            here &= np.isfinite(g["angle"][:, -3:]).any(axis=1)
        if here.sum() >= fr.MIN_TRIALS:
            got = fr.part(str(g["animal"]), g["angle"][here], g["radius"][here])
            if got is not None:
                out.append(got)
    return out


def change(parts: list[fr.Part]) -> dict[str, Any]:
    """The angle's and the amplitude's spread in the first and the last fifth, over flies."""
    flies = sorted({p.animal for p in parts})
    total = np.array([sum(p.total for p in parts if p.animal == a) for a in flies])
    weight = np.array([sum(p.weight for p in parts if p.animal == a) for a in flies])
    n, fifth = len(flies), total.shape[2] // 5
    draws = np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), size=DRAWS).astype(float)
    every = np.vstack([np.ones(n), draws])
    below = np.einsum("ra,acf->rcf", every, weight)
    curve = np.einsum("ra,acf->rcf", every, total) / np.where(below > 0, below, np.nan)
    ends = np.nanmean(curve[:, :, :fifth], axis=2), np.nanmean(curve[:, :, -fifth:], axis=2)
    diff = ends[1] - ends[0]
    band = np.nanpercentile(curve[1:, 0], [2.5, 97.5], axis=0)
    out: dict[str, Any] = {"flies": n, "recordings": len(parts),
                           "angle_curve": curve[0, 0].tolist(),
                           "angle_curve_ci": band.T.tolist()}  # fmt: skip
    for c, what in enumerate(("angle", "amplitude")):
        out[what] = {"first": float(ends[0][0, c]), "last": float(ends[1][0, c]),
                     "change": float(diff[0, c]),
                     "change_ci": np.nanpercentile(diff[1:, c], [2.5, 97.5]).tolist()}  # fmt: skip
    return out


def node(job: tuple[float, float, tuple[float, float], float, int]) -> np.ndarray[Any, Any]:
    k, s, v0, dt, frames = job
    rng = np.random.default_rng(0)
    got = fr.spread(*fr.paths(k, s, v0, dt=dt, frames=frames, n=1500, rng=rng))
    got[0] -= got[0, 0]
    return got


def wide(parts: list[fr.Part], dt: float) -> dict[str, Any]:
    weight = sum((p.weight for p in parts), np.zeros_like(parts[0].weight))
    curve = sum((p.total for p in parts), np.zeros_like(weight)) / weight
    raw = sum((p.raw for p in parts), np.zeros_like(weight)) / weight
    v0, frames = (float(curve[0, 0]), float(curve[1, 0])), curve.shape[1]
    span = frames * dt
    jobs = [(float(rk**2 / span), float(np.exp(ls) / np.sqrt(span)), v0, dt, frames)
            for rk in ROOT_K for ls in LOG_S]  # fmt: skip
    with Pool(mouse.WORKERS) as pool:
        grid = np.array(pool.map(node, jobs, chunksize=8))
    seen = curve.copy()
    seen[0] -= seen[0, 0]
    reach = weight / weight.max(axis=1)[:, None]
    err = (reach / raw**2 * (grid - seen) ** 2).sum(axis=2)
    out: dict[str, Any] = {"v0": v0}
    for what, e in (("both", err.sum(axis=1)), ("angle", err[:, 0]), ("amplitude", err[:, 1])):
        b = int(e.argmin())
        i, j = divmod(b, LOG_S.size)
        out[what] = {"k": jobs[b][0], "s": jobs[b][1], "k_span": float(ROOT_K[i] ** 2),
                     "s_per_wait": float(np.exp(LOG_S[j])), "misfit": float(e[b]),
                     "at_edge": bool(i in (0, ROOT_K.size - 1) or j in (0, LOG_S.size - 1)),
                     "angle_growth_model": float(grid[b, 0, -1]),
                     "angle_growth_data": float(seen[0, -1])}  # fmt: skip
        by_k = e.reshape(ROOT_K.size, LOG_S.size)
        near = by_k.min(axis=1) <= 1.1 * e.min()
        out[what]["k_span_within_10_percent"] = [
            float(ROOT_K[near][0] ** 2), float(ROOT_K[near][-1] ** 2)
        ]  # fmt: skip
    return out


def main(raw: Path) -> None:
    out, t0 = {}, time.time()
    for name in NAMES:
        recs = fly.recordings(name, raw)
        every, whole = parts_of(recs, False), parts_of(recs, True)
        counts = [int(np.isfinite(g["angle"]).any(axis=1).sum()) for g in recs]
        full = [int(np.isfinite(g["angle"][:, -3:]).any(axis=1).sum()) for g in recs]
        dt = fly.read_layout()[name]["dt"]
        reach = np.sum([np.isfinite(g["angle"]).sum(axis=0) for g in recs], axis=0).tolist()
        out[name] = {"dt": dt, "trials_by_frame": reach, "trials": sum(counts),
                     "trials_whole_wait": sum(full), "all": change(every),
                     "whole_wait": change(whole), "wide": wide(every, dt)}  # fmt: skip
        print(name, json.dumps(out[name], indent=1), round(time.time() - t0), "s", flush=True)
    text = json.dumps(out, indent=1) + "\n"
    (mouse.OUT / "fit_check.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
