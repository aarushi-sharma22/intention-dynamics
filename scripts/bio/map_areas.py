"""ALM with the other areas of DANDI 000363 against ALM alone, stage by stage
(docs/bio/2026-12-17_map_areas_rules.md and _split_half.md, D-449 to D-451).

    uv run python scripts/bio/map_areas.py known    # gates 1 and 2, ALM alone, files on disk
    uv run python scripts/bio/map_areas.py counts   # units in each area, streamed, no spike read

The stages that read spikes outside ALM follow once gate 3 is passed.
"""

from __future__ import annotations

import json
import sys
import time
from functools import partial
from multiprocessing import Pool as Workers
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as bars

from intention.bio import areas
from intention.bio.data import map2024
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import _rates
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection

DATASET, WORKERS = "map2024", 2
OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "areas"


def session_rates(sid: str) -> areas.Rates:
    """The session's ALM rates on the trials that the forward model's fit uses, and no others."""
    s = read_session(PROCESSED_ROOT / DATASET / f"{sid}.npz")
    sample, delay = d399.SPANS[DATASET]
    span = sample + delay
    rows, _ = d399.ROWS[DATASET](s)
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    correct = s.trials["outcome"][rows] == "correct"
    cut = s.trials["t_go"][rows] - span
    counts = analysis_set.base_counts(s, rows, cut, round(span / BASE_BIN_S), BASE_BIN_S)
    rates, _ = _rates(counts, analysis_set.recording(s, rows), bars.RAW)
    step = bars.RAW.bin_s
    starts = np.arange(rates.shape[2]) * step
    inside = starts + step <= span + 1e-9
    seed = reading.seed_of(DATASET, sid, "training")
    marked = np.zeros(rows.size, dtype=bool)
    marked[projection.split(side, correct, bars.RAW.train_fraction, seed)] = True
    return areas.Rates(
        s.sidecar.subject_id, sid, rates, side, correct, marked,
        (starts >= span - bars.RAW.window_s - 1e-9) & inside,
        (starts >= span - bars.RAW.end_s - 1e-9) & inside,
        (starts >= sample + d399.SETTLE_S - 1e-9) & inside,
    )  # fmt: skip


def known_session(sid: str) -> tuple[str, Any]:
    """The session's mouse, and its moments with ALM's own units dealt into two groups."""
    s = session_rates(sid)
    units = np.arange(s.rates.shape[0])
    z, same = areas.coordinate(s, units), bars.positions(DATASET, sid)
    if z is None or same is None or not np.allclose(z, same["z"]):
        raise ValueError(f"{sid}: the coordinate is not the one in use")
    rng = np.random.default_rng([451, 1, reading.seed_of(DATASET, sid, "units")])
    return s.animal, areas.moments(s, units, None, rng)


def record(got: areas.Result) -> dict[str, Any]:
    names = ("slope_alm", "slope_others", "S", "T")
    return {
        n: [float(got.value[i]), float(got.low[i]), float(got.high[i])] for i, n in enumerate(names)
    } | {"sessions": got.sessions, "mice": got.mice}


def known() -> None:
    """Gate 1, ALM's own units dealt into two groups, and gate 2, ALM's slope above zero."""
    t0 = time.time()
    names = [r["session"] for r in bars.read_layout()[DATASET]["sessions"]]
    with Workers(WORKERS) as pool:
        got = pool.map(known_session, names, chunksize=1)
    kept = [g for g in got if g[1] is not None]
    r = areas.pooled([g[1] for g in kept], [g[0] for g in kept])
    out = record(r) | {
        "left_out": [n for n, g in zip(names, got, strict=True) if g[1] is None],
        "gate_1_known_answer": r.same,
        "gate_2_above_zero": bool(r.low[0] > 0),
        "seconds": round(time.time() - t0),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "known.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def counts() -> None:
    """The good units of each area in the test's sessions, from labels and the spike index."""
    t0 = time.time()
    wanted = {r["session"] for r in bars.read_layout()[DATASET]["sessions"]}
    files = [a for a in map2024.assets() if a.session_id in wanted]
    with Workers(WORKERS) as pool:
        one = partial(map2024.area_estimate, areas=areas.area_names())
        rows = pool.map(one, files, chunksize=1)
    outside = np.array([sum(r["areas"].values()) for r in rows])
    out = {
        "version": map2024.VERSION,
        "read_bytes": sum(r["read_bytes"] for r in rows),
        "metadata_bytes": sum(r["metadata_bytes"] for r in rows),
        "seconds": round(time.time() - t0),
        "sessions": rows,
    }
    (OUT / "counts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in out.items() if k != "sessions"})
    print(len(rows), "sessions,", int((outside >= areas.MIN_UNITS).sum()), "with enough units")
    for a in areas.AREAS:
        n = np.array([r["areas"][a] for r in rows])
        print(
            a, int(n.sum()), "units,", int((n > 0).sum()), "sessions, median", np.median(n[n > 0])
        )


if __name__ == "__main__":
    {"known": known, "counts": counts}[sys.argv[1]]()
