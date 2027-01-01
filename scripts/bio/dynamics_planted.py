"""D-399 item b: the conditions from planted dynamics (`prereg/bio_dynamics_law.md`).

    uv run python scripts/bio/dynamics_planted.py time           # seconds a twin, for the estimate
    uv run python scripts/bio/dynamics_planted.py run [TWINS]    # every setting, 1,000 twins each

Each mouse setting varies one of trial count, unit count, push size and removal fraction around
a base of 200 trials, 60 units, a push of 0.5 of the gap and a removal of 0.5, the push and the
removal each set to 0 in the other's sweep, for each of the three shapes. The push's switch is
read from the state alone, so the smallest push told from noise is also found on a cross of push
size and trial count with no readout. The fly varies stretch count and push size around 16
stretches of 100 frames and a push of 0.3 of the gap.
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

import numpy as np

from intention.bio import dynamics as dyn
from intention.bio.toy.config import load_config
from intention.lm import decode

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "dynamics"
SEED = 20261212
TWINS = 1000
WORKERS = 3
BASE: dict[str, float] = {"trials": 200, "units": 60, "push": 0.5, "removal": 0.5}
SWEEPS: dict[str, list[float]] = {
    "trials": [50, 100, 200, 400, 800],
    "units": [10, 20, 40, 80, 160],
    "push": [0.0, 0.1, 0.2, 0.3, 0.5, 0.75],
    "removal": [0.0, 0.25, 0.5, 0.75, 0.99],
}
CROSS_PUSH = [0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75]
CROSS_TRIALS = [50, 100, 200, 400, 800]
FLY_BASE: dict[str, float] = {"trials": 16, "push": 0.3}
FLY_SWEEPS: dict[str, list[float]] = {"trials": [4, 8, 16, 32, 64],
                                     "push": [0.0, 0.1, 0.2, 0.3, 0.5]}  # fmt: skip


def mouse_settings() -> list[dyn.Setting]:
    out: dict[tuple[Any, ...], dyn.Setting] = {}
    for shape in dyn.MOUSE_SHAPES:
        for name, values in SWEEPS.items():
            for v in values:
                b = dict(BASE)
                if name == "push":
                    b["removal"] = 0.0
                if name == "removal":
                    b["push"] = 0.0
                b[name] = v
                s = dyn.Setting(shape, int(b["trials"]), int(b["units"]), b["push"], b["removal"])
                out[(shape, s.trials, s.units, s.push, s.removal)] = s
    return list(out.values())


@cache
def _config() -> Any:
    return load_config()


def _one(job: tuple[str, Any, int, bool]) -> dict[str, Any]:
    kind, s, seed, fit = job
    if kind == "fly":
        return dyn.fly_twin(s, seed)
    config = _config()
    if not fit:
        tr = dyn.simulate(config, s, np.random.default_rng(seed))
        return {"seed": seed, "switch": dyn._switch(tr)}
    return dyn.fit_twin(config, s, seed)


def _share(hits: int, n: int) -> dict[str, Any]:
    lo, hi = decode.clopper_pearson(hits, n) if n else (float("nan"), float("nan"))
    return {"hits": hits, "n": n, "share": hits / n if n else None, "interval": [lo, hi]}


def _spread(x: list[float]) -> dict[str, Any] | None:
    if not x:
        return None
    a = np.asarray(x)
    return {"median": float(np.median(a)), "interval": np.quantile(a, [0.025, 0.975]).tolist(),
            "n": int(a.size)}  # fmt: skip


def summarise(shape: str, recs: list[dict[str, Any]], truth: dict[str, Any],
              slope: float | None) -> dict[str, Any]:  # fmt: skip
    """The conditions of one setting over its twins."""
    want = len(truth["stable"])
    ok = [r for r in recs if "fit" in r and "failure" not in r["fit"]]
    both = [r for r in ok if "failure" not in r["test"]]
    out: dict[str, Any] = {
        "twins": len(recs),
        "failed": len(recs) - len(ok),
        "right_count_fit_half": _share(sum(len(r["fit"]["stable"]) == want for r in ok), len(recs)),
        "right_count_both_halves": _share(
            sum(len(r["fit"]["stable"]) == want and len(r["test"]["stable"]) == want
                for r in both), len(recs)),
        "counts_found": {str(k): sum(len(r["fit"]["stable"]) == k for r in ok) for k in range(5)},
    }  # fmt: skip
    right = [r for r in ok if len(r["fit"]["stable"]) == want]
    if truth["width_over_gap"] is not None:
        out["width_error"] = _spread([float(np.mean(r["fit"]["width_over_gap"]))
                                      - truth["width_over_gap"] for r in right])  # fmt: skip
    if slope is not None:
        out["slope_error"] = _spread([float(np.mean(r["fit"]["slope"])) - slope for r in right])
    out["switch_found"] = _share(sum(r["switch"]["p"] < 0.05 for r in recs), len(recs))
    return out


def run(twins: int) -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[str, Any, int, bool]] = []
    keys: list[tuple[str, Any, bool]] = []
    for i, s in enumerate(mouse_settings()):
        keys.append(("mouse", s, True))
        jobs += [("mouse", s, SEED + 1_000_000 * i + j, True) for j in range(twins)]
    for i, (shape, n, p) in enumerate(
        (sh, n, p) for sh in dyn.MOUSE_SHAPES for n in CROSS_TRIALS for p in CROSS_PUSH
    ):
        s = dyn.Setting(shape, n, 1, p, 0.0)
        keys.append(("cross", s, False))
        jobs += [("cross", s, SEED + 500_000_000 + 1_000_000 * i + j, False) for j in range(twins)]
    fly = {
        (sh, int(v if k == "trials" else FLY_BASE["trials"]),
         float(v if k == "push" else FLY_BASE["push"]))
        for sh in dyn.FLY_TRUTH for k, vals in FLY_SWEEPS.items() for v in vals
    }  # fmt: skip
    for i, (shape, n, p) in enumerate(sorted(fly)):
        fs = dyn.FlySetting(shape, n, push=p)
        keys.append(("fly", fs, True))
        jobs += [("fly", fs, SEED + 900_000_000 + 1_000_000 * i + j, True) for j in range(twins)]
    print(len(keys), "settings,", len(jobs), "twins", flush=True)
    with Pool(WORKERS) as pool:
        recs = pool.map(_one, [(k if k != "cross" else "mouse", s, seed, fit)
                               for k, s, seed, fit in jobs], chunksize=50)  # fmt: skip
    out: list[dict[str, Any]] = []
    for idx, (kind, s, _) in enumerate(keys):
        mine = recs[idx * twins : (idx + 1) * twins]
        row: dict[str, Any] = {"kind": kind, "setting": s.__dict__}
        if kind == "fly":
            tr = dyn.FLY_TRUTH[s.shape]
            row |= summarise(s.shape, mine, tr, -s.k if tr["stable"] else None)
        elif kind == "mouse":
            tr = dyn.TRUTH[s.shape]
            row |= summarise(s.shape, mine, tr, tr["slope"])
        else:
            row["switch_found"] = _share(sum(r["switch"]["p"] < 0.05 for r in mine), twins)
        out.append(row)
    rec = {"decision": "D-399 item b", "twins": twins, "seconds": round(time.time() - t0, 1),
           "base": BASE, "sweeps": SWEEPS, "fly_base": FLY_BASE, "settings": out}  # fmt: skip
    (OUT / "planted.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                      encoding="utf-8")  # fmt: skip
    with gzip.open(OUT / "planted_twins.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"keys": [[k, s.__dict__] for k, s, _ in keys], "twins": recs}, fh, default=float)
    print("done", round(time.time() - t0), "s", flush=True)
    return 0


def timing() -> int:
    """Seconds a twin for the slowest mouse settings, a cross twin and a fly twin."""
    config = load_config()
    for s in (dyn.Setting("two", 800, 60, 0.5, 0.5), dyn.Setting("two", 200, 160, 0.5, 0.5),
              dyn.Setting("two", 200, 60, 0.5, 0.5)):  # fmt: skip
        t0 = time.time()
        for j in range(3):
            dyn.fit_twin(config, s, j)
        print(s, round((time.time() - t0) / 3, 3), "s a twin", flush=True)
    t0 = time.time()
    for j in range(5):
        dyn.simulate(config, dyn.Setting("two", 800, 1, 0.5, 0.0), np.random.default_rng(j))
    print("cross at 800 trials", round((time.time() - t0) / 5, 3), "s a twin", flush=True)
    t0 = time.time()
    for j in range(20):
        dyn.fly_twin(dyn.FlySetting("two", 64, push=0.3), j)
    print("fly at 64 stretches", round((time.time() - t0) / 20, 3), "s a twin", flush=True)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "time":
        return timing()
    if len(argv) >= 2 and argv[1] == "run":
        return run(int(argv[2]) if len(argv) > 2 else TWINS)
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
