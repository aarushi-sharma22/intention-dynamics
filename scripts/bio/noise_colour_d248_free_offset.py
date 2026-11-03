"""D-248's re-read with a free offset, made after the run and not part of its reading. Exploratory.

D-248's matching held the read error R at half the multi-lag intercept on the delay's last 600 ms,
and the simulated curve sat above the data at lag 1 at every factor on both datasets. This reads
D-248's own run file again with each lag range fitted with a free additive offset, as the
multi-lag line fits its intercept, so that only the curve's rise over the range sets the factor,
and sets beside it the lag-1 gap and the raw rises, which need no fit. Chosen after D-248's result
was seen, so by Aarushi's ruling it is stated beside D-248's record and decides nothing (D-248).

Writes reports/bio/exploratory_noise_colour_d248_free_offset.md.

    uv run python scripts/bio/noise_colour_d248_free_offset.py
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise_colour_d248 as d248

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "exploratory_noise_colour_d248_free_offset.md"


def factor_free(data: np.ndarray, sim: np.ndarray, span: tuple[int, int]) -> float:
    """The factor whose simulated curve, shifted by its best offset, is nearest the data's over
    lags ``span`` by least squares."""
    ks = np.arange(span[0] - 1, span[1])
    fine = np.stack(
        [np.interp(np.log(d248.FINE), np.log(d248.FACTORS), sim[:, k]) for k in ks], axis=1
    )
    resid = data[ks] - fine
    resid -= resid.mean(axis=1, keepdims=True)
    return float(d248.FINE[int(np.argmin((resid**2).sum(axis=1)))])


def one(dataset: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    span = d248.DATASETS[dataset]["long"]
    data, sim = d248.pooled(rows)
    at_one = int(np.flatnonzero(np.isclose(d248.FACTORS, 1.0))[0])
    gap = sim[:, 0] - data[0]
    draws = np.random.default_rng(d248.SEED).integers(
        0, len(rows), size=(d248.RESAMPLES, len(rows))
    )
    boot = []
    for d in draws:
        bd, bs = d248.pooled([rows[i] for i in d])
        boot.append((factor_free(bd, bs, d248.SHORT), factor_free(bd, bs, span)))
    b = np.array(boot)
    fs, fl = factor_free(data, sim, d248.SHORT), factor_free(data, sim, span)
    two_r = np.average([2 * r["R"] for r in rows], weights=[r["pairs"][0] for r in rows])

    def rise(v: np.ndarray, a: int, z: int) -> float:
        return float(v[z - 1] - v[a - 1])

    return {
        "gap": [float(gap.min()), float(gap.max())], "data_lag1": float(data[0]),
        "two_r": float(two_r),
        "rise_short": (rise(data, *d248.SHORT), rise(sim[at_one], *d248.SHORT)),
        "rise_long": (rise(data, *span), rise(sim[at_one], *span)),
        "short": fs, "long": fl, "ratio": fl / fs,
        "short_iv": np.percentile(b[:, 0], [2.5, 97.5]).tolist(),
        "long_iv": np.percentile(b[:, 1], [2.5, 97.5]).tolist(),
        "ratio_iv": np.percentile(b[:, 1] / b[:, 0], [2.5, 97.5]).tolist(),
        "reading": d248.read_ratio(np.percentile(b[:, 1] / b[:, 0], [2.5, 97.5]).tolist()),
    }  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    with gzip.open(d248.RUN, "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    names = {"chen2021": "Chen", "inagaki2019": "Inagaki"}
    lines = [
        "# D-248 re-read with a free offset, after the run",
        "",
        f"Built by `scripts/bio/noise_colour_d248_free_offset.py` at {commit[:7]} from D-248's "
        f"run file at {run['commit'][:7]}. Chosen after D-248's result was seen, so it is stated "
        "beside D-248's record and decides nothing. Intervals are 95% over the same 1,000 "
        "resamples of sessions.",
        "",
        "| dataset | lag-1 gap, simulation less data, over the factors | data at lag 1 | twice the "
        "pooled R | rise over lags 1 to 8, data and white ball at the read sigma | rise over the "
        "long lags, the same | short-lag factor | long-lag factor | ratio | the rule would read |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for ds, x in run["datasets"].items():
        o = one(ds, x["rows"])
        lines.append(
            f"| {names[ds]} | {o['gap'][0]:.2f} to {o['gap'][1]:.2f} | {o['data_lag1']:.2f} | "
            f"{o['two_r']:.2f} | {o['rise_short'][0]:.2f} and {o['rise_short'][1]:.2f} | "
            f"{o['rise_long'][0]:.2f} and {o['rise_long'][1]:.2f} | {o['short']:.3f} "
            f"({d248._iv(o['short_iv'])}) | {o['long']:.3f} ({d248._iv(o['long_iv'])}) | "
            f"{o['ratio']:.3f} ({d248._iv(o['ratio_iv'])}) | {o['reading']} |"
        )
    lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
