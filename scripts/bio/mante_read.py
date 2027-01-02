"""Mante 2013: (a) and (e) on the read half, as the rules stand
(docs/bio/2027-01-01_mante2013_rules.md, D-517, and her word of 1 January to run them with A
deciding and F described).

    uv run python scripts/bio/mante_read.py run ZIP

Each kept group of 5 units or more is read with the design the twins used (the Group of
scripts/bio/mante_twins.py): its fit trials, its folds dealt with seed 20270102, its cells and its
400 deals of the choices within cells for (e). (a)'s 400 deals of the choices among the fit
trials within each context, each fitting its lines again, use seed 20270104. A unit's count is the
square root of its spikes summed over the bins stamped 0.650 to 0.850 s. Only the read half's
trials are opened. The record is `reports/bio/mante2013/read.json`.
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
SEED = 20270104
WINDOW = (0.650, 0.850)
MIN_UNITS = 5
DEALS = mt.DEALS
Array = npt.NDArray[np.float64]
Mask = npt.NDArray[np.bool_]


def load(z: zipfile.ZipFile, name: str) -> Any:
    return sio.loadmat(io.BytesIO(z.read(name)), squeeze_me=True, struct_as_record=False)["unit"]


def read_counts(zip_path: str) -> dict[str, list[Array | None]]:
    """Each kept group's counts on its read trials, trials by units, in the order of
    mante_twins.groups, or None for a group of fewer than 5 units."""
    z = zipfile.ZipFile(zip_path)
    where = {Path(n).name: n for n in z.namelist() if n.endswith(".mat")}
    half = json.loads((OUT / "read_half.json").read_text(encoding="utf-8"))
    out: dict[str, list[Array | None]] = {"ar": [], "fe": []}
    for block, rec in sorted(half.items()):
        read = np.array(rec["read"], dtype=int)
        ref = load(z, where[rec["longest"][0]])
        ref_trials = np.sort(np.atleast_1d(np.asarray(ref.task_variable.stim_trial))).astype(int)
        for g in rec["groups"]:
            if g["offset"] is None:
                continue
            if len(g["files"]) < MIN_UNITS:
                out[block[:2]].append(None)
                continue
            cols, first_trials = [], None
            for name in g["files"]:
                u = load(z, where[name])
                trials = np.atleast_1d(np.asarray(u.task_variable.stim_trial)).astype(int)
                order = np.argsort(trials)
                if first_trials is None:
                    first_trials = trials[order]
                assert np.array_equal(trials[order], first_trials), name
                mapped = ref_trials[g["offset"] : g["offset"] + order.size]
                at = np.isin(mapped, read)
                t = np.asarray(u.time, dtype=float)
                bins = (t >= WINDOW[0] - 1e-9) & (t <= WINDOW[1] + 1e-9)
                resp = np.asarray(u.response)[order][at][:, bins]
                cols.append(np.sqrt(resp.sum(axis=1).astype(float)))
            out[block[:2]].append(np.column_stack(cols))
    return out


def deal_within(y: Mask, ctx: Array, rng: np.random.Generator) -> Mask:
    """The choices dealt among the trials of each context."""
    yd = y.copy()
    for c in np.unique(ctx):
        idx = np.flatnonzero(ctx == c)
        yd[idx] = y[idx[rng.permutation(idx.size)]]
    return yd


def centred_e(grp: mt.Group, g: dict[str, Any], r: Array) -> tuple[Array, Array] | None:
    """(e)'s position and choice on its trials, in the order of the files' trial numbers, each
    about its cell's mean, or None when the fit trials hold one choice only."""
    chose = np.asarray(g["chose_pref"]).astype(bool)
    fit = grp.fit_pool & (chose == (grp.sign > 0))
    y = chose[fit]
    if y.all() or (~y).all():
        return None
    w = mt.lda(r[fit], y)
    p = r @ w
    hi, lo = p[fit][y].mean(), p[fit][~y].mean()
    pos = (p - 0.5 * (hi + lo)) / (hi - lo)
    xc = mt.centre(pos[grp.test], grp.test_cells)
    yc = mt.centre(chose[grp.test].astype(float), grp.test_cells)
    return xc, yc


def read_group(
    grp: mt.Group, g: dict[str, Any], r: Array, rng: np.random.Generator
) -> dict[str, Any] | None:
    """(a)'s share told right less one half with its 400 dealt values, and (e)'s slope with its
    400 dealt values, on one group's counts."""
    chose = np.asarray(g["chose_pref"]).astype(bool)
    fit = grp.fit_pool & (chose == (grp.sign > 0))
    y = chose[fit]
    if y.all() or (~y).all():
        return None
    folds = grp.fold_rng[fit]
    rf = r[fit]
    share = mt.told_right(rf, y, folds) - 0.5
    ctx = np.asarray(g["context"])[fit]
    dealt_a = np.full(DEALS, np.nan)
    for d in range(DEALS):
        yd = deal_within(y, ctx, rng)
        dealt_a[d] = mt.told_right(rf, yd, folds) - 0.5
    parts = centred_e(grp, g, r)
    assert parts is not None
    xc, yc = parts
    ss = float(xc @ xc)
    slope = float(xc @ yc) / ss
    dealt_e = yc[grp.deal_idx] @ xc / ss
    return {"block": g["block"], "share": share, "dealt_a": dealt_a, "slope": slope,
            "dealt_e": dealt_e, "fit_trials": int(fit.sum()),
            "test_trials": int(grp.test.size)}  # fmt: skip


def t_interval(v: Array) -> tuple[float, float, float]:
    m = float(v.mean())
    h = float(stats.t.ppf(0.975, v.size - 1) * v.std(ddof=1) / np.sqrt(v.size))
    return m, m - h, m + h


def verdict(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Block means and the t interval over blocks, with each bar's dealt line."""
    blocks: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        blocks.setdefault(row["block"], []).append(row)
    a = np.array([np.mean([x["share"] for x in v]) for v in blocks.values()])
    a_dealt = np.array([np.mean([x["dealt_a"] for x in v], axis=0) for v in blocks.values()])
    e = np.array([np.mean([x["slope"] for x in v]) for v in blocks.values()])
    e_dealt = np.array([np.mean([x["dealt_e"] for x in v], axis=0) for v in blocks.values()])
    a_mean, a_lo, a_hi = t_interval(a)
    e_mean, e_lo, e_hi = t_interval(e)
    a_line = float(np.percentile(a_dealt.mean(axis=0), mt.LEVEL))
    e_line = float(np.percentile(e_dealt.mean(axis=0), mt.LEVEL))
    return {
        "groups": len(rows),
        "blocks": len(blocks),
        "fit_trials_median": float(np.median([x["fit_trials"] for x in rows])),
        "test_trials_median": float(np.median([x["test_trials"] for x in rows])),
        "a_share_less_half": a_mean,
        "a_interval": [a_lo, a_hi],
        "a_dealt_line": a_line,
        "a_floor": mt.FLOOR,
        "a_passes": bool(a_lo >= mt.FLOOR and a_mean > a_line),
        "e_slope": e_mean,
        "e_interval": [e_lo, e_hi],
        "e_dealt_line": e_line,
        "e_passes": bool(e_lo > 0 and e_mean > e_line),
        "e_share_of_blocks_above_zero": float(np.mean(e > 0)),
    }


def run(zip_path: str) -> int:
    t0 = time.time()
    by_monkey = mt.groups(zip_path)
    counts = read_counts(zip_path)
    print("loaded", f"{time.time() - t0:.0f} s", flush=True)
    rec: dict[str, Any] = {"window_s": list(WINDOW), "min_units": MIN_UNITS, "deals": DEALS,
                           "seed_a_deals": SEED, "seed_design": mt.SEED, "monkeys": {}}  # fmt: skip
    for mi, (monkey, gs) in enumerate(sorted(by_monkey.items())):
        assert len(gs) == len(counts[monkey]), monkey
        p = mt.shares(gs)
        mu_of = {k: float(stats.norm.ppf(np.clip(v, 0.005, 0.995))) for k, v in p.items()}
        rows, skipped = [], 0
        for si, g in enumerate(gs):
            r = counts[monkey][si]
            if g["units"] < MIN_UNITS:
                assert r is None
                continue
            assert r is not None and r.shape == (np.asarray(g["context"]).size, g["units"])
            row = read_group(mt.Group(g, mu_of, si), g, r, np.random.default_rng([SEED, mi, si]))
            if row is None:
                skipped += 1
                continue
            rows.append(row)
        out = verdict(rows)
        out["groups_with_one_choice_only"] = skipped
        rec["monkeys"][monkey] = out
        print(monkey, out, f"{time.time() - t0:.0f} s", flush=True)
    rec["seconds"] = round(time.time() - t0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "read.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(sys.argv[2]))
