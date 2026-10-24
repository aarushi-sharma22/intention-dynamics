"""Count Route B's stable points at a fit's last epoch, per half, as v1 read them (#173).

For each half, the model after the last epoch gives the fitted potential, -log(peq) D on
NeuralFlow's grid. Its interior local minima are the stable points and its interior local maxima
the ridges, as ``route_b_wells_by_epoch.py`` and ``route_b_timed_report.extrema`` read them on
#115's branch (T-T32). When the input holds true positions, a toy's, the half's model decodes
its trials and a least-squares line maps the latent onto the true z, so the points are also given
in the truth's units. Run under a Python that has NeuralFlow.

    python -I scripts/bio/route_b_count_stable.py INPUT.npz RUN_DIR
"""

from __future__ import annotations

import importlib.util
import json
import pickle
import sys
from pathlib import Path
from typing import Any

import neuralflow
import numpy as np

HERE = Path(__file__).parent


def _fit() -> Any:
    spec = importlib.util.spec_from_file_location(
        "route_b_fit_halves", HERE / "route_b_fit_halves.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def extrema(values: np.ndarray, x: np.ndarray) -> tuple[list[float], list[float]]:
    """Interior local minima and maxima of a curve on the grid x, as v1's report reads them."""
    v = np.asarray(values)
    inner = np.arange(1, v.size - 1)
    minima = inner[(v[inner] < v[inner - 1]) & (v[inner] < v[inner + 1])]
    maxima = inner[(v[inner] > v[inner - 1]) & (v[inner] > v[inner + 1])]
    return [float(x[i]) for i in minima], [float(x[i]) for i in maxima]


def main(argv: list[str]) -> int:
    source, run = Path(argv[0]), Path(argv[1])
    fit = _fit()
    d = np.load(source)
    grid = neuralflow.GLLgrid(**fit.GRID)
    x_grid = np.asarray(grid.x_d)
    out: dict[str, Any] = {"input": source.name, "meta": [str(m) for m in d["meta"]]}
    if "wells" in d.files:
        out["truth_wells"] = int(d["wells"])
    for h in (0, 1):
        with (run / f"results_half{h}.pkl").open("rb") as f:
            res = pickle.load(f)
        last = int(np.asarray(res["iter_num"]).max())
        model, idx = fit.model_at(res, last, grid)
        diffusion = float(np.ravel(res["D"][idx])[0])
        phi = -np.log(np.asarray(res["peq"][idx])[0]) * diffusion
        minima, maxima = extrema(phi, x_grid)
        entry: dict[str, Any] = {
            "epoch": last,
            "stable_x": minima,
            "ridges_x": maxima,
            "stable": len(minima),
            "ridges": len(maxima),
        }
        if "z_window" in d.files:
            x, z = fit.decode(d, h, model)
            b, a = np.polyfit(x, z, 1)
            entry["stable_z"] = sorted(float(a + b * m) for m in minima)
            entry["ridges_z"] = sorted(float(a + b * m) for m in maxima)
            entry["map"] = {"a": float(a), "b": float(b)}
        out[f"half{h}"] = entry
    (run / "stable_points.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                k: (v["stable"] if isinstance(v, dict) else v)
                for k, v in out.items()
                if k.startswith("half") or k == "truth_wells"
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
