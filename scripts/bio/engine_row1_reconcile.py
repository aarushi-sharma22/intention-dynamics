"""D-221: row 1 of the prediction table reconciled, the predicted error slope against delay on
Inagaki's thirteen random delays computed three ways, each set beside the within-session observed
slope (`reports/bio/exploratory_delay_errors.md`, D-198).

- From the mean lifetime: the share switched by delay d is 1 - 2^(-d / 27.654 s), the mean over
  Chen's 57 unflagged sessions of each session's median escape time (#177), the interval over the
  lifetime's interval, 19.491 to 36.012 s, as D-198 took it.
- From the per-session lifetimes pooled as the engine pools them: the share switched is the mean
  over Chen's 58 sessions of 1 - 2^(-d / lifetime_s), each session's own median escape time at its
  own sigma (`reports/bio/chen_fit/runs/exploratory_lifetime.json.gz`), every session weighted
  alike as the engine spreads its runs over them.
- From the engine: ``intention.bio.engine.run_trial`` on Inagaki's random-delay trial, its noise
  each Chen session's sigma in turn as the thirteen-delay preset runs it, 500 runs from each
  stable point per session to 5.0 s, the wrong side read at the ridge at each of the thirteen
  delays. A run read at an earlier delay is the same as a trial whose go cue comes then, since the
  store is static and nothing perturbs it. The share is the mean over sessions.

Each prediction's slope is taken as the observed one is: each random-delay session's
least-squares line over its own delays weighted by its trials there, the mean over sessions
weighted by their trials (D-198). The second and third intervals are over 1,000 resamples of
Chen's sessions. The pooled slope, one line over the delays weighted by their trials, stands
beside each, and for the engine the preset's own equal-weight slope.

Writes reports/bio/engine/row1_reconcile.md and its run file.

    uv run python scripts/bio/engine_row1_reconcile.py
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inagaki_delay_errors_exploratory as ide

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import Parameters, TrialSpec, run_trial
from intention.bio.engine.trial import sigmas

OUT = REPO_ROOT / "reports" / "bio" / "engine"
DELAYS_RUN = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_delay_errors.json.gz"
LIFETIME = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_lifetime.json.gz"
RUNS_PER_SIDE, RESAMPLES, SEED = 500, 1000, 20261030
STEP_S = 0.01  # the engine's kept paths' resolution


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def within(curve: dict[float, float], cells: dict[str, dict[float, list[int]]]) -> float:
    """The predicted share ``curve`` by delay, its slope taken at each session's own delays
    weighted by its trials, the mean over sessions weighted by their trials (D-198)."""
    slopes, weights = [], []
    for mine in cells.values():
        d = np.array(sorted(mine))
        n = np.array([mine[x][1] for x in d], dtype=float)
        if (n > 0).sum() < 2:
            continue
        slopes.append(ide.slope(d, np.array([curve[x] for x in d]), n))
        weights.append(n.sum())
    w = np.array(weights)
    return float(np.dot(slopes, w) / w.sum())


def pooled(curve: dict[float, float], cells: dict[str, dict[float, list[int]]]) -> float:
    """One line over the delays, each weighted by its trials over every session."""
    d = np.array(sorted({x for m in cells.values() for x in m}))
    n = np.array([sum(m.get(x, [0, 0])[1] for m in cells.values()) for x in d], dtype=float)
    return ide.slope(d, np.array([curve[x] for x in d]), n)


def engine_shares(delays: list[float], params: Parameters) -> np.ndarray:
    """Each Chen session's wrong-side share at each delay, (sessions, delays)."""
    pool = sigmas("chen2021", params.get("noise.chen2021")["record"])
    cols = [round(d / STEP_S) for d in delays]
    out = np.empty((len(pool), len(delays)))
    for i, sigma in enumerate(pool):
        wrong = np.zeros(len(delays))
        for side in ("left", "right"):
            spec = TrialSpec("inagaki2019", side, delay_s=5.0, noise=float(sigma))
            o = run_trial(spec, RUNS_PER_SIDE, seed=SEED + i, params=params, keep_paths=True)
            assert o.paths is not None
            ridge = params.get("store.ridge")
            right = o.paths[:, cols] >= ridge
            wrong += (right if side == "left" else ~right).mean(axis=0)
        out[i] = wrong / 2
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    record = _gz(DELAYS_RUN)
    cells = ide.counts()
    delays = sorted({x for m in cells.values() for x in m})
    observed = record["within"]
    p = Parameters.load()
    rng = np.random.default_rng(SEED)

    # (a) the mean lifetime, its interval over the lifetime's interval
    life, low, high = record["lifetime_s"]
    a = {k: {d: float(ide.predicted(np.array(d), v)) for d in delays}
         for k, v in (("mid", life), ("short", low), ("long", high))}  # fmt: skip
    mean_lifetime = {
        "within": within(a["mid"], cells),
        "interval": sorted([within(a["long"], cells), within(a["short"], cells)]),
        "pooled": pooled(a["mid"], cells),
    }

    # (b) each session's lifetime, the sessions' shares averaged as the engine pools them
    lives = np.array([s["lifetime_s"] for s in _gz(LIFETIME)["sessions"]])
    shares_b = 1.0 - 2.0 ** (-np.array(delays)[None, :] / lives[:, None])
    draws = rng.integers(0, lives.size, size=(RESAMPLES, lives.size))

    def summary(shares: np.ndarray) -> dict[str, Any]:
        curve = dict(zip(delays, shares.mean(axis=0), strict=True))
        boot = [within(dict(zip(delays, shares[d].mean(axis=0), strict=True)), cells)
                for d in draws]  # fmt: skip
        lo, hi = np.percentile(boot, [2.5, 97.5])
        return {"within": within(curve, cells), "interval": [float(lo), float(hi)],
                "pooled": pooled(curve, cells),
                "shares": [float(curve[d]) for d in delays]}  # fmt: skip

    harmonic = float(lives.size / (1 / lives).sum())
    per_session = summary(shares_b) | {"sessions": int(lives.size), "harmonic_mean_s": harmonic}

    # (c) the engine, each Chen session's sigma in turn
    shares_c = engine_shares(delays, p)
    engine = summary(shares_c)
    engine["preset_slope"] = 100 * float(np.polyfit(delays, shares_c.mean(axis=0), 1)[0])

    result = {
        "commit": commit, "delays": delays, "observed": {
            "within": observed["slope"], "interval": observed["interval"],
            "pooled": record["observed_slope"], "pooled_interval": record["observed_interval"]},
        "mean_lifetime": mean_lifetime, "per_session_lifetimes": per_session, "engine": engine,
    }  # fmt: skip
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "row1_reconcile.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(result) + "\n")
    write_note(result)
    return 0


def _pts(x: float) -> str:
    return f"{100 * x:.2f}"


def write_note(r: dict[str, Any]) -> None:
    o = r["observed"]
    rows = [
        ("from the mean lifetime, 27.7 s", r["mean_lifetime"]),
        ("from each session's lifetime, pooled as the engine pools them",
         r["per_session_lifetimes"]),
        ("from the engine, the thirteen-delay preset's computation", r["engine"]),
    ]  # fmt: skip

    def inside(x: float) -> str:
        return "yes" if o["interval"][0] <= x <= o["interval"][1] else "no"

    lines = [
        "# Row 1 reconciled: the error slope against delay computed three ways (D-221)",
        "",
        f"Built by `scripts/bio/engine_row1_reconcile.py` at {r['commit'][:7]}. Inagaki 2019's 34 "
        "random-delay sessions, thirteen delays from 0.3 to 5.0 s. Every slope is in points per "
        "second, taken within session as the observed one is (D-198): each session's own line "
        "over its delays weighted by its trials, the mean over sessions weighted by their trials. "
        "The observed within-session slope is "
        f"{_pts(o['within'])} ({_pts(o['interval'][0])} to {_pts(o['interval'][1])}), and the "
        f"pooled one {_pts(o['pooled'])} ({_pts(o['pooled_interval'][0])} to "
        f"{_pts(o['pooled_interval'][1])}).",
        "",
        "| computation | within session | 95% interval | inside the observed interval | "
        "pooled over sessions |",
        "|---|---|---|---|---|",
        *[
            f"| {name} | {_pts(x['within'])} | {_pts(x['interval'][0])} to "
            f"{_pts(x['interval'][1])} | {inside(x['within'])} | {_pts(x['pooled'])} |"
            for name, x in rows
        ],
        "",
        "The first interval is over the mean lifetime's own interval, 19.5 to 36.0 s, as D-198 "
        "took it, and the second and third over 1,000 resamples of Chen's sessions. The engine's "
        "slope as its preset reads it, one equal-weight line over the thirteen delays, is "
        f"{r['engine']['preset_slope']:.2f}. The harmonic mean of the "
        f"{r['per_session_lifetimes']['sessions']} sessions' lifetimes is "
        f"{r['per_session_lifetimes']['harmonic_mean_s']:.1f} s.",
        "",
        "| delay (s) | " + " | ".join(f"{d:g}" for d in r["delays"]) + " |",
        "|---|" + "---|" * len(r["delays"]),
        "| each session's lifetime, wrong side | "
        + " | ".join(f"{100 * x:.1f}%" for x in r["per_session_lifetimes"]["shares"])
        + " |",
        "| the engine, wrong side | "
        + " | ".join(f"{100 * x:.1f}%" for x in r["engine"]["shares"])
        + " |",
        "",
    ]
    (OUT / "row1_reconcile.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
