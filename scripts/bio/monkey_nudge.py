"""(c) of the monkey rules on the read half: the nudge-size gate and its twin power (D-512).

    uv run python scripts/bio/monkey_nudge.py gate READ_HALF_DIR POSITIONS_DIR
    uv run python scripts/bio/monkey_nudge.py power

``gate`` reads, for each condition, target and wait, the mean position from 200 to 300 ms after
the pulse's start on trials with current less that on trials without current at the same target and
wait, along the target's pair line in that pair's noise unit from (a). Each cell's trials with
current are split in two at random, and so are the trials without current of each target and wait
in a session, which every condition of the session shares, so that no trial's noise sits in both
halves of a product. A condition's size is the root of the mean over its cells of the product of
the two halves' displacements, and a cell needs a trial in each half on both sides. The bar is 0.5
noise units. The spread of trials without current in the same window, in noise units, and its
correlation with the last 100 ms before the go cue are written beside, for the twins.

``power`` runs the twins of item 5 on the conditions that pass, with the read half's trial counts in
each cell and the window spread and correlation measured by ``gate``. A twin cell's two halves
carry the planted nudge, drawn for each cell with a spread of 0.5 noise units, at the window and a
share of it at the last 100 ms. Planted to return, the share is the exponential of minus k times
0.6 s on the shorter wait and 0.9 s on the longer, the times (d) item 4 of the rules uses, and
planted to stay it is 1. (d) is read on each set as the rules give it: the slope of the late
shifts on the early ones with each half the other's instrument, over all passing cells, its
interval leaving one session out at a time with Student's t on sessions less one. k is (b)'s where
(b) reads one and otherwise Chen 2021's 3.38 per second, with 1.47 to 6.10 swept beside it. The
40% check of D-512 is the same twins at 3.38, with each condition's nudge drawn at its measured
size, read as (d) item 3 reads W's two delays: the shorter wait's share less the longer's, called
above zero when its interval, the two intervals' half-widths added in quadrature, lies above zero.
Each session's share left at each wait is the planted one plus a draw with the spread between
sessions of 0.05, 0.09 or 0.168, drawn apart for the two waits, and with one draw shared by both
waits beside it. Beside the check, the share left is also planted over the gaps between the
centres of the two windows, 0.45 and 0.75 s, in place of the 0.6 and 0.9 s of (d) item 4.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_tier1 as t1

Array = npt.NDArray[np.float64]
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "monkey_soldado"
SEED, SETS = 20261231, 2000
WINDOW = (t1.edge(0.2), t1.edge(0.3))  # bins from 200 to 300 ms after the pulse's start
BAR = 0.5
CHEN_K, CHEN_SWEEP = 3.38, (1.47, 2.2, 3.38, 4.5, 6.10)
LEFT_T = {"short": 0.6, "long": 0.9}  # (d) item 4
#: The gaps between the centres of the window of (c) and of the last 100 ms, a check beside.
WINDOW_GAPS = {"short": 0.45, "long": 0.75}
SPREADS = (0.0, 0.05, 0.09, 0.168)
POWER_FLOOR = 0.40
PULSES_S = (0.5, 0.6, 0.7)


def halves(n: int, rng: np.random.Generator) -> npt.NDArray[np.bool_]:
    first = np.zeros(n, dtype=bool)
    first[rng.permutation(n)[: n // 2]] = True
    return first


def settings(d: dict[str, Any]) -> list[tuple[float, float | None]]:
    """The settings a cell is read within: the wait in W, and the pulse time with it in S, whose
    six settings are three pulse times by two waits (D-513)."""
    if d["monkey"] == "W":
        return [(w, None) for w in t1.WAITS["W"]]
    return [(w, pre) for w in t1.WAITS["S"] for pre in PULSES_S]


def in_setting(d: dict[str, Any], idx: npt.NDArray[np.int64], angle: int, wait: float,
               pre: float | None) -> npt.NDArray[np.bool_]:  # fmt: skip
    here = (d["angle"][idx] == angle) & (d["wait"][idx] == wait)
    if pre is not None:
        here &= np.isclose(d["pre_s"][idx], pre)
    out: npt.NDArray[np.bool_] = here
    return out


def session_cells(d: dict[str, Any], pz: dict[str, Any], si: int, *, by_pre: bool
                  ) -> tuple[dict[str, list[dict[str, Any]]], Array]:  # fmt: skip
    """Each condition's cells with the two halves' displacements in the window of (c), and the
    window and last 100 ms deviations of the trials without current about their cells' means."""
    short_wait = min(t1.WAITS[d["monkey"]])
    sets_ = settings(d) if by_pre else [(w, None) for w in t1.WAITS[d["monkey"]]]
    cells: dict[str, list[dict[str, Any]]] = {}
    spread_dev: list[Array] = []
    for p, pair in enumerate(t1.PAIRS):
        unit = float(pz[f"p{p}_unit"])
        ci, cpos = pz[f"p{p}_control_idx"], pz[f"p{p}_control_pos"] / unit
        ui, upos = pz[f"p{p}_current_idx"], pz[f"p{p}_current_pos"] / unit
        c_early = cpos[:, WINDOW[0] : WINDOW[1]].mean(axis=1)
        c_late = t1.tail(cpos, d["go"][ci])
        u_early = upos[:, WINDOW[0] : WINDOW[1]].mean(axis=1)
        for angle in pair:
            for wait, pre in sets_:
                here = in_setting(d, ci, angle, wait, pre)
                if here.sum() >= 2:
                    e, la = c_early[here], c_late[here]
                    spread_dev.append(np.column_stack([e - e.mean(), la - la.mean()]))
                key = [SEED, si, angle, round(1000 * wait)]
                if pre is not None:
                    key.append(round(1000 * pre))
                ctrl_first = halves(int(here.sum()), np.random.default_rng(key))
                ctrl, ctrl_at = c_early[here], np.flatnonzero(here)
                for cond in sorted(set(d["cond"][ui])):
                    mine = (d["cond"][ui] == cond) & in_setting(d, ui, angle, wait, pre)
                    n_cur = int(mine.sum())
                    cond_key = [*key, *map(int, cond.split("-"))]
                    cur_first = halves(n_cur, np.random.default_rng(cond_key))
                    row: dict[str, Any] = {"pair": p, "angle": angle, "wait": wait, "pre": pre,
                                           "short": wait == short_wait, "current": n_cur,
                                           "control": int(here.sum())}  # fmt: skip
                    cur, cur_at = u_early[mine], np.flatnonzero(mine)
                    ok = min(cur_first.sum(), (~cur_first).sum(), ctrl_first.sum(),
                             (~ctrl_first).sum()) > 0  # fmt: skip
                    if ok:
                        row["d1"] = float(cur[cur_first].mean() - ctrl[ctrl_first].mean())
                        row["d2"] = float(cur[~cur_first].mean() - ctrl[~ctrl_first].mean())
                        row["d_all"] = float(cur.mean() - ctrl.mean())
                        # places in the pair's lists of trials with and without current
                        row["halves"] = {
                            "current": [cur_at[cur_first].tolist(), cur_at[~cur_first].tolist()],
                            "control": [ctrl_at[ctrl_first].tolist(),
                                        ctrl_at[~ctrl_first].tolist()],
                        }  # fmt: skip
                    cells.setdefault(cond, []).append(row)
    return cells, np.vstack(spread_dev)


def condition_rows(cells: dict[str, list[dict[str, Any]]], stem: str, monkey: str
                   ) -> list[dict[str, Any]]:  # fmt: skip
    out = []
    for cond, rows in sorted(cells.items()):
        used = [r for r in rows if "d1" in r]
        prod = float(np.mean([r["d1"] * r["d2"] for r in used]))
        size = float(np.sqrt(max(prod, 0.0)))
        out.append({"session": stem, "monkey": monkey, "condition": cond, "mean_product": prod,
                    "size": size, "passes": size >= BAR, "cells_used": len(used),
                    "cells": rows})  # fmt: skip
    return out


def gate(read_dir: Path, pos_dir: Path) -> dict[str, Any]:
    tier1 = json.loads((OUT / "tier1.json").read_text(encoding="utf-8"))
    rec: dict[str, Any] = {"bar": BAR, "window_s": [0.2, 0.3], "seed": SEED, "conditions": [],
                           "window_spread": {}, "S_pulse_times_pooled": []}  # fmt: skip
    files = sorted(read_dir.glob("*.npz"))
    for si, path in enumerate(files):
        d = t1.load(path)
        with np.load(pos_dir / path.name) as f:
            pz = {k: f[k] for k in f.files}
        for p, pair in enumerate(t1.PAIRS):
            got = tier1["sessions"][path.stem][f"{pair[0]}/{pair[1]}"]["noise_unit"]
            assert np.isclose(float(pz[f"p{p}_unit"]), got)
        cells, dev = session_cells(d, pz, si, by_pre=True)
        rec["window_spread"][path.stem] = {
            "early_sd_noise_units": float(np.sqrt((dev[:, 0] ** 2).mean())),
            "late_sd_noise_units": float(np.sqrt((dev[:, 1] ** 2).mean())),
            "correlation": float(np.corrcoef(dev[:, 0], dev[:, 1])[0, 1]),
        }
        rec["conditions"] += condition_rows(cells, path.stem, d["monkey"])
        if d["monkey"] == "S":  # as first reported at 2759da5 (D-513)
            pooled, _ = session_cells(d, pz, si, by_pre=False)
            for c in condition_rows(pooled, path.stem, "S"):
                rec["S_pulse_times_pooled"].append({k: c[k] for k in ("condition", "size",
                                                    "passes", "cells_used")})  # fmt: skip
    for monkey, of in (("W", 30), ("S", 4)):
        mine = [c for c in rec["conditions"] if c["monkey"] == monkey]
        assert len(mine) == of
        rec[f"{monkey}_passing"] = sum(c["passes"] for c in mine)
        rec[f"{monkey}_of"] = of
        rec[f"{monkey}_sizes"] = sorted(c["size"] for c in mine)
    w = [v for k, v in rec["window_spread"].items() if k.startswith("W")]
    rec["W_window_spread_mean"] = {k: float(np.mean([v[k] for v in w])) for k in w[0]}
    return rec


# --- twins of item 5 and of the 40% check --------------------------------------------------------


def layout(rec: dict[str, Any], monkey: str = "W") -> list[dict[str, Any]]:
    """The passing conditions with each cell's counts, and the shared trials without current."""
    out = []
    for c in rec["conditions"]:
        if c["monkey"] == monkey and c["passes"]:
            cells = [r for r in c["cells"] if "d1" in r]
            out.append({"session": c["session"], "size": c["size"], "cells": cells})
    return out


def draw_halves(rng: np.random.Generator, n: Array, sd_e: float, rho: float) -> tuple[Array, ...]:
    """Half means of early and late noise for halves of ``n`` trials: sets x len(n) x 2 halves."""
    m = np.stack([np.floor(n / 2), n - np.floor(n / 2)], axis=-1)
    a = rng.standard_normal((SETS, *m.shape))
    b = rng.standard_normal((SETS, *m.shape))
    early = sd_e * a / np.sqrt(m)
    late = (rho * a + np.sqrt(1 - rho**2) * b) / np.sqrt(m)
    return early, late


def read_d(early: Array, late: Array, sess: npt.NDArray[np.int64]) -> tuple[Array, Array]:
    """(d) item 1 on sets x cells x 2 halves: the slope and its interval's half-width."""
    num = late[..., 0] * early[..., 1] + late[..., 1] * early[..., 0]
    den = 2 * early[..., 0] * early[..., 1]
    ids = np.unique(sess)
    if ids.size < 2:
        nan = np.full(early.shape[0], np.nan)
        return num.sum(1) / den.sum(1), nan
    by_n = np.stack([num[:, sess == i].sum(1) for i in ids], axis=1)
    by_d = np.stack([den[:, sess == i].sum(1) for i in ids], axis=1)
    est = by_n.sum(1) / by_d.sum(1)
    out = (by_n.sum(1, keepdims=True) - by_n) / (by_d.sum(1, keepdims=True) - by_d)
    s = ids.size
    se = np.sqrt((s - 1) / s * ((out - out.mean(1, keepdims=True)) ** 2).sum(1))
    return est, student.ppf(0.975, s - 1) * se


def sets(lay: list[dict[str, Any]], spread: dict[str, float], *, k: float | None, sizes: str,
         sd_between: float = 0.0, shared: bool = False, seed: int,
         gaps: dict[str, float] = LEFT_T) -> dict[str, Any]:  # fmt: skip
    """Early and late shifts of every passing cell over the sets. ``k`` None plants a stay."""
    rng = np.random.default_rng(seed)
    cells = [(c["session"], c["size"], r) for c in lay for r in c["cells"]]
    sess_names = sorted({c[0] for c in cells})
    sess = np.array([sess_names.index(c[0]) for c in cells])
    short = np.array([bool(c[2]["short"]) for c in cells], dtype=bool)
    sd_e, rho = spread["early_sd_noise_units"], spread["correlation"]
    cur_e, cur_l = draw_halves(rng, np.array([c[2]["current"] for c in cells], float), sd_e, rho)
    keys = sorted({(c[0], c[2]["angle"], c[2]["wait"]) for c in cells})
    ctrl_n = np.array([next(c[2]["control"] for c in cells if (c[0], c[2]["angle"],
                       c[2]["wait"]) == key) for key in keys], float)  # fmt: skip
    ctl_e, ctl_l = draw_halves(rng, ctrl_n, sd_e, rho)
    which = np.array([keys.index((c[0], c[2]["angle"], c[2]["wait"])) for c in cells])
    size = np.array([BAR if sizes == "bar" else c[1] for c in cells])
    push = size[None, :, None] * rng.standard_normal((SETS, len(cells), 1))
    if k is None:
        left = np.ones((SETS, len(cells)))
    else:
        gap_s = np.array([gaps["short" if c[2]["short"] else "long"] for c in cells])
        base = np.exp(-k * gap_s)
        n_s = len(sess_names)
        if shared:
            off = sd_between * rng.standard_normal((SETS, n_s, 1)).repeat(2, axis=2)
        else:
            off = sd_between * rng.standard_normal((SETS, n_s, 2))
        left = base[None, :] + off[:, sess, (~short).astype(int)]
    early = push + cur_e - ctl_e[:, which]
    late = left[..., None] * push + cur_l - ctl_l[:, which]
    return {"early": early, "late": late, "sess": sess, "short": short}


def calls(got: dict[str, Any]) -> dict[str, float]:
    est, half = read_d(got["early"], got["late"], got["sess"])
    ok = np.isfinite(half)
    return {"returned": float((ok & (est + half < 0.5)).mean()),
            "carried": float((ok & (est - half > 0.5)).mean())}  # fmt: skip


def two_delays(got: dict[str, Any]) -> float:
    """The share of sets in which the shorter wait's share less the longer's lies above zero."""
    out = []
    for part in (got["short"], ~got["short"]):
        if not part.any():
            return 0.0
        out.append(read_d(got["early"][:, part], got["late"][:, part], got["sess"][part]))
    gap, width = out[0][0] - out[1][0], np.hypot(out[0][1], out[1][1])
    return float((np.isfinite(width) & (gap - width > 0)).mean())


def power(rec: dict[str, Any], tier2: dict[str, Any]) -> dict[str, Any]:
    lay = layout(rec)
    spread = rec["W_window_spread_mean"]
    f = tier2["fits"]["W together"]
    k_b = f["k"] if f.get("k_read") else None
    out: dict[str, Any] = {"passing": len(lay), "k_from_b": k_b, "spread": spread, "sets": SETS}
    if not lay:
        out["item_5"] = "no condition passes, so (d) cannot be judged (item 6)"
        out["check_40"] = "no condition passes, so the two-delay comparison is not a test"
        return out
    ks = [k_b] if k_b is not None else list(CHEN_SWEEP)
    rows = []
    for i, k in enumerate(ks):
        ret = calls(sets(lay, spread, k=k, sizes="bar", seed=SEED + 10 * i))
        stay = calls(sets(lay, spread, k=None, sizes="bar", seed=SEED + 10 * i + 1))
        rows.append({"k": k, "return_called_returned": ret["returned"],
                     "stay_called_carried": stay["carried"],
                     "return_called_carried": ret["carried"],
                     "stay_called_returned": stay["returned"],
                     "either_wrong": ret["carried"] + stay["returned"]})  # fmt: skip
    out["item_5"] = rows
    check = []
    for j, sd in enumerate(SPREADS):
        row: dict[str, Any] = {"spread_between_sessions": sd}
        for shared in (False, True):
            got = sets(lay, spread, k=CHEN_K, sizes="measured", sd_between=sd, shared=shared,
                       seed=SEED + 1000 + 10 * j + shared)  # fmt: skip
            row["shared" if shared else "apart"] = two_delays(got)
        check.append(row)
    out["check_40"] = check
    realistic = [r for r in check if r["spread_between_sessions"] > 0]
    out["check_40_met"] = all(r["apart"] >= POWER_FLOOR for r in realistic)
    out["check_40_met_shared"] = all(r["shared"] >= POWER_FLOOR for r in realistic)
    out["check_40_at_the_window_gaps"] = [
        {"spread_between_sessions": sd, "gaps_s": WINDOW_GAPS,
         "apart": two_delays(sets(lay, spread, k=CHEN_K, sizes="measured", sd_between=sd,
                                  seed=SEED + 1000 + 10 * j, gaps=WINDOW_GAPS))}
        for j, sd in enumerate(SPREADS)
    ]  # fmt: skip
    return out


def main(cmd: str, args: list[str]) -> int:
    path = OUT / "nudge.json"
    if cmd == "gate":
        rec = gate(Path(args[0]), Path(args[1]))
    else:
        rec = json.loads(path.read_text(encoding="utf-8"))
        tier2 = json.loads((OUT / "tier2.json").read_text(encoding="utf-8"))
        rec["power"] = power(rec, tier2)
    path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    brief = {k: v for k, v in rec.items() if k not in ("conditions", "window_spread")}
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("gate", "power"):
        raise SystemExit(str(__doc__))
    raise SystemExit(main(sys.argv[1], sys.argv[2:]))
