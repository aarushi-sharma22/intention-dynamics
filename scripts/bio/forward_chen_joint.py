"""The third declared check on Chen 2021 (docs/bio/2026-12-17_chen_joint_offset_check.md, D-446,
D-447, D-448). `lick`, `valley`, `time` and `twins` use simulated data only. `data` opens the read
half.

    uv run python scripts/bio/forward_chen_joint.py lick   # the lick test on each form
    uv run python scripts/bio/forward_chen_joint.py valley # what a flat valley predicts
    uv run python scripts/bio/forward_chen_joint.py time   # seconds a simulated dataset
    uv run python scripts/bio/forward_chen_joint.py twins  # recovery and the two lines
    uv run python scripts/bio/forward_chen_joint.py data   # the fit and the lick test
    uv run python scripts/bio/forward_chen_joint.py fitted # simulated, at the values data gave
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from typing import Any

import dynamics_fit as d399
import forward_bars as mouse
import forward_chen_offset as before
import forward_chen_outputs as chen
import numpy as np

from intention.bio import forward_fit as ff
from intention.bio import forward_joint as fj

NAME, WORKERS = "chen2021", 2
OUT = mouse.OUT / "chen_joint.json"
K, S, FIRST, BARS_S = 3.375, 1.1154734530681407, 0.3056893901782889, 0.893  # D-443, D-437
OFFSETS, NEAR_O, BAR = (0.0, 0.1, 0.2), 0.05, 80
TABLE: dict[str, fj.Table] = {}

#: name, k, s, the offset's variance, whether the lick follows it, the flat half width
FORMS: tuple[tuple[str, float, float, float, bool, float], ...] = (
    ("two wells, no offset", K, S, 0.0, False, 0.0),
    ("offset in the recording, 0.05", K, S, 0.05, False, 0.0),
    ("offset in the recording, 0.1", K, S, 0.1, False, 0.0),
    ("offset in the recording, 0.2", K, S, 0.2, False, 0.0),
    ("stable points moved by the offset, 0.1", K, S, 0.1, True, 0.0),
    ("stable points moved by the offset, 0.2", K, S, 0.2, True, 0.0),
    ("flat valley, 0.3 to each side", K, 0.9, 0.0, False, 0.3),
    ("flat valley, 0.5 to each side", K, 0.7, 0.0, False, 0.5),
)


def layout() -> tuple[dict[str, Any], list[ff.Layout]]:
    d = mouse.read_layout()[NAME]
    return d, [ff.Layout(a["animal"], a["right"], a["left"], a["r2"]) for a in d["sessions"]]


def drift(x: np.ndarray, k: float, width: float) -> np.ndarray:
    """The two-well pull, or with ``width`` none within it of each stable point and the same shape
    outside, reaching zero at the valley's edges and at the midpoint."""
    if width == 0:
        out: np.ndarray = 0.5 * k * (x - x**3)
        return out
    a = np.abs(x)
    inner, outer = a < 1 - width, a > 1 + width
    edge = np.where(inner, 1 - width, 1 + width)
    out = np.where(inner | outer, 0.5 * k * (a - a**3 / edge**2), 0.0) * np.sign(x)
    return out


STARTS: dict[tuple[float, float, float, bool, float], tuple[float, float]] = {}


def begin(form: tuple[float, float, float, bool, float]) -> tuple[float, float]:
    """The state's starting variance and the unit that give the measured first bin of 0.306, the
    offset's variance counted in it, over the fitted bins."""
    if form not in STARTS:
        k, s, offset, follows, width = form
        d, _ = layout()
        n, per, unit = 100_000, 10, 0.95
        h = d["bin_s"] / per
        for turn in range(5):
            rng = np.random.default_rng([449, turn])
            x = 1.0 + unit * np.sqrt(FIRST - offset) * rng.standard_normal(n)
            o = unit * np.sqrt(offset) * rng.standard_normal(n) if follows else np.zeros(n)
            last = [x]
            for _ in range(d["bins"] - 1):
                for _ in range(per):
                    x = x + drift(x, k, width) * h + s * np.sqrt(h) * rng.standard_normal(n)
                last = [*last[-1:], x]
            unit = float(np.mean(last, axis=0)[x + o > 0].mean() + o[x + o > 0].mean())
        STARTS[form] = ((FIRST - offset) * unit**2, unit)
    return STARTS[form]


def lick_job(job: tuple[tuple[Any, ...], int, int]) -> list[float]:
    """One simulated dataset of one form: the two weights, the correct rate, the covariance."""
    (_, k, s, offset, follows, width), which, i = job
    d, rows = layout()
    n = np.array([m for a in rows for m in (a.right, a.left)])
    cell = np.repeat(np.arange(n.size), n)
    r = np.sqrt(np.maximum(np.repeat([a.r2 for a in rows], 2), 0.0))[cell]
    rng = np.random.default_rng([447, which, i])
    start, unit = begin((k, s, offset, follows, width))
    x = 1.0 + np.sqrt(start) * rng.standard_normal(cell.size)
    o = unit * np.sqrt(offset) * rng.standard_normal(cell.size)
    per = 25
    h = d["bin_s"] / per
    y = np.empty((cell.size, d["bins"]))
    for b in range(d["bins"]):
        y[:, b] = x
        if b < d["bins"] - 1:
            for _ in range(per):
                x = x + drift(x, k, width) * h + s * np.sqrt(h) * rng.standard_normal(x.size)
    ok = (x + o if follows else x) > 0
    y += o[:, None] + unit * r[:, None] * rng.standard_normal(y.shape)
    train = ok & (rng.random(cell.size) < 0.5)
    return [*fj.lick_weights(y, ok, train, cell), float(ok.mean())]


def lick(pool: Any, forms: tuple[Any, ...] = FORMS, key: int = 0) -> dict[str, Any]:
    out, count = {}, 100
    for which, form in enumerate(forms, start=key):
        got = np.array(pool.map(lick_job, [(form, which, i) for i in range(count)], chunksize=2))
        early = got[:, 1]
        out[form[0]] = {
            "datasets": count, "early": float(np.median(early)),
            "early_middle_95": np.percentile(early, [2.5, 97.5]).tolist(),
            "end": float(np.median(got[:, 0])), "correct": float(got[:, 2].mean()),
        }  # fmt: skip
        print(form[0], out[form[0]], flush=True)
    return out


def fitted(pool: Any, row: dict[str, Any]) -> dict[str, Any]:
    """The lick test at the k, s and O that the read half gave, beside the result. The regions were
    fixed before and do not move."""
    k, s, o = row["k"], row["s"], row["offset"]
    return lick(pool, (
        ("fitted, offset in the recording", k, s, o, False, 0.0),
        ("fitted, stable points moved by the offset", k, s, o, True, 0.0),
    ), 100)  # fmt: skip


#: Flat valleys tried by hand for D-448 item 2, none of them fitted: the half width and s.
VALLEYS = ((0.0, S), (0.3, 0.9), (0.5, 0.7), (0.7, 0.7), (0.9, 0.7))
WAIT_S, TAIL_S = 1.7, 0.4  # the wait and the own-choice share's window, as in the spec


def valley_job(job: tuple[float, float, bool]) -> dict[str, Any]:
    """One valley at k of 3.38, from a start of 0.306 in the state's own unit, as first simulated,
    or with ``matched`` from the start that gives the measured first bin. The correct rate and the
    own-choice share are read at the end of the wait. The spreads and the covariance of the first
    and last fifths are read over the fitted bins, whose first is the start."""
    width, s, matched = job
    rng = np.random.default_rng([448, round(100 * width)])
    n, per, h = 200_000, 10, 0.005
    start = begin((K, s, 0.0, False, width))[0] if matched else FIRST
    x = 1.0 + np.sqrt(start) * rng.standard_normal(n)
    seen = [x]
    for _ in range(round(WAIT_S / (per * h))):
        for _ in range(per):
            x = x + drift(x, K, width) * h + s * np.sqrt(h) * rng.standard_normal(n)
        seen.append(x)
    y, ok = np.stack(seen), x > 0
    steps = round(TAIL_S / (per * h))
    w = np.ones(steps) / steps  # the last 0.4 s, or with ``matched`` the spec's trapezoid rule
    if matched:
        w = np.concatenate([[0.5], np.ones(steps - 1), [0.5]]) / steps
    tail = w @ y[-len(w) :]
    good, bad = float(tail[ok].mean()), float(tail[~ok].mean())
    bins = layout()[0]["bins"]
    fifth, y = bins // 5, y[:bins]
    unit2 = float(y[-ff.TAIL_BINS :, y[-1] > 0].mean()) ** 2
    both = np.cov(y[:fifth].mean(0), y[-fifth:].mean(0))
    return {"half_width": width, "s": s, "correct": float(ok.mean()),
            "own_choice": (good - bad) / (2.0 * good), "matched_start": matched,
            "first_bin_spread": start / unit2,
            "last_bin_spread": float(y[-1].var()) / unit2,
            "first_last_covariance": float(both[0, 1]) / unit2}  # fmt: skip


def valley(pool: Any) -> list[dict[str, Any]]:
    jobs = [(*v, matched) for matched in (False, True) for v in VALLEYS]
    out: list[dict[str, Any]] = pool.map(valley_job, jobs, chunksize=1)
    for row in out:
        print({a: round(b, 3) for a, b in row.items()}, flush=True)
    return out


def table() -> fj.Table:
    if "t" not in TABLE:
        TABLE["t"] = fj.Table.build(layout()[0]["bins"])
    return TABLE["t"]


def twins(job: tuple[str, float, float, float, int, int]) -> list[list[float]]:
    """Datasets at one plant, its offset in the recording, each fitted as the data would be."""
    key, k, s, offset, first, count = job
    d, rows = layout()
    plant = ff.Plant(k, s, FIRST - offset, offset)
    out = []
    for i in range(first, first + count):
        seed = [i, 446, sum(map(ord, key)), round(1000 * s), round(1000 * offset)]
        rng = np.random.default_rng(seed)
        parts = ff.twin_sessions(rows, plant, d["bins"], d["bin_s"], rng, "offset")
        out.append([*fj.fit_parts(table(), parts, d["bin_s"])])
    return out


def many(pool: Any, key: str, plant: tuple[float, float, float], count: int) -> np.ndarray:
    size = 20
    jobs = [(key, *plant, i, min(size, count - i)) for i in range(0, count, size)]
    return np.array([x for b in pool.imap(twins, jobs) for x in b])


def line(x: np.ndarray) -> dict[str, float]:
    """The 95th percentile, a dataset that no k and s can meet counting as the highest."""
    full = np.where(np.isfinite(x), x, np.inf)
    return {"line": float(np.quantile(full, 0.95, method="higher")), "median":
            float(np.median(full)), "not_met": int((~np.isfinite(x)).sum())}  # fmt: skip


def recovered(got: np.ndarray, k: float, s: float, offset: float) -> dict[str, Any]:
    near = np.abs(np.log(np.maximum(got[:, :2], 1e-12) / [k, s])) <= np.log(ff.FACTOR)
    close = np.abs(got[:, 2] - offset) <= NEAR_O
    every = near.all(axis=1) & close
    return {
        "k": k, "s": s, "offset": offset, "datasets": len(got), "all_three": int(every.sum()),
        "k_back": int(near[:, 0].sum()), "s_back": int(near[:, 1].sum()),
        "offset_back": int(close.sum()), "not_met": int((~np.isfinite(got[:, 0])).sum()),
        "fitted": {n: np.nanpercentile(got[:, j], [2.5, 50, 97.5]).tolist()
                   for j, n in enumerate(("k", "s", "offset", "first_bin"))},
    }  # fmt: skip


def stage(pool: Any) -> dict[str, Any]:
    t0, out = time.time(), {"recovery": [], "k_line": [], "offset_line": {}}
    for offset in OFFSETS:
        out["recovery"].append(recovered(many(pool, "back", (K, S, offset), 100), K, S, offset))
        print(out["recovery"][-1], round(time.time() - t0), "s", flush=True)
    out["holds"] = all(r["all_three"] >= BAR for r in out["recovery"])
    none = many(pool, "none", (K, S, 0.0), 1000)
    out["offset_line"] = line(none[:, 2])
    print("offset line", out["offset_line"], round(time.time() - t0), "s", flush=True)
    for scale in (0.5, 1.0, 2.0):
        for offset in (0.0, 0.2):
            got = many(pool, "flat", (0.0, scale * BARS_S, offset), 1000)
            out["k_line"].append({"s": scale * BARS_S, "offset": offset, **line(got[:, 0])})
            print("k line", out["k_line"][-1], round(time.time() - t0), "s", flush=True)
    out["k_line_highest"] = max(r["line"] for r in out["k_line"])
    out["seconds"] = round(time.time() - t0, 1)
    return out


def read_session(sid: str) -> tuple[ff.Session, dict[str, Any]] | None:
    """A read-half session's part of the fit, and its trials for the lick test."""
    got = mouse.positions(NAME, sid)
    if got is None:
        return None
    part = ff.session_part(got["animal"], got["z"], got["side"], got["correct"], got["train"],
                           "offset")  # fmt: skip
    return None if part is None else (part, got)


def lick_of_the_mice(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The two weights on the read half, with intervals over mice."""
    n = [g["side"].size for g in rows]
    y = np.concatenate([g["side"][:, None] * g["z"] for g in rows])
    ok, train = (np.concatenate([g[key] for g in rows]) for key in ("correct", "train"))
    cell = np.concatenate([2 * i + (g["side"] < 0) for i, g in enumerate(rows)]).astype(np.int64)
    animals = sorted({g["animal"] for g in rows})
    who = np.repeat([animals.index(g["animal"]) for g in rows], n)
    end, early = fj.lick_weights(y, ok, train, cell)
    pick = np.random.default_rng(447).multinomial(
        len(animals), np.full(len(animals), 1 / len(animals)), mouse.RESAMPLES
    )
    drawn = np.array([fj.lick_weights(y, ok, train, cell, p[who].astype(float)) for p in pick])
    return {"end": end, "early": early, "trials": len(y), "mice": len(animals),
            "end_ci": np.percentile(drawn[:, 0], [2.5, 97.5]).tolist(),
            "early_ci": np.percentile(drawn[:, 1], [2.5, 97.5]).tolist()}  # fmt: skip


#: The four regions of D-448, fixed from the simulated intervals before the read half was opened.
MOVED, NO_OFFSET_TOP, RECORDING_TOP = (-0.18, 0.03), 0.18, -0.38


def region(low: float, high: float) -> str:
    """What the interval of the early position's weight is recorded as."""
    if high < MOVED[0] and low <= RECORDING_TOP:
        return "a read-out term beside r"
    if low > NO_OFFSET_TOP:
        return "part of the state, with extent"
    if low > RECORDING_TOP and high <= NO_OFFSET_TOP and low <= MOVED[1] and high >= MOVED[0]:
        return "part of the state, no extent shown"
    return "not settled"


def data(pool: Any, held: dict[str, Any]) -> dict[str, Any]:
    """The joint fit on the read half, its recovery, the two misses and the lick test."""
    d, _ = layout()
    got = [g for g in pool.map(read_session, d399.sessions(NAME), chunksize=1) if g is not None]
    parts = [g[0] for g in got]
    k, s, offset, first = fj.fit_parts(table(), parts, d["bin_s"])
    total, fixed, weight, w = fj.measured(parts)
    n = weight.size
    pick = np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), mouse.RESAMPLES)
    span = d["bins"] * d["bin_s"]
    boot = []
    for p in pick:
        curve = (p @ total) / (p @ weight)
        one = table().fit(curve, float((p @ fixed) / (p @ weight)), w)
        boot.append([one[0] / span, one[1] / np.sqrt(span), one[2], curve[0]])
    draws = np.array(boot)
    met = draws[np.isfinite(draws[:, 0])]
    out: dict[str, Any] = {
        "k": k, "s": s, "offset": offset, "first_bin": first, "resamples_met": len(met),
        **{f"{name}_ci": np.percentile(met[:, j], [2.5, 97.5]).tolist()
           for j, name in enumerate(("k", "s", "offset"))},
        "recovery": recovered(many(pool, "data", (k, s, offset), 100), k, s, offset),
    }  # fmt: skip
    out["read"] = bool(k > held["k_line_highest"] and out["recovery"]["all_three"] >= BAR)
    out["offset_present"] = bool(
        out["read"] and offset > held["offset_line"]["line"] and out["offset_ci"][0] > 0
    )
    best = chen.whole(np.array([k, s, max(first - offset, 0.002)]))
    state = np.column_stack([met[:, :2], np.maximum(met[:, 3] - met[:, 2], 0.002)])
    every = pool.map(chen.whole, state, chunksize=10)
    for key in ("correct", "own_choice"):
        out[key] = {"value": best[key], "ci": chen.spread_of([e[key] for e in every])}
    out["closes"] = before.closed(out["own_choice"]["ci"], out["correct"]["ci"])
    out["lick"] = lick_of_the_mice([g[1] for g in got])
    out["lick"]["region"] = region(*out["lick"]["early_ci"])
    return out


def timing() -> None:
    t = time.time()
    table()
    print("table", round(time.time() - t, 1), "s", flush=True)
    for key, plant in (("back", (K, S, 0.1)), ("flat", (0.0, BARS_S, 0.2))):
        t = time.time()
        got = twins((key, *plant, 90_000, 4))
        print(key, plant, round((time.time() - t) / 4, 2), "s a dataset", np.round(got, 3).tolist(),
              flush=True)  # fmt: skip


def main(what: str) -> None:
    if what == "time":
        timing()
        return
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if what == "data" and not out.get("twins", {}).get("holds"):
        raise SystemExit("the simulated stage has to hold first")
    with Pool(WORKERS) as pool:
        if what == "data":
            out[what] = data(pool, out["twins"])
        elif what == "fitted":
            out[what] = fitted(pool, out["data"])
        else:
            out[what] = {"lick": lick, "twins": stage, "valley": valley}[what](pool)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
