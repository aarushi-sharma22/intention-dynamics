"""D-251, is a crossing a switch? Exploratory, on undisturbed trials only, their outcomes unlocked,
positions only, no outcome of a silenced trial read.

On the drift trials with a lick of Chen's 58 sessions and Inagaki's 18 with a sigma, each session's
decode rebuilt as its fit built it (``noise_colour_d248``), the grid filter runs over the delay's
bins from a flat prior at its start, as D-197 ran it, with the dataset's fitted store and the
session's read sigma, and gives each trial's posterior at the go cue. Its mass beyond the store's
unstable point on the side opposite the instruction is the trial's crossing probability. Trials are
binned by it, 0 to 0.2 up to 0.8 to 1, and each bin's share of licks to the wrong side, pooled over
sessions, carries a 95% interval over 1,000 resamples of sessions.

The yardstick. A lapse sends the lick to the wrong side whatever the store holds (D-246), so lapses
add to the wrong licks, and the top bin's posteriors run from 0.8 to 1. So if a crossing is a switch
and the posterior is calibrated, a bin's wrong-lick share is its mean posterior plus lapses on the
rest, about 0.9 in the top bin, not 1 less the lapse rate. The calibration line is that, with
D-246's 2.2% lapses, Chen's, which Inagaki has no measure of its own beside. The yardstick that
carries the instrument with it: D-246's one-store twins of Chen's 58 standard-task sessions, the
ball on Chen's fitted store at each session's read sigma, the lick read from the ball at the go cue
with the 2.2% lapses, every cell decoded at D-245's R knob with the decode's per-bin likelihoods
kept, and the same filter at the twin's read sigma, so that a crossing is a switch by construction.
The twins' top-bin share carries a 95% interval over 1,000 resamples of twins.

The reading, fixed before the run, on Chen, at the read sigma. If Chen's top-bin wrong-lick share
lies inside the twins' interval, a confident crossing is a switch and the misfit is elsewhere. If
Chen's interval lies wholly below the twins', most confident crossings are not switches, and the
record says the plan's basin boundary is not a point on this axis, the two-axis instrument's case
stated as a measurement. Anything in between, the test cannot tell. Beside it: the same on Chen with
the filter at 0.453 of each session's read sigma, the sigma behaviour asks for (D-247), to show how
far the answer moves with the filter's sigma, since the posterior is built from the read sigma and
the store under test. Inagaki at both sigmas against its calibration line, with no verdict.

Writes reports/bio/exploratory_crossing_switch_d251.md and its run file.

    caffeinate -i uv run python scripts/bio/crossing_switch_d251.py DATASET [DATASET ...]
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chen_lifetime_exploratory as life
import named_datasets as nd
import noise_colour_d248 as d248
import toy_hemispheres_d245 as d245
import toy_hemispheres_d246 as d246

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.toy import hemispheres as hm
from intention.bio.toy.routes import tuned
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins

OUT = REPO_ROOT / "reports" / "bio" / "exploratory_crossing_switch_d251.md"
RUN = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_crossing_switch_d251.json.gz"
EDGES = np.array([0.0, 0.2, 0.4, 0.6, 0.8, 1.0 + 1e-9])
FACTORS = (1.0, 0.453)  # the read sigma, and behaviour's share of it (D-247)
RESAMPLES, SEED = 1000, 20261103
NAMES = {"chen2021": "Chen", "inagaki2019": "Inagaki"}


#: The datasets D-251 named. A run names its own from these and fails on any other
#: (D-389 item 1).
NAMED = tuple(d248.DATASETS)
RULING = "D-251"


def hill(dataset: str) -> float:
    """The store's unstable point between its two plan wells."""
    if dataset == "chen2021":
        points = life._fit()["pooled"]["shapes"]["fixed_points"]["store"]
    else:
        points = d248._gz(d248.INAGAKI_READ)["shapes"]["fixed_points"]["store"]
    left = max(s for s in points["both stable"] if s < 0)
    right = min(s for s in points["both stable"] if s > 0)
    return float(next(u for u in points["both unstable"] if left < u < right))


def final_posterior(
    grid: np.ndarray, loglik: np.ndarray, drift: Callable[[np.ndarray], np.ndarray], sigma: float
) -> np.ndarray:
    """Each trial's filtered posterior on the grid at the last bin, from a flat prior at the
    first, as ``tuned.forward_filter`` runs it."""
    step = tuned.transition(grid, drift(grid), np.full(grid.shape, sigma), d248.BIN_S)
    trials, bins, _ = loglik.shape
    posterior = np.full((trials, grid.size), 1.0 / grid.size)
    for k in range(bins):
        prior = posterior @ step if k else posterior
        log_post = np.log(np.maximum(prior, 1e-300)) + loglik[:, k]
        log_post -= log_post.max(axis=1, keepdims=True)
        posterior = np.exp(log_post)
        posterior /= posterior.sum(axis=1, keepdims=True)
    return posterior


def crossing(posterior: np.ndarray, grid: np.ndarray, side: np.ndarray, at: float) -> np.ndarray:
    """Each trial's posterior mass beyond the unstable point, on the side opposite its
    instruction."""
    beyond_right = posterior[:, grid > at].sum(axis=1)
    # the clip keeps a mass that rounds a hair past one from leaving every bin
    out: np.ndarray = np.clip(np.where(side == 1, 1 - beyond_right, beyond_right), 0.0, 1.0)
    return out


def drift_of(dataset: str) -> Callable[[np.ndarray], np.ndarray]:
    grid, drift, lo, hi = d248.store(dataset)

    def f(z: np.ndarray) -> np.ndarray:
        out: np.ndarray = np.interp(np.clip(z, lo, hi), grid, drift)
        return out

    return f


def real(job: tuple[str, str, float]) -> dict[str, Any]:
    """One session's crossing probabilities at each filter sigma, its sides and its licks."""
    dataset, sid, sigma = job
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
    keep = inst.others[np.isin(lick, ["left", "right"])]
    licked = np.where(lick[np.isin(lick, ["left", "right"])] == "right", 1, -1)
    cols = np.flatnonzero(
        (inst.starts >= cfg["sample_s"] - 1e-9) & (inst.starts + d248.BIN_S <= cfg["span_s"] + 1e-9)
    )
    grid, loglik = fp.ascending(inst.grid, inst.loglik[np.ix_(keep, cols)].astype(np.float32))
    side = inst.side[keep]
    drift, at = drift_of(dataset), hill(dataset)
    probs = {str(f): crossing(final_posterior(grid, np.asarray(loglik, dtype=float), drift,
                                              f * sigma), grid, side, at).tolist()
             for f in FACTORS}  # fmt: skip
    return {"session": sid, "failure": "", "side": side.tolist(), "lick": licked.tolist(),
            "probs": probs}  # fmt: skip


def twin(job: tuple[v2_twins.Twin, float, float]) -> dict[str, Any]:
    """One twin's crossing probabilities at its read sigma, through the decode and the filter."""
    tw, lam, lapse = job
    cfg = fk.config()
    timing = ss.chen_timing(tw)
    land = fk.store_at(1.0)
    side, site = ss.layout(tw, hm.seed_of(tw, "layout"), {})
    cells = ss.knob(ss.draw(cfg, tw.units, hm.seed_of(tw, "cells")), lam)
    left = ss.hemispheres(tw.units, tw.left_share)
    z = fk.ball(land, timing, side, site, tw.sigma, push=None, seed=hm.seed_of(tw, "ball"),
                config=cfg)  # fmt: skip
    lick = fk.sides(land, z[:, -1])
    lapsed = np.random.default_rng(hm.seed_of(tw, "lapse")).random(side.size) < lapse
    lick = np.where(lapsed, -side, lick).astype(np.int8)
    base = ss.counts(cells, z, left, site, timing.light())
    dec = ss.decode(base, side, lick == side, np.zeros(side.size, dtype=bool), go=timing.go,
                    split_seed=hm.seed_of(tw, "training"), emissions=True)  # fmt: skip
    if isinstance(dec, str) or dec.grid is None or dec.loglik is None:
        return {"session": tw.session, "failure": dec if isinstance(dec, str) else "emissions"}
    cols = np.flatnonzero(
        (dec.starts >= timing.sample_s - 1e-9) & (dec.starts + d248.BIN_S <= dec.go + 1e-9)
    )
    keep = dec.drift_trials
    grid, loglik = fp.ascending(dec.grid, dec.loglik[np.ix_(keep, cols)].astype(np.float32))
    drift = drift_of("chen2021")
    post = final_posterior(grid, np.asarray(loglik, dtype=float), drift, tw.sigma)
    return {"session": tw.session, "failure": "", "side": side[keep].tolist(),
            "lick": lick[keep].tolist(),
            "probs": {"1.0": crossing(post, grid, side[keep], land.boundary).tolist()}}  # fmt: skip


def bins(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    """Per crossing bin, pooled over sessions: trials, mean crossing probability and wrong-lick
    share, with the share's interval over resamples of sessions."""
    per = []
    for r in rows:
        p = np.array(r["probs"][key])
        wrong = np.array(r["lick"]) != np.array(r["side"])
        b = np.digitize(p, EDGES) - 1
        per.append(np.array([[(b == i).sum(), p[b == i].sum(), wrong[b == i].sum()]
                             for i in range(EDGES.size - 1)]))  # fmt: skip
    arr = np.array(per)  # sessions x bins x (trials, posterior sum, wrong)
    tot = arr.sum(axis=0)
    draws = np.random.default_rng(SEED).integers(0, len(rows), size=(RESAMPLES, len(rows)))
    boot = np.array([arr[d].sum(axis=0) for d in draws])
    with np.errstate(invalid="ignore", divide="ignore"):
        share = boot[:, :, 2] / boot[:, :, 0]
    return {
        "trials": tot[:, 0].astype(int).tolist(),
        "mean_posterior": (tot[:, 1] / np.maximum(tot[:, 0], 1)).tolist(),
        "wrong": (tot[:, 2] / np.maximum(tot[:, 0], 1)).tolist(),
        "interval": [np.nanpercentile(share[:, i], [2.5, 97.5]).tolist()
                     for i in range(EDGES.size - 1)],
    }  # fmt: skip


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    lapse = float(d245._gz(d246.RUN)["modes"]["one"]["lapse"])
    out: dict[str, Any] = {"commit": commit, "lapse": lapse, "real": {}}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for dataset in names:
            known = d248.sessions(dataset)
            jobs = [(dataset, sid, float(k["sigma"])) for sid, k in known.items()]
            got = list(pool.map(real, jobs))
            rows = [g for g in got if not g["failure"]]
            out["real"][dataset] = {
                "sessions": len(rows), "hill": hill(dataset),
                "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
                **{str(f): bins(rows, str(f)) for f in FACTORS},
            }  # fmt: skip
            print(f"{dataset} filtered, {time.time() - start:.0f} s", flush=True)
        lam = {k["session"]: k["lam"] for k in d245._gz(d246.D245)["knobs"]}
        twins = [t for t in v2_twins.load()[0] if t.standard]
        got = list(pool.map(twin, [(t, lam[t.session], lapse) for t in twins]))
    rows = [g for g in got if not g["failure"]]
    out["twins"] = bins(rows, "1.0") | {
        "sessions": len(rows),
        "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
    }  # fmt: skip
    print(f"twins filtered, {time.time() - start:.0f} s", flush=True)
    chen, tw = out["real"]["chen2021"]["1.0"], out["twins"]
    top = EDGES.size - 2
    if tw["interval"][top][0] <= chen["wrong"][top] <= tw["interval"][top][1]:
        reading_ = "switch"
    elif chen["interval"][top][1] < tw["interval"][top][0]:
        reading_ = "not switches"
    else:
        reading_ = "cannot tell"
    out |= {"reading": reading_, "seconds": time.time() - start}
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _cell(b: dict[str, Any], i: int) -> str:
    if not b["trials"][i]:
        return "none"
    iv = b["interval"][i]
    return f"{100 * b['wrong'][i]:.1f}% ({100 * iv[0]:.1f} to {100 * iv[1]:.1f}), {b['trials'][i]}"


def note(r: dict[str, Any]) -> list[str]:
    labels = [f"{EDGES[i]:.1f} to {min(EDGES[i + 1], 1.0):.1f}" for i in range(EDGES.size - 1)]
    lam = r["lapse"]
    readings = {
        "switch": "Chen's top-bin wrong-lick share lies inside the twins' interval, so a "
        "confident crossing is a switch and the misfit is elsewhere",
        "not switches": "Chen's top-bin interval lies wholly below the twins', so most confident "
        "crossings are not switches, and the plan's basin boundary is not a point on this axis, "
        "the two-axis instrument's case stated as a measurement",
        "cannot tell": "Chen's top-bin share lies outside the twins' interval without its own "
        "interval lying wholly below theirs, so the test cannot tell",
    }
    lines = [
        "# D-251, is a crossing a switch",
        "",
        f"Exploratory, built by `scripts/bio/crossing_switch_d251.py` at {r['commit'][:7]}, on "
        "undisturbed drift trials with a lick, outcomes unlocked, positions only. The filter's "
        "posterior at the go cue from a flat prior at the delay's start, with the dataset's "
        "fitted store, and its mass beyond the store's unstable point on the side opposite the "
        "instruction. Each cell is the wrong-lick share with its 95% interval over 1,000 "
        "resamples of sessions or twins, and the trials in the bin. The calibration line is a "
        f"bin's mean posterior plus {100 * lam:.1f}% lapses on the rest, lapses adding to the "
        "wrong licks (D-246).",
        "",
        "| crossing probability | Chen, read sigma | calibration line | twins, read sigma | "
        "calibration line | Chen, 0.453 of it | Inagaki, read sigma | Inagaki, 0.453 of it |",
        "|---|---|---|---|---|---|---|---|",
    ]
    c1, c2 = r["real"]["chen2021"]["1.0"], r["real"]["chen2021"]["0.453"]
    i1, i2 = r["real"]["inagaki2019"]["1.0"], r["real"]["inagaki2019"]["0.453"]
    tw = r["twins"]

    def line(b: dict[str, Any], i: int) -> str:
        p = b["mean_posterior"][i]
        return f"{100 * (p + (1 - p) * lam):.1f}%" if b["trials"][i] else "none"

    for i, lb in enumerate(labels):
        lines.append(
            f"| {lb} | {_cell(c1, i)} | {line(c1, i)} | {_cell(tw, i)} | {line(tw, i)} | "
            f"{_cell(c2, i)} | {_cell(i1, i)} | {_cell(i2, i)} |"
        )
    lines += [
        "",
        f"Chen's unstable point is at {r['real']['chen2021']['hill']:.3f} and Inagaki's at "
        f"{r['real']['inagaki2019']['hill']:.3f}. Left out: Chen "
        f"{', '.join(r['real']['chen2021']['failed']) or 'none'}, Inagaki "
        f"{', '.join(r['real']['inagaki2019']['failed']) or 'none'}, twins "
        f"{', '.join(tw['failed']) or 'none'}.",
        "",
        f"The reading fixed before the run: {readings[r['reading']]}. Inagaki is reported against "
        "its calibration line with no verdict, Chen's lapse rate standing in for its own.",
        "",
    ]
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
