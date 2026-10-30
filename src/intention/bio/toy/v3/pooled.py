"""The pooled tests' statistics, as the v3 design states them (D-199 to D-201), for the toy.

Endpoints are normalised so that a session's undisturbed correct right median is 1 and its left
median 0. A2 is Inagaki 2019's comparison of the share of endpoints in a bin about 0.5 with the
mean share in bins about 0 and 1, with p the share of hierarchical bootstrap iterations, sessions
and then trials, in which the middle is the higher. C1's recovery is the silenced endpoints'
median less the undisturbed drift trials', per site and instructed side, and its flip share the
share of silenced endpoints on the other side of 0.5 from the instructed side. B2 is the share of
error trials whose endpoint lies on the lick's side. Intervals are 95% over 1,000 resamples of
sessions. The same statistics read Chen's development data in `scripts/bio/chen_v3_development.py`.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
RESAMPLES = 1000
CENTRES = (0.0, 0.5, 1.0)


def proportions(x: Array, width: float) -> list[float]:
    return [float(np.mean(np.abs(x - c) < width / 2)) for c in CENTRES]


def inagaki_test(groups: Sequence[Array], width: float, seed: int) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    zero, middle, one = proportions(np.concatenate(groups), width)
    higher = 0
    for _ in range(RESAMPLES):
        picks = rng.integers(0, len(groups), size=len(groups))
        draw = np.concatenate([groups[i][rng.integers(0, groups[i].size, groups[i].size)]
                               for i in picks])  # fmt: skip
        z, m, o = proportions(draw, width)
        higher += int(m > (z + o) / 2)
    return {"zero": zero, "middle": middle, "one": one, "p": higher / RESAMPLES}


def by_sessions(
    groups: Sequence[Array], stat: Callable[[Array], float], seed: int
) -> tuple[float, list[float]]:
    rng = np.random.default_rng(seed)
    value = float(stat(np.concatenate(groups)))
    boot = [
        float(stat(np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])))
        for _ in range(RESAMPLES)
    ]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return value, [float(lo), float(hi)]


def median_shift(
    sil: Sequence[Array], und: Sequence[Array], seed: int
) -> tuple[float, list[float]]:
    """The silenced endpoints' pooled median less the undisturbed ones', sessions paired."""
    rng = np.random.default_rng(seed)
    pairs = [(s, u) for s, u in zip(sil, und, strict=True) if s.size and u.size]
    value = float(np.median(np.concatenate([s for s, _ in pairs]))
                  - np.median(np.concatenate([u for _, u in pairs])))  # fmt: skip
    boot = []
    for _ in range(RESAMPLES):
        pick = rng.integers(0, len(pairs), len(pairs))
        boot.append(float(np.median(np.concatenate([pairs[i][0] for i in pick]))
                          - np.median(np.concatenate([pairs[i][1] for i in pick]))))  # fmt: skip
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return value, [float(lo), float(hi)]


def middle_share(x: Array) -> float:
    return float(np.mean((x > 0.25) & (x < 0.75)))


def _gauss(x: Array, mu: float, sd: float) -> Array:
    out: Array = -0.5 * ((x - mu) / sd) ** 2 - np.log(sd * np.sqrt(2 * np.pi))
    return out


def mixture_lr(
    x: Array, sd_left: float, sd_right: float, sd_one: float, free_width: bool = False
) -> float:
    """D-208: the log-likelihood of ``x`` under a mixture of two Gaussians fixed at 0 and 1, the
    undisturbed left and right endpoints, with widths ``sd_left`` and ``sd_right`` and a free
    weight, less that under one Gaussian of width ``sd_one`` at a free location, each model
    with one free parameter. With ``free_width`` the one component's width is free too, and the
    difference gains one unit for its extra parameter, as Akaike's criterion counts it (D-209)."""
    from scipy.optimize import minimize_scalar  # noqa: PLC0415

    a, b = _gauss(x, 0.0, sd_left), _gauss(x, 1.0, sd_right)

    def neg(w: float) -> float:
        return -float(np.sum(np.logaddexp(np.log(max(w, 1e-12)) + b,
                                          np.log(max(1 - w, 1e-12)) + a)))  # fmt: skip

    mix = -minimize_scalar(neg, bounds=(0.0, 1.0), method="bounded").fun
    if free_width:
        width = max(float(np.std(x)), 1e-6)
        return float(mix - float(np.sum(_gauss(x, float(np.mean(x)), width))) + 1.0)
    one = float(np.sum(_gauss(x, float(np.mean(x)), sd_one)))
    return float(mix - one)


def summed(terms: Array, seed: int) -> tuple[float, list[float]]:
    """A sum of per-session terms with its 95% interval over 1,000 resamples of sessions."""
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, terms.size, size=(RESAMPLES, terms.size))
    lo, hi = np.percentile(terms[draws].sum(axis=1), [2.5, 97.5])
    return float(terms.sum()), [float(lo), float(hi)]
