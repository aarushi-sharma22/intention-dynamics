"""The forward model's bars on planted twins (docs/forward_model_spec.md section 6, D-437 item 3).

    uv run python scripts/bio/forward_bars.py layout   # counts, r^2 and V0 per dataset, no growth
    uv run python scripts/bio/forward_bars.py time     # a few twins of each dataset
    uv run python scripts/bio/forward_bars.py bars     # 100 twins a setting, extended near the bar

The layout reads each session's undisturbed trials along the projection, with no smoothing over
time, since smoothing would tie neighbouring bins' reading noise together. It writes the trial
counts, r^2 and the pooled spread in the wait's first bin, and it does not look at any later bin's
spread. The bars plant k at 0 and at 0.5, 1, 2 and 4 over the wait, with s at the dataset's noise on
record, and fit each twin as the data would be fitted.
"""

from __future__ import annotations

import dataclasses
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399

from intention.bio import forward_fit as ff
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import SETTINGS, _rates
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "forward"
WORKERS = 3
TWINS, MORE, RESAMPLES = 100, 1000, 1000
BATCH = 10
KT = (0.0, 0.5, 1.0, 2.0, 4.0)
#: The noise on record, option spacing a root second (D-134). 000363 has Chen's, its nearest
#: relative, the same task by the same laboratories.
NOISE = {"inagaki2019": 1.66, "chen2021": 0.893, "map2024": 0.893}
RAW = dataclasses.replace(SETTINGS, smooth_bins=1e-6)


def positions(dataset: str, sid: str) -> dict[str, Any] | None:
    """One session's unsmoothed positions over the wait, with its sides, outcomes and training
    trials, or None when it has too few trials or no axis."""
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    sample, delay = d399.SPANS[dataset]
    span = sample + delay
    rows, _ = d399.ROWS[dataset](s)
    if rows.size < 20:
        return None
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    correct = s.trials["outcome"][rows] == "correct"
    cut = s.trials["t_go"][rows] - span
    n_base = round(span / BASE_BIN_S)
    counts = analysis_set.base_counts(s, rows, cut, n_base, BASE_BIN_S)
    rates, _ = _rates(counts, analysis_set.recording(s, rows), RAW)
    starts = np.arange(rates.shape[2]) * RAW.bin_s
    inside = starts + RAW.bin_s <= span + 1e-9
    window = (starts >= span - RAW.window_s - 1e-9) & inside
    end = (starts >= span - RAW.end_s - 1e-9) & inside
    seed = reading.seed_of(dataset, sid, "training")
    train = projection.split(side, correct, RAW.train_fraction, seed)
    got = projection._project(rates, side, train, window, end)
    if isinstance(got, str):
        return None
    wait = (starts >= sample + d399.SETTLE_S - 1e-9) & inside
    marked = np.zeros(rows.size, dtype=bool)
    marked[train] = True
    return {"animal": s.sidecar.subject_id, "session": sid, "z": got[1][:, wait], "side": side,
            "correct": correct, "train": marked}  # fmt: skip


def part_of(job: tuple[str, str]) -> tuple[dict[str, Any], ff.Session] | None:
    """A session's layout row and its part of the pooled curve."""
    got = positions(*job)
    if got is None:
        return None
    part = ff.session_part(got["animal"], got["z"], got["side"], got["correct"], got["train"])
    if part is None:
        return None
    row = {"session": got["session"], "animal": part.animal, "r2": part.r2,
           "right": int((got["side"] == 1).sum()), "left": int((got["side"] == -1).sum()),
           "bins": got["z"].shape[1]}  # fmt: skip
    return row, part


def layout() -> None:
    """Counts, r^2 and the first bin's pooled spread, and nothing later."""
    OUT.mkdir(parents=True, exist_ok=True)
    out: dict[str, Any] = {}
    for dataset, (_, delay) in d399.SPANS.items():
        t0 = time.time()
        with Pool(WORKERS) as pool:
            jobs = [(dataset, sid) for sid in d399.sessions(dataset)]
            got = [g for g in pool.map(part_of, jobs, chunksize=1) if g is not None]
        rows = [g[0] for g in got]
        first = sum(g[1].total[0] for g in got) / sum(g[1].weight for g in got)
        (bins,) = {r.pop("bins") for r in rows}
        out[dataset] = {"T": delay, "bins": bins, "bin_s": RAW.bin_s, "v0": first,
                        "sessions": rows}  # fmt: skip
        r2 = np.array([r["r2"] for r in rows])
        print(dataset, len(rows), "sessions", len({r["animal"] for r in rows}), "animals",
              sum(r["right"] + r["left"] for r in rows), "trials, V0", round(float(first), 3),
              "r2 quartiles", np.round(np.percentile(r2, [0, 25, 50, 75, 100]), 3),
              round(time.time() - t0), "s", flush=True)  # fmt: skip
    (OUT / "layout.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def read_layout() -> dict[str, Any]:
    got: dict[str, Any] = json.loads((OUT / "layout.json").read_text(encoding="utf-8"))
    return got


TABLES: dict[int, ff.Table] = {}


def table(bins: int) -> ff.Table:
    if bins not in TABLES:
        TABLES[bins] = ff.Table.build(bins)
    return TABLES[bins]


def twins(job: tuple[str, float, int, int]) -> list[dict[str, Any]]:
    """A batch of twins of one dataset at one planted k over the wait."""
    dataset, kt, first, count = job
    d = read_layout()[dataset]
    rows = [ff.Layout(r["animal"], r["right"], r["left"], r["r2"]) for r in d["sessions"]]
    plant = ff.Plant(kt / d["T"], NOISE[dataset], d["v0"])
    out = []
    for i in range(first, first + count):
        rng = np.random.default_rng([i, round(10 * kt), d["bins"]])
        parts = ff.twin_sessions(rows, plant, d["bins"], d["bin_s"], rng)
        f = ff.fit(table(d["bins"]), parts, d["bin_s"], RESAMPLES, i)
        near = [ff.FACTOR**-1 <= a / b <= ff.FACTOR if b else None
                for a, b in ((f.k, plant.k), (f.s, plant.s))]  # fmt: skip
        out.append({"dataset": dataset, "kT": kt, "twin": i, "k": f.k, "s": f.s, "k_ci": f.k_ci,
                    "s_ci": f.s_ci, "v0": f.v0, "misfit": f.misfit, "near_k": near[0],
                    "near_s": near[1]})  # fmt: skip
    return out


def timing() -> None:
    for dataset, d in read_layout().items():
        t0 = time.time()
        table(d["bins"])
        t1 = time.time()
        got = [r for kt in (0.0, 2.0) for r in twins((dataset, kt, 10_000, 2))]
        t2 = time.time()
        print(dataset, "table", round(t1 - t0, 1), "s, a twin", round((t2 - t1) / 4, 2), "s",
              flush=True)  # fmt: skip
        for r in got:
            print("  kT", r["kT"], "k and interval", np.round([r["k"], *r["k_ci"]], 3).tolist(),
                  "s", np.round([r["s"], *r["s_ci"]], 3).tolist(), "V0", round(r["v0"], 3),
                  "misfit", round(r["misfit"], 2), flush=True)  # fmt: skip


def bars(names: list[str]) -> None:
    """Every setting's twins, extended to 1,000 where the share falls between 72 and 88."""
    t0 = time.time()
    held = read_layout()
    out = []
    for dataset in names or list(held):
        with Pool(WORKERS, initializer=table, initargs=(held[dataset]["bins"],)) as pool:
            for kt in KT:
                got: list[dict[str, Any]] = []
                for until in (TWINS, MORE):
                    jobs = [(dataset, kt, i, BATCH) for i in range(len(got), until, BATCH)]
                    for batch in pool.imap(twins, jobs):
                        got += batch
                    row = score(got, held[dataset]["T"])
                    if kt == 0 or not 72 <= row["percent"] <= 88:
                        break
                out.append(row)
                print(json.dumps(row), round(time.time() - t0), "s", flush=True)
                name = OUT / f"bars_{dataset}_{kt:g}.json"
                name.write_text(json.dumps(got) + "\n", encoding="utf-8")
    (OUT / "bars.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def score(got: list[dict[str, Any]], wait: float) -> dict[str, Any]:
    """One setting against its bar: recovery where k is planted, false alarm where it is not."""
    kt = got[0]["kT"]
    k, s = np.array([g["k"] for g in got]), np.array([g["s"] for g in got])
    if kt:
        hit = np.array([g["near_k"] and g["near_s"] for g in got])
        passes = hit.mean() >= 0.8
    else:
        hit = np.array([g["k_ci"][0] > 0 for g in got])
        passes = hit.mean() <= 0.05
    return {"dataset": got[0]["dataset"], "kT": kt, "twins": len(got),
            "counts": "both within 1.5" if kt else "interval above zero",
            "percent": round(100 * float(hit.mean()), 1), "passes": bool(passes),
            "kT_quartiles": np.round(np.percentile(k * wait, [25, 50, 75]), 3).tolist(),
            "s_quartiles": np.round(np.percentile(s, [25, 50, 75]), 3).tolist()}  # fmt: skip


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "layout":
        layout()
    elif cmd == "time":
        timing()
    elif cmd == "bars":
        bars(argv[2:])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
