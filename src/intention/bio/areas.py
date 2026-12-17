"""Whether a coordinate read from ALM with other areas predicts the lick better than ALM alone
(docs/bio/2026-12-17_map_areas_rules.md, D-449, D-450).

A session gives unit rates, trials x bins for each unit, and a coordinate is the shared rule of
`toy.routes.projection` on a set of units. The strength of a coordinate is the weight on the end
position in `forward_joint.lick_weights`. Its value for unlimited units follows from the strengths
with all units and with half of them, since the inverse of the strength falls in a straight line
with one over the number of units.
"""

from __future__ import annotations

import csv
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student

from intention.bio import forward_joint as fj
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]
Bools = npt.NDArray[np.bool_]
Ints = npt.NDArray[np.int64]
AREAS = ("striatum", "thalamus", "midbrain", "medulla")
#: The atlas names under each area in the Allen mouse brain ontology (graph 1).
NAMES_FILE = Path(__file__).parent / "data" / "ccf_areas.tsv"
MIN_UNITS, MIN_MICE, SPLITS, BAR = 40, 15, 20, 0.8
LINE = (0.9, 1.1)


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


def scatter(s: Rates, units: Ints, seed: int) -> float:
    """The variance within a side at the end of the wait, on training trials that did not set the
    axis: the axis from half of them and the variance on the other half, both ways round."""
    rows = np.flatnonzero(s.train)
    rng = np.random.default_rng(seed)
    first = np.zeros(s.side.size, dtype=bool)
    for sign in (1, -1):
        mine = rng.permutation(rows[s.side[rows] == sign])
        first[mine[: mine.size // 2]] = True
    total, count = 0.0, 0
    for half in (first, ~first):
        z = coordinate(s, units, rows[half[rows]])
        if z is None:
            return float("inf")
        late = z[:, -(z.shape[1] // 5) :].mean(axis=1)
        for sign in (1, -1):
            rest = rows[~half[rows] & (s.side[rows] == sign)]
            total += float(((late[rest] - late[rest].mean()) ** 2).sum())
            count += rest.size - 1
    return total / max(count, 1)


def parts(n: int, pieces: int, rng: np.random.Generator) -> list[Ints]:
    """``n`` units dealt at random into ``pieces`` sets of nearly equal size."""
    return [np.sort(p).astype(np.int64) for p in np.array_split(rng.permutation(n), pieces)]


def unlimited(full: float, half: float) -> float:
    """One over the strength at unlimited units, from the strengths with all units and with half."""
    return 2.0 / full - 1.0 / half


def foretold(half: float, quarter: float) -> float:
    """The strength with all units that the straight line gives from halves and quarters."""
    return 1.0 / (1.5 / half - 0.5 / quarter)


@dataclass(frozen=True)
class Pool:
    """Trials of every session: outcome, training mark, session and side, and mouse."""

    ok: Bools
    train: Bools
    cell: Ints
    mouse: Ints

    @classmethod
    def build(cls, sessions: list[Rates]) -> Pool:
        animals = sorted({s.animal for s in sessions})
        n = [s.side.size for s in sessions]
        return cls(
            np.concatenate([s.correct for s in sessions]),
            np.concatenate([s.train for s in sessions]),
            np.concatenate([2 * i + (s.side < 0) for i, s in enumerate(sessions)]).astype(np.int64),
            np.repeat([animals.index(s.animal) for s in sessions], n).astype(np.int64),
        )

    @property
    def mice(self) -> int:
        return int(self.mouse.max()) + 1

    def strength(self, y: Array, without: int = -1) -> float:
        """The end position's weight, with one mouse left out when ``without`` names it."""
        times = None if without < 0 else (self.mouse != without).astype(np.float64)
        return fj.lick_weights(y, self.ok, self.train, self.cell, times)[0]

    def mean_strength(self, ys: list[Array], without: int = -1) -> float:
        return float(np.mean([self.strength(y, without) for y in ys]))


def over_mice(stat: Callable[[int], Array], mice: int) -> tuple[Array, Array, Array]:
    """A statistic with its 95% interval from leaving out one mouse at a time. ``stat`` takes the
    mouse left out, or -1 for none."""
    full = stat(-1)
    left = np.array([stat(m) for m in range(mice)])
    se = np.sqrt((mice - 1) / mice * ((left - left.mean(axis=0)) ** 2).sum(axis=0))
    width = student.ppf(0.975, mice - 1) * se
    return full, full - width, full + width


def reading(a: tuple[float, float], b: tuple[float, float]) -> str:
    """The rules' reading from the intervals of A and B."""
    if a[0] > BAR:
        return "ALM already carries what the other areas carry"
    if a[1] >= BAR:
        return "not settled"
    if b[1] < BAR:
        return "the lick follows something that ALM and the other areas hold between them"
    if b[0] > BAR:
        return "the lick follows the other areas' coordinate, and ALM adds little to it"
    return "the other areas hold something that ALM lacks, and whether ALM adds to it is open"
