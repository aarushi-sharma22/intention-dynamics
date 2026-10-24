"""The light's push under variant A, set from what the papers report the mice did (#145).

Each target is a behavioural number a paper states for silencing during the delay, quoted with
its figure or page in the trap ledger. A paper that states no number for a site gives no target
for it, and nothing is filled. On bilateral trials the push is a pull toward zero, since Li 2016
reports that bilateral silencing biased the mice inconsistently. On one-sided trials it is a
constant force toward the lick on the silenced side, the ipsilateral bias Li 2016 reports, with
the same strength for either hemisphere, since no paper states the hemispheres apart.

A target is the percent correct on that site's trials, pooled over both sides as the papers pool
them. Where the paper states the control beside it, the target is the fall from control,
applied to the toy's own undisturbed trials, and otherwise the percent correct itself. The
strength is found by bisection on the toy's two_wells under A, on every twin's own trials, sigma
and light, reading only the side the ball ends on.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin


@dataclass(frozen=True)
class Target:
    """One paper's stated outcome for one kind of silencing."""

    paper: str
    sites: str  # "both" or "one side"
    correct: float  # percent correct under silencing
    control: float | None  # percent correct on control trials, when the paper states it
    ledger: str  # the trap ledger entry that quotes it


def behaviour(
    twins: Sequence[Twin],
    landscape: Landscape,
    config: ToyConfig,
    push: ss.Push | None,
    *,
    timing: Callable[[Twin], ss.Timing] = ss.chen_timing,
    sites: Callable[[Twin], dict[str, int]] | None = None,
) -> dict[str, Any]:
    """The share of correct trials, from the side the ball ends on, pooled over the twins: on
    undisturbed trials, on each site's trials, and on one-sided trials by whether the trial's
    side is ipsilateral or contralateral to the silenced hemisphere."""
    tally: dict[str, list[int]] = {}

    def add(name: str, hits: np.ndarray) -> None:
        row = tally.setdefault(name, [0, 0])
        row[0] += int(hits.sum())
        row[1] += int(hits.size)

    for twin in twins:
        side, site = ss.layout(twin, ss.seed_of(twin.session, "layout"),
                               None if sites is None else sites(twin))  # fmt: skip
        z = ss.ball(landscape, timing(twin), side, site, twin.sigma, push=push,
                    seed=ss.seed_of(twin.session, "ball"), config=config)  # fmt: skip
        correct = np.where(z[:, -1] >= 0, 1, -1) == side
        add("control", correct[site == 0])
        for name, code in ss.SITE_CODES.items():
            add(name, correct[site == code])
        one = (site == ss.SITE_CODES["left"]) | (site == ss.SITE_CODES["right"])
        ipsi = ((site == ss.SITE_CODES["left"]) & (side == -1)) | (
            (site == ss.SITE_CODES["right"]) & (side == 1)
        )
        add("one side", correct[one])
        add("ipsilateral", correct[one & ipsi])
        add("contralateral", correct[one & ~ipsi])
    return {k: {"correct": 100.0 * h / n if n else None, "trials": n} for k, (h, n) in
            tally.items()}  # fmt: skip


def _bisect(read: Callable[[float], float], goal: float, high: float, steps: int = 30) -> float:
    """The strength whose reading, falling as strength rises, comes nearest ``goal``."""
    lo, hi = 0.0, high
    for _ in range(steps):
        mid = (lo + hi) / 2
        if read(mid) > goal:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def fit(
    twins: Sequence[Twin],
    landscape: Landscape,
    config: ToyConfig,
    *,
    both: Target | None,
    one_side: Target | None,
    timing: Callable[[Twin], ss.Timing] = ss.chen_timing,
    sites: Callable[[Twin], dict[str, int]] | None = None,
) -> tuple[ss.Push, dict[str, Any]]:
    """The push whose two_wells under A reproduces each target, and what the fit reached. A site
    without a target is not pushed."""
    record: dict[str, Any] = {}
    collapse = 0.0
    plain = behaviour(twins, landscape, config, None, timing=timing, sites=sites)
    control = plain["control"]["correct"]
    record["control"] = control
    if both is not None:
        goal = both.correct if both.control is None else control - (both.control - both.correct)

        def bilateral(g: float) -> float:
            push = ss.Push(collapse={"left": 0.0, "right": 0.0, "both": g})
            out = behaviour(twins, landscape, config, push, timing=timing, sites=sites)
            return float(out["both"]["correct"])

        collapse = _bisect(bilateral, goal, high=200.0)
        record["both"] = {"target": goal, "g": collapse, "reached": bilateral(collapse),
                          "paper": both.paper, "ledger": both.ledger}  # fmt: skip
    force = 0.0
    if one_side is not None:
        goal = (
            one_side.correct
            if one_side.control is None
            else control - (one_side.control - one_side.correct)
        )

        def unilateral(f: float) -> float:
            push = ss.Push(collapse={"left": 0.0, "right": 0.0, "both": collapse},
                           force={"left": -f, "right": f, "both": 0.0})  # fmt: skip
            out = behaviour(twins, landscape, config, push, timing=timing, sites=sites)
            return float(out["one side"]["correct"])

        force = _bisect(unilateral, goal, high=50.0)
        record["one side"] = {"target": goal, "f": force, "reached": unilateral(force),
                              "paper": one_side.paper, "ledger": one_side.ledger}  # fmt: skip
    push = ss.Push(collapse={"left": 0.0, "right": 0.0, "both": collapse},
                   force={"left": -force, "right": force, "both": 0.0})  # fmt: skip
    return push, record
