"""Exploratory, on unlocked data: production and readout as measured curves (D-213, D-214).

On Chen's 58 standard-task sessions with a sigma in the v2 fit and on Inagaki's 18 sessions with a
sigma in the nuisance table, the sessions the cross-lab record ran, undisturbed trials only. Each
session's instrument is built as the fits built it, from its undisturbed correct and incorrect
trials (``reading.instrument``), and its drift trials, the undisturbed trials that did not train
it, are run through the grid forward filter over every 50 ms bin from the sample's start to the go
cue, from a flat prior at the first bin, with Chen's fitted store as the drift and the session's
sigma. Inagaki has no store of its own under this
filter, so Chen's store is its drift, as the cross-lab record ran it (D-169), and its sigma is the
multi-lag sigma of its own drift trials (``reading.noise``), a session without one left out under
D-123.

- Production (D-213): the filter's posterior mean per bin and instructed side, pooled over the
  sessions' trials, and the times at which the two sides' means first separate by half and by 90%
  of their gap at the go cue, each with a 95% percentile interval over 1,000 resamples of
  sessions. Beside it, the posterior's mass on the wrong side of the store's unstable point at
  -0.257 at the delay's start and 0.5 s into it.
- Readout (D-214): on the same trials, all of which responded, the share of right licks against
  the posterior mean at the go cue's bin, in bins of 0.25, and a two-parameter logistic fitted by
  maximum likelihood to the trials, its slope and midpoint with intervals over the same resamples.
  Beside it, as a sensitivity, the same logistic with a lapse rate at each end.

The decode trains on half of each side's correct trials, so the drift trials hold every error and
half the correct trials. Each correct drift trial is weighted by its side's correct trials over its
side's correct drift trials, and each error by one, so that the weighted trials stand for all of a
session's undisturbed trials with a response.

Only undisturbed trials are read, and the run stops if any is silenced. Undisturbed outcomes are
not locked on either dataset (D-161, D-200), and no trial of any held-out list is read.

Writes reports/bio/engine/production.md, reports/bio/engine/readout.md and
reports/bio/engine/runs/production_readout.json.gz.

    caffeinate -i uv run python scripts/bio/engine_production_readout.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.optimize import minimize

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, crosslab, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.routes import tuned
from intention.bio.toy.v2 import finkelstein_path as fp

Array = npt.NDArray[np.float64]
OUT = REPO_ROOT / "reports" / "bio" / "engine"
FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "nuisance_table.json.gz"
BIN_S = crosslab.BIN_S
RESAMPLES, SEED = 1000, 20261030
READOUT_BIN = 0.25
#: Each dataset's sample, sample onset to delay onset, and its span, sample onset to go cue.
TIMING = {
    chen.DATASET: (reading.CHEN_SAMPLE_S, chen.SPAN_S),
    analysis_set.DATASET: (analysis_set.SAMPLE_S, analysis_set.SAMPLE_S + analysis_set.DELAY_S),
}
NAMES = {chen.DATASET: "Chen 2021", analysis_set.DATASET: "Inagaki 2019"}


def _gz(path: Any) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def posterior_paths(grid: Array, loglik: Array, step: Array, ridge: float) -> tuple[Array, Array]:
    """Each trial's filtered posterior mean per bin and the posterior's mass right of ``ridge``,
    both (trials, bins), from a flat prior at the first bin."""
    trials, bins, _ = loglik.shape
    mean, right = np.empty((trials, bins)), np.empty((trials, bins))
    beyond = grid > ridge
    post = np.full((trials, grid.size), 1.0 / grid.size)
    for k in range(bins):
        prior = post @ step if k else post
        log_post = np.log(np.maximum(prior, 1e-300)) + loglik[:, k]
        log_post -= log_post.max(axis=1, keepdims=True)
        post = np.exp(log_post)
        post /= post.sum(axis=1, keepdims=True)
        mean[:, k] = post @ grid
        right[:, k] = post[:, beyond].sum(axis=1)
    return mean, right


def one(job: tuple[str, str, float | None]) -> dict[str, Any]:
    dataset, sid, sigma = job
    fit = _gz(FIT)
    _, ridge, _ = crosslab.ridge(fit)
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    t = s.trials
    rows, _ = reading.chen_rows(s) if dataset == chen.DATASET else reading.inagaki_rows(s)
    if t["perturbed"][rows].astype(bool).any():
        raise RuntimeError(f"{sid}: a silenced trial among the undisturbed rows")
    sample_s, span_s = TIMING[dataset]
    if rows.size == 0:
        return {"dataset": dataset, "session": sid, "failure": "no undisturbed trials"}
    inst = reading.instrument(s, rows, dataset=dataset, span_s=span_s)
    if isinstance(inst, str):
        return {"dataset": dataset, "session": sid, "failure": inst}
    if sigma is None:
        lags = reading.noise(inst)
        if lags["sigma"] is None:
            return {"dataset": dataset, "session": sid, "failure": "noise"}
        sigma = float(lags["sigma"])
    cols = np.flatnonzero(inst.starts + BIN_S <= span_s + 1e-9)
    grid, loglik = fp.ascending(
        inst.grid, inst.loglik[np.ix_(inst.others, cols)].astype(np.float32)
    )
    store = cs.models_from(fit["pooled"])["store"]
    step = tuned.transition(grid, store.drift(grid, 0), np.full(grid.shape, sigma), BIN_S)
    mean, right = posterior_paths(grid, np.asarray(loglik, dtype=float), step, ridge)
    side = inst.side[inst.others]
    outcome = t["outcome"][inst.rows]
    if not np.isin(outcome, ["correct", "incorrect"]).all():
        raise RuntimeError(f"{sid}: an undisturbed trial without a response")
    correct = outcome[inst.others] == "correct"
    lick_right = np.where(correct, side == 1, side == -1)
    weight = np.ones(side.size)
    for code in (1, -1):
        kept = correct & (side == code)
        if kept.any():
            weight[kept] = ((outcome == "correct") & (inst.side == code)).sum() / kept.sum()
    out: dict[str, Any] = {
        "dataset": dataset,
        "session": sid,
        "failure": "",
        "sigma": sigma,
        "bins": int(cols.size),
        "sample_s": sample_s,
        "go_s": float(inst.starts[cols[-1]] + BIN_S),
    }
    for name, code in (("left", -1), ("right", 1)):
        mine = side == code
        wrong = right[mine] if code == -1 else 1.0 - right[mine]
        w = weight[mine, None]
        out[name] = {
            "trials": int(mine.sum()),
            "weight": float(w.sum()),
            "sum": (mean[mine] * w).sum(axis=0).tolist(),
            "wrong": (wrong * w).sum(axis=0).tolist(),
        }
    out["readout"] = {
        "z_go": mean[:, -1].tolist(),
        "lick_right": lick_right.astype(int).tolist(),
        "side": side.astype(int).tolist(),
        "weight": weight.tolist(),
    }
    return out


def paths(sessions: list[dict[str, Any]]) -> dict[str, Array]:
    """The pooled mean path and wrong-side mass per instructed side over ``sessions``' weighted
    trials."""
    out = {}
    for name in ("left", "right"):
        n = sum(s[name]["weight"] for s in sessions)
        out[name] = np.sum([s[name]["sum"] for s in sessions], axis=0) / n
        out[f"{name} wrong"] = np.sum([s[name]["wrong"] for s in sessions], axis=0) / n
    return out


def crossing(times: Array, gap: Array, fraction: float) -> float:
    """The first time, interpolated between bin centres, at which ``gap`` reaches ``fraction`` of
    its value at the last bin."""
    target = fraction * gap[-1]
    above = np.flatnonzero(gap >= target)
    if not above.size:
        return float("nan")
    k = int(above[0])
    if k == 0:
        return float(times[0])
    a, b = gap[k - 1], gap[k]
    return float(times[k - 1] + (target - a) / (b - a) * (times[k] - times[k - 1]))


def logistic(z: Array, y: Array, w: Array) -> tuple[float, float]:
    """The slope k and midpoint m of P(right) = 1 / (1 + exp(-k (z - m))) by weighted maximum
    likelihood."""

    def neg(p: Array) -> float:
        eta = p[0] * (z - p[1])
        return float(w @ (np.logaddexp(0.0, -eta) * y + np.logaddexp(0.0, eta) * (1 - y)))

    res = minimize(neg, np.array([2.0, 0.0]), method="Nelder-Mead",
                   options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 4000})  # fmt: skip
    return float(res.x[0]), float(res.x[1])


def lapsed(z: Array, y: Array, w: Array) -> list[float]:
    """The slope, midpoint and the two lapse rates, each below 0.5, of P(right) = a + (1 - a - b)
    / (1 + exp(-k (z - m))) by weighted maximum likelihood, a the right licks at the far left and b
    the left licks at the far right."""

    def unpack(p: Array) -> tuple[float, float, float, float]:
        return float(p[0]), float(p[1]), 0.5 / (1 + np.exp(-p[2])), 0.5 / (1 + np.exp(-p[3]))

    def neg(p: Array) -> float:
        k, m, a, b = unpack(p)
        q = a + (1 - a - b) / (1 + np.exp(-k * (z - m)))
        q = np.clip(q, 1e-12, 1 - 1e-12)
        return -float(w @ (y * np.log(q) + (1 - y) * np.log(1 - q)))

    res = minimize(neg, np.array([2.0, 0.0, -2.0, -2.0]), method="Nelder-Mead",
                   options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 8000})  # fmt: skip
    return list(unpack(res.x))


def measure(sessions: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    first = sessions[0]
    times = (np.arange(first["bins"]) + 0.5) * BIN_S
    sample_s = first["sample_s"]
    draws = rng.integers(0, len(sessions), size=(RESAMPLES, len(sessions)))
    p = paths(sessions)
    gap = p["right"] - p["left"]
    # the posterior after the bin that ends at each mark, as the cross-lab record read the light's
    # onset at the last bin before it
    marks = {"delay start": sample_s, "0.5 s into the delay": sample_s + 0.5}
    cols = {k: int(np.argmin(np.abs(times + BIN_S / 2 - v))) for k, v in marks.items()}
    boot_t: dict[str, list[float]] = {"half": [], "ninety": []}
    boot_paths = []
    boot_wrong: dict[str, list[float]] = {f"{k}|{s}": [] for k in cols for s in ("left", "right")}
    for d in draws:
        q = paths([sessions[i] for i in d])
        g = q["right"] - q["left"]
        boot_t["half"].append(crossing(times, g, 0.5))
        boot_t["ninety"].append(crossing(times, g, 0.9))
        boot_paths.append(np.stack([q["left"], q["right"]]))
        for k, c in cols.items():
            for sd in ("left", "right"):
                boot_wrong[f"{k}|{sd}"].append(float(q[f"{sd} wrong"][c]))
    bp = np.stack(boot_paths)

    def ci(x: list[float]) -> list[float]:
        lo, hi = np.nanpercentile(x, [2.5, 97.5])
        return [float(lo), float(hi)]

    production = {
        "times_s": times.tolist(),
        "sample_s": sample_s,
        "left": p["left"].tolist(),
        "right": p["right"].tolist(),
        "left_interval": np.percentile(bp[:, 0], [2.5, 97.5], axis=0).tolist(),
        "right_interval": np.percentile(bp[:, 1], [2.5, 97.5], axis=0).tolist(),
        "final_gap": float(gap[-1]),
        "half": crossing(times, gap, 0.5),
        "half_interval": ci(boot_t["half"]),
        "ninety": crossing(times, gap, 0.9),
        "ninety_interval": ci(boot_t["ninety"]),
        "dips_after_half": bool((gap[times > crossing(times, gap, 0.5)] < 0.5 * gap[-1]).any()),
        "wrong": {
            f"{k}|{sd}": {
                "value": float(p[f"{sd} wrong"][c]),
                "interval": ci(boot_wrong[f"{k}|{sd}"]),
            }
            for k, c in cols.items()
            for sd in ("left", "right")
        },
        "wrong_times_s": {k: float(times[c]) for k, c in cols.items()},
    }
    z = [np.asarray(s["readout"]["z_go"]) for s in sessions]
    y = [np.asarray(s["readout"]["lick_right"]) for s in sessions]
    w = [np.asarray(s["readout"]["weight"]) for s in sessions]
    sd_ = [np.asarray(s["readout"]["side"]) for s in sessions]
    zz, yy, ww, ss_ = np.concatenate(z), np.concatenate(y), np.concatenate(w), np.concatenate(sd_)
    slope, mid = logistic(zz, yy, ww)
    lapse = lapsed(zz, yy, ww)
    boot_k, boot_m = [], []
    boot_lapse = []
    for d in draws:
        dz, dy, dw = (np.concatenate([x[i] for i in d]) for x in (z, y, w))
        bk, bm = logistic(dz, dy, dw)
        boot_k.append(bk)
        boot_m.append(bm)
        boot_lapse.append(lapsed(dz, dy, dw))
    bl = np.array(boot_lapse)
    lo = np.floor(zz.min() / READOUT_BIN) * READOUT_BIN
    hi = np.ceil(zz.max() / READOUT_BIN) * READOUT_BIN
    edges = np.arange(lo, hi + READOUT_BIN / 2, READOUT_BIN)
    which = np.clip(np.digitize(zz, edges) - 1, 0, edges.size - 2)
    bins = [
        {
            "from": float(edges[j]),
            "to": float(edges[j + 1]),
            "trials": int((which == j).sum()),
            "right": int(yy[which == j].sum()),
            "share_weighted": float(ww[which == j] @ yy[which == j] / ww[which == j].sum()),
        }
        for j in range(edges.size - 1)
        if (which == j).any()
    ]
    correct = (yy == 1) == (ss_ == 1)
    readout = {
        "trials": int(zz.size),
        "errors": int((~correct).sum()),
        "error_share_weighted": float(ww @ (~correct) / ww.sum()),
        "lapsed": {
            name: {"value": lapse[j], "interval": ci(bl[:, j].tolist())}
            for j, name in enumerate(("slope", "midpoint", "lapse right", "lapse left"))
        },
        "slope": slope,
        "slope_interval": ci(boot_k),
        "midpoint": mid,
        "midpoint_interval": ci(boot_m),
        "bins": bins,
    }
    return {"production": production, "readout": readout}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    fit = _gz(FIT)
    jobs: list[tuple[str, str, float | None]] = [
        (chen.DATASET, r["session"], float(r["sigma"])) for r in fit["sessions"] if not r["failure"]
    ]
    jobs += [(analysis_set.DATASET, r["session"], None) for r in _gz(NUISANCE)["sessions"]
             if r.get("dataset") == analysis_set.DATASET and not r["failure"]]  # fmt: skip
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, jobs))
    rng = np.random.default_rng(SEED)
    result = {}
    for dataset in TIMING:
        ok = [g for g in got if g["dataset"] == dataset and not g["failure"]]
        result[dataset] = {"sessions": len(ok), **measure(ok, rng)}
    record = {
        "commit": commit,
        "fit": fit["commit"],
        "seconds": round(time.time() - start, 1),
        "result": result,
        "sessions": [
            {k: v for k, v in g.items() if k not in ("left", "right", "readout")}
            | ({"trials": len(g["readout"]["z_go"])} if not g["failure"] else {})
            for g in got
        ],
        "per_session": [g for g in got if not g["failure"]],
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "production_readout.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    write_notes(record)
    return 0


def write_notes(record: dict[str, Any]) -> None:
    commit, res = record["commit"], record["result"]
    failed = [g for g in record["sessions"] if g["failure"]]
    head = (
        f"Built by `scripts/bio/engine_production_readout.py` at {commit[:7]}, from Chen's v2 "
        f"fit of {record['fit'][:7]}, in {record['seconds']:.0f} s. Undisturbed trials only, "
        "each session's drift trials, the undisturbed trials that did not train its decode, run "
        "through the grid forward filter over every 50 ms bin from the sample's start to the go "
        "cue, from a flat prior at the first bin, with Chen's fitted store as the drift and the "
        "session's sigma. Inagaki has no store of its own under this filter, so Chen's store is "
        "its drift, as the cross-lab record ran it (D-169), and its sigma is read from its own "
        f"drift trials. {len(failed)} sessions give no sigma or no instrument and are left out "
        "under D-123. The decode trains on half of each side's correct trials, so the drift "
        "trials hold every error and half the correct trials, and each correct drift trial is "
        "weighted by its side's correct trials over its side's correct drift trials, each error by "
        "one, so that the weighted trials stand for all of a session's undisturbed trials with a "
        "response. Intervals are 95% percentile intervals over 1,000 resamples of sessions."
    )
    lines = ["# Exploratory: production, the cue placing the plan, as a measured curve", "",
             f"Exploratory, on unlocked data, at Aarushi's request of 30 October (D-213). {head}",
             "", "| dataset | sessions | gap at the go cue | half the gap reached | 90% reached |",
             "|---|---|---|---|---|"]  # fmt: skip
    for ds, r in res.items():
        p = r["production"]
        d = p["sample_s"]
        lines.append(
            f"| {NAMES[ds]} | {r['sessions']} | {p['final_gap']:.2f} | "
            f"{p['half'] - d:+.2f} s ({p['half_interval'][0] - d:+.2f} to "
            f"{p['half_interval'][1] - d:+.2f}) | {p['ninety'] - d:+.2f} s "
            f"({p['ninety_interval'][0] - d:+.2f} to {p['ninety_interval'][1] - d:+.2f}) |"
        )
    lines += [
        "",
        "Times are from the delay's start, a negative time falling in the sample, and are the "
        "bins' centres interpolated. The gap is the right-instructed mean less the left, in the "
        "rescaled coordinate, where the training trials end at +1 and -1. The sample lasts "
        f"{TIMING[chen.DATASET][0]:.2f} s on Chen and {TIMING[analysis_set.DATASET][0]:.2f} s on "
        "Inagaki, and the delay 1.7 s and 2.0 s.",
        "",
        "The coordinate's direction is set from the training trials' activity over the delay's "
        "last 600 ms and its scale from their last 100 ms, so the curve reads when activity "
        "reaches that direction. A plan held in another direction earlier in the trial would not "
        "show in it, and the filter's flat prior at the sample's start holds the first bins near "
        "zero until the bins' evidence moves them.",
        "",
        "## The posterior's mass on the wrong side",
        "",
        "The share of the filter's posterior beyond the store's unstable point at -0.257 from the "
        "instructed side, averaged over trials.",
        "",
        "| dataset | instructed | at the delay's start | 0.5 s into the delay |",
        "|---|---|---|---|",
    ]
    for ds, r in res.items():
        w = r["production"]["wrong"]
        for sd in ("left", "right"):
            a, b = w[f"delay start|{sd}"], w[f"0.5 s into the delay|{sd}"]
            lines.append(
                f"| {NAMES[ds]} | {sd} | {100 * a['value']:.1f}% ({100 * a['interval'][0]:.1f} "
                f"to {100 * a['interval'][1]:.1f}) | {100 * b['value']:.1f}% "
                f"({100 * b['interval'][0]:.1f} to {100 * b['interval'][1]:.1f}) |"
            )
    lines += [
        "",
        "The full curves per side with their intervals are in the run file, "
        "`reports/bio/engine/runs/production_readout.json.gz`.",
        "",
    ]
    (OUT / "production.md").write_text("\n".join(lines), encoding="utf-8")
    rl = ["# Exploratory: readout, the lick against the plan at the go cue", "",
          f"Exploratory, on unlocked data, at Aarushi's request of 30 October (D-214). {head} "
          "Every drift trial responded, since the trials R reads are the correct and incorrect "
          "ones. The lick is the instructed side on a correct trial and the other side on an "
          "incorrect one. The logistic is P(right) = 1 / (1 + exp(-k (z - m))), z the posterior "
          "mean in the go cue's bin, fitted by weighted maximum likelihood to the trials. The "
          "weighted error share stands beside the mice's as a check on the weights.",
          "", "| dataset | sessions | drift trials | errors among them | weighted error share | "
          "slope k | midpoint m |", "|---|---|---|---|---|---|---|"]  # fmt: skip
    for ds, r in res.items():
        q = r["readout"]
        rl.append(
            f"| {NAMES[ds]} | {r['sessions']} | {q['trials']} | {q['errors']} | "
            f"{100 * q['error_share_weighted']:.1f}% | {q['slope']:.2f} "
            f"({q['slope_interval'][0]:.2f} to {q['slope_interval'][1]:.2f}) | "
            f"{q['midpoint']:+.2f} ({q['midpoint_interval'][0]:+.2f} to "
            f"{q['midpoint_interval'][1]:+.2f}) |"
        )
    rl += ["", "## With a lapse rate at each end, a sensitivity", "",
           "Set here and not ruled. P(right) = a + (1 - a - b) / (1 + exp(-k (z - m))), with a the "
           "share of right licks far to the left and b the share of left licks far to the right, "
           "each held below 0.5, fitted the same way. A lapse is a lick that does not follow the "
           "position at the go cue, which is what the decomposition calls a non-switch error "
           "(D-196).", "", "| dataset | slope k | midpoint m | lapse a, right licks far left | "
           "lapse b, left licks far right |", "|---|---|---|---|---|"]  # fmt: skip
    for ds, r in res.items():
        lp = r["readout"]["lapsed"]
        cells = [
            f"{lp[n]['value']:{f}} ({lp[n]['interval'][0]:{f}} to {lp[n]['interval'][1]:{f}})"
            for n, f in (("slope", ".2f"), ("midpoint", "+.2f"), ("lapse right", ".3f"),
                         ("lapse left", ".3f"))
        ]  # fmt: skip
        rl.append(f"| {NAMES[ds]} | " + " | ".join(cells) + " |")
    for ds, r in res.items():
        rl += ["", f"## {NAMES[ds]}, by bin", "", "| posterior mean at the go cue | drift trials | "
               "right licks | share right, weighted |", "|---|---|---|---|"]  # fmt: skip
        for b in r["readout"]["bins"]:
            share = 100 * b["share_weighted"]
            rl.append(f"| {b['from']:+.2f} to {b['to']:+.2f} | {b['trials']} | {b['right']} | "
                      f"{share:.1f}% |")  # fmt: skip
    rl.append("")
    (OUT / "readout.md").write_text("\n".join(rl), encoding="utf-8")
    print("\n".join(lines[4:]) + "\n" + "\n".join(rl[4:]))


if __name__ == "__main__":
    sys.exit(main())
