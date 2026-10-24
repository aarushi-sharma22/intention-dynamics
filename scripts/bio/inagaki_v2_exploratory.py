"""Exploratory: v2's instrument read on Inagaki 2019, as section 10 of prereg-bio1-v2 registers it
(D-135, #178). Labelled exploratory because v1 already used Inagaki's held-out trials (D-131).

The sessions, trials and halves are v1's: each Inagaki session's analysis set
(``fit.analysis_set``), its undisturbed correct and incorrect trials, and the fit half and score
half of v1's held-out list at 0.2 and 0.3 mW, with v1's inferred light off at the end of the ramp
(D-38). The instrument is v2's, as the Chen fit ran it (``fit.chen``), with Inagaki's trial cut
3.15 s back from the go cue:

- each session's tuned decode built from its undisturbed trials alone (``reading.instrument``),
  the same instrument the nuisance table read on Inagaki, with sigma and R from the multi-lag line,
  and a session without a sigma left out (D-123).
- the grid filter's fitting trials, the fit half's recovery phases from each trial's light off to
  the go cue and the undisturbed drift trials' last 600 ms of the delay, at full weight.
- the shared fit on the decoded recovery pairs for the range, the rivals through the filter, and
  D-148's three shapes through the filter on 10 coefficients.
- the score half read as section 7 reads Chen's: the bins of the last 600 ms of the delay from
  light off, scored by the filter, the margins raw and less the edf difference with 95% intervals
  over 1,000 resamples of sessions, and the two counts of the pass rule as the toy applied them,
  reported as an exploratory read and not a test.

No outcome of a silenced trial is read. Writes
reports/bio/inagaki_v2_exploratory/runs/exploratory_read.json.gz, from which
``scripts/bio/build_inagaki_v2_exploratory_note.py`` writes the note.

    caffeinate -i uv run python scripts/bio/inagaki_v2_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import filtered, shared

DATASET = analysis_set.DATASET
SPAN_S = analysis_set.SAMPLE_S + analysis_set.DELAY_S
OUT = REPO_ROOT / "reports" / "bio" / "inagaki_v2_exploratory"
COEFFICIENTS = chen.COEFFICIENTS


def _groups(
    loglik: npt.NDArray[np.float64],
    side: npt.NDArray[np.int8],
    offs: npt.NDArray[np.float64],
    inst: reading.Instrument,
    *,
    window_only: bool,
) -> list[tuple[npt.NDArray[np.float32], npt.NDArray[np.int8]]]:
    """Trials grouped by their first bin from light off, to the go cue, or within the last 600 ms
    of the delay when ``window_only``, as the fit and the score read them."""
    st = SETTINGS
    go = SPAN_S
    inside = inst.window if window_only else (inst.starts + st.bin_s <= go + 1e-9)
    last = int(np.flatnonzero(inside)[-1])
    firsts: dict[int, list[int]] = {}
    for i, off in enumerate(offs.tolist()):
        cols = np.flatnonzero(inside & (inst.starts >= off - 1e-9))
        if cols.size >= 2:
            firsts.setdefault(int(cols[0]), []).append(i)
    out = []
    for first, members in sorted(firsts.items()):
        m = np.array(members, dtype=np.int64)
        out.append((loglik[np.ix_(m, np.arange(first, last + 1))].astype(np.float32), side[m]))
    return out


def prepare(path: str) -> dict[str, Any] | None:
    s = read_session(Path(path))
    a = analysis_set.build(s)
    sid = s.sidecar.session_id
    if a.count("fit half") + a.count("score half") == 0:
        return None
    t = s.trials
    rows_u = np.sort(np.concatenate([a.rows["correct"], a.rows["incorrect"]])).astype(np.int64)
    record: dict[str, Any] = {
        "session": sid,
        "undisturbed": int(rows_u.size),
        "fit half": a.count("fit half"),
        "score half": a.count("score half"),
    }
    inst = reading.instrument(s, rows_u, dataset=DATASET, span_s=SPAN_S)
    if isinstance(inst, str):
        return {"record": record | {"failure": inst}}
    lags = reading.noise(inst)
    if lags["sigma"] is None:
        return {"record": record | {"failure": "noise"}}
    sigma = float(lags["sigma"])
    record |= {"failure": "", "sigma": sigma, "R": lags["intercept"] / 2}

    def decoded(rows: npt.NDArray[np.int64]) -> tuple[Any, Any, Any, Any]:
        z, loglik = inst.decode(s, rows)
        side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
        offs = a.off_s[rows] - (t["t_go"][rows] - SPAN_S)
        return z, loglik, side, offs

    z_fit, ll_fit, side_fit, off_fit = decoded(a.rows["fit half"])
    fitting = _groups(ll_fit, side_fit, off_fit, inst, window_only=False)
    fitting.append(
        (
            inst.loglik[np.ix_(inst.others, np.flatnonzero(inst.window))].astype(np.float32),
            inst.side[inst.others],
        )
    )
    n_u = rows_u.size
    paths = shared.Paths(
        name=sid,
        z=np.vstack([inst.ml, z_fit]),
        side=np.concatenate([inst.side, side_fit]),
        drift_trials=inst.others,
        fit_rows=n_u + np.arange(z_fit.shape[0], dtype=np.int64),
        score_rows=np.zeros(0, dtype=np.int64),
        off=float(np.median(off_fit)),
        starts=inst.starts,
        window=inst.window,
        go=SPAN_S,
        sigma=sigma,
        R=float(record["R"]),
        offs={n_u + i: float(o) for i, o in enumerate(off_fit.tolist())},
    )
    score_rows = a.rows["score half"]
    _, ll_score, side_score, off_score = decoded(score_rows)
    power = a.power[score_rows]
    scoring = {}
    for p in sorted({float(x) for x in power}):
        mine = np.isclose(power, p)
        scoring[f"{p:g}"] = _groups(
            ll_score[mine], side_score[mine], off_score[mine], inst, window_only=True
        )
    return {
        "record": record,
        "fit": filtered.Trials(sid, inst.grid, sigma, fitting),
        "paths": paths,
        "score": {p: filtered.Trials(sid, inst.grid, sigma, g) for p, g in scoring.items()},
    }


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    started = datetime.now(UTC)
    clock = time.time()
    list_hash = lock.sha256(lock.LIST_FILE)
    paths = [str(p) for p in sorted((PROCESSED_ROOT / DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        prepared = [p for p in pool.map(prepare, paths) if p is not None]
    used = [p for p in prepared if not p["record"]["failure"]]
    print(f"{len(prepared)} sessions with silenced trials, {len(used)} with a sigma", flush=True)
    cheap = shared.fit([p["paths"] for p in used], 0.0)
    if not cheap.ok:
        print(f"the shared fit failed: {cheap.failure}")
        return 1
    lo, hi = cheap.lo, cheap.hi
    fit_set = [p["fit"] for p in used]
    rivals, rival_info = filtered.fit_rivals(fit_set, filtered.models_of(cheap))
    models, info = filtered.fit_shapes(
        fit_set, COEFFICIENTS, lo=lo, hi=hi, line_k=rivals["single_well"].k
    )
    scored = []
    for p in used:
        row: dict[str, Any] = {"session": p["record"]["session"], "conditions": {}}
        for power, trials in p["score"].items():
            row["conditions"][power] = {
                "trials": int(sum(e.shape[0] for e, _ in trials.groups)),
                "pairs": trials.pairs,
                **{m: filtered.log_likelihood(models[m], trials) for m in cs.MODELS},
            }
        for m in cs.MODELS:
            row[m] = float(sum(c[m] for c in row["conditions"].values()))
        row["trials"] = int(sum(c["trials"] for c in row["conditions"].values()))
        row["pairs"] = int(sum(c["pairs"] for c in row["conditions"].values()))
        scored.append(row)
    edf = info["edf"]
    penalty = {r: float(edf["store"] - edf[r]) for r in cs.RIVALS}
    seed = reading.seed_of(DATASET, "exploratory", "v2/bootstrap")
    raw = filtered.margins(scored, dict.fromkeys(cs.RIVALS, 0.0), seed)
    penalised = filtered.margins(scored, penalty, seed)
    points = info["fixed_points"]["store"]
    bins = (cheap.centres.tolist(), cheap.pairs.tolist())
    run = {
        "exploratory": True,
        "commit": commit,
        "started": f"{started:%Y-%m-%dT%H:%M:%SZ}",
        "v1_list_sha256": list_hash,
        "sessions": [p["record"] for p in prepared],
        "range": [lo, hi],
        "bins": {"centres": bins[0], "pairs": bins[1]},
        "rivals": rival_info,
        "shapes": info,
        "scored": scored,
        "edf": edf,
        "penalty": penalty,
        "raw": raw,
        "penalised": penalised,
        "rule": filtered.store_passes(penalised, points, bins),
        "fixed_points": cs.fixed_point_table(points, lo, hi, bins),
        "seconds": round(time.time() - clock, 1),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "exploratory_read.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(run, indent=1, default=float) + "\n")
    print(f"wrote the record in {run['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
