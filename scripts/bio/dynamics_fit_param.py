"""D-421 items 1, 3 and 4: the parametric drift models on read data (`prereg/bio_dynamics_law.md`,
section "Parametric dynamics"). Read data only, nothing held out.

    uv run python scripts/bio/dynamics_fit_param.py fly-count ROOT   # item 3's sample count
    uv run python scripts/bio/dynamics_fit_param.py fly ROOT         # each state and recording
    uv run python scripts/bio/dynamics_fit_param.py mouse            # each session, both ways
    uv run python scripts/bio/dynamics_fit_param.py mouse-pooled     # item 4, each dataset
    uv run python scripts/bio/dynamics_fit_param.py time             # one session of each dataset

Mouse. D-399 item c's sessions, instruments, training trials and halves. The readout is the
projection on the coding direction from the instrument's training trials, rescaled so the wait's
end sits at -1 and +1, from rates not smoothed. A sequence is a drift trial's wait bins, or one of
Inagaki's fit-half silenced trials from light off. Each session is fitted on its fit half and
called on its test half, and the halves swapped are reported beside. The pooled fit shares one
drift over each dataset's sessions, each session with its own gain and readout noise.

Fly. Every closed-loop moment, outside each jump's open loop, with the bump readable and every
column present, whose goal is the bar's circular mean over the walking samples of the last bout
that ended before it. Runs of consecutive moments sharing one goal are the sequences, alternating
between the halves in order within each recording. Each state is fitted over all its recordings
together, at the median frame interval, and each recording alone is reported beside.
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399

from intention.bio import dynamics_param as dpm
from intention.bio.data import inagaki2019
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.routes import projection

OUT = d399.OUT
WORKERS = 3
Array = npt.NDArray[np.float64]
FOLDER = "EPG_FC2_imaging"


# --- the mouse -----------------------------------------------------------------------------------


def _plain_rates(s: Any, rows: npt.NDArray[np.int64], span: float) -> Array:
    """Rates in the route's bins without smoothing, an unrecorded unit's rate being its mean in
    that bin over the trials it records, units x rows x bins."""
    cut = s.trials["t_go"][rows] - span
    counts = analysis_set.base_counts(s, rows, cut, round(span / BASE_BIN_S), BASE_BIN_S)
    present = analysis_set.recording(s, rows)
    rates: Array = coarsen(counts, round(SETTINGS.bin_s / BASE_BIN_S)).astype(float)
    rates /= SETTINGS.bin_s
    for u in np.flatnonzero(~present.all(axis=1)):
        mine = present[u]
        rates[u, ~mine] = rates[u, mine].mean(axis=0) if mine.any() else 0.0
    return rates


def mouse_sequences(job: tuple[str, str]) -> dict[str, Any]:
    """One session's fit-half and test-half sequences, with its counts."""
    dataset, sid = job
    st = SETTINGS
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    sample, delay = d399.SPANS[dataset]
    span = sample + delay
    rows, _ = d399.ROWS[dataset](s)
    out: dict[str, Any] = {"dataset": dataset, "session": sid,
                           "subject": s.sidecar.subject_id, "units": len(s.units["unit_id"]),
                           "undisturbed": int(rows.size)}  # fmt: skip
    if rows.size < 20:
        return out | {"failure": "fewer than 20 undisturbed trials"}
    inst = reading.instrument(s, rows, dataset=dataset, span_s=span)
    if isinstance(inst, str):
        return out | {"failure": inst}
    rates, side = _plain_rates(s, rows, span), inst.side
    rec_rows: npt.NDArray[np.int64] = np.zeros(0, dtype=np.int64)
    off: Array = np.zeros(0)
    if dataset == inagaki2019.DATASET:
        aset = analysis_set.build(s)
        fit_rows = aset.rows["fit half"]
        if fit_rows.size:
            rec_rows = np.arange(rows.size, rows.size + fit_rows.size, dtype=np.int64)
            off = (aset.off_s[fit_rows] - (s.trials["t_go"][fit_rows] - span)).astype(float)
            sx = np.where(s.trials["lick_side_instructed"][fit_rows] == "right", 1, -1)
            rates = np.concatenate([rates, _plain_rates(s, fit_rows, span)], axis=1)
            side = np.concatenate([side, sx.astype(np.int8)])
    got = projection._project(rates, side, inst.train, inst.window, inst.end)
    if isinstance(got, str):
        return out | {"failure": got}
    z = got[1]
    starts = inst.starts
    wait = (starts >= sample + d399.SETTLE_S - 1e-9) & (starts + st.bin_s <= span + 1e-9)
    inside = starts + st.bin_s <= span + 1e-9
    seed = reading.seed_of(dataset, sid, "d399 halves") % 2**32
    halves = d399._halves(inst.others, side, seed)
    rec_halves = d399._halves(rec_rows, side, seed + 1) if rec_rows.size else [[], []]
    off_of = dict(zip(rec_rows.tolist(), off.tolist(), strict=True))
    for name, drift_rows, rr in zip(("fit", "test"), halves, rec_halves, strict=True):
        seqs = [np.asarray(z[int(r), wait], dtype=np.float64) for r in drift_rows]
        seqs += [np.asarray(z[int(r), inside & (starts >= off_of[int(r)] - 1e-9)], dtype=np.float64)
                 for r in rr]  # fmt: skip
        out[name] = [q for q in seqs if q.size >= 2]
    return out


def mouse_session(job: tuple[str, str]) -> dict[str, Any]:
    torch.set_num_threads(1)
    got = mouse_sequences(job)
    if "failure" in got:
        return got
    space = dpm.mouse_space(SETTINGS.bin_s)
    fit_s, test_s = got.pop("fit"), got.pop("test")
    return got | {"fit_sequences": len(fit_s), "test_sequences": len(test_s),
                  "registered": dpm.compare(fit_s, test_s, space),
                  "swapped": dpm.compare(test_s, fit_s, space)}  # fmt: skip


def _jobs() -> list[tuple[str, str]]:
    return [(d, sid) for d in d399.SPANS for sid in d399.sessions(d)]


def mouse() -> int:
    t0 = time.time()
    with Pool(WORKERS) as pool:
        recs = pool.map(mouse_session, _jobs(), chunksize=1)
    _write("param_mouse.json.gz", {"sessions": recs}, t0)
    return 0


def mouse_pooled() -> int:
    t0 = time.time()
    with Pool(WORKERS) as pool:
        got = pool.map(mouse_sequences, _jobs(), chunksize=1)
    torch.set_num_threads(WORKERS)
    space = dpm.mouse_space(SETTINGS.bin_s)
    out: dict[str, Any] = {}
    for dataset in d399.SPANS:
        mine = [g for g in got if g["dataset"] == dataset and "failure" not in g]
        res = dpm.compare_pooled([g["fit"] for g in mine], [g["test"] for g in mine], space)
        res["session_ids"] = [g["session"] for g in mine]
        res["left_out"] = [{k: g[k] for k in ("session", "failure")} for g in got
                           if g["dataset"] == dataset and "failure" in g]  # fmt: skip
        out[dataset] = res
        print(dataset, res["call"], round(time.time() - t0), "s", flush=True)
    _write("param_mouse_pooled.json.gz", {"datasets": out}, t0)
    return 0


# --- the fly -------------------------------------------------------------------------------------


def _readers() -> tuple[Any, Any, Any, Any]:
    fh, inv, bt, s4 = (d399._script(n) for n in ("fly_hold_drive", "scout_mussellspires2024",
                                                 "scout_mussellspires2024_bouts",
                                                 "scout_mussellspires2024_step4"))  # fmt: skip
    return fh, inv, bt, s4


def moments(r: dict[str, Any], bouts: list[dict[str, Any]], jumps: list[dict[str, Any]], *,
            walking: bool, jump_s: float) -> dict[str, Any]:  # fmt: skip
    """Item 3's moments: closed loop, readable, every column present, with the goal of the last
    bout that ended before each moment, cut into runs that share one goal."""
    t = r["t"]
    ok = r["readable"] & np.isfinite(r["columns"]).all(axis=1)
    for j in jumps:
        ok &= ~((t >= j["onset"]) & (t < j["onset"] + jump_s))
    if walking:
        ok &= r["walking_frames"]
    ends = np.array([b["end_s"] for b in bouts], dtype=float)
    goals = np.array([b["goal_bar_deg"] for b in bouts], dtype=float)
    by_end = np.argsort(ends)
    k = np.searchsorted(ends[by_end], t, side="right") - 1
    src = np.where(k >= 0, by_end[np.clip(k, 0, None)], -1)
    goal = np.where(src >= 0, goals[np.clip(src, 0, None)], np.nan)
    no_goal = ok & (src >= 0) & ~np.isfinite(goal)
    excluded = {"no bout before": int((ok & (src < 0)).sum()),
                "bout before has no goal": int(no_goal.sum())}  # fmt: skip
    use = ok & np.isfinite(goal)
    s4 = _readers()[3]
    runs = [g for g in s4.runs_of(use, src) if g.size >= 2]
    return {"runs": runs, "goal": goal, "excluded": excluded, "closed_loop_readable": int(ok.sum())}


def fly_recording(job: tuple[str, dict[str, str]]) -> dict[str, Any]:
    """One recording's sequences under item 3, with and without walking required, and counts."""
    root_s, row = job
    fh, inv, bt, s4 = _readers()
    root = Path(root_s)
    r = fh.load(root, row)
    folder = root / s4.FOLDER[row["genotype"]] / row["genotype"]
    abf = inv.table(folder / f"{row['recording']}_abf.h5")
    t, bar = r["t"], r["bar"]
    bouts = bt.bouts(abf, (float(t[0]), float(t[-1])))
    jumps = s4.jumps_of(r)
    front = (bar > -135) & (bar < 135) & (r["walking"] > 1) & r["readable"]
    offset = s4.cmean(s4.wrap(r["phase"][front] - bar[front]))
    out: dict[str, Any] = {"state": "EPG" if row["genotype"] == fh.STATES["EPG"] else "FC2",
                           "fly": row["fly"], "recording": row["recording"],
                           "dt": float(r["dt"]), "bouts": len(bouts)}  # fmt: skip
    for key, walking in (("all", False), ("walking", True)):
        m = moments(r, bouts, jumps, walking=walking, jump_s=fh.JUMP_S)
        phi = s4.wrap(r["phase"] - offset - m["goal"])
        seqs = [np.asarray(phi[g], dtype=np.float64) for g in m["runs"]]
        out[key] = {"moments": int(sum(q.size for q in seqs)), "sequences": len(seqs),
                    "excluded": m["excluded"], "closed_loop_readable": m["closed_loop_readable"],
                    "fit": seqs[::2], "test": seqs[1::2]}  # fmt: skip
    return out


def _fly_rows(root: str) -> list[dict[str, str]]:
    fh = _readers()[0]
    return [r for r in fh.rows_of(Path(root), FOLDER) if r["genotype"] in fh.STATES.values()]


def _counts(recs: list[dict[str, Any]], key: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for state in ("EPG", "FC2"):
        mine = [r for r in recs if r["state"] == state]
        used = [r for r in mine if r[key]["sequences"]]
        excl: Counter[str] = Counter()
        for r in mine:
            excl.update(r[key]["excluded"])
        out[state] = {"moments": sum(r[key]["moments"] for r in mine),
                      "sequences": sum(r[key]["sequences"] for r in mine),
                      "recordings": len(used), "recordings_read": len(mine),
                      "flies": len({r["fly"] for r in used}), "excluded_moments": dict(excl),
                      "closed_loop_readable": sum(r[key]["closed_loop_readable"] for r in mine),
                      "median_dt": float(np.median([r["dt"] for r in mine]))}  # fmt: skip
    return out


def fly_count(root: str) -> int:
    t0 = time.time()
    with Pool(WORKERS) as pool:
        recs = pool.map(fly_recording, [(root, r) for r in _fly_rows(root)], chunksize=1)
    rec = {"decision": "D-421 item 3", "every_closed_loop_moment": _counts(recs, "all"),
           "walking_also_required": _counts(recs, "walking"),
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "param_fly_count.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec, indent=1), flush=True)
    return 0


def _fly_alone(job: tuple[dict[str, Any], float]) -> dict[str, Any]:
    torch.set_num_threads(1)
    r, dt = job
    a = r["all"]
    base = {k: r[k] for k in ("state", "fly", "recording", "dt")}
    if len(a["fit"]) < 2 or len(a["test"]) < 2:
        return base | {"failure": "fewer than two sequences in a half"}
    return base | {"registered": dpm.compare(a["fit"], a["test"], dpm.fly_space(dt))}


def fly(root: str) -> int:
    t0 = time.time()
    with Pool(WORKERS) as pool:
        recs = pool.map(fly_recording, [(root, r) for r in _fly_rows(root)], chunksize=1)
        alone = pool.map(_fly_alone, [(r, r["dt"]) for r in recs], chunksize=1)
    torch.set_num_threads(WORKERS)
    out: dict[str, Any] = {"counts": _counts(recs, "all"), "recordings": alone}
    for state in ("EPG", "FC2"):
        mine = [r for r in recs if r["state"] == state]
        space = dpm.fly_space(float(np.median([r["dt"] for r in mine])))
        fit_s = [q for r in mine for q in r["all"]["fit"]]
        test_s = [q for r in mine for q in r["all"]["test"]]
        out[state] = {"registered": dpm.compare(fit_s, test_s, space),
                      "swapped": dpm.compare(test_s, fit_s, space)}  # fmt: skip
        print(state, out[state]["registered"]["call"], round(time.time() - t0), "s", flush=True)
    _write("param_fly.json.gz", out, t0)
    return 0


# --- records -------------------------------------------------------------------------------------


def _write(name: str, body: dict[str, Any], t0: float) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"decision": "D-421", **body, "seconds": round(time.time() - t0, 1)}
    with gzip.open(OUT / name, "wt", encoding="utf-8") as fh:
        json.dump(rec, fh, default=float)
    print(name, "done", rec["seconds"], "s", flush=True)


def timing() -> int:
    for d in d399.SPANS:
        sid = d399.sessions(d)[0]
        t0 = time.time()
        rec = mouse_session((d, sid))
        call = rec.get("registered", {}).get("call", rec.get("failure"))
        print(d, sid, round(time.time() - t0, 1), "s", call, flush=True)
    return 0


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    plain = {"mouse": mouse, "mouse-pooled": mouse_pooled, "time": timing}
    rooted = {"fly-count": fly_count, "fly": fly}
    if len(argv) == 2 and cmd in plain:
        return plain[cmd]()
    if len(argv) == 3 and cmd in rooted:
        return rooted[cmd](argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
