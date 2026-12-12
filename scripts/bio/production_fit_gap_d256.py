"""D-256, production refitted by the gap's shape, a change made after the first fit's result.
Exploratory, on undisturbed trials only, positions only, no outcome read.

The first fit (``production_fit_d256``, `reports/bio/engine/production_fit_d256.md`) fitted each
side's mean decoded path as a share of its own go-cue value. That share is free of scale only when
the path starts at zero, and it does not: at the cue's onset both sides sit at a common offset in
the coordinate, -0.436 and -0.398 on Chen, so each side's share starts far from zero and depends on
a level the engine cannot match, and the pull came out at the grid's edge in most resamples. That
is an error in the design of the target, recorded on Aarushi's ruling as a change made after a
result for that reason, and not a reading of the outcome. The first fit stays in the record.

This refit's target is the gap between the sides, right less left, as a share of its go-cue value,
which the common offset cancels from and which D-213's half and 90% times summarize. Everything else
is the first fit's: the same sessions and measurement, the start at the cue's onset from the
measured distribution with the read error removed, the pull k0 exp(-t / tau) (well - z) with two
parameters per dataset shared by the sides, the same grid and random numbers, the behavioural
sigma, and 1,000 resamples of sessions. Each side's misfit is reported as the root mean square
difference of its movement from the cue's onset as a share of the go-cue gap, engine against data.

Stated with it, on Aarushi's ruling: the measured offset at the cue's onset, near -0.4 on Chen and
-0.9 on Finkelstein for both sides, left of Chen's hill and broad, is the coordinate's doing, an
axis built on the delay's last 600 ms read before the plan exists. The engine's balls start from
that measured distribution as ruled, and what the production fit reproduces is the gap and not the
level.

Writes reports/bio/engine/production_fit_gap_d256.md and its run file.

    caffeinate -i uv run python scripts/bio/production_fit_gap_d256.py DATASET [DATASET ...]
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
import production_fit_d256 as pf

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "production_fit_gap_d256.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "production_fit_gap_d256.json.gz"


#: The datasets D-256 named. A run names its own from these and fails on any other
#: (D-389 item 1).
NAMED = tuple(pf.DATASETS)
RULING = "D-256"


def measured_target(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    """The gap's shape over the sessions ``rows``, and each side's movement from the cue's onset
    as a share of the go-cue gap."""
    m = pf.pooled(rows)
    gap = m["right"] - m["left"]
    return {"gap": gap / gap[-1], "left": (m["left"] - m["left"][0]) / gap[-1],
            "right": (m["right"] - m["right"][0]) / gap[-1], "raw gap": gap}  # fmt: skip


def to_fine(x: np.ndarray) -> np.ndarray:
    """(K0, TAU, bins) carried bilinearly in log k0 and log tau to the fine grid."""
    lk, lt = np.log(pf.K0), np.log(pf.TAU)
    fk, ft = np.linspace(lk[0], lk[-1], pf.FINE), np.linspace(lt[0], lt[-1], pf.FINE)
    along_t = np.stack([np.stack([np.interp(ft, lt, x[i, :, b]) for b in range(x.shape[2])], axis=1)
                        for i in range(pf.K0.size)])  # fmt: skip
    return np.stack([np.stack([np.interp(fk, lk, along_t[:, j, b]) for b in range(x.shape[2])],
                              axis=1) for j in range(pf.FINE)], axis=1)  # fmt: skip


def engine_targets(paths: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    gap = paths["right"] - paths["left"]
    go = gap[:, :, -1:]
    lk, lt = np.log(pf.K0), np.log(pf.TAU)
    return {
        "k0": np.exp(np.linspace(lk[0], lk[-1], pf.FINE)),
        "tau": np.exp(np.linspace(lt[0], lt[-1], pf.FINE)),
        "gap": to_fine(gap / go),
        "left": to_fine((paths["left"] - paths["left"][:, :, :1]) / go),
        "right": to_fine((paths["right"] - paths["right"][:, :, :1]) / go),
    }


def fit(
    target: dict[str, np.ndarray], grid: dict[str, np.ndarray]
) -> tuple[float, float, int, int]:
    sse = ((grid["gap"] - target["gap"][None, None, :]) ** 2).sum(axis=2)
    i, j = np.unravel_index(int(np.argmin(sse)), sse.shape)
    return float(grid["k0"][i]), float(grid["tau"][j]), int(i), int(j)


def main(argv: list[str]) -> int:
    names = nd.check(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    out: dict[str, Any] = {"commit": commit, "datasets": {}}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for dataset, cfg in ((d, pf.DATASETS[d]) for d in names):
            got = list(pool.map(pf.measure, [(dataset, sid) for sid in pf.sessions(dataset)]))
            rows = [g for g in got if not g["failure"]]
            target = measured_target(rows)
            st = pf.start_of(rows)
            begin = {side: st[side] for side in ("left", "right")}
            bins = target["gap"].size
            jobs = [(dataset, side, float(k), float(t), begin, bins)
                    for side in ("left", "right") for k in pf.K0 for t in pf.TAU]  # fmt: skip
            flat = list(pool.map(pf.engine_path, jobs, chunksize=4))
            per = pf.K0.size * pf.TAU.size
            paths = {side: np.array(flat[i * per:(i + 1) * per]).reshape(pf.K0.size, pf.TAU.size,
                                                                         bins)
                     for i, side in enumerate(("left", "right"))}  # fmt: skip
            grid = engine_targets(paths)
            k0, tau, i, j = fit(target, grid)
            rng = np.random.default_rng(pf.SEED)
            draws = rng.integers(0, len(rows), size=(pf.RESAMPLES, len(rows)))
            boot = np.array([fit(measured_target([rows[d] for d in row]), grid)[:2]
                             for row in draws])  # fmt: skip
            edge = ((boot[:, 0] <= grid["k0"][0] * 1.001) | (boot[:, 0] >= grid["k0"][-1] * 0.999)
                    | (boot[:, 1] <= grid["tau"][0] * 1.001)
                    | (boot[:, 1] >= grid["tau"][-1] * 0.999))  # fmt: skip
            misfit = {k: float(np.sqrt(np.mean((grid[k][i, j] - target[k]) ** 2)))
                      for k in ("gap", "left", "right")}  # fmt: skip
            gap_eng = grid["gap"][i, j]
            out["datasets"][dataset] = {
                "sessions": len(rows), "bins": bins, "k0": k0, "tau": tau,
                "k0_interval": np.percentile(boot[:, 0], [2.5, 97.5]).tolist(),
                "tau_interval": np.percentile(boot[:, 1], [2.5, 97.5]).tolist(),
                "at_edge": float(edge.mean()), "start": begin, "R": st["R"][0],
                "misfit": misfit,
                "measured": {k: v.tolist() for k, v in target.items()},
                "fitted": {k: grid[k][i, j].tolist() for k in ("gap", "left", "right")},
                "gap_times": {"measured": pf.gap_times(np.zeros(bins), target["raw gap"],
                                                       cfg["sample_s"]),
                              "engine": pf.gap_times(np.zeros(bins), gap_eng, cfg["sample_s"])},
            }  # fmt: skip
            print(f"{dataset} fitted, {time.time() - start:.0f} s", flush=True)
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    lines = [
        "# D-256, production refitted by the gap's shape",
        "",
        f"Exploratory, built by `scripts/bio/production_fit_gap_d256.py` at {r['commit'][:7]}, a "
        "change made after the first fit's result for the reason its docstring states: each "
        "side's share of its go-cue value is free of scale only when the path starts at zero, "
        "and it does not. The target is the gap between the sides as a share of its go-cue "
        "value. The first fit stays in the record (`reports/bio/engine/production_fit_d256.md`). "
        "Intervals are 95% over 1,000 resamples of sessions.",
        "",
        "| dataset | sessions | k0 per second | tau in s | at the grid's edge | misfit, gap, left "
        "and right | half the gap, measured and engine | 90%, measured and engine |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for ds, x in r["datasets"].items():
        m, g = x["misfit"], x["gap_times"]
        lines.append(
            f"| {pf.NAMES[ds]} | {x['sessions']} | {x['k0']:.3f} ({x['k0_interval'][0]:.3f} to "
            f"{x['k0_interval'][1]:.3f}) | {x['tau']:.3f} ({x['tau_interval'][0]:.3f} to "
            f"{x['tau_interval'][1]:.3f}) | {100 * x['at_edge']:.1f}% | {m['gap']:.3f}, "
            f"{m['left']:.3f} and {m['right']:.3f} | {g['measured'][0]:+.2f} and "
            f"{g['engine'][0]:+.2f} s | {g['measured'][1]:+.2f} and {g['engine'][1]:+.2f} s |"
        )
    lines += [
        "",
        "Times are from the delay's start, negative in the sample. Each side's misfit compares its "
        "movement from the cue's onset as a share of the go-cue gap. The measured offset at the "
        "cue's onset, near -0.4 on Chen and -0.9 on Finkelstein for both sides, is the "
        "coordinate's doing, an axis built on the delay's last 600 ms read before the plan "
        "exists, and what the fit reproduces is the gap and not the level.",
        "",
    ]
    return lines


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
