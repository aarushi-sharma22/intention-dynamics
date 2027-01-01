"""The line again at a fitted s that is outside the range the adopted line covers.

    uv run python scripts/bio/forward_line_again.py

D-441 item 2 and D-442 item 1. The adopted lines hold for s between 0.5 and 2 times the bars' s. For
each dataset in fit_data.json whose fitted s is outside that, 1,000 flat twins are drawn at the
fitted s and the 95th percentile of their fitted k is the line there. No recording is read.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forward_bars as mouse
import forward_lines as lines

OUT = mouse.OUT / "line_again.json"


def main() -> None:
    fits = json.loads((mouse.OUT / "fit_data.json").read_text(encoding="utf-8"))
    out = {}
    for name, f in fits.items():
        share = f["s_over_bars"]
        if f["covered"]:
            continue
        t0 = time.time()
        jobs = [(name, share, i, mouse.BATCH) for i in range(0, mouse.MORE, mouse.BATCH)]
        with Pool(mouse.WORKERS, initializer=lines.table, initargs=(name, share)) as pool:
            got = [g for batch in pool.imap(lines.twins, jobs) for g in batch]
        k, s = np.array([g["k"] for g in got]), np.array([g["s"] for g in got])
        line = float(np.percentile(k, lines.LEVEL))
        rng = np.random.default_rng(0)
        draws = [np.percentile(rng.choice(k, k.size), lines.LEVEL) for _ in range(lines.DRAWS)]
        top = float(np.exp(lines.TABLES[name, share].log_s[-1])) if lines.TABLES else None
        out[name] = {"s": f["s"], "s_over_bars": share, "twins": len(got), "line": line,
                     "line_ci": np.percentile(draws, [2.5, 97.5]).tolist(), "k": f["k"],
                     "clears": bool(f["k"] > line), "s_median": float(np.median(s)),
                     "s_max": float(s.max()), "table_top_s_per_wait": top}  # fmt: skip
        print(name, json.dumps(out[name]), round(time.time() - t0), "s", flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
