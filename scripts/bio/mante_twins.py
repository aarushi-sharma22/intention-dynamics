"""Mante 2013: twin power for the rules' (a) and (e) at the read half's sizes, before any bar is
fixed (D-515 item 2, D-516 item a).

    uv run python scripts/bio/mante_twins.py power ZIP

No response of any trial is read. The twins take from the read half only each kept group's number
of units and its read trials' context, motion coherence, colour coherence and the side of the green
target, and from the read half's behaviour the share of choices to the preferred target at each
level of the relevant evidence (the card's table). Everything else is planted.

A twin trial has a decision variable z = mu + e, with mu set so that the twins' choices match the
read half's shares, and chooses the preferred target when z > 0. Its state along the line is
x = mu + phi e + sqrt(1 - phi^2) n, so phi is the state's correlation with the decision's own noise
within a cell. Each unit's square-root count in the window is g x + b motion + c colour + noise of
unit variance, with g, b and c drawn for each unit, g's spread set so that a unit's responses on the
two sides of the highest relevant level sit delta noise units apart, as a root mean square over
units. Then the rules'
readings run as written: the line on correct trials at the two highest relevant levels, (a)'s share
told right by five folds, and (e)'s slope of the choice on the position at the lowest relevant
level, both centred within cells, against 400 deals of the choices within cells.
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

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "mante2013"
SEED = 20270102
TWINS = 200
DEALS = 400
LEVEL = 95
FOLDS = 5
SHRINK = 0.5
FLOOR = 0.10
MIN_UNITS = (2, 3, 5)
DELTAS = (0.1, 0.2, 0.4)
PHIS = (0.0, 0.25, 0.5, 1.0)
FIELDS = ("stim_trial", "context", "stim_dir", "stim_col", "stim_col2dir", "targ_dir")
Array = npt.NDArray[np.float64]


def ranks(values: Array) -> npt.NDArray[np.int64]:
    """Signed levels ranked within a session, 0 for a coherence of 0."""
    out = np.zeros(values.size, dtype=np.int64)
    for sign in (-1, 1):
        levels = sorted({abs(v) for v in values if np.sign(v) == sign})
        for i, lv in enumerate(levels, 1):
            out[(np.sign(values) == sign) & (np.abs(values) == lv)] = sign * i
    return out


def groups(zip_path: str) -> dict[str, list[dict[str, Any]]]:
    """Each kept group's units and read trials' design, by monkey."""
    z = zipfile.ZipFile(zip_path)
    where = {Path(n).name: n for n in z.namelist() if n.endswith(".mat")}
    half = json.loads((OUT / "read_half.json").read_text(encoding="utf-8"))
    out: dict[str, list[dict[str, Any]]] = {"ar": [], "fe": []}
    for block, rec in sorted(half.items()):
        read = np.array(rec["read"], dtype=int)
        first = sio.loadmat(io.BytesIO(z.read(where[rec["longest"][0]])), squeeze_me=True,
                            struct_as_record=False)["unit"]  # fmt: skip
        ref = {k: np.atleast_1d(np.asarray(getattr(first.task_variable, k), dtype=float))
               for k in ("stim_trial",)}  # fmt: skip
        ref_trials = np.sort(ref["stim_trial"]).astype(int)
        for g in rec["groups"]:
            if g["offset"] is None:
                continue
            u = sio.loadmat(io.BytesIO(z.read(where[g["files"][0]])), squeeze_me=True,
                            struct_as_record=False)["unit"]  # fmt: skip
            tv = {k: np.atleast_1d(np.asarray(getattr(u.task_variable, k), dtype=float))
                  for k in FIELDS}  # fmt: skip
            order = np.argsort(tv["stim_trial"])
            tv = {k: v[order] for k, v in tv.items()}
            mapped = ref_trials[g["offset"] : g["offset"] + order.size]
            at = np.isin(mapped, read)
            d = {k: v[at] for k, v in tv.items()}
            rel = np.where(d["context"] == 1, d["stim_dir"], d["stim_col2dir"])
            rel_rank = np.zeros(rel.size, dtype=np.int64)
            for ctx in (1.0, -1.0):
                sel = d["context"] == ctx
                rel_rank[sel] = ranks(rel[sel])
            green_pref = np.sign(d["stim_col"] * d["stim_col2dir"])
            cells = np.unique(
                np.column_stack([d["context"], d["stim_dir"], d["stim_col"], green_pref]),
                axis=0, return_inverse=True)[1].ravel()  # fmt: skip
            out[block[:2]].append({"block": block, "units": len(g["files"]),
                                   "context": d["context"], "rel_rank": rel_rank,
                                   "motion": d["stim_dir"], "colour": d["stim_col"],
                                   "cells": cells,
                                   "chose_pref": (d["targ_dir"] == 1).astype(float)})  # fmt: skip
    return out


def shares(gs: list[dict[str, Any]]) -> dict[tuple[float, int], float]:
    """The read half's share of choices to the preferred target at each context and relevant
    level, pooled over one monkey's groups that are their block's longest."""
    seen: set[str] = set()
    num: dict[tuple[float, int], float] = {}
    den: dict[tuple[float, int], float] = {}
    for g in gs:
        if g["block"] in seen:
            continue
        seen.add(g["block"])
        for ctx, r, c in zip(g["context"], g["rel_rank"], g["chose_pref"], strict=True):
            key = (float(ctx), int(r))
            num[key] = num.get(key, 0.0) + c
            den[key] = den.get(key, 0.0) + 1.0
    return {k: num[k] / den[k] for k in num}


def lda(r: Array, y: npt.NDArray[np.bool_]) -> Array:
    """The shrunk discriminant direction between y and not y."""
    m1, m0 = r[y].mean(axis=0), r[~y].mean(axis=0)
    resid = np.vstack([r[y] - m1, r[~y] - m0])
    s = resid.T @ resid / max(resid.shape[0] - 2, 1)
    k = r.shape[1]
    s = (1 - SHRINK) * s + SHRINK * (np.trace(s) / k) * np.eye(k)
    return np.asarray(np.linalg.solve(s, m1 - m0))


def told_right(r: Array, y: npt.NDArray[np.bool_], folds: npt.NDArray[np.int64]) -> float:
    """Share of trials on their own side of the midpoint of the other folds' two means."""
    right = 0
    for f in range(FOLDS):
        test = folds == f
        train = ~test
        w = lda(r[train], y[train])
        p_train, p_test = r[train] @ w, r[test] @ w
        mid = 0.5 * (p_train[y[train]].mean() + p_train[~y[train]].mean())
        right += int(np.sum((p_test > mid) == y[test]))
    return right / y.size


def centre(v: Array, cells: npt.NDArray[np.int64]) -> Array:
    sums = np.bincount(cells, weights=v)
    counts = np.bincount(cells)
    return np.asarray(v - (sums / np.maximum(counts, 1))[cells])


class Group:
    """One group's fixed design: its fit and test trials, folds and deals."""

    def __init__(self, g: dict[str, Any], mu_of: dict[tuple[float, int], float], si: int) -> None:
        rng = np.random.default_rng([SEED, 1, si])
        self.units = g["units"]
        self.block = g["block"]
        self.mu = np.array([mu_of[(float(c), int(r))] for c, r in
                            zip(g["context"], g["rel_rank"], strict=True)])  # fmt: skip
        self.sign = np.sign(g["rel_rank"]).astype(float)
        top, bottom = g["rel_rank"] == 3, g["rel_rank"] == -3
        # the two sides of the highest level sit this far apart along the state, whatever phi is
        self.sep = float(self.mu[top].mean() - self.mu[bottom].mean()) if top.any() else 1.0
        self.motion, self.colour = g["motion"], g["colour"]
        self.fit_pool = np.abs(g["rel_rank"]) >= 2
        test = np.abs(g["rel_rank"]) == 1
        counts = np.bincount(g["cells"], minlength=g["cells"].max() + 1)
        test &= counts[g["cells"]] >= 2
        self.test = np.flatnonzero(test)
        _, self.test_cells = np.unique(g["cells"][self.test], return_inverse=True)
        self.test_cells = self.test_cells.ravel()
        keys = self.test_cells[None, :] * 2.0 + rng.random((DEALS, self.test.size))
        order = np.argsort(keys, axis=1)
        base = np.argsort(self.test_cells, kind="stable")
        self.deal_idx = np.empty_like(order)
        self.deal_idx[:, base] = order
        self.fold_rng = rng.integers(0, FOLDS, size=self.mu.size)

    def draw(
        self, rng: np.random.Generator, *, delta: float, phi: float
    ) -> tuple[Array, npt.NDArray[np.bool_]]:
        """One twin's counts, trials by units, and its choices of the preferred target."""
        n, k = self.mu.size, self.units
        e = rng.standard_normal(n)
        x = self.mu + phi * e + np.sqrt(1 - phi**2) * rng.standard_normal(n)
        chose = (self.mu + e) > 0
        g = rng.standard_normal(k) * delta / self.sep
        b = rng.standard_normal(k) * delta
        c = rng.standard_normal(k) * delta
        r = np.outer(x, g) + np.outer(self.motion, b) + np.outer(self.colour, c)
        r += rng.standard_normal((n, k))
        return r, chose

    def run(self, rng: np.random.Generator, *, delta: float, phi: float) -> tuple[float, Array]:
        r, chose = self.draw(rng, delta=delta, phi=phi)
        fit = self.fit_pool & (chose == (self.sign > 0))
        y = chose[fit]
        if y.all() or (~y).all():
            return np.nan, np.full(DEALS, np.nan)
        share = told_right(r[fit], y, self.fold_rng[fit])
        w = lda(r[fit], y)
        p = r @ w
        hi, lo = p[fit][y].mean(), p[fit][~y].mean()
        pos = (p - 0.5 * (hi + lo)) / (hi - lo)
        xc = centre(pos[self.test], self.test_cells)
        yc = centre(chose[self.test].astype(float), self.test_cells)
        ss = float(xc @ xc)
        slope = float(xc @ yc) / ss
        dealt = yc[self.deal_idx] @ xc / ss
        return share - 0.5, np.concatenate([[slope], dealt])


def verdicts(per_group: list[tuple[str, float, Array]]) -> dict[str, Any]:
    """Block means, the t interval over blocks and the dealt lines, for (a) and (e)."""
    blocks: dict[str, list[tuple[float, Array]]] = {}
    for b, s, d in per_group:
        blocks.setdefault(b, []).append((s, d))
    a_vals = np.array([np.nanmean([s for s, _ in v]) for v in blocks.values()])
    e_all = np.array([np.nanmean(np.vstack([d for _, d in v]), axis=0) for v in blocks.values()])
    a_vals, e_all = a_vals[np.isfinite(a_vals)], e_all[np.isfinite(e_all[:, 0])]
    nb = e_all.shape[0]
    tq = stats.t.ppf(0.975, nb - 1)
    e_mean = float(e_all[:, 0].mean())
    e_lo = e_mean - tq * e_all[:, 0].std(ddof=1) / np.sqrt(nb)
    e_line = float(np.percentile(e_all[:, 1:].mean(axis=0), LEVEL))
    a_mean = float(a_vals.mean())
    a_lo = a_mean - stats.t.ppf(0.975, a_vals.size - 1) * a_vals.std(ddof=1) / np.sqrt(a_vals.size)
    return {"blocks": nb, "a_mean": a_mean, "a_lo": float(a_lo), "a_passes": bool(a_lo >= FLOOR),
            "e_mean": e_mean, "e_lo": float(e_lo), "e_line": e_line,
            "e_passes": bool(e_lo > 0 and e_mean > e_line)}  # fmt: skip


def run_power(zip_path: str) -> int:
    t0 = time.time()
    by_monkey = groups(zip_path)
    rec: dict[str, Any] = {"twins": TWINS, "deals": DEALS, "level": LEVEL, "seed": SEED,
                           "shrink": SHRINK, "floor": FLOOR, "monkeys": {}}  # fmt: skip
    for mi, (monkey, gs) in enumerate(sorted(by_monkey.items())):
        p = shares(gs)
        mu_of = {k: float(stats.norm.ppf(np.clip(v, 0.005, 0.995))) for k, v in p.items()}
        built = [
            (g, Group(g, mu_of, si)) for si, g in enumerate(gs) if g["units"] >= min(MIN_UNITS)
        ]
        sizes = {
            str(n): {"groups": sum(1 for g, _ in built if g["units"] >= n),
                     "blocks": len({g["block"] for g, _ in built if g["units"] >= n}),
                     "test_trials_median": float(np.median([grp.test.size for g, grp in built
                                                            if g["units"] >= n]))}
            for n in MIN_UNITS
        }  # fmt: skip
        out: dict[str, Any] = {"sizes": sizes, "shares": {f"{k[0]:+.0f} {k[1]:+d}": v
                                                          for k, v in sorted(p.items())},
                               "grid": []}  # fmt: skip
        for di, delta in enumerate(DELTAS):
            for pi, phi in enumerate(PHIS):
                results: dict[str, list[dict[str, Any]]] = {str(n): [] for n in MIN_UNITS}
                for tw in range(TWINS):
                    rng = np.random.default_rng([SEED, 2, mi, di, pi, tw])
                    rows = [(g, grp.run(rng, delta=delta, phi=phi)) for g, grp in built]
                    for n in MIN_UNITS:
                        keep = [(g["block"], s, d) for g, (s, d) in rows if g["units"] >= n]
                        results[str(n)].append(verdicts(keep))
                for n in MIN_UNITS:
                    v = results[str(n)]
                    out["grid"].append({
                        "min_units": n, "delta": delta, "phi": phi,
                        "a_pass": float(np.mean([x["a_passes"] for x in v])),
                        "e_pass": float(np.mean([x["e_passes"] for x in v])),
                        "e_mean_median": float(np.median([x["e_mean"] for x in v])),
                        "e_line_median": float(np.median([x["e_line"] for x in v])),
                        "a_mean_median": float(np.median([x["a_mean"] for x in v])),
                    })  # fmt: skip
                print(monkey, delta, phi, f"{time.time() - t0:.0f} s", flush=True)
        rec["monkeys"][monkey] = out
    rec["seconds"] = round(time.time() - t0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "twin_power.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "power":
        raise SystemExit(str(__doc__))
    raise SystemExit(run_power(sys.argv[2]))
