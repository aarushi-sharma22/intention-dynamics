"""Whether a coordinate read from ALM with other areas predicts the lick better than ALM alone
(docs/bio/2026-12-17_map_areas_rules.md, D-449, D-450).

A session gives unit rates, trials x bins for each unit, and a coordinate is the shared rule of
`toy.routes.projection` on a set of units. The readout is the linear slope of the lick on the end
position. A set of units is split at random into two halves, whose coordinates share the state and
not their units' noise, so the covariance between them stands for the state's variance
(docs/bio/2026-12-17_map_areas_split_half.md, D-451). The first version, at f692c55, carried each
strength to unlimited units along a straight line and failed its first gate.
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student

from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]
Bools = npt.NDArray[np.bool_]
Ints = npt.NDArray[np.int64]
AREAS = ("striatum", "thalamus", "midbrain", "medulla")
#: The atlas names under each area in the Allen mouse brain ontology (graph 1).
NAMES_FILE = Path(__file__).parent / "data" / "ccf_areas.tsv"
MIN_UNITS, MIN_MICE, SPLITS, BAR = 40, 15, 20, 0.25
MIN_TRAIN = 3
#: The moments of a session: ALM's shared variance and covariance with the lick, the other areas',
#: and the covariance of the two, each weighted for ALM's slope or for the other areas'.
MOMENTS = ("aa", "ay", "oo", "oy", "oa", "ao")


def area_names(path: Path = NAMES_FILE) -> dict[str, str]:
    """Each atlas name's area, one of ``AREAS``."""
    with path.open(encoding="utf-8") as fh:
        return {r["name"]: r["area"] for r in csv.DictReader(fh, delimiter="\t")}


@dataclass(frozen=True)
class Rates:
    """One session: ``rates`` units x trials x bins, the instructed side, the outcome, the training
    trials, and the bins of the coding window, the last 100 ms and the wait."""

    animal: str
    session: str
    rates: Array
    side: npt.NDArray[np.int8]
    correct: Bools
    train: Bools
    window: Bools
    end: Bools
    wait: Bools

    @property
    def toward(self) -> Array:
        return self.side[:, None].astype(np.float64)


def coordinate(s: Rates, units: Ints, train: Ints | None = None) -> Array | None:
    """The shared coordinate of a set of units over the wait, trials x bins, its axis and scale from
    the training trials or from ``train``. None when it has no axis."""
    rows = np.flatnonzero(s.train) if train is None else train
    got = projection._project(s.rates[units], s.side, rows, s.window, s.end)
    return None if isinstance(got, str) else got[1][:, s.wait]


def recorded(counts: npt.NDArray[np.uint16], present: Bools, bin_s: float) -> Array:
    """Rates from counts, units x trials x bins. Where a unit does not record, its rate is its mean
    in that bin over the trials it records, as for ALM's units."""
    rates: Array = counts.astype(np.float64) / bin_s
    for u in np.flatnonzero(~present.all(axis=1)):
        mine = present[u]
        rates[u, ~mine] = rates[u, mine].mean(axis=0) if mine.any() else 0.0
    return rates


def scatter(s: Rates, units: Ints, rng: np.random.Generator) -> float:
    """The variance within a side at the end of the wait, on training trials that did not set the
    axis: the axis from half of them and the variance on the other half, both ways round."""
    rows = np.flatnonzero(s.train)
    first = np.zeros(s.side.size, dtype=bool)
    for sign in (1, -1):
        mine = rng.permutation(rows[s.side[rows] == sign])
        first[mine[: mine.size // 2]] = True
    total = 0.0
    for half in (first, ~first):
        z = coordinate(s, units, rows[half[rows]])
        if z is None:
            return float("inf")
        rest = rows[~half[rows]]
        late = z[rest][:, -(z.shape[1] // 5) :].mean(axis=1)
        total += shared(late, late, (s.side[rest] < 0).astype(np.int64))
    return total / rows.size


def plain(s: Rates, alm: Ints, others: Ints, rng: np.random.Generator) -> Array | None:
    """The covariance with the lick and the variance of the end position as recorded, for ALM, the
    other areas and the joint coordinate of the approved rules. The joint one is the mean of the
    two, each by the inverse of its scatter on the training trials."""
    one, two = coordinate(s, alm), coordinate(s, others)
    if one is None or two is None:
        return None
    a, b = 1.0 / scatter(s, alm, rng), 1.0 / scatter(s, others, rng)
    left = ~s.train
    cell, lick = (s.side[left] < 0).astype(np.int64), s.correct[left].astype(np.float64)
    out = []
    for z in (one, two, (a * one + b * two) / (a + b)):
        late = (s.toward * z)[left][:, -(z.shape[1] // 5) :].mean(axis=1)
        spread = shared(late, late, cell)
        out += [left.sum() * shared(late, lick, cell) / spread, float(left.sum())]
    return np.array(out)


def parts(n: int, pieces: int, rng: np.random.Generator) -> list[Ints]:
    """``n`` units dealt at random into ``pieces`` sets of nearly equal size."""
    return [np.sort(p).astype(np.int64) for p in np.array_split(rng.permutation(n), pieces)]


def shared(a: Array, b: Array, cell: Ints) -> float:
    """The summed products of two quantities, each about its mean within its cell."""
    total = 0.0
    for k in np.unique(cell):
        mine = cell == k
        if mine.sum() > 2:
            total += float((a[mine] - a[mine].mean()) @ (b[mine] - b[mine].mean()))
    return total


def moments(s: Rates, alm: Ints, others: Ints | None, rng: np.random.Generator,
            splits: int = SPLITS) -> Array | None:  # fmt: skip
    """The session's moments, averaged over random splits, on the trials that did not train. With
    ``others`` None the ALM units are dealt afresh into two groups on every split, and one plays the
    other areas. None when a side has too few training trials or a half has no axis."""
    if min(int((s.train & (s.side == k)).sum()) for k in (1, -1)) < MIN_TRAIN:
        return None
    left = ~s.train
    cell, lick = (s.side[left] < 0).astype(np.int64), s.correct[left].astype(np.float64)
    fifth = int(s.wait.sum()) // 5

    def late(units: Ints) -> Array | None:
        z = coordinate(s, units)
        return None if z is None else (s.toward * z)[left][:, -fifth:].mean(axis=1)

    total = np.zeros(len(MOMENTS))
    for _ in range(splits):
        if others is None:
            halves = [late(alm[p]) for p in parts(alm.size, 4, rng)]
        else:
            halves = [late(u[p]) for u in (alm, others) for p in parts(u.size, 2, rng)]
        if any(h is None for h in halves):
            return None
        a1, a2, o1, o2 = (h for h in halves if h is not None)
        a, o = (a1 + a2) / 2.0, (o1 + o2) / 2.0
        wa, wo = (left.sum() / np.sqrt(shared(p, p, cell) * shared(q, q, cell))
                  for p, q in ((a1, a2), (o1, o2)))  # fmt: skip
        both = shared(a, o, cell)
        total += [
            wa * shared(a1, a2, cell),
            wa * shared(a, lick, cell),
            wo * shared(o1, o2, cell),
            wo * shared(o, lick, cell),
            wo * both,
            wa * both,
        ]
    return total / splits


def shares(m: Array) -> Array:
    """ALM's slope, the other areas' slope, S and T from summed moments."""
    aa, ay, oo, oy, oa, ao = m
    alm, others = ay / aa, oy / oo
    return np.array([alm, others, (oy - alm * oa) / oo / alm, (ay - others * ao) / aa / others])


@dataclass(frozen=True)
class Result:
    """The two slopes, S and T, each with its 95% interval over mice."""

    value: Array
    low: Array
    high: Array
    sessions: int
    mice: int

    @property
    def same(self) -> bool:
        """Gate 1: two groups of one area, each adding less than the bar to the other."""
        return bool(self.high[2] < BAR and self.high[3] < BAR)

    @property
    def reading(self) -> str:
        return reading((float(self.low[2]), float(self.high[2])), float(self.low[3]))


def over_mice(stat: Callable[[int], Array], mice: int) -> tuple[Array, Array, Array]:
    """A statistic with its 95% interval from leaving out one mouse at a time. ``stat`` takes the
    mouse left out, or -1 for none."""
    full = stat(-1)
    left = np.array([stat(m) for m in range(mice)])
    se = np.sqrt((mice - 1) / mice * ((left - left.mean(axis=0)) ** 2).sum(axis=0))
    width = student.ppf(0.975, mice - 1) * se
    return full, full - width, full + width


def pooled(rows: list[Array], animals: list[str]) -> Result:
    """Sessions' moments summed, with the interval from leaving out one mouse at a time."""
    m, names = np.array(rows), sorted(set(animals))
    who = np.array([names.index(a) for a in animals])
    got = over_mice(lambda out: shares(m[who != out].sum(axis=0)), len(names))
    return Result(*got, len(rows), len(names))


def reading(s: tuple[float, float], t_low: float) -> str:
    """The reading from the interval of S and the lower end of T's."""
    if s[1] < BAR:
        return "ALM already carries what the other areas carry"
    if s[0] <= 0.0:
        return "not settled"
    if t_low > 0.0:
        return "held between ALM and the other areas"
    return "the lick follows the other areas, and ALM adds little"
