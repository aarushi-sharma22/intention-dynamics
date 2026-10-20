"""Fit NeuralFlow to both halves of a Route B input, one after the other in one process,
log every epoch, then run the package's feature-consistency analysis (D-91 to D-93).

Settings: Route B settings 3 to 5 (D-91), with a grid of 16 elements and no line search on C
(D-92), and C out of Adam's update, so each cell's rate at the left edge of the latent stays
at its data-based start (D-93). NumPy's global generator, which NeuralFlow uses for the
minibatch order, is seeded once per half-fit from the seed in the input (T-T06). No save path
is passed to NeuralFlow (T-T05): each epoch is logged from here, and the results are pickled
when each half ends.

Only numpy, NeuralFlow and the standard library are imported, so this file runs unchanged on a
Colab GPU with device GPU.

    python -I scripts/bio/route_b_fit_halves.py INPUT.npz OUT_DIR CPU|GPU [EPOCHS] [--d-floor X]

--d-floor is a diagnostic only (D-97, T-T07). It lowers NeuralFlow's floor on D and the D line
search's lower bound to X at runtime, changes no package file, and writes both overrides into
the epoch file's header. It is not Route B's setting.

OUT_DIR gets epochs.tsv (a line per half and epoch, written as each epoch ends),
iterations.log (NeuralFlow's per-iteration debug lines with times), timing.json, fc.json and
results_half0.pkl and results_half1.pkl.
"""

from __future__ import annotations

import json
import logging
import pickle
import platform
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import neuralflow
import numpy as np
from neuralflow.feature_complexity.fc_base import FC_tools

GRID = {"Np": 8, "Ne": 16}  # D-92
BOUNDARY = "reflecting"  # T-T04
PARAMS = ["F", "F0", "D", "Fr"]  # C out of Adam's update (D-93)
LINE_SEARCH = {
    "C_opt": {"epoch_schedule": [], "nSearchPerEpoch": 3, "max_fun_eval": 2},  # D-92
    "D_opt": {"epoch_schedule": [0, 1, 5, 30], "nSearchPerEpoch": 3, "max_fun_eval": 25},
}
#: The package example's feature-consistency settings (Route B setting 5).
FC = {"JS_thres": 0.0015, "FC_stride": 5, "smoothing_kernel": 10, "epoch_offset": 4}
TERMINAL_TIME = 1.0

Say = Callable[..., None]


def spike_data(d: Any, which: int, gpu: bool = False) -> tuple[Any, int, int]:
    """One half's SpikeData in ISI format: spike times per cell and trial, each trial
    ending at the go cue, the end of the window. Returns it with its trial and spike counts."""
    k, window = int(d["k"]), float(d["window_s"])
    rows = np.flatnonzero(d["half"] == which)
    data = np.empty((k, rows.size), dtype=object)
    for u in range(k):
        for j in range(rows.size):
            data[u, j] = np.zeros(0)
    sel = np.isin(d["trial"], rows)
    unit, trial, t = d["unit"][sel], d["trial"][sel], d["time"][sel]
    order = np.lexsort((t, trial, unit))
    unit, trial, t = unit[order], trial[order], t[order]
    pos = {int(r): j for j, r in enumerate(rows)}
    key = unit.astype(np.int64) * (int(trial.max(initial=0)) + 1) + trial
    cut = np.flatnonzero(np.diff(key)) + 1
    for a, b in zip(np.r_[0, cut], np.r_[cut, unit.size], strict=True):
        data[unit[a], pos[int(trial[a])]] = t[a:b]
    sd = neuralflow.SpikeData(
        data=data,
        dformat="spiketimes",
        time_epoch=[(0.0, window)] * rows.size,
        with_trial_end=True,
        with_cuda=gpu,
    )
    sd.change_format("ISIs")
    return sd, int(rows.size), int(sel.sum())


def initial_model(k: int, grid: Any, gpu: bool = False) -> Any:
    """The package example's initial model (Route B setting 4)."""
    return neuralflow.model.new_model(
        peq_model={"model": "uniform", "params": {}},
        p0_model={"model": "cos_square", "params": {}},
        D=1,
        fr_model=[{"model": "linear", "params": {"slope": 1, "bias": 100}}] * k,
        params_size={"peq": 1, "D": 1, "fr": 1, "p0": 1},
        grid=grid,
        with_cuda=gpu,
    )


def _host(a: Any) -> np.ndarray:
    return a.get() if hasattr(a, "get") else np.asarray(a)


def _watch(say: Say, which: int, lls: Any, start: float, done: threading.Event) -> None:
    """Log each epoch's training loss as soon as NeuralFlow writes it."""
    seen = 0
    while True:
        finished = done.is_set()
        row = _host(lls[0])
        filled = np.flatnonzero(row != 0)
        while seen < filled.size:
            e = int(filled[seen])
            stamp = time.strftime("%H:%M:%S")
            say(which, e, f"{float(row[e]):.8g}", f"{time.time() - start:.1f}", stamp)
            seen += 1
        if finished:
            return
        time.sleep(2)


def fit_half(
    say: Say, d: Any, which: int, init: Any, opt_params: dict[str, Any], *, gpu: bool, seed: int
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Fit one half, logging every epoch. Returns its results and its timing."""
    sd, n_trials, n_spikes = spike_data(d, which, gpu)
    say(f"# half {which}: {n_trials} trials, {n_spikes} spikes, seed {seed}")
    opt = neuralflow.optimization.Optimization(
        [sd],
        init,
        "ADAM",
        opt_params,
        LINE_SEARCH,
        boundary_mode=BOUNDARY,
        device="GPU" if gpu else "CPU",
    )
    done = threading.Event()
    start = time.time()
    watcher = threading.Thread(
        target=_watch, args=(say, which, opt.results["logliks"], start, done), daemon=True
    )
    watcher.start()
    np.random.seed(seed)  # noqa: NPY002  NeuralFlow shuffles with the global generator (T-T06)
    try:
        opt.run_optimization()
    finally:
        elapsed = time.time() - start
        done.set()
        watcher.join()
    say(f"# half {which} done in {elapsed:.1f} s")
    timing = {"trials": n_trials, "spikes": n_spikes, "seed": seed, "seconds": elapsed}
    return opt.results, timing


def feature_consistency(init: Any, results: list[dict[str, Any]]) -> dict[str, Any]:
    """The package's feature-consistency analysis at its example's settings."""
    start = time.time()
    fc = FC_tools(
        non_equilibrium=True, model=init, boundary_mode=BOUNDARY, terminal_time=TERMINAL_TIME
    )
    fcs1, min1, _fcs2, min2, js, best = fc.FeatureConsistencyAnalysis(
        results[0],
        results[1],
        FC["JS_thres"],
        FC["FC_stride"],
        FC["smoothing_kernel"],
        epoch_offset=FC["epoch_offset"],
    )
    invert = fc.NeedToReflect(results[0], results[1])
    saved, matched = np.asarray(min1), np.asarray(min2)
    # The package ignores threshold breaks before epoch_offset, and returns the last model
    # when the threshold is never crossed.
    early = np.flatnonzero(saved < FC["epoch_offset"])
    offset = int(early[-1] + 1) if early.size else 0
    crossed = bool(np.any(np.asarray(js)[offset:] > FC["JS_thres"]))

    def epoch_of(res: dict[str, Any], idx: np.ndarray) -> int | None:
        return int(res["iter_num"][idx[best]]) if best < len(idx) else None

    return {
        **FC,
        "terminal_time": TERMINAL_TIME,
        "selected_index": int(best),
        "selected_epoch_half0": epoch_of(results[0], saved),
        "selected_epoch_half1": epoch_of(results[1], matched),
        "threshold_crossed": crossed,
        "invert_half1": bool(invert),
        "FCs1": np.asarray(fcs1).tolist(),
        "JS": np.asarray(js).tolist(),
        "min_inds_1": saved.tolist(),
        "min_inds_2": matched.tolist(),
        "seconds": time.time() - start,
    }


def override_d_floor(value: float) -> str:
    """Diagnostic only (D-97, T-T07): set NeuralFlow's floor on D, which clips D after every
    gradient step, and the D line search's lower bound to ``value``. Both are module globals
    that neuralflow.optimization reads at call time, so no package file changes."""
    nf_opt = neuralflow.optimization
    stock = (nf_opt.MINIMUM_D, nf_opt._dmin)
    nf_opt.MINIMUM_D = value
    nf_opt._dmin = value
    assert (nf_opt.MINIMUM_D, nf_opt._dmin) == (value, value)
    return (
        f"neuralflow.optimization.MINIMUM_D={value:g} (stock {stock[0]:g}) and "
        f"neuralflow.optimization._dmin={value:g} (stock {stock[1]:g}), set at runtime by this "
        "script with no package file changed, a diagnostic and not Route B's setting (D-97)"
    )


def main(argv: list[str]) -> int:
    d_floor = None
    if "--d-floor" in argv:
        i = argv.index("--d-floor")
        d_floor = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2 :]
    source, out, device = argv[0], Path(argv[1]), argv[2].upper()
    epochs = int(argv[3]) if len(argv) > 3 else 50
    gpu = device == "GPU"
    out.mkdir(parents=True, exist_ok=True)
    d = np.load(source)
    seeds = [int(s) for s in d["minibatch_seeds"]]

    handler = logging.FileHandler(out / "iterations.log")
    handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(message)s"))
    nf_log = logging.getLogger("neuralflow.optimization")
    nf_log.setLevel(logging.DEBUG)
    nf_log.addHandler(handler)

    with (out / "epochs.tsv").open("w", buffering=1, encoding="utf-8") as log:

        def say(*parts: object) -> None:
            line = "\t".join(str(p) for p in parts)
            log.write(line + "\n")
            print(line, flush=True)

        say("# input", *[str(m) for m in d["meta"]])
        say(
            "# device", device, platform.platform(), f"epochs={epochs}", f"grid {GRID}",
            f"params {PARAMS}", "C line search off",
            f"D line search epochs {LINE_SEARCH['D_opt']['epoch_schedule']}",
            f"minibatch seeds {seeds}",
        )  # fmt: skip
        if d_floor is not None:
            say("# deviation", override_d_floor(d_floor))
        if gpu:
            import cupy  # noqa: PLC0415  only on the GPU

            props = cupy.cuda.runtime.getDeviceProperties(cupy.cuda.Device().id)
            say("# gpu", props["name"].decode())
        say("half", "epochs_done", "neg_loglik", "seconds_since_half_start", "clock")

        grid = neuralflow.GLLgrid(**GRID, with_cuda=gpu)
        init = initial_model(int(d["k"]), grid, gpu)
        opt_params = {
            "max_epochs": epochs,
            "mini_batch_number": 20,
            "params_to_opt": PARAMS,
            "learning_rate": {"alpha": 0.05},
        }
        timing: dict[str, Any] = {"device": device, "epochs": epochs}
        results = []
        for which in (0, 1):
            res, timing[f"half{which}"] = fit_half(
                say, d, which, init, opt_params, gpu=gpu, seed=seeds[which]
            )
            results.append(res)
            with (out / f"results_half{which}.pkl").open("wb") as f:
                pickle.dump(res, f, protocol=pickle.HIGHEST_PROTOCOL)
        timing["total_seconds"] = timing["half0"]["seconds"] + timing["half1"]["seconds"]
        (out / "timing.json").write_text(json.dumps(timing, indent=1) + "\n", encoding="utf-8")
        say(f"# both halves {timing['total_seconds']:.1f} s")

        summary = feature_consistency(init, results)
        (out / "fc.json").write_text(json.dumps(summary) + "\n", encoding="utf-8")
        say(
            f"# feature consistency: selected epochs {summary['selected_epoch_half0']} and "
            f"{summary['selected_epoch_half1']}, threshold crossed "
            f"{summary['threshold_crossed']}, invert half 1 {summary['invert_half1']}, "
            f"{summary['seconds']:.1f} s"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
