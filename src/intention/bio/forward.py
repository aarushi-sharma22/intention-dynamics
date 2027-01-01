"""The forward model (docs/forward_model_spec.md on PR #252, D-436 item 2, D-437).

The state moves by dx = f(x) dt + s dW over a wait of length T. The task sets the form of f, and no
fit chooses it. Two options live on a line. The ring and the point forms live in a plane, with the
radius pulled to 1 and, for the point forms, the angle pulled to the nearest of n points. The report
is the option whose stable point the state is nearest to at the end of the wait. The reading noise r
belongs to the recording and never touches the report.

Every trial is instructed to option 0, at +1 on the line and at angle 0 in the plane, since the
forms treat all options alike. A push moves the state by a stated size at a stated time. A removal
leaves the outside share q of the state at the light's start, and the state then moves by noise
alone (the main version) or is held (the centre version) until the light ends.

The generator is counter-based and small enough to port, so the pitch page can draw the same numbers
from the same seed (D-438).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
#: The number of options of each form. The ring has none.
FORMS = {"two": 2, "ring": 0, "eight": 8, "four": 4}
TAIL_S = 0.4  # the window of the own-choice share (D-390)
STEP_S = 0.002
MASK = 0xFFFFFFFF


class Normals(Protocol):
    """A source of standard normal draws."""

    def draw(self, n: int) -> Array: ...


class Portable:
    """Standard normals from mulberry32, read as a counter, and the cosine half of Box-Muller.
    Draw j uses the uniforms 2j and 2j + 1, so any language gives the same stream."""

    def __init__(self, seed: int) -> None:
        self.seed, self.at = seed & MASK, 0

    def _uniform(self, first: int, n: int) -> Array:
        i = np.arange(first + 1, first + 1 + n, dtype=np.uint64)
        a = (np.uint64(self.seed) + i * np.uint64(0x6D2B79F5)) & np.uint64(MASK)
        t = ((a ^ (a >> np.uint64(15))) * (a | np.uint64(1))) & np.uint64(MASK)
        mixed = ((t ^ (t >> np.uint64(7))) * (t | np.uint64(61))) & np.uint64(MASK)
        t = ((t + mixed) & np.uint64(MASK)) ^ t
        out: Array = (t ^ (t >> np.uint64(14))).astype(float) / 4294967296.0
        return out

    def draw(self, n: int) -> Array:
        u = self._uniform(2 * self.at, 2 * n)
        self.at += n
        out: Array = np.sqrt(-2.0 * np.log(1.0 - u[::2])) * np.cos(2.0 * np.pi * u[1::2])
        return out


class Fast:
    """Standard normals from numpy, for the large runs."""

    def __init__(self, seed: int) -> None:
        self.rng = np.random.default_rng(seed)

    def draw(self, n: int) -> Array:
        return self.rng.standard_normal(n)


@dataclass(frozen=True)
class Params:
    """The wait's parameters: k per second, s per root second, T and the start's variance."""

    k: float
    s: float
    T: float
    v0: float = 0.0


@dataclass(frozen=True)
class Push:
    """A displacement at time ``at``: along the line toward the other option, or an angle in
    radians in the plane."""

    size: float
    at: float


@dataclass(frozen=True)
class Removal:
    """Light from ``on`` to ``off`` that leaves the share ``q``. ``sides`` is 1 or 2, and one side
    holds half of what both hold. ``held`` picks the centre version."""

    on: float
    off: float
    q: float = 0.0
    sides: int = 2
    held: bool = False

    @property
    def left(self) -> float:
        """The share of the state left standing."""
        return self.q if self.sides == 2 else self.q + (1.0 - self.q) / 2.0


@dataclass(frozen=True)
class Run:
    """One batch: the mean state at ``times``, and each trial's state at the end and its mean over
    the tail. States are trials x 1 on the line and trials x 2 in the plane."""

    form: str
    times: Array
    mean: Array
    end: Array
    tail: Array
    path: Array | None = None  # trials x times x dims, kept on request


def points(form: str) -> Array:
    """The stable points, option 0 first."""
    n = FORMS[form]
    if form == "two":
        return np.array([[1.0], [-1.0]])
    a = 2.0 * np.pi * np.arange(n) / n
    return np.column_stack([np.cos(a), np.sin(a)])


def drift(form: str, x: Array, k: float) -> Array:
    """f(x) for states x, trials x dims. The slope at every stable point is -k."""
    if form == "two":
        return 0.5 * k * (x - x**3)
    u = np.maximum(np.hypot(x[:, 0], x[:, 1]), 1e-12)
    out: Array = -k * (u - 1.0)[:, None] * x / u[:, None]
    n = FORMS[form]
    if n:
        along = -(k / n) * np.sin(n * np.arctan2(x[:, 1], x[:, 0]))
        out[:, 0] -= along * x[:, 1]
        out[:, 1] += along * x[:, 0]
    return out


def step_of(p: Params) -> tuple[float, int]:
    """The step, 2 ms or 0.01 / k whichever is shorter, fitted to a whole number in T."""
    longest = min(STEP_S, 0.01 / p.k) if p.k > 0 else STEP_S
    n = int(np.ceil(p.T / longest - 1e-9))
    return p.T / n, n


def simulate(
    form: str,
    p: Params,
    n: int,
    normals: Normals,
    *,
    push: Push | None = None,
    removal: Removal | None = None,
    every: int = 5,
    keep: bool = False,
) -> Run:
    """``n`` trials through the wait. The mean, and the path if kept, are read every ``every``
    steps."""
    dt, steps = step_of(p)
    dims = 1 if form == "two" else 2

    def noise() -> Array:
        return np.column_stack([normals.draw(n) for _ in range(dims)])

    x = points("two" if form == "two" else "four")[0] + np.sqrt(p.v0) * noise()
    push_at = round(push.at / dt) if push else -1
    on, off = (round(removal.on / dt), round(removal.off / dt)) if removal else (-1, -1)
    tail_from = steps - round(min(TAIL_S, p.T) / dt)
    tail = np.zeros_like(x)
    times, means, path = [], [], []
    for i in range(steps + 1):
        if push and i == push_at:
            x = _pushed(form, x, push.size)
        if removal and i == on:
            x = removal.left * x
        if i % every == 0 or i == steps:
            times.append(i * dt)
            means.append(x.mean(axis=0))
            if keep:
                path.append(x.copy())
        if i == steps:
            break
        dark = on <= i < off
        if not dark:
            x = x + drift(form, x, p.k) * dt
        step = p.s * np.sqrt(dt) * noise()
        if not (dark and removal and removal.held):
            x = x + step
        if i >= tail_from:
            tail += x
    tail /= steps - tail_from
    kept = np.stack(path, axis=1) if keep else None
    return Run(form, np.array(times), np.array(means), x, tail, kept)


def _pushed(form: str, x: Array, size: float) -> Array:
    if form == "two":
        return x - size
    c, s = np.cos(size), np.sin(size)
    return np.column_stack([c * x[:, 0] - s * x[:, 1], s * x[:, 0] + c * x[:, 1]])


def report(form: str, x: Array) -> npt.NDArray[np.int64]:
    """The option each state is nearest to, option 0 being the instructed one."""
    if form == "two":
        return (x[:, 0] < 0).astype(np.int64)
    n = FORMS[form]
    if not n:
        raise ValueError("the ring has no options, so it has no report")
    a = np.arctan2(x[:, 1], x[:, 0])
    return np.mod(np.round(a * n / (2.0 * np.pi)), n).astype(np.int64)


def correct_share(run: Run) -> float:
    return float((report(run.form, run.end) == 0).mean())


def drive_share(p0: float, p1: float, n: int) -> float:
    """The share of the choice above chance that the removal takes."""
    return (p0 - p1) / (p0 - 1.0 / n)


def own_choice(run: Run) -> tuple[float, int]:
    """On trials whose report differs from the instruction, the tail's mean along the line from the
    correct trials' mean at the instructed option, 0, to the same at the reported one, 1. Also the
    count of such trials."""
    said = report(run.form, run.end)
    good = said == 0
    wrong = ~good
    if not good.any() or not wrong.any():
        return float("nan"), int(wrong.sum())
    here = run.tail[good].mean(axis=0)
    if run.form == "two":
        there = np.repeat(-here[None, :], int(wrong.sum()), axis=0)
    else:
        a = 2.0 * np.pi * said[wrong] / FORMS[run.form]
        c, s = np.cos(a), np.sin(a)
        there = np.column_stack([c * here[0] - s * here[1], s * here[0] + c * here[1]])
    axis = there - here
    share = ((run.tail[wrong] - here) * axis).sum(axis=1) / (axis**2).sum(axis=1)
    return float(share.mean()), int(wrong.sum())


def _place(run: Run) -> Array:
    """The mean state as one number: the coordinate on the line, the angle in the plane."""
    if run.form == "two":
        return run.mean[:, 0]
    out: Array = np.unwrap(np.arctan2(run.mean[:, 1], run.mean[:, 0]))
    return out


def return_time(still: Run, pushed: Run, at: float) -> float:
    """The time from the push until the two batches' means are half as far apart as at the push.
    It is nan when that does not happen before the end of the wait."""
    first = int(np.searchsorted(still.times, at - 1e-9))
    gap = np.abs(_place(pushed) - _place(still))[first:]
    t = still.times[first:]
    below = np.flatnonzero(gap <= gap[0] / 2.0)
    if gap[0] == 0 or not below.size:
        return float("nan")
    j = int(below[0])
    part = (gap[j - 1] - gap[0] / 2.0) / (gap[j - 1] - gap[j])
    return float(t[j - 1] + part * (t[j] - t[j - 1]) - at)


def resistance(  # noqa: PLR0917
    form: str, p: Params, size: float, n: int, seed: int, times: Array | None = None
) -> list[dict[str, float]]:
    """1 less the share of the choice above chance that a push of one size takes, at ten times."""
    at = np.linspace(0.05, 0.95, 10) * p.T if times is None else times
    still = correct_share(simulate(form, p, n, Fast(seed)))
    out = []
    for t in at:
        got = correct_share(simulate(form, p, n, Fast(seed), push=Push(size, float(t))))
        out.append({"at": float(t), "resistance": 1.0 - drive_share(still, got, FORMS[form])})
    return out


def drive_curve(  # noqa: PLR0917
    form: str, p: Params, light: Removal, q: Array, n: int, seed: int
) -> dict[str, Any]:
    """The drive share over the outside share ``q``, for the light's sides and version."""
    still = correct_share(simulate(form, p, n, Fast(seed)))
    shares = []
    for v in q:
        lit = Removal(light.on, light.off, float(v), light.sides, light.held)
        got = correct_share(simulate(form, p, n, Fast(seed + 1), removal=lit))
        shares.append(drive_share(still, got, FORMS[form]))
    return {"q": q.tolist(), "drive_share": shares, "undisturbed": still}


def readouts(  # noqa: PLR0917
    form: str, p: Params, n: int, seed: int, push: Push | None, removal: Removal | None
) -> dict[str, float]:
    """The pitch page's live numbers, from the portable generator (D-438)."""
    still = simulate(form, p, n, Portable(seed))
    out = {"trials": float(n)}
    if FORMS[form]:
        out["correct"] = correct_share(still)
        out["own_choice"], wrong = own_choice(still)
        out["wrong"] = float(wrong)
    if push:
        moved = simulate(form, p, n, Portable(seed), push=push)
        out["return_over_T"] = return_time(still, moved, push.at) / p.T
        if FORMS[form]:
            out["correct_pushed"] = correct_share(moved)
    if removal and FORMS[form]:
        lit = simulate(form, p, n, Portable(seed), removal=removal)
        out["correct_removed"] = correct_share(lit)
        out["drive_share"] = drive_share(out["correct"], out["correct_removed"], FORMS[form])
    return out
