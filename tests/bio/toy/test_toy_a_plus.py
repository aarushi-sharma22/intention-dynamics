"""A-plus: the drift estimate also pools the silenced trials' recovery phases, from
positions only (D-90)."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from intention.bio.toy import cells, laser
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.pipeline import fit_variant, silenced_halves
from intention.bio.toy.routes import projection
from intention.bio.toy.simulate import Session, simulate


@pytest.fixture
def setup(config: ToyConfig) -> tuple[Session, np.ndarray, list]:
    session = simulate(config, "two_wells", 120, 0.3, seed=7, g=4.7)
    counts = cells.base_counts(
        cells.draw_cells(config, seed=8), session.z, np.arange(60), config.dt_s
    )
    noise, _ = laser.noise_models(config)
    rows = np.flatnonzero(session.silenced)
    lights = laser.measured_lights("sinusoid", session.light, config, noise, [int(r) for r in rows])
    return session, counts, lights


def _fit(
    config: ToyConfig, session: Session, counts: np.ndarray, lights: list, route: str
) -> projection.Fit:
    return fit_variant(
        config, session, counts, lights, route=route, light_off="off_s",
        settings=projection.Settings(), split_seed=9,
    )  # fmt: skip


def _shuffled(session: Session, rows: np.ndarray, seed: int) -> Session:
    order = np.random.default_rng(seed).permutation(rows)
    outcome, lick = session.outcome.copy(), session.lick.copy()
    outcome[rows], lick[rows] = session.outcome[order], session.lick[order]
    return dataclasses.replace(session, outcome=outcome, lick=lick)


def test_a_plus_ignores_the_silenced_trials_outcomes(
    config: ToyConfig, setup: tuple[Session, np.ndarray, list]
) -> None:
    session, counts, lights = setup
    silenced = np.flatnonzero(session.silenced)
    shuffled = _shuffled(session, silenced, seed=1)
    assert not np.array_equal(shuffled.outcome[silenced], session.outcome[silenced])
    a = _fit(config, session, counts, lights, "A-plus")
    b = _fit(config, shuffled, counts, lights, "A-plus")
    assert a.ok and a.recovery_pairs > 0
    for name in ("centres", "drift", "noise", "pairs"):
        assert np.array_equal(getattr(a, name), getattr(b, name)), name
    assert (a.stable, a.ridges) == (b.stable, b.ridges)


def test_the_comparison_would_see_a_change_in_the_labels_route_a_reads(
    config: ToyConfig, setup: tuple[Session, np.ndarray, list]
) -> None:
    # Route A's training split reads which undisturbed trials were correct, so shuffling
    # those labels moves the fit. The test above is not vacuous.
    session, counts, lights = setup
    undisturbed = np.flatnonzero(~session.silenced)
    a = _fit(config, session, counts, lights, "A-plus")
    b = _fit(config, _shuffled(session, undisturbed, seed=2), counts, lights, "A-plus")
    assert not np.array_equal(a.drift, b.drift)


def test_recovery_pairs_run_from_light_off_to_the_go_cue(
    config: ToyConfig, setup: tuple[Session, np.ndarray, list]
) -> None:
    session, counts, lights = setup
    plain = _fit(config, session, counts, lights, "A")
    plus = _fit(config, session, counts, lights, "A-plus")
    assert plain.recovery_pairs == 0
    bin_s, go = 0.05, 3.0
    starts = np.arange(round(go / bin_s)) * bin_s
    expected = sum(
        max(int(np.sum(starts >= light["off_s"] - 1e-9)) - 1, 0)
        for light in lights
        if not isinstance(light, str)
    )
    assert plus.recovery_pairs == expected


def test_a_plus_reads_only_the_fit_half(
    config: ToyConfig, setup: tuple[Session, np.ndarray, list]
) -> None:
    session, counts, lights = setup
    halves = silenced_halves(session, seed=3)
    rows = np.flatnonzero(session.silenced).tolist()
    assert sorted(halves["fit"] + halves["score"]) == rows
    for s in (1, -1):
        mine = [r for r in rows if session.side[r] == s]
        assert len([r for r in halves["fit"] if session.side[r] == s]) == len(mine) // 2
    plus = fit_variant(
        config, session, counts, lights, route="A-plus", light_off="off_s",
        settings=projection.Settings(), split_seed=9, fit_rows=halves["fit"],
    )  # fmt: skip
    starts = np.arange(60) * 0.05
    expected = sum(
        max(int(np.sum(starts >= light["off_s"] - 1e-9)) - 1, 0)
        for row, light in zip(rows, lights, strict=True)
        if not isinstance(light, str) and row in halves["fit"]
    )
    assert plus.recovery_pairs == expected
    # Shuffling the score half's outcomes and licks leaves the fit untouched.
    shuffled = _shuffled(session, np.array(halves["score"]), seed=4)
    again = fit_variant(
        config, shuffled, counts, lights, route="A-plus", light_off="off_s",
        settings=projection.Settings(), split_seed=9, fit_rows=halves["fit"],
    )  # fmt: skip
    assert np.array_equal(plus.drift, again.drift)
