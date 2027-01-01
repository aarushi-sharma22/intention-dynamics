"""D-249, D-248 run again with the read error read where the curve is read. Exploratory, on
undisturbed trials only, positions only, no outcome of a silenced trial read.

D-248 added to its simulated curve each session's read error R, half the multi-lag intercept on the
delay's last 600 ms, and applied it to a curve over the whole delay, where the data's lag-1 level
lies below twice that R. The one change, declared before this run: each session's R is half the
intercept of the same multi-lag line, lags 1 to 8 (D-110, D-125), read on the same bins the curve
uses, its drift trials over the whole delay. A session whose whole-delay intercept is not positive
has no R and is left out with its count reported, as D-123 leaves out a session whose slope is not
positive. Everything else is D-248's (``noise_colour_d248``): the sessions, the decodes, the
whole-delay positions and their lag curves, the white-noise ball on each dataset's fitted store
from each trial's own start, 20 runs a trial, with the same random numbers as D-248's, every
session's read sigma times one factor, the short-lag and long-lag factors by least squares over
lags 1 to 8 and over 16 to 30 on Chen and 16 to 36 on Inagaki, their ratio against 0.453, and
1,000 resamples of sessions.

The lag-1 level check comes first, on each dataset on its own: the simulated pooled variance at
lag 1 at the read sigma, the factor 1, set before any fit, against the data's pooled lag-1
variance and its 95% interval over the resamples. If the simulation lies outside that interval
the fit is not trusted, the dataset's run stops there and the record says so, with no factor
read. The check at the read sigma and on each dataset on its own are settings made here.

The reading, fixed before the run as D-248 gives it, on each dataset that passes the check. If the
ratio's interval lies below 1 and holds 0.453, the short-lag read is not the crossing sigma,
whether through coloured noise or confinement the short-lag fit missed, and the test does not
separate those two, and the law's sigma and store are then refitted at the timescale of crossing
by a dated decision for every dataset not yet tagged. If the ratio's interval holds 1, or lies
wholly above 0.614, both are ruled out and the misfit stays open. Anything else, the test cannot
tell. Stated with it, as in D-248: the decode is trained on the delay's last 600 ms and Chen's
early and late decoders correlate at 0.84 (D-225), so early-delay positions carry an error of axis
the simulation lacks, which adds long-lag variance to the data alone.

Writes reports/bio/exploratory_noise_colour_d249.md and its run file.

    caffeinate -i uv run python scripts/bio/noise_colour_d249.py DATASET [DATASET ...]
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
import named_datasets as nd
import noise_colour_d248 as d248

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.toy.routes import projection

OUT = REPO_ROOT / "reports" / "bio" / "exploratory_noise_colour_d249.md"
RUN = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_noise_colour_d249.json.gz"


#: The datasets D-249 named. A run names its own from these and fails on any other
#: (D-389 item 1).
NAMED = tuple(d248.DATASETS)
RULING = "D-249"


def one(job: tuple[str, str]) -> dict[str, Any]:
    """One session as D-248 reads it, with R from the whole delay's multi-lag intercept."""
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
    last = reading.noise(inst)
    if last["sigma"] is None:
        return {"session": sid, "failure": "noise"}
    delay = (inst.starts >= cfg["sample_s"] - 1e-9) & (
        inst.starts + d248.BIN_S <= cfg["span_s"] + 1e-9
    )
    z = inst.ml[np.ix_(inst.others, np.flatnonzero(delay))]
    whole = projection.multi_lag_noise(z, np.isfinite(z), bin_s=d248.BIN_S)
    if whole["intercept"] <= 0:
        return {"session": sid, "failure": "the whole delay's intercept is not positive"}
    r = whole["intercept"] / 2
    var, pairs = d248.lag_curve(z, cfg["long"][1])
    sim = d248.simulate(z, float(last["sigma"]), r, dataset, reading.seed_of(dataset, sid, "d248"))
    return {"session": sid, "failure": "", "sigma": float(last["sigma"]), "R": float(r),
            "R_last": float(last["intercept"] / 2), "sigma_whole": whole["sigma"],
            "drift_trials": int(inst.others.size), "bins": int(z.shape[1]),
            "data": var.tolist(), "pairs": pairs.tolist(), "sim": sim.tolist()}  # fmt: skip


def check(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The lag-1 level check: the simulation at the read sigma against the data's interval."""
    data, sim = d248.pooled(rows)
    at_one = int(np.flatnonzero(np.isclose(d248.FACTORS, 1.0))[0])
    draws = np.random.default_rng(d248.SEED).integers(
        0, len(rows), size=(d248.RESAMPLES, len(rows))
    )
    boot = [d248.pooled([rows[i] for i in d])[0][0] for d in draws]
    iv = np.percentile(boot, [2.5, 97.5]).tolist()
    level = float(sim[at_one, 0])
    w = np.array([r["pairs"][0] for r in rows])
    return {"data": float(data[0]), "interval": iv, "sim": level,
            "passes": bool(iv[0] <= level <= iv[1]),
            "two_r_whole": float(np.average([2 * r["R"] for r in rows], weights=w)),
            "two_r_last": float(np.average([2 * r["R_last"] for r in rows], weights=w)),
            }  # fmt: skip


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    out: dict[str, Any] = {"commit": commit, "factors": d248.FACTORS.tolist(), "datasets": {}}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for dataset in names:
            known = d248.sessions(dataset)
            got = list(pool.map(one, [(dataset, sid) for sid in known]))
            rows = [g for g in got if not g["failure"]]
            for g in rows:
                assert np.isclose(g["sigma"], known[g["session"]]["sigma"]), g["session"]
            gate = check(rows)
            result = d248.summarise(dataset, rows) if gate["passes"] else {"sessions": len(rows)}
            out["datasets"][dataset] = result | {
                "check": gate, "rows": rows,
                "failed": [f"{g['session']}, {g['failure']}" for g in got if g["failure"]],
            }  # fmt: skip
            print(f"{dataset} done, {time.time() - start:.0f} s", flush=True)
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    names = {"chen2021": "Chen", "inagaki2019": "Inagaki"}
    lines = [
        "# D-249, the colour of the noise with the read error read where the curve is read",
        "",
        f"Exploratory, built by `scripts/bio/noise_colour_d249.py` at {r['commit'][:7]}, on "
        "undisturbed trials only, positions only. D-248's run with one change: each session's "
        "read error R is half the multi-lag intercept over the whole delay's bins, the bins the "
        "curve uses. Intervals are 95% over 1,000 resamples of sessions.",
        "",
        "## The lag-1 level check",
        "",
        "| dataset | sessions | twice R, whole delay | twice R, last 600 ms | data at lag 1 | "
        "simulation at lag 1, read sigma | within the data's interval |",
        "|---|---|---|---|---|---|---|",
    ]
    for ds, x in r["datasets"].items():
        c = x["check"]
        lines.append(
            f"| {names[ds]} | {x['sessions']} | {c['two_r_whole']:.3f} | {c['two_r_last']:.3f} | "
            f"{c['data']:.3f} ({d248._iv(c['interval'])}) | {c['sim']:.3f} | "
            f"{'yes' if c['passes'] else 'no, the run stops here'} |"
        )
    lines.append("")
    passed = {ds: x for ds, x in r["datasets"].items() if x["check"]["passes"]}
    if passed:
        lines += [
            "## The factors",
            "",
            "| dataset | long lags | short-lag factor | long-lag factor | ratio | "
            "pooled read sigma | sigma the long lags imply |",
            "|---|---|---|---|---|---|---|",
        ]
        for ds, x in passed.items():
            iv, span = x["intervals"], d248.DATASETS[ds]["long"]
            lines.append(
                f"| {names[ds]} | {span[0]} to {span[1]} | {x['short']:.3f} "
                f"({d248._iv(iv['short'])}) | {x['long']:.3f} ({d248._iv(iv['long'])}) | "
                f"{x['ratio']:.3f} ({d248._iv(iv['ratio'])}) | {x['pooled_read_sigma']:.3f} | "
                f"{x['sigma_long']:.3f} ({d248._iv(iv['sigma_long'])}) |"
            )
        lines += ["", "Behaviour asks for 0.453 of the read sigma, 0.341 to 0.614 (D-247).", ""]
    readings = {
        "not the crossing sigma": "the ratio's interval lies below 1 and holds 0.453, so the "
        "short-lag read is not the crossing sigma, whether through coloured noise or "
        "confinement the short-lag fit missed, which the test does not separate",
        "ruled out": "the ratio's interval holds 1 or lies wholly above 0.614, so coloured noise "
        "and missed confinement are both ruled out and the misfit stays open",
        "cannot tell": "the ratio's interval neither holds 0.453 below 1 nor holds 1 or lies "
        "wholly above 0.614, so the test cannot tell",
    }
    for ds, x in r["datasets"].items():
        lines += [f"## {names[ds]}", ""]
        if not x["check"]["passes"]:
            lines += [
                "The simulation at the read sigma lies outside the data's lag-1 interval, so the "
                "fit is not trusted and no factor is read.",
                "",
                f"Sessions left out: {', '.join(x['failed']) or 'none'}.",
                "",
            ]
            continue
        cv = x["curves"]
        lags = [k for k in d248.SHOWN if k <= len(cv["data"])]
        q = x["per_session"]["ratio_quartiles"]
        lines += [
            "| lag (bins) | data | white ball at the read sigma | at the short-lag factor | "
            "at the long-lag factor |",
            "|---|---|---|---|---|",
            *[f"| {k} | {cv['data'][k - 1]:.4f} | {cv['read'][k - 1]:.4f} | "
              f"{cv['short'][k - 1]:.4f} | {cv['long'][k - 1]:.4f} |" for k in lags],
            "",
            f"Each session on its own: the ratio's quartiles are {q[0]:.3f}, {q[1]:.3f} and "
            f"{q[2]:.3f}. Sessions left out: {', '.join(x['failed']) or 'none'}.",
            "",
            f"The reading fixed before the run: {readings[x['reading']]}.",
            "",
        ]  # fmt: skip
    lines += [
        "Stated with the reading, as in D-248: the decode is trained on the delay's last 600 ms "
        "and Chen's early and late decoders correlate at 0.84 (D-225), so early-delay positions "
        "carry an error of axis the simulation lacks, which adds long-lag variance to the data "
        "alone.",
        "",
    ]
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
