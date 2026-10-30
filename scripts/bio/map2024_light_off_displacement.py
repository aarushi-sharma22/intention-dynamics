"""The fit half's decoded displacement at light off on 000363, the push's target (D-206).

On the 23 sessions of the model-based set (D-205), each session's instrument is built as the
nuisance table builds it (``reading.instrument``) from its fit half's undisturbed trials, and its
fit half's silenced trials are decoded with it, positions only and no outcome. A silenced trial's
position at light off is its decoded position in the first 50 ms bin that starts at or after its
light's offset, and a trial whose light fell in a delay it later restarted, its offset outside
1.10 to 1.20 s after its sample's start, is left out. The undisturbed drift trials' positions in the
same bin, by instructed side, are the reference. Per site and instructed side the displacement is
the silenced trials' mean less the reference mean, in the rescaled units where the training
trials end at -1 and +1, pooled over sessions weighted by their trials, with a 95% interval over
1,000 resamples of sessions.

Beside it, the same displacement in each of the six bins after that one, to 300 ms after light
off, since the files store no laser trace (T-M02) and a light that ramps down after its stop event
would still suppress the first bin. Its table goes to the same note.

Writes reports/bio/map2024/light_off_displacement.md and its run file.

    uv run python scripts/bio/map2024_light_off_displacement.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np

from intention.bio.data import lock, map2024
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import reading

OUT = REPO_ROOT / "reports" / "bio" / "map2024"
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "map2024_nuisance.json.gz"
SPAN_S = reading.MAP_SAMPLE_S + reading.MAP_DELAY_S
OFF_WINDOW_S = (1.10, 1.20)  # light off after the sample's start, the delay's start plus 0.5 s
SENSITIVITY = ("SC013",)  # D-205
SITES = ("alm_left", "alm_right", "alm_both")
RESAMPLES, SEED = 1000, 20261030
LAGS = 7  # the bin at light off and the six after it


def model_set() -> list[str]:
    with gzip.open(NUISANCE, "rt", encoding="utf-8") as fh:
        rows = json.load(fh)["sessions"]
    return [r["session"] for r in rows if not r.get("failure") and r["subject"] not in SENSITIVITY]


def one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.map_rows(s)
    inst = reading.instrument(s, rows_u, dataset=map2024.DATASET, span_s=SPAN_S)
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    halves = lock.listed(map2024.DATASET, sid)
    half = np.array([halves[int(i)] for i in t["trial_id"]])
    usable = (
        t["perturbed"].astype(bool)
        & (half == "fit")
        & np.isfinite(t["t_go"])
        & (np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S)
        & (t["units_recording"] >= reading.MIN_UNITS)
    )
    cut = t["t_go"] - SPAN_S
    off = t["perturbation_offset_s"] - cut
    inside = usable & (off >= OFF_WINDOW_S[0]) & (off <= OFF_WINDOW_S[1])
    rows = np.flatnonzero(inside).astype(np.int64)
    z, _ = inst.decode(s, rows)
    col = np.array([int(np.flatnonzero(inst.starts >= o - 1e-9)[0]) for o in off[rows]])
    at_off = z[np.arange(rows.size), col]
    ref_col = int(np.bincount(col).argmax())
    drift = inst.others
    ref = {sd: inst.ml[drift[inst.side[drift] == sd], ref_col] for sd in (1, -1)}
    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1)
    site = t["perturbation_site"][rows].astype(str)
    last = z.shape[1] - 1
    cells: dict[str, Any] = {}
    for name in SITES:
        for sd, label in ((1, "right"), (-1, "left")):
            mine = (site == name) & (side == sd)
            later = [
                (
                    z[np.flatnonzero(mine), np.minimum(col[mine] + k, last)],
                    inst.ml[drift[inst.side[drift] == sd], min(ref_col + k, last)],
                )
                for k in range(LAGS)
            ]
            cells[f"{name} {label}"] = {
                "trials": int(mine.sum()),
                "silenced": at_off[mine].tolist(),
                "reference": ref[sd].tolist(),
                "by_lag": [{"silenced": s_.tolist(), "reference": r_.tolist()} for s_, r_ in later],
            }
    return {
        "session": sid,
        "failure": "",
        "left_out": int((usable & ~inside).sum()),
        "bin_start_s": float(inst.starts[ref_col]),
        "cells": cells,
    }


def pooled(rows: list[dict[str, Any]], key: str) -> tuple[float, float, float, int]:
    sil = np.concatenate([np.asarray(r["cells"][key]["silenced"]) for r in rows])
    ref = np.concatenate([np.asarray(r["cells"][key]["reference"]) for r in rows])
    return float(sil.mean()), float(ref.mean()), float(sil.mean() - ref.mean()), int(sil.size)


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    sids = model_set()
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, sids))
    ok = [g for g in got if not g["failure"]]
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
    table: dict[str, dict[str, Any]] = {}
    for name in SITES:
        for label in ("right", "left"):
            key = f"{name} {label}"
            sil, ref, shift, n = pooled(ok, key)
            boot = [pooled([ok[i] for i in d], key)[2] for d in draws]
            lo, hi = np.percentile(boot, [2.5, 97.5])
            table[key] = {
                "trials": n,
                "silenced": sil,
                "reference": ref,
                "shift": shift,
                "interval": [float(lo), float(hi)],
            }
    lagged: dict[str, list[float]] = {}
    for name in SITES:
        for label in ("right", "left"):
            key = f"{name} {label}"
            lagged[key] = []
            for k in range(LAGS):
                sil_k = np.concatenate(
                    [np.asarray(r["cells"][key]["by_lag"][k]["silenced"]) for r in ok]
                )
                ref_k = np.concatenate(
                    [np.asarray(r["cells"][key]["by_lag"][k]["reference"]) for r in ok]
                )
                lagged[key].append(float(sil_k.mean() - ref_k.mean()))
    record = {
        "lagged": lagged,
        "commit": commit,
        "sessions": [g["session"] for g in ok],
        "failures": {g["session"]: g["failure"] for g in got if g["failure"]},
        "left_out": sum(g["left_out"] for g in ok),
        "bin_start_s": sorted({g["bin_start_s"] for g in ok}),
        "table": table,
        "per_session": got,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "light_off_displacement.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(record, fh)
    lines = [
        "# The fit half's decoded displacement at light off, the push's target",
        "",
        f"Built by `scripts/bio/map2024_light_off_displacement.py` at {commit[:7]} (D-206), on the "
        f"{len(ok)} sessions of the model-based set (D-205). Each session's fit-half silenced "
        "trials are decoded with its instrument, positions only and no outcome, and read in the "
        "first 50 ms bin at or after light off, which starts at "
        f"{', '.join(f'{b:.2f}' for b in record['bin_start_s'])} s after the sample's start. The "
        "undisturbed drift trials in the same bin, by instructed side, are the reference. "
        f"{record['left_out']} silenced trials whose light fell in a delay they later restarted "
        "are left out. Positions are in the rescaled units where the training trials end at -1 "
        "and +1, and intervals are over 1,000 resamples of sessions.",
        "",
        "| site | instructed | silenced trials | silenced mean | reference mean | displacement | "
        "95% interval |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {k.split(' ')[0]} | {k.split(' ')[1]} | {v['trials']} | {v['silenced']:+.3f} | "
            f"{v['reference']:+.3f} | {v['shift']:+.3f} | {v['interval'][0]:+.3f} to "
            f"{v['interval'][1]:+.3f} |"
            for k, v in table.items()
        ],
        "",
        "## The displacement through the 300 ms after light off",
        "",
        "The same displacement in the bin at light off and each of the six 50 ms bins after it, "
        "pooled over sessions, to tell a light still ramping down from a moved state.",
        "",
        "| site | instructed | " + " | ".join(f"+{50 * k} ms" for k in range(LAGS)) + " |",
        "|---|---|" + "---|" * LAGS,
        *[
            f"| {k.split(' ')[0]} | {k.split(' ')[1]} | "
            + " | ".join(f"{v:+.3f}" for v in vals)
            + " |"
            for k, vals in lagged.items()
        ],
        "",
    ]
    (OUT / "light_off_displacement.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[2:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
