"""The declared check of D-444 item 3: Chen 2021 refitted with each session's mean trajectory out.

    uv run python scripts/bio/forward_chen_check.py

The session's mean trajectory is taken from its positions before the reading noise and the spread
are computed, and k and s are fitted again as before. Two readings of the words are run and both
are reported: one trajectory for each instructed side, and one for the whole session. Then twins at
the new k and s, treated the same way, give the recovery, and the own-choice share and the correct
rate follow from the new values. Nothing is fitted to behaviour.

Written before the run: the fit already takes the spread in each bin about the session's own mean
for that side, so no trajectory shared by a session's trials can change the spread. The check can
move k and s only through r^2, which is read from differences between bins over both sides.
"""

from __future__ import annotations

import json
import time
from multiprocessing import Pool
from typing import Any

import dynamics_fit as d399
import forward_bars as mouse
import forward_chen_outputs as chen
import numpy as np

from intention.bio import forward_fit as ff

LINE = 1.042
OUT = mouse.OUT / "chen_check.json"


def parts_of(sid: str) -> dict[str, ff.Session] | None:
    got = mouse.positions(chen.NAME, sid)
    if got is None:
        return None
    out = {}
    for remove in ("", "side", "session"):
        part = ff.session_part(
            got["animal"], got["z"], got["side"], got["correct"], got["train"], remove
        )
        if part is None:
            return None
        out[remove] = part
    return out


def twins(job: tuple[str, float, float, float, list[float], int, int]) -> list[tuple[float, float]]:
    remove, k, s, v0, r2, first, count = job
    d = mouse.read_layout()[chen.NAME]
    rows = [
        ff.Layout(a["animal"], a["right"], a["left"], b)
        for a, b in zip(d["sessions"], r2, strict=True)
    ]
    tab, out = ff.Table.build(d["bins"], more=8), []
    for i in range(first, first + count):
        rng = np.random.default_rng([i, 444, d["bins"]])
        parts = ff.twin_sessions(rows, ff.Plant(k, s, v0), d["bins"], d["bin_s"], rng, remove)
        f = ff.fit(tab, parts, d["bin_s"], 1, i)
        out.append((f.k, f.s))
    return out


def main() -> None:
    t0 = time.time()
    d = mouse.read_layout()[chen.NAME]
    tab = ff.Table.build(d["bins"], more=8)
    was = json.loads((mouse.OUT / "fit_data.json").read_text(encoding="utf-8"))[chen.NAME]
    out: dict[str, Any] = {"line": LINE}
    with Pool(mouse.WORKERS) as pool:
        got = [g for g in pool.map(parts_of, d399.sessions(chen.NAME), chunksize=1) if g]
        for remove in ("", "side", "session"):
            parts = [g[remove] for g in got]
            f = ff.fit(tab, parts, d["bin_s"], mouse.RESAMPLES, 0)
            if not remove:
                assert np.isclose(f.k, was["k"]) and np.isclose(f.s, was["s"])
            _, total, weight = ff.pool(parts)
            n = weight.size
            pick = np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), mouse.RESAMPLES)
            v0 = (pick @ total)[:, 0] / (pick @ weight)
            rows = np.column_stack([f.draws, v0])
            best = chen.outputs((*chen.job_of(np.array([f.k, f.s, f.v0]))[:3], 401))
            every = pool.map(chen.whole, rows, chunksize=10)
            r2 = [p.r2 for p in parts]
            # the spread of the trials before r^2 is taken off, which no removal can change
            raw = sum(p.raw for p in parts) / weight.sum()
            row: dict[str, Any] = {
                "k": f.k, "s": f.s, "k_ci": f.k_ci, "s_ci": f.s_ci, "v0": f.v0, "misfit": f.misfit,
                "r_median": float(np.median(np.sqrt(np.maximum(r2, 0)))), "curve": f.curve.tolist(),
                "spread_before_r2": raw.tolist(), "clears": bool(f.k > LINE),
            }  # fmt: skip
            for key in ("correct", "own_choice"):
                row[key] = {"value": best[key], "ci": chen.spread_of([e[key] for e in every])}
            jobs = [(remove, f.k, f.s, f.v0, r2, i, 10) for i in range(0, 100, 10)]
            fits = np.array([x for b in pool.imap(twins, jobs) for x in b])
            near = np.abs(np.log(np.maximum(fits, 1e-12) / [f.k, f.s])) <= np.log(ff.FACTOR)
            row["recovery_of_100"] = int(near.all(axis=1).sum())
            out[remove or "as fitted"] = row
            say = {a: b for a, b in row.items() if a not in ("curve", "spread_before_r2")}
            print(remove or "as fitted", json.dumps(say), round(time.time() - t0), "s", flush=True)
    base = np.array(out["as fitted"]["spread_before_r2"])
    for remove in ("side", "session"):
        gap = np.abs(np.array(out[remove]["spread_before_r2"]) / base - 1).max()
        print(remove, "largest relative change of the weighted spread", gap)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
