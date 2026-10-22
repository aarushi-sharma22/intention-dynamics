"""Run the toy mouse grid with Route A and A-plus, and the laser threshold sweep (Stage 1
brief, sections 2.6, 3 and 5, D-90).

--small runs grid seed 0 once per grid cell, at Route A's default settings, for Route A
and A-plus at both candidates of decision 6. Without it, every seed of the configured grid
runs, and the script prints the number of sessions and needs --confirm before it starts,
because the full grid is a long job (Stage 1 brief, section 7). Each session is simulated
once and scored at every cell count. The script reads the commit once, refuses a tree with
uncommitted changes, and writes records as gzipped JSON lines, each with its seed, that
commit and the configuration's hash: the small grid to reports/toy/runs/, and the full grid to
outputs/toy/full_grid/, since its files exceed the repository's 1 MB limit.

--combo picks the decision sweeps to run, in order (D-104, #119). Each is one decision moved
from the current setting, with decision 6's two light-off readings crossed in every one. A
combination's files are finished before the next starts, and a combination whose marker file
exists is skipped, so an interrupted run resumes at the next unfinished one.

    uv run python scripts/bio/run_toy_grid.py --small --jobs 8
    uv run python scripts/bio/run_toy_grid.py --confirm --jobs 6 --combo base read100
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
from intention.bio.toy.routes.projection import Settings
from intention.bio.toy.simulate import light_of

OUT = REPO_ROOT / "reports" / "toy" / "runs"
FULL_OUT = REPO_ROOT / "outputs" / "toy" / "full_grid"
LASER_TRACES = 100  # noisy traces per kind and noise level in the threshold sweep
#: Route A and A-plus, each with both candidates of decision 6 for the light off (D-90).
VARIANTS = (
    ("A", "full_end_s"),
    ("A", "off_s"),
    ("A-plus", "full_end_s"),
    ("A-plus", "off_s"),
)
#: The decision sweeps, one decision at a time around the current setting (D-104, #119): the
#: changes to Route A's settings, and the read window of decision 8 in seconds. A 25 ms bin is
#: not a whole number of the toy's 10 ms base bins, so 20 ms stands in for it (D-107).
COMBOS: dict[str, tuple[dict[str, float], float]] = {
    "base": ({}, 0.05),
    "read100": ({}, 0.1),
    "train20": ({"train_fraction": 0.2}, 0.05),
    "window400": ({"window_s": 0.4}, 0.05),
    "bin100": ({"bin_s": 0.1}, 0.05),
    "bin20": ({"bin_s": 0.02}, 0.05),  # in place of 25 ms, which is not whole base bins (D-107)
}


def _session(job: tuple[str, int, float, int, str, str]) -> list[dict[str, Any]]:
    config = load_config()
    landscape, trials, sigma, seed, commit, combo = job
    changes, read_s = COMBOS[combo]
    plan = Plan(
        cell_counts=tuple(config.grid.cells),
        sigmas=tuple(config.grid.sigma),
        settings=Settings(**changes),
        variants=VARIANTS,
        read_s=read_s,
        commit=commit,
    )
    records = run_session(config, plan, landscape, trials=trials, sigma=sigma, grid_seed=seed)
    return [record | {"combo": combo, "read_s": read_s} for record in records]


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
    ap.add_argument("--out", type=Path)
    ap.add_argument("--combo", nargs="+", choices=list(COMBOS), default=["base"])
    ap.add_argument("--laser-traces", type=int, default=LASER_TRACES)
    args = ap.parse_args(argv)
    config = load_config()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit first, so the records name the code")
        return 1
    seeds = [0] if args.small else list(range(config.grid.seeds))
    cells = list(product(config.grid.landscapes, config.grid.trials, config.grid.sigma, seeds))
    tag = "small" if args.small else "full"
    out_dir = args.out or (OUT if args.small else FULL_OUT)
    fits = len(cells) * len(config.grid.cells) * len(VARIANTS) * len(args.combo)
    print(f"{len(cells)} sessions x {len(args.combo)} combinations, {fits} scored variants ({tag})")
    if not args.small and not args.confirm:
        print("the full grid is a long job: rerun with --confirm to start it")
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    started = time.time()
    with ProcessPoolExecutor(args.jobs) as pool:
        for combo in args.combo:
            # The small grid keeps its file names, one file per variant under the 1 MB limit.
            name = tag if args.small and combo == "base" else f"{tag}_{combo}"
            marker = out_dir / f"grid_{name}.done"
            if not args.small and marker.exists():
                print(f"{combo}: done before, skipped")
                continue
            jobs = [(*cell, commit, combo) for cell in cells]
            paths = {v: out_dir / f"grid_{name}_{v[0]}_{v[1]}.jsonl.gz" for v in VARIANTS}
            with ExitStack() as stack:
                outs = {
                    v: stack.enter_context(gzip.open(path, "wt", encoding="utf-8"))
                    for v, path in paths.items()
                }
                for done, records in enumerate(pool.map(_session, jobs), start=1):
                    for record in records:
                        outs[record["route"], record["light_off"]].write(json.dumps(record) + "\n")
                    if done % 10 == 0 or done == len(jobs):
                        print(
                            f"{combo}: {done}/{len(jobs)} sessions, {time.time() - started:.0f} s",
                            flush=True,
                        )
            if not args.small:
                marker.write_text(f"{commit}\n", encoding="utf-8")
    sweep_path = out_dir / f"laser_sweep_{tag}.jsonl.gz"
    if not sweep_path.exists():
        with gzip.open(sweep_path, "wt", encoding="utf-8") as out:
            for row in laser_sweep(0, args.laser_traces, commit):
                out.write(json.dumps(row) + "\n")
    print(f"wrote {out_dir} in {time.time() - started:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
