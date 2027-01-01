"""The reading noise r of every dataset the bars use, from the counts and r^2 already on file.

    uv run python scripts/bio/forward_read_noise.py

r is read in each recording from the scatter within a trial (docs/forward_model_spec.md section 3).
This gives the median over recordings with a 95% interval over animals, in option spacing for the
mouse and in degrees for the angle of the fly. It reads layout.json and layout_fly.json only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forward_bars as mouse
import forward_bars_fly as fly


def main() -> None:
    sets = {n: [(r["animal"], r["r2"]) for r in d["sessions"]]
            for n, d in mouse.read_layout().items()}  # fmt: skip
    for n, d in fly.read_layout().items():
        sets[n] = [(r["animal"], r["r2"][0]) for r in d["recordings"]]
    out = {}
    for name, rows in sets.items():
        who = np.array([str(a) for a, _ in rows])
        r = np.sqrt(np.maximum([v for _, v in rows], 0.0))
        r = r if name in mouse.NOISE else np.rad2deg(r)
        names, rng = np.unique(who), np.random.default_rng(0)
        draws = [np.median(np.concatenate([r[who == a] for a in rng.choice(names, names.size)]))
                 for _ in range(mouse.RESAMPLES)]  # fmt: skip
        ci = np.percentile(draws, [2.5, 97.5]).tolist()
        out[name] = {"median": float(np.median(r)), "ci": ci, "recordings": len(r),
                     "animals": int(names.size)}  # fmt: skip
        print(name, json.dumps(out[name]))
    text = json.dumps(out, indent=1) + "\n"
    (mouse.OUT / "read_noise.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
