"""The line a fitted k must clear, read from flat twins (D-441 items 1 and 2).

    uv run python scripts/bio/forward_lines.py time    # a few twins at half and twice the noise
    uv run python scripts/bio/forward_lines.py flat    # 1,000 flat twins at half and twice it
    uv run python scripts/bio/forward_lines.py between # the same halfway to each, as a check
    uv run python scripts/bio/forward_lines.py fine    # 000363 in finer steps, where its line peaks
    uv run python scripts/bio/forward_lines.py score   # the lines, and the planted twins

A flat twin is a dataset simulated with no pull at the dataset's own pooled size, as in the bars.
Its fitted k should be zero, and the 95th percentile of it over 1,000 twins is the dataset's line.
The line is tabulated at 0.5, 1 and 2 times the s of the bars. The twins at 1 times it ran on 15
December with their intervals and are kept. The others are fitted without intervals, which the line
does not use. No recording is read.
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
import forward_bars as mouse
import forward_bars_fly as fly

from intention.bio import forward_fit as ff
from intention.bio import forward_ring as fr

OUT = mouse.OUT
LEVEL = 95.0
DRAWS = 2000
SHARES = (0.5, 1.0, 2.0)
BETWEEN = (0.71, 1.41)  # halfway between them as ratios, a check on the rule and not in the table
FINE: dict[str, tuple[float, ...]] = {"map2024": (0.84, 1.19, 1.68)}
MORE_S = {"mouse": 8, "fly": 5}  # steps of s above the fit's usual top, at twice the noise
TABLES: dict[tuple[str, float], ff.Table] = {}


def noise(name: str) -> float:
    """The s the bars planted, per root second, in option spacing or in radians."""
    if name in mouse.NOISE:
        return mouse.NOISE[name]
    return float(np.deg2rad(fly.NOISE_DEG[name]))


def waits() -> dict[str, float]:
    return {n: d["T"] for d in (mouse.read_layout(), fly.read_layout()) for n, d in d.items()}


def table(name: str, share: float) -> None:
    """The fit's table for one dataset, with a higher top for twins at twice the noise."""
    high = share > 1
    if name in mouse.NOISE:
        bins = mouse.read_layout()[name]["bins"]
        got = ff.Table.build(bins, more=MORE_S["mouse"] if high else 0)
    else:
        d = fly.read_layout()[name]
        v0 = (d["v0"][0], d["v0"][1])
        got = fr.table(v0, d["dt"], d["frames"], more=MORE_S["fly"] if high else 0)
    TABLES[name, share] = got


def twins(job: tuple[str, float, int, int]) -> list[dict[str, Any]]:
    """A batch of flat twins at ``share`` times the dataset's noise, on the bars' seeds."""
    name, share, first, count = job
    s, tab, out = share * noise(name), TABLES[name, share], []
    for i in range(first, first + count):
        if name in mouse.NOISE:
            d = mouse.read_layout()[name]
            rows = [ff.Layout(r["animal"], r["right"], r["left"], r["r2"]) for r in d["sessions"]]
            rng = np.random.default_rng([i, 0, d["bins"]])
            parts = ff.twin_sessions(rows, ff.Plant(0.0, s, d["v0"]), d["bins"], d["bin_s"], rng)
            f: Any = ff.fit(tab, parts, d["bin_s"], 1, i)
        else:
            d = fly.read_layout()[name]
            part = [
                fr.Layout(r["animal"], r["frames"], (r["r2"][0], r["r2"][1]))
                for r in d["recordings"]
            ]
            rng = np.random.default_rng([i, 0, d["frames"]])
            v0, dt = (d["v0"][0], d["v0"][1]), d["dt"]
            f = fr.fit(
                tab, fr.twin_parts(part, 0.0, s, v0, dt=dt, frames=d["frames"], rng=rng), dt, 1, i
            )
        out.append({"twin": i, "k": f.k, "s": f.s})
    return out


def file(name: str, share: float) -> Path:
    return OUT / (f"flat_{name}.json" if share == 1 else f"flat_{name}_s{share:g}.json")


def check() -> None:
    """The first twins at 1 times the noise must come out as the bars had them."""
    for name in waits():
        t0 = time.time()
        table(name, 1.0)
        t1 = time.time()
        got = twins((name, 1.0, 0, 3))
        t2 = time.time()
        was = json.loads(file(name, 1.0).read_text(encoding="utf-8"))[:3]
        same = all(a["k"] == b["k"] and a["s"] == b["s"] for a, b in zip(got, was, strict=True))
        print(name, "table", round(t1 - t0, 1), "s, a twin", round((t2 - t1) / 3, 3),
              "s, same as the bars", same, flush=True)  # fmt: skip


def flat(shares: dict[str, tuple[float, ...]]) -> None:
    t0 = time.time()
    for name, each in shares.items():
        for share in each:
            jobs = [(name, share, i, mouse.BATCH) for i in range(0, mouse.MORE, mouse.BATCH)]
            got: list[dict[str, Any]] = []
            with Pool(mouse.WORKERS, initializer=table, initargs=(name, share)) as pool:
                for batch in pool.imap(twins, jobs):
                    got += batch
            file(name, share).write_text(json.dumps(got) + "\n", encoding="utf-8")
            print(name, share, len(got), "twins", round(time.time() - t0), "s", flush=True)


def nearest(s: float, name: str) -> float | None:
    """The planted share whose s is nearest the fitted one as a ratio, or None outside them."""
    ratio = s / noise(name)
    if not SHARES[0] <= ratio <= SHARES[-1]:
        return None
    return min(SHARES, key=lambda m: abs(np.log(ratio / m)))


def applied(got: list[dict[str, Any]], lines: dict[float, float], name: str) -> dict[str, float]:
    """The share of twins that clear the line chosen by their own fitted s, as D-441 item 2 has it,
    and the share whose fitted s is outside the table. Those have no line yet and are not counted as
    clear. Beside them, the share that clears the highest of the three lines."""
    pick = [nearest(g["s"], name) for g in got]
    clear = [m is not None and g["k"] > lines[m] for g, m in zip(got, pick, strict=True)]
    top = max(lines.values())
    return {
        "clear": 100 * float(np.mean(clear)),
        "outside": 100 * float(np.mean([m is None for m in pick])),
        "highest": 100 * float(np.mean([g["k"] > top for g in got])),
    }


def score() -> None:
    rows = []
    for name, wait in waits().items():
        every = sorted(SHARES + BETWEEN + FINE.get(name, ()))
        null = {m: json.loads(file(name, m).read_text(encoding="utf-8")) for m in every}
        lines, at = {}, []
        for m in every:
            k = np.array([g["k"] for g in null[m]])
            lines[m] = float(np.percentile(k, LEVEL))
            rng = np.random.default_rng(0)
            again = np.percentile(rng.choice(k, (DRAWS, k.size)), LEVEL, axis=1)
            at.append({
                "share": m, "s": m * noise(name), "twins": int(k.size), "line": lines[m],
                "line_ci": np.percentile(again, [2.5, 97.5]).tolist(), "line_kT": lines[m] * wait,
                "s_quartiles": np.percentile([g["s"] for g in null[m]], [25, 50, 75]).tolist(),
            })  # fmt: skip
        table3 = {m: lines[m] for m in SHARES}
        for row in at:
            row["flat_twins_against_the_line_applied"] = applied(null[row["share"]], table3, name)
        planted = []
        for kt in mouse.KT[1:]:
            got = json.loads((OUT / f"bars_{name}_{kt:g}.json").read_text(encoding="utf-8"))
            clear = np.array([g["k"] > lines[1.0] for g in got])
            near = np.array([bool(g["near_k"] and g["near_s"]) for g in got])
            planted.append({
                "kT": kt, "twins": len(got), "clear": 100 * float(clear.mean()),
                "near": 100 * float(near.mean()),
                "clear_and_near": 100 * float((clear & near).mean()),
                "against_the_line_applied": applied(got, table3, name),
                "near_and_clear_of_every_line": 100 * float(
                    (near & (np.array([g["k"] for g in got]) > max(lines.values()))).mean()
                ),
            })  # fmt: skip
        rows.append({"dataset": name, "T": wait, "lines": at, "planted": planted})
        print(name)
        for row in at:
            print("  s x", row["share"], json.dumps({k: np.round(v, 3).tolist() for k, v in
                  row.items() if not isinstance(v, dict)}),
                  row["flat_twins_against_the_line_applied"])  # fmt: skip
        for row in planted:
            print("  kT", row["kT"], json.dumps(row))
    (OUT / "lines.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


def main(cmd: str) -> None:
    runs: dict[str, dict[str, tuple[float, ...]]] = {"fine": FINE}
    runs["flat"] = {name: (0.5, 2.0) for name in waits()}
    runs["between"] = {name: BETWEEN for name in waits()}
    if cmd in runs:
        flat(runs[cmd])
    elif cmd == "time":
        check()
    else:
        score()


if __name__ == "__main__":
    main(sys.argv[1])
