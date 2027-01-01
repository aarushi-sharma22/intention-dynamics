"""The forward model's bars on planted flies (docs/forward_model_spec.md section 6, D-437 item 3).

    uv run python scripts/bio/forward_bars_fly.py layout DATA_RAW  # trials, r^2 and first frames
    uv run python scripts/bio/forward_bars_fly.py time             # a few twins of each dataset
    uv run python scripts/bio/forward_bars_fly.py bars             # 100 twins a setting

Mussells Pires 2024, the goal cells and the compass cells apart: a trial is an undisturbed stretch
of readable walking frames inside one bout, as D-418's refit cut them, from its first frame for up
to 5 s. The angle is the bump's phase less the goal of the bout before. Kim 2017's bump shifting,
13 flies read under D-273: a trial is the dark after one light, from 1 s after it ends, and the
angle is the bump's phase less the lit site. The radius is the bump's amplitude in both.

The layout keeps each trial's length, each recording's r^2 and the first frame's spread. It looks at
no later frame's spread.
"""

from __future__ import annotations

import json
import sys
import time
import zipfile
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import dynamics_fit_eiv as d415
from forward_bars import BATCH, KT, MORE, OUT, RESAMPLES, TWINS, WORKERS, score

from intention.bio import forward_fit as ff
from intention.bio import forward_ring as fr

Array = npt.NDArray[np.float64]
WAIT_S = 5.0
KIM_SKIP_S = 1.0
#: The noise on record, degrees a root second: D-267 for the compass cells, D-266 for the goal
#: cells and D-273 for Kim 2017's bump shifting.
NOISE_DEG = {"mussells_epg": 26.9, "mussells_fc2": 11.5, "kim2017": 17.0}
MUSSELLS = "mussellspires2024_scout/zenodo_10145317/extracted/shared_data"
KIM = "kim2017_scout/processed_2026-11-26"


def mussells(root: Path, row: dict[str, str]) -> dict[str, Any] | None:
    """One recording's stretches as trials x frames of angle and amplitude."""
    fh, inv, bt, s4 = (
        d399._script(n)
        for n in (
            "fly_hold_drive",
            "scout_mussellspires2024",
            "scout_mussellspires2024_bouts",
            "scout_mussellspires2024_step4",
        )
    )
    r = fh.load(root, row)
    folder = root / s4.FOLDER[row["genotype"]] / row["genotype"]
    abf = inv.table(folder / f"{row['recording']}_abf.h5")
    t, bar, dt = r["t"], r["bar"], float(r["dt"])
    ok = r["readable"] & r["walking_frames"] & np.isfinite(r["columns"]).all(axis=1)
    for j in s4.jumps_of(r):
        ok &= ~((t >= j["onset"]) & (t < j["onset"] + fh.JUMP_S + 2.0))
    bouts = sorted(bt.bouts(abf, (float(t[0]), float(t[-1]))), key=lambda b: b["start_s"])
    kept, _ = d415._stretches(t, ok, bouts)
    if not kept:
        return None
    front = (bar > -135) & (bar < 135) & (r["walking"] > 1) & r["readable"]
    phase = r["phase"] - s4.cmean(s4.wrap(r["phase"][front] - bar[front]))
    frames = round(WAIT_S / 0.199)
    angle, radius = np.full((2, len(kept), frames), np.nan)
    for i, (stretch, goal) in enumerate(kept):
        g = stretch[:frames]
        angle[i, : g.size] = np.deg2rad(s4.wrap(phase[g] - goal))
        radius[i, : g.size] = r["amp"][g]
    return {"animal": row["fly"], "recording": row["recording"], "dt": dt, "angle": angle,
            "radius": radius}  # fmt: skip


def kim(root: Path, s: dict[str, Any]) -> dict[str, Any]:
    """One bump-shifting session's dark windows as trials x frames of angle and amplitude."""
    k4 = d399._script("scout_kim2017_step4")
    with zipfile.ZipFile(root / s["zip"]) as z:
        member = next(
            n
            for n in z.namelist()
            if n.split("/")[-1] == s["file"] and not n.split("/")[-1].startswith("._")
        )
        sess = k4.trial_session(z, member, s["protocol"])
    k4.phase_session(sess, s["session"])
    rows = []
    for g in sess["segments"]:
        li, vf, vl, t = g["lights"][0], g["vf"], g["vl"], g["t"]
        lit = (vf >= li["s"]) & (vl <= li["e"])
        base = (np.arange(vf.size) >= 1) & (vl < li["s"])
        site = k4.vector_angle(g["stm"][lit].mean(axis=0) - g["stm"][base].mean(axis=0))
        dark = (vf > li["e"]) & (t >= g["t_frame"][li["e"] - 1] + KIM_SKIP_S)
        angle = np.where(g["ok"], np.deg2rad(k4.wrap(g["phase"] - site)), np.nan)[dark]
        rows.append((angle, np.where(g["ok"], g["amp"], np.nan)[dark]))
    n = min(a.size for a, _ in rows)
    dt = float(np.median([g["frame_dt"] * g["fpv"] for g in sess["segments"]]))
    return {"animal": s["fly_inferred"], "recording": s["session"], "dt": dt,
            "angle": np.array([a[:n] for a, _ in rows]),
            "radius": np.array([u[:n] for _, u in rows])}  # fmt: skip


def recordings(name: str, raw: Path) -> list[dict[str, Any]]:
    """Every recording of one dataset, cut to the same count of frames."""
    if name == "kim2017":
        inv = json.loads((d399.REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
        rows = [s for s in inv["sessions"] if s["protocol"] == "bump shifting"]
        with Pool(WORKERS) as pool:
            got = pool.starmap(kim, [(raw / KIM, s) for s in rows], chunksize=1)
    else:
        fh = d399._script("fly_hold_drive")
        root = raw / MUSSELLS
        want = fh.STATES["EPG" if name == "mussells_epg" else "FC2"]
        rows = [r for r in fh.rows_of(root, "EPG_FC2_imaging") if r["genotype"] == want]
        with Pool(WORKERS) as pool:
            got = pool.starmap(mussells, [(root, r) for r in rows], chunksize=1)
    out = [g for g in got if g is not None]
    n = min(g["angle"].shape[1] for g in out)
    for g in out:
        g["angle"], g["radius"] = g["angle"][:, :n], g["radius"][:, :n]
    return out


def layout(raw: Path) -> None:
    out: dict[str, Any] = {}
    for name in NOISE_DEG:
        recs = recordings(name, raw)
        dt = float(np.median([g["dt"] for g in recs]))
        rows = []
        for g in recs:
            here = np.isfinite(g["angle"]).any(axis=1)
            if here.sum() >= fr.MIN_TRIALS:
                row = fr.layout_row(
                    str(g["animal"]), g["recording"], g["angle"][here], g["radius"][here]
                )
                if row is not None:
                    rows.append(row)
        w, v = np.array([r.pop("first") for r in rows]).transpose(1, 2, 0)
        v0 = (v.sum(axis=1) / w.sum(axis=1)).tolist()
        frames = recs[0]["angle"].shape[1]
        out[name] = {"T": frames * dt, "dt": dt, "frames": frames, "v0": v0, "recordings": rows}
        print(name, len(rows), "recordings", len({r["animal"] for r in rows}), "flies",
              sum(len(r["frames"]) for r in rows), "trials", frames, "frames of", round(dt, 3),
              "s, V0", np.round(v0, 3), "r2 medians",
              np.round(np.median([r["r2"] for r in rows], axis=0), 4), flush=True)  # fmt: skip
    (OUT / "layout_fly.json").write_text(json.dumps(out) + "\n", encoding="utf-8")


def read_layout() -> dict[str, Any]:
    got: dict[str, Any] = json.loads((OUT / "layout_fly.json").read_text(encoding="utf-8"))
    return got


TABLES: dict[str, ff.Table] = {}


def table(name: str) -> ff.Table:
    if name not in TABLES:
        d = read_layout()[name]
        TABLES[name] = fr.table((d["v0"][0], d["v0"][1]), d["dt"], d["frames"])
    return TABLES[name]


def twins(job: tuple[str, float, int, int]) -> list[dict[str, Any]]:
    """A batch of twins of one dataset at one planted k over the wait."""
    name, kt, first, count = job
    d = read_layout()[name]
    rows = [fr.Layout(r["animal"], r["frames"], (r["r2"][0], r["r2"][1])) for r in d["recordings"]]
    k, s = kt / d["T"], float(np.deg2rad(NOISE_DEG[name]))
    out = []
    for i in range(first, first + count):
        rng = np.random.default_rng([i, round(10 * kt), d["frames"]])
        parts = fr.twin_parts(
            rows, k, s, (d["v0"][0], d["v0"][1]), dt=d["dt"], frames=d["frames"], rng=rng
        )
        f = fr.fit(table(name), parts, d["dt"], RESAMPLES, i)
        near = [ff.FACTOR**-1 <= a / b <= ff.FACTOR if b else None
                for a, b in ((f.k, k), (f.s, s))]  # fmt: skip
        out.append({"dataset": name, "kT": kt, "twin": i, "k": f.k, "s": f.s, "k_ci": f.k_ci,
                    "s_ci": f.s_ci, "v0": f.v0, "near_k": near[0], "near_s": near[1]})  # fmt: skip
    return out


def timing() -> None:
    for name, d in read_layout().items():
        t0 = time.time()
        table(name)
        t1 = time.time()
        got = [r for kt in (0.0, 2.0) for r in twins((name, kt, 10_000, 2))]
        print(name, "table", round(t1 - t0, 1), "s, a twin", round((time.time() - t1) / 4, 2),
              "s", flush=True)  # fmt: skip
        for r in got:
            print("  kT", r["kT"], "planted k", round(r["kT"] / d["T"], 3), "k",
                  np.round([r["k"], *r["k_ci"]], 3).tolist(), "s in degrees",
                  np.round(np.rad2deg([r["s"], *r["s_ci"]]), 2).tolist(), flush=True)  # fmt: skip


def bars() -> None:
    t0 = time.time()
    held = read_layout()
    out = []
    for name in held:
        with Pool(WORKERS, initializer=table, initargs=(name,)) as pool:
            for kt in KT:
                got: list[dict[str, Any]] = []
                for until in (TWINS, MORE):
                    jobs = [(name, kt, i, BATCH) for i in range(len(got), until, BATCH)]
                    for batch in pool.imap(twins, jobs):
                        got += batch
                    row = score(got, held[name]["T"])
                    if kt == 0 or not 72 <= row["percent"] <= 88:
                        break
                out.append(row)
                print(json.dumps(row), round(time.time() - t0), "s", flush=True)
                file = OUT / f"bars_{name}_{kt:g}.json"
                file.write_text(json.dumps(got) + "\n", encoding="utf-8")
    (OUT / "bars_fly.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "layout" and len(argv) == 3:
        layout(Path(argv[2]))
    elif cmd == "time":
        timing()
    elif cmd == "bars":
        bars()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
