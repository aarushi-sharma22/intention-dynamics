"""Mante 2013: the size delta on the read half, and the twins' power at that size, before (e) reads
any position against a choice (D-517 item 2, docs/bio/2027-01-01_mante2013_rules.md, last section).

    uv run python scripts/bio/mante_delta.py run ZIP

The units are those of the kept groups of 5 or more. The trials are each group's read trials at
the highest level of the relevant evidence, rank 3 on either side, in each context, correct and
error together, and no choice or outcome is used. A unit's count is the square root of its spikes
summed over the bins stamped 0.650 to 0.850 s. In each context the group's trials on each side are
dealt to two halves with seed 20270103, the same halves for all its units. A unit's separation in a
half is the mean on the plus side less the mean on the minus side, signed by the stimulus in the
signs of the group's first file, over the pooled spread within the two sides on all the context's
trials at the level. The product of the two halves' separations is an unbiased square, a unit's
value is the mean of its two contexts' products, and delta is the root of the mean over a monkey's
units.

The twins (scripts/bio/mante_twins.py) compute the same statistic on their own units. Their planted
size is set where the median of their statistic over 20 twin datasets meets the measured delta, on
a grid from 0 to 1.5, and 200 twin datasets are run there at each phi on the groups of 5 or more.
The record is `reports/bio/mante2013/delta.json`.
"""

from __future__ import annotations

import io
import json
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import scipy.io as sio
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mante_twins as mt

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "mante2013"
SEED = 20270103
WINDOW = (0.650, 0.850)
MIN_UNITS = 5
LEVEL = 3
GRID = tuple(round(0.05 * i, 2) for i in range(31))
CALIBRATION_TWINS = 20
POWER_TWINS = 200
PHIS = (0.0, 0.25, 0.5, 1.0)
POWER_BAR = 0.40
Array = npt.NDArray[np.float64]
Mask = npt.NDArray[np.bool_]


def halves(plus: Mask, rng: np.random.Generator) -> Mask:
    """True for the second half: on each side, places 1, 3, 5 and so on of a random order."""
    second = np.zeros(plus.size, dtype=bool)
    for side in (plus, ~plus):
        idx = np.flatnonzero(side)
        second[idx[rng.permutation(idx.size)[1::2]]] = True
    return second


def products(counts: Array, plus: Mask, second: Mask) -> Array:
    """Each unit's product of its two halves' separations, for counts of trials by units, nan where
    a side has fewer than 4 trials or a unit does not vary."""
    k = counts.shape[1]
    if (plus.sum() < 4) or ((~plus).sum() < 4):
        return np.full(k, np.nan)
    p, m = counts[plus], counts[~plus]
    resid = np.vstack([p - p.mean(axis=0), m - m.mean(axis=0)])
    sd = np.sqrt((resid**2).sum(axis=0) / (resid.shape[0] - 2))
    sp, sm = second[plus], second[~plus]
    d1 = p[~sp].mean(axis=0) - m[~sm].mean(axis=0)
    d2 = p[sp].mean(axis=0) - m[sm].mean(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = d1 * d2 / sd**2
    out[sd == 0] = np.nan
    return np.asarray(out, dtype=float)


def unit_values(
    counts: Array, context: Array, rel_rank: npt.NDArray[np.int64], *, key: list[int]
) -> Array:
    """Each unit's mean over the two contexts of its products at the highest level."""
    per = []
    for ci, ctx in enumerate((1.0, -1.0)):
        at = (context == ctx) & (np.abs(rel_rank) == LEVEL)
        plus = rel_rank[at] > 0
        second = halves(plus, np.random.default_rng([SEED, *key, ci]))
        per.append(products(counts[at], plus, second))
    both = np.vstack(per)
    out = np.full(both.shape[1], np.nan)
    has = np.isfinite(both).any(axis=0)
    out[has] = np.nanmean(both[:, has], axis=0)
    return out


def summary(values_by_block: dict[str, list[float]]) -> dict[str, Any]:
    """delta from the units pooled, and the t interval of the mean product over blocks."""
    allv = np.array([v for vs in values_by_block.values() for v in vs], dtype=float)
    allv = allv[np.isfinite(allv)]
    bm = np.array([np.nanmean(vs) for vs in values_by_block.values() if np.isfinite(vs).any()])
    half_w = float(stats.t.ppf(0.975, bm.size - 1) * bm.std(ddof=1) / np.sqrt(bm.size))
    lo, hi = float(bm.mean()) - half_w, float(bm.mean()) + half_w
    mean = float(allv.mean())
    return {
        "units_with_a_value": int(allv.size),
        "blocks": int(bm.size),
        "mean_product": mean,
        "delta": float(np.sqrt(max(mean, 0.0))),
        "block_mean_product": float(bm.mean()),
        "block_mean_product_interval": [lo, hi],
        "delta_interval": [float(np.sqrt(max(lo, 0.0))), float(np.sqrt(max(hi, 0.0)))],
        "share_of_units_with_a_positive_product": float(np.mean(allv > 0)),
    }


def load(z: zipfile.ZipFile, name: str) -> Any:
    return sio.loadmat(io.BytesIO(z.read(name)), squeeze_me=True, struct_as_record=False)["unit"]


def measure(zip_path: str) -> dict[str, Any]:
    """delta on the read half, by monkey."""
    z = zipfile.ZipFile(zip_path)
    where = {Path(n).name: n for n in z.namelist() if n.endswith(".mat")}
    half = json.loads((OUT / "read_half.json").read_text(encoding="utf-8"))
    per: dict[str, dict[str, list[float]]] = {"ar": {}, "fe": {}}
    sizes = {"ar": [0, 0], "fe": [0, 0]}
    n_bins = 0
    for bi, (block, b) in enumerate(sorted(half.items())):
        read = np.array(b["read"], dtype=int)
        ref = load(z, where[b["longest"][0]])
        ref_trials = np.sort(np.atleast_1d(np.asarray(ref.task_variable.stim_trial))).astype(int)
        for gi, g in enumerate(b["groups"]):
            if g["offset"] is None or len(g["files"]) < MIN_UNITS:
                continue
            first = load(z, where[g["files"][0]])
            tv = {k: np.atleast_1d(np.asarray(getattr(first.task_variable, k), dtype=float))
                  for k in ("stim_trial", "context", "stim_dir", "stim_col2dir")}  # fmt: skip
            order = np.argsort(tv["stim_trial"])
            tv = {k: v[order] for k, v in tv.items()}
            mapped = ref_trials[g["offset"] : g["offset"] + order.size]
            at = np.isin(mapped, read)
            rel = np.where(tv["context"] == 1, tv["stim_dir"], tv["stim_col2dir"])
            rel_rank = np.zeros(rel.size, dtype=np.int64)
            for ctx in (1.0, -1.0):
                sel = at & (tv["context"] == ctx)
                rel_rank[sel] = mt.ranks(rel[sel])
            top = at & (np.abs(rel_rank) == LEVEL)
            cols = []
            for name in g["files"]:
                u = load(z, where[name])
                trials = np.atleast_1d(np.asarray(u.task_variable.stim_trial)).astype(int)
                assert np.array_equal(np.sort(trials), tv["stim_trial"].astype(int)), name
                t = np.asarray(u.time, dtype=float)
                bins = (t >= WINDOW[0] - 1e-9) & (t <= WINDOW[1] + 1e-9)
                n_bins = int(bins.sum())
                resp = np.asarray(u.response)[np.argsort(trials)]
                cols.append(np.sqrt(resp[top][:, bins].sum(axis=1).astype(float)))
            counts = np.column_stack(cols)
            v = unit_values(counts, tv["context"][top], rel_rank[top], key=[bi, gi])
            per[block[:2]].setdefault(block, []).extend(v.tolist())
            sizes[block[:2]][0] += 1
            sizes[block[:2]][1] += len(g["files"])
    out = {}
    for monkey in ("ar", "fe"):
        out[monkey] = {"groups": sizes[monkey][0], "units": sizes[monkey][1], "bins": n_bins,
                       **summary(per[monkey])}  # fmt: skip
    return out


def twin_statistic(
    built: list[tuple[dict[str, Any], mt.Group]], rng: np.random.Generator, *, delta: float
) -> float:
    """The measured statistic on one twin dataset of a monkey's groups of 5 or more."""
    vals = []
    for gi, (g, grp) in enumerate(built):
        r, _ = grp.draw(rng, delta=delta, phi=0.0)
        top = np.abs(g["rel_rank"]) == LEVEL
        vals.append(unit_values(r[top], g["context"][top], g["rel_rank"][top], key=[9, gi]))
    allv = np.concatenate(vals)
    return float(np.sqrt(max(float(np.nanmean(allv)), 0.0)))


def planted_for(measured: float, curve: list[float]) -> float:
    """The planted size at which the twins' median statistic meets the measured one, by linear
    interpolation on the grid, held to the grid's ends."""
    c = np.maximum.accumulate(np.asarray(curve, dtype=float))
    if measured <= c[0]:
        return GRID[0]
    if measured >= c[-1]:
        return GRID[-1]
    return float(np.interp(measured, c, GRID))


def run(zip_path: str) -> int:
    t0 = time.time()
    rec: dict[str, Any] = {
        "window_s": list(WINDOW),
        "seed": SEED,
        "min_units": MIN_UNITS,
        "level": LEVEL,
        "power_bar": POWER_BAR,
        "measured": measure(zip_path),
    }
    print("measured", rec["measured"], f"{time.time() - t0:.0f} s", flush=True)
    by_monkey = mt.groups(zip_path)
    rec["twins"] = {}
    for mi, (monkey, gs) in enumerate(sorted(by_monkey.items())):
        p = mt.shares(gs)
        mu_of = {k: float(stats.norm.ppf(np.clip(v, 0.005, 0.995))) for k, v in p.items()}
        built = [(g, mt.Group(g, mu_of, si)) for si, g in enumerate(gs)
                 if g["units"] >= MIN_UNITS]  # fmt: skip
        curve = []
        for di, d in enumerate(GRID):
            s = [twin_statistic(built, np.random.default_rng([SEED, 1, mi, di, tw]), delta=d)
                 for tw in range(CALIBRATION_TWINS)]  # fmt: skip
            curve.append(float(np.median(s)))
        planted = planted_for(rec["measured"][monkey]["delta"], curve)
        print(monkey, "planted", planted, f"{time.time() - t0:.0f} s", flush=True)
        power = []
        for pi, phi in enumerate(PHIS):
            v = []
            for tw in range(POWER_TWINS):
                rng = np.random.default_rng([SEED, 2, mi, pi, tw])
                rows = [(g["block"], *grp.run(rng, delta=planted, phi=phi)) for g, grp in built]
                v.append(mt.verdicts(rows))
            power.append({
                "phi": phi,
                "a_pass": float(np.mean([x["a_passes"] for x in v])),
                "e_pass": float(np.mean([x["e_passes"] for x in v])),
                "e_mean_median": float(np.median([x["e_mean"] for x in v])),
                "e_line_median": float(np.median([x["e_line"] for x in v])),
                "a_mean_median": float(np.median([x["a_mean"] for x in v])),
            })  # fmt: skip
            print(monkey, phi, power[-1], f"{time.time() - t0:.0f} s", flush=True)
        rec["twins"][monkey] = {"groups": len(built),
                                "blocks": len({g["block"] for g, _ in built}),
                                "grid": list(GRID), "median_statistic": curve,
                                "planted_delta": planted, "power": power}  # fmt: skip
    rec["seconds"] = round(time.time() - t0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "delta.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(sys.argv[2]))
