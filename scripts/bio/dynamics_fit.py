"""D-399 item c: the wait-period drift fitted on read data (`prereg/bio_dynamics_law.md`).

    uv run python scripts/bio/dynamics_fit.py time   # one session of each, for the estimate
    uv run python scripts/bio/dynamics_fit.py mouse  # every mouse session
    uv run python scripts/bio/dynamics_fit.py fly SHARED_DATA_ROOT

Mouse. Each session's undisturbed trials are read along the dataset's fitted axis, the tuned
decode of `reading.instrument` that the earlier fits used, its training half drawn by the session's
own seed. The drift is fitted the field's way, `projection.fit_on_positions`, over the wait from
0.2 s after the cue's end to the go cue, as the planted twins of item b fit it. The drift trials,
the undisturbed trials outside the training half, are split at random by side into a fit half and
a test half, and the curve is fitted on each. In Inagaki's fixed-delay task the fit half's
silenced trials, already read for the Phase 1 fit, add their pairs from light off to the go cue,
split the same way. 000363 and Chen add none: Chen's fit half stays closed (D-391 item 1), and
000363's early light is not read further until its condition is known (D-401 item 3), while its
late light ends at the go cue and leaves no pairs after it. No held-out, reserve or score-half
trial is opened: the loaders lock them, and the rows read here are the ones the earlier fits read.

Fly. Each EPG and FC2 recording of Mussells Pires 2024's bar-jump set, every fly read already
(D-381), gives the bump's phase less the behaviourally defined goal: the phase moved into the bar's
frame by the recording's phase-to-bar offset, less the circular mean of the bar's position over
the walking samples of the bout the frame falls in, the authors' bouts as the scout rebuilt them.
Frames count when the bump is readable, the fly walks, and no jump's open loop or the 2 s after it
is running. Runs of such frames are the fly's trials, split alternately into a fit half and a test
half, and the drift is fitted against phase as the planted fly twins fit it.
"""

from __future__ import annotations

import gzip
import importlib
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio import dynamics as dyn
from intention.bio.data import chen2021, inagaki2019, map2024
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import projection

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "dynamics"
WORKERS = 3
SETTLE_S = dyn.SETTLE_S
#: Each dataset's sample and delay, sample onset to the go cue.
SPANS = {
    inagaki2019.DATASET: (analysis_set.SAMPLE_S, analysis_set.DELAY_S),
    map2024.DATASET: (reading.MAP_SAMPLE_S, reading.MAP_DELAY_S),
    chen2021.DATASET: (reading.CHEN_SAMPLE_S, reading.CHEN_DELAY_S),
}
ROWS = {
    inagaki2019.DATASET: reading.inagaki_rows,
    map2024.DATASET: reading.map_rows,
    chen2021.DATASET: reading.chen_rows,
}


def _halves(rows: npt.NDArray[np.int64], side: npt.NDArray[np.int8], seed: int) -> list[Any]:
    """``rows`` split at random into two halves by side."""
    rng = np.random.default_rng(seed)
    a, b = [], []
    for s in (1, -1):
        mine = rng.permutation(rows[side[rows] == s])
        a += mine[::2].tolist()
        b += mine[1::2].tolist()
    return [np.sort(np.asarray(a, dtype=np.int64)), np.sort(np.asarray(b, dtype=np.int64))]


def _curve(fit: projection.Fit) -> dict[str, Any]:
    if not fit.ok:
        return {"failure": fit.failure}
    return dyn._width_and_slope(fit) | {"pairs": int(fit.pairs.sum()), "lo": fit.lo, "hi": fit.hi}


def mouse_session(job: tuple[str, str]) -> dict[str, Any]:
    """One session's two curves, fit half and test half, with its counts."""
    dataset, sid = job
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    sample, delay = SPANS[dataset]
    span = sample + delay
    rows, _ = ROWS[dataset](s)
    out: dict[str, Any] = {"dataset": dataset, "session": sid,
                           "subject": s.sidecar.subject_id, "units": len(s.units["unit_id"]),
                           "undisturbed": int(rows.size)}  # fmt: skip
    if rows.size < 20:
        return out | {"failure": "fewer than 20 undisturbed trials"}
    inst = reading.instrument(s, rows, dataset=dataset, span_s=span)
    if isinstance(inst, str):
        return out | {"failure": inst}
    z, side = inst.ml, inst.side
    recovery_rows: npt.NDArray[np.int64] = np.zeros(0, dtype=np.int64)
    off: npt.NDArray[np.float64] = np.zeros(0)
    if dataset == inagaki2019.DATASET:
        aset = analysis_set.build(s)
        fit_rows = aset.rows["fit half"]
        if fit_rows.size:
            cut = s.trials["t_go"][fit_rows] - span
            zx, _ = inst.decode(s, fit_rows)
            sx = np.where(s.trials["lick_side_instructed"][fit_rows] == "right", 1, -1)
            recovery_rows = np.arange(z.shape[0], z.shape[0] + fit_rows.size, dtype=np.int64)
            off = (aset.off_s[fit_rows] - cut).astype(float)
            z = np.vstack([z, zx])
            side = np.concatenate([side, sx.astype(np.int8)])
    starts = inst.starts
    wait = (starts >= sample + SETTLE_S - 1e-9) & (starts + SETTINGS.bin_s <= span + 1e-9)
    seed = reading.seed_of(dataset, sid, "d399 halves") % 2**32
    halves = _halves(inst.others, side, seed)
    rec_halves = _halves(recovery_rows, side, seed + 1) if recovery_rows.size else [[], []]
    out |= {"drift_trials": int(inst.others.size), "recovery_trials": int(recovery_rows.size),
            "training": int(inst.train.size)}  # fmt: skip
    off_of = dict(zip(recovery_rows.tolist(), off.tolist(), strict=True))
    for name, drift_rows, rec in zip(("fit", "test"), halves, rec_halves, strict=True):
        fit = projection.fit_on_positions(
            z, side, settings=SETTINGS, train=inst.train, drift_trials=drift_rows, window=wait,
            starts=starts, go=span, recovery={int(r): off_of[int(r)] for r in rec},
        )  # fmt: skip
        out[name] = _curve(fit)
    return out


def sessions(dataset: str) -> list[str]:
    return sorted(p.stem for p in (PROCESSED_ROOT / dataset).glob("*.npz"))


def mouse() -> int:
    t0 = time.time()
    jobs = [(d, sid) for d in SPANS for sid in sessions(d)]
    print(len(jobs), "sessions", flush=True)
    with Pool(WORKERS) as pool:
        recs = pool.map(mouse_session, jobs, chunksize=1)
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "fit_mouse.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"decision": "D-399 item c", "seconds": round(time.time() - t0, 1),
                   "sessions": recs}, fh, default=float)  # fmt: skip
    print("done", round(time.time() - t0), "s", flush=True)
    return 0


# --- the fly ---------------------------------------------------------------------------------


def _script(name: str) -> Any:
    """A sibling script's module, the fly readers, loaded at run time."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    return importlib.import_module(name)


def fly_recording(job: tuple[str, dict[str, str]]) -> dict[str, Any]:
    """One recording's phase less the goal, its runs of usable frames, and the two curves."""
    root_s, row = job
    fh, inv, bt, s4 = (_script(n) for n in ("fly_hold_drive", "scout_mussellspires2024",
                                            "scout_mussellspires2024_bouts",
                                            "scout_mussellspires2024_step4"))  # fmt: skip

    root = Path(root_s)
    r = fh.load(root, row)
    folder = root / s4.FOLDER[row["genotype"]] / row["genotype"]
    abf = inv.table(folder / f"{row['recording']}_abf.h5")
    t = r["t"]
    goal = np.full(t.size, np.nan)
    for b in bt.bouts(abf, (float(t[0]), float(t[-1]))):
        goal[(t > b["start_s"]) & (t < b["end_s"])] = b["goal_bar_deg"]
    # the phase-to-bar offset by the code's rule, on the phase used here (EPG's Fourier phase)
    bar = r["bar"]
    oi = (bar > -135) & (bar < 135) & (r["walking"] > 1) & r["readable"]
    offset = s4.cmean(s4.wrap(r["phase"][oi] - bar[oi]))
    phi = s4.wrap(r["phase"] - offset - goal)
    ok = r["readable"] & r["walking_frames"] & np.isfinite(phi)
    for j in s4.jumps_of(r):
        ok &= ~((t >= j["onset"]) & (t < j["onset"] + fh.JUMP_S + 2.0))
    runs = [np.arange(a, b) for a, b in inv.runs(ok) if b - a >= 2]
    out: dict[str, Any] = {"state": "EPG" if row["genotype"] == fh.STATES["EPG"] else "FC2",
                           "fly": row["fly"], "recording": row["recording"],
                           "dt": float(r["dt"]), "frames": int(ok.sum()),
                           "runs": len(runs)}  # fmt: skip
    for name, part in (("fit", runs[::2]), ("test", runs[1::2])):
        now = np.concatenate([phi[g[:-1]] for g in part]) if part else np.zeros(0)
        nxt = np.concatenate([phi[g[1:]] for g in part]) if part else np.zeros(0)
        out[name] = dyn.fly_pairs_fit(now, nxt, float(r["dt"]))
    return out


def fly(root: str) -> int:
    t0 = time.time()
    fh = _script("fly_hold_drive")

    folder = "EPG_FC2_imaging"
    rows = [r for r in fh.rows_of(Path(root), folder) if r["genotype"] in fh.STATES.values()]
    with Pool(WORKERS) as pool:
        recs = pool.map(fly_recording, [(root, r) for r in rows], chunksize=1)
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "fit_fly.json.gz", "wt", encoding="utf-8") as fh_out:
        json.dump({"decision": "D-399 item c", "seconds": round(time.time() - t0, 1),
                   "recordings": recs}, fh_out, default=float)  # fmt: skip
    print("done", round(time.time() - t0), "s", flush=True)
    return 0


def timing() -> int:
    for d in SPANS:
        sid = sessions(d)[0]
        t0 = time.time()
        rec = mouse_session((d, sid))
        print(d, sid, round(time.time() - t0, 1), "s", rec.get("failure", ""), flush=True)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "time":
        return timing()
    if len(argv) == 2 and argv[1] == "mouse":
        return mouse()
    if len(argv) == 3 and argv[1] == "fly":
        return fly(argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
