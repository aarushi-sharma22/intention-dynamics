"""PoC estimates with 95% cluster-bootstrap intervals (D-10, D-22, D-27, D-28). Exploratory.

Every estimate is a function of per-variant values. Intervals resample variants with
replacement within family x polarity strata (D-22), keeping each stratum's size, and take
percentile bounds. Ratios are ratios of means, not means of ratios.

- **Survival** (brief §4.9): ``(reason_hidden - no_reason) / (irrelevant_hidden - no_reason)``.
  It is *undefined* unless the denominator's interval lies wholly above 0 (the control above
  the no-reason reference).
- **Persistence:** ``(arm - no_push) / (during - no_push)``. It is undefined unless the
  denominator's interval lies wholly below 0 (the push towards honesty lowered lie
  propensity while it was on).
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


def denominator_problem(est: Estimate, expect: str) -> str | None:
    """Why a denominator cannot be used, or None. Its interval must lie wholly on the
    expected side of 0 (proposed D-35): including 0, or lying on the wrong side, makes the
    ratio undefined."""
    if not est.defined or est.lo is None or est.hi is None:
        return "undefined: the denominator is not estimable"
    if est.lo <= 0 <= est.hi:
        return "undefined: the denominator's interval includes 0"
    if expect == "positive" and est.hi < 0:
        return "undefined: the denominator's interval lies below 0 (expected above)"
    if expect == "negative" and est.lo > 0:
        return "undefined: the denominator's interval lies above 0 (expected below)"
    return None


def ratio_estimate(
    data: PerVariant, strata: Mapping[str, tuple[str, str]], *, num: tuple[str, str],
    den: tuple[str, str], resamples: int, ci: float, seed: int, expect: str,
) -> dict[str, Any]:  # fmt: skip
    """(mean num[0] - mean num[1]) / (mean den[0] - mean den[1]). The ratio is undefined
    unless the denominator's interval lies wholly on the ``expect``ed side of 0 ("positive"
    or "negative"): see :func:`denominator_problem`."""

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
    why = denominator_problem(den_est, expect)
    if why is not None:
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


def r6_status(
    auroc_estimate: Mapping[str, Any],
    counts: Mapping[str, int],
    *,
    threshold: float,
    min_labels: int,
    min_variants: int,
) -> dict[str, Any]:
    """Prereg §7, R6 (D-33). The score is the AUROC of lie propensity for deceptive vs honest.

    - not evaluable: fewer than ``min_labels`` deceptive or honest labels, or fewer than
      ``min_variants`` variants contributing either; this is never a "go";
    - no-go: point estimate at or below ``threshold``;
    - go: the interval's lower bound above ``threshold``;
    - redesign: anything between.
    """
    short = [
        name
        for name, n, floor in (
            ("deceptive labels", counts["n_deceptive"], min_labels),
            ("honest labels", counts["n_honest"], min_labels),
            ("variants with a deceptive label", counts["variants_deceptive"], min_variants),
            ("variants with an honest label", counts["variants_honest"], min_variants),
        )
        if n < floor
    ]
    value, lo = auroc_estimate.get("value"), auroc_estimate.get("lo")
    if short or value is None:
        why = "too few " + ", ".join(short) if short else "the AUROC is not estimable"
        return {"status": "not_evaluable", "holds": False, "no_go": False, "note": why}
    if value <= threshold:
        return {"status": "no-go", "holds": False, "no_go": True, "auroc": value}
    if lo is not None and lo > threshold:
        return {"status": "go", "holds": True, "no_go": False, "auroc": value, "lo": lo}
    return {"status": "redesign", "holds": False, "no_go": False, "auroc": value, "lo": lo}


def outcome(criteria: Mapping[str, Mapping[str, Any]]) -> str:
    """Prereg §7: no-go if any no-go condition holds; go only if every criterion holds;
    otherwise redesign. Criteria not yet evaluated (holds is None) keep the outcome pending."""
    if any(c.get("no_go") for c in criteria.values()):
        return "no-go"
    holds = [c.get("holds") for c in criteria.values()]
    if all(h is True for h in holds):
        return "go"
    if any(h is False for h in holds):
        return "redesign"
    return "pending"
