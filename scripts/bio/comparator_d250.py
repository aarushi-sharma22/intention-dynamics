"""D-250, what the comparator reads. Exploratory, on undisturbed trials only, their outcomes
unlocked, positions from the decode, no outcome of a silenced trial read.

First, on Chen's 58 sessions and Inagaki's 18 with a sigma, each session's decode rebuilt as its fit
built it (``noise_colour_d248``), the drift trials with a lick to either side, the lick to the
right fitted as a logistic function of one reading of the plan at a time, an intercept and a slope:

- the position at the go cue, the delay's last 50 ms bin,
- the mean over the delay's last 600 ms,
- the mean over the whole delay,
- a leaky integral over the delay, each bin weighted by exp(-(go - t) / tau) at its centre t, the
  weights summing to one, tau from 0.05 to 10 s in 31 steps even in log.

Each reading is cross-validated by session, every session held out in turn and the fit made on the
others, tau chosen for each held-out session as the one whose fit on the other sessions has the
highest log-likelihood. The held-out log-likelihood per trial of each reading, and each reading's
difference from the best, carry 95% intervals over 1,000 resamples of sessions. The best reading is
the one with the highest held-out log-likelihood, on each dataset on its own. The decode's axis is
fitted on half the correct trials over the delay's last 600 ms and its last 100 ms set to plus and
minus one, so the go-cue and last-600 ms readings sit on the axis built for them, and the
whole-delay and leaky readings include early positions read on an axis that has turned (D-225).
The bias cuts one way: an integrating reading that wins does so against it, and one that loses
leaves the comparison unable to tell.

Second, D-247's one-store twins, the ball on Chen's fitted store at each session's read sigma
times one factor, 500 runs from each stable point to 5.0 s, with D-247's own random numbers, each
of the four readouts acting on the ball's own path at 1 ms read against the store's unstable point
at each of Inagaki's thirteen delays, the mean over the last 600 ms before the delay's end, or over
the delay so far when it is shorter, the leaky integral at each dataset's tau chosen on all its
sessions. The go-cue readout is D-247's and gives back its factor. Under each readout, D-247's
comparison: each Inagaki session keeps its own share a of errors no switch makes, the twins supply
the switch curve, the factor on every session's sigma at which a + (1 - a) W(d) best fits
Inagaki's 250 session-by-delay cells, its interval over 1,000 resamples drawing Inagaki's sessions
and Chen's twins apart, the fitted curve against the mice's intervals delay by delay (D-247's
record), and the negative log-likelihood beside D-226's constant hazard, 4723.08, and Weibull,
4719.62. The twins' error share with their 2.2% lapses at the read sigma is set beside it.

The reading, fixed before the run as D-250 gives it. The readout that predicts the lick best is the
comparator's form. The misfit is resolved only if the switch curve under that readout fits the
mice's curve at least as well as the constant hazard, a negative log-likelihood at the fitted
factor no higher than 4723.08, and the fitted factor's interval holds 1. If the two datasets name
different readouts, the reading is taken under each and the misfit is resolved only if it is
resolved under both, a setting made here. Otherwise the misfit stays open with the readout ruled
out beside the rest.

Writes reports/bio/exploratory_comparator_d250.md and its run file.

    caffeinate -i uv run python scripts/bio/comparator_d250.py DATASET [DATASET ...]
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
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_depth_d226 as d226
import inagaki_delay_errors_exploratory as ide
import named_datasets as nd
import noise_colour_d248 as d248
import toy_lifetime_curve_d247 as d247

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins

D226 = d226.OUT / "runs" / "depth_d226.json.gz"
D247 = REPO_ROOT / "reports" / "toy" / "runs" / "toy_lifetime_curve_d247.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "exploratory_comparator_d250.md"
RUN = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_comparator_d250.json.gz"
TAUS = np.geomspace(0.05, 10.0, 31)
READINGS = ("go cue", "last 600 ms", "whole delay", "leaky")
LAST_S = 0.6
RESAMPLES, SEED = 1000, 20261103
NAMES = {"chen2021": "Chen", "inagaki2019": "Inagaki"}


#: The datasets D-250 named. A run names its own from these and fails on any other
#: (D-389 item 1).
NAMED = tuple(d248.DATASETS)
RULING = "D-250"


def _gz(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def positions(job: tuple[str, str]) -> dict[str, Any]:
    """One session's drift trials with a lick: the decoded delay and the lick to the right."""
    dataset, sid = job
    cfg = d248.DATASETS[dataset]
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    if dataset == "chen2021":
        rows, _ = reading.chen_rows(s)
        listed = lock.listed(dataset, sid)
        if any(int(i) in listed for i in s.trials["trial_id"][rows]):
            return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    else:
        a = analysis_set.build(s)
        rows = np.sort(np.concatenate([a.rows["correct"], a.rows["incorrect"]])).astype(np.int64)
    inst = reading.instrument(s, rows, dataset=dataset, span_s=cfg["span_s"])
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    lick = s.trials["lick_side_actual"][rows][inst.others].astype(str)
    assert "locked" not in lick, sid
    licked = np.isin(lick, ["left", "right"])
    delay = (inst.starts >= cfg["sample_s"] - 1e-9) & (
        inst.starts + d248.BIN_S <= cfg["span_s"] + 1e-9
    )
    z = inst.ml[np.ix_(inst.others[licked], np.flatnonzero(delay))]
    ago = cfg["span_s"] - (inst.starts[delay] + d248.BIN_S / 2)
    return {"session": sid, "failure": "", "z": z.tolist(), "ago": ago.tolist(),
            "y": (lick[licked] == "right").astype(int).tolist()}  # fmt: skip


def read(z: np.ndarray, ago: np.ndarray, name: str, tau: float = 1.0) -> np.ndarray:
    """One reading of each trial's decoded delay."""
    if name == "go cue":
        out: np.ndarray = z[:, -1]
    elif name == "last 600 ms":
        out = z[:, ago <= LAST_S].mean(axis=1)
    elif name == "whole delay":
        out = z.mean(axis=1)
    else:
        w = np.exp(-ago / tau)
        out = z @ (w / w.sum())
    return out


def logistic(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The intercept and slope of the lick on one reading, by Newton's method."""
    b = np.zeros(2)
    design = np.column_stack([np.ones_like(x), x])
    for _ in range(50):
        p = 1 / (1 + np.exp(-(design @ b)))
        grad = design.T @ (y - p)
        hess = (design * (p * (1 - p))[:, None]).T @ design + 1e-9 * np.eye(2)
        step = np.linalg.solve(hess, grad)
        b += step
        if np.abs(step).max() < 1e-10:
            break
    return b


def loglik(b: np.ndarray, x: np.ndarray, y: np.ndarray) -> float:
    eta = b[0] + b[1] * x
    return float(np.sum(y * eta - np.logaddexp(0.0, eta)))


def cross_validate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Each reading's held-out log-likelihood per session, every session held out in turn, and
    the tau chosen for each fold and on all sessions."""
    zs = [np.array(r["z"]) for r in rows]
    ys = [np.array(r["y"]) for r in rows]
    ago = [np.array(r["ago"]) for r in rows]
    xs = {nm: [read(z, a, nm) for z, a in zip(zs, ago, strict=True)] for nm in READINGS[:3]}
    leaky = [[read(z, a, "leaky", t) for z, a in zip(zs, ago, strict=True)] for t in TAUS]
    m = len(rows)
    held: dict[str, list[float]] = {nm: [] for nm in READINGS}
    taus = []

    def fit_on(xlist: list[np.ndarray], keep: list[int]) -> tuple[np.ndarray, float]:
        x = np.concatenate([xlist[i] for i in keep])
        y = np.concatenate([ys[i] for i in keep])
        b = logistic(x, y)
        return b, loglik(b, x, y)

    for s in range(m):
        keep = [i for i in range(m) if i != s]
        for nm in READINGS[:3]:
            b, _ = fit_on(xs[nm], keep)
            held[nm].append(loglik(b, xs[nm][s], ys[s]))
        fits = [fit_on(leaky[j], keep) for j in range(TAUS.size)]
        j = int(np.argmax([f[1] for f in fits]))
        taus.append(float(TAUS[j]))
        held["leaky"].append(loglik(fits[j][0], leaky[j][s], ys[s]))
    every = [fit_on(leaky[j], list(range(m)))[1] for j in range(TAUS.size)]
    return {"held": held, "trials": [int(y.size) for y in ys], "fold_taus": taus,
            "tau": float(TAUS[int(np.argmax(every))])}  # fmt: skip


def lick_summary(cv: dict[str, Any]) -> dict[str, Any]:
    held = {nm: np.array(v) for nm, v in cv["held"].items()}
    n = np.array(cv["trials"], dtype=float)
    per = {nm: float(v.sum() / n.sum()) for nm, v in held.items()}
    best = max(per, key=lambda k: per[k])
    draws = np.random.default_rng(SEED).integers(0, n.size, size=(RESAMPLES, n.size))
    iv = {nm: np.percentile([v[d].sum() / n[d].sum() for d in draws], [2.5, 97.5]).tolist()
          for nm, v in held.items()}  # fmt: skip
    gap = {
        nm: np.percentile(
            [(held[best][d] - v[d]).sum() / n[d].sum() for d in draws], [2.5, 97.5]
        ).tolist()
        for nm, v in held.items()
        if nm != best
    }
    return {"per_trial": per, "interval": iv, "best": best,
            "behind_best": {nm: per[best] - per[nm] for nm in gap}, "behind_interval": gap,
            "trials": int(n.sum()), "tau": cv["tau"],
            "fold_tau_quartiles": np.percentile(cv["fold_taus"], [25, 50, 75]).tolist(),
            }  # fmt: skip


def readouts(job: tuple[v2_twins.Twin, list[float], list[float], list[float]]) -> np.ndarray:
    """One twin's wrong-side share under every readout at every factor and delay, (readouts,
    factors, delays), the readouts the go cue, the last 600 ms, the whole delay and the leaky
    integral at each tau given, on D-247's paths."""
    twin, factors, delays, taus = job
    land = fk.store_at(1.0)
    timing = ss.Timing(twin.sample_s, max(delays), 0.0, 0.0, 0.0)
    side = np.repeat(np.array([-1, 1], dtype=np.int8), d247.RUNS_PER_SIDE)
    site = np.zeros(side.size, dtype=np.int8)
    held = round(twin.sample_s / ss.DT_S)
    ks = np.array([round(d / ss.DT_S) for d in delays])
    out = np.empty((3 + len(taus), len(factors), len(delays)))
    for j, f in enumerate(factors):
        seed = ss.seed_of(twin.session, d247.SALT, "ball")
        z = fk.ball(land, timing, side, site, f * twin.sigma, push=None, seed=seed,
                    config=fk.config())  # fmt: skip
        p = z[:, held:].astype(float)
        c = np.cumsum(p[:, 1:], axis=1)
        last = round(LAST_S / ss.DT_S)
        a = np.maximum(ks - last, 0)
        lower = np.where(a > 0, c[:, np.maximum(a - 1, 0)], 0.0)
        # the go cue, the last 600 ms, the whole delay, in the order of READINGS
        reads = [p[:, ks], (c[:, ks - 1] - lower) / (ks - a), c[:, ks - 1] / ks]
        for tau in taus:
            r = np.exp(-ss.DT_S / tau)
            num = lfilter([1.0], [1.0, -r], p[:, 1:], axis=1)[:, ks - 1]
            den = (1 - r**ks) / (1 - r)
            reads.append(num / den)
        for i, x in enumerate(reads):
            out[i, j] = (fk.sides(land, x) != side[:, None]).mean(axis=0)
    return out


def comparison(
    pool: ProcessPoolExecutor, err: np.ndarray, cells: tuple[Any, ...], *, m: int,
    w_sess: np.ndarray, sig: np.ndarray, wt: np.ndarray,
) -> dict[str, Any]:  # fmt: skip
    """D-247's comparison under one readout's wrong-side shares, (twins, factors, delays)."""
    nll = d247.profile(d247.fine(err), cells, m)
    best = float(d247.FINE[int(np.argmin(nll))])
    rng = np.random.default_rng(d247.SEED)
    tdraws = rng.integers(0, err.shape[0], size=(RESAMPLES, err.shape[0]))
    sdraws = rng.integers(0, m, size=(RESAMPLES, m))
    jobs = [(sdraws[b], tdraws[b], cells, err, sig, wt) for b in range(RESAMPLES)]
    fb = np.array(list(pool.map(d247.factor_resample, jobs, chunksize=20)))
    curve = d247.fit_curve(d247.fine(err), best, cells, w_sess)
    return {"factor": best, "interval": np.percentile(fb[:, 0], [2.5, 97.5]).tolist(),
            "nll": float(nll.min()), "curve": curve}  # fmt: skip


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    out: dict[str, Any] = {"commit": commit, "lick": {}, "twins": {}}
    prior = _gz(D226)
    d247_run = _gz(D247)
    mice = d247_run["mice"]
    lapse = float(_gz(d247.D246)["modes"]["one"]["lapse"])
    with ProcessPoolExecutor(max_workers=3) as pool:
        for dataset in names:
            got = list(pool.map(positions, [(dataset, sid) for sid in d248.sessions(dataset)]))
            rows = [g for g in got if not g["failure"]]
            out["lick"][dataset] = lick_summary(cross_validate(rows)) | {
                "sessions": len(rows),
                "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
            }  # fmt: skip
            print(f"{dataset} licks read, {time.time() - start:.0f} s", flush=True)

        cells = ide.counts()
        delays = sorted({x for mine in cells.values() for x in mine})
        s, d, e, n = d226.arrays(cells)
        di = np.searchsorted(delays, d)
        m = len(cells)
        w_sess = np.array([n[s == i].sum() for i in range(m)])
        twins, sig, wt = d247.chen_twins()
        taus = [out["lick"][ds]["tau"] for ds in names]
        jobs = [(t, d247.FACTORS.tolist(), delays, taus) for t in twins]
        err = np.stack(list(pool.map(readouts, jobs)), axis=1)  # (readouts, twins, factors, delays)
        print(f"twins run, {time.time() - start:.0f} s", flush=True)
        labels = [*READINGS[:3], *[f"leaky, {NAMES[ds]}'s tau" for ds in names]]
        one = int(np.flatnonzero(np.isclose(d247.FACTORS, 1.0))[0])
        for i, label in enumerate(labels):
            res = comparison(pool, err[i], (s, di, e, n), m=m, w_sess=w_sess, sig=sig, wt=wt)
            res["lapsed"] = (lapse + (1 - lapse) * err[i][:, one]).mean(axis=0).tolist()
            res["inside"] = int(sum(lo <= c <= hi for c, lo, hi in zip(
                res["curve"], *mice["curve_interval"], strict=True)))  # fmt: skip
            out["twins"][label] = res
        print(f"comparisons fitted, {time.time() - start:.0f} s", flush=True)
    constant = float(prior["hazard"]["constant"]["nll"])
    resolved = {}
    for ds in names:
        best = out["lick"][ds]["best"]
        label = f"leaky, {NAMES[ds]}'s tau" if best == "leaky" else best
        t = out["twins"][label]
        resolved[ds] = {"readout": label, "fits": t["nll"] <= constant,
                        "holds_one": t["interval"][0] <= 1.0 <= t["interval"][1]}  # fmt: skip
    out |= {"delays": delays, "mice": mice, "constant": constant,
            "weibull": float(prior["hazard"]["decreasing"]["nll"]), "lapse": lapse,
            "d247_factor": float(d247_run["factor"]["best"]),
            "resolved": resolved,
            "misfit_resolved": all(r["fits"] and r["holds_one"] for r in resolved.values()),
            "seconds": time.time() - start}  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _iv(x: list[float], scale: float = 1.0, fmt: str = ".3f") -> str:
    return f"{scale * x[0]:{fmt}} to {scale * x[1]:{fmt}}"


def note(r: dict[str, Any]) -> list[str]:
    lines = [
        "# D-250, what the comparator reads",
        "",
        f"Exploratory, built by `scripts/bio/comparator_d250.py` at {r['commit'][:7]}, on "
        "undisturbed trials only, their outcomes unlocked, positions from the decode on the "
        "drift trials with a lick. Intervals are 95% over 1,000 resamples of sessions.",
        "",
        "## The lick against four readings of the plan",
        "",
        "Held-out log-likelihood per trial, every session held out in turn, and each reading's "
        "shortfall from the best.",
        "",
        "| dataset | sessions, trials | reading | held-out log-likelihood per trial | behind the "
        "best |",
        "|---|---|---|---|---|",
    ]
    for ds, x in r["lick"].items():
        for nm in READINGS:
            behind = "best"
            if nm != x["best"]:
                gap = _iv(x["behind_interval"][nm], fmt=".4f")
                behind = f"{x['behind_best'][nm]:.4f} ({gap})"
            lines.append(
                f"| {NAMES[ds]} | {x['sessions']}, {x['trials']} | {nm} | "
                f"{x['per_trial'][nm]:.4f} ({_iv(x['interval'][nm], fmt='.4f')}) | {behind} |"
            )
    lines.append("")
    for ds, x in r["lick"].items():
        q = x["fold_tau_quartiles"]
        lines.append(
            f"{NAMES[ds]}: the leaky integral's tau on all sessions is {x['tau']:.3f} s, and over "
            f"the held-out folds its quartiles are {q[0]:.3f}, {q[1]:.3f} and {q[2]:.3f} s. "
            f"Sessions left out: {', '.join(x['failed']) or 'none'}."
        )
        lines.append("")
    lines += [
        "The decode's axis is fitted on the delay's last 600 ms and its last 100 ms set to plus "
        "and minus one, so the go-cue and last-600 ms readings sit on the axis built for them and "
        "the whole-delay and leaky readings include early positions read on a turned axis "
        "(D-225). The bias cuts one way: an integrating reading that wins does so against it, and "
        "one that loses leaves the comparison unable to tell.",
        "",
        "## The twins' switch curve under each readout",
        "",
        "D-247's comparison under each readout: the factor on every session's read sigma at "
        "which the twins' switch curve, with each Inagaki session's own share of errors no switch "
        f"makes, best fits Inagaki's cells, and its negative log-likelihood beside D-226's "
        f"constant hazard, {r['constant']:.2f}, and Weibull, {r['weibull']:.2f}.",
        "",
        "| readout | factor | negative log-likelihood | delays inside the mice's interval |",
        "|---|---|---|---|",
    ]
    for label, t in r["twins"].items():
        lines.append(
            f"| {label} | {t['factor']:.3f} ({_iv(t['interval'])}) | {t['nll']:.2f} | "
            f"{t['inside']} of {len(r['delays'])} |"
        )
    labels = list(r["twins"])
    lines += [
        "",
        f"The go-cue readout gives back D-247's factor, {r['twins']['go cue']['factor']:.3f} "
        f"against {r['d247_factor']:.3f}.",
        "",
        "The mice's curve from D-226 beside the fitted curve under each readout, each session's "
        "own share of errors no switch makes.",
        "",
        "| delay (s) | mice, D-226 | " + " | ".join(labels) + " |",
        "|---|---|" + "---|" * len(labels),
    ]
    mice = r["mice"]
    low, high = mice["curve_interval"]
    for j, dl in enumerate(r["delays"]):
        cells = " | ".join(f"{100 * r['twins'][lb]['curve'][j]:.1f}%" for lb in labels)
        lines.append(
            f"| {dl:g} | {100 * mice['curve'][j]:.1f}% ({100 * low[j]:.1f} to "
            f"{100 * high[j]:.1f}) | {cells} |"
        )
    lines += [
        "",
        f"The twins at the read sigma with their {100 * r['lapse']:.1f}% lapses, under each "
        "readout.",
        "",
        "| delay (s) | " + " | ".join(labels) + " |",
        "|---|" + "---|" * len(labels),
    ]
    for j, dl in enumerate(r["delays"]):
        cells = " | ".join(f"{100 * r['twins'][lb]['lapsed'][j]:.1f}%" for lb in labels)
        lines.append(f"| {dl:g} | {cells} |")
    lines += ["", "## The reading", ""]
    for ds, v in r["resolved"].items():
        lines.append(
            f"{NAMES[ds]}'s best reading gives the readout {v['readout']}: its curve "
            f"{'fits' if v['fits'] else 'does not fit'} the mice's at least as well as the "
            f"constant hazard, and its factor's interval "
            f"{'holds' if v['holds_one'] else 'does not hold'} 1."
        )
        lines.append("")
    lines += [
        "The reading fixed before the run: "
        + ("the misfit is resolved by the comparator's form." if r["misfit_resolved"] else
           "the misfit is not resolved, and it stays open with the readout ruled out beside the "
           "rest."),
        "",
    ]  # fmt: skip
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
