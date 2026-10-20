"""Score a Route B fit's data under the toy's truth, next to the fit (D-101).

For each half, NeuralFlow's negative log-likelihood of the half's spikes is computed under the
true model on its latent x = z / z_bound, with reflecting edges at x = -1 and 1 where the toy
reflects at z = -z_bound and z_bound:

- the equilibrium density from the true landscape, peq(x) proportional to exp(-2 U(z) / sigma^2),
- the true noise, D = sigma^2 / (2 z_bound^2),
- each kept cell's true tuning function at z = z_bound x,
- p0 from the half's true positions at the window's start, smoothed with a Gaussian kernel of
  0.05 in z, and again with the fit's own p0 at its last epoch.

The same function scores the fit's models at the stopping epoch and the last epoch, so the
numbers compare directly with the fit's logged loss. Those are scores on the half's own
training trials, which favour the fit, so the other half's fitted models are also scored on
this half's trials, held out from them. If the truth scores better (lower) than
the fit, the problem is the optimisation. If the fit scores as well or better, the problem is
identifiability at these sizes.

    uv run --group toy python -I scripts/bio/route_b_truth_loglik.py INPUT.npz RUN_DIR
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
from neuralflow.gradients import Grads

from intention.bio.toy import cells
from intention.bio.toy.config import load_config
from intention.bio.toy.landscapes import make

KERNEL_Z = 0.05


def session_config(d: Any) -> Any:
    """The toy's configuration with the cell settings the input was drawn from, if it stored
    any (D-101), so the report draws the same cells."""
    config = load_config()
    if "cell_settings" in d.files:
        settings = type(config.cells).model_validate(json.loads(str(d["cell_settings"])))
        config = config.model_copy(update={"cells": settings})
    return config


def _fit_module() -> Any:
    path = Path(__file__).with_name("route_b_fit_halves.py")
    spec = importlib.util.spec_from_file_location("route_b_fit_halves", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str]) -> int:
    fit = _fit_module()
    d = np.load(argv[0])
    run = Path(argv[1])
    meta = dict(item.split("=") for item in str(d["meta"][0]).split())
    landscape, sigma = meta["landscape"], float(meta["sigma"])
    config = load_config()
    s = config.z_bound
    window = float(d["window_s"])
    go = config.trial.sample_s + config.trial.delay_s
    grid = neuralflow.GLLgrid(**fit.GRID)
    x, w = np.asarray(grid.x_d), np.asarray(grid.w_d)
    z = s * x
    u = make(landscape, config).potential(z, go - window / 2)
    peq = np.exp(-2 * (u - u.min()) / sigma**2)
    peq /= np.sum(peq * w)
    diffusion = sigma**2 / (2 * s**2)
    keep = fit.kept_cells(d)
    drawn = cells.draw_cells(session_config(d), seed=int(d["cells_seed"]))
    fr = drawn.rates(z, np.asarray(d["chosen"])[keep]).T  # grid points x cells
    sizes = {"peq": 1, "D": 1, "fr": 1, "p0": 1}
    out: dict[str, Any] = {"landscape": landscape, "sigma": sigma, "D_true": diffusion}
    results = []
    for h in (0, 1):
        with (run / f"results_half{h}.pkl").open("rb") as f:
            results.append(pickle.load(f))
    for h in (0, 1):
        res, other = results[h], results[1 - h]
        loss = np.asarray(res["logliks"])[0]
        other_loss = np.asarray(other["logliks"])[0]
        last, stop = len(loss) - 1, fit.stop_epoch(loss)
        rows = np.flatnonzero(d["half"] == h)
        z0 = np.asarray(d["z_window"])[rows, 0].astype(float)
        p0_z = np.exp(-((z[:, None] - z0[None, :]) ** 2) / (2 * KERNEL_Z**2)).mean(axis=1)
        p0 = p0_z / np.sum(p0_z * w)
        sd, _, _ = fit.spike_data(d, h)
        grad = Grads(fit.GRID, fit.BOUNDARY, num_neuron=keep.size, with_trial_end=True)

        def score(model: Any, grad: Any = grad, sd: Any = sd) -> float:
            return float(grad.get_grad_data(sd.data, model, 0, "loglik"))

        def truth_model(p0_x: np.ndarray) -> Any:
            return neuralflow.model(
                peq=peq[None, :], p0=p0_x[None, :], D=np.array([diffusion]), fr=fr[None, :, :],
                params_size=sizes, grid=grid,
            )  # fmt: skip

        fit_last, idx_last = fit.model_at(res, last, grid)
        out[f"half{h}"] = {
            "truth_kernel_p0": score(truth_model(p0)),
            "truth_fit_p0": score(truth_model(np.asarray(res["p0"][idx_last])[0])),
            "fit_stop": score(fit.model_at(res, stop, grid)[0]),
            "fit_last": score(fit_last),
            "other_half_fit_stop": score(fit.model_at(other, fit.stop_epoch(other_loss), grid)[0]),
            "other_half_fit_last": score(fit.model_at(other, len(other_loss) - 1, grid)[0]),
            "logged_stop": float(loss[stop]),
            "logged_last": float(loss[last]),
            "stop_epoch": stop,
            "last_epoch": last,
        }
        print(f"half {h}: {json.dumps(out[f'half{h}'])}", flush=True)
    (run / "truth_loglik.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
