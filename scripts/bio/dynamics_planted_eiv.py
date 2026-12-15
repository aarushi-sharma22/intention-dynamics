"""D-415 item 4: the planted twins of D-399 item b again, at the same settings and seeds, fitted
split-half (registered) and two steps back, with per-basin widths and the three bars
(`prereg/bio_dynamics_law.md`).

    uv run python scripts/bio/dynamics_planted_eiv.py time         # seconds a twin
    uv run python scripts/bio/dynamics_planted_eiv.py run [TWINS]  # every setting, 1,000 each

The bars are read on the registered split-half fit, at each species' base setting, the point
share over the setting's twins: a flat floor called flat, its fit half finding no stable point,
in at least 95%, two wells found as two in at least 80%, and at each basin of the two-well and
one-well shapes a median ratio of fitted to true slope between 0.5 and 2. Under D-417 item 5 the
mouse's flat floor has no walls, and under D-418 a stable point is called only where the drift
in the bins just below and just above the crossing excludes zero at 95% over trials, and in the
mouse only between -1.2 and +1.2. The mouse's bars decide (D-418 item 1). The fly is read
against the same bars, and `fly-grid` extends its stretches until both count bars pass.

    uv run python scripts/bio/dynamics_planted_eiv.py fly-grid [MAX]  # 128, 256, ... up to MAX

Both runs save each setting's twins under `data/bio_dynamics_saved/` as it ends and take it from
there when started again, so a run that is cut off goes on from its last completed setting
(D-432 item 2). A saved setting is used only if its seeds and the fitting code are the same.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import pickle
import sys
import time
from functools import cache
from multiprocessing import Pool
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_planted as dp

from intention.bio import dynamics as dyn
from intention.bio import dynamics_eiv as eiv
from intention.bio.toy.config import load_config

OUT = dp.OUT
METHODS = ("split", "lagged")
REGISTERED = "split"
SAVED = Path(__file__).resolve().parents[2] / "data" / "bio_dynamics_saved"
FLAT_AT, TWO_AT, FACTOR = 0.95, 0.80, 2.0
MOUSE_BASE = dyn.Setting("two", 200, 60, 0.5, 0.5)
FLY_BASE = (16, 0.3)


@cache
def _config() -> Any:
    return load_config()


def _one(job: tuple[str, Any, int, bool]) -> dict[str, Any]:
    kind, s, seed, fit = job
    if kind == "fly":
        return eiv.fly_twin(s, seed)
    if not fit:
        return eiv.switch_twin(_config(), s, seed)
    return eiv.fit_twin(_config(), s, seed)


def _code() -> str:
    """The SHA-256 of the modules that make and fit a twin."""
    h = hashlib.sha256()
    for path in sorted(Path(dyn.__file__).parent.rglob("*.py")):
        h.update(path.read_bytes())
    return h.hexdigest()


def _twins(pool: Any, name: str, todo: list[tuple[str, Any, int, bool]],
           chunksize: int) -> tuple[list[dict[str, Any]], float]:  # fmt: skip
    """One setting's twins in seed order and the seconds they took, from the saved file if it was
    made from the same jobs by the same code, and otherwise computed and saved."""
    path, stamp = SAVED / f"{name}.pkl", (repr(todo), _code())
    if path.exists():
        old = pickle.loads(path.read_bytes())
        if old["stamp"] == stamp:
            return old["recs"], old["seconds"]
    t0 = time.time()
    recs: list[dict[str, Any]] = pool.map(_one, todo, chunksize=chunksize)
    took = time.time() - t0
    SAVED.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_bytes(pickle.dumps({"stamp": stamp, "recs": recs, "seconds": took}))
    part.replace(path)
    return recs, took


def _per_basin(xs: list[list[float]], truth: float | None) -> list[dict[str, Any] | None]:
    """Each basin's error over the twins, in basin order, against one truth."""
    if truth is None or not xs:
        return []
    k = len(xs[0])
    return [dp._spread([x[i] - truth for x in xs]) for i in range(k)]


def summarise(recs: list[dict[str, Any]], truth: dict[str, Any], slope: float | None,
              method: str) -> dict[str, Any]:  # fmt: skip
    """The conditions of one setting over its twins, for one method."""
    want = len(truth["stable"])
    fit, test = f"{method}_fit", f"{method}_test"
    ok = [r for r in recs if fit in r and "failure" not in r[fit]]
    both = [r for r in ok if "failure" not in r[test]]
    right = [r for r in ok if len(r[fit]["stable"]) == want]
    out: dict[str, Any] = {
        "failed": len(recs) - len(ok),
        "right_count_fit_half": dp._share(len(right), len(recs)),
        "right_count_both_halves": dp._share(
            sum(len(r[test]["stable"]) == want for r in both if len(r[fit]["stable"]) == want),
            len(recs),
        ),
        "counts_found": {str(k): sum(len(r[fit]["stable"]) == k for r in ok) for k in range(5)},
        "crossings_found": {
            str(k): sum(len(r[fit]["crossings"]) == k for r in ok) for k in range(5)
        },
        "width_error_per_basin": _per_basin(
            [r[fit]["width_over_gap"] for r in right], truth["width_over_gap"]
        ),
    }
    if slope is not None and right:
        ratios = [[s / slope for s in r[fit]["slope"]] for r in right]
        out["slope_ratio_per_basin"] = [dp._spread([x[i] for x in ratios]) for i in range(want)]
        out["slope_error_per_basin"] = [
            dp._spread([r[fit]["slope"][i] - slope for r in right]) for i in range(want)
        ]
    return out


def bars(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The three bars on the registered fit at each species' base."""

    def find(kind: str, shape: str) -> dict[str, Any]:
        for r in rows:
            s = r["setting"]
            if r["kind"] != kind or s["shape"] != shape:
                continue
            if kind == "mouse" and (s["trials"], s["units"], s["push"], s["removal"]) == (
                MOUSE_BASE.trials,
                MOUSE_BASE.units,
                MOUSE_BASE.push,
                MOUSE_BASE.removal,
            ):
                return r
            if kind == "fly" and (s["trials"], s["push"]) == FLY_BASE:
                return r
        raise KeyError((kind, shape))  # fmt: skip

    out: dict[str, Any] = {}
    for kind in ("mouse", "fly"):
        reg = {sh: find(kind, sh)[REGISTERED] for sh in ("flat", "two", "one")}
        flat = reg["flat"]["right_count_fit_half"]
        two = reg["two"]["right_count_fit_half"]
        medians = [b["median"] for sh in ("two", "one")
                   for b in reg[sh].get("slope_ratio_per_basin", []) if b]  # fmt: skip
        slope_ok = len(medians) == 3 and all(1 / FACTOR <= m <= FACTOR for m in medians)
        out[kind] = {
            "flat_called_flat": flat | {"passes": flat["share"] >= FLAT_AT},
            "two_found_as_two": two | {"passes": two["share"] >= TWO_AT},
            "slope_ratio_medians": medians,
            "slope_within_factor": slope_ok,
        }
        out[kind]["passes"] = all(
            (out[kind]["flat_called_flat"]["passes"], out[kind]["two_found_as_two"]["passes"],
             slope_ok))  # fmt: skip
    out["passes"] = out["mouse"]["passes"]  # D-418 item 1: the mouse's bars decide
    out["fly"]["readable_at_base"] = out["fly"]["passes"]
    out["fly_condition"] = fly_condition(rows)
    return out


def fly_condition(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The smallest count of stretches, at the base push, at which the fly's two count bars both
    pass on the registered fit, with every count's two shares (D-418 item 1)."""
    by: dict[int, dict[str, Any]] = {}
    for r in rows:
        s = r["setting"]
        if r["kind"] == "fly" and s["push"] == FLY_BASE[1] and s["shape"] in ("flat", "two"):
            by.setdefault(int(s["trials"]), {})[s["shape"]] = r[REGISTERED]["right_count_fit_half"]
    counts = {
        n: {"flat": v["flat"]["share"], "two": v["two"]["share"],
            "passes": v["flat"]["share"] >= FLAT_AT and v["two"]["share"] >= TWO_AT}
        for n, v in sorted(by.items()) if {"flat", "two"} <= set(v)
    }  # fmt: skip
    first = next((n for n, v in counts.items() if v["passes"]), None)
    return {"stretches": first, "by_count": {str(n): v for n, v in counts.items()}}


def jobs(twins: int) -> tuple[list[tuple[str, Any, bool]], list[tuple[str, Any, int, bool]]]:
    """The settings and seeds of D-399 item b, in its order."""
    keys: list[tuple[str, Any, bool]] = []
    todo: list[tuple[str, Any, int, bool]] = []
    for i, s in enumerate(dp.mouse_settings()):
        keys.append(("mouse", s, True))
        todo += [("mouse", s, dp.SEED + 1_000_000 * i + j, True) for j in range(twins)]
    cross = ((sh, n, p) for sh in dyn.MOUSE_SHAPES for n in dp.CROSS_TRIALS for p in dp.CROSS_PUSH)
    for i, (shape, n, p) in enumerate(cross):
        s = dyn.Setting(shape, n, 1, p, 0.0)
        keys.append(("cross", s, False))
        todo += [("cross", s, dp.SEED + 500_000_000 + 1_000_000 * i + j, False)
                 for j in range(twins)]  # fmt: skip
    fly = {
        (sh, int(v if k == "trials" else dp.FLY_BASE["trials"]),
         float(v if k == "push" else dp.FLY_BASE["push"]))
        for sh in dyn.FLY_TRUTH for k, vals in dp.FLY_SWEEPS.items() for v in vals
    }  # fmt: skip
    for i, (shape, n, p) in enumerate(sorted(fly)):
        fs = dyn.FlySetting(shape, n, push=p)
        keys.append(("fly", fs, True))
        todo += [("fly", fs, dp.SEED + 900_000_000 + 1_000_000 * i + j, True)
                 for j in range(twins)]  # fmt: skip
    return keys, todo


def run(twins: int) -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    keys, todo = jobs(twins)
    print(len(keys), "settings,", len(todo), "twins", flush=True)
    recs: list[dict[str, Any]] = []
    spent = 0.0
    with Pool(dp.WORKERS) as pool:
        for idx, (kind, _, _) in enumerate(keys):
            part = todo[idx * twins : (idx + 1) * twins]
            got, took = _twins(pool, f"run_{twins}_{idx:03d}", part, 20)
            recs += got
            spent += took
            if idx % 10 == 9 or idx == len(keys) - 1:
                print("setting", idx + 1, "of", len(keys), kind, round(time.time() - t0), "s",
                      flush=True)  # fmt: skip
    rows: list[dict[str, Any]] = []
    for idx, (kind, s, _) in enumerate(keys):
        mine = recs[idx * twins : (idx + 1) * twins]
        row: dict[str, Any] = {"kind": kind, "setting": s.__dict__, "twins": twins}
        if kind == "cross":
            row["switch_found"] = dp._share(sum(r["switch"]["p"] < 0.05 for r in mine), twins)
        else:
            tr = dyn.FLY_TRUTH[s.shape] if kind == "fly" else dyn.TRUTH[s.shape]
            slope = (-s.k if tr["stable"] else None) if kind == "fly" else tr["slope"]
            for m in METHODS:
                row[m] = summarise(mine, tr, slope, m)
            row["switch_found"] = dp._share(sum(r["switch"]["p"] < 0.05 for r in mine), twins)
        rows.append(row)
    rec: dict[str, Any] = {
        "decision": "D-415 item 4",
        "twins": twins,
        "seconds": round(spent, 1),
        "registered": REGISTERED,
        "draws": eiv.DRAWS,
        "lag": eiv.LAG,
        "bars": bars(rows),
        "settings": rows,
    }
    (OUT / "planted_eiv.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                          encoding="utf-8")  # fmt: skip
    with gzip.open(OUT / "planted_eiv_twins.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"keys": [[k, s.__dict__] for k, s, _ in keys], "twins": recs}, fh, default=float)
    print("done", round(time.time() - t0), "s, bars pass:", rec["bars"]["passes"], flush=True)
    return 0


def timing() -> int:
    config = load_config()
    for s in (dyn.Setting("two", 800, 60, 0.5, 0.5), dyn.Setting("two", 200, 160, 0.5, 0.5),
              MOUSE_BASE):  # fmt: skip
        t0 = time.time()
        for j in range(3):
            eiv.fit_twin(config, s, j)
        print(s, round((time.time() - t0) / 3, 3), "s a twin", flush=True)
    t0 = time.time()
    for j in range(20):
        eiv.fly_twin(dyn.FlySetting("two", 64, push=0.3), j)
    print("fly at 64 stretches", round((time.time() - t0) / 20, 3), "s a twin", flush=True)
    return 0


def fly_grid(most: int, twins: int = dp.TWINS) -> int:
    """The fly's flat floor and two wells at the base push, at 128, 256, ... stretches, each with
    its own seeds, until both count bars pass or ``most`` is passed, written beside the run."""
    t0 = time.time()
    rec: dict[str, Any] = {"decision": "D-418 item 1", "twins": twins, "settings": []}
    n, i = 128, 0
    while n <= most:
        rows = []
        for shape in ("flat", "two"):
            fs = dyn.FlySetting(shape, n, push=FLY_BASE[1])
            seeds = [dp.SEED + 950_000_000 + 1_000_000 * i + j for j in range(twins)]
            i += 1
            with Pool(dp.WORKERS) as pool:
                recs, _ = _twins(pool, f"grid_{twins}_{shape}_{n}",
                                 [("fly", fs, sd, True) for sd in seeds], 5)  # fmt: skip
            tr = dyn.FLY_TRUTH[shape]
            row: dict[str, Any] = {"kind": "fly", "setting": fs.__dict__, "twins": twins}
            for m in METHODS:
                row[m] = summarise(recs, tr, -fs.k if tr["stable"] else None, m)
            rows.append(row)
            print(shape, n, "stretches:", row[REGISTERED]["right_count_fit_half"]["share"],
                  round(time.time() - t0), "s", flush=True)  # fmt: skip
        rec["settings"] += rows
        cond = fly_condition(rows)
        (OUT / "planted_eiv_fly_grid.json").write_text(
            json.dumps(rec | {"condition": cond}, indent=1, default=float) + "\n", encoding="utf-8"
        )
        if cond["stretches"] is not None:
            break
        n *= 2
    print("done", round(time.time() - t0), "s", flush=True)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "time":
        return timing()
    if len(argv) >= 2 and argv[1] == "fly-grid":
        return fly_grid(int(argv[2]) if len(argv) > 2 else 4096)
    if len(argv) >= 2 and argv[1] == "run":
        return run(int(argv[2]) if len(argv) > 2 else dp.TWINS)
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
