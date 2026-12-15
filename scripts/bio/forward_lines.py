"""The line a fitted k must clear, read from flat twins (Aarushi's question before D-441, item 2).

    uv run python scripts/bio/forward_lines.py flat    # 1,000 flat twins a dataset, simulated only
    uv run python scripts/bio/forward_lines.py score   # the lines, and the planted twins

A flat twin is a dataset simulated with no pull at the dataset's own pooled size, as in the bars.
Its fitted k should be zero, and the 95th percentile of it over twins is the dataset's line. The
first 100 twins are the bars' own, on the same seeds. No recording is read.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Callable
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forward_bars as mouse
import forward_bars_fly as fly

OUT = mouse.OUT
LEVEL = 95.0
DRAWS = 2000


def datasets() -> list[tuple[str, float, Callable[..., Any], Callable[..., Any], Any]]:
    """Each dataset's name, its wait, its twin maker, its table builder and the builder's key."""
    m, f = mouse.read_layout(), fly.read_layout()
    out: list[tuple[str, float, Callable[..., Any], Callable[..., Any], Any]] = [
        (n, d["T"], mouse.twins, mouse.table, d["bins"]) for n, d in m.items()
    ]
    return out + [(n, d["T"], fly.twins, fly.table, n) for n, d in f.items()]


def flat() -> None:
    t0 = time.time()
    for name, _, twins, table, key in datasets():
        got = json.loads((OUT / f"bars_{name}_0.json").read_text(encoding="utf-8"))
        jobs = [(name, 0.0, i, mouse.BATCH) for i in range(len(got), mouse.MORE, mouse.BATCH)]
        with Pool(mouse.WORKERS, initializer=table, initargs=(key,)) as pool:
            for batch in pool.imap(twins, jobs):
                got += batch
        keep = [{"twin": g["twin"], "k": g["k"], "s": g["s"], "k_low": g["k_ci"][0]} for g in got]
        (OUT / f"flat_{name}.json").write_text(json.dumps(keep) + "\n", encoding="utf-8")
        print(name, len(keep), "twins", round(time.time() - t0), "s", flush=True)


def score() -> None:
    rows = []
    for name, wait, *_ in datasets():
        null = json.loads((OUT / f"flat_{name}.json").read_text(encoding="utf-8"))
        k = np.array([g["k"] for g in null])
        line = float(np.percentile(k, LEVEL))
        rng = np.random.default_rng(0)
        again = np.percentile(rng.choice(k, (DRAWS, k.size)), LEVEL, axis=1)
        row: dict[str, Any] = {
            "dataset": name, "T": wait, "flat_twins": int(k.size), "line": line,
            "line_ci": np.percentile(again, [2.5, 97.5]).tolist(), "line_kT": line * wait,
            "line_first_100": float(np.percentile(k[:100], LEVEL)),
            "interval_above_zero": 100 * float(np.mean([g["k_low"] > 0 for g in null])),
            "settings": [],
        }  # fmt: skip
        for kt in mouse.KT[1:]:
            got = json.loads((OUT / f"bars_{name}_{kt:g}.json").read_text(encoding="utf-8"))
            clear = np.array([g["k"] > line for g in got])
            near = np.array([bool(g["near_k"] and g["near_s"]) for g in got])
            row["settings"].append({
                "kT": kt, "twins": len(got), "clear": 100 * float(clear.mean()),
                "near": 100 * float(near.mean()),
                "clear_and_near": 100 * float((clear & near).mean()),
            })  # fmt: skip
        rows.append(row)
        print(name, "line", round(line, 3), "per s", np.round(row["line_ci"], 3).tolist(), "kT",
              round(line * wait, 3), "from the first 100", round(row["line_first_100"], 3),
              "old false alarms", round(row["interval_above_zero"], 1),
              [(s["kT"], round(s["clear"], 1), round(s["near"], 1), round(s["clear_and_near"], 1))
               for s in row["settings"]], flush=True)  # fmt: skip
    (OUT / "lines.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    {"flat": flat, "score": score}[sys.argv[1]]()
