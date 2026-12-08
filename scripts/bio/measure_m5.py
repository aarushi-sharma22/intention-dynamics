"""M5, the excess-variability ratio (`prereg/bio_measure_m5.md`): the estimator.

For each animal, the variance of a held state's change at every lag k, pooled over pairs of reads
inside its held stretches, V(k). The multi-lag line over the short lags 1 to 4 gives 2R and sigma
squared as its intercept and slope, and the ratio at lag k is V(k) over the line extrapolated there,
E = V(k) / (2R + sigma^2 k dt). Near 1 is free diffusion, below 1 confinement, above 1 excess
wandering, a variance growing faster than the lag as a persistent drift gives. Changes made of
sudden jumps at random times grow the variance linearly, so the short-lag line absorbs them and E
cannot see them. The dataset's value at each lag is the median over animals, and its interval comes
from resampling animals, with each animal's stretches resampled within it by Poisson weights.

The second quantity is the kurtosis of the change at the primary lag, per animal, its dataset value
the median over animals and its interval over resampled animals. Gaussian diffusion and read noise
give 3, and jumps give more.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
LINE_LAGS = (1, 2, 3, 4)


@dataclass(frozen=True)
class Sums:
    """One animal's per-stretch sums at lags 1 to K: counts, sums and sums of squares of the
    change, each (stretches, K)."""

    n: Array
    s1: Array
    s2: Array
    s3: Array
    s4: Array


def stretch_sums(stretches: list[Array], max_lag: int, circular: bool) -> Sums:
    """Per-stretch pair counts and sums at lags 1 to ``max_lag``. Unreadable reads are NaN, and a
    ring state's change is wrapped to +-180 degrees."""
    n = np.zeros((len(stretches), max_lag))
    s1, s2, s3, s4 = (np.zeros_like(n) for _ in range(4))
    for i, x in enumerate(stretches):
        for k in range(1, min(max_lag, len(x) - 1) + 1):
            d = x[k:] - x[:-k]
            if circular:
                d = (d + 180.0) % 360.0 - 180.0
            ok = ~np.isnan(d)
            n[i, k - 1] = ok.sum()
            s1[i, k - 1] = d[ok].sum()
            s2[i, k - 1] = (d[ok] ** 2).sum()
            s3[i, k - 1] = (d[ok] ** 3).sum()
            s4[i, k - 1] = (d[ok] ** 4).sum()
    return Sums(n, s1, s2, s3, s4)


def ratio(n: Array, s1: Array, s2: Array, dt: float) -> Array:
    """E at every lag from pooled sums, (..., K), the line fitted over lags 1 to 4."""
    with np.errstate(invalid="ignore", divide="ignore"):
        v = s2 / n - (s1 / n) ** 2
    k = np.arange(1, v.shape[-1] + 1) * dt
    x = k[: len(LINE_LAGS)]
    y = v[..., : len(LINE_LAGS)]
    xm, ym = x.mean(), y.mean(axis=-1, keepdims=True)
    slope = ((x - xm) * (y - ym)).sum(axis=-1, keepdims=True) / ((x - xm) ** 2).sum()
    intercept = ym - slope * xm
    out: Array = v / (intercept + slope * k)
    return out


def dataset_ratio(animals: list[Sums], dt: float) -> tuple[Array, Array]:
    """The median over animals of E at every lag, and each lag's least pair count over animals."""
    per = np.array([ratio(a.n.sum(0), a.s1.sum(0), a.s2.sum(0), dt) for a in animals])
    pairs = np.array([a.n.sum(0) for a in animals]).min(axis=0)
    out: Array = np.median(per, axis=0)
    return out, pairs


def interval(animals: list[Sums], dt: float, rng: np.random.Generator, resamples: int = 1000
             ) -> Array:  # fmt: skip
    """The 2.5th and 97.5th percentiles of the dataset's E at every lag, (2, K), over resamples of
    animals with each animal's stretches given Poisson weights."""
    per = []
    for a in animals:
        w = rng.poisson(1.0, size=(resamples, a.n.shape[0])).astype(float)
        per.append(ratio(w @ a.n, w @ a.s1, w @ a.s2, dt))
    e = np.stack(per)  # (animals, resamples, K)
    pick = rng.integers(len(animals), size=(resamples, len(animals)))
    draws = e[pick, np.arange(resamples)[:, None], :]  # (resamples, animals, K)
    med = np.nanmedian(draws, axis=1)
    out: Array = np.nanpercentile(med, [2.5, 97.5], axis=0)
    return out


def kurtosis(a: Sums) -> Array:
    """One animal's kurtosis of the change at every lag, its stretches pooled."""
    n = a.n.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        m1, m2, m3, m4 = (x.sum(0) / n for x in (a.s1, a.s2, a.s3, a.s4))
        var = m2 - m1**2
        c4 = m4 - 4 * m1 * m3 + 6 * m1**2 * m2 - 3 * m1**4
        out: Array = c4 / var**2
    return out


def dataset_kurtosis(animals: list[Sums], rng: np.random.Generator, resamples: int = 1000
                     ) -> tuple[Array, Array]:  # fmt: skip
    """The median over animals of the kurtosis at every lag, and its 2.5th and 97.5th
    percentiles over resamples of animals, (2, K)."""
    per = np.array([kurtosis(a) for a in animals])
    pick = rng.integers(len(animals), size=(resamples, len(animals)))
    med = np.nanmedian(per[pick], axis=1)
    out: Array = np.nanmedian(per, axis=0)
    return out, np.nanpercentile(med, [2.5, 97.5], axis=0)
