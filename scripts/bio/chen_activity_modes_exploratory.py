"""Exploratory, not registered: the one-line axis's loading on four activity axes on Chen (D-237).

Step 1 of the two-axis toy (`reports/bio/chen_fit/exploratory_activity_axis.md`) found the
design's activity level, each hemisphere's equal-weight mean z-scored count, accounting for about
1% to 2% of the one-line steps' variance. This reads the same loading with the second modes the
authors used beside it, each built per hemisphere from the instrument's training trials, as the
authors built them from trial averages, and made orthogonal to the hemisphere's choice mode by
Gram-Schmidt with the choice mode first, as both papers did:

- equal: the design's a, every unit's z-scored count weighted alike, not orthogonalised.
- ramping: Finkelstein 2021's Ramping mode, each unit's mean rate in the delay's last 0.5 s less
  its mean rate in the 0.5 s before the sample, both lick directions pooled.
- svd: Inagaki 2019's ramping mode as its methods read, the first left singular vector of the
  units-by-trials matrix of rates in each bin of the delay's last 600 ms, averaged over those bins.
- svd, centred: the same with each bin's matrix centred on each side's mean, the leading
  direction of trial-to-trial variance within a side, since the methods do not say whether the
  matrix was centred.

The choice mode is the right less left training trials' mean rate over the delay's last 600 ms.
Each axis is read on the drift trials by projecting their rates, an unrecorded unit's rate being
its mean in that bin over the trials it records, and the one-line instrument's decoded positions in
the delay's last 600 ms are regressed on both hemispheres' projections within each side and bin,
in positions and in steps at each lag of 1 to 8 bins.

Only undisturbed trials are read, positions only and no outcome, and the run stops on a session
whose undisturbed trial the v2 list holds. Nothing registered is touched.

Writes reports/bio/chen_fit/exploratory_activity_modes.md and its run file.

    caffeinate -i uv run python scripts/bio/chen_activity_modes_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import spearmanr

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.cells import BASE_BIN_S, coarsen

FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "exploratory_activity_modes.md"
RUN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_activity_modes.json.gz"
HEMISPHERES = ("left", "right")
AXES = ("equal", "ramping", "svd", "svd, centred")
PRE_S, LATE_S = 0.5, 0.5
LAGS = range(1, 9)
MIN_UNITS = 5
Array = npt.NDArray[np.float64]


def _unit(v: Array) -> Array:
    n = float(np.linalg.norm(v))
    out: Array = v / n if n > 0 else v
    return out


def _orthogonal(v: Array, to: Array) -> Array:
    """``v`` less its part along ``to``, both taken as directions, normalised."""
    return _unit(v - (v @ to) * to)


def _first_vector(x: Array) -> Array:
    """The first left singular vector of ``x``, signed so that it points along x's mean."""
    u = np.linalg.svd(x, full_matrices=False)[0][:, 0]
    out: Array = u if u @ x.mean(axis=1) >= 0 else -u
    return out


def directions(
    rates: Array, pre: Array, *, train: npt.NDArray[np.int64], side: npt.NDArray[np.int8],
    window: npt.NDArray[np.bool_], late: npt.NDArray[np.bool_],
) -> dict[str, Array]:  # fmt: skip
    """The three authors' axes of one hemisphere, each orthogonal to its choice mode. ``rates``
    is units x trials x bins and ``pre`` units x trials, the rates before the sample."""
    right, left = train[side[train] == 1], train[side[train] == -1]
    choice = _unit(rates[:, right][:, :, window].mean(axis=(1, 2))
                   - rates[:, left][:, :, window].mean(axis=(1, 2)))  # fmt: skip
    ramp = rates[:, train][:, :, late].mean(axis=(1, 2)) - pre[:, train].mean(axis=1)
    raw: list[Array] = []
    centred: list[Array] = []
    for b in np.flatnonzero(window):
        x = rates[:, train, b]
        raw.append(_first_vector(x))
        c = x.copy()
        for sd in (1, -1):
            mine = side[train] == sd
            c[:, mine] -= c[:, mine].mean(axis=1, keepdims=True)
        u = np.linalg.svd(c, full_matrices=False)[0][:, 0]
        centred.append(u if not centred or u @ centred[0] >= 0 else -u)
    return {
        "ramping": _orthogonal(ramp, choice),
        "svd": _orthogonal(np.mean(raw, axis=0), choice),
        "svd, centred": _orthogonal(np.mean(centred, axis=0), choice),
    }


def _share(y: Array, x: Array) -> float:
    y, x = y - y.mean(), x - x.mean(axis=0)
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    return float(1 - (y - x @ beta).var() / y.var()) if y.var() > 0 else float("nan")


def loading(ml: Array, axes: dict[str, Array], drift: Any, side: Any, win: Any) -> dict[str, Any]:
    """The share of the decoded positions' variance, and of their steps' at each lag, that both
    hemispheres' projections account for, within each side and bin."""
    out: dict[str, Any] = {}
    pos_y, pos_x = [], []
    steps: dict[int, tuple[list[Array], list[Array]]] = {k: ([], []) for k in LAGS}
    for sd in (1, -1):
        d = drift[side[drift] == sd]
        y = ml[np.ix_(d, win)]
        x = np.stack([axes[h][np.ix_(d, win)] for h in HEMISPHERES], axis=-1)
        pos_y.append((y - y.mean(axis=0)).ravel())
        pos_x.append((x - x.mean(axis=0)).reshape(-1, 2))
        for k in LAGS:
            steps[k][0].append((y[:, k:] - y[:, :-k]).ravel())
            steps[k][1].append((x[:, k:] - x[:, :-k]).reshape(-1, 2))
    out["positions"] = _share(np.concatenate(pos_y), np.vstack(pos_x))
    out["steps_by_lag"] = [_share(np.concatenate(steps[k][0]), np.vstack(steps[k][1]))
                           for k in LAGS]  # fmt: skip
    return out


def one(job: tuple[str, float]) -> dict[str, Any]:
    sid, sigma = job
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    rows, _ = reading.chen_rows(s)
    listed = lock.listed(chen.DATASET, sid)
    if any(int(i) in listed for i in s.trials["trial_id"][rows]):
        return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    inst = reading.instrument(s, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    if reading.noise(inst)["sigma"] != sigma:
        return {"session": sid, "failure": "sigma differs from the fit record"}
    span = chen.SPAN_S + PRE_S
    cut = s.trials["t_go"][rows] - span
    per = round(SETTINGS.bin_s / BASE_BIN_S)
    counts = analysis_set.base_counts(s, rows, cut, round(span / BASE_BIN_S), BASE_BIN_S)
    binned = coarsen(counts, per).astype(float)
    n_pre = round(PRE_S / SETTINGS.bin_s)
    present = analysis_set.recording(s, rows)
    rates = binned[:, :, n_pre:] / SETTINGS.bin_s
    pre = binned[:, :, :n_pre].mean(axis=2) / SETTINGS.bin_s
    for u in np.flatnonzero(~present.all(axis=1)):
        mine = present[u]
        rates[u, ~mine] = rates[u, mine].mean(axis=0) if mine.any() else 0.0
        pre[u, ~mine] = pre[u, mine].mean() if mine.any() else 0.0
    starts = inst.starts
    delay = (starts >= reading.CHEN_SAMPLE_S - 1e-9) & (
        starts + SETTINGS.bin_s <= chen.SPAN_S + 1e-9
    )
    late = delay & (starts >= chen.SPAN_S - LATE_S - 1e-9)
    hemi = s.units["hemisphere"].astype(str)
    projected: dict[str, dict[str, Array]] = {a: {} for a in AXES}
    for h in HEMISPHERES:
        units = np.flatnonzero((hemi == h) & (present.sum(axis=1) >= 10))
        if units.size < MIN_UNITS:
            return {"session": sid, "failure": f"fewer than {MIN_UNITS} units in {h} ALM"}
        r = rates[units]
        mu = r[:, :, delay].mean(axis=(1, 2), keepdims=True)
        sd = r[:, :, delay].std(axis=(1, 2), keepdims=True)
        z = np.where(sd > 0, (r - mu) / np.where(sd > 0, sd, 1.0), 0.0)
        projected["equal"][h] = z.mean(axis=0)
        axes = directions(r, pre[units], train=inst.train, side=inst.side, window=inst.window,
                          late=late)  # fmt: skip
        for name, w in axes.items():
            projected[name][h] = np.einsum("u,utb->tb", w, r)
    win = np.flatnonzero(inst.window)
    return {
        "session": sid, "failure": "", "sigma": sigma, "drift_trials": int(inst.others.size),
        "loading": {a: loading(inst.ml, projected[a], inst.others, inst.side, win) for a in AXES},
    }  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    jobs = [(s["session"], float(s["sigma"])) for s in record["sessions"] if not s["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, jobs))
    if any("v2 list" in g["failure"] for g in got):
        print("stopped: an undisturbed trial is on the v2 list")
        return 1
    run = {"commit": commit, "fit_commit": record["commit"], "sessions": got}
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh)
    lines = note(run)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _q(x: list[float]) -> str:
    v = np.asarray([y for y in x if np.isfinite(y)], dtype=float)
    lo, mid, hi = np.percentile(v, [25, 50, 75])
    return f"{mid:.3f} ({lo:.3f} to {hi:.3f})"


def note(run: dict[str, Any]) -> list[str]:
    ok = [g for g in run["sessions"] if not g["failure"]]
    sig = np.array([g["sigma"] for g in ok])
    w = np.array([g["drift_trials"] for g in ok], dtype=float)
    pooled = np.sqrt(np.sum(w * sig**2) / w.sum())
    rows, against = [], []
    for a in AXES:
        lag = [[g["loading"][a]["steps_by_lag"][k] for g in ok] for k in range(len(LAGS))]
        rows.append(f"| {a} | {_q([g['loading'][a]['positions'] for g in ok])} | "
                    + " | ".join(_q(lag[k]) for k in (0, 3, 7)) + " |")  # fmt: skip
        share = np.array(lag[-1])
        rho, p = spearmanr(sig, share)
        cut = np.sqrt(np.sum(w * sig**2 * (1 - share)) / w.sum())
        against.append(f"| {a} | {rho:.2f} (p = {p:.3f}) | {pooled:.3f} to {cut:.3f} | "
                       f"{np.median(sig):.3f} to "
                       f"{np.median(sig * np.sqrt(1 - share)):.3f} |")  # fmt: skip
    failed = [g for g in run["sessions"] if g["failure"]]
    return [
        "# Exploratory: the one-line axis's loading on four activity axes on Chen (D-237)",
        "",
        "Exploratory, not registered. Built by "
        f"`scripts/bio/chen_activity_modes_exploratory.py` at "
        f"{run['commit'][:7]} on {len(ok)} sessions of the v2 fit at {run['fit_commit'][:7]}, "
        "their undisturbed trials alone, positions only. Each axis is built per hemisphere on the "
        "instrument's training trials and read on its drift trials. The authors' three are made "
        "orthogonal to the hemisphere's choice mode, the choice mode first. The share is the part "
        "of the one-line decoded positions' variance, or of their steps' at the lag given in 50 ms "
        "bins, that both hemispheres' projections account for within each side and bin in the "
        "delay's last 600 ms, the median over sessions with the quartiles.",
        "",
        "| axis | share of the positions | steps, lag 1 | steps, lag 4 | steps, lag 8 |",
        "|---|---|---|---|---|",
        *rows,
        "",
        "## Against the read sigma",
        "",
        "The rank correlation over sessions of each axis's share of the steps at lag 8 with the "
        "session's read sigma, and the read sigma, pooled over sessions weighted by drift trials "
        "and at the median, before and after each session's read variance loses that share in "
        "full.",
        "",
        "| axis | rank correlation with sigma | pooled sigma | median sigma |",
        "|---|---|---|---|",
        *against,
        "",
        "Sessions left out: "
        + (", ".join(f"{g['session']}, {g['failure']}" for g in failed) or "none") + ".",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
