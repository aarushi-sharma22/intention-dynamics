"""Run Route B's fits for the subset of the small grid (D-98, D-99), at most three at once.

Each fit is two_wells or another landscape at 400 trials and sigma 0.15 unless stated, with
its input built by route_b_timed_input.py and the fit run by route_b_fit_halves.py to the cap
of 200 epochs. The parts:

    seeds  two_wells, 100 cells, grid seeds 0, 1 and 2, stop hook off (the condition of D-99)
    seed0  the first of those alone (D-100)
    small  every landscape at 10, 15, 20 and 40 cells, grid seed 0, stop hook on
    part1  two_wells at 400 cells, grid seed 0, stop hook on
    part3  the other five landscapes at 100 cells, grid seed 0, stop hook on

Every input is built first, from a clean tree, and the runner stops if any build fails. A fit
that is done (its fc.json exists) or already running is skipped, and its input is not rebuilt.
The fit script drops a cell with no spikes in either half (D-100). Fits then start in the order
given while fewer than three fits run on the machine, counting fits started elsewhere. With
--lanes-until PATH the runner keeps at most one of its own fits running until PATH exists, so
part 2 waits for the three-seed check, and with --after-any PATH ... it starts no fit until one
of those files exists, so seed 0 takes the first slot the seed 1 and 2 fits free (D-100). Each
fit writes to
outputs/toy/route_b/<name>/, and the runner logs starts and ends to outputs/toy/route_b/runner.log.

    uv run --group toy python scripts/bio/run_route_b_subset.py seeds small
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy.landscapes import NAMES

OUT = REPO_ROOT / "outputs" / "toy" / "route_b"
SCRIPTS = REPO_ROOT / "scripts" / "bio"
MAX_FITS = 3  # D-92
CAP = 200  # D-98
TRIALS, SIGMA = 400, 0.15


def jobs(part: str) -> list[dict[str, object]]:
    """The fits of one part, in the order they start."""
    base = {"trials": TRIALS, "sigma": SIGMA, "seed": 0, "stop": True}
    if part == "seed0":
        return jobs("seeds")[:1]
    if part == "seeds":
        return [
            {**base, "landscape": "two_wells", "cells": 100, "seed": s, "stop": False}
            for s in (0, 1, 2)
        ]
    if part == "small":
        return [{**base, "landscape": name, "cells": k} for k in (10, 15, 20, 40) for name in NAMES]
    if part == "part1":
        return [{**base, "landscape": "two_wells", "cells": 400}]
    if part == "part3":
        return [{**base, "landscape": n, "cells": 100} for n in NAMES if n != "two_wells"]
    raise ValueError(f"unknown part {part!r}")


def name_of(job: dict[str, object]) -> str:
    stop = "" if job["stop"] else "_nostop"
    return (
        f"{job['landscape']}_t{job['trials']}_s{job['sigma']:g}_g{job['seed']}_k{job['cells']}"
        f"{stop}"
    )


def running_fits() -> int:
    """Fits running on the machine: processes whose executable, the first word of the full
    command since ps cuts the short name to 16 characters, is a Python and whose command runs
    the fit script."""
    ps = subprocess.run(["ps", "-Ao", "args="], capture_output=True, text=True, check=True)
    return sum(
        1
        for line in ps.stdout.splitlines()
        if "route_b_fit_halves.py" in line
        and Path(line.split()[0]).name.lower().startswith("python")
    )


def in_progress(name: str) -> bool:
    """Whether a fit of this run is running on the machine."""
    ps = subprocess.run(["ps", "-Ao", "args="], capture_output=True, text=True, check=True)
    return any(f"route_b/{name}/input.npz" in line for line in ps.stdout.splitlines())


def silent_cells(source: object) -> list[int]:
    """How many cells have no spikes in each half of an input."""
    d = np.load(str(source))
    counts = []
    for h in (0, 1):
        sel = np.isin(d["trial"], np.flatnonzero(d["half"] == h))
        per_cell = np.bincount(d["unit"][sel], minlength=int(d["k"]))
        counts.append(int(np.sum(per_cell == 0)))
    return counts


def prepare(
    queue: list[dict[str, object]], note: Callable[[str], None]
) -> list[tuple[str, Path, dict[str, object]]] | None:
    """Build every input that is not done or running, in order. None if a build fails."""
    ready = []
    for job in queue:
        name = name_of(job)
        run = OUT / name
        if (run / "fc.json").exists():
            note(f"skip {name}, already done")
            continue
        if in_progress(name):
            note(f"skip {name}, already running")
            continue
        run.mkdir(parents=True, exist_ok=True)
        source = run / "input.npz"
        build = [
            sys.executable, "-I", str(SCRIPTS / "route_b_timed_input.py"),
            "--landscape", str(job["landscape"]), "--trials", str(job["trials"]),
            "--sigma", str(job["sigma"]), "--seed", str(job["seed"]),
            "--cells", str(job["cells"]), "--out", str(source),
        ]  # fmt: skip
        built = subprocess.run(build, capture_output=True, text=True, check=False)
        if built.returncode:
            note(f"input failed for {name}, stopping: {(built.stdout + built.stderr)[-300:]}")
            return None
        silent = silent_cells(source)
        if any(silent):
            note(f"{name}: cells with no spikes in halves 0 and 1: {silent}, dropped (D-100)")
        ready.append((name, source, job))
    return ready


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("parts", nargs="+", choices=["seed0", "seeds", "small", "part1", "part3"])
    ap.add_argument("--lanes-until", type=Path, help="one fit at a time until this file exists")
    ap.add_argument("--after-any", type=Path, nargs="+", help="start once any of these exists")
    args = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    queue = [job for part in args.parts for job in jobs(part)]
    children: list[tuple[str, subprocess.Popen[bytes]]] = []
    with (OUT / "runner.log").open("a", buffering=1, encoding="utf-8") as log:

        def note(text: str) -> None:
            line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}"
            log.write(line + "\n")
            print(line, flush=True)

        note(f"queue of {len(queue)} fits: {', '.join(name_of(j) for j in queue)}")
        ready = prepare(queue, note)
        if ready is None:
            return 1
        note(f"{len(ready)} fits ready to run")
        while ready or children:
            for name, proc in list(children):
                if proc.poll() is not None:
                    note(f"end {name}, exit {proc.returncode}")
                    children.remove((name, proc))
            lanes = 1 if args.lanes_until and not args.lanes_until.exists() else MAX_FITS
            if args.after_any and not any(path.exists() for path in args.after_any):
                lanes = 0
            if ready and running_fits() < MAX_FITS and len(children) < lanes:
                name, source, job = ready.pop(0)
                fit = [
                    sys.executable, "-I", "-u", str(SCRIPTS / "route_b_fit_halves.py"),
                    str(source), str(OUT / name), "CPU", str(CAP),
                    *([] if job["stop"] else ["--no-stop"]),
                ]  # fmt: skip
                with (OUT / name / "fit.out").open("w") as out:
                    proc = subprocess.Popen(fit, stdout=out, stderr=subprocess.STDOUT)
                children.append((name, proc))
                note(f"start {name}")
                time.sleep(10)
                continue
            time.sleep(30)
        note("all fits done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
