"""Whether a push's return could be read on Gao 2018's fit-half lit trials (D-441 item 5).

    uv run python scripts/bio/gao2018_return_twins.py

Twins only, and nothing is fitted on a recording. From the files it opens trial ids, light codes,
trial times and unit counts. It opens no spike time and neither outcome column.

A twin has the fit half's own trials, the delay-light codes 2 and 4, with delays up to 1.35 s. Each
trial starts the delay on its instructed option, is moved toward the other option by the push when
the light ends at 0.5 s, and then follows the two-option equation to the go cue at 1.3 s. The mean
displacement from undisturbed trials is fitted for k, with the push's size fitted too and then with
its size known. The twins are kind to the reading: the sides are known, s and the starting spread
are known, and every push moves the state along the coordinate by the same amount. A setting that
fails here fails on the data.
"""

from __future__ import annotations

import json
from typing import Any

import h5py
import numpy as np
from scipy.linalg import expm
from scipy.stats import norm

from intention.bio import forward_fit as ff
from intention.bio.data import gao2018
from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "forward" / "gao2018_return.json"
T, LIGHT_OFF, BIN, LONGEST = 1.3, 0.5, 0.05, 1.35  # s
BINS = round((T - LIGHT_OFF) / BIN)
S, V0 = 0.893, 0.306  # Chen 2021's, the same task (D-134 and the bars' layout)
KT = (0.0, 0.5, 1.0, 2.0, 4.0)
PUSH = (0.25, 0.5, 1.0)  # as a share of the way from the option to the midpoint
#: The read-out noise r^2 against the units of a session, from Chen 2021's 135 sessions in the
#: bars' layout: log r^2 = 4.31 - 1.06 log units, with a spread of 0.84. Gao's sessions hold fewer
#: units than most of Chen's, so this is carried below the range it was measured on.
R2 = (4.31, -1.06, 0.84)
TWINS, STEPS = 1000, 5
X = ff.positions(6.0, 161)
EDGES = np.concatenate([[-np.inf], (X[1:] + X[:-1]) / 2, [np.inf]])
CODES = {"fastigial": "fastigial_on_delay", "dentate": "dentate_on_delay"}


def counts() -> dict[str, list[dict[str, Any]]]:
    """Every session's fit-half lit trials and undisturbed trials with a delay up to 1.35 s."""
    half = gao2018.halves()
    out: dict[str, list[dict[str, Any]]] = {name: [] for name in CODES}
    for path in gao2018.files():
        t = gao2018.trials(path)
        t = t[t["cue_time"] - t["pole_out_time"] <= LONGEST]
        with h5py.File(path, "r") as f:
            units, mouse = f["units/id"].size, f["general/subject/subject_id"].asstr()[()]
        for name, code in CODES.items():
            lit = [
                r for r in t[t["perturbation_site"] == code]
                if half[path.stem, int(r["trial_id"])] == "fit"
            ]  # fmt: skip
            if lit:
                dark = int((t["perturbation_site"] == "none").sum())
                out[name].append({"mouse": mouse, "units": units, "lit": len(lit), "none": dark})
    return out


def law(k: float) -> tuple[np.ndarray, np.ndarray]:
    """The state's distribution at light off, and one bin's step."""
    g = ff.generator(X, k, S)
    start = np.diff(norm.cdf(EDGES, 1.0, np.sqrt(V0)))
    return start @ expm(g * LIGHT_OFF), expm(g * BIN)


def mean_curves(grid: np.ndarray, pushes: np.ndarray) -> np.ndarray:
    """The displacement's mean curve for every k and push: k x push x bins."""
    out = np.empty((grid.size, pushes.size, BINS))
    for i, k in enumerate(grid):
        at, step = law(k)
        cum = np.concatenate([[0.0], np.cumsum(at)])
        every = [at]
        for d in pushes:
            moved = np.interp(EDGES[1:-1] + d, EDGES[1:-1], cum[1:-1], left=0.0, right=1.0)
            every.append(np.diff(np.concatenate([[0.0], moved, [1.0]])))
        now = np.array(every)
        for b in range(BINS):
            mean = now @ X
            out[i, :, b] = mean[0] - mean[1:]
            now = now @ step
    return out


def twin(rows: list[dict[str, Any]], k: float, push: float, rng: np.random.Generator) -> np.ndarray:
    """One twin's pooled displacement curve, the light's trials against the undisturbed ones."""
    units = np.log([r["units"] for r in rows])
    r2 = np.exp(R2[0] + R2[1] * units + R2[2] * rng.standard_normal(units.size))
    size = np.array([[r["none"] // 2, r["lit"]] for r in rows])
    session = np.concatenate([np.repeat(np.arange(len(rows)), size[:, j]) for j in (0, 1)])
    lit = np.repeat([False, True], size.sum(axis=0))
    x = 1.0 + np.sqrt(V0) * rng.standard_normal(session.size)
    before, h = round(LIGHT_OFF / BIN), BIN / STEPS
    means = np.empty((2, len(rows), BINS))
    for b in range(before + BINS):
        if b == before:
            x = np.where(lit, x - push, x)
        if b >= before:
            z = x + np.sqrt(r2[session]) * rng.standard_normal(x.size)
            for j, mine in enumerate((~lit, lit)):
                means[j, :, b - before] = (
                    np.bincount(session[mine], z[mine], len(rows)) / size[:, j]
                )
        for _ in range(STEPS):
            x = x + 0.5 * k * (x - x**3) * h + S * np.sqrt(h) * rng.standard_normal(x.size)
    weight = size[:, 1] / (1.0 + r2)
    out: np.ndarray = weight @ (means[0] - means[1]) / weight.sum()
    return out


def main() -> None:
    held = counts()
    grid = np.concatenate([[0.0], np.geomspace(0.05, 12.0, 60)])
    pushes = np.linspace(0.05, 2.0, 40)
    model = mean_curves(grid, pushes)
    out: dict[str, Any] = {"counts": held, "settings": []}
    for name, rows in held.items():
        lit = sum(r["lit"] for r in rows)
        print(name, len(rows), "sessions", len({r["mouse"] for r in rows}), "mice", lit, "trials")
        for push in PUSH:
            size = int(np.abs(pushes - push).argmin())
            line = np.zeros(2)
            for kt in KT:
                got = np.empty((TWINS, 2))
                for i in range(TWINS):
                    rng = np.random.default_rng([i, round(10 * kt), round(100 * push)])
                    err = ((model - twin(rows, kt / T, push, rng)) ** 2).sum(axis=2)
                    got[i] = grid[err.min(axis=1).argmin()], grid[err[:, size].argmin()]
                row: dict[str, Any] = {"nucleus": name, "push": push, "kT": kt}
                if kt == 0:
                    line = np.percentile(got, 95, axis=0)
                for m, known in enumerate(("size fitted", "size known")):
                    k = got[:, m]
                    near = (k * T >= kt / ff.FACTOR) & (k * T <= kt * ff.FACTOR)
                    row[known] = {"line": float(line[m])} if kt == 0 else {
                        "near": 100 * float(near.mean()),
                        "near_and_clear": 100 * float((near & (k > line[m])).mean()),
                        "kT_quartiles": (np.percentile(k, [25, 50, 75]) * T).tolist(),
                    }  # fmt: skip
                out["settings"].append(row)
                print(json.dumps(row), flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
