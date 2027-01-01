"""(d) of the monkey rules on the read half: what is left of a nudge, on passing conditions (D-513).

    uv run python scripts/bio/monkey_share.py run READ_HALF_DIR POSITIONS_DIR

The cells, their two halves and the early shifts are (c)'s, from
reports/bio/monkey_soldado/nudge.json. A half's late shift is the mean position over the last 100 ms
before each trial's go cue of its trials with current less that of its trials without current, along
the same line in the same noise unit, the trials without current read on their own leave-one-out
lines as in (c). The share left is the slope of the late shifts on the early shifts over the passing
conditions' cells, each half's early shift the instrument for the other's late shift, and its 95%
interval leaves out one session at a time, with Student's t on the sessions less one. "Returned"
when the upper end is below 0.5, "carried" when the lower end is above 0.5, and "cannot tell"
otherwise. W's two delays are read the same way on each wait's cells and compared, the difference's
interval taking the two half-widths in quadrature, as description on both halves (D-513). S's share
is described at each pulse time.

Added as description (D-513 item 2): for each passing condition, setting and pair, the common shift
is the mean of the two targets' shifts and the differential shift half of the first target's less
the second's, positive when the two move apart. Their shares of the measured displacement are the
sums of their two halves' products over their sum, which splits the mean product (c)'s size is the
root of. They are not defined where either sum is below zero. The slope is read on each part in the
same way, beside the registered call.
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
OUT = nu.OUT / "share_left.json"
SAME_MARGIN = 0.08  # D-508


def late_shifts(nudge: dict[str, Any], read_dir: Path, pos_dir: Path) -> list[dict[str, Any]]:
    """Every passing condition's cells with both halves' early and late shifts."""
    out = []
    for path in sorted(read_dir.glob("*.npz")):
        d = t1.load(path)
        with np.load(pos_dir / path.name) as f:
            pz = {k: f[k] for k in f.files}
        late = {}
        for p in range(len(t1.PAIRS)):
            unit = float(pz[f"p{p}_unit"])
            ci, ui = pz[f"p{p}_control_idx"], pz[f"p{p}_current_idx"]
            late[p] = (t1.tail(pz[f"p{p}_control_pos"] / unit, d["go"][ci]),
                       t1.tail(pz[f"p{p}_current_pos"] / unit, d["go"][ui]))  # fmt: skip
        for c in nudge["conditions"]:
            if c["session"] != path.stem or not c["passes"]:
                continue
            for r in c["cells"]:
                if "halves" not in r:
                    continue
                ctl, cur = late[r["pair"]]
                lh = [float(cur[r["halves"]["current"][h]].mean()
                            - ctl[r["halves"]["control"][h]].mean()) for h in (0, 1)]  # fmt: skip
                out.append({"session": c["session"], "monkey": c["monkey"],
                            "condition": c["condition"], "pair": r["pair"], "angle": r["angle"],
                            "wait": r["wait"], "pre": r["pre"], "short": r["short"],
                            "early": [r["d1"], r["d2"]], "late": lh})  # fmt: skip
    return out


def slope(rows: list[dict[str, Any]], early: str = "early", late: str = "late") -> dict[str, Any]:
    """The share left with its interval over sessions, and the call."""
    if not rows:
        return {"cells": 0}
    e = np.array([r[early] for r in rows])[None]
    la = np.array([r[late] for r in rows])[None]
    names = sorted({r["session"] for r in rows})
    sess = np.array([names.index(r["session"]) for r in rows])
    est, half = (float(v[0]) for v in nu.read_d(e, la, sess))
    out: dict[str, Any] = {"cells": len(rows), "sessions": len(names), "share_left": est}
    if np.isfinite(half):
        lo, hi = est - half, est + half
        out["interval"] = [lo, hi]
        out["call"] = "returned" if hi < 0.5 else "carried" if lo > 0.5 else "cannot tell"
    return out


def parts(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The common and differential shifts of each condition, setting and pair with both targets."""
    by: dict[tuple[Any, ...], dict[int, dict[str, Any]]] = {}
    for r in rows:
        key = (r["session"], r["condition"], r["pair"], r["wait"], r["pre"])
        by.setdefault(key, {})[r["angle"]] = r
    out = []
    for key, two in by.items():
        if len(two) != 2:
            continue
        first, second = (two[a] for a in t1.PAIRS[key[2]])
        row: dict[str, Any] = {"session": key[0], "condition": key[1], "short": first["short"],
                               "pre": key[4]}  # fmt: skip
        for name, sign in (("common", 1.0), ("differential", -1.0)):
            for when in ("early", "late"):
                row[f"{name}_{when}"] = [(first[when][h] + sign * second[when][h]) / 2
                                         for h in (0, 1)]  # fmt: skip
        out.append(row)
    return out


def shares(rows: list[dict[str, Any]]) -> dict[str, Any]:
    common = sum(r["common_early"][0] * r["common_early"][1] for r in rows)
    diff = sum(r["differential_early"][0] * r["differential_early"][1] for r in rows)
    total = common + diff
    signed = [float(np.mean(r["differential_early"])) for r in rows]
    return {"pairs_of_cells": len(rows), "common_product": common, "differential_product": diff,
            "common_share": common / total if min(common, diff) >= 0 < total else None,
            "differential_share": diff / total if min(common, diff) >= 0 < total else None,
            "differential_mean_signed": float(np.mean(signed)) if rows else None}  # fmt: skip


def run(read_dir: Path, pos_dir: Path) -> int:
    nudge = json.loads((nu.OUT / "nudge.json").read_text(encoding="utf-8"))
    rows = late_shifts(nudge, read_dir, pos_dir)
    w = [r for r in rows if r["monkey"] == "W"]
    s = [r for r in rows if r["monkey"] == "S"]
    rec: dict[str, Any] = {"rules": "docs/bio/2026-12-20_monkey_rules.md (d)",
                           "item_5_power_beside": nudge["power"]["item_5"]}  # fmt: skip
    rec["W_registered"] = slope(w)
    short, long_ = slope([r for r in w if r["short"]]), slope([r for r in w if not r["short"]])
    rec["W_by_wait"] = {"short_1.25": short, "long_1.55": long_}
    if "interval" in short and "interval" in long_:
        gap = short["share_left"] - long_["share_left"]
        width = float(np.hypot(*(0.5 * (x["interval"][1] - x["interval"][0])
                                 for x in (short, long_))))  # fmt: skip
        lo, hi = gap - width, gap + width
        reading = ("above zero" if lo > 0 else "the same at both times"
                   if lo >= -SAME_MARGIN and hi <= SAME_MARGIN else "cannot tell")  # fmt: skip
        rec["W_two_delays"] = {"difference": gap, "interval": [lo, hi], "reading": reading,
                               "status": "description on both halves (D-513)"}  # fmt: skip
    pw = parts(w)
    rec["W_parts"] = {"shares": shares(pw),
                      "common_slope": slope(pw, "common_early", "common_late"),
                      "differential_slope": slope(pw, "differential_early", "differential_late"),
                      "by_condition": {f"{r0['session']} {r0['condition']}": shares(
                          [r for r in pw if (r["session"], r["condition"]) ==
                           (r0["session"], r0["condition"])]) for r0 in pw}}  # fmt: skip
    rec["S_described"] = {"all": slope(s) | {"note": "one session, no interval"},
                          "by_pulse_time": {f"{pre:g}": slope([r for r in s if r["pre"] == pre])
                                            for pre in nu.PULSES_S},
                          "by_wait": {f"{wt:g}": slope([r for r in s if r["wait"] == wt])
                                      for wt in t1.WAITS["S"]},
                          "parts": shares(parts(s))}  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    brief = {k: v for k, v in rec.items() if k not in ("item_5_power_beside",)}
    brief["W_parts"] = {k: v for k, v in rec["W_parts"].items() if k != "by_condition"}
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(Path(sys.argv[2]), Path(sys.argv[3])))
