"""Fit NeuralFlow to both halves of a Route B input, one after the other in one process,
log every epoch, pick each half's result by the stopping rule, and run the package's
feature-consistency analysis as a diagnostic (D-91 to D-93, D-98).

Settings: Route B settings 3 to 5 (D-91), with a grid of 16 elements and no line search on C
(D-92), and C out of Adam's update, so each cell's rate at the left edge of the latent stays
at its data-based start (D-93). NumPy's global generator, which NeuralFlow uses for the
minibatch order, is seeded once per half-fit from the seed in the input (T-T06). No save path
is passed to NeuralFlow (T-T05): each epoch is logged from here, and the results are pickled
when each half ends.

Only numpy, NeuralFlow and the standard library are imported, so this file runs unchanged on a
Colab GPU with device GPU.

    python -I scripts/bio/route_b_fit_halves.py INPUT.npz OUT_DIR CPU|GPU [EPOCHS] [--d-floor X]
        [--no-stop]

The stop hook (D-99) ends a half-fit at the start of the epoch after the stopping rule is met,
by raising our own exception from a wrapper around the optimiser's gradient call, with no
package change, and records the epoch and the reason. --no-stop runs every half to EPOCHS.

An input without true positions, from real data (#173), skips the mirror decision and the
feature-consistency comparison, both of which read the toy's truth.

--d-floor is a diagnostic only (D-97, T-T07). It lowers NeuralFlow's floor on D and the D line
search's lower bound to X at runtime, changes no package file, and writes both overrides into
the epoch file's header. It is not Route B's setting.

OUT_DIR gets epochs.tsv (a line per half and epoch, written as each epoch ends),
iterations.log (NeuralFlow's per-iteration debug lines with times), timing.json, fc.json and
results_half0.pkl and results_half1.pkl. The stopping rule, proposed for Charlie's review and
not yet fixed (D-98), takes each half's result at the first epoch where its loss moved by less
than 0.5% of its change since epoch 0 over the last 10 epochs, or at the cap of 200. NeuralFlow's
loop has no stop hook, so the fit runs to the epochs given and the rule picks the epoch. Our
script decides whether half 1 is the mirror image of half 0 from the signs of the halves'
decoded maps onto the true z (toy only, T-T09), and the feature-consistency comparison runs
after that decision, without the package's own mirror check.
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
from neuralflow.gradients import Grads
from neuralflow.viterbi import Viterbi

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
#: The stopping rule, proposed for Charlie's review and not yet fixed (D-98).
STOP = {"window": 10, "fraction": 0.005, "cap": 200}

Say = Callable[..., None]


def kept_cells(d: Any) -> np.ndarray:
    """The cells, by their index in the input, that fire at least one spike in each half. A
    cell silent in either half is dropped from both halves of the fit (D-100), since NeuralFlow
    starts its rate at its trial average, zero, and fails on the logarithm."""
    keep = np.ones(int(d["k"]), dtype=bool)
    for h in (0, 1):
        sel = np.isin(d["trial"], np.flatnonzero(d["half"] == h))
        keep &= np.bincount(d["unit"][sel], minlength=int(d["k"])) > 0
    return np.flatnonzero(keep)


def spike_data(d: Any, which: int, gpu: bool = False) -> tuple[Any, int, int]:
    """One half's SpikeData in ISI format: spike times per kept cell and trial, each trial
    ending at the go cue, the end of the window. Returns it with its trial and spike counts."""
    keep, window = kept_cells(d), float(d["window_s"])
    k = keep.size
    rows = np.flatnonzero(d["half"] == which)
    data = np.empty((k, rows.size), dtype=object)
    for u in range(k):
        for j in range(rows.size):
            data[u, j] = np.zeros(0)
    sel = np.isin(d["trial"], rows) & np.isin(d["unit"], keep)
    unit, trial, t = np.searchsorted(keep, d["unit"][sel]), d["trial"][sel], d["time"][sel]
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
    say: Say,
    d: Any,
    which: int,
    init: Any,
    opt_params: dict[str, Any],
    *,
    gpu: bool,
    seed: int,
    stop: bool,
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
    if stop:
        install_stop_hook(opt)
    np.random.seed(seed)  # noqa: NPY002  NeuralFlow shuffles with the global generator (T-T06)
    stopped: StopFitError | None = None
    try:
        opt.run_optimization()
    except StopFitError as hit:
        stopped = hit
    finally:
        elapsed = time.time() - start
        done.set()
        watcher.join()
    cap = opt_params["max_epochs"]
    if stopped is not None:
        results, ended = truncated(opt.results, stopped.epoch), stopped.epoch
        reason = f"stopped after epoch {ended} by the stopping rule: {stopped.reason}"
    else:
        results, ended = opt.results, cap
        reason = (
            f"ran to {cap} epochs with the stop hook off"
            if not stop
            else f"reached the cap of {cap} epochs without meeting the stopping rule"
        )
    say(f"# half {which} {reason}")
    say(f"# half {which} done in {elapsed:.1f} s")
    timing = {
        "trials": n_trials, "spikes": n_spikes, "seed": seed, "seconds": elapsed,
        "epochs": ended, "stop": reason,
    }  # fmt: skip
    return results, timing


class StopFitError(Exception):
    """Raised by our stop hook when the stopping rule is met after ``epoch`` epochs."""

    def __init__(self, epoch: int, reason: str) -> None:
        super().__init__(reason)
        self.epoch, self.reason = epoch, reason


def rule_met(loss: np.ndarray, e: int) -> str | None:
    """Why the stopping rule is met after ``e`` epochs, or None if it is not."""
    w, frac = STOP["window"], STOP["fraction"]
    if e < w:
        return None
    moved, whole = loss[e] - loss[e - w], loss[e] - loss[0]
    if abs(moved) < frac * abs(whole):
        return (
            f"over epochs {e - w} to {e} the loss moved by {moved:.1f}, "
            f"{100 * abs(moved) / abs(whole):.3f}% of its change of {whole:.1f} since epoch 0"
        )
    return None


def install_stop_hook(opt: Any) -> None:
    """Wrap this optimiser's gradient call so that the first gradient step of an epoch checks
    the stopping rule on the epochs already done, whose models are saved by then, and raises
    StopFitError if it is met. Calls for the likelihood alone pass through unchanged."""
    gradient, results = opt.optimizer.gradient, opt.results
    inner = gradient.get_grad_data
    checked = {-1}

    def hooked(*args: Any, **kwargs: Any) -> Any:
        mode = kwargs.get("mode", args[3] if len(args) > 3 else "loglik")
        if mode == "gradient":
            done = len(results["peq"]) - 1
            if done not in checked:
                checked.add(done)
                reason = rule_met(_host(results["logliks"][0]), done)
                if reason is not None:
                    raise StopFitError(done, reason)
        return inner(*args, **kwargs)

    gradient.get_grad_data = hooked


def truncated(results: dict[str, Any], epoch: int) -> dict[str, Any]:
    """A stopped half's results cut to its first ``epoch`` epochs, on the CPU."""
    out = dict(results)
    for key, value in results.items():
        if isinstance(value, list):
            out[key] = [_host(v) for v in value[: epoch + 1]]
        elif key in ("logliks", "logliksCV"):
            out[key] = _host(value)[:, : epoch + 1]
        elif key == "iter_num":
            out[key] = _host(value)[: epoch + 1]
    return out


def stop_epoch(losses: Any) -> int:
    """The epoch the stopping rule picks from one half's losses, indexed by epochs done: the
    first where the loss moved by less than the fraction of its change since epoch 0 over the
    last window of epochs, or the last epoch run."""
    loss = np.asarray(losses, dtype=float)
    w = STOP["window"]
    for e in range(w, loss.size):
        if abs(loss[e] - loss[e - w]) < STOP["fraction"] * abs(loss[e] - loss[0]):
            return e
    return loss.size - 1


def model_at(res: dict[str, Any], epoch: int, grid: Any) -> tuple[Any, int]:
    """The CPU model a half had after ``epoch`` epochs, and its index in the results."""
    idx = int(np.flatnonzero(np.asarray(res["iter_num"]) == epoch)[0])
    model = neuralflow.model(
        peq=np.asarray(res["peq"][idx]),
        p0=np.asarray(res["p0"][idx]),
        D=np.asarray(res["D"][idx]),
        fr=np.asarray(res["fr"][idx]),
        params_size={"peq": 1, "D": 1, "fr": 1, "p0": 1},
        grid=grid,
    )
    return model, idx


def decode(d: Any, which: int, model: Any) -> tuple[np.ndarray, np.ndarray]:
    """Each decoded latent x of the half's trials, from NeuralFlow's most-likely-path
    decoder, and the true z at the same time (toy only)."""
    sd, _, _ = spike_data(d, which)
    grad = Grads(GRID, BOUNDARY, num_neuron=kept_cells(d).size, with_trial_end=True)
    paths, _ = Viterbi(grad).run_viterbi(sd, model)
    rows = np.flatnonzero(d["half"] == which)
    z_window, dt = d["z_window"], float(d["dt_s"])
    xs, zs = [], []
    for j, row in enumerate(rows):
        times = np.concatenate(([0.0], np.cumsum(sd.data[j][0])))
        steps = np.minimum(np.round(times / dt).astype(int), z_window.shape[1] - 1)
        xs.append(np.asarray(paths[j], dtype=float))
        zs.append(z_window[row, steps].astype(float))
    return np.concatenate(xs), np.concatenate(zs)


def mirror_decision(
    d: Any, results: list[dict[str, Any]], epochs: list[int], grid: Any
) -> dict[str, Any]:
    """Whether half 1 is the mirror image of half 0, decided from the signs of the halves'
    decoded maps onto the true z at their stopping epochs (toy only, D-98, T-T09)."""
    slopes = []
    for h in (0, 1):
        model, _ = model_at(results[h], epochs[h], grid)
        x, z = decode(d, h, model)
        b, _a = np.polyfit(x, z, 1)
        slopes.append(float(b))
    mirror = bool(np.sign(slopes[0]) != np.sign(slopes[1]))
    return {"epochs": [int(e) for e in epochs], "slopes": slopes, "mirror": mirror}


def flipped(res: dict[str, Any]) -> dict[str, Any]:
    """A copy of one half's results with every saved potential, p0 and rate curve reversed
    along the latent."""
    out = dict(res)
    out["peq"] = [np.asarray(m)[..., ::-1] for m in res["peq"]]
    out["p0"] = [np.asarray(m)[..., ::-1] for m in res["p0"]]
    out["fr"] = [np.asarray(m)[:, ::-1, :] for m in res["fr"]]
    return out


def feature_consistency(
    init: Any, results: list[dict[str, Any]], mirror: dict[str, Any]
) -> dict[str, Any]:
    """The package's feature-consistency analysis at its example's settings, as a diagnostic
    that selects nothing (D-98). Our mirror decision is applied first, and half 1 goes in
    without its rate curves, which the comparison does not read, so the package's own mirror
    check is not applied (T-T09). That check's answer is recorded beside ours."""
    start = time.time()
    fc = FC_tools(
        non_equilibrium=True, model=init, boundary_mode=BOUNDARY, terminal_time=TERMINAL_TIME
    )
    second = flipped(results[1]) if mirror["mirror"] else dict(results[1])
    second.pop("fr")
    fcs1, min1, _fcs2, min2, js, best = fc.FeatureConsistencyAnalysis(
        results[0],
        second,
        FC["JS_thres"],
        FC["FC_stride"],
        FC["smoothing_kernel"],
        epoch_offset=FC["epoch_offset"],
    )
    package_mirror = bool(fc.NeedToReflect(results[0], results[1]))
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
        "our_mirror": mirror,
        "package_mirror": package_mirror,
        "fc_index": int(best),
        "fc_epoch_half0": epoch_of(results[0], saved),
        "fc_epoch_half1": epoch_of(results[1], matched),
        "threshold_crossed": crossed,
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


def _parse(argv: list[str]) -> tuple[str, Path, str, int, float | None, bool]:
    """INPUT OUT_DIR DEVICE [EPOCHS] [--d-floor X] [--no-stop]."""
    stop = "--no-stop" not in argv
    argv = [a for a in argv if a != "--no-stop"]
    d_floor = None
    if "--d-floor" in argv:
        i = argv.index("--d-floor")
        d_floor = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2 :]
    epochs = int(argv[3]) if len(argv) > 3 else STOP["cap"]
    return argv[0], Path(argv[1]), argv[2].upper(), epochs, d_floor, stop


def main(argv: list[str]) -> int:
    source, out, device, epochs, d_floor, stop = _parse(argv)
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
            f"stop hook {'on' if stop else 'off'}, rule {STOP}",
        )  # fmt: skip
        if d_floor is not None:
            say("# deviation", override_d_floor(d_floor))
        if gpu:
            import cupy  # noqa: PLC0415  only on the GPU

            props = cupy.cuda.runtime.getDeviceProperties(cupy.cuda.Device().id)
            say("# gpu", props["name"].decode())
        say("half", "epochs_done", "neg_loglik", "seconds_since_half_start", "clock")

        keep = kept_cells(d)
        dropped = sorted(set(range(int(d["k"]))) - set(keep.tolist()))
        say(
            f"# cells: {int(d['k'])} nominal, {keep.size} used, dropped for no spikes in a "
            f"half (D-100): {[int(np.asarray(d['chosen'])[i]) for i in dropped] or 'none'}"
        )
        grid = neuralflow.GLLgrid(**GRID, with_cuda=gpu)
        init = initial_model(keep.size, grid, gpu)
        opt_params = {
            "max_epochs": epochs,
            "mini_batch_number": 20,
            "params_to_opt": PARAMS,
            "learning_rate": {"alpha": 0.05},
        }
        timing: dict[str, Any] = {
            "device": device,
            "epochs": epochs,
            "cells_nominal": int(d["k"]),
            "cells_used": int(keep.size),
            "cells_dropped": [int(np.asarray(d["chosen"])[i]) for i in dropped],
        }
        results = []
        for which in (0, 1):
            res, timing[f"half{which}"] = fit_half(
                say, d, which, init, opt_params, gpu=gpu, seed=seeds[which], stop=stop
            )
            results.append(res)
            with (out / f"results_half{which}.pkl").open("wb") as f:
                pickle.dump(res, f, protocol=pickle.HIGHEST_PROTOCOL)
        timing["total_seconds"] = timing["half0"]["seconds"] + timing["half1"]["seconds"]
        (out / "timing.json").write_text(json.dumps(timing, indent=1) + "\n", encoding="utf-8")
        say(f"# both halves {timing['total_seconds']:.1f} s")

        stops = [stop_epoch(np.asarray(r["logliks"])[0]) for r in results]
        say(f"# stopping rule {STOP}: epochs {stops[0]} and {stops[1]}")
        if "z_window" not in d.files:
            # real data carry no true positions, which the mirror decision and the
            # feature-consistency comparison read (T-T09), so both are skipped (#173)
            say("# no true positions: the mirror decision and feature consistency are skipped")
            (out / "fc.json").write_text(
                json.dumps({"truth": False, "stop": {"rule": STOP, "epochs": stops}}) + "\n",
                encoding="utf-8",
            )
            return 0
        mirror = mirror_decision(d, results, stops, neuralflow.GLLgrid(**GRID))
        summary = feature_consistency(init, results, mirror)
        summary["stop"] = {"rule": STOP, "epochs": stops}
        (out / "fc.json").write_text(json.dumps(summary) + "\n", encoding="utf-8")
        say(
            f"# mirror: ours {mirror['mirror']} (map slopes {mirror['slopes'][0]:.3f} and "
            f"{mirror['slopes'][1]:.3f}), the package's check {summary['package_mirror']}"
        )
        say(
            f"# feature consistency, diagnostic only: its epochs {summary['fc_epoch_half0']} and "
            f"{summary['fc_epoch_half1']}, threshold crossed {summary['threshold_crossed']}, "
            f"{summary['seconds']:.1f} s"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
