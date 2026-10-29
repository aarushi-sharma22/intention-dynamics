"""Exploratory, not registered: the error rate against delay length on Inagaki's random-delay
sessions, beside what a static store with Chen's lifetime predicts (D-197), pooled and within
session (D-198).

On the 34 random-delay sessions, those whose trial types carry ``_dd_<n>`` with n / 100 the
programmed delay in seconds (T-I17), the undisturbed trials that ended correct or incorrect are
grouped by their programmed delay. At each delay the error rate is pooled over sessions, the
incorrect over the correct and incorrect, with a 95% percentile interval over 1,000 resamples of
sessions. Beside it, a static store with Chen's fitted lifetime predicts that the share switched
by the end of a delay d is 1 - 2^(-d / lifetime), the memoryless escape #183 used, at the lifetime
of 27.654 s and at its interval's ends, 19.491 and 36.012 s (`reports/bio/chen_fit/
exploratory_lifetime.md`, 57 sessions with the flagged session out). The observed slope of the error
rate against delay and the predicted one are least-squares lines over the delays, each delay
weighted by its trials, the observed one with its interval over the same resamples. Only
undisturbed trials are read, whose outcomes no lock holds, and nothing registered is touched.

Writes reports/bio/exploratory_delay_errors.md and runs/exploratory_delay_errors.json.gz.

    uv run python scripts/bio/inagaki_delay_errors_exploratory.py
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio"
DATASET = "inagaki2019"
DELAY = re.compile(r"_dd_(\d+)")
LIFETIME_S, LIFETIME_LOW_S, LIFETIME_HIGH_S = 27.654, 19.491, 36.012
RESAMPLES, SEED = 1000, 20261029


def counts() -> dict[str, dict[float, list[int]]]:
    """Per random-delay session, per programmed delay, its undisturbed trials' [errors, trials]."""
    out: dict[str, dict[float, list[int]]] = {}
    for path in sorted((PROCESSED_ROOT / DATASET).glob("*.npz")):
        s = read_session(path)
        t = s.trials
        labels = t["perturbation_label_raw"].astype(str)
        if not any(DELAY.search(x) for x in labels):
            continue
        mine: dict[float, list[int]] = {}
        undisturbed = ~t["perturbed"].astype(bool)
        for label, outcome in zip(labels[undisturbed], t["outcome"][undisturbed], strict=True):
            found = DELAY.search(label)
            if found is None or outcome not in ("correct", "incorrect"):
                continue
            cell = mine.setdefault(int(found.group(1)) / 100, [0, 0])
            cell[0] += int(outcome == "incorrect")
            cell[1] += 1
        out[s.sidecar.session_id] = mine
    return out


def slope(delays: np.ndarray, rates: np.ndarray, weights: np.ndarray) -> float:
    """The least-squares slope of ``rates`` against ``delays``, weighted by ``weights``."""
    return float(np.polyfit(delays, rates, 1, w=np.sqrt(weights))[0])


def predicted(delay: np.ndarray, lifetime: float) -> np.ndarray:
    out: np.ndarray = 1.0 - 2.0 ** (-delay / lifetime)
    return out


def within_session(
    errors: np.ndarray, trials: np.ndarray, delays: np.ndarray, draws: np.ndarray
) -> dict[str, Any]:
    """D-198: each session's own slope of its error rate against its delays, weighted by its
    trials at each, pooled as the mean over sessions weighted by their trials, with its interval
    over the same resamples of sessions, and the static store's prediction taken the same way at
    each session's own delays."""
    lives = {"lifetime": LIFETIME_S, "short": LIFETIME_LOW_S, "long": LIFETIME_HIGH_S}
    slopes: list[float] = []
    predicted_slopes: dict[str, list[float]] = {k: [] for k in lives}
    weights: list[float] = []
    kept: list[int] = []
    for i in range(errors.shape[0]):
        mine = trials[i] > 0
        if int(mine.sum()) < 2:
            continue
        kept.append(i)
        d, n = delays[mine], trials[i][mine]
        slopes.append(slope(d, errors[i][mine] / n, n))
        for k, life in lives.items():
            predicted_slopes[k].append(slope(d, predicted(d, life), n))
        weights.append(float(n.sum()))
    s, w = np.array(slopes), np.array(weights)
    index = {orig: j for j, orig in enumerate(kept)}
    boot = []
    for row in draws:
        pick = np.array([index[i] for i in row if i in index])
        boot.append(float(np.sum(s[pick] * w[pick]) / np.sum(w[pick])))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {
        "sessions": len(kept),
        "slope": float(np.sum(s * w) / w.sum()),
        "interval": [float(lo), float(hi)],
        "predicted": {
            k: float(np.sum(np.array(v) * w) / w.sum()) for k, v in predicted_slopes.items()
        },
        "per_session": [float(x) for x in s],
    }


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    per = counts()
    names = sorted(per)
    delays = np.array(sorted({d for m in per.values() for d in m}))
    errors = np.array([[per[n].get(d, [0, 0])[0] for d in delays] for n in names], dtype=float)
    trials = np.array([[per[n].get(d, [0, 0])[1] for d in delays] for n in names], dtype=float)
    rate = errors.sum(axis=0) / trials.sum(axis=0)
    weight = trials.sum(axis=0)
    draws = np.random.default_rng(SEED).integers(0, len(names), size=(RESAMPLES, len(names)))
    boot = errors[draws].sum(axis=1) / np.maximum(trials[draws].sum(axis=1), 1)
    boot_slopes = np.array(
        [slope(delays, b, trials[d].sum(axis=0) + 1e-9) for b, d in zip(boot, draws, strict=True)]
    )
    rows: list[dict[str, Any]] = []
    for k, d in enumerate(delays):
        lo, hi = np.percentile(boot[:, k], [2.5, 97.5])
        rows.append(
            {
                "delay_s": float(d),
                "trials": int(weight[k]),
                "sessions": int(np.sum(trials[:, k] > 0)),
                "error": float(rate[k]),
                "interval": [float(lo), float(hi)],
                "predicted": float(predicted(np.array([d]), LIFETIME_S)[0]),
                "predicted_range": [
                    float(predicted(np.array([d]), LIFETIME_HIGH_S)[0]),
                    float(predicted(np.array([d]), LIFETIME_LOW_S)[0]),
                ],
            }
        )
    observed = slope(delays, rate, weight)
    lo, hi = np.percentile(boot_slopes, [2.5, 97.5])
    expect = {
        name: slope(delays, predicted(delays, life), weight)
        for name, life in (
            ("lifetime", LIFETIME_S),
            ("short", LIFETIME_LOW_S),
            ("long", LIFETIME_HIGH_S),
        )
    }
    within = within_session(errors, trials, delays, draws)
    record = {
        "commit": commit,
        "sessions": len(names),
        "rows": rows,
        "within": within,
        "observed_slope": observed,
        "observed_interval": [float(lo), float(hi)],
        "predicted_slope": expect,
        "lifetime_s": [LIFETIME_S, LIFETIME_LOW_S, LIFETIME_HIGH_S],
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "exploratory_delay_errors.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    lines = [
        "# Exploratory: the error rate against delay on Inagaki's random-delay sessions",
        "",
        "Exploratory, not registered, at Aarushi's request of 29 October (D-197). Built by "
        f"`scripts/bio/inagaki_delay_errors_exploratory.py` at {commit[:7]}. On the "
        f"{len(names)} random-delay sessions of Inagaki 2019, the undisturbed trials that ended "
        "correct or incorrect, grouped by their programmed delay from the `_dd_` of their trial "
        "type (T-I17). The error rate at each delay is pooled over sessions with a 95% interval "
        "over 1,000 resamples of sessions. Beside it, a static store with Chen's fitted lifetime, "
        f"{LIFETIME_S:.1f} s, interval {LIFETIME_LOW_S:.1f} to {LIFETIME_HIGH_S:.1f} s "
        "(`reports/bio/chen_fit/exploratory_lifetime.md`), predicts the share switched by the "
        "delay's end as 1 - 2^(-delay / lifetime). That prediction holds no error made for any "
        "other reason, so the slopes are what compare.",
        "",
        "| delay (s) | sessions | trials | error rate | 95% interval | predicted at 27.7 s | "
        "predicted over 19.5 to 36.0 s |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {r['delay_s']:.1f} | {r['sessions']} | {r['trials']} | {100 * r['error']:.1f}% | "
            f"{100 * r['interval'][0]:.1f}% to {100 * r['interval'][1]:.1f}% | "
            f"{100 * r['predicted']:.1f}% | {100 * r['predicted_range'][0]:.1f}% to "
            f"{100 * r['predicted_range'][1]:.1f}% |"
            for r in rows
        ],
        "",
        f"The observed error rate rises {100 * observed:.2f} points per second of delay, 95% "
        f"interval {100 * lo:.2f} to {100 * hi:.2f}, a least-squares line over the delays each "
        "weighted by its trials. The static store predicts "
        f"{100 * expect['lifetime']:.2f} points per second at {LIFETIME_S:.1f} s, "
        f"{100 * expect['long']:.2f} to {100 * expect['short']:.2f} over the lifetime's interval, "
        "on the same weights.",
        "",
        "## Within session (D-198)",
        "",
        "The pooled slope mixes groups of sessions that ran different delays at different "
        "baselines. Within each session, its own error rate against its own delays, weighted by "
        f"its trials, gives a slope, and over the {within['sessions']} sessions the mean slope "
        f"weighted by their trials is {100 * within['slope']:.2f} points per second, 95% interval "
        f"{100 * within['interval'][0]:.2f} to {100 * within['interval'][1]:.2f} over the same "
        "resamples of sessions. The static store's prediction taken the same way, at each "
        f"session's own delays, is {100 * within['predicted']['lifetime']:.2f} points per second "
        f"at {LIFETIME_S:.1f} s, {100 * within['predicted']['long']:.2f} to "
        f"{100 * within['predicted']['short']:.2f} over the lifetime's interval.",
        "",
    ]
    (OUT / "exploratory_delay_errors.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
