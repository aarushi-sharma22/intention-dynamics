"""ALM with the other areas of DANDI 000363 against ALM alone, stage by stage
(docs/bio/2026-12-17_map_areas_rules.md, D-449, D-450).

    uv run python scripts/bio/map_areas.py alm      # gates 1 and 2, ALM alone, files on disk

The stages that read outside ALM follow once these gates are passed.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool as Workers
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as bars

from intention.bio import areas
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


def alm_session(sid: str) -> tuple[areas.Rates, dict[int, list[Any]]]:
    """The session without its rates, and its coordinates toward the instructed side: all units,
    and each half and quarter of every split."""
    s = session_rates(sid)
    n = s.rates.shape[0]
    out: dict[int, list[Any]] = {1: [areas.coordinate(s, np.arange(n))], 2: [], 4: []}
    key = reading.seed_of(DATASET, sid, "units")
    for split in range(areas.SPLITS):
        for pieces in (2, 4):
            rng = np.random.default_rng([450, pieces, split, key])
            out[pieces] += [areas.coordinate(s, part) for part in areas.parts(n, pieces, rng)]
    if any(z is None for zs in out.values() for z in zs):
        raise ValueError(f"{sid}: a set of units has no axis")
    same = bars.positions(DATASET, sid)
    if same is None or not np.allclose(out[1][0], same["z"]):
        raise ValueError(f"{sid}: the coordinate is not the one in use")
    signed = {k: [s.toward * z for z in zs] for k, zs in out.items()}
    empty = np.zeros((n, 0, 0))
    return areas.Rates(s.animal, sid, empty, s.side, s.correct, s.train, s.window, s.end,
                       s.wait), signed  # fmt: skip


def alm() -> None:
    """Gate 1, the straight line on ALM alone, and gate 2, ALM's strength above zero."""
    t0 = time.time()
    names = [r["session"] for r in bars.read_layout()[DATASET]["sessions"]]
    with Workers(WORKERS) as pool:
        got = pool.map(alm_session, names, chunksize=1)
    sessions = [g[0] for g in got]
    p = areas.Pool.build(sessions)
    ys = {k: [np.concatenate([g[1][k][i] for g in got]) for i in range(len(got[0][1][k]))]
          for k in (1, 2, 4)}  # fmt: skip

    def stat(m: int) -> Any:
        full, half, quarter = (p.mean_strength(ys[k], m) for k in (1, 2, 4))
        told = areas.foretold(half, quarter)
        return np.array([full, half, quarter, told, told / full, 1 / areas.unlimited(full, half)])

    mid, low, high = areas.over_mice(stat, p.mice)
    keys = ("all_units", "half", "quarter", "foretold", "ratio", "unlimited")
    out: dict[str, Any] = {k: [float(mid[i]), float(low[i]), float(high[i])]
                           for i, k in enumerate(keys)}  # fmt: skip
    out |= {"sessions": len(sessions), "mice": p.mice, "trials": int(p.ok.size),
            "gate_1_line": bool(areas.LINE[0] <= mid[4] <= areas.LINE[1]),
            "gate_2_above_zero": bool(low[0] > 0), "seconds": round(time.time() - t0)}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "alm.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"alm": alm}[sys.argv[1]]()
