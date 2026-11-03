"""D-243, exploratory: do Chen's two hemispheres cover for each other, and does the lick follow the
pair rather than either one alone?

On the 58 standard-task sessions with a sigma in the v2 fit, each hemisphere gets its own one-line
instrument, built as the fit builds it (``reading.instrument``) on its undisturbed trials from that
hemisphere's units alone, so that each reads its own choice coordinate. Both instruments train on
the same trials, the split depending on the trials and not the units, and everything below is
read on the drift trials, the undisturbed trials that trained neither.

Each hemisphere's hill is the unstable point between the plan wells of the shared fit of the binned
drift on its drift trials' last 600 ms over all sessions (``routes.shared.fit``, w = 1), read per
hemisphere. A trial's hemisphere has crossed when its mean position over the delay's last 100 ms
sits beyond that hill from the instructed side. Per trial the lick is the session's own record of
the side licked. Counted over sessions: the share of trials where each hemisphere crossed, where
the two disagree, and on those which hemisphere the lick follows, the left or the right and the one
that crossed or the one that held, beside the share where both cross and how often the lick then
goes to the crossed side, and the share where neither crossed and the lick still goes wrong. Shares
are pooled as the sum of counts over the sum of trials, with 95% intervals over 1,000 resamples of
sessions. Since the instrument trains on half the correct trials, a correct drift trial weighs the
session's correct trials over its correct drift trials and an incorrect one weighs one, as D-213
weighted them, so that the shares stand for all the undisturbed trials.

Only undisturbed trials are read, which the v2 list does not hold, and the run stops on a session
whose undisturbed trial it does. Nothing registered is touched.

Writes reports/bio/chen_fit/exploratory_hemispheres_d243.md and its run file.

    caffeinate -i uv run python scripts/bio/chen_hemispheres_d243.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from typing import Any

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen, reading
from intention.bio.toy.routes import shared

FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "exploratory_hemispheres_d243.md"
RUN = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_hemispheres_d243.json.gz"
HEMISPHERES = ("left", "right")
TAIL_BINS = 2  # the delay's last 100 ms at 50 ms bins
MIN_UNITS = 5
RESAMPLES, SEED = 1000, 20261102
CELLS = ("neither", "left only", "right only", "both")


def hemisphere(s: Session, h: str) -> Session:
    """The session with only hemisphere ``h``'s units and their spikes."""
    keep = np.flatnonzero(s.units["hemisphere"].astype(str) == h)
    index = np.full(len(s.units), -1, dtype=np.int64)
    index[keep] = np.arange(keep.size)
    use = index[s.spike_unit_index] >= 0
    return replace(s, units=s.units[keep], spike_unit_index=index[s.spike_unit_index[use]],
                   spike_trial_id=s.spike_trial_id[use],
                   spike_time_s=s.spike_time_s[use])  # fmt: skip


def one(sid: str) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    rows, _ = reading.chen_rows(s)
    listed = lock.listed(chen.DATASET, sid)
    if any(int(i) in listed for i in s.trials["trial_id"][rows]):
        return {"session": sid, "failure": "an undisturbed trial is on the v2 list"}
    insts = {}
    for h in HEMISPHERES:
        sub = hemisphere(s, h)
        if len(sub.units) < MIN_UNITS:
            return {"session": sid, "failure": f"fewer than {MIN_UNITS} units in {h} ALM"}
        inst = reading.instrument(sub, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
        if isinstance(inst, str):
            return {"session": sid, "failure": f"{h} ALM: {inst}"}
        insts[h] = inst
    if not np.array_equal(insts["left"].others, insts["right"].others):
        return {"session": sid, "failure": "the two instruments' drift trials differ"}
    drift = insts["left"].others
    correct_all = s.trials["outcome"][rows] == "correct"
    correct_weight = correct_all.sum() / max(int(correct_all[drift].sum()), 1)
    lick = s.trials["lick_side_actual"][rows][drift].astype(str)
    side = insts["left"].side[drift]
    licked = np.where(lick == "right", 1, np.where(lick == "left", -1, 0))
    out: dict[str, Any] = {"session": sid, "failure": "", "side": side.tolist(),
                           "lick": licked.tolist(),
                           "correct_weight": float(correct_weight)}  # fmt: skip
    for h, inst in insts.items():
        last = np.flatnonzero(inst.window)[-TAIL_BINS:]
        lags = reading.noise(inst)
        out[h] = {
            "tail": inst.ml[np.ix_(drift, last)].mean(axis=1).tolist(),
            "units": len(hemisphere(s, h).units),
            "sigma": lags["sigma"], "R": lags["intercept"] / 2,
            "paths": {"z": inst.ml.tolist(), "side": inst.side.tolist(), "drift": drift.tolist(),
                      "starts": inst.starts.tolist(), "window": inst.window.tolist()},
        }  # fmt: skip
    return out


def hill(rows: list[dict[str, Any]], h: str) -> dict[str, Any]:
    """The unstable point between the plan wells of the shared fit on hemisphere ``h``'s drift
    trials over all sessions, zero when the fit holds no single one between two wells."""
    paths = []
    for g in rows:
        x = g[h]
        if x["sigma"] is None:
            continue
        p = x["paths"]
        paths.append(shared.Paths(
            name=g["session"], z=np.asarray(p["z"]), side=np.asarray(p["side"], dtype=np.int8),
            drift_trials=np.asarray(p["drift"], dtype=np.int64),
            fit_rows=np.zeros(0, dtype=np.int64), score_rows=np.zeros(0, dtype=np.int64),
            off=float("nan"), starts=np.asarray(p["starts"]), window=np.asarray(p["window"]),
            go=chen.SPAN_S, sigma=float(x["sigma"]), R=max(float(x["R"]), 0.0),
        ))  # fmt: skip
    fit = shared.fit(paths, 1.0)
    out: dict[str, Any] = {"sessions": len(paths), "stable": list(fit.stable),
                           "ridges": list(fit.ridges), "failure": fit.failure}  # fmt: skip
    if fit.failure or len(fit.stable) < 2:
        return out | {"hill": 0.0, "from": "zero, the fit holding no two wells"}
    left = min(fit.stable, key=lambda v: abs(v + 1))
    right = min(fit.stable, key=lambda v: abs(v - 1))
    between = [r for r in fit.ridges if left < r < right]
    if len(between) != 1:
        return out | {"hill": 0.0, "from": "zero, the fit holding no single hill between its wells"}
    return out | {
        "hill": float(between[0]),
        "from": "the shared fit's hill",
        "wells": [left, right],
    }


def counts(g: dict[str, Any], hills: dict[str, float]) -> dict[str, float]:
    """The session's weighted counts. A correct drift trial stands for the correct trials the
    instrument trained on too, so it weighs the session's correct trials over its correct drift
    trials, and an incorrect one weighs one, as D-213 weighted them."""
    side, lick = np.asarray(g["side"]), np.asarray(g["lick"])
    wrong = lick == -side
    w = np.where(wrong, 1.0, float(g["correct_weight"]))
    crossed = {h: (np.asarray(g[h]["tail"]) - hills[h]) * side < 0 for h in HEMISPHERES}
    lo, ro = crossed["left"], crossed["right"]
    cell = {"neither": ~lo & ~ro, "left only": lo & ~ro, "right only": ~lo & ro, "both": lo & ro}
    out = {"trials": float(w.sum()), "errors": float(w[wrong].sum()),
           "left crossed": float(w[lo].sum()), "right crossed": float(w[ro].sum()),
           "drift trials": float(side.size)}  # fmt: skip
    for name, m in cell.items():
        out[name] = float(w[m].sum())
        out[f"{name}, lick wrong"] = float(w[m & wrong].sum())
    # on disagreement the lick follows the left hemisphere when it goes where the left one points
    follows_left = (cell["left only"] & wrong) | (cell["right only"] & ~wrong)
    out["disagree, lick follows left"] = float(w[follows_left].sum())
    out["disagree, lick follows the crossed one"] = (
        out["left only, lick wrong"] + out["right only, lick wrong"]
    )
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    sids = [s["session"] for s in record["sessions"] if not s["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, sids))
    if any("v2 list" in g["failure"] for g in got):
        print("stopped: an undisturbed trial is on the v2 list")
        return 1
    ok = [g for g in got if not g["failure"]]
    hills = {h: hill(ok, h) for h in HEMISPHERES}
    per = [counts(g, {h: hills[h]["hill"] for h in HEMISPHERES}) for g in ok]
    pooled = {k: float(sum(c[k] for c in per)) for k in per[0]}
    draws = np.random.default_rng(SEED).integers(0, len(per), size=(RESAMPLES, len(per)))

    def share(num: str, den: str) -> dict[str, Any]:
        n = np.array([c[num] for c in per], dtype=float)
        d = np.array([c[den] for c in per], dtype=float)
        boot = [n[k].sum() / d[k].sum() for k in draws if d[k].sum() > 0]
        return {"share": float(n.sum() / d.sum()) if d.sum() else None,
                "interval": np.percentile(boot, [2.5, 97.5]).tolist() if boot else None,
                "count": float(n.sum()), "of": float(d.sum())}  # fmt: skip

    for c in per:
        c["disagree"] = c["left only"] + c["right only"]
    shares = {
        "errors": share("errors", "trials"),
        "left crossed": share("left crossed", "trials"),
        "right crossed": share("right crossed", "trials"),
        "disagree": share("disagree", "trials"),
        "both": share("both", "trials"),
        "disagree, lick follows left": share("disagree, lick follows left", "disagree"),
        "disagree, lick follows the crossed one": share(
            "disagree, lick follows the crossed one", "disagree"
        ),
        "both, lick wrong": share("both, lick wrong", "both"),
        "neither, lick wrong": share("neither, lick wrong", "neither"),
        "left only, lick wrong": share("left only, lick wrong", "left only"),
        "right only, lick wrong": share("right only, lick wrong", "right only"),
    }
    run = {"commit": commit, "fit_commit": record["commit"], "hills": hills, "pooled": pooled,
           "shares": shares, "sessions": [g["session"] for g in ok],
           "failed": {g["session"]: g["failure"] for g in got if g["failure"]},
           "per_session": [{"session": g["session"], **c}
                           for g, c in zip(ok, per, strict=True)]}  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh, default=float)
    lines = note(run)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _s(x: dict[str, Any]) -> str:
    if x["share"] is None:
        return "none"
    iv = x["interval"]
    return (f"{100 * x['share']:.1f}% ({100 * iv[0]:.1f} to {100 * iv[1]:.1f}), weight "
            f"{x['count']:,.0f} of {x['of']:,.0f}")  # fmt: skip


def note(r: dict[str, Any]) -> list[str]:
    sh, hl = r["shares"], r["hills"]
    hill_rows = [f"| {h} | {hl[h]['sessions']} | {hl[h]['hill']:+.3f} | {hl[h]['from']} |"
                 for h in HEMISPHERES]  # fmt: skip
    return [
        "# Exploratory: do Chen's two hemispheres cover for each other? (D-243)",
        "",
        "Exploratory, not registered. Built by `scripts/bio/chen_hemispheres_d243.py` at "
        f"{r['commit'][:7]} on {len(r['sessions'])} sessions of the v2 fit at "
        f"{r['fit_commit'][:7]}, their undisturbed drift trials alone, positions and licks. Each "
        "hemisphere is read by its own one-line instrument from its own units, and a "
        "hemisphere has crossed on a trial when its mean position over the delay's last 100 ms "
        "sits beyond its hill from the instructed side. Shares are pooled over sessions with "
        "95% intervals over 1,000 resamples of sessions, each correct drift trial weighted to "
        "stand for the correct trials the instrument trained on too, as D-213 weighted them.",
        "",
        "| hemisphere | sessions in the fit | hill | from |",
        "|---|---|---|---|",
        *hill_rows,
        "",
        "| quantity | share |",
        "|---|---|",
        f"| trials the mice got wrong | {_s(sh['errors'])} |",
        f"| left ALM crossed | {_s(sh['left crossed'])} |",
        f"| right ALM crossed | {_s(sh['right crossed'])} |",
        f"| the two disagree, one crossed | {_s(sh['disagree'])} |",
        f"| both crossed | {_s(sh['both'])} |",
        "",
        "## Where the lick goes",
        "",
        "| trials | the lick |",
        "|---|---|",
        "| the two disagree: the lick follows left ALM | "
        f"{_s(sh['disagree, lick follows left'])} |",
        f"| the two disagree: the lick follows the one that crossed | "
        f"{_s(sh['disagree, lick follows the crossed one'])} |",
        f"| only left ALM crossed: the lick goes to the wrong side | "
        f"{_s(sh['left only, lick wrong'])} |",
        f"| only right ALM crossed: the lick goes to the wrong side | "
        f"{_s(sh['right only, lick wrong'])} |",
        "| both crossed: the lick goes to the side they crossed to | "
        f"{_s(sh['both, lick wrong'])} |",
        f"| neither crossed: the lick goes to the wrong side | {_s(sh['neither, lick wrong'])} |",
        "",
        "What the test cannot tell apart: each hemisphere's read has about half the session's "
        "units, so a crossing seen in one hemisphere alone can be its read's error, and the "
        "same pattern, the lick following both together more than either alone, is what one "
        "store read through two noisy windows would give as well as a store spread across "
        "nodes that cover for each other.",
        "",
        "Sessions left out: "
        + (", ".join(f"{k}, {v}" for k, v in r["failed"].items()) or "none") + ".",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
