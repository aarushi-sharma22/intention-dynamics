"""D-258, every reset point and its rate read the same way, on the engine's own coordinate.
Exploratory, on each dataset's fit half, positions only, no outcome read.

D-224 adopted the form for the direct channel: a pull toward a reset point, its location, its
strength and the light's profile the parameters. Each silenced fit-half trial is decoded with its
session's instrument, the one-line coordinate the engine runs in (``reading.instrument``), as D-210
read the same trials (``intermediate_conditions``), and read in 50 ms bins against its light:

- the reset point: the mean position over the light's last 300 ms at full power, when the state
  has settled under it, both instructed sides together, each side's own beside it,
- the rate: the pull g at which each side's mean, from its own mean in the bin before the light,
  closes on the reset point over the light's first 200 ms, m(t) = r + (m0 - r) exp(-g t), one g
  for both sides, fitted by least squares on a grid of g from 0.05 to 200 per second.

The datasets and conditions: Chen's standard-task sessions with a sigma in the v2 fit, by site and
power, the light's onset, full power and ramp per trial from the laser trace (rule C6). Inagaki's
sessions with a sigma in the nuisance table, both ALM at 0.2 and 0.3 mW, the light from the delay's
start at full power for 0.6 s (the engine's light row). 000363's 23 model-based sessions (D-205),
the early light by site at 5.5 mW, from the delay's start for 0.5 s. Each reading is pooled over
sessions, each session's trials weighted alike, with 95% intervals over 1,000 resamples of sessions,
at grade B. The reset points and rates become the engine's direct rows, the constant force of
000363 retires to the record, and the input channel is relabelled with no change.

Writes reports/bio/engine/reset_points_d258.md and its run file.

    caffeinate -i uv run python scripts/bio/reset_points_d258.py chen2021 inagaki2019 map2024

The run names the datasets it reads, all three D-258 named, and refuses any other (D-389 item
1).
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

from intention.bio.data import lock, map2024
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "reset_points_d258.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "reset_points_d258.json.gz"
BIN_S, FIRST_S, LAST_S, SLOTS = 0.05, 0.2, 0.3, 4
G = np.geomspace(0.05, 200.0, 400)
RESAMPLES, SEED = 1000, 20261103
INAGAKI_FULL_S, MAP_FULL_S = 0.6, 0.5


def read(
    s: Session, inst: reading.Instrument, rows: npt.NDArray[np.int64], *, onset: np.ndarray,
    full_end: np.ndarray, condition: list[str],
) -> dict[str, Any]:  # fmt: skip
    """Per condition and side: the sums and counts of the bin before the light, of each of the
    first 200 ms's four bins, and of each trial's mean over the last 300 ms, in cut time."""
    out: dict[str, Any] = {}
    if not rows.size:
        return out
    z, _ = inst.decode(s, rows)
    starts = inst.starts
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1)
    cond = np.array(condition)
    for c in sorted(set(condition)):
        for sd, label in ((1, "right"), (-1, "left")):
            mine = np.flatnonzero((cond == c) & (side == sd))
            acc: dict[str, Any] = {
                "pre": [0.0, 0],
                "slots": [[0.0, 0] for _ in range(SLOTS)],
                "last": [0.0, 0],
            }
            for i in mine:
                on, end = onset[i], full_end[i]
                pre = np.flatnonzero(starts + BIN_S <= on + BIN_S / 2)  # the bin ending at onset
                if pre.size and np.isfinite(z[i, pre[-1]]):
                    acc["pre"][0] += float(z[i, pre[-1]])
                    acc["pre"][1] += 1
                for k in range(SLOTS):
                    b = np.flatnonzero(np.abs(starts - (on + k * BIN_S)) < BIN_S / 2)
                    if b.size and np.isfinite(z[i, b[0]]):
                        acc["slots"][k][0] += float(z[i, b[0]])
                        acc["slots"][k][1] += 1
                last = np.flatnonzero(
                    (starts >= end - LAST_S - 1e-9) & (starts + BIN_S <= end + 1e-9)
                )
                vals = z[i, last]
                if vals.size and np.isfinite(vals).all():
                    acc["last"][0] += float(vals.mean())
                    acc["last"][1] += 1
            out[f"{c}|{label}"] = acc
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
    onset = t["perturbation_onset_s_derived"][rows] - cut
    full_end = onset + t["perturbation_full_power_s_derived"][rows]
    power = t["perturbation_power_derived"][rows]
    cond = [f"{x}, {p:.1f} mW" for x, p in zip(t["perturbation_site"][rows], power, strict=True)]
    return read(s, inst, rows, onset=onset, full_end=full_end, condition=cond)


def inagaki_one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / "inagaki2019" / f"{sid}.npz")
    rows_u, _ = reading.inagaki_rows(s)
    inst = reading.instrument(s, rows_u, dataset="inagaki2019", span_s=ic.INAGAKI_SPAN_S)
    if isinstance(inst, str):
        return {}
    aset = analysis_set.build(s)
    rows = aset.rows["fit half"]
    onset = np.full(rows.size, analysis_set.SAMPLE_S)
    cond = [f"{x}, {p:g} mW" for x, p in zip(aset.site[rows], aset.power[rows], strict=True)]
    return read(s, inst, rows, onset=onset, full_end=onset + INAGAKI_FULL_S, condition=cond)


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
    onset = np.full(rows.size, reading.MAP_SAMPLE_S)
    sites, powers = t["perturbation_site"][rows], t["perturbation_power"][rows]
    cond = [f"{x}, {p:g} mW" for x, p in zip(sites, powers, strict=True)]
    return read(s, inst, rows, onset=onset, full_end=onset + MAP_FULL_S, condition=cond)


def pool(parts: list[dict[str, Any]], key: str) -> dict[str, Any] | None:
    """The reset point, each side's, the rate and the counts over the sessions ``parts``."""
    sides: dict[str, dict[str, Any]] = {}
    for label in ("right", "left"):
        mine = [p[f"{key}|{label}"] for p in parts if f"{key}|{label}" in p]
        if not mine:
            return None
        pre = np.sum([np.array(m["pre"]) for m in mine], axis=0)
        slots = np.sum([np.array(m["slots"]) for m in mine], axis=0)
        last = np.sum([np.array(m["last"]) for m in mine], axis=0)
        if pre[1] == 0 or last[1] == 0 or (slots[:, 1] == 0).any():
            return None
        sides[label] = {"pre": pre[0] / pre[1], "slots": slots[:, 0] / slots[:, 1],
                        "last": last[0] / last[1], "n": int(last[1])}  # fmt: skip
    n = sides["right"]["n"] + sides["left"]["n"]
    reset = (sides["right"]["last"] * sides["right"]["n"]
             + sides["left"]["last"] * sides["left"]["n"]) / n  # fmt: skip
    t = (np.arange(SLOTS) + 0.5) * BIN_S
    sse = np.zeros(G.size)
    for sd in sides.values():
        model = reset + (sd["pre"] - reset) * np.exp(-np.outer(G, t))
        sse += ((model - sd["slots"][None, :]) ** 2).sum(axis=1)
    return {"reset": float(reset), "right": sides["right"]["last"], "left": sides["left"]["last"],
            "g": float(G[int(np.argmin(sse))]), "trials": n,
            "pre": {k: v["pre"] for k, v in sides.items()}}  # fmt: skip


def count(parts: list[dict[str, Any]], key: str) -> int:
    return sum(any(k.startswith(key + "|") for k in p) for p in parts)


def summarise(parts: list[dict[str, Any]]) -> dict[str, Any]:
    keys = sorted({k.split("|")[0] for p in parts for k in p})
    draws = np.random.default_rng(SEED).integers(0, len(parts), size=(RESAMPLES, len(parts)))
    out = {}
    for key in keys:
        point = pool(parts, key)
        if point is None:
            continue
        boot = [pool([parts[i] for i in d], key) for d in draws]
        ok = [b for b in boot if b is not None]
        iv = {k: np.percentile([b[k] for b in ok], [2.5, 97.5]).tolist()
              for k in ("reset", "right", "left", "g")}  # fmt: skip
        out[key] = point | {"intervals": iv, "boot": [[b["g"], b["reset"]] for b in ok],
                            "sessions": count(parts, key)}  # fmt: skip
    return out


NAMED = ("chen2021", "inagaki2019", "map2024")
RULING = "D-258"


def main(argv: list[str]) -> int:
    nd.check_all(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    map_rows = ic._gz(ic.MAP_NUISANCE)["sessions"]
    map_sids = [r["session"] for r in map_rows if not r.get("failure") and r["subject"] != "SC013"]
    chen_sids = [r["session"] for r in ic._gz(ic.CHEN_FIT)["sessions"] if not r["failure"]]
    nuis = ic._gz(ic.NUISANCE)
    rows = nuis["sessions"] if isinstance(nuis, dict) and "sessions" in nuis else nuis
    ina_sids = [r["session"] for r in rows
                if r.get("dataset") == "inagaki2019" and r.get("sigma") is not None]  # fmt: skip
    out: dict[str, Any] = {"commit": commit, "datasets": {}}
    with ProcessPoolExecutor(max_workers=3) as workers:
        for name, fn, sids in (("chen2021", chen_one, chen_sids),
                               ("inagaki2019", inagaki_one, ina_sids),
                               ("map2024", map_one, map_sids)):  # fmt: skip
            parts = [p for p in workers.map(fn, sids) if p]
            out["datasets"][name] = summarise(parts)
            print(f"{name}, {time.time() - start:.0f} s", flush=True)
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
        "# D-258, every reset point and its rate on the engine's coordinate",
        "",
        f"Exploratory, built by `scripts/bio/reset_points_d258.py` at {r['commit'][:7]}, on each "
        "dataset's fit half, positions only. The reset point is the mean position over the "
        "light's last 300 ms at full power, both sides together, and the rate the pull g at which "
        "each side's mean closes on it over the light's first 200 ms. Intervals are 95% over "
        "1,000 resamples of sessions.",
        "",
        "| dataset | condition | sessions, trials | reset point | right-instructed | "
        "left-instructed | rate g per second |",
        "|---|---|---|---|---|---|---|",
    ]
    for ds, conds in r["datasets"].items():
        for key, x in conds.items():
            iv = x["intervals"]
            lines.append(
                f"| {names[ds]} | {key} | {x['sessions']}, {x['trials']} | {x['reset']:+.3f} "
                f"({iv['reset'][0]:+.3f} to {iv['reset'][1]:+.3f}) | {x['right']:+.3f} | "
                f"{x['left']:+.3f} | {x['g']:.2f} ({iv['g'][0]:.2f} to {iv['g'][1]:.2f}) |"
            )
    lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
