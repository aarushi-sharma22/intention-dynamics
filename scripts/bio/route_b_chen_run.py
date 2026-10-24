"""Run Route B on the ten lowest-R Chen sessions, at most three fits at once (D-159, D-162, D-166,
#173).

Each input from ``route_b_chen_input.py`` is fitted by ``route_b_fit_halves.py`` on the CPU for
200 epochs with the stop hook off, under its v1 settings, a grid of 16 and C out of Adam's update
(D-92, D-93, D-96). NeuralFlow is not a dependency of the main environment, so the fits run under
a Python that has it, the Route B environment of #115, given by --python. Each fit writes its own
directory under the output folder, and this runner logs when each starts and ends. The run is
started under caffeinate, plugged in, since it takes about 13 hours (D-166).

    caffeinate -i uv run python scripts/bio/route_b_chen_run.py --python PATH
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from intention.bio.data.registry import REPO_ROOT

FIT = REPO_ROOT / "scripts" / "bio" / "route_b_fit_halves.py"
EPOCHS = 200  # D-162
AT_ONCE = 3


def stamp() -> str:
    return f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run Route B on the ten Chen sessions.")
    ap.add_argument("--python", required=True, help="a Python with NeuralFlow installed")
    ap.add_argument("--inputs", type=Path, default=REPO_ROOT / "outputs" / "route_b_chen")
    args = ap.parse_args(argv)
    queue = sorted(args.inputs.glob("input_*.npz"))
    running: dict[str, subprocess.Popen[bytes]] = {}
    print(f"{stamp()} {len(queue)} fits, {AT_ONCE} at once, {EPOCHS} epochs", flush=True)
    while queue or running:
        while queue and len(running) < AT_ONCE:
            source = queue.pop(0)
            name = source.stem.removeprefix("input_")
            out = args.inputs / name
            out.mkdir(parents=True, exist_ok=True)
            log = (out / "stdout.log").open("wb")
            cmd = [
                args.python,
                "-I",
                str(FIT),
                str(source),
                str(out),
                "CPU",
                str(EPOCHS),
                "--no-stop",
            ]
            running[name] = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
            print(f"{stamp()} started {name}", flush=True)
        for name, proc in list(running.items()):
            code = proc.poll()
            if code is not None:
                print(f"{stamp()} ended {name}, exit {code}", flush=True)
                del running[name]
        time.sleep(30)
    print(f"{stamp()} all fits ended", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
