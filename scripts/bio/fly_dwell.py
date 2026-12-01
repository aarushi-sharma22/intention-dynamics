"""B1 (`docs/bio/2026-12-01_b1_b2_spec.md`, D-286): the fly's goal lifetime as a dwell time, the
time between moves of at least 41° that hold for 5 s, from D-282's scan of D-266's 15 unlit FC2
flies.

The scan runs again by its own rule (`scripts/bio/fly_v1_1_goal_changes.py`), with each candidate's
state recorded, and must give D-282's changes exactly in every recording, or the script stops. A
dwell starts at a counted change and ends at the next one in the same recording. It is censored at
the first of three interruptions before that: a candidate whose span meets an excluded window, more
than 5 s without a counted candidate, or the recording's end. A recording's stretch before its first
change is not used. The scan resumes 2 s after a change, so no dwell is shorter than 2 s.

Per fly, the Kaplan-Meier curve and its median. The hazard three ways: a Weibull left-truncated at
2 s fitted per fly by maximum likelihood with censoring, the primary, its shape's median over flies
with its interval over 1,000 resampled flies; the shifted fit on the time beyond 2 s beside it; and
the hazard in bins of the Kaplan-Meier curve, 2 to 5, 5 to 10, 10 to 20, 20 to 40 s and beyond, per
fly and pooled. The pooled shape is shown and not interpreted, since pooling flies of different
rates falls by mixture alone.

    uv run python scripts/bio/fly_dwell.py DATA_ROOT

DATA_ROOT is the folder holding `EPG_FC2_imaging`. Writes `reports/bio/fly_dwell/dwell.json` and
the figure `reports/bio/fly_dwell/fly_dwell.png`.
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_v1_1_goal_changes as scan_rule
import scout_mussellspires2024_step4 as s4

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "fly_dwell"
SEED, RESAMPLES = 20261201, 1000
GAP_S = 5.0  # more than this without a counted candidate censors a dwell
START_S = 2.0  # no dwell is shorter than the scan's resume after a change
BINS = (2.0, 5.0, 10.0, 20.0, 40.0, np.inf)


def scan_detailed(r: dict[str, Any]) -> dict[str, Any]:
    """The rule of `scan_rule.scan`, step for step, with each candidate's state kept: the onsets
    of the counted candidates, of the changes, and of the candidates an excluded window stopped."""
    t, ph, ok = r["t"], r["phase"], r["readable"]
    jumps, shams = scan_rule.excluded_spans(r)
    spans = jumps + shams
    starts = np.array([lo for lo, _ in spans]) if spans else np.array([])
    ends = np.array([hi for _, hi in spans]) if spans else np.array([])

    def readable_in(t0: float, lo: float, hi: float, closed_lo: bool) -> np.ndarray:
        a = np.searchsorted(t, t0 + lo, side="left" if closed_lo else "right")
        b = np.searchsorted(t, t0 + hi, side="right")
        idx = np.arange(a, b)
        out: np.ndarray = idx[ok[idx]]
        return out

    counted, changes, excluded = [], [], []
    last_t = None
    i = 0
    while i < t.size:
        tc = float(t[i])
        if tc + scan_rule.B_S[0] < t[0] or tc + scan_rule.HOLD_S[1] > t[-1]:
            i += 1
            continue
        last_t = tc
        if spans and np.any((starts <= tc + scan_rule.HOLD_S[1]) & (ends >= tc + scan_rule.B_S[0])):
            excluded.append(tc)
            i += 1
            continue
        b = readable_in(tc, scan_rule.B_S[0], scan_rule.B_S[1] - 1e-9, True)
        a = readable_in(tc, scan_rule.A_S[0], scan_rule.A_S[1], True)
        h = readable_in(tc, scan_rule.HOLD_S[0], scan_rule.HOLD_S[1], False)
        if b.size < scan_rule.MIN_BA or a.size < scan_rule.MIN_BA or h.size < scan_rule.MIN_HOLD:
            i += 1
            continue
        counted.append(tc)
        ma, mb, mh = s4.cmean(ph[a]), s4.cmean(ph[b]), s4.cmean(ph[h])
        m = float(s4.wrap(ma - mb))
        if abs(m) > scan_rule.T_DEG and abs(float(s4.wrap(mh - ma))) < scan_rule.T_DEG:
            changes.append({"t": tc, "size": m})
            i = int(np.searchsorted(t, tc + scan_rule.NEXT_AFTER_CHANGE_S, side="left"))
            continue
        i += 1
    return {
        "counted": np.array(counted),
        "changes": changes,
        "excluded": np.array(excluded),
        "last": last_t,
    }


def dwells(d: dict[str, Any]) -> list[dict[str, Any]]:
    """Each dwell from a counted change: its length, whether it ended in a change, and why not."""
    out = []
    ts = [c["t"] for c in d["changes"]]
    counted, excluded = d["counted"], d["excluded"]
    for k, t0 in enumerate(ts):
        nxt = ts[k + 1] if k + 1 < len(ts) else None
        horizon = nxt if nxt is not None else np.inf
        cut, why = horizon, None
        ex = excluded[(excluded > t0) & (excluded < horizon)]
        if ex.size:
            cut, why = float(ex[0]), "excluded window"
        cc = np.concatenate([[t0], counted[(counted > t0) & (counted < min(cut, horizon))]])
        gaps = (
            np.diff(np.concatenate([cc, [min(cut, horizon)]]))
            if np.isfinite(min(cut, horizon))
            else np.diff(cc)
        )
        long = np.flatnonzero(gaps > GAP_S)
        if long.size and float(cc[long[0]]) < cut:
            cut, why = float(cc[long[0]]), "more than 5 s without a counted candidate"
        if nxt is None and why is None:
            cut, why = float(d["last"]), "the recording's end"
        if why is None:
            out.append({"t": t0, "length": nxt - t0, "event": True, "censored_by": None})
        else:
            out.append(
                {"t": t0, "length": max(cut - t0, START_S), "event": False, "censored_by": why}
            )
    return out


def km(lengths: np.ndarray, events: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The Kaplan-Meier curve at each event time."""
    order = np.argsort(lengths)
    x, e = lengths[order], events[order]
    times = np.unique(x[e])
    surv, s = [], 1.0
    for u in times:
        at_risk = np.sum(x >= u)
        d = np.sum((x == u) & e)
        s *= 1.0 - d / at_risk
        surv.append(s)
    return times, np.array(surv)


def km_median(lengths: np.ndarray, events: np.ndarray) -> tuple[float, bool]:
    """The first time the curve falls to one half, or the longest dwell with False if it never
    does."""
    times, surv = km(lengths, events)
    below = np.flatnonzero(surv <= 0.5)
    if below.size:
        return float(times[below[0]]), True
    return float(lengths.max()), False


def weibull_fit(lengths: np.ndarray, events: np.ndarray, shifted: bool) -> dict[str, float]:
    """The Weibull's shape and scale by maximum likelihood with censoring: left-truncated at 2 s,
    or on the time beyond 2 s."""
    x = lengths - START_S if shifted else lengths
    x = np.maximum(x, 1e-6)

    def nll(theta: np.ndarray) -> float:
        k, lam = np.exp(theta)
        z = (x / lam) ** k
        logf = np.log(k / lam) + (k - 1) * np.log(x / lam) - z
        ll = np.sum(np.where(events, logf, -z))
        if not shifted:
            ll += np.sum(
                (START_S / lam) ** k
            )  # the truncation, each dwell conditioned on passing 2 s
        return float(-ll)

    res = minimize(
        nll,
        np.log([1.0, float(np.median(x))]),
        method="Nelder-Mead",
        options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 20000},
    )
    k, lam = np.exp(res.x)
    return {"k": float(k), "scale_s": float(lam), "converged": bool(res.success)}


def binned_hazard(lengths: np.ndarray, events: np.ndarray) -> list[dict[str, Any]]:
    """The hazard in each bin from the Kaplan-Meier curve, -log(S(b) / S(a)) / (b - a), and in the
    open last bin the events over the time at risk."""
    times, surv = km(lengths, events)

    def s_at(u: float) -> float:
        k = np.searchsorted(times, u, side="right") - 1
        return 1.0 if k < 0 else float(surv[k])

    out = []
    for a, b in itertools.pairwise(BINS):
        at_risk = int(np.sum(lengths >= a))
        n_ev = int(np.sum(events & (lengths >= a) & (lengths < b)))
        if np.isfinite(b):
            sa, sb = s_at(a), s_at(b)
            h = float(-np.log(sb / sa) / (b - a)) if sa > 0 and sb > 0 else None
        else:
            exposure = float(np.sum(np.clip(lengths - a, 0, None)))
            h = n_ev / exposure if exposure > 0 else None
        out.append(
            {
                "bin_s": [a, None if not np.isfinite(b) else b],
                "hazard_per_s": h,
                "events": n_ev,
                "at_risk": at_risk,
            }
        )
    return out


def boot_median(values: list[float], rng: np.random.Generator) -> dict[str, Any]:
    arr = np.array(values)
    meds = [np.median(arr[rng.integers(0, arr.size, arr.size)]) for _ in range(RESAMPLES)]
    return {"median": float(np.median(arr)), "interval": np.percentile(meds, [2.5, 97.5]).tolist()}


def main(argv: list[str]) -> int:
    t0 = time.time()
    root = Path(argv[1])
    inventory = json.loads((s4.OUT / "inventory.json").read_text())["recordings"]
    bouts = {
        r["recording"]: r["bouts"]
        for r in json.loads((s4.OUT / "bouts.json").read_text())["recordings"]
    }
    d282 = json.loads((scan_rule.OUT / "goal_changes.json").read_text())["goal_changes"]["per_fly"]
    flies: dict[str, list[dict[str, Any]]] = defaultdict(list)
    total = 0
    for row in inventory:
        if s4.SET.get(row["genotype"]) != "FC2":
            continue
        r = s4.recording(row, root, bouts[row["recording"]])
        r["dt"] = float(np.median(np.diff(r["t"])))
        d = scan_detailed(r)
        old = next(x for x in d282[r["fly"]]["recordings"] if x["recording"] == r["recording"])
        if [c["t"] for c in d["changes"]] != [c["t"] for c in old["changes"]]:
            print(f"recording {r['recording']}: the changes differ from D-282's, stopping")
            return 1
        total += len(d["changes"])
        flies[r["fly"]] += [x | {"recording": r["recording"]} for x in dwells(d)]
    if total != 1098:
        print(f"{total} changes, not D-282's 1,098, stopping")
        return 1
    flies = dict(sorted(flies.items(), key=lambda x: int(x[0])))
    rng = np.random.default_rng(SEED)
    per_fly: dict[str, Any] = {}
    for f, ds in flies.items():
        lens = np.array([x["length"] for x in ds])
        evs = np.array([x["event"] for x in ds])
        med, reached = km_median(lens, evs)
        per_fly[f] = {
            "dwells": len(ds),
            "events": int(evs.sum()),
            "censored": {
                w: sum(1 for x in ds if x["censored_by"] == w)
                for w in (
                    "excluded window",
                    "more than 5 s without a counted candidate",
                    "the recording's end",
                )
            },
            "km_median_s": med,
            "km_median_reached": reached,
            "weibull_truncated": weibull_fit(lens, evs, shifted=False),
            "weibull_shifted": weibull_fit(lens, evs, shifted=True),
            "binned_hazard": binned_hazard(lens, evs),
        }
    all_len = np.array([x["length"] for ds in flies.values() for x in ds])
    all_ev = np.array([x["event"] for ds in flies.values() for x in ds])
    record = {
        "spec": "docs/bio/2026-12-01_b1_b2_spec.md",
        "decision": "D-286",
        "flies": len(flies),
        "changes": total,
        "dwells": int(all_len.size),
        "events": int(all_ev.sum()),
        "censored": {
            w: int(sum(v["censored"][w] for v in per_fly.values()))
            for w in next(iter(per_fly.values()))["censored"]
        },
        "km_median_s": boot_median([v["km_median_s"] for v in per_fly.values()], rng),
        "flies_whose_curve_never_halves": [
            f for f, v in per_fly.items() if not v["km_median_reached"]
        ],
        "weibull_truncated_k": boot_median(
            [v["weibull_truncated"]["k"] for v in per_fly.values()], rng
        ),
        "weibull_shifted_k": boot_median(
            [v["weibull_shifted"]["k"] for v in per_fly.values()], rng
        ),
        "pooled_binned_hazard": binned_hazard(all_len, all_ev),
        "pooled_km_median_s": km_median(all_len, all_ev)[0],
        "per_fly": per_fly,
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dwell.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    figure(flies, record)
    print(json.dumps({k: v for k, v in record.items() if k != "per_fly"}, indent=1))
    return 0


def figure(flies: dict[str, list[dict[str, Any]]], record: dict[str, Any]) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
    for ds in flies.values():
        lens = np.array([x["length"] for x in ds])
        evs = np.array([x["event"] for x in ds])
        tt, ss = km(lens, evs)
        a.step(
            np.concatenate([[2.0], tt]),
            np.concatenate([[1.0], ss]),
            where="post",
            color="0.75",
            lw=0.8,
        )
    all_len = np.array([x["length"] for ds in flies.values() for x in ds])
    all_ev = np.array([x["event"] for ds in flies.values() for x in ds])
    tt, ss = km(all_len, all_ev)
    a.step(
        np.concatenate([[2.0], tt]),
        np.concatenate([[1.0], ss]),
        where="post",
        color="#c8562a",
        lw=2,
        label="pooled, shown and not interpreted",
    )
    a.axhline(0.5, color="0.4", lw=0.6, ls=":")
    a.set_xscale("log")
    a.set_xlabel("dwell, s, from a counted change")
    a.set_ylabel("share of dwells not yet ended")
    a.set_title("a. Kaplan-Meier curves, per fly (grey) and pooled", loc="left", fontsize=10)
    a.legend(frameon=False, fontsize=8)
    pos = np.arange(5)
    names = ["2 to 5", "5 to 10", "10 to 20", "20 to 40", "over 40"]
    for v in record["per_fly"].values():
        hz = [x["hazard_per_s"] for x in v["binned_hazard"]]
        b.plot(
            pos,
            [np.nan if h is None else h for h in hz],
            color="0.75",
            lw=0.8,
            marker="o",
            ms=2,
        )
    hz = [x["hazard_per_s"] for x in record["pooled_binned_hazard"]]
    b.plot(
        pos,
        [np.nan if h is None else h for h in hz],
        color="#c8562a",
        lw=2,
        marker="o",
        label="pooled, shown and not interpreted",
    )
    b.set_xticks(pos, names)
    b.set_xlabel("dwell bin, s")
    b.set_ylabel("hazard, per s")
    k, ks = record["weibull_truncated_k"], record["weibull_shifted_k"]
    b.set_title(
        "b. binned hazard per fly (grey)\n"
        f"Weibull shape k, truncated at 2 s: {k['median']:.2f} "
        f"({k['interval'][0]:.2f} to {k['interval'][1]:.2f})\n"
        f"Weibull shape k, shifted to 2 s: {ks['median']:.2f} "
        f"({ks['interval'][0]:.2f} to {ks['interval'][1]:.2f})",
        loc="left",
        fontsize=9,
    )
    b.legend(frameon=False, fontsize=8)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "fly_dwell.png", dpi=150)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
