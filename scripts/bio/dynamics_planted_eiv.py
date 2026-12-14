"""D-415 item 4: the planted twins of D-399 item b again, at the same settings and seeds, fitted
split-half (registered) and two steps back, with per-basin widths and the three bars
(`prereg/bio_dynamics_law.md`).

    uv run python scripts/bio/dynamics_planted_eiv.py time         # seconds a twin
    uv run python scripts/bio/dynamics_planted_eiv.py run [TWINS]  # every setting, 1,000 each

The bars are read on the registered split-half fit, at each species' base setting, the point
share over the setting's twins: a flat floor called flat, its fit half finding no stable point,
in at least 95%, two wells found as two in at least 80%, and at each basin of the two-well and
one-well shapes a median ratio of fitted to true slope between 0.5 and 2. Under D-417 item 5 the
mouse's flat floor has no walls and its flat call counts stable points only inside the central
region, between -0.8 and +0.8.
"""

from __future__ import annotations

import gzip
import json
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
            len(recs)),
        "counts_found": {str(k): sum(len(r[fit]["stable"]) == k for r in ok) for k in range(5)},
        "none_central_fit_half": dp._share(
            sum(not r[fit].get("stable_central", r[fit]["stable"]) for r in ok), len(recs)),
        "width_error_per_basin": _per_basin([r[fit]["width_over_gap"] for r in right],
                                            truth["width_over_gap"]),
    }  # fmt: skip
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
        # D-417 item 5: the mouse's flat call counts only the central region
        flat = reg["flat"]["none_central_fit_half" if kind == "mouse" else "right_count_fit_half"]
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
    out["passes"] = out["mouse"]["passes"] and out["fly"]["passes"]
    return out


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
    with Pool(dp.WORKERS) as pool:
        recs = pool.map(_one, todo, chunksize=20)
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
        "seconds": round(time.time() - t0, 1),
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


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "time":
        return timing()
    if len(argv) >= 2 and argv[1] == "run":
        return run(int(argv[2]) if len(argv) > 2 else dp.TWINS)
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
