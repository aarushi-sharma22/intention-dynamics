"""Exploratory, not registered: does the landscape's depth drift within a session on Chen (D-231)?

On the 58 standard-task sessions with a sigma in the v2 fit (`reports/bio/chen_fit/runs/
chen_fit.json.gz`), each session's instrument is built as the fit built it, from its undisturbed
trials (``reading.instrument``), and its undisturbed trials are split by trial order into thirds.
The first third's drift trials, the undisturbed trials that did not train the instrument, and the
last third's give two sets of filter trials, each trial's last 600 ms of the delay as the fit
read them (D-133, D-145), at the session's sigma from all its drift trials, so that only the
landscape differs between the two. The shared store is fitted through the grid filter on each set
(``filtered.fit_store``, the fit's ten B-spline coefficients on the fit's range, started from the
fitted store), and beside them on all the drift trials, the same read on undisturbed trials alone
with no third taken. Each fit's two plan wells are its stable points nearest the fitted store's,
its hill the one unstable point between them, and each well's depth the rise of U = -integral of
the drift from the well to the hill (``filtered.plan_landscape``).

The last third less the first in each depth and in the hill's position has a 95% interval over
1,000 resamples of sessions, the same draw for both thirds. Each resample's refit is one Newton
step from the third's fit, its per-session gradients and pooled Hessian by central differences
(``filtered.one_step_resamples``), since a full refit per resample would take hours. The first
resamples are also refitted in full, and the note gives how far the step lands from the refit.
Each third's own read sigma, the multi-lag line on its drift trials, is reported beside.

Only undisturbed trials are read, and the run stops on a session whose undisturbed trial the v2
list holds. Nothing registered is touched.

Writes reports/bio/chen_fit/exploratory_depth_thirds.md and its run file.

    caffeinate -i uv run python scripts/bio/chen_depth_thirds_exploratory.py
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import filtered, projection

FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "exploratory_depth_thirds.md"
RUN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_depth_thirds.json.gz"
SETS = ("first", "last", "all")
RESAMPLES, VALIDATE = 1000, 3
KEYS = ("depth_left", "depth_right", "hill")
_TRIALS: dict[str, list[filtered.Trials]] = {}


def _fit_record() -> dict[str, Any]:
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def _sigma(inst: reading.Instrument, mine: np.ndarray) -> float | None:
    usable = projection.fitting_bins(inst.ml.shape, mine, inst.window, inst.starts, None)
    got = projection.multi_lag_noise(inst.ml, usable, bin_s=SETTINGS.bin_s)["sigma"]
    return None if got is None else float(got)


def _prepare(job: tuple[str, float]) -> dict[str, Any]:
    """One session's drift trials in its first and last thirds and in all, as filter emissions."""
    sid, sigma = job
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    rows, _ = reading.chen_rows(s)
    listed = lock.listed(chen.DATASET, sid)
    ids = s.trials["trial_id"][rows].astype(int)
    if any(int(i) in listed for i in ids):
        return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    inst = reading.instrument(s, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    if reading.noise(inst)["sigma"] != sigma:
        return {"session": sid, "failure": "sigma differs from the fit record"}
    parts = np.array_split(np.arange(rows.size)[np.argsort(ids, kind="stable")], 3)
    cols = np.flatnonzero(inst.window)
    out: dict[str, Any] = {"session": sid, "failure": "", "sigma": sigma, "grid": inst.grid}
    for name, mine in (("first", np.intersect1d(inst.others, parts[0])),
                       ("last", np.intersect1d(inst.others, parts[2])),
                       ("all", inst.others)):  # fmt: skip
        if mine.size < 5:
            return {"session": sid, "failure": f"fewer than 5 drift trials in the {name} set"}
        out[name] = {
            "emissions": inst.loglik[np.ix_(mine, cols)].astype(np.float32),
            "side": inst.side[mine],
            "trials": int(mine.size),
            "own_sigma": _sigma(inst, mine),
        }
    return out


def _init(trials: dict[str, list[filtered.Trials]]) -> None:
    _TRIALS.update(trials)


def _fit_task(job: tuple[str, list[float], list[int] | None, float, float]) -> dict[str, Any]:
    """The store refitted on one set, its sessions repeated by ``counts`` when given."""
    name, beta, counts, lo, hi = job
    sessions = _TRIALS[name]
    if counts is not None:
        sessions = [t for t, c in zip(sessions, counts, strict=True) for _ in range(c)]
    start = time.time()
    model, info = filtered.fit_store(sessions, filtered.spline_model(np.array(beta), lo, hi), 10,
                                     lo=lo, hi=hi)  # fmt: skip
    beta_hat = _coefficients(model)
    return {"set": name, "beta": beta_hat.tolist(), "info": info, "seconds": time.time() - start}


def _coefficients(model: filtered.Model) -> np.ndarray:
    """The B-spline coefficients a store model was built from, its tck's coefficient array."""
    assert model.tck is not None
    k = model.tck[0].size - 4
    return np.asarray(model.tck[1][:k], dtype=float)


def _curvature_task(job: tuple[str, list[float], float, float]) -> dict[str, Any]:
    name, beta, lo, hi = job
    b = np.array(beta)
    start = time.time()
    grads = filtered.session_gradients(b, _TRIALS[name], lo, hi)
    hess = filtered.pooled_hessian(b, _TRIALS[name], lo, hi)
    return {"set": name, "gradients": grads, "hessian": hess, "seconds": time.time() - start}


def _landscape(
    beta: np.ndarray, lo: float, hi: float, near: tuple[float, float]
) -> dict[str, float] | None:
    return filtered.plan_landscape(filtered.spline_model(beta, lo, hi), lo, hi, near)


def _interval(x: np.ndarray) -> list[float]:
    return [float(v) for v in np.percentile(x, [2.5, 97.5])]


def _rms(sigmas: np.ndarray, weights: np.ndarray) -> float:
    return float(np.sqrt(np.sum(weights * sigmas**2) / np.sum(weights)))


def main() -> int:  # noqa: PLR0915
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="the first sessions only, nothing written")
    args = parser.parse_args()
    commit = git_commit(REPO_ROOT)
    if args.limit is None and (commit.endswith("-dirty") or commit == "unknown"):
        print(f"the tree is not clean ({commit})")
        return 1
    began = time.time()
    record = _fit_record()
    lo, hi = record["pooled"]["range"]
    beta_full = np.array(record["pooled"]["shapes"]["coefficients"]["store"])
    full = _landscape(beta_full, lo, hi, (-1.0, 1.0))
    assert full is not None
    near = (full["left"], full["right"])
    jobs = [(s["session"], float(s["sigma"])) for s in record["sessions"] if not s["failure"]]
    jobs = jobs[: args.limit] if args.limit else jobs
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(_prepare, jobs))
    failed = {g["session"]: g["failure"] for g in got if g["failure"]}
    if any("v2 list" in f for f in failed.values()):
        print(f"stopped: {failed}")
        return 1
    ok = [g for g in got if not g["failure"]]
    trials = {
        name: [filtered.Trials(g["session"], g["grid"], g["sigma"],
                               [(g[name]["emissions"], g[name]["side"])]) for g in ok]
        for name in SETS
    }  # fmt: skip
    prepared_s = time.time() - began
    with ProcessPoolExecutor(max_workers=3, initializer=_init, initargs=(trials,)) as pool:
        fits = {f["set"]: f for f in pool.map(_fit_task,
                [(n, beta_full.tolist(), None, lo, hi) for n in SETS])}  # fmt: skip
        curv = {c["set"]: c for c in pool.map(_curvature_task,
                [(n, fits[n]["beta"], lo, hi) for n in ("first", "last")])}  # fmt: skip
        rng = np.random.default_rng(reading.seed_of("chen2021", "exploratory", "depth thirds"))
        draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
        counts = np.stack([np.bincount(d, minlength=len(ok)) for d in draws])
        refits = list(pool.map(_fit_task,
                               [(n, fits[n]["beta"], counts[r].tolist(), lo, hi)
                                for r in range(VALIDATE) for n in ("first", "last")]))  # fmt: skip
    point = {n: _landscape(np.array(fits[n]["beta"]), lo, hi, near) for n in SETS}
    steps = {
        n: filtered.one_step_resamples(np.array(fits[n]["beta"]), curv[n]["gradients"],
                                       curv[n]["hessian"], counts)
        for n in ("first", "last")
    }  # fmt: skip
    marks = {n: [_landscape(b, lo, hi, near) for b in steps[n]] for n in ("first", "last")}
    both = [(a, b) for a, b in zip(marks["first"], marks["last"], strict=True) if a and b]
    diff = {k: np.array([b[k] - a[k] for a, b in both]) for k in KEYS}
    each = {
        "first": {k: np.array([a[k] for a, _ in both]) for k in KEYS},
        "last": {k: np.array([b[k] for _, b in both]) for k in KEYS},
    }
    validation = []
    for i, f in enumerate(refits):
        r, n = i // 2, f["set"]
        refit = _landscape(np.array(f["beta"]), lo, hi, near)
        step = marks[n][r]
        validation.append({
            "resample": r, "set": n, "refit": refit, "one_step": step,
            "evaluations": f["info"]["evaluations"], "seconds": f["seconds"],
        })  # fmt: skip
    own = {n: np.array([g[n]["own_sigma"] if g[n]["own_sigma"] is not None else np.nan
                        for g in ok]) for n in ("first", "last")}  # fmt: skip
    weight = {n: np.array([g[n]["trials"] for g in ok], dtype=float) for n in ("first", "last")}
    have = np.isfinite(own["first"]) & np.isfinite(own["last"])
    sig_diff = []
    for c in counts:
        w = c * have
        if w.sum() == 0:
            continue
        sig_diff.append(_rms(own["last"][have], (w * weight["last"])[have])
                        - _rms(own["first"][have], (w * weight["first"])[have]))  # fmt: skip
    seconds = time.time() - began
    out = {
        "commit": commit, "fit_commit": record["commit"], "range": [lo, hi], "near": list(near),
        "sessions": [g["session"] for g in ok], "failed": failed,
        "trials": {n: int(sum(g[n]["trials"] for g in ok)) for n in SETS},
        "full": full, "point": point,
        "fits": {n: {"beta": fits[n]["beta"], "info": fits[n]["info"],
                     "seconds": fits[n]["seconds"]} for n in SETS},
        "curvature_seconds": {n: curv[n]["seconds"] for n in curv},
        "resamples": RESAMPLES, "resamples_with_both": len(both),
        "difference": {k: {"mean": float(diff[k].mean()), "interval": _interval(diff[k])}
                       for k in KEYS},
        "each": {n: {k: _interval(each[n][k]) for k in KEYS} for n in each},
        "validation": validation,
        "own_sigma": {
            n: {"sessions": int(np.isfinite(own[n]).sum()),
                "median": float(np.nanmedian(own[n])),
                "rms": _rms(own[n][have], weight[n][have])} for n in own
        },
        "own_sigma_difference": {"mean": float(np.mean(sig_diff)), "interval": _interval(
            np.array(sig_diff))},
        "seconds": {"prepare": prepared_s, "total": seconds},
    }  # fmt: skip
    if args.limit:
        timing = {
            "fits": {n: out["fits"][n]["seconds"] for n in SETS},
            "fit_evaluations": {n: out["fits"][n]["info"]["evaluations"] for n in SETS},
            "curvature": out["curvature_seconds"],
            "refits": [(f["set"], f["info"]["evaluations"], f["info"]["message"]) for f in refits],
            "gaps": [(v["set"], v["refit"], v["one_step"]) for v in validation],
        }
        print(json.dumps(timing, indent=1))
        print(json.dumps({k: out[k] for k in ("trials", "point", "difference", "seconds")},
                         indent=1, default=str))  # fmt: skip
        return 0
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    OUT.write_text("\n".join(_note(out)), encoding="utf-8")
    print("\n".join(_note(out)))
    return 0


def _row(label: str, mark: dict[str, float] | None, trials: str) -> str:
    if mark is None:
        return f"| {label} | {trials} | no two wells with one hill between | | | | |"
    wells = f"{mark['left']:+.3f} | {mark['hill']:+.3f} | {mark['right']:+.3f}"
    return (
        f"| {label} | {trials} | {wells} | {mark['depth_left']:.3f} | {mark['depth_right']:.3f} |"
    )


def _note(r: dict[str, Any]) -> list[str]:
    d = r["difference"]
    lab = {"depth_left": "depth of the left well", "depth_right": "depth of the right well",
           "hill": "the hill's position"}  # fmt: skip
    val = r["validation"]
    gap = {k: max(abs(v["refit"][k] - v["one_step"][k]) for v in val
                  if v["refit"] and v["one_step"]) for k in KEYS}  # fmt: skip
    width = {k: d[k]["interval"][1] - d[k]["interval"][0] for k in KEYS}
    s = r["own_sigma"]
    lines = [
        "# Exploratory: does depth drift within a session on Chen? (D-231)",
        "",
        f"Exploratory, not registered. Built by `scripts/bio/chen_depth_thirds_exploratory.py` at "
        f"{r['commit'][:7]} from the fit record of {r['fit_commit'][:7]} and the sessions' "
        f"undisturbed trials alone, over {len(r['sessions'])} sessions. Each session's undisturbed "
        "trials are split by trial order into thirds, and the shared store is fitted through the "
        "grid filter on the first third's drift trials and on the last third's, each trial's last "
        "600 ms of the delay at the session's sigma, and beside them on all the drift trials. The "
        "fitted store of the v2 fit, which also read the silenced trials' recovery phases, is the "
        "first row. Positions are in the rescaled units where the training trials end at -1 and "
        "+1, and depth is the rise of U, the negative integral of the drift, from a well to the "
        "hill, in those units squared per second.",
        "",
        "| fit | drift trials | left well | hill | right well | depth, left | depth, right |",
        "|---|---|---|---|---|---|---|",
        _row("the v2 fit's store, recovery phases and drift trials", r["full"], "all, with "
             "recovery phases"),
        _row("all drift trials, undisturbed only", r["point"]["all"], f"{r['trials']['all']:,}"),
        _row("first third", r["point"]["first"], f"{r['trials']['first']:,}"),
        _row("last third", r["point"]["last"], f"{r['trials']['last']:,}"),
        "",
        "## The last third less the first",
        "",
        f"Over {r['resamples']:,} resamples of sessions, the same draw for both thirds, in "
        f"{r['resamples_with_both']:,} of which both thirds keep two wells with one hill between. "
        "Each resample's refit is one Newton step from the third's fit, its per-session gradients "
        "and pooled Hessian by central differences.",
        "",
        "| quantity | last less first | 95% interval |",
        "|---|---|---|",
        *[f"| {lab[k]} | {r['point']['last'][k] - r['point']['first'][k]:+.3f} | "
          f"{d[k]['interval'][0]:+.3f} to {d[k]['interval'][1]:+.3f} |"
          for k in KEYS if r['point']['last'] and r['point']['first']],
        "",
        "Each third alone, 95% intervals over the same resamples: "
        + ", ".join(f"{lab[k]} {r['each']['first'][k][0]:+.3f} to {r['each']['first'][k][1]:+.3f} "
                    f"on the first third and {r['each']['last'][k][0]:+.3f} to "
                    f"{r['each']['last'][k][1]:+.3f} on the last" for k in KEYS) + ".",
        "",
        "## The one-step resamples against full refits",
        "",
        f"The first {len(val) // 2} resamples were also refitted in full on both thirds, started "
        "from the third's fit. The largest gap between the step and the refit, against the "
        "difference's interval width, is "
        + ", ".join(f"{gap[k]:.3f} against {width[k]:.3f} in the {lab[k].removeprefix('the ')}"
                    for k in KEYS) + ".",
        "",
        "## Each third's own read sigma",
        "",
        f"The fits above hold each session's sigma from all its drift trials. Read on each third's "
        f"drift trials alone, the multi-lag sigma has a median of {s['first']['median']:.3f} on "
        f"the first third over {s['first']['sessions']} sessions and {s['last']['median']:.3f} on "
        f"the last over {s['last']['sessions']}, and weighted by drift trials over the sessions "
        f"with both, {s['first']['rms']:.3f} and {s['last']['rms']:.3f}, the last less the first "
        f"{r['own_sigma_difference']['mean']:+.3f} ({r['own_sigma_difference']['interval'][0]:+.3f}"
        f" to {r['own_sigma_difference']['interval'][1]:+.3f}) over the same resamples.",
        "",
        f"Sessions left out: {len(r['failed'])}"
        + (" (" + ", ".join(f"{k}, {v}" for k, v in r["failed"].items()) + ")" if r["failed"]
           else "") + f". The run took {r['seconds']['total'] / 60:.1f} minutes.",
        "",
    ]  # fmt: skip
    return lines


if __name__ == "__main__":
    sys.exit(main())
