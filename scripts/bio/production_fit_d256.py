"""D-256, production enters the engine: the cue's pull fitted to the measured mean path by shape.
Exploratory, on undisturbed trials only, positions only, no outcome read.

The measurement, on each dataset's sessions with a sigma: Chen's 58, Inagaki's 18, and
Finkelstein's 49 ALM sessions on their plain drift trials, whose outcomes the lock does not hold.
Each session's decode is rebuilt as its fit built it and read from the sample's onset to the go
cue in 50 ms bins on its drift trials, the trials that did not train it, with no filter. The mean
decoded path per instructed side is pooled over sessions, each bin its trials' mean, and its shape
is that path as a share of its value in the go cue's bin, which is what D-213's half and 90% times
summarize. The coordinate puts the training trials' last 100 ms at plus and minus one while the
store's wells sit at -1.51 and +1.49, so the engine is fitted to the shape and not the level.

The start at the cue's onset: each side's mean in the sample's first bin, and the variance there
less the read error R, floored at zero, R being half the multi-lag intercept over the same bins the
path is read on, sample and delay, as D-249 reads R where the curve is read, pooled over sessions
by their drift trials.

The input: a pull toward the instructed side's stable point, k0 exp(-t / tau) (well - z), t from
the cue's onset, two parameters per dataset shared by the two sides (``intention.bio.engine``'s
production row). The engine runs each side's undisturbed trial from the start distribution at the
dataset's behavioural sigma (D-253), 500 runs a side, on a grid of k0 from 0.1 to 30 per second
and tau from 0.05 to 10 s, 15 steps each even in log, with the same random numbers at every point,
and its mean path is averaged into the same 50 ms bins. The fit is the point whose shape, carried
to a finer grid in log k0 and log tau, is nearest the measured shape by least squares over every
bin of both sides, and each side's misfit, the root mean square of its residuals, is reported.
Intervals are 95% over 1,000 resamples of sessions, each refitted on the same grid. Settings made
here and approved by Aarushi with D-256.

Writes reports/bio/engine/production_fit_d256.md and its run file.

    caffeinate -i uv run python scripts/bio/production_fit_d256.py DATASET [DATASET ...]
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d215_prediction as dp
import named_datasets as nd
import noise_colour_d248 as d248

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import TrialSpec, run_trial
from intention.bio.engine.params import Param, Parameters
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit import finkelstein as ffit
from intention.bio.toy.routes import projection

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "production_fit_d256.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "production_fit_d256.json.gz"
BIN_S = 0.05
RUNS, RESAMPLES, SEED = 500, 1000, 20261103
K0 = np.geomspace(0.1, 30.0, 15)
TAU = np.geomspace(0.05, 10.0, 15)
FINE = 61
DATASETS: dict[str, dict[str, Any]] = {
    "chen2021": {"sample_s": reading.CHEN_SAMPLE_S, "span_s": chen.SPAN_S},
    "inagaki2019": {"sample_s": analysis_set.SAMPLE_S,
                    "span_s": analysis_set.SAMPLE_S + analysis_set.DELAY_S},
    "finkelstein2021": {"sample_s": ffit.SAMPLE_S, "span_s": ffit.SPAN_S},
}  # fmt: skip
NAMES = {"chen2021": "Chen", "inagaki2019": "Inagaki", "finkelstein2021": "Finkelstein"}


#: The datasets D-256 named. A run names its own from these and fails on any other
#: (D-389 item 1).
NAMED = tuple(DATASETS)
RULING = "D-256"


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def sessions(dataset: str) -> list[str]:
    if dataset == "finkelstein2021":
        return dp.sessions()
    return list(d248.sessions(dataset))


def measure(job: tuple[str, str]) -> dict[str, Any]:
    """One session's decoded path per side, bin by bin, its first bin's moments and its R."""
    dataset, sid = job
    cfg = DATASETS[dataset]
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    if dataset == "chen2021":
        rows, _ = reading.chen_rows(s)
        listed = lock.listed(dataset, sid)
        if any(int(i) in listed for i in s.trials["trial_id"][rows]):
            return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    elif dataset == "inagaki2019":
        a = analysis_set.build(s)
        rows = np.sort(np.concatenate([a.rows["correct"], a.rows["incorrect"]])).astype(np.int64)
    else:
        if not lock.in_alm(s):
            return {"session": sid, "failure": "not an ALM session"}
        rows, _ = reading.finkelstein_rows(s)
    inst = reading.instrument(s, rows, dataset=dataset, span_s=cfg["span_s"])
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    cols = np.flatnonzero(inst.starts + BIN_S <= cfg["span_s"] + 1e-9)
    z = inst.ml[np.ix_(inst.others, cols)]
    side = inst.side[inst.others]
    lags = projection.multi_lag_noise(z, np.isfinite(z), bin_s=BIN_S)
    out: dict[str, Any] = {"session": sid, "failure": "", "trials": int(side.size),
                           "R": max(float(lags["intercept"]) / 2, 0.0)}  # fmt: skip
    for name, code in (("left", -1), ("right", 1)):
        mine = z[side == code]
        ok = np.isfinite(mine)
        first = mine[:, 0][ok[:, 0]]
        moments = [float(first.sum()), float((first**2).sum()), int(first.size)]
        out[name] = {"sum": np.where(ok, mine, 0.0).sum(axis=0).tolist(),
                     "count": ok.sum(axis=0).tolist(), "first": moments}  # fmt: skip
    return out


def pooled(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    """The mean path per side over the sessions ``rows``, and its shape."""
    out = {}
    for side in ("left", "right"):
        path = np.sum([r[side]["sum"] for r in rows], axis=0) / np.sum(
            [r[side]["count"] for r in rows], axis=0
        )
        out[side] = path
        out[f"{side} shape"] = path / path[-1]
    return out


def start_of(rows: list[dict[str, Any]]) -> dict[str, list[float]]:
    """Each side's mean in the sample's first bin and its spread less the read error."""
    w = np.array([r["trials"] for r in rows], dtype=float)
    r_pool = float(np.dot([r["R"] for r in rows], w) / w.sum())
    out = {}
    for side in ("left", "right"):
        s1, s2, n = (np.sum([r[side]["first"][k] for r in rows]) for k in range(3))
        mean = s1 / n
        var = s2 / n - mean**2
        out[side] = [float(mean), float(np.sqrt(max(var - r_pool, 0.0)))]
    out["R"] = [r_pool]
    sq = np.sum([r["left"]["first"][1] + r["right"]["first"][1] for r in rows])
    n_all = np.sum([r["left"]["first"][2] + r["right"]["first"][2] for r in rows])
    out["variance"] = [float(sq / n_all)]
    return out


def engine_path(job: tuple[str, str, float, float, dict[str, Any], int]) -> np.ndarray:
    """The engine's mean path on one side at one grid point, averaged into the data's bins."""
    dataset, side, k0, tau, start, bins = job
    p = Parameters.load()
    row = Param(f"production.{dataset}", {"k0": k0, "tau": tau, "start": start}, "B", "the fit")
    q = Parameters(p.rows | {f"production.{dataset}": row}, p.source)
    out = run_trial(TrialSpec(dataset, side), RUNS, seed=SEED, params=q, keep_paths=True)
    assert out.paths is not None
    from_cue = out.times - out.times[0]
    mean = out.paths.mean(axis=0)
    idx = np.floor(from_cue / BIN_S + 1e-9).astype(int)
    path = np.array([mean[idx == k].mean() for k in range(bins)])
    return path


def fit(measured: dict[str, np.ndarray], grid: dict[str, np.ndarray]) -> tuple[float, float, Any]:
    """The k0 and tau whose engine shape is nearest the measured shape over both sides, on the
    fine grid in log k0 and log tau, and the sum of squares there."""
    sse = sum(((grid[side] - measured[f"{side} shape"][None, None, :]) ** 2).sum(axis=2)
              for side in ("left", "right"))  # fmt: skip
    i, j = np.unravel_index(int(np.argmin(sse)), sse.shape)
    return float(grid["k0"][i]), float(grid["tau"][j]), sse


def fine_grid(paths: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """The engine's shapes, (k0, tau, bins) per side, carried to the fine grid bilinearly in log."""
    lk, lt = np.log(K0), np.log(TAU)
    fk, ft = np.linspace(lk[0], lk[-1], FINE), np.linspace(lt[0], lt[-1], FINE)
    out: dict[str, np.ndarray] = {"k0": np.exp(fk), "tau": np.exp(ft)}
    for side in ("left", "right"):
        shape = paths[side] / paths[side][:, :, -1:]
        along_t = np.stack([np.stack([np.interp(ft, lt, shape[i, :, b])
                                      for b in range(shape.shape[2])], axis=1)
                            for i in range(K0.size)])  # fmt: skip
        out[side] = np.stack([np.stack([np.interp(fk, lk, along_t[:, j, b])
                                        for b in range(shape.shape[2])], axis=1)
                              for j in range(FINE)], axis=1)  # fmt: skip
    return out


def gap_times(path_l: np.ndarray, path_r: np.ndarray, sample: float) -> list[float]:
    """When the gap between the sides reaches half and 90% of its go-cue value, from the delay's
    start, interpolated at the bins' centres."""
    gap = path_r - path_l
    share = gap / gap[-1]
    centres = (np.arange(gap.size) + 0.5) * BIN_S - sample
    out = []
    for level in (0.5, 0.9):
        k = int(np.argmax(share >= level))
        if k == 0:
            out.append(float(centres[0]))
            continue
        x0, x1 = share[k - 1], share[k]
        out.append(float(centres[k - 1] + (level - x0) / (x1 - x0) * BIN_S))
    return out


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    out: dict[str, Any] = {"commit": commit, "datasets": {}}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for dataset, cfg in ((d, DATASETS[d]) for d in names):
            got = list(pool.map(measure, [(dataset, sid) for sid in sessions(dataset)]))
            rows = [g for g in got if not g["failure"]]
            measured = pooled(rows)
            st = start_of(rows)
            begin = {side: st[side] for side in ("left", "right")}
            bins = measured["left"].size
            jobs = [(dataset, side, float(k), float(t), begin, bins)
                    for side in ("left", "right") for k in K0 for t in TAU]  # fmt: skip
            flat = list(pool.map(engine_path, jobs, chunksize=4))
            per = K0.size * TAU.size
            paths = {side: np.array(flat[i * per:(i + 1) * per]).reshape(K0.size, TAU.size, bins)
                     for i, side in enumerate(("left", "right"))}  # fmt: skip
            grid = fine_grid(paths)
            k0, tau, sse = fit(measured, grid)
            draws = np.random.default_rng(SEED).integers(0, len(rows), size=(RESAMPLES, len(rows)))
            boot = np.array([fit(pooled([rows[i] for i in d]), grid)[:2] for d in draws])
            i, j = np.unravel_index(int(np.argmin(sse)), sse.shape)
            fitted = {side: grid[side][i, j] for side in ("left", "right")}
            misfit = {side: float(np.sqrt(np.mean((fitted[side] - measured[f"{side} shape"]) ** 2)))
                      for side in ("left", "right")}  # fmt: skip
            out["datasets"][dataset] = {
                "sessions": len(rows), "bins": bins,
                "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
                "k0": k0, "tau": tau,
                "k0_interval": np.percentile(boot[:, 0], [2.5, 97.5]).tolist(),
                "tau_interval": np.percentile(boot[:, 1], [2.5, 97.5]).tolist(),
                "at_edge": float(np.mean((boot[:, 0] <= grid["k0"][0] * 1.001)
                                         | (boot[:, 0] >= grid["k0"][-1] * 0.999)
                                         | (boot[:, 1] <= grid["tau"][0] * 1.001)
                                         | (boot[:, 1] >= grid["tau"][-1] * 0.999))),
                "start": begin, "R": st["R"][0], "first_bin_variance": st["variance"][0],
                "misfit": misfit,
                "measured": {k: v.tolist() for k, v in measured.items()},
                "fitted_shape": {k: v.tolist() for k, v in fitted.items()},
                "gap_times": {"measured": gap_times(measured["left"], measured["right"],
                                                    cfg["sample_s"]),
                              "engine": gap_times(fitted["left"] * measured["left"][-1],
                                                  fitted["right"] * measured["right"][-1],
                                                  cfg["sample_s"])},
            }  # fmt: skip
            print(f"{dataset} fitted, {time.time() - start:.0f} s", flush=True)
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    lines = [
        "# D-256, production fitted to the measured mean path by shape",
        "",
        f"Exploratory, built by `scripts/bio/production_fit_d256.py` at {r['commit'][:7]}, on "
        "undisturbed drift trials, Finkelstein's plain trials only, positions only. The mean "
        "decoded path per side with no filter, its shape as a share of its go-cue value, and the "
        "engine's pull toward the instructed well, k0 exp(-t / tau), fitted to it by least "
        "squares at the behavioural sigma. Intervals are 95% over 1,000 resamples of sessions.",
        "",
        "| dataset | sessions | k0 per second | tau in s | misfit, left and right | start, left "
        "and right, mean and spread | R | half the gap, measured and engine | 90%, measured "
        "and engine |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for ds, x in r["datasets"].items():
        st, g = x["start"], x["gap_times"]
        lines.append(
            f"| {NAMES[ds]} | {x['sessions']} | {x['k0']:.3f} ({x['k0_interval'][0]:.3f} to "
            f"{x['k0_interval'][1]:.3f}) | {x['tau']:.3f} ({x['tau_interval'][0]:.3f} to "
            f"{x['tau_interval'][1]:.3f}) | {x['misfit']['left']:.3f} and "
            f"{x['misfit']['right']:.3f} | {st['left'][0]:+.3f}, {st['left'][1]:.3f} and "
            f"{st['right'][0]:+.3f}, {st['right'][1]:.3f} | {x['R']:.3f} | "
            f"{g['measured'][0]:+.2f} and {g['engine'][0]:+.2f} s | {g['measured'][1]:+.2f} and "
            f"{g['engine'][1]:+.2f} s |"
        )
    lines += [
        "",
        "Times are from the delay's start, negative in the sample. The misfit is the root mean "
        "square of each side's residual shape over the bins. The share of resamples whose fit "
        "sits at the grid's edge: "
        + ", ".join(f"{NAMES[ds]} {100 * x['at_edge']:.1f}%" for ds, x in r["datasets"].items())
        + ". Sessions left out: "
        + ", ".join(
            f"{NAMES[ds]} {' and '.join(x['failed']) or 'none'}" for ds, x in r["datasets"].items()
        )
        + ".",
        "",
    ]
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
