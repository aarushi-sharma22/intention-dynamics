"""D-415's refit on read data, run only if the mouse's bars pass (D-418 item 1, D-419 item 4,
`prereg/bio_dynamics_law.md`).

    uv run python scripts/bio/dynamics_fit_eiv.py gate                 # whether the bars passed
    uv run python scripts/bio/dynamics_fit_eiv.py time                 # one session of each
    uv run python scripts/bio/dynamics_fit_eiv.py mouse                # every mouse session
    uv run python scripts/bio/dynamics_fit_eiv.py fly SHARED_DATA_ROOT # every fly recording
    uv run python scripts/bio/dynamics_fit_eiv.py summary              # counts by dataset

The sessions, recordings, trials and halves are D-399 item c's (`dynamics_fit.py`), and nothing
held out is opened. Each curve is fitted the two ways of D-415 as the twins were
(`intention.bio.dynamics_eiv`), and a stable point is called under D-418 item 3, as D-419 item 3
applies it to the read-data fits.

Mouse. In each of 20 draws the session's units are split at random into two halves, each half
projected on its own coding direction from the instrument's training trials and rescaled so the
wait's end sits at -1 and +1, the position read from one half and the step from the other. Two
steps back, the whole projection gives the step and its two-step prediction the position. The
projection is the twins' readout, in place of the tuned decode D-399 read with, so that the read
data are fitted as the bars were judged. Inagaki's fit-half silenced trials add their pairs from
light off as in D-399.

Fly. The 16 columns are split at random into two halves in each of 20 draws, each half's phase
read by the least-squares fit of a constant and a cosine at its columns' angles and moved into
the bar's frame by its own phase-to-bar offset. The goal is the bar's circular mean over the
walking samples of the bout before the stretch, never of the stretch's own bout (D-415 item 3).
Stretches are cut where the bout changes, a stretch whose bout has no bout before it, or whose
bout before has no goal, is excluded and counted, and so is a recording left with no stretch.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399

from intention.bio import dynamics_eiv as eiv
from intention.bio.data import inagaki2019
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import SETTINGS, _rates
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection

OUT = d399.OUT
BARS = OUT / "planted_eiv.json"
WORKERS = 3
Array = npt.NDArray[np.float64]


def gate() -> bool:
    """Whether the planted run's mouse bars passed (D-418 item 1)."""
    if not BARS.exists():
        return False
    return bool(json.loads(BARS.read_text(encoding="utf-8"))["bars"]["passes"])


def _session_rates(s: Any, rows: npt.NDArray[np.int64], span: float) -> Array:
    """Route A's rates of ``rows`` as the instrument computes them, units x rows x bins."""
    cut = s.trials["t_go"][rows] - span
    counts = analysis_set.base_counts(s, rows, cut, round(span / BASE_BIN_S), BASE_BIN_S)
    rates, _ = _rates(counts, analysis_set.recording(s, rows), SETTINGS)
    return rates


def mouse_session(job: tuple[str, str]) -> dict[str, Any]:
    """One session's split-half and two-steps-back curves, fit half and test half."""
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
    rates, side = _session_rates(s, rows, span), inst.side
    recovery_rows: npt.NDArray[np.int64] = np.zeros(0, dtype=np.int64)
    off: Array = np.zeros(0)
    if dataset == inagaki2019.DATASET:
        aset = analysis_set.build(s)
        fit_rows = aset.rows["fit half"]
        if fit_rows.size:
            recovery_rows = np.arange(rows.size, rows.size + fit_rows.size, dtype=np.int64)
            off = (aset.off_s[fit_rows] - (s.trials["t_go"][fit_rows] - span)).astype(float)
            sx = np.where(s.trials["lick_side_instructed"][fit_rows] == "right", 1, -1)
            rates = np.concatenate([rates, _session_rates(s, fit_rows, span)], axis=1)
            side = np.concatenate([side, sx.astype(np.int8)])
    starts = inst.starts
    wait = (starts >= sample + d399.SETTLE_S - 1e-9) & (starts + st.bin_s <= span + 1e-9)
    seed = reading.seed_of(dataset, sid, "d399 halves") % 2**32
    halves = d399._halves(inst.others, side, seed)
    rec_halves = d399._halves(recovery_rows, side, seed + 1) if recovery_rows.size else [[], []]
    off_of = dict(zip(recovery_rows.tolist(), off.tolist(), strict=True))
    whole = projection._project(rates, side, inst.train, inst.window, inst.end)
    if isinstance(whole, str):
        return out | {"failure": whole}
    zp = whole[1]
    split_rng = np.random.default_rng(reading.seed_of(dataset, sid, "d415 units") % 2**32)
    projected = []
    for _ in range(eiv.DRAWS):
        perm = split_rng.permutation(rates.shape[0])
        a, b = perm[: perm.size // 2], perm[perm.size // 2 :]
        pa = projection._project(rates[a], side, inst.train, inst.window, inst.end)
        pb = projection._project(rates[b], side, inst.train, inst.window, inst.end)
        if not isinstance(pa, str) and not isinstance(pb, str):
            projected.append((pa[1], pb[1]))
    out |= {"drift_trials": int(inst.others.size), "recovery_trials": int(recovery_rows.size),
            "training": int(inst.train.size), "split_draws": len(projected)}  # fmt: skip
    for name, drift_rows, rec_rows in zip(("fit", "test"), halves, rec_halves, strict=True):
        rec = {int(r): off_of[int(r)] for r in rec_rows}
        pairs: list[eiv.Draw] = []
        for za, zb in projected:
            pr = eiv._pairs(za, zb, drift_rows, wait, rec, starts=starts, bin_s=st.bin_s, go=span)
            pairs.append((pr[0], pr[1], pr[3]))
        out[f"split_{name}"] = eiv.curve(pairs, st) if pairs else {"failure": "no split draw"}
        now, step, earlier, trial = eiv._pairs(
            zp, zp, drift_rows, wait, rec, starts=starts, bin_s=st.bin_s, go=span, lag=eiv.LAG
        )
        out[f"lagged_{name}"] = (
            eiv.curve([(eiv._predicted(now, earlier, st), step, trial)], st)
            if now.size >= st.min_pairs
            else {"failure": "too few pairs"}
        )
    return out


def mouse() -> int:
    if not gate():
        raise SystemExit("the mouse's bars did not pass, so the refit does not run (D-419 item 4)")
    t0 = time.time()
    jobs = [(d, sid) for d in d399.SPANS for sid in d399.sessions(d)]
    print(len(jobs), "sessions", flush=True)
    with Pool(WORKERS) as pool:
        recs = pool.map(mouse_session, jobs, chunksize=1)
    _write("refit_mouse.json.gz", {"sessions": recs}, t0)
    return 0


# --- the fly -----------------------------------------------------------------------------------


def _stretches(t: Array, ok: npt.NDArray[np.bool_], bouts: list[dict[str, Any]]
               ) -> tuple[list[tuple[npt.NDArray[np.int64], float]], Counter[str]]:  # fmt: skip
    """Runs of usable frames inside one bout each, with the goal of the bout before, and the
    count of runs excluded for want of one."""
    label = np.full(t.size, -1)
    for k, b in enumerate(bouts):
        label[(t > b["start_s"]) & (t < b["end_s"])] = k
    s4 = d399._script("scout_mussellspires2024_step4")
    kept: list[tuple[npt.NDArray[np.int64], float]] = []
    dropped: Counter[str] = Counter()
    for g in s4.runs_of(ok & (label >= 0), label):
        if g.size < 2 + eiv.LAG:
            continue
        start = float(bouts[int(label[g[0]])]["start_s"])
        before = [b for b in bouts if b["end_s"] <= start + 1e-9]
        if not before:
            dropped["no bout before"] += 1
            continue
        goal = float(max(before, key=lambda b: b["end_s"])["goal_bar_deg"])
        if not np.isfinite(goal):
            dropped["bout before has no goal"] += 1
            continue
        kept.append((g, goal))
    return kept, dropped


def fly_recording(job: tuple[str, dict[str, str]]) -> dict[str, Any]:
    """One recording's split-half and two-steps-back curves, fit half and test half."""
    root_s, row = job
    fh, inv, bt, s4 = (d399._script(n) for n in ("fly_hold_drive", "scout_mussellspires2024",
                                                 "scout_mussellspires2024_bouts",
                                                 "scout_mussellspires2024_step4"))  # fmt: skip
    root = Path(root_s)
    r = fh.load(root, row)
    folder = root / s4.FOLDER[row["genotype"]] / row["genotype"]
    abf = inv.table(folder / f"{row['recording']}_abf.h5")
    t, bar, dt = r["t"], r["bar"], float(r["dt"])
    ok = r["readable"] & r["walking_frames"] & np.isfinite(r["columns"]).all(axis=1)
    for j in s4.jumps_of(r):
        ok &= ~((t >= j["onset"]) & (t < j["onset"] + fh.JUMP_S + 2.0))
    bouts = sorted(bt.bouts(abf, (float(t[0]), float(t[-1]))), key=lambda b: b["start_s"])
    kept, dropped = _stretches(t, ok, bouts)
    out: dict[str, Any] = {"state": "EPG" if row["genotype"] == fh.STATES["EPG"] else "FC2",
                           "fly": row["fly"], "recording": row["recording"], "dt": dt,
                           "stretches": len(kept), "excluded": dict(dropped)}  # fmt: skip
    if not kept:
        return out | {"failure": "no stretch with a bout before it"}
    front = (bar > -135) & (bar < 135) & (r["walking"] > 1) & r["readable"]

    def in_goal_frame(phase: Array) -> Array:
        offset = s4.cmean(s4.wrap(phase[front] - bar[front]))
        moved: Array = s4.wrap(phase - offset)
        return moved

    goal = np.full(t.size, np.nan)
    for g, gl in kept:
        goal[g] = gl
    phi = s4.wrap(in_goal_frame(r["phase"]) - goal)
    cols = np.rad2deg(s4.ANG)
    rng = np.random.default_rng(fh.seed(row["recording"], "d415 columns"))
    halves = []
    for _ in range(eiv.DRAWS):
        perm = rng.permutation(cols.size)
        a, b = perm[: cols.size // 2], perm[cols.size // 2 :]
        pa = s4.wrap(in_goal_frame(eiv._phase(r["columns"][:, a], cols[a])) - goal)
        pb = s4.wrap(in_goal_frame(eiv._phase(r["columns"][:, b], cols[b])) - goal)
        halves.append((pa, pb))
    for name, part in (("fit", kept[::2]), ("test", kept[1::2])):
        if not part:
            out[f"split_{name}"] = out[f"lagged_{name}"] = {"failure": "no stretch"}
            continue
        ids = np.concatenate([np.full(g.size - 1, k, dtype=np.int64) for k, (g, _) in
                              enumerate(part)])  # fmt: skip
        nows = [np.concatenate([pa[g[:-1]] for g, _ in part]) for pa, _ in halves]
        steps = [np.concatenate([s4.wrap(pb[g[1:]] - pb[g[:-1]]) for g, _ in part])
                 for _, pb in halves]  # fmt: skip
        out[f"split_{name}"] = eiv.fly_curve(nows, steps, [ids] * len(nows), dt)
        lag = eiv.LAG
        earlier = np.concatenate([phi[g[: -1 - lag]] for g, _ in part])
        cur = np.concatenate([phi[g[lag:-1]] for g, _ in part])
        step = np.concatenate([s4.wrap(phi[g[lag + 1 :]] - phi[g[lag:-1]]) for g, _ in part])
        lag_ids = np.concatenate([np.full(g.size - 1 - lag, k, dtype=np.int64) for k, (g, _) in
                                  enumerate(part)])  # fmt: skip
        out[f"lagged_{name}"] = eiv.fly_curve(
            [eiv._fly_predicted(cur, earlier)], [step], [lag_ids], dt
        )
    return out


def fly(root: str) -> int:
    if not gate():
        raise SystemExit("the mouse's bars did not pass, so the refit does not run (D-419 item 4)")
    t0 = time.time()
    fh = d399._script("fly_hold_drive")
    rows = [r for r in fh.rows_of(Path(root), "EPG_FC2_imaging") if r["genotype"] in
            fh.STATES.values()]  # fmt: skip
    with Pool(WORKERS) as pool:
        recs = pool.map(fly_recording, [(root, r) for r in rows], chunksize=1)
    _write("refit_fly.json.gz", {"recordings": recs}, t0)
    return 0


def _write(name: str, body: dict[str, Any], t0: float) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"decision": "D-415, D-418 item 3, D-419 items 3 and 4", **body,
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    with gzip.open(OUT / name, "wt", encoding="utf-8") as fh:
        json.dump(rec, fh, default=float)
    print(name, "done", rec["seconds"], "s", flush=True)


def counts(recs: list[dict[str, Any]], group: str) -> dict[str, Any]:
    """Each group's count of fits by the number of stable points called, per method and half."""
    out: dict[str, Any] = {}
    for g in sorted({str(r[group]) for r in recs}):
        mine = [r for r in recs if str(r[group]) == g]
        row: dict[str, Any] = {"records": len(mine),
                               "failed": sum("failure" in r for r in mine)}  # fmt: skip
        for key in ("split_fit", "split_test", "lagged_fit", "lagged_test"):
            fits = [r[key] for r in mine if key in r and "failure" not in r[key]]
            row[key] = dict(sorted(Counter(len(f["stable"]) for f in fits).items()))
            row[key + "_crossings"] = dict(sorted(Counter(len(f["crossings"]) for f in fits)
                                                  .items()))  # fmt: skip
        out[g] = row
    return out


def summary() -> int:
    rec: dict[str, Any] = {"decision": "D-415, D-419 item 4", "bars_passed": gate()}
    for name, key, group in (("mouse", "sessions", "dataset"), ("fly", "recordings", "state")):
        path = OUT / f"refit_{name}.json.gz"
        if path.exists():
            with gzip.open(path, "rt", encoding="utf-8") as fh:
                recs = json.load(fh)[key]
            rec[name] = counts(recs, group)
            if name == "fly":
                excl: Counter[str] = Counter()
                for r in recs:
                    excl.update(r.get("excluded", {}))
                rec["fly_excluded_stretches"] = dict(excl)
                rec["fly_recordings_without_stretch"] = sum(
                    r.get("failure") == "no stretch with a bout before it" for r in recs
                )
    (OUT / "refit_summary.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec, indent=1), flush=True)
    return 0


def timing() -> int:
    for d in d399.SPANS:
        sid = d399.sessions(d)[0]
        t0 = time.time()
        rec = mouse_session((d, sid))
        print(d, sid, round(time.time() - t0, 1), "s", rec.get("failure", ""), flush=True)
    return 0


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if len(argv) == 2 and cmd == "gate":
        print("mouse bars passed:", gate(), flush=True)
        return 0
    plain = {"time": timing, "mouse": mouse, "summary": summary}
    if len(argv) == 2 and cmd in plain:
        return plain[cmd]()
    if len(argv) == 3 and cmd == "fly":
        return fly(argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
