"""ALM with the other areas of DANDI 000363 against ALM alone, stage by stage
(docs/bio/2026-12-17_map_areas_rules.md and _split_half.md, D-449 to D-451).

    uv run python scripts/bio/map_areas.py known    # gates 1 and 2, ALM alone, files on disk
    uv run python scripts/bio/map_areas.py counts   # units in each area, streamed, no spike read
    uv run python scripts/bio/map_areas.py planted  # gate 3, simulated units at the real counts
    uv run python scripts/bio/map_areas.py check    # the streamed counts against the store, on ALM
    uv run python scripts/bio/map_areas.py spikes   # outside units' counts, about 4 GB streamed
    uv run python scripts/bio/map_areas.py test     # the test, its second run, the description

``spikes`` runs only when gates 1 to 3 have passed. It keeps the counts of outside units in 50 ms
bins on the test's own trials, under data/processed/map2024_areas/, and no source file.
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass, replace
from functools import partial
from multiprocessing import Pool as Workers
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as bars

from intention.bio import areas
from intention.bio.data import map2024
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import _rates
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection

DATASET, WORKERS = "map2024", 2
OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "areas"
KEPT = PROCESSED_ROOT / "map2024_areas"
#: Gate 3's simulated state: Chen 2021's k and s of record, and the starting variance that the
#: rules' simulation used, over the wait's 20 bins.
K, S, START, BINS, RUNS, SPLITS = 3.375, 1.115, 0.35, 20, 100, 4
SETS = {"four areas": areas.AREAS, "without the medulla": areas.AREAS[:3]}


@dataclass(frozen=True)
class Case:
    """One planted case: whether ALM and the other areas share one state, how much the lick follows
    each, its own noise, how much a unit outside ALM carries beside one in ALM, and the variance of
    slow noise that all ALM units share."""

    one: bool
    others: float = 0.0
    lick: float = 1.3
    carries: float = 1.0
    own: float = 0.0


CASES = {
    "one state, units equally good": Case(one=True),
    "two states, units equally good": Case(one=False, others=1.0, lick=0.3),
    "one state, weaker tie to the lick": Case(one=True, lick=2.5),
    "one state, other units worse": Case(one=True, carries=0.3),
    "one state, slow noise of ALM's own": Case(one=True, own=0.1),
    "two states, other units worse": Case(one=False, others=1.0, lick=0.3, carries=0.3),
    "two states, weak tie to the lick": Case(one=False, others=1.0, lick=4.0),
    "two states, others a third of the drive": Case(one=False, others=0.5, lick=0.8),
}


def session_rates(sid: str) -> areas.Rates:
    """The session's ALM rates on the trials that the forward model's fit uses, and no others."""
    s = read_session(PROCESSED_ROOT / DATASET / f"{sid}.npz")
    sample, delay = d399.SPANS[DATASET]
    span = sample + delay
    rows, _ = d399.ROWS[DATASET](s)
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    correct = s.trials["outcome"][rows] == "correct"
    cut = s.trials["t_go"][rows] - span
    counts = analysis_set.base_counts(s, rows, cut, round(span / BASE_BIN_S), BASE_BIN_S)
    rates, _ = _rates(counts, analysis_set.recording(s, rows), bars.RAW)
    step = bars.RAW.bin_s
    starts = np.arange(rates.shape[2]) * step
    inside = starts + step <= span + 1e-9
    seed = reading.seed_of(DATASET, sid, "training")
    marked = np.zeros(rows.size, dtype=bool)
    marked[projection.split(side, correct, bars.RAW.train_fraction, seed)] = True
    return areas.Rates(
        s.sidecar.subject_id, sid, rates, side, correct, marked,
        (starts >= span - bars.RAW.window_s - 1e-9) & inside,
        (starts >= span - bars.RAW.end_s - 1e-9) & inside,
        (starts >= sample + d399.SETTLE_S - 1e-9) & inside,
    )  # fmt: skip


def trials_of(sid: str) -> tuple[Any, Any, int]:
    """The session's trials in the test: their ids, where the bins start after each trial's start,
    and the number of bins. They are the rows of ``session_rates``, in its order."""
    s = read_session(PROCESSED_ROOT / DATASET / f"{sid}.npz")
    span = sum(d399.SPANS[DATASET])
    rows, _ = d399.ROWS[DATASET](s)
    return (
        s.trials["trial_id"][rows].astype(np.int64),
        s.trials["t_go"][rows] - span,
        round(span / bars.RAW.bin_s),
    )


def known_session(sid: str) -> tuple[str, Any]:
    """The session's mouse, and its moments with ALM's own units dealt into two groups."""
    s = session_rates(sid)
    units = np.arange(s.rates.shape[0])
    z, same = areas.coordinate(s, units), bars.positions(DATASET, sid)
    if z is None or same is None or not np.allclose(z, same["z"]):
        raise ValueError(f"{sid}: the coordinate is not the one in use")
    rng = np.random.default_rng([451, 1, reading.seed_of(DATASET, sid, "units")])
    return s.animal, areas.moments(s, units, None, rng)


def record(got: areas.Result) -> dict[str, Any]:
    names = ("slope_alm", "slope_others", "S", "T")
    return {
        n: [float(got.value[i]), float(got.low[i]), float(got.high[i])] for i, n in enumerate(names)
    } | {"sessions": got.sessions, "mice": got.mice}


def known() -> None:
    """Gate 1, ALM's own units dealt into two groups, and gate 2, ALM's slope above zero."""
    t0 = time.time()
    names = [r["session"] for r in bars.read_layout()[DATASET]["sessions"]]
    with Workers(WORKERS) as pool:
        got = pool.map(known_session, names, chunksize=1)
    kept = [g for g in got if g[1] is not None]
    r = areas.pooled([g[1] for g in kept], [g[0] for g in kept])
    out = record(r) | {
        "left_out": [n for n, g in zip(names, got, strict=True) if g[1] is None],
        "gate_1_known_answer": r.same,
        "gate_2_above_zero": bool(r.low[0] > 0),
        "seconds": round(time.time() - t0),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "known.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def counts() -> None:
    """The good units of each area in the test's sessions, from labels and the spike index."""
    t0 = time.time()
    wanted = {r["session"] for r in bars.read_layout()[DATASET]["sessions"]}
    files = [a for a in map2024.assets() if a.session_id in wanted]
    with Workers(WORKERS) as pool:
        one = partial(map2024.area_estimate, areas=areas.area_names())
        rows = pool.map(one, files, chunksize=1)
    outside = np.array([sum(r["areas"].values()) for r in rows])
    out = {
        "version": map2024.VERSION,
        "read_bytes": sum(r["read_bytes"] for r in rows),
        "metadata_bytes": sum(r["metadata_bytes"] for r in rows),
        "seconds": round(time.time() - t0),
        "sessions": rows,
    }
    (OUT / "counts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in out.items() if k != "sessions"})
    print(len(rows), "sessions,", int((outside >= areas.MIN_UNITS).sum()), "with enough units")
    for a in areas.AREAS:
        n = np.array([r["areas"][a] for r in rows])
        print(
            a, int(n.sum()), "units,", int((n > 0).sum()), "sessions, median", np.median(n[n > 0])
        )


def enough(chosen: tuple[str, ...]) -> list[dict[str, Any]]:
    """The sessions with enough units in the chosen areas: trials a side, reading noise, counts."""
    rows = {r["session"]: r for r in json.loads((OUT / "counts.json").read_text())["sessions"]}
    out = []
    for a in bars.read_layout()[DATASET]["sessions"]:
        n = sum(rows[a["session"]]["areas"][x] for x in chosen)
        if n >= areas.MIN_UNITS:
            out.append(a | {"alm": rows[a["session"]]["alm"], "others": n})
    return out


def state(n: int, rng: np.random.Generator) -> Any:
    """The two-well state toward the instructed side, trials x bins."""
    x = 1.0 + np.sqrt(START) * rng.standard_normal(n)
    seen, h = [x], bars.RAW.bin_s / 10
    for _ in range(BINS - 1):
        for _ in range(10):
            x = x + K / 2 * (x - x**3) * h + S * np.sqrt(h) * rng.standard_normal(n)
        seen.append(x)
    return np.stack(seen, axis=1)


def planted_session(a: dict[str, Any], c: Case, rng: np.random.Generator) -> Any:
    """One session's moments from simulated units. ALM's units together have the session's measured
    reading noise, and a unit outside carries ``c.carries`` of what one in ALM does."""
    side = np.repeat([1, -1], [a["right"], a["left"]]).astype(np.int8)
    mine = state(side.size, rng)
    theirs = mine if c.one else state(side.size, rng)
    drive = mine[:, -1] + c.others * theirs[:, -1] + c.lick * rng.standard_normal(side.size)
    correct = drive > 0
    noise = max(a["r2"], 0.05)
    own = np.sqrt(c.own) * rng.standard_normal((side.size, 1))
    rates = []
    for x, n, r2 in (
        (mine + own, a["alm"], noise),
        (theirs, a["others"], noise * a["alm"] / a["others"] / c.carries),
    ):
        gain = rng.standard_normal(n)
        gain /= np.sqrt(r2 * (gain**2).sum())
        rates.append(gain[:, None, None] * (side[:, None] * x) + rng.standard_normal((n, *x.shape)))
    train = np.zeros(side.size, dtype=bool)
    for k in (1, -1):
        good = np.flatnonzero(correct & (side == k))
        train[rng.choice(good, round(good.size * bars.RAW.train_fraction), replace=False)] = True
    when = np.arange(BINS)
    window, end = (round(w / bars.RAW.bin_s) for w in (bars.RAW.window_s, bars.RAW.end_s))
    s = areas.Rates(
        a["animal"], a["session"], np.concatenate(rates), side, correct, train,
        when >= BINS - window, when >= BINS - end, when >= 0,
    )  # fmt: skip
    units = np.arange(a["alm"] + a["others"])
    return areas.moments(s, units[: a["alm"]], units[a["alm"] :], rng, SPLITS)


def planted_run(job: tuple[str, str, int]) -> tuple[float, float, float, str]:
    """One simulated experiment: S, its interval, and the reading."""
    which, name, i = job
    rng = np.random.default_rng([451, 3, list(SETS).index(which), list(CASES).index(name), i])
    rows = enough(SETS[which])
    got = [(a["animal"], planted_session(a, CASES[name], rng)) for a in rows]
    kept = [g for g in got if g[1] is not None]
    r = areas.pooled([g[1] for g in kept], [g[0] for g in kept])
    return float(r.value[2]), float(r.low[2]), float(r.high[2]), r.reading


def planted() -> None:
    """Gate 3 (D-451 item 3): the share of each reading on planted cases at the real counts."""
    out: dict[str, Any] = {}
    with Workers(WORKERS) as pool:
        for which, chosen in SETS.items():
            rows = enough(chosen)
            out[which] = {"sessions": len(rows), "mice": len({a["animal"] for a in rows})}
            for name in CASES:
                t0 = time.time()
                got = pool.map(planted_run, [(which, name, i) for i in range(RUNS)], chunksize=1)
                tally = {k: sum(g[3] == k for g in got) / RUNS for k in sorted({g[3] for g in got})}
                mid = np.median([g[:3] for g in got], axis=0)
                out[which][name] = {"S": mid.tolist(), "readings": tally}
                print(which, "|", name, "|", np.round(mid, 2), tally, round(time.time() - t0), "s",
                      flush=True)  # fmt: skip
    carries, between = (
        "ALM already carries what the other areas carry",
        "held between ALM and the other areas",
    )
    ok = True
    for which in SETS:
        for name, c in CASES.items():
            tally = out[which][name]["readings"]
            own, wrong = (carries, between) if c.one else (between, carries)
            ok &= tally.get(wrong, 0.0) <= 0.05
            if name.endswith("equally good"):
                ok &= tally.get(own, 0.0) >= 0.80
    out["gate_3"] = bool(ok)
    (OUT / "planted.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("gate 3", out["gate_3"])


def streamed(sid: str, chosen: Any) -> dict[str, Any]:
    (asset,) = [a for a in map2024.assets() if a.session_id == sid]
    ids, cut, bins = trials_of(sid)
    got = map2024.unit_counts(asset, chosen, ids=ids, cut=cut, bins=bins, bin_s=bars.RAW.bin_s)
    return got | {"ids": ids}


def rates_of(got: Any) -> Any:
    """Rates from streamed counts, and which units record on each trial."""
    present = (got["ids"] >= got["span"][:, :1]) & (got["ids"] <= got["span"][:, 1:])
    return areas.recorded(got["counts"], present, bars.RAW.bin_s), present


def check() -> None:
    """ALM's units read by the new reader against the rates that the store gives."""
    for r in bars.read_layout()[DATASET]["sessions"][::40]:
        sid = r["session"]
        rates, _ = rates_of(streamed(sid, lambda f: map2024.alm_units(f)[0]))
        kept = session_rates(sid).rates
        print(sid, rates.shape, kept.shape, "largest difference", float(np.abs(rates - kept).max()))


def label(f: Any) -> Any:
    return map2024.area_units(f, areas.area_names())[0]


def spikes_of(sid: str) -> tuple[str, int, float]:
    t0 = time.time()
    path = KEPT / f"{sid}.npz"
    if path.is_file():
        return sid, 0, 0.0
    names: list[Any] = []

    def chosen(f: Any) -> Any:
        found = label(f)
        names.append(found[found != ""])
        return np.flatnonzero(found != "")

    got = streamed(sid, chosen)
    with (KEPT / f"{sid}.part").open("wb") as fh:
        np.savez_compressed(fh, counts=got["counts"], span=got["span"], ids=got["ids"],
                            unit=got["rows"], area=names[0])  # fmt: skip
    (KEPT / f"{sid}.part").rename(path)
    return sid, int(got["bytes"]), time.time() - t0


def spikes() -> None:
    """The outside units' counts on the test's trials, once the three gates have passed."""
    gates = (
        json.loads((OUT / "known.json").read_text()),
        json.loads((OUT / "planted.json").read_text()),
    )
    if not (
        gates[0]["gate_1_known_answer"] and gates[0]["gate_2_above_zero"] and gates[1]["gate_3"]
    ):
        raise SystemExit("a gate has not passed")
    KEPT.mkdir(parents=True, exist_ok=True)
    t0, total = time.time(), 0
    names = [a["session"] for a in enough(areas.AREAS)]
    with Workers(WORKERS) as pool:
        for i, (sid, size, took) in enumerate(pool.imap_unordered(spikes_of, names), start=1):
            total += size
            done = f"{total / 1e9:.2f} GB in {time.time() - t0:.0f} s"
            print(f"{i} of {len(names)} {sid} {size / 1e6:.0f} MB {took:.0f} s, {done}", flush=True)
    kept = sum(p.stat().st_size for p in KEPT.glob("*.npz"))
    out = {"sessions": len(names), "read_bytes": total, "kept_bytes": kept,
           "seconds": round(time.time() - t0)}  # fmt: skip
    (OUT / "spikes.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(out)


def joined(sid: str) -> tuple[areas.Rates, int, Any, Any]:
    """The session with its outside units after ALM's, the number of ALM units, and each outside
    unit's area and whether it records on each trial."""
    s = session_rates(sid)
    with np.load(KEPT / f"{sid}.npz") as z:
        got = {k: z[k] for k in z.files}
    if not np.array_equal(got["ids"], trials_of(sid)[0]):
        raise ValueError(f"{sid}: the trials differ")
    rates, present = rates_of(got)
    whole = np.concatenate([s.rates, rates])
    return replace(s, rates=whole), s.rates.shape[0], got["area"], present


def test_session(sid: str) -> dict[str, Any]:
    """The session's moments and plain slopes for each run, and each area's own moments."""
    s, n, where, present = joined(sid)
    alm = np.arange(n)
    out: dict[str, Any] = {"animal": s.animal, "session": sid, "trials": int(s.side.size)}
    for k, (name, chosen) in enumerate((SETS | {a: (a,) for a in areas.AREAS}).items()):
        mine = np.isin(where, chosen) & present.any(axis=1)
        if np.median(present[mine].sum(axis=0)) < areas.MIN_UNITS:
            continue
        units = n + np.flatnonzero(mine)
        rng = np.random.default_rng([451, 5, k, reading.seed_of(DATASET, sid, "units")])
        got = areas.moments(s, alm, units, rng)
        if got is None:
            continue
        out[name] = {"units": int(units.size), "moments": got}
        if name in SETS:
            out[name]["plain"] = areas.plain(s, alm, units, rng)
    return out


def plain_slopes(rows: list[Any], animals: list[str]) -> dict[str, list[float]]:
    """The plain comparison, described and not read: slopes as recorded, over mice."""
    m, names = np.array(rows), sorted(set(animals))
    who = np.array([names.index(a) for a in animals])

    def stat(out: int) -> Any:
        t = m[who != out].sum(axis=0)
        one, two, both = t[0] / t[1], t[2] / t[3], t[4] / t[5]
        return np.array([one, two, both, both / one])

    got = areas.over_mice(stat, len(names))
    return {k: [float(g[i]) for g in got]
            for i, k in enumerate(("alm", "others", "joint", "joint_over_alm"))}  # fmt: skip


def test() -> None:
    """The one test of D-451, its run without the medulla, and each area's description."""
    with Workers(WORKERS) as pool:
        rows = pool.map(test_session, [a["session"] for a in enough(areas.AREAS)], chunksize=1)
    out: dict[str, Any] = {}
    for which in SETS:
        mine = [r for r in rows if which in r]
        animals = [r["animal"] for r in mine]
        got = areas.pooled([r[which]["moments"] for r in mine], animals)
        if got.mice < areas.MIN_MICE:
            raise SystemExit(f"{which}: {got.mice} mice, fewer than {areas.MIN_MICE}")
        out[which] = record(got) | {
            "reading": got.reading,
            "trials": sum(r["trials"] for r in mine),
            "units": sum(r[which]["units"] for r in mine),
            "plain": plain_slopes([r[which]["plain"] for r in mine], animals),
        }
    out["each area, description"] = {}
    for a in areas.AREAS:
        mine = [r for r in rows if a in r]
        got = areas.pooled([r[a]["moments"] for r in mine], [r["animal"] for r in mine])
        out["each area, description"][a] = {
            "slope": [float(x[1]) for x in (got.value, got.low, got.high)],
            "sessions": got.sessions, "mice": got.mice, "units": sum(r[a]["units"] for r in mine),
        }  # fmt: skip
    (OUT / "test.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


STAGES = {"known": known, "counts": counts, "planted": planted, "check": check,
          "spikes": spikes, "test": test}  # fmt: skip

if __name__ == "__main__":
    STAGES[sys.argv[1]]()
