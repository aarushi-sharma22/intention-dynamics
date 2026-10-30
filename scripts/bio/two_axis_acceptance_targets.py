"""Two intervals the two-axis design's acceptance tests need, from committed run files (D-230).

Two of the measured targets in the acceptance tests of `docs/bio/two_axis_instrument_design.md`
were recorded without an interval, and both are read here from the run files that recorded them,
with no data loaded and no outcome read beyond what those files hold.

- 000363's displacement 100 ms after light off (D-206). D-206's note gives the displacement in the
  first bin at light off with a 95% interval, and in the six bins after it without one. The run
  file keeps each session's fit-half silenced and reference positions at each lag, positions only,
  and they are pooled and resampled exactly as D-206's script does: the silenced trials' mean less
  the reference mean, pooled over sessions weighted by their trials, over the same 1,000 resamples
  of sessions drawn with the same seed.
- Finkelstein's right-lick share on plain lick-left trials, the light-off gate of D-215, 15.7% over
  1,727 trials in 49 sessions. The gate's run file keeps each session's right-lick count and total,
  and the share is pooled as the sum of right licks over the sum of trials, with a 95% interval
  over 1,000 resamples of sessions.

Writes reports/bio/two_axis_acceptance_targets.md.

    uv run python scripts/bio/two_axis_acceptance_targets.py
"""

from __future__ import annotations

import gzip
import json
import sys
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT

MAP_RUN = REPO_ROOT / "reports" / "bio" / "map2024" / "light_off_displacement.json.gz"
GATE_RUN = REPO_ROOT / "reports" / "bio" / "d215" / "runs" / "gate.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "two_axis_acceptance_targets.md"
SITES = ("alm_left", "alm_right", "alm_both")
RESAMPLES, SEED = 1000, 20261030  # as D-206's and D-215's scripts
LAG = 2  # 50 ms bins, so the third bin is 100 ms after light off


def _load(path: Any) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        run: dict[str, Any] = json.load(fh)
    return run


def _shift(rows: list[dict[str, Any]], key: str) -> tuple[float, int]:
    cell = [r["cells"][key]["by_lag"][LAG] for r in rows]
    sil = np.concatenate([np.asarray(c["silenced"]) for c in cell])
    ref = np.concatenate([np.asarray(c["reference"]) for c in cell])
    return float(sil.mean() - ref.mean()), int(sil.size)


def displacements() -> list[str] | None:
    run = _load(MAP_RUN)
    ok = [g for g in run["per_session"] if not g["failure"]]
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(ok), size=(RESAMPLES, len(ok)))
    rows = []
    for name in SITES:
        for label in ("right", "left"):
            key = f"{name} {label}"
            d, n = _shift(ok, key)
            if abs(d - run["lagged"][key][LAG]) > 1e-9:
                print(f"{key}: {d} does not match the run file's {run['lagged'][key][LAG]}")
                return None
            boot = [_shift([ok[i] for i in w], key)[0] for w in draws]
            lo, hi = np.percentile(boot, [2.5, 97.5])
            rows.append(f"| {name} | {label} | {n} | {d:+.3f} | {lo:+.3f} to {hi:+.3f} |")
    return [
        "## 000363's displacement 100 ms after light off",
        "",
        f"From D-206's run file, {len(ok)} sessions of the model-based set, fit half, positions "
        "only. The displacement is the silenced trials' mean less the undisturbed drift trials' "
        "mean of the same instructed side in the bin 100 ms after light off, in the rescaled units "
        "where the training trials end at -1 and +1, pooled over sessions weighted by their "
        "trials. Intervals are over the 1,000 resamples of sessions D-206's script draws.",
        "",
        "| site | instructed | silenced trials | displacement | 95% interval |",
        "|---|---|---|---|---|",
        *rows,
    ]


def plain_share() -> list[str] | None:
    run = _load(GATE_RUN)
    ok = [g for g in run["per_session"] if not g["failure"]]
    right = np.array([g["right"] for g in ok], dtype=float)
    total = np.array([g["total"] for g in ok], dtype=float)
    share = right.sum() / total.sum()
    pooled = run["pooled"]
    if abs(share - pooled["observed"]) > 1e-12 or total.sum() != pooled["plain_trials"]:
        print(f"{share} over {total.sum():.0f} does not match the run file's pooled record")
        return None
    draws = np.random.default_rng(SEED).integers(0, len(ok), size=(RESAMPLES, len(ok)))
    lo, hi = np.percentile(right[draws].sum(axis=1) / total[draws].sum(axis=1), [2.5, 97.5])
    return [
        "## Finkelstein's right-lick share on plain lick-left trials",
        "",
        f"From D-215's gate run file at {run['commit'][:7]}, {len(ok)} sessions, the plain "
        "lick-left drift trials with a response, no pulse. The share is the sum of right licks "
        "over the sum of trials, with its 95% interval over 1,000 resamples of sessions.",
        "",
        "| sessions | trials | right licks | share | 95% interval |",
        "|---|---|---|---|---|",
        f"| {len(ok)} | {total.sum():,.0f} | {right.sum():,.0f} | {100 * share:.1f}% | "
        f"{100 * lo:.1f}% to {100 * hi:.1f}% |",
    ]


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    first, second = displacements(), plain_share()
    if first is None or second is None:
        return 1
    lines = [
        "# Two intervals for the two-axis acceptance tests",
        "",
        f"Built by `scripts/bio/two_axis_acceptance_targets.py` at {commit[:7]} from two "
        "committed run files alone, no data loaded (D-230).",
        "",
        *first,
        "",
        *second,
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
