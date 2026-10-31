"""D-239's shared factor: the twins' true sigma of c as each session's read sigma times one factor.

The factor is chosen so that Chen's shared store at the pooled true sigma gives Inagaki's
within-session error slope by D-226's computation (``engine_depth_d226``). First the lifetime
whose predicted slope on Inagaki's delays, taken within session as D-198 takes it, equals the
observed slope, by root-finding on the slope against the lifetime. Then the pooled sigma at which
the store's median escape time between the plan wells is that lifetime, by running the escape at
a grid of sigmas and interpolating log lifetime against log sigma, as D-226 interpolates. The factor
is that sigma over the pooled read sigma, 1.513, and the lifetime and slope are then run once more
at the factor's sigma as a check. Only undisturbed trials are read (Inagaki's random-delay
sessions, as D-197 read them) and Chen's committed fit record.

Writes reports/toy/two_axis_sigma_factor.md and its run file.

    caffeinate -i uv run python scripts/bio/two_axis_sigma_factor.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chen_lifetime_exploratory as life
import engine_depth_d226 as d226
import inagaki_delay_errors_exploratory as ide

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "toy" / "two_axis_sigma_factor.md"
RUN = REPO_ROOT / "reports" / "toy" / "runs" / "two_axis_sigma_factor.json.gz"
GRID = np.geomspace(0.60, 1.10, 9)


def slope_of(cells: dict[str, dict[float, list[int]]]) -> Any:
    """The within-session slope a static store of lifetime t predicts on Inagaki's delays,
    D-226's computation."""
    delays = sorted({x for m in cells.values() for x in m})

    def slope(t: float) -> float:
        curve = {x: float(ide.predicted(np.array(x), t)) for x in delays}
        sl, wt = [], []
        for mine in cells.values():
            dd = np.array(sorted(mine))
            nn = np.array([mine[x][1] for x in dd], dtype=float)
            if (nn > 0).sum() < 2:
                continue
            sl.append(ide.slope(dd, np.array([curve[x] for x in dd]), nn))
            wt.append(nn.sum())
        return float(np.dot(sl, wt) / np.sum(wt))

    return slope


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    cells = ide.counts()
    observed = d226._gz(d226.DELAYS_RUN)["within"]
    target = float(observed["slope"])
    slope = slope_of(cells)
    tau = float(brentq(lambda t: slope(t) - target, 2.0, 590.0))
    rows = [r for r in life._fit()["sessions"] if not r["failure"]]
    sig = np.array([r["sigma"] for r in rows])
    w = np.array([r["drift_trials"] for r in rows], dtype=float)
    pooled = d226.pooled_sigma(sig, w)
    with ProcessPoolExecutor(max_workers=3) as pool:
        lives = np.array(list(pool.map(d226._lifetime, GRID.tolist())))
    order = np.argsort(lives)
    sigma = float(np.exp(np.interp(np.log(tau), np.log(lives[order]), np.log(GRID[order]))))
    check = d226._lifetime(sigma)
    factor = sigma / pooled
    run = {
        "commit": commit, "observed_slope": target, "observed_interval": observed["interval"],
        "lifetime_s": tau, "grid": GRID.tolist(), "grid_lifetimes": lives.tolist(),
        "pooled_read_sigma": pooled, "pooled_true_sigma": sigma, "factor": factor,
        "check": {"lifetime_s": check, "slope": slope(check)},
        "median_true_sigma": float(np.median(sig) * factor),
    }  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh)
    lines = [
        "# D-239's shared factor for the two-axis twins' true sigma of c",
        "",
        f"Built by `scripts/bio/two_axis_sigma_factor.py` at {commit[:7]}, from D-226's "
        "computations on Chen's committed fit record and Inagaki's undisturbed random-delay "
        "trials. Nothing here is a result about mice.",
        "",
        f"Inagaki's within-session error slope is {100 * target:.2f} points per second "
        f"({100 * observed['interval'][0]:.2f} to {100 * observed['interval'][1]:.2f}), and a "
        f"static store gives it at a lifetime of {tau:.1f} s by D-226's computation. Chen's shared "
        "store has that median escape time between the plan wells at a pooled sigma of "
        f"{sigma:.3f}, interpolated over the grid below, against the pooled read sigma of "
        f"{pooled:.3f}. The factor is {factor:.3f}: each twin's true sigma of c is its session's "
        f"read sigma times {factor:.3f}, the median {np.median(sig) * factor:.3f} against the "
        f"read {np.median(sig):.3f}. Run once more at {sigma:.3f}, the store's lifetime is "
        f"{check:.1f} s and its predicted slope {100 * slope(check):.2f} points per second.",
        "",
        "| sigma | " + " | ".join(f"{x:.3f}" for x in GRID) + " |",
        "|---|" + "---|" * GRID.size,
        "| lifetime (s) | " + " | ".join(f"{x:.1f}" for x in lives) + " |",
        "",
    ]  # fmt: skip
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
