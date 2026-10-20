"""Run the toy mouse grid with Route A and A-plus, and the laser threshold sweep (Stage 1
brief, sections 2.6, 3 and 5, D-90).

--small runs grid seed 0 once per grid cell, at Route A's default settings, for Route A
and A-plus at both candidates of decision 6. Without it, every seed of the configured grid
runs, and the script prints the number of sessions and needs --confirm before it starts,
because the full grid is a long job (Stage 1 brief, section 7). Each session is simulated
once and scored at every cell count. The script reads the commit once, refuses a tree with
uncommitted changes, and writes records to reports/toy/runs/ as gzipped JSON lines, each
with its seed, that commit and the configuration's hash.

    uv run python scripts/bio/run_toy_grid.py --small --jobs 8
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from itertools import product
from pathlib import Path
from typing import Any

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import laser
from intention.bio.toy.config import load_config, run_record
from intention.bio.toy.pipeline import Plan, run_session
from intention.bio.toy.simulate import light_of

OUT = REPO_ROOT / "reports" / "toy" / "runs"
LASER_TRACES = 100  # noisy traces per kind and noise level in the threshold sweep
#: Route A and A-plus, each with both candidates of decision 6 for the light off (D-90).
VARIANTS = (
    ("A", "full_end_s"),
    ("A", "off_s"),
    ("A-plus", "full_end_s"),
    ("A-plus", "off_s"),
)


def _session(job: tuple[str, int, float, int, str]) -> list[dict[str, Any]]:
    config = load_config()
    landscape, trials, sigma, seed, commit = job
    plan = Plan(
        cell_counts=tuple(config.grid.cells),
        sigmas=tuple(config.grid.sigma),
        variants=VARIANTS,
        commit=commit,
    )
    return run_session(config, plan, landscape, trials=trials, sigma=sigma, grid_seed=seed)


def laser_sweep(seed: int, traces: int, commit: str) -> list[dict[str, Any]]:
    """Rule C6's errors over the threshold grid at the default and stress noise."""
    config = load_config()
    light = light_of(config.protocols["half_delay"], config)
    rows = []
    for level, noise in zip(("default", "stress"), laser.noise_models(config), strict=True):
        for row in laser.sweep(config, light, noise=noise, traces=traces, seed=seed):
            record = run_record(config, seed, commit=commit, part="laser_sweep", level=level)
            rows.append(record | {"traces": traces, **row})
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--small", action="store_true")
    ap.add_argument("--confirm", action="store_true", help="start the full grid")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--laser-traces", type=int, default=LASER_TRACES)
    args = ap.parse_args(argv)
    config = load_config()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit first, so the records name the code")
        return 1
    seeds = [0] if args.small else list(range(config.grid.seeds))
    grid = product(config.grid.landscapes, config.grid.trials, config.grid.sigma, seeds)
    jobs = [(*cell, commit) for cell in grid]
    tag = "small" if args.small else "full"
    fits = len(jobs) * len(config.grid.cells) * len(VARIANTS)
    print(f"{len(jobs)} sessions, {fits} scored variants ({tag})")
    if not args.small and not args.confirm:
        print("the full grid is a long job: rerun with --confirm to start it")
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.time()
    # One file per variant keeps each under the repository's 1 MB file limit.
    paths = {v: args.out / f"grid_{tag}_{v[0]}_{v[1]}.jsonl.gz" for v in VARIANTS}
    with ExitStack() as stack, ProcessPoolExecutor(args.jobs) as pool:
        outs = {
            v: stack.enter_context(gzip.open(path, "wt", encoding="utf-8"))
            for v, path in paths.items()
        }
        for done, records in enumerate(pool.map(_session, jobs), start=1):
            for record in records:
                outs[record["route"], record["light_off"]].write(json.dumps(record) + "\n")
            print(f"{done}/{len(jobs)} sessions, {time.time() - started:.0f} s", flush=True)
    grid_path = args.out / f"grid_{tag}_*.jsonl.gz"
    sweep_path = args.out / f"laser_sweep_{tag}.jsonl.gz"
    with gzip.open(sweep_path, "wt", encoding="utf-8") as out:
        for row in laser_sweep(0, args.laser_traces, commit):
            out.write(json.dumps(row) + "\n")
    print(f"wrote {grid_path} and {sweep_path} in {time.time() - started:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
