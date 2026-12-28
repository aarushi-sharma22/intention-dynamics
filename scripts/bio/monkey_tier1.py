"""(a) of the monkey rules on the read half: the line for each pair of opposite targets (D-512).

    uv run python scripts/bio/monkey_tier1.py run READ_HALF_DIR POSITIONS_DIR

READ_HALF_DIR holds the files `monkey_read_half.py` wrote. For each session and each pair of
opposite targets, 45 and 225 degrees and 135 and 315 degrees, the square roots of the counts in the
six 50 ms bins before the go cue on trials without current are fitted to the side by ridge
regression, each bin a row and each electrode a column, with an intercept. Each trial is read by
the fit made without it, one trial left out at a time. The ridge penalty is not set by the rules.
It is chosen inside each fit by five folds of the training trials, the trials' places in sorted
order taken in turn, from 11 values spaced evenly in log from 0.1 to 10,000, by the squared error.
Trials with current never enter a fit, and are read on the mean of the session's fitted lines.

A trial's position is its reading less the midpoint of the two targets' mean readings over the
last 100 ms, over their difference, so the targets' means sit at plus and minus a half. The noise
unit is the spread of single trials' last 100 ms about their target's mean. A trial is told right in
a window when its reading lies on its own target's side of the midpoint of the other trials' two
target means in that window, so every call is made without the trial. The windows are 100 ms from
the target's end, each read on the trials whose wait covers it, and the last 100 ms before each
trial's own go cue. The sides are dealt 400 times within each session, every fit is made again on
each deal, and a window's line is the 95th percentile of the share told right averaged over Monkey
W's sessions. Monkey S is read the same way and described.

The positions are written to POSITIONS_DIR for (b) and (c), outside the repository.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "monkey_soldado" / "tier1.json"
PAIRS = ((45, 225), (135, 315))
WAITS = {"W": (1.25, 1.55), "S": (1.1, 1.6)}
BIN_S, START_S = 0.05, -0.8
FIT_BINS, TAIL = 6, 2  # 300 ms fitted, 100 ms read
ALPHAS = np.logspace(-1, 4, 11)
INNER = 5
DEALS, LEVEL, SEED = 400, 95.0, 20261229
FROM_WINDOW = 3  # windows from 300 ms after the target's end must pass (D-508)
SHARE_FLOOR = 0.10
WORKERS = 3
Array = npt.NDArray[np.float64]


def edge(t: float) -> int:
    return round((t - START_S) / BIN_S)


def load(path: Path) -> dict[str, Any]:
    with np.load(path) as f:
        d = {k: f[k] for k in f.files}
    monkey = "S" if path.stem.startswith("S") else "W"
    wait = np.array([min(WAITS[monkey], key=lambda w: abs(w - (g + p)))
                     for g, p in zip(d["go_s"], d["pre_s"], strict=True)])  # fmt: skip
    d["monkey"], d["wait"] = monkey, wait
    d["end"] = np.array([edge(-p) for p in d["pre_s"]])  # the target's end, a bin index
    d["go"] = np.array([edge(w - p) for w, p in zip(wait, d["pre_s"], strict=True)])
    assert (d["go"] <= d["bins"]).all()
    d["root"] = np.sqrt(np.maximum(d["counts"], 0).astype(float))
    return d


def ridge(x: Array, y: Array, alpha: float) -> tuple[Array, float]:
    mx, my = x.mean(axis=0), y.mean()
    u, s, vt = np.linalg.svd(x - mx, full_matrices=False)
    w = vt.T @ (s / (s**2 + alpha) * (u.T @ (y - my)))
    return w, float(my - mx @ w)


def line(x: Array, y: Array, trial: npt.NDArray[np.int64]) -> tuple[Array, float]:
    """The ridge line on rows ``x``, its penalty chosen by inner folds over trials."""
    ids = np.unique(trial)
    fold = {t: i % INNER for i, t in enumerate(ids)}
    rows_fold = np.array([fold[t] for t in trial])
    err = np.zeros(ALPHAS.size)
    for f in range(INNER):
        test = rows_fold == f
        if not test.any() or test.all():
            continue
        mx, my = x[~test].mean(axis=0), y[~test].mean()
        u, s, vt = np.linalg.svd(x[~test] - mx, full_matrices=False)
        uy = u.T @ (y[~test] - my)
        w = vt.T @ ((s / (s**2 + ALPHAS[:, None])) * uy).T
        pred = (x[test] - mx) @ w + my
        err += ((pred - y[test][:, None]) ** 2).sum(axis=0)
    return ridge(x, y, float(ALPHAS[err.argmin()]))


def readings(d: dict[str, Any], idx: npt.NDArray[np.int64], side: Array) -> dict[str, Any]:
    """Each control trial of ``idx`` read by the line fitted without it, on every bin, and the
    mean line. ``side`` is plus or minus 1 for each trial of ``idx``."""
    rows = [d["root"][i][:, d["go"][i] - FIT_BINS : d["go"][i]].T for i in idx]
    x = np.concatenate(rows)
    y = np.repeat(side, FIT_BINS)
    trial = np.repeat(np.arange(idx.size), FIT_BINS)
    width = d["root"].shape[2]
    out = np.full((idx.size, width), np.nan)
    ws, bs = [], []
    for j in range(idx.size):
        keep = trial != j
        w, b = line(x[keep], y[keep], trial[keep])
        ws.append(w)
        bs.append(b)
        out[j, : d["go"][idx[j]]] = d["root"][idx[j]][:, : d["go"][idx[j]]].T @ w + b
    return {"read": out, "w": np.mean(ws, axis=0), "b": float(np.mean(bs))}


def tail(read: Array, go: npt.NDArray[np.int64]) -> Array:
    return np.array([r[g - TAIL : g].mean() for r, g in zip(read, go, strict=True)])


def told(value: Array, side: Array) -> Array:
    """Each trial on its own side of the midpoint of the other trials' two means, the line's
    plus side being the first target's: 1 or 0, nan where it cannot be read."""
    out = np.full(value.size, np.nan)
    ok = np.isfinite(value)
    for j in np.flatnonzero(ok):
        rest = ok.copy()
        rest[j] = False
        a, b = rest & (side > 0), rest & (side < 0)
        if a.any() and b.any():
            mid = (value[a].mean() + value[b].mean()) / 2
            out[j] = float((value[j] - mid) * side[j] > 0)
    return out


def windows(d: dict[str, Any], idx: npt.NDArray[np.int64], read: Array, side: Array) -> Array:
    """The share told right in each 100 ms window from the target's end, nan where too few."""
    n = max(round((w / BIN_S) / TAIL) for w in WAITS[d["monkey"]]) + 1
    out = np.full(n, np.nan)
    for k in range(n):
        val = np.full(idx.size, np.nan)
        for j, i in enumerate(idx):
            a = d["end"][i] + TAIL * k
            if a + TAIL <= d["go"][i]:
                val[j] = read[j, a : a + TAIL].mean()
        got = told(val, side)
        if np.isfinite(got).sum() >= 4:
            out[k] = np.nanmean(got)
    return out


def pair_read(d: dict[str, Any], pair: tuple[int, int], side_override: Array | None = None
              ) -> dict[str, Any]:  # fmt: skip
    idx = np.flatnonzero(d["control"] & np.isin(d["angle"], pair))
    side = np.where(d["angle"][idx] == pair[0], 1.0, -1.0)
    if side_override is not None:
        side = side_override
    got = readings(d, idx, side)
    last = told(tail(got["read"], d["go"][idx]), side)
    return {"idx": idx, "side": side, **got, "last": float(np.nanmean(last)),
            "windows": windows(d, idx, got["read"], side)}  # fmt: skip


def deal_one(d: dict[str, Any], si: int, p: int, k: int) -> tuple[float, list[float]]:
    """One deal of the sides among a pair's trials without current, every fit made again."""
    idx = np.flatnonzero(d["control"] & np.isin(d["angle"], PAIRS[p]))
    side = np.where(d["angle"][idx] == PAIRS[p][0], 1.0, -1.0)
    dealt = np.random.default_rng([SEED, si, p, k]).permutation(side)
    got = pair_read(d, PAIRS[p], dealt)
    return got["last"], got["windows"].tolist()


def deal_batch(job: tuple[str, int, int, int, int]) -> list[tuple[float, list[float]]]:
    path, si, p, first, count = job
    d = load(Path(path))
    return [deal_one(d, si, p, k) for k in range(first, first + count)]


def position(d: dict[str, Any], got: dict[str, Any]) -> dict[str, Any]:
    """The affine map to positions, the noise unit, and every trial's positions on all bins."""
    idx, side = got["idx"], got["side"]
    t = tail(got["read"], d["go"][idx])
    ma, mb = t[side > 0].mean(), t[side < 0].mean()
    mid, gap = (ma + mb) / 2, ma - mb
    pos = (got["read"] - mid) / gap
    pt = (t - mid) / gap
    dev = np.concatenate([pt[side > 0] - pt[side > 0].mean(), pt[side < 0] - pt[side < 0].mean()])
    unit = float(np.sqrt((dev**2).sum() / (dev.size - 2)))
    cur = np.flatnonzero(~d["control"] & np.isin(d["angle"], got["pair"]))
    width = d["root"].shape[2]
    cpos = np.full((cur.size, width), np.nan)
    for j, i in enumerate(cur):
        g = d["go"][i]
        cpos[j, :g] = (d["root"][i][:, :g].T @ got["w"] + got["b"] - mid) / gap
    return {"gap": float(gap), "mid": float(mid), "unit": unit, "control_idx": idx,
            "control_side": side, "control_pos": pos, "current_idx": cur,
            "current_pos": cpos}  # fmt: skip


def run(read_dir: str, pos_dir: str) -> int:
    t0 = time.time()
    files = sorted(Path(read_dir).glob("*.npz"))
    out_dir = Path(pos_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rec: dict[str, Any] = {"rules": "docs/bio/2026-12-20_monkey_rules.md (a)", "deals": DEALS,
                           "seed": SEED, "alphas": ALPHAS.tolist(), "sessions": {}}  # fmt: skip
    real: dict[tuple[str, int], dict[str, Any]] = {}
    for path in files:
        d = load(path)
        save: dict[str, Any] = {}
        for p, pair in enumerate(PAIRS):
            got = pair_read(d, pair)
            got["pair"] = pair
            real[path.stem, p] = got
            pos = position(d, got)
            for k, v in pos.items():
                save[f"p{p}_{k}"] = v
            rec["sessions"].setdefault(path.stem, {})[f"{pair[0]}/{pair[1]}"] = {
                "trials": int(got["idx"].size), "last_100ms_told_right": got["last"],
                "windows_told_right": got["windows"].tolist(), "noise_unit": pos["unit"],
                "separation_in_noise_units": 1.0 / pos["unit"],
                "current_trials": int(pos["current_idx"].size),
            }  # fmt: skip
        np.savez_compressed(out_dir / f"{path.stem}.npz", **save)
        print(path.stem, round(time.time() - t0, 1), "s", flush=True)
    jobs = [(str(path), si, p, a, 20) for si, path in enumerate(files)
            for p in range(len(PAIRS)) for a in range(0, DEALS, 20)]  # fmt: skip
    null: Null = {}
    with Pool(WORKERS) as pool:
        for job, got_batch in zip(jobs, pool.imap(deal_batch, jobs), strict=True):
            null.setdefault((Path(job[0]).stem, job[2]), []).extend(got_batch)
    print("deals", round(time.time() - t0, 1), "s", flush=True)
    rec["bars"] = bars(files, real, null)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rec["bars"], indent=1))
    return 0


Null = dict[tuple[str, int], list[tuple[float, list[float]]]]


def bars(files: list[Path], real: dict[tuple[str, int], dict[str, Any]], null: Null
         ) -> dict[str, Any]:  # fmt: skip
    out: dict[str, Any] = {}
    w_names = [f.stem for f in files if f.stem.startswith("W")]
    s_names = [f.stem for f in files if f.stem.startswith("S")]
    for p, pair in enumerate(PAIRS):
        last = np.array([real[n, p]["last"] for n in w_names])
        lo, hi = (last.mean() - 0.5) + np.array([-1, 1]) * student.ppf(0.975, last.size - 1) * (
            last.std(ddof=1) / np.sqrt(last.size))  # fmt: skip
        dealt_last = np.array([[g[0] for g in null[n, p]] for n in w_names]).mean(axis=0)
        win = np.array([real[n, p]["windows"] for n in w_names])
        dealt_win = np.array([[g[1] for g in null[n, p]] for n in w_names])  # sess x deals x win
        win_mean = np.nanmean(win, axis=0)
        win_line = np.nanpercentile(np.nanmean(dealt_win, axis=0), LEVEL, axis=0)
        k0 = FROM_WINDOW
        passes_w = [bool(a > b) for a, b in zip(win_mean[k0:], win_line[k0:], strict=True)
                    if np.isfinite(a)]  # fmt: skip
        line_last = float(np.percentile(dealt_last, LEVEL))
        out[f"{pair[0]}/{pair[1]}"] = {
            "W_last_100ms_share": float(last.mean()),
            "W_share_less_half": float(last.mean() - 0.5),
            "W_t_interval": [float(lo), float(hi)],
            "W_dealt_line": line_last,
            "W_by_session": last.tolist(),
            "W_windows_share": win_mean.tolist(),
            "W_windows_line": win_line.tolist(),
            "window_start_s": [TAIL * BIN_S * k for k in range(win_mean.size)],
            "bar_last": bool(lo >= SHARE_FLOOR and last.mean() > line_last),
            "bar_windows_from_300ms": bool(all(passes_w)),
            "S_last_100ms_share": [real[n, p]["last"] for n in s_names],
            "S_windows_share": [real[n, p]["windows"].tolist() for n in s_names],
            "S_dealt_line_last": [
                float(np.percentile([g[0] for g in null[n, p]], LEVEL)) for n in s_names
            ],
        }
        out[f"{pair[0]}/{pair[1]}"]["tier1"] = bool(
            out[f"{pair[0]}/{pair[1]}"]["bar_last"]
            and out[f"{pair[0]}/{pair[1]}"]["bar_windows_from_300ms"])  # fmt: skip
    return out


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(sys.argv[2], sys.argv[3]))
