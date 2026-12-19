"""D-258's read repaired: every reset point as a share of the gap between the undisturbed sides, a
change made after a result for a stated reason. Exploratory, on each dataset's fit half, positions
only, no outcome read.

The first read (``reset_points_d258``, `reports/bio/engine/reset_points_d258.md`) took each reset
point as a raw decoded position. The coordinate's level drifts through the trial, sitting below
zero early in it on every dataset, so a raw position read early in the delay is not a place between
the engine's wells: in 000363 at the light both undisturbed sides sit below zero, and a reset near
the middle of the trial's own sides landed left of the engine's hill. That is the error D-256 caught
at the cue's onset, recorded on Aarushi's ruling as a change made after a result for that reason,
the first read and the rows it gave kept as they ran.

The repair is the convention of the authors' own analyses and of D-225: each reset point a share of
the gap between the undisturbed sides' means in the same bins, 0 at the left-instructed mean and 1
at the right-instructed, pooled as the sum over sessions of each session's silenced mean less its
left mean over the sum of its separations. The bins are the light's last 300 ms at full power at
each dataset's nominal timing, the undisturbed drift trials of each side read there, the silenced
trials as the first read took them, both sides together and each side's own beside. Each share is
placed between the engine's wells, -1.509 at 0 and +1.491 at 1. The rate stays as the first read
gave it, being relative to the reset point and not to the level. Intervals are 95% over the first
read's 1,000 resamples of sessions, so that each resample's share pairs with its rate.

Writes reports/bio/engine/reset_points_share_d258.md and its run file.

    caffeinate -i uv run python scripts/bio/reset_points_share_d258.py chen2021 inagaki2019 map2024
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intermediate_conditions as ic
import named_datasets as nd
import reset_points_d258 as rp

from intention.bio.data import lock, map2024
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "reset_points_share_d258.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "reset_points_share_d258.json.gz"
LEFT_WELL, RIGHT_WELL = -1.509, 1.491
#: each dataset's light at its nominal timing, from the delay's start: onset and time at full power
NOMINAL = {"chen2021": (0.004, 0.610), "inagaki2019": (0.0, 0.6), "map2024": (0.0, 0.5)}


def read(s: Session, inst: reading.Instrument, rows: npt.NDArray[np.int64], *, delay_start: float,
         full_end: np.ndarray, condition: list[str], dataset: str) -> dict[str, Any]:  # fmt: skip
    """Per condition: each side's silenced trials' sum and count over the last 300 ms at full
    power, and the undisturbed drift trials' mean per side over the nominal window's bins."""
    out: dict[str, Any] = {}
    if not rows.size:
        return out
    starts = inst.starts
    on, full = NOMINAL[dataset]
    lo, hi = delay_start + on + full - rp.LAST_S, delay_start + on + full
    ref_cols = np.flatnonzero((starts >= lo - 1e-9) & (starts + rp.BIN_S <= hi + 1e-9))
    drift = inst.others
    ref = {sd: float(np.nanmean(inst.ml[np.ix_(drift[inst.side[drift] == sd], ref_cols)]))
           for sd in (1, -1)}  # fmt: skip
    z, _ = inst.decode(s, rows)
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1)
    cond = np.array(condition)
    for c in sorted(set(condition)):
        acc: dict[str, Any] = {"right ref": ref[1], "left ref": ref[-1]}
        for sd, label in ((1, "right"), (-1, "left")):
            total, n = 0.0, 0
            for i in np.flatnonzero((cond == c) & (side == sd)):
                end = full_end[i]
                cols = np.flatnonzero((starts >= end - rp.LAST_S - 1e-9)
                                      & (starts + rp.BIN_S <= end + 1e-9))  # fmt: skip
                vals = z[i, cols]
                if vals.size and np.isfinite(vals).all():
                    total += float(vals.mean())
                    n += 1
            acc[label] = [total, n]
        out[c] = acc
    return out


def chen_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.chen_rows(s)
    inst = reading.instrument(s, rows_u, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        return {}
    rows, _ = chen.fit_half_rows(s, lock.listed(chen.DATASET, sid))
    cut = t["t_go"][rows] - chen.SPAN_S
    full_end = (
        t["perturbation_onset_s_derived"][rows] - cut + t["perturbation_full_power_s_derived"][rows]
    )
    power = t["perturbation_power_derived"][rows]
    cond = [f"{x}, {p:.1f} mW" for x, p in zip(t["perturbation_site"][rows], power, strict=True)]
    return read(s, inst, rows, delay_start=reading.CHEN_SAMPLE_S, full_end=full_end,
                condition=cond, dataset="chen2021")  # fmt: skip


def inagaki_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / "inagaki2019" / f"{sid}.npz")
    rows_u, _ = reading.inagaki_rows(s)
    inst = reading.instrument(s, rows_u, dataset="inagaki2019", span_s=ic.INAGAKI_SPAN_S)
    if isinstance(inst, str):
        return {}
    aset = analysis_set.build(s)
    rows = aset.rows["fit half"]
    full_end = np.full(rows.size, analysis_set.SAMPLE_S + rp.INAGAKI_FULL_S)
    cond = [f"{x}, {p:g} mW" for x, p in zip(aset.site[rows], aset.power[rows], strict=True)]
    return read(s, inst, rows, delay_start=analysis_set.SAMPLE_S, full_end=full_end,
                condition=cond, dataset="inagaki2019")  # fmt: skip


def map_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.map_rows(s)
    inst = reading.instrument(s, rows_u, dataset=map2024.DATASET, span_s=ic.MAP_SPAN_S)
    if isinstance(inst, str):
        return {}
    halves = lock.listed(map2024.DATASET, sid)
    half = np.array([halves[int(i)] for i in t["trial_id"]])
    off = t["perturbation_offset_s"] - (t["t_go"] - ic.MAP_SPAN_S)
    ok = t["perturbed"].astype(bool) & (half == "fit") & np.isfinite(t["t_go"])
    ok &= np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S
    ok &= (t["units_recording"] >= reading.MIN_UNITS) & (off >= 1.10) & (off <= 1.20)
    rows = np.flatnonzero(ok).astype(np.int64)
    full_end = np.full(rows.size, reading.MAP_SAMPLE_S + rp.MAP_FULL_S)
    sites, powers = t["perturbation_site"][rows], t["perturbation_power"][rows]
    cond = [f"{x}, {p:g} mW" for x, p in zip(sites, powers, strict=True)]
    return read(s, inst, rows, delay_start=reading.MAP_SAMPLE_S, full_end=full_end,
                condition=cond, dataset="map2024")  # fmt: skip


def share(parts: list[dict[str, Any]], key: str) -> dict[str, float] | None:
    """D-225's pooling: the sum over sessions of each session's silenced mean less its left mean
    over the sum of its separations, both sides together and each side's own."""
    mine = [p[key] for p in parts if key in p]
    if not mine:
        return None
    sep = sum(m["right ref"] - m["left ref"] for m in mine)
    out = {}
    for label in ("both", "right", "left"):
        num, n_s = 0.0, 0
        for m in mine:
            total = m["right"][0] + m["left"][0] if label == "both" else m[label][0]
            n = m["right"][1] + m["left"][1] if label == "both" else m[label][1]
            if n:
                num += total / n - m["left ref"]
                n_s += 1
        if n_s == 0 or sep == 0:
            return None
        out[label] = num / sep
    return out


def main(argv: list[str]) -> int:
    nd.check_all(argv, rp.NAMED, rp.RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    with gzip.open(rp.RUN, "rt", encoding="utf-8") as fh:
        first = json.load(fh)
    map_rows = ic._gz(ic.MAP_NUISANCE)["sessions"]
    nuis = ic._gz(ic.NUISANCE)
    ina_rows = nuis["sessions"] if isinstance(nuis, dict) and "sessions" in nuis else nuis
    sids = {
        "chen2021": [r["session"] for r in ic._gz(ic.CHEN_FIT)["sessions"] if not r["failure"]],
        "inagaki2019": [r["session"] for r in ina_rows
                        if r.get("dataset") == "inagaki2019" and r.get("sigma") is not None],
        "map2024": [r["session"] for r in map_rows
                    if not r.get("failure") and r["subject"] != "SC013"],
    }  # fmt: skip
    fns = {"chen2021": chen_one, "inagaki2019": inagaki_one, "map2024": map_one}
    out: dict[str, Any] = {"commit": commit, "wells": [LEFT_WELL, RIGHT_WELL], "datasets": {}}
    with ProcessPoolExecutor(max_workers=3) as workers:
        for ds, fn in fns.items():
            parts = [p for p in workers.map(fn, sids[ds]) if p]
            rng = np.random.default_rng(rp.SEED)
            draws = rng.integers(0, len(parts), size=(rp.RESAMPLES, len(parts)))
            res = {}
            for key in sorted({k for p in parts for k in p}):
                point = share(parts, key)
                raw = first["datasets"][ds].get(key)
                if point is None or raw is None:
                    continue
                boot = [share([parts[i] for i in d], key) for d in draws]
                both = np.array([b["both"] if b else np.nan for b in boot])
                engine = LEFT_WELL + (RIGHT_WELL - LEFT_WELL) * point["both"]
                g_boot = [pair[0] for pair in raw["boot"]]
                pairs = [[g, LEFT_WELL + (RIGHT_WELL - LEFT_WELL) * s]
                         for g, s in zip(g_boot, both, strict=False) if np.isfinite(s)]  # fmt: skip
                res[key] = {
                    "share": point["both"], "right": point["right"], "left": point["left"],
                    "share_interval": np.nanpercentile(both, [2.5, 97.5]).tolist(),
                    "reset": engine,
                    "reset_interval": [LEFT_WELL + (RIGHT_WELL - LEFT_WELL) * v
                                       for v in np.nanpercentile(both, [2.5, 97.5])],
                    "g": raw["g"], "g_interval": raw["intervals"]["g"],
                    "raw_reset": raw["reset"], "boot": pairs,
                    "sessions": sum(key in p for p in parts),
                }  # fmt: skip
            out["datasets"][ds] = res
            print(f"{ds}, {time.time() - start:.0f} s", flush=True)
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    names = {"chen2021": "Chen", "inagaki2019": "Inagaki", "map2024": "000363, early light"}
    lines = [
        "# D-258's read repaired, every reset point as a share of the undisturbed gap",
        "",
        f"Exploratory, built by `scripts/bio/reset_points_share_d258.py` at {r['commit'][:7]}, a "
        "change made after a result for the reason its docstring states: the coordinate's level "
        "drifts through the trial, so a raw position read early in the delay is not a place "
        "between the engine's wells. Each reset point is a share of the gap between the "
        "undisturbed sides in the same bins, 0 at the left-instructed mean and 1 at the "
        "right-instructed, placed between the engine's wells at -1.509 and +1.491, the rate as "
        "the first read gave it. The first read stays in the record "
        "(`reports/bio/engine/reset_points_d258.md`). Intervals are 95% over 1,000 resamples of "
        "sessions.",
        "",
        "| dataset | condition | sessions | share, both sides | right and left | on the engine's "
        "coordinate | the first read's raw position | rate g per second |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for ds, conds in r["datasets"].items():
        for key, x in conds.items():
            si, ri, gi = x["share_interval"], x["reset_interval"], x["g_interval"]
            lines.append(
                f"| {names[ds]} | {key} | {x['sessions']} | {x['share']:+.3f} ({si[0]:+.3f} to "
                f"{si[1]:+.3f}) | {x['right']:+.3f} and {x['left']:+.3f} | {x['reset']:+.3f} "
                f"({ri[0]:+.3f} to {ri[1]:+.3f}) | {x['raw_reset']:+.3f} | {x['g']:.2f} "
                f"({gi[0]:.2f} to {gi[1]:.2f}) |"
            )
    lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
