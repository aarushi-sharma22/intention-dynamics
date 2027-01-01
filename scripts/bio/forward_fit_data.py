"""k and s of the forward model on the read halves (D-442 item 3, docs/forward_model_spec.md).

    uv run python scripts/bio/forward_fit_data.py fit DATA_RAW    # the fits and their recovery

The datasets are DANDI 000363, Chen 2021, the compass cells and the goal cells of Mussells Pires
2024, and Kim 2017's bump shifting. The trials are the ones whose counts the bars took: undisturbed
trials of the read half, with the trials that train the axis left out of the curve. The fit is on
the whole curve of the spread through the wait, with intervals over animals from 1,000 resamples.

Fixed before any curve was fitted (D-442 item 2): k is read only where the fitted k is above the
dataset's line, and where twins planted at the fitted k and s give both back within a factor of 1.5
in at least 80 of 100. A share between 72 and 88 is extended to 1,000 twins. Where the fitted s is
outside 0.5 to 2 times the bars' s the line does not cover it and k is not read (D-441 item 2).
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as mouse
import forward_bars_fly as fly
import forward_lines as lines

from intention.bio import forward_fit as ff
from intention.bio import forward_ring as fr

OUT = mouse.OUT / "fit_data.json"
#: The lines of D-442 item 1, k per second.
LINE = {"map2024": 0.766, "chen2021": 1.042, "mussells_epg": 0.061, "mussells_fc2": 0.129,
        "kim2017": 0.084}  # fmt: skip
SEED = 0


def fit_mouse(name: str) -> dict[str, Any]:
    with Pool(mouse.WORKERS) as pool:
        jobs = [(name, sid) for sid in d399.sessions(name)]
        got = [g for g in pool.map(mouse.part_of, jobs, chunksize=1) if g is not None]
    held = mouse.read_layout()[name]
    parts = [g[1] for g in got]
    f = ff.fit(lines.TABLES[name, 2.0], parts, held["bin_s"], mouse.RESAMPLES, SEED)
    assert len(parts) == len(held["sessions"]) and np.isclose(f.v0, held["v0"])
    return {"k": f.k, "s": f.s, "k_ci": f.k_ci, "s_ci": f.s_ci, "v0": f.v0, "misfit": f.misfit,
            "recordings": len(parts), "animals": len({p.animal for p in parts}),
            "curve": f.curve.tolist(), "model": f.model.tolist()}  # fmt: skip


def fit_fly(name: str, raw: Path) -> dict[str, Any]:
    recs = fly.recordings(name, raw)
    held = fly.read_layout()[name]
    parts = []
    for g in recs:
        here = np.isfinite(g["angle"]).any(axis=1)
        if here.sum() >= fr.MIN_TRIALS:
            got = fr.part(str(g["animal"]), g["angle"][here], g["radius"][here])
            if got is not None:
                parts.append(got)
    f = fr.fit(lines.TABLES[name, 2.0], parts, held["dt"], mouse.RESAMPLES, SEED)
    assert len(parts) == len(held["recordings"]) and np.allclose(f.v0, held["v0"])
    angle, radius = fr.paths(f.k, f.s, f.v0, dt=held["dt"], frames=held["frames"], n=20000,
                             rng=np.random.default_rng(SEED))  # fmt: skip
    return {"k": f.k, "s": f.s, "k_ci": f.k_ci, "s_ci": f.s_ci, "v0": f.v0,
            "recordings": len(parts), "animals": len({p.animal for p in parts}),
            "curve": f.curve.tolist(), "model": fr.spread(angle, radius).tolist()}  # fmt: skip


def twins(job: tuple[str, float, float, int, int]) -> list[tuple[float, float]]:
    """k and s fitted to a batch of twins planted at the dataset's own fitted values."""
    name, k, s, first, count = job
    tab, out = lines.TABLES[name, 2.0], []
    for i in range(first, first + count):
        f: Any
        if name in mouse.NOISE:
            d = mouse.read_layout()[name]
            rows = [ff.Layout(r["animal"], r["right"], r["left"], r["r2"]) for r in d["sessions"]]
            rng = np.random.default_rng([i, 442, d["bins"]])
            parts = ff.twin_sessions(rows, ff.Plant(k, s, d["v0"]), d["bins"], d["bin_s"], rng)
            f = ff.fit(tab, parts, d["bin_s"], 1, i)
        else:
            d = fly.read_layout()[name]
            part = [
                fr.Layout(r["animal"], r["frames"], (r["r2"][0], r["r2"][1]))
                for r in d["recordings"]
            ]
            rng = np.random.default_rng([i, 442, d["frames"]])
            v0, dt = (d["v0"][0], d["v0"][1]), d["dt"]
            drawn = fr.twin_parts(part, k, s, v0, dt=dt, frames=d["frames"], rng=rng)
            f = fr.fit(tab, drawn, dt, 1, i)
        out.append((f.k, f.s))
    return out


def recovery(name: str, k: float, s: float) -> dict[str, Any]:
    got: list[tuple[float, float]] = []
    row: dict[str, Any] = {}
    with Pool(mouse.WORKERS, initializer=lines.table, initargs=(name, 2.0)) as pool:
        for until in (mouse.TWINS, mouse.MORE):
            jobs = [(name, k, s, i, mouse.BATCH) for i in range(len(got), until, mouse.BATCH)]
            for batch in pool.imap(twins, jobs):
                got += batch
            a = np.array(got)
            near = np.abs(np.log(np.maximum(a, 1e-12) / [k, s])) <= np.log(ff.FACTOR)
            row = {
                "twins": len(got), "percent": 100 * float(near.all(axis=1).mean()),
                "percent_k": 100 * float(near[:, 0].mean()),
                "percent_s": 100 * float(near[:, 1].mean()),
                "percent_above_line": 100 * float((a[:, 0] > LINE[name]).mean()),
                "k_quartiles": np.percentile(a[:, 0], [25, 50, 75]).tolist(),
                "s_quartiles": np.percentile(a[:, 1], [25, 50, 75]).tolist(),
            }  # fmt: skip
            if not 72 <= row["percent"] <= 88:
                break
    return row


def main(raw: Path) -> None:
    t0 = time.time()
    out: dict[str, Any] = {}
    for name, line in LINE.items():
        lines.table(name, 2.0)
        f = fit_mouse(name) if name in mouse.NOISE else fit_fly(name, raw)
        wait, share = lines.waits()[name], f["s"] / lines.noise(name)
        f |= {"T": wait, "kT": f["k"] * wait, "line": line, "s_over_bars": share,
              "clears": bool(f["k"] > line), "covered": bool(0.5 <= share <= 2.0)}  # fmt: skip
        f["recovery"] = recovery(name, f["k"], f["s"]) if f["k"] > 0 else None
        passed = f["recovery"] is not None and f["recovery"]["percent"] >= 80
        f["k_read"] = bool(f["clears"] and f["covered"] and passed)
        out[name] = f
        print(name, json.dumps({a: b for a, b in f.items() if a not in ("curve", "model")}),
              round(time.time() - t0), "s", flush=True)  # fmt: skip
        OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[2]))
