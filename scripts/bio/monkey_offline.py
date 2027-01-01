"""(f) of the monkey rules on the read half: the off-line push, a control beside (c) (D-513).

    uv run python scripts/bio/monkey_offline.py run READ_HALF_DIR POSITIONS_DIR

The cells and the two halves of each cell are (c)'s, read from
reports/bio/monkey_soldado/nudge.json, so (f) and (c) share every trial's half. A trial's population
state in the window of (c), 200 to 300 ms after the pulse's start, is its square-root counts on the
session's electrodes averaged over the window's two bins. A half's shift is its trials with current
less its trials without current in the same cell. The part along the line is the shift's component
on the direction of the session's mean line for the pair from (a), and the off-line shift is what is
left.

A condition's size is the root of the mean over its cells of the dot product of the two halves'
off-line shifts, each cell in units of the spread per direction of its pair's trials without current
in the off-line directions: their variance about their cells' means, summed over those directions
and divided by their number. Beside it, the same with each cell in units of the spread along its own
off-line shift, the direction of the two halves' sum. The ratio is the off-line shift over the
along-line shift, both in square-root counts: the root of the mean dot product of the halves'
off-line shifts over the root of the mean product of their along-line parts, which are (c)'s
displacements taken back to square-root counts along the mean line. (c) read its trials without
current on their own leave-one-out lines, which no fit that saw them made. The mean line was fitted
on them, so a read of them on it leans toward their own target, by 0.23 noise units on average in
W's first five sessions, and the largest difference from (c) in noise units is written as a check of
that and not of an error.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_nudge as nu
import monkey_tier1 as t1

Array = npt.NDArray[np.float64]
OUT = nu.OUT / "offline.json"


def window_state(d: dict[str, Any], idx: npt.NDArray[np.int64]) -> Array:
    out: Array = d["root"][idx][:, :, nu.WINDOW[0] : nu.WINDOW[1]].mean(axis=2)
    return out


def off_line(v: Array, unit_dir: Array) -> Array:
    """``v`` less its part along the unit vector, for one shift or rows of them."""
    out: Array = (
        v - np.outer(v @ unit_dir, unit_dir) if v.ndim == 2 else v - (v @ unit_dir) * unit_dir
    )
    return out


def pair_space(d: dict[str, Any], pair: tuple[int, int], cells: list[dict[str, Any]]
               ) -> dict[str, Any]:  # fmt: skip
    """The pair's mean line, its trials' window states and the off-line spread of its trials
    without current about their cells' means."""
    got = t1.pair_read(d, pair)
    w = got["w"]
    ci = np.flatnonzero(d["control"] & np.isin(d["angle"], pair))
    ui = np.flatnonzero(~d["control"] & np.isin(d["angle"], pair))
    assert np.array_equal(ci, got["idx"])
    xc, xu = window_state(d, ci), window_state(d, ui)
    direction = w / np.linalg.norm(w)
    dev, groups = [], 0
    for key in {(r["angle"], r["wait"], r["pre"]) for r in cells}:
        here = nu.in_setting(d, ci, key[0], key[1], key[2])
        if here.sum() >= 2:
            dev.append(xc[here] - xc[here].mean(axis=0))
            groups += 1
    rows = off_line(np.vstack(dev), direction)
    cov = rows.T @ rows / (rows.shape[0] - groups)
    per_dir = float(np.trace(cov)) / (w.size - 1)
    return {"w": w, "direction": direction, "xc": xc, "xu": xu, "cov": cov, "per_dir": per_dir}


def run(read_dir: Path, pos_dir: Path) -> int:
    nudge = json.loads((nu.OUT / "nudge.json").read_text(encoding="utf-8"))
    files = sorted(read_dir.glob("*.npz"))
    rec: dict[str, Any] = {"rules": "docs/bio/2026-12-20_monkey_rules.md (f)", "conditions": []}
    for path in files:
        d = t1.load(path)
        with np.load(pos_dir / path.name) as f:
            pz = {k: f[k] for k in f.files}
        mine = [c for c in nudge["conditions"] if c["session"] == path.stem]
        spaces = {p: pair_space(d, pair, [r for c in mine for r in c["cells"] if r["pair"] == p])
                  for p, pair in enumerate(t1.PAIRS)}  # fmt: skip
        for c in mine:
            off_units, off_own, off_raw, along_raw = [], [], [], []
            check: list[float] = []
            for r in c["cells"]:
                if "halves" not in r:
                    continue
                sp = spaces[r["pair"]]
                shift = []
                for h in (0, 1):
                    cur = sp["xu"][r["halves"]["current"][h]].mean(axis=0)
                    ctl = sp["xc"][r["halves"]["control"][h]].mean(axis=0)
                    shift.append(cur - ctl)
                scale = np.linalg.norm(sp["w"]) / float(pz[f"p{r['pair']}_gap"]) / float(
                    pz[f"p{r['pair']}_unit"])  # fmt: skip
                along = [r["d1"] / scale, r["d2"] / scale]
                mean_line = [float(s @ sp["direction"]) * scale for s in shift]
                check.append(max(abs(mean_line[0] - r["d1"]), abs(mean_line[1] - r["d2"])))
                off = [off_line(s, sp["direction"]) for s in shift]
                dot = float(off[0] @ off[1])
                own = off[0] + off[1]
                own = own / np.linalg.norm(own)
                off_units.append(dot / sp["per_dir"])
                off_own.append(dot / float(own @ sp["cov"] @ own))
                off_raw.append(dot)
                along_raw.append(along[0] * along[1])
            size = float(np.sqrt(max(float(np.mean(off_units)), 0.0)))
            raw_off, raw_along = float(np.mean(off_raw)), float(np.mean(along_raw))
            rec["conditions"].append({
                "session": c["session"], "monkey": c["monkey"], "condition": c["condition"],
                "size_c": c["size"], "passes_c": c["passes"], "cells_used": len(off_units),
                "size_f": size,
                "size_f_along_own_direction": float(np.sqrt(max(float(np.mean(off_own)), 0.0))),
                "off_over_along": (float(np.sqrt(max(raw_off, 0.0)) / np.sqrt(raw_along))
                                   if raw_along > 0 else None),
                "electrodes": int(spaces[0]["w"].size),
                "check_mean_line_less_c_max_noise_units": max(check) if check else None,
            })  # fmt: skip
    for monkey in ("W", "S"):
        rows = [c for c in rec["conditions"] if c["monkey"] == monkey]
        ratios = [c["off_over_along"] for c in rows if c["off_over_along"] is not None]
        rec[f"{monkey}_summary"] = {
            "size_f_median": float(np.median([c["size_f"] for c in rows])),
            "size_f_range": [min(c["size_f"] for c in rows), max(c["size_f"] for c in rows)],
            "size_f_own_median": float(np.median([c["size_f_along_own_direction"] for c in rows])),
            "ratio_median": float(np.median(ratios)) if ratios else None,
            "ratio_range": [min(ratios), max(ratios)] if ratios else None,
            "ratio_not_defined": sum(c["off_over_along"] is None for c in rows),
            "ratio_median_passing_c": float(np.median([c["off_over_along"] for c in rows
                                                       if c["passes_c"] and c["off_over_along"]
                                                       is not None])),
        }  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in rec.items() if k != "conditions"}, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(Path(sys.argv[2]), Path(sys.argv[3])))
