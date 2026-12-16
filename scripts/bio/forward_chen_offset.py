"""The second declared check on Chen 2021 (D-445 item 2): the fit with a fixed part taken out.

    uv run python scripts/bio/forward_chen_offset.py control  # simulated data, no offset in them
    uv run python scripts/bio/forward_chen_offset.py data     # the read half

Within each session and side, the covariance across trials between the deviation from the side's
mean in the first fifth of the wait and in the last is the fixed part. It is taken out of the
variance in every bin, beside r^2, and k and s are fitted to what remains. The twins at the new
values carry an offset of the fixed part's variance and are treated the same way, and k must clear
its line and come back with s in at least 80 of 100 of them. The own-choice share and the correct
rate follow from the new values. Nothing is fitted to behaviour.

Written before the read half was read this way:

1. In the two-well model with no offset, the first and the last fifth covary already, since early
   noise lasts and a trial that crossed stays across. The fixed part is an upper bound on an
   offset. `control` runs the same split on 100 twins at the fit of D-442, which hold no offset,
   and gives the fixed part, k, s, the own-choice share and the correct rate it leaves.
2. A miss is closed where the model's 95% interval reaches the measured value: for the own-choice
   share the measured interval of all four tasks, for the correct rate both 82.0% and 80.5%. The
   misses close if both do and k is read.
3. Where the control closes a miss by itself, a closed miss in the data says nothing about an
   offset. The data's fixed part is then compared with the control's.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from typing import Any

import dynamics_fit as d399
import forward_bars as mouse
import forward_chen_outputs as chen
import numpy as np

from intention.bio import forward_fit as ff

LINE, BAR, TWINS = 1.042, 80, 100
OUT = mouse.OUT / "chen_offset.json"
OWN = {
    "standard": (0.625, 0.58, 0.67),
    "fully reversed": (0.590, 0.52, 0.66),
    "reversed contingency": (0.582, 0.49, 0.67),
    "reversed tactile": (0.643, 0.50, 0.78),
}
CORRECT = {"standard": 0.820, "reversed": 0.805}


def part_of(sid: str) -> ff.Session | None:
    got = mouse.positions(chen.NAME, sid)
    if got is None:
        return None
    return ff.session_part(
        got["animal"], got["z"], got["side"], got["correct"], got["train"], "offset"
    )


def twins(job: tuple[ff.Plant, list[float], int, int]) -> list[dict[str, float]]:
    """Twins at one plant, split and fitted as the data are, each with what its fit gives."""
    plant, r2, first, count = job
    d = mouse.read_layout()[chen.NAME]
    rows = [ff.Layout(a["animal"], a["right"], a["left"], b)
            for a, b in zip(d["sessions"], r2, strict=True)]  # fmt: skip
    tab, out = ff.Table.build(d["bins"], more=8), []
    for i in range(first, first + count):
        rng = np.random.default_rng([i, 445, d["bins"]])
        parts = ff.twin_sessions(rows, plant, d["bins"], d["bin_s"], rng, "offset")
        f = ff.fit(tab, parts, d["bin_s"], 1, i)
        told = chen.outputs(chen.job_of(np.array([f.k, f.s, f.v0])))
        fixed = sum(p.fixed for p in parts) / sum(p.weight for p in parts)
        out.append({"k": f.k, "s": f.s, "v0": f.v0, "fixed": fixed, "correct": told["correct"],
                    "own_choice": told["own_choice"]})  # fmt: skip
    return out


def many(pool: Any, plant: ff.Plant, r2: list[float]) -> dict[str, Any]:
    jobs = [(plant, r2, i, 5) for i in range(0, TWINS, 5)]
    got = [x for b in pool.imap(twins, jobs) for x in b]
    col = {key: np.array([g[key] for g in got]) for key in got[0]}
    both = np.column_stack([col["k"], col["s"]])
    near = np.abs(np.log(np.maximum(both, 1e-12) / [plant.k, plant.s])) <= np.log(ff.FACTOR)
    return {
        "planted": {"k": plant.k, "s": plant.s, "v0": plant.v0, "offset": plant.offset},
        "recovered_of_100": int(near.all(axis=1).sum()),
        "k_recovered": int(near[:, 0].sum()), "s_recovered": int(near[:, 1].sum()),
        **{key: {"median": float(np.median(v)),
                 "middle_95": np.percentile(v, [2.5, 97.5]).tolist()} for key, v in col.items()},
    }  # fmt: skip


def closed(own: list[float], correct: list[float]) -> dict[str, bool]:
    return {"own_choice": all(own[0] <= hi and own[1] >= lo for _, lo, hi in OWN.values()),
            "correct": all(correct[0] <= v <= correct[1] for v in CORRECT.values())}  # fmt: skip


def control(pool: Any, was: dict[str, Any], r2: list[float]) -> dict[str, Any]:
    got = many(pool, ff.Plant(was["k"], was["s"], was["v0"]), r2)
    got["closes"] = closed(got["own_choice"]["middle_95"], got["correct"]["middle_95"])
    return got


def data(pool: Any) -> dict[str, Any]:
    d = mouse.read_layout()[chen.NAME]
    parts = [p for p in pool.map(part_of, d399.sessions(chen.NAME), chunksize=1) if p is not None]
    f = ff.fit(ff.Table.build(d["bins"], more=8), parts, d["bin_s"], mouse.RESAMPLES, 0)
    _, total, weight = ff.pool(parts)
    animals = sorted({p.animal for p in parts})
    fixed = np.array([sum(p.fixed for p in parts if p.animal == a) for a in animals])
    n = weight.size
    pick = np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), mouse.RESAMPLES)
    v0 = (pick @ total)[:, 0] / (pick @ weight)
    best = chen.outputs((*chen.job_of(np.array([f.k, f.s, f.v0]))[:3], 401))
    every = pool.map(chen.whole, np.column_stack([f.draws, v0]), chunksize=10)
    offset = float(fixed.sum() / weight.sum())
    row: dict[str, Any] = {
        "k": f.k, "s": f.s, "k_ci": f.k_ci, "s_ci": f.s_ci, "v0": f.v0, "misfit": f.misfit,
        "fixed": offset, "fixed_ci": chen.spread_of((pick @ fixed / (pick @ weight)).tolist()),
        "curve": f.curve.tolist(), "model": f.model.tolist(), "clears": bool(f.k > LINE),
    }  # fmt: skip
    for key in ("correct", "own_choice"):
        row[key] = {"value": best[key], "ci": chen.spread_of([e[key] for e in every])}
    row["closes"] = closed(row["own_choice"]["ci"], row["correct"]["ci"])
    row["twins"] = many(pool, ff.Plant(f.k, f.s, max(f.v0, 0.01), max(offset, 0.0)),
                        [p.r2 for p in parts])  # fmt: skip
    row["read"] = bool(row["clears"] and row["twins"]["recovered_of_100"] >= BAR)
    return row


def main(what: str, workers: int) -> None:
    t0 = time.time()
    was = json.loads((mouse.OUT / "fit_data.json").read_text(encoding="utf-8"))[chen.NAME]
    r2 = [a["r2"] for a in mouse.read_layout()[chen.NAME]["sessions"]]
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if what == "data" and "control" not in out:
        raise SystemExit("the control comes first")
    with Pool(workers) as pool:
        out[what] = control(pool, was, r2) if what == "control" else data(pool)
    out[what]["seconds"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out[what].items() if k not in ("curve", "model")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else mouse.WORKERS)
