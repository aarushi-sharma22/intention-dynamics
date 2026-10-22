"""The landscapes: their ground truth follows from U."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio.toy import landscapes
from intention.bio.toy.config import ToyConfig

TIMES = {"two_wells_deepening": (0.0, 1.0, 2.0, 3.0)}


@pytest.mark.parametrize("name", landscapes.NAMES)
def test_the_stated_truth_is_the_truth_found_from_u(config: ToyConfig, name: str) -> None:
    land = landscapes.make(name, config)
    for t in TIMES.get(name, (0.0,)):
        stated, found = land.truth(t), landscapes.numeric_truth(land, t)
        assert found.stable == pytest.approx(stated.stable, abs=1e-4)
        assert found.ridges == pytest.approx(stated.ridges, abs=1e-4)
        assert found.wall_bowls == stated.wall_bowls
        assert len(found.neutral) == len(stated.neutral)
        for (a, b), (c, d) in zip(found.neutral, stated.neutral, strict=True):
            assert (a, b) == pytest.approx((c, d), abs=2e-4)


@pytest.mark.parametrize("name", landscapes.NAMES)
def test_the_drift_is_minus_the_slope_of_u(config: ToyConfig, name: str) -> None:
    land = landscapes.make(name, config)
    z = np.linspace(-1.4, 1.4, 2801)
    sides = (-1, 1) if name == "cue_driven" else (None,)  # its U depends on the side
    for t in TIMES.get(name, (0.0,)):
        for side in sides:
            slope = np.gradient(land.potential(z, t, side), z)
            # The line's U has a kink in its second derivative at +-0.8, where a central
            # difference on this grid is off by up to a quarter of a grid step.
            assert np.max(np.abs(land.drift(z, t, side) + slope)[1:-1]) < 5e-4


def test_the_brief_s_ground_truth(config: ToyConfig) -> None:
    two = landscapes.make("two_wells", config).truth()
    assert two.stable == pytest.approx((-1.0, 1.0)) and two.ridges == (0.0,)
    assert landscapes.make("single_well", config).truth().stable == (0.0,)
    assert landscapes.make("cue_driven", config).truth().stable == (-1.0, 1.0)  # one per side
    assert landscapes.make("cue_driven_walls", config).truth().stable == ()
    line = landscapes.make("line", config).truth()
    assert line.stable == () and line.ridges == () and line.neutral == ((-0.8, 0.8),)
    slope = landscapes.make("slope_barrier", config).truth()
    assert len(slope.ridges) == 1 and abs(slope.ridges[0]) < 0.1
    assert slope.wall_bowls == (1.5,)  # the favoured side drains into the wall


def test_the_deepening_landscape_deepens_over_the_delay(config: ToyConfig) -> None:
    land = landscapes.make("two_wells_deepening", config)
    assert [land.depth(t) for t in (0.0, 1.0, 2.0, 3.0)] == pytest.approx([0.3, 0.3, 0.65, 1.0])
    assert land.truth(1.0).stable[1] == pytest.approx(np.sqrt(0.3))
