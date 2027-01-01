"""D-421 item 2: planted twins for the parametric fit, with D-418's bars, on a grid of sizes
(`prereg/bio_dynamics_law.md`, section "Parametric dynamics").

    uv run python scripts/bio/dynamics_planted_param.py time                  # seconds a twin
    uv run python scripts/bio/dynamics_planted_param.py grid mouse|fly [TWINS] [CONFIRM]

The twins are D-415's, the same states, readouts and halves, from a seed stream of their own, and
each is fitted with the three parametric models and called under the prereg's rule. The mouse
grid has 60 units and 200 to 6,400 trials, the fly's 16 to 4,096 stretches of 100 frames, at
D-399's base otherwise. At each point TWINS twins of each shape run (200). The first point at
which a bar passes is extended to CONFIRM twins (1,000) by continuing the same seeds, and the
bar's smallest count is the first point where the extended twins still pass it. The grid stops
once every bar has its count, and the record is written after every point.
"""

from __future__ import annotations

import json
import sys
import time
from functools import cache
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_planted as dp

from intention.bio import dynamics as dyn
from intention.bio import dynamics_eiv as eiv
from intention.bio import dynamics_param as dpm
from intention.bio.toy.config import load_config
from intention.bio.toy.routes import projection

OUT = dp.OUT
WORKERS = 3
FLAT_AT, TWO_AT, FACTOR = 0.95, 0.80, 2.0
MOUSE_TRIALS = (200, 400, 800, 1600, 3200, 6400)
MOUSE_UNITS = 60
MOUSE_PUSH, MOUSE_REMOVAL = 0.5, 0.5
FLY_STRETCHES = tuple(16 * 2**i for i in range(9))  # 16 to 4,096
FLY_PUSH = 0.3
SHAPES = ("flat", "one", "two")
SALT = 2_000_000_000  # the parametric twins' own seed stream
TWINS, CONFIRM = 200, 1000


@cache
def _config() -> Any:
    return load_config()


def _summary(got: dict[str, Any]) -> dict[str, Any]:
    keep = ("call", "one_over_flat", "two_over_flat", "two_over_one", "fit_sequences",
            "test_sequences", "fit_readings")  # fmt: skip
    out = {k: got[k] for k in keep}
    out["fits"] = {m: {k: f[k] for k in ("params", "stable", "slope", "converged")}
                   for m, f in got["fits"].items()}  # fmt: skip
    return out


def mouse_twin(s: dyn.Setting, seed: int) -> dict[str, Any]:
    """One mouse twin as D-415 builds it, its sequences from the whole projection, fitted with
    the three models on the fit half and called on the test half."""
    rng = np.random.default_rng(seed)
    cfg = dyn._config(_config())
    tr = dyn.simulate(cfg, s, rng, open_floor=eiv.OPEN_FLOOR)
    rates = dyn.readout(cfg, tr, s.units, int(rng.integers(2**31)))
    st = projection.Settings()
    starts = np.arange(rates.shape[2], dtype=np.float64) * st.bin_s
    go = cfg.trial.sample_s + cfg.trial.delay_s
    late = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    wait = (starts >= cfg.trial.sample_s + dyn.SETTLE_S - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    inside = starts + st.bin_s <= go + 1e-9
    plain = ~tr.pushed & ~tr.removed
    train = projection.split(tr.side, plain, st.train_fraction, int(rng.integers(2**31)))
    got = projection._project(rates, tr.side, train, late, end)
    if isinstance(got, str):
        return {"seed": seed, "failure": got}
    z = got[1]
    rest = np.setdiff1d(np.flatnonzero(plain), train)
    order = rng.permutation(np.concatenate([rest, np.flatnonzero(tr.pushed | tr.removed)]))
    push_s = cfg.trial.sample_s + cfg.trial.delay_s / 2
    light_off = cfg.trial.sample_s + dyn.LIGHT_FULL_S + dyn.LIGHT_RAMP_S

    def seq(r: int) -> np.ndarray:
        if plain[r]:
            return np.asarray(z[r, wait], dtype=np.float64)
        off = push_s if tr.pushed[r] else light_off
        return np.asarray(z[r, inside & (starts >= off - 1e-9)], dtype=np.float64)

    fit_rows, test_rows = np.sort(order[::2]), np.sort(order[1::2])
    res = dpm.compare([seq(int(r)) for r in fit_rows], [seq(int(r)) for r in test_rows],
                      dpm.mouse_space(st.bin_s))  # fmt: skip
    return {"seed": seed} | _summary(res)


def fly_twin(s: dyn.FlySetting, seed: int) -> dict[str, Any]:
    """One fly twin as D-415 builds it, a pushed stretch read from its push on, fitted with the
    three models on the fit half and called on the test half."""
    rng = np.random.default_rng(seed)
    n, m, dt = s.trials, s.samples, dyn.FLY_DT_S
    phi = np.empty((n, m))
    now = rng.uniform(-180.0, 180.0, n)
    pushed = rng.random(n) < dyn.SHARE_PUSHED if s.push > 0 else np.zeros(n, dtype=bool)
    for j in range(m):
        if j == m // 2:
            now = np.where(pushed, now + rng.choice([-1.0, 1.0], n) * s.push * dyn.FLY_GAP, now)
        phi[:, j] = dyn._wrap(now)
        now = now + dyn.fly_drift(s.shape, s.k, now) * dt
        now = now + rng.normal(0, s.sigma_deg * np.sqrt(dt), n)
    cols = np.arange(dyn.FLY_COLUMNS) * 360.0 / dyn.FLY_COLUMNS
    bump = np.exp(2.0 * (np.cos(np.deg2rad(phi[..., None] - cols)) - 1.0))
    read = eiv._phase(bump + rng.normal(0.0, s.column_noise, bump.shape), cols)
    order = rng.permutation(n)

    def seq(r: int) -> np.ndarray:
        return np.asarray(read[r, m // 2 :] if pushed[r] else read[r], dtype=np.float64)

    res = dpm.compare([seq(int(r)) for r in order[::2]], [seq(int(r)) for r in order[1::2]],
                      dpm.fly_space(dt))  # fmt: skip
    return {"seed": seed} | _summary(res)


def _one(job: tuple[str, Any, int]) -> dict[str, Any]:
    torch.set_num_threads(1)
    species, s, seed = job
    return mouse_twin(s, seed) if species == "mouse" else fly_twin(s, seed)


def setting(species: str, shape: str, size: int) -> Any:
    if species == "mouse":
        return dyn.Setting(shape, size, MOUSE_UNITS, MOUSE_PUSH, MOUSE_REMOVAL)
    return dyn.FlySetting(shape, size, push=FLY_PUSH)


def seed_of(species: str, point: int, shape: str, j: int) -> int:
    sp = 0 if species == "mouse" else 1
    return dp.SEED + SALT + 100_000_000 * sp + 1_000_000 * (3 * point + SHAPES.index(shape)) + j


def true_slope(species: str, shape: str) -> float:
    if species == "fly":
        return -dyn.FlySetting(shape, 1).k
    return float(dyn.TRUTH[shape]["slope"])


def bars(species: str, twins: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """The three bars on one point's twins."""

    def share(shape: str) -> dict[str, Any]:
        recs = [r for r in twins[shape] if "failure" not in r]
        n = sum(r["call"] == shape for r in recs)
        return {"called_right": n, "twins": len(recs), "share": n / len(recs) if recs else 0.0,
                "calls": {c: sum(r["call"] == c for r in recs)
                          for c in (*SHAPES, "undecided")}}  # fmt: skip

    flat, one, two = share("flat"), share("one"), share("two")
    slopes = {}
    for shape in ("one", "two"):
        ratios = [r["fits"][shape]["slope"] / true_slope(species, shape) for r in twins[shape]
                  if "failure" not in r and r["call"] == shape]  # fmt: skip
        med = float(np.median(ratios)) if ratios else float("nan")
        slopes[shape] = {"median_ratio": med, "twins": len(ratios),
                         "passes": bool(ratios) and 1 / FACTOR <= med <= FACTOR}  # fmt: skip
    return {"flat_called_flat": flat | {"passes": flat["share"] >= FLAT_AT},
            "one_called_one": one,
            "two_called_two": two | {"passes": two["share"] >= TWO_AT},
            "slope": slopes | {"passes": all(v["passes"] for v in slopes.values())}}  # fmt: skip


BAR_SHAPES = {"flat_called_flat": ("flat",), "two_called_two": ("two",),
              "slope": ("one", "two")}  # fmt: skip


def _run(pool: Any, species: str, point: int, size: int, *, shapes: tuple[str, ...],
         js: range) -> dict[str, list[dict[str, Any]]]:  # fmt: skip
    jobs = [(species, setting(species, sh, size), seed_of(species, point, sh, j))
            for sh in shapes for j in js]  # fmt: skip
    got = pool.map(_one, jobs, chunksize=1)
    out: dict[str, list[dict[str, Any]]] = {sh: [] for sh in shapes}
    for (_, s, _), rec in zip(jobs, got, strict=True):
        out[s.shape].append(rec)
    return out


def grid(species: str, twins: int = TWINS, confirm: int = CONFIRM) -> int:
    t0 = time.time()
    sizes = MOUSE_TRIALS if species == "mouse" else FLY_STRETCHES
    found: dict[str, int | None] = dict.fromkeys(BAR_SHAPES)
    points: list[dict[str, Any]] = []
    path = OUT / f"planted_param_{species}.json"
    with Pool(WORKERS) as pool:
        for point, size in enumerate(sizes):
            recs = _run(pool, species, point, size, shapes=SHAPES, js=range(twins))
            b = bars(species, recs)
            row: dict[str, Any] = {"size": size, "twins": twins, "bars": b, "confirmed": {}}
            for bar, shapes in BAR_SHAPES.items():
                if found[bar] is not None or not b[bar]["passes"]:
                    continue
                more = _run(pool, species, point, size, shapes=shapes, js=range(twins, confirm))
                full = bars(species, {sh: recs[sh] + more.get(sh, []) for sh in SHAPES})
                row["confirmed"][bar] = {"twins": confirm, "bars": full[bar]}
                if full[bar]["passes"]:
                    found[bar] = size
            row["seconds_so_far"] = round(time.time() - t0, 1)
            points.append(row)
            rec = {"decision": "D-421 item 2", "species": species, "sizes": list(sizes),
                   "twins": twins, "confirm": confirm, "smallest_passing": found,
                   "points": points}  # fmt: skip
            path.write_text(json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8")
            print(species, size, {k: v["passes"] for k, v in b.items() if "passes" in v},
                  "found", found, round(time.time() - t0), "s", flush=True)  # fmt: skip
            if all(v is not None for v in found.values()):
                break
    return 0


def timing() -> int:
    torch.set_num_threads(1)
    for species, sizes in (("mouse", (200, 800)), ("fly", (16, 64))):
        for size in sizes:
            for shape in SHAPES:
                t0 = time.time()
                rec = _one((species, setting(species, shape, size), seed_of(species, 99, shape, 0)))
                print(species, size, shape, round(time.time() - t0, 1), "s", rec.get("call"),
                      flush=True)  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "time":
        return timing()
    if len(argv) >= 3 and argv[1] == "grid" and argv[2] in {"mouse", "fly"}:
        nums = [int(a) for a in argv[3:5]]
        return grid(argv[2], *nums)
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
