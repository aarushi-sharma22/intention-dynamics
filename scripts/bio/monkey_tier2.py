"""(b) of the monkey rules on the read half: k and s from the spread through the wait (D-512).

    uv run python scripts/bio/monkey_tier2.py fit READ_HALF_DIR POSITIONS_DIR     # the fits
    uv run python scripts/bio/monkey_tier2.py lines READ_HALF_DIR POSITIONS_DIR   # flat twins
    uv run python scripts/bio/monkey_tier2.py recover READ_HALF_DIR POSITIONS_DIR # planted twins

The model and the fit are Chen 2021's (D-437, D-442, `src/intention/bio/forward_fit.py`), with two
changes the monkey's design needs, both fixed here before any curve is fitted. First, Monkey W
waits 1.25 or 1.55 s, mixed within each session, and each trial's curve runs to its own go cue. The
state's law does not depend on which wait is coming, so the curve is one curve through 1.55 s, each
50 ms bin from the target's end taking every trial whose wait covers it. The unit is the correct
trials' mean over the last 100 ms of the shorter wait, which most trials have, and the model's curve
is divided by the square of its own value of that mean at the same time. Monkey S is the same with
waits of 1.1 and 1.6 s. Second, the files hold correct trials only, so each target's variance is
taken over its correct trials, and the twins keep only the trials whose state ends on the right
side at their own go cue, as the data do. The model's variance is over all trials, as for Chen, so
what this does to the fit is carried by the twins.

A trial's value in (b) is its position from (a) rescaled so that the shorter wait's trials of each
target sit at 1 over its last 100 ms, signed by target. Each target of a pair is one side. In each
bin, each target's variance across its trials less the session's reading noise r^2, half the
multi-lag intercept over the shorter wait's bins (D-125), is weighted by the precision its trials
and its r^2 give, and the sessions are pooled. A target needs 2 trials in a bin to enter it. k per
second and s per root second in units where the two options are at plus and minus 1 are fitted by
weighted least squares on a grid in those units. s in option spacings is half of that. The interval
is from 1,000 resamples of the sessions.

The flat twins' middle level is the s fitted with k held at zero, the noise at which a twin with no
pull has the monkey's spread, and the levels are 0.5, 0.71, 1, 1.41 and 2 times it (D-506). Each
level has 1,000 twins and its line is the 95th percentile of their k. The line is the highest of
the five. Twins planted at the fitted k and s must give both back within a factor of 1.5 in at
least 80 of 100, extended to 1,000 between 72 and 88 as for Chen. The pairs are fitted apart and
together. Monkey S is fitted the same way and described, with no interval since it has one session.
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass
from functools import cache
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.linalg import expm
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_tier1 as t1

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.float64]
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "monkey_soldado"
BIN_S, TAIL, MIN_TRIALS, V_REF = 0.05, 2, 2, 1.0
RESAMPLES, SEED, LEVEL = 1000, 20261230, 95.0
SHARES = (0.5, 0.71, 1.0, 1.41, 2.0)
FLAT, RECOVER, MORE = 1000, 100, 1000
WORKERS = 3
#: Bins of the curve and of the shorter wait, from the target's end.
SHAPE = {"W": (31, 25), "S": (32, 22)}
FITS = {"together": (0, 1), "45/225": (0,), "135/315": (1,)}


# --- the model's curve, its unit at the shorter wait --------------------------------------------


def curves(k: float, s: float, v0: Array, bins: int, end: int) -> tuple[Array, Array]:
    """For starts N(1, v0) at the first bin's centre: the state's variance at every bin's centre
    over all trials, and the correct trials' mean over the last 100 ms of the first ``end`` bins,
    correct meaning on the right side at the end of bin ``end``."""
    span = bins * BIN_S
    x = ff.positions(1.0 + 4.5 * np.sqrt(v0.max() + s**2 * span))
    half = expm(ff.generator(x, k, s) * BIN_S / 2.0)
    whole = half @ half
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    law = np.diff(norm.cdf(edges[None, :], 1.0, np.sqrt(v0)[:, None]), axis=1)
    var = np.empty((v0.size, bins))
    at: dict[int, Array] = {}
    for b in range(bins):
        if b:
            law = law @ whole
        mean = law @ x
        var[:, b] = law @ x**2 - mean**2
        if end - TAIL <= b < end:
            at[b] = law
    right = half @ np.where(np.abs(x) < 1e-9, 0.5, (x > 0).astype(float))
    good = at[end - 1] @ right
    tails, back = [], right
    for b in range(end - 1, end - 1 - TAIL, -1):
        tails.append(at[b] @ (x * back))
        back = whole @ back
    return var, np.mean(tails, axis=0) / good


def build(bins: int, end: int) -> ff.Table:
    """The fit's table in units of seconds: root k per second and log s per root second."""
    root_k = np.linspace(0.0, 4.0, 33)
    log_s = np.linspace(np.log(0.08), np.log(6.0), 41)
    state = np.concatenate([np.linspace(0.005, 1.0, 20), np.linspace(1.15, 8.0, 24)])
    v = np.linspace(0.01, 3.0, 120)
    grid = np.empty((root_k.size, log_s.size, v.size, bins))
    for i, rk in enumerate(root_k):
        for j, ls in enumerate(log_s):
            var, unit = curves(rk**2, float(np.exp(ls)), state, bins, end)
            seen = var / unit[:, None] ** 2
            for b in range(bins):
                grid[i, j, :, b] = np.interp(v, seen[:, 0], seen[:, b])
    return ff.Table(bins, root_k, log_s, v, grid)


@cache
def plant_start(k: float, s: float, v0: float, bins: int, end: int) -> tuple[float, float]:
    """The state's own starting variance and unit that give a measured V0."""
    state = np.linspace(0.002, 8.0, 500)
    var, unit = curves(k, s, state, bins, end)
    seen = var[:, 0] / unit**2
    return float(np.interp(v0, seen, state)), float(np.interp(v0, seen, unit))


# --- the data's curve ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Part:
    session: str
    total: Array  # by bin, precision times (variance less r^2)
    raw: Array  # by bin, precision times variance
    weight: Array  # by bin, precision


@dataclass(frozen=True)
class Group:
    """One target's trials in one session and pair, for the data or a twin."""

    session: str
    pair: int
    z: Array  # trials x bins from the target's end, nan after each trial's go cue
    short: npt.NDArray[np.bool_]  # the trials of the shorter wait


def part_of(session: str, groups: list[Group], r2: dict[int, float], bins: int) -> Part:
    total, raw, weight = np.zeros(bins), np.zeros(bins), np.zeros(bins)
    for g in groups:
        n = np.isfinite(g.z).sum(axis=0)
        ok = n >= MIN_TRIALS
        var = np.full(bins, np.nan)
        var[ok] = np.nanvar(g.z[:, ok], axis=0, ddof=1)
        prec = np.where(ok, (n - 1.0) / (V_REF + max(r2[g.pair], 0.0)) ** 2, 0.0)
        total += np.where(ok, prec * (var - r2[g.pair]), 0.0)
        raw += np.where(ok, prec * var, 0.0)
        weight += prec
    return Part(session, total, raw, weight)


def scaled(pos: Array, side: Array, short: npt.NDArray[np.bool_], last: Array) -> Array:
    """Positions rescaled so each target's shorter-wait trials sit at 1 over the last 100 ms."""
    hi, lo = last[short & (side > 0)].mean(), last[short & (side < 0)].mean()
    out: Array = side[:, None] * (2 * pos - hi - lo) / (hi - lo)
    return out


def reading(z: Array, end: int) -> float:
    return ff.reading_noise(z[:, :end])


def data_groups(read_dir: Path, pos_dir: Path, monkey: str) -> dict[str, list[Group]]:
    bins = SHAPE[monkey][0]
    out: dict[str, list[Group]] = {}
    for path in sorted(read_dir.glob(f"{monkey}*.npz")):
        d = t1.load(path)
        with np.load(pos_dir / path.name) as f:
            pz = {k: f[k] for k in f.files}
        for p in range(2):
            idx, side = pz[f"p{p}_control_idx"], pz[f"p{p}_control_side"]
            pos = pz[f"p{p}_control_pos"]
            short = d["wait"][idx] == min(t1.WAITS[monkey])
            last = t1.tail(pos, d["go"][idx])
            full = scaled(pos, side, short, last)
            z = np.full((idx.size, bins), np.nan)
            for j, i in enumerate(idx):
                n = min(bins, d["go"][i] - d["end"][i])
                z[j, :n] = full[j, d["end"][i] : d["end"][i] + n]
            for sign in (1, -1):
                mine = side == sign
                out.setdefault(path.stem, []).append(Group(path.stem, p, z[mine], short[mine]))
    return out


def parts_from(groups: dict[str, list[Group]], pairs: tuple[int, ...], bins: int, end: int
               ) -> list[Part]:  # fmt: skip
    out = []
    for sess, gs in groups.items():
        mine = [g for g in gs if g.pair in pairs]
        r2 = {p: reading(np.vstack([g.z for g in mine if g.pair == p]), end) for p in pairs}
        out.append(part_of(sess, mine, r2, bins))
    return out


# --- the fit ------------------------------------------------------------------------------------


def pooled(parts: list[Part]) -> tuple[Array, Array, Array, Array]:
    total = np.array([p.total for p in parts])
    weight = np.array([p.weight for p in parts])
    raw = np.array([p.raw for p in parts]).sum(axis=0) / weight.sum(axis=0)
    return total.sum(axis=0) / weight.sum(axis=0), total, weight, raw


def fit(table: ff.Table, parts: list[Part], resamples: int, seed: int) -> dict[str, Any]:
    curve, total, weight, raw = pooled(parts)
    w = 1.0 / raw**2
    seen = [curve]
    if resamples:
        n = len(parts)
        rng = np.random.default_rng(seed)
        draws = rng.multinomial(n, np.full(n, 1.0 / n), size=resamples).astype(float)
        seen += list((draws @ total) / (draws @ weight))
    ks, ss, miss = table.fit(np.array(seen), w)
    out: dict[str, Any] = {"k": float(ks[0]), "s": float(ss[0]), "v0": float(curve[0]),
                           "curve": curve.tolist(), "misfit_sse": float(miss[0])}  # fmt: skip
    if resamples:
        out["k_ci"] = np.percentile(ks[1:], [2.5, 97.5]).tolist()
        out["s_ci"] = np.percentile(ss[1:], [2.5, 97.5]).tolist()
    out["model"] = model_curve(table, out["k"], out["s"], out["v0"]).tolist()
    return out


def model_curve(table: ff.Table, k: float, s: float, v0: float) -> Array:
    g = table.at(np.array([v0]))[0]
    rk, ls = np.sqrt(k), np.log(s)
    i = int(np.clip(np.searchsorted(table.root_k, rk) - 1, 0, table.root_k.size - 2))
    j = int(np.clip(np.searchsorted(table.log_s, ls) - 1, 0, table.log_s.size - 2))
    a = (rk - table.root_k[i]) / (table.root_k[i + 1] - table.root_k[i])
    b = (ls - table.log_s[j]) / (table.log_s[j + 1] - table.log_s[j])
    out: Array = ((1 - a) * (1 - b) * g[i, j] + a * (1 - b) * g[i + 1, j]
                  + (1 - a) * b * g[i, j + 1] + a * b * g[i + 1, j + 1])  # fmt: skip
    return out


def flat_s(table: ff.Table, parts: list[Part]) -> float:
    """The s that a fit with k held at zero gives: the middle level of the flat twins."""
    curve, _, _, raw = pooled(parts)
    g = table.at(np.array([curve[0]]))[0, 0]  # s x bins at k zero
    fine = np.linspace(table.log_s[0], table.log_s[-1], 2001)
    rows = np.array([np.interp(fine, table.log_s, g[:, b]) for b in range(g.shape[1])]).T
    err = ((rows - curve) ** 2 / raw**2).sum(axis=1)
    return float(np.exp(fine[err.argmin()]))


# --- twins --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Layout:
    """A twin's copy of one target in one session and pair: its trials' bins and r^2."""

    session: str
    pair: int
    covers: npt.NDArray[np.int64]  # bins each trial covers
    short: npt.NDArray[np.bool_]
    r2: float


def layouts(groups: dict[str, list[Group]], pairs: tuple[int, ...], end: int) -> list[Layout]:
    out = []
    for sess, gs in groups.items():
        mine = [g for g in gs if g.pair in pairs]
        r2 = {p: reading(np.vstack([g.z for g in mine if g.pair == p]), end) for p in pairs}
        for g in mine:
            out.append(Layout(sess, g.pair, np.isfinite(g.z).sum(axis=1), g.short, r2[g.pair]))
    return out


def twin_parts(lay: list[Layout], k: float, s: float, v0: float, *, monkey: str,
               rng: np.random.Generator) -> list[Part]:  # fmt: skip
    """One twin read half: every target simulated to its trials' own go cues, kept where the state
    ends on the right side, read with its session's r^2, rescaled and pooled as the data are."""
    bins, end = SHAPE[monkey]
    start, unit = plant_start(k, s, v0, bins, end)
    n = np.array([lo.covers.size for lo in lay])
    total = int(n.sum())
    per = 1 if k == 0 else max(1, int(np.ceil(BIN_S / 2 / min(0.002, 0.01 / k))))
    h = BIN_S / 2 / per
    x = 1.0 + np.sqrt(start) * rng.standard_normal(total)
    centre, edge = np.empty((total, bins)), np.empty((total, bins))
    for b in range(bins):
        centre[:, b] = x
        for half in (0, 1):
            for _ in range(per):
                x = x + 0.5 * k * (x - x**3) * h + s * np.sqrt(h) * rng.standard_normal(total)
            if half == 0:
                edge[:, b] = x  # the bin's far edge, where a go cue falls
    sides: dict[tuple[str, int], list[Group]] = {}
    at = 0
    for i, lo in enumerate(lay):
        m = int(n[i])
        y = centre[at : at + m] + np.sqrt(max(lo.r2, 0.0)) * unit * rng.standard_normal((m, bins))
        y[np.arange(bins)[None, :] >= lo.covers[:, None]] = np.nan
        keep = edge[at : at + m][np.arange(m), lo.covers - 1] > 0
        sides.setdefault((lo.session, lo.pair), []).append(
            Group(lo.session, lo.pair, y[keep], lo.short[keep]))  # fmt: skip
        at += m
    by_session: dict[str, list[Group]] = {}
    for (sess, p), gs in sides.items():
        if len(gs) != 2 or not all(g.short.any() for g in gs):
            continue
        plus, minus = gs[0], gs[1]  # the layouts list each pair's plus target first
        hi = float(np.nanmean(plus.z[plus.short][:, end - TAIL : end]))
        lo_ = -float(np.nanmean(minus.z[minus.short][:, end - TAIL : end]))
        for sign, g in ((1, plus), (-1, minus)):
            z = sign * (2 * sign * g.z - hi - lo_) / (hi - lo_)
            by_session.setdefault(sess, []).append(Group(sess, p, z, g.short))
    out = []
    for sess, gs in by_session.items():
        pairs = sorted({g.pair for g in gs})
        r2 = {q: reading(np.vstack([g.z for g in gs if g.pair == q]), end) for q in pairs}
        out.append(part_of(sess, gs, r2, bins))
    return out


TABLES: dict[str, ff.Table] = {}


def init(monkey: str) -> None:
    TABLES[monkey] = build(*SHAPE[monkey])


def twin_job(job: tuple[str, list[Layout], float, float, float, int, int, int]
             ) -> list[tuple[float, float]]:  # fmt: skip
    monkey, lay, k, s, v0, tag, first, count = job
    out = []
    for i in range(first, first + count):
        rng = np.random.default_rng([SEED, tag, i])
        parts = twin_parts(lay, k, s, v0, monkey=monkey, rng=rng)
        got = fit(TABLES[monkey], parts, 0, i)
        out.append((got["k"], got["s"]))
    return out


def twins(monkey: str, lay: list[Layout], k: float, s: float, v0: float, *, tag: int,
          count: int, pool: Any, first: int = 0) -> list[tuple[float, float]]:  # fmt: skip
    jobs = [(monkey, lay, k, s, v0, tag, a, min(50, first + count - a))
            for a in range(first, first + count, 50)]  # fmt: skip
    got: list[tuple[float, float]] = []
    for batch in pool.imap(twin_job, jobs):
        got += batch
    return got


# --- steps --------------------------------------------------------------------------------------


def step_fit(read_dir: Path, pos_dir: Path) -> dict[str, Any]:
    rec: dict[str, Any] = {}
    for monkey in ("W", "S"):
        t0 = time.time()
        table = build(*SHAPE[monkey])
        print(monkey, "table", round(time.time() - t0, 1), "s", flush=True)
        groups = data_groups(read_dir, pos_dir, monkey)
        for name, pairs in FITS.items():
            parts = parts_from(groups, pairs, *SHAPE[monkey])
            got = fit(table, parts, RESAMPLES if monkey == "W" else 0, SEED)
            got["flat_s"] = flat_s(table, parts)
            got["sessions"] = len(parts)
            got["s_in_option_spacings"] = got["s"] / 2
            got["half_return_s_derived"] = float(np.log(2) / got["k"]) if got["k"] > 0 else None
            rec[f"{monkey} {name}"] = got
            brief = {a: b for a, b in got.items() if a not in ("curve", "model")}
            print(monkey, name, json.dumps(brief), flush=True)
    return rec


def near_share(got: list[tuple[float, float]], k: float, s: float) -> tuple[Array, float]:
    a = np.array(got)
    near = np.abs(np.log(np.maximum(a, 1e-12) / [k, s])) <= np.log(ff.FACTOR)
    return near, 100 * float(near.all(axis=1).mean())


def flat_lines(f: dict[str, Any], lay: list[Layout], tag: int, pool: Any) -> None:
    t0, rows = time.time(), []
    for li, share in enumerate(SHARES):
        got = twins(
            "W", lay, 0.0, share * f["flat_s"], f["v0"], tag=100 * tag + li, count=FLAT, pool=pool
        )
        k = np.array([g[0] for g in got])
        rows.append({"share": share, "s": share * f["flat_s"],
                     "line": float(np.percentile(k, LEVEL)),
                     "k_quartiles": np.percentile(k, [25, 50, 75]).tolist()})  # fmt: skip
        print(tag, rows[-1], round(time.time() - t0), "s", flush=True)
    f["flat_lines"] = rows
    f["line"] = max(r["line"] for r in rows)
    f["clears"] = bool(f["k"] > f["line"])


def recover(f: dict[str, Any], lay: list[Layout], tag: int, pool: Any) -> None:
    if f["k"] <= 0:
        f["recovery"], f["k_read"] = None, False
        return
    got = twins("W", lay, f["k"], f["s"], f["v0"], tag=1000 + tag, count=RECOVER, pool=pool)
    near, pct = near_share(got, f["k"], f["s"])
    if 72 <= pct <= 88:
        got += twins("W", lay, f["k"], f["s"], f["v0"], tag=1000 + tag, count=MORE - RECOVER,
                     pool=pool, first=RECOVER)  # fmt: skip
        near, pct = near_share(got, f["k"], f["s"])
    a = np.array(got)
    f["recovery"] = {"twins": len(got), "percent": pct,
                     "percent_k": 100 * float(near[:, 0].mean()),
                     "percent_s": 100 * float(near[:, 1].mean()),
                     "k_quartiles": np.percentile(a[:, 0], [25, 50, 75]).tolist(),
                     "s_quartiles": np.percentile(a[:, 1], [25, 50, 75]).tolist()}  # fmt: skip
    f["k_read"] = bool(f.get("clears") and pct >= 80)
    print(tag, f["recovery"], flush=True)


def main(cmd: str, read_dir: Path, pos_dir: Path) -> int:
    path = OUT / "tier2.json"
    rec: dict[str, Any] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if cmd == "fit":
        rec = {"rules": "docs/bio/2026-12-20_monkey_rules.md (b)",
               "fits": step_fit(read_dir, pos_dir)}  # fmt: skip
    else:
        groups = data_groups(read_dir, pos_dir, "W")
        with Pool(WORKERS, initializer=init, initargs=("W",)) as pool:
            for tag, (name, pairs) in enumerate(FITS.items()):
                lay = layouts(groups, pairs, SHAPE["W"][1])
                step = flat_lines if cmd == "lines" else recover
                step(rec["fits"][f"W {name}"], lay, tag, pool)
                path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("fit", "lines", "recover"):
        raise SystemExit(str(__doc__))
    raise SystemExit(main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])))
