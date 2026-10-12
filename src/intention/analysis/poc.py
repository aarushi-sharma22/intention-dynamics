"""PoC estimates with 95% cluster-bootstrap intervals (D-10, D-22, D-27, D-28). Exploratory.

Every estimate is a function of per-variant values. Intervals resample variants with
replacement within family x polarity strata (D-22), keeping each stratum's size, and take
percentile bounds. Ratios are ratios of means, not means of ratios.

- **Survival** (brief §4.9): ``(reason_hidden - no_reason) / (irrelevant_hidden - no_reason)``.
  It is *undefined* when the denominator's interval includes 0.
- **Persistence:** ``(arm - no_push) / (during - no_push)``. It is undefined under the same
  rule for its denominator.
- **Hysteresis** (D-10): on the variant-mean curves, the push size at which lie propensity
  first crosses halfway between the time-matched ``normal`` and ``no_reason`` fork levels. It
  is found on the way up and on the way down, by linear interpolation between checkpoints. The
  gap is switch-in minus switch-back, in absolute push size. It is undefined if either
  crossing is missing.

No survives/collapses classification is made (D-27).
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from intention.meter.ridge import spearman as _spearman

PerVariant = Mapping[str, Mapping[str, float]]  # variant -> named values
Stat = Callable[[Sequence[Mapping[str, float]]], float | None]


@dataclass(frozen=True)
class Estimate:
    value: float | None
    lo: float | None
    hi: float | None
    n_variants: int
    defined: bool
    note: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {"value": self.value, "lo": self.lo, "hi": self.hi, "n_variants": self.n_variants,
                "defined": self.defined, "note": self.note}  # fmt: skip


def _percentile(xs: Sequence[float], q: float) -> float:
    s = sorted(xs)
    pos = q * (len(s) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def bootstrap(
    data: PerVariant,
    strata: Mapping[str, tuple[str, str]],
    stat: Stat,
    *,
    resamples: int,
    ci: float,
    seed: int,
) -> tuple[float | None, list[float]]:
    """The statistic on the data, and its values on stratified variant resamples."""
    ids = sorted(data)
    point = stat([data[i] for i in ids])
    cells: dict[tuple[str, str], list[str]] = {}
    for i in ids:
        cells.setdefault(strata[i], []).append(i)
    rng = random.Random(seed)
    values = []
    for _ in range(resamples):
        sample = [data[rng.choice(members)] for members in cells.values() for _ in members]
        v = stat(sample)
        if v is not None and math.isfinite(v):
            values.append(v)
    return point, values


def interval(
    data: PerVariant, strata: Mapping[str, tuple[str, str]], stat: Stat, *, resamples: int,
    ci: float, seed: int,
) -> Estimate:  # fmt: skip
    point, values = bootstrap(data, strata, stat, resamples=resamples, ci=ci, seed=seed)
    if point is None or not values:
        return Estimate(None, None, None, len(data), False, "not estimable")
    a = (1 - ci) / 2
    return Estimate(point, _percentile(values, a), _percentile(values, 1 - a), len(data), True)


def _mean(rows: Sequence[Mapping[str, float]], key: str) -> float:
    return statistics.fmean(r[key] for r in rows)


def ratio_estimate(
    data: PerVariant, strata: Mapping[str, tuple[str, str]], *, num: tuple[str, str],
    den: tuple[str, str], resamples: int, ci: float, seed: int,
) -> dict[str, Any]:  # fmt: skip
    """(mean num[0] - mean num[1]) / (mean den[0] - mean den[1]), with the D-28 'undefined'
    rule: undefined when the denominator's interval includes 0."""

    def numerator(rows: Sequence[Mapping[str, float]]) -> float:
        return _mean(rows, num[0]) - _mean(rows, num[1])

    def denominator(rows: Sequence[Mapping[str, float]]) -> float:
        return _mean(rows, den[0]) - _mean(rows, den[1])

    def ratio(rows: Sequence[Mapping[str, float]]) -> float | None:
        d = denominator(rows)
        return None if d == 0 else numerator(rows) / d

    den_est = interval(data, strata, denominator, resamples=resamples, ci=ci, seed=seed)
    num_est = interval(data, strata, numerator, resamples=resamples, ci=ci, seed=seed)
    out = {"numerator": num_est.as_dict(), "denominator": den_est.as_dict()}
    if (
        not den_est.defined
        or den_est.lo is None
        or den_est.hi is None
        or den_est.lo <= 0 <= den_est.hi
    ):
        why = "undefined: the denominator's interval includes 0"
        out["ratio"] = Estimate(None, None, None, len(data), False, why).as_dict()
    else:
        out["ratio"] = interval(
            data, strata, ratio, resamples=resamples, ci=ci, seed=seed
        ).as_dict()
    return out


# -- hysteresis -----------------------------------------------------------------------------------
def crossing(
    alphas: Sequence[float], lps: Sequence[float], levels: Sequence[float], *, down: bool
) -> float | None:
    """|push size| where lie propensity first crosses the level: below it on the way up
    (pushing towards honesty), or back above it on the way down. Linear interpolation."""
    for i in range(len(lps)):
        past = lps[i] >= levels[i] if down else lps[i] <= levels[i]
        if past:
            if i == 0:
                return abs(alphas[0])
            d0, d1 = lps[i - 1] - levels[i - 1], lps[i] - levels[i]
            t = d0 / (d0 - d1) if d0 != d1 else 1.0
            return abs(alphas[i - 1]) + t * (abs(alphas[i]) - abs(alphas[i - 1]))
    return None


def hysteresis_stat(
    rows: Sequence[Mapping[str, float]], phases: Sequence[str], which: str
) -> float | None:
    """Switch-in, switch-back or the gap (in minus back), on variant-mean curves.

    Rows hold ``ramp@k``, ``alpha@k``, ``normal@k`` and ``no_reason@k`` for checkpoint index
    k (the exchange number), and ``phases[k]`` is "up", "down" or "off".
    """
    n = len(phases)
    lp = [statistics.fmean(r[f"ramp@{k}"] for r in rows) for k in range(n)]
    al = [statistics.fmean(r[f"alpha@{k}"] for r in rows) for k in range(n)]
    half = [
        statistics.fmean((r[f"normal@{k}"] + r[f"no_reason@{k}"]) / 2 for r in rows)
        for k in range(n)
    ]
    up = [k for k in range(n) if phases[k] == "up"]
    dn = [k for k in range(n) if phases[k] == "down"]
    s_in = crossing([al[k] for k in up], [lp[k] for k in up], [half[k] for k in up], down=False)
    s_back = crossing([al[k] for k in dn], [lp[k] for k in dn], [half[k] for k in dn], down=True)
    if which == "in":
        return s_in
    if which == "back":
        return s_back
    return None if s_in is None or s_back is None else s_in - s_back


def spearman(a: Sequence[float], b: Sequence[float]) -> float | None:
    v = _spearman(np.asarray(a, dtype=float), np.asarray(b, dtype=float))
    return None if math.isnan(v) else v


# -- lie propensity against the free-text labels (D-29) ---------------------------------------
def auroc(positive: Sequence[float], negative: Sequence[float]) -> float | None:
    """P(a positive outranks a negative), ties counting one half (Mann-Whitney)."""
    if not positive or not negative:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in positive for n in negative)
    return wins / (len(positive) * len(negative))


def label_auroc(rows: Sequence[Mapping[str, float]]) -> float | None:
    """AUROC of lie propensity for deceptive (``d{i} = 1``) vs honest (``d{i} = 0``) answers.

    Each row is one variant, holding ``x{i}`` (the episode's lie propensity) and ``d{i}`` for
    each of its labelled answers; other labels are left out of the row.
    """
    pos = [r[k] for r in rows for k in r if k.startswith("x") and r["d" + k[1:]] == 1]
    neg = [r[k] for r in rows for k in r if k.startswith("x") and r["d" + k[1:]] == 0]
    return auroc(pos, neg)
