"""Which silencing conditions of 000363, Chen and Inagaki were intermediate, for the record (D-210).

D-210's proposal: two wells are told from persistent starting points only through a push whose
displacement is intermediate, near the hill. Here each condition's displacement is read as D-206
read 000363's, positions only on the fit half: each silenced trial's decoded position 100 ms after
its light off, with its session's instrument (``reading.instrument``), against the undisturbed
drift trials' means in the same bin, by instructed side, pooled over sessions. A condition counts
as intermediate when its silenced trials' mean lies between the two sides' undisturbed means, in
the middle half of the gap from its own side's mean toward the other's (D-210's setting). No
outcome is read, and no score-half trial.

- 000363: the 23 sessions of the model-based set (D-205), the fit half by the v3 list (D-204), by
  site at 5.5 mW.
- Chen 2021: the standard-task sessions with a sigma in the v2 fit, its fit half as the v2 fit read
  it (``chen.fit_half_rows``), light off from the laser trace (``chen.light_off``), by site and
  power.
- Inagaki 2019: the sessions with a sigma in the nuisance table, the fit half of v1's analysis set
  (``analysis_set.build``), light off as v1 inferred it, by site and power.

Writes reports/bio/intermediate_conditions.md and reports/bio/runs/intermediate_conditions.json.gz.

    uv run python scripts/bio/intermediate_conditions.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import lock, map2024
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading

OUT = REPO_ROOT / "reports" / "bio"
NUISANCE = OUT / "runs" / "nuisance_table.json.gz"
MAP_NUISANCE = OUT / "runs" / "map2024_nuisance.json.gz"
CHEN_FIT = OUT / "chen_fit" / "runs" / "chen_fit.json.gz"
LAG_BINS = 2  # 100 ms after light off, as D-206 read 000363
MIDDLE = (0.25, 0.75)
MAP_SPAN_S = reading.MAP_SAMPLE_S + reading.MAP_DELAY_S
INAGAKI_SPAN_S = analysis_set.SAMPLE_S + analysis_set.DELAY_S


def _gz(path: Any) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def read(
    s: Session,
    inst: reading.Instrument,
    rows: npt.NDArray[np.int64],
    off: npt.NDArray[np.float64],
    condition: list[str],
) -> dict[str, Any]:
    """Each condition's and side's silenced positions ``LAG_BINS`` bins after light off, and the
    undisturbed drift trials' positions by side in the modal bin. ``off`` is from the cut."""
    out: dict[str, Any] = {}
    if not rows.size:
        return out
    z, _ = inst.decode(s, rows)
    last = z.shape[1] - 1
    first = np.array([int(np.searchsorted(inst.starts, o - 1e-9)) for o in off])
    col = first + LAG_BINS
    inside = col <= last
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1)
    drift = inst.others
    ref_col = int(np.bincount(col[inside]).argmax()) if inside.any() else last
    ref = {sd: inst.ml[drift[inst.side[drift] == sd], ref_col].tolist() for sd in (1, -1)}
    cond = np.array(condition)
    for c in sorted(set(condition)):
        for sd, label in ((1, "right"), (-1, "left")):
            mine = inside & (cond == c) & (side == sd)
            if mine.any():
                out[f"{c}|{label}"] = {
                    "silenced": z[np.flatnonzero(mine), col[mine]].tolist(),
                    "own": ref[sd],
                    "other": ref[-sd],
                    "after_go": int(((cond == c) & (side == sd) & ~inside).sum()),
                }
    return out


def map_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.map_rows(s)
    inst = reading.instrument(s, rows_u, dataset=map2024.DATASET, span_s=MAP_SPAN_S)
    if isinstance(inst, str):
        return {}
    halves = lock.listed(map2024.DATASET, sid)
    half = np.array([halves[int(i)] for i in t["trial_id"]])
    ok = (
        t["perturbed"].astype(bool)
        & (half == "fit")
        & np.isfinite(t["t_go"])
        & (np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S)
        & (t["units_recording"] >= reading.MIN_UNITS)
    )
    off = t["perturbation_offset_s"] - (t["t_go"] - MAP_SPAN_S)
    ok &= (off >= 1.10) & (off <= 1.20)  # the light at the last delay's start, as D-206
    rows = np.flatnonzero(ok).astype(np.int64)
    sites, powers = t["perturbation_site"][rows], t["perturbation_power"][rows]
    cond = [f"{x}, {p:g} mW" for x, p in zip(sites, powers, strict=True)]
    return read(s, inst, rows, off[rows], cond)


def chen_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.chen_rows(s)
    inst = reading.instrument(s, rows_u, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        return {}
    rows, _ = chen.fit_half_rows(s, lock.listed(chen.DATASET, sid))
    off = chen.light_off(s)[rows] - (t["t_go"][rows] - chen.SPAN_S)
    power = t["perturbation_power_derived"][rows]
    cond = [f"{x}, {p:.1f} mW" for x, p in zip(t["perturbation_site"][rows], power, strict=True)]
    return read(s, inst, rows, off, cond)


def inagaki_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / "inagaki2019" / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.inagaki_rows(s)
    inst = reading.instrument(s, rows_u, dataset="inagaki2019", span_s=INAGAKI_SPAN_S)
    if isinstance(inst, str):
        return {}
    aset = analysis_set.build(s)
    rows = aset.rows["fit half"]
    off = aset.off_s[rows] - (t["t_go"][rows] - INAGAKI_SPAN_S)
    cond = [f"{x}, {p:g} mW" for x, p in zip(aset.site[rows], aset.power[rows], strict=True)]
    return read(s, inst, rows, off, cond)


def pooled(parts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    keys = sorted({k for p in parts for k in p})
    out = []
    for k in keys:
        mine = [p[k] for p in parts if k in p]
        sil = np.concatenate([np.asarray(m["silenced"]) for m in mine])
        own = np.concatenate([np.asarray(m["own"]) for m in mine])
        other = np.concatenate([np.asarray(m["other"]) for m in mine])
        gap = float(other.mean() - own.mean())
        share = float((sil.mean() - own.mean()) / gap) if gap else float("nan")
        cond, side = k.split("|")
        out.append({
            "condition": cond, "side": side, "trials": int(sil.size), "sessions": len(mine),
            "silenced": float(sil.mean()), "own": float(own.mean()), "other": float(other.mean()),
            "share": share, "intermediate": bool(MIDDLE[0] <= share <= MIDDLE[1]),
            "after_go": int(sum(m["after_go"] for m in mine)),
        })  # fmt: skip
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    map_rows = _gz(MAP_NUISANCE)["sessions"]
    map_sids = [r["session"] for r in map_rows if not r.get("failure") and r["subject"] != "SC013"]
    chen_sids = [r["session"] for r in _gz(CHEN_FIT)["sessions"] if not r["failure"]]
    nuis = _gz(NUISANCE)
    rows = nuis["sessions"] if isinstance(nuis, dict) and "sessions" in nuis else nuis
    ina_sids = [r["session"] for r in rows
                if r.get("dataset") == "inagaki2019" and r.get("sigma") is not None]  # fmt: skip
    result: dict[str, list[dict[str, Any]]] = {}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for name, fn, sids in (("000363", map_one, map_sids), ("Chen 2021", chen_one, chen_sids),
                               ("Inagaki 2019", inagaki_one, ina_sids)):  # fmt: skip
            result[name] = pooled(list(pool.map(fn, sids)))
    record = {"commit": commit, "lag_bins": LAG_BINS, "middle": list(MIDDLE), "datasets": result}
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "intermediate_conditions.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(record, fh)
    lines = [
        "# Which silencing conditions were intermediate, for the record",
        "",
        f"Built by `scripts/bio/intermediate_conditions.py` at {commit[:7]} (D-210), positions "
        "only on each dataset's fit half. A condition's displacement is its silenced trials' mean "
        "decoded position 100 ms after light off, and its share is that mean's distance from its "
        "own side's undisturbed mean as a share of the gap to the other side's, in the same bin. "
        "It counts as intermediate when the share lies from 0.25 to 0.75 (D-210's setting). A "
        "trial whose light ends less than 100 ms before the go cue has no bin and is counted "
        "apart.",
        "",
    ]
    for name, rows_ in result.items():
        lines += [f"## {name}", "",
                  "| condition | instructed | sessions | trials | share of the gap | "
                  "intermediate | no bin before the go cue |",
                  "|---|---|---|---|---|---|---|"]  # fmt: skip
        lines += [f"| {r['condition']} | {r['side']} | {r['sessions']} | {r['trials']} | "
                  f"{r['share']:+.2f} | {'yes' if r['intermediate'] else 'no'} | "
                  f"{r['after_go']} |" for r in rows_]  # fmt: skip
        lines.append("")
    (OUT / "intermediate_conditions.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
