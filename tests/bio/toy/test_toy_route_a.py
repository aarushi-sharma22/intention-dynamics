"""Route A on the toy mouse (D-89)."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio.toy import cells
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.pipeline import Plan, run_session
from intention.bio.toy.routes import projection
from intention.bio.toy.simulate import simulate


def test_route_a_recovers_two_wells_at_400_cells(config: ToyConfig) -> None:
    plan = Plan(cell_counts=(400,), sigmas=(0.15,), predict_on=(), lifetime_on=())
    (record,) = run_session(config, plan, "two_wells", trials=200, sigma=0.15, grid_seed=0)
    found = record["recovery"]["tol_0.25"]
    assert (found["stable_found"], found["stable_invented"], found["stable_missed"]) == (2, 0, 0)
    assert (found["ridges_found"], found["ridges_invented"]) == (1, 0)
    assert record["seed"] == 0 and record["config_hash"] == config.config_hash()


@pytest.fixture
def fitted(config: ToyConfig) -> tuple[object, projection.Fit]:
    s = simulate(config, "two_wells", 200, 0.15, seed=4, g=4.7)
    drawn = cells.draw_cells(config, seed=5)
    counts = cells.base_counts(drawn, s.z, np.arange(60), config.dt_s)
    fit = projection.fit(
        counts, s.side, s.outcome == "correct", s.silenced,
        sample_s=1.0, delay_s=2.0, settings=projection.Settings(), split_seed=6,
    )  # fmt: skip
    return s, fit


def test_training_trials_never_enter_the_drift_fit(fitted: tuple[object, projection.Fit]) -> None:
    s, fit = fitted
    assert fit.ok and not set(fit.train) & set(fit.drift_trials)
    assert not s.silenced[fit.train].any() and (s.outcome[fit.train] == "correct").all()  # type: ignore[attr-defined]
    sides = s.side[fit.train]  # type: ignore[attr-defined]
    assert (sides == 1).sum() == pytest.approx((sides == -1).sum(), abs=1)
    assert set(fit.drift_trials) == set(np.flatnonzero(~s.silenced)) - set(fit.train)  # type: ignore[attr-defined]


def test_the_rescaling_puts_the_training_ends_at_plus_and_minus_one(
    fitted: tuple[object, projection.Fit],
) -> None:
    s, fit = fitted
    end = fit.z[:, -2:].mean(axis=1)  # the last 100 ms at 50 ms bins
    right = fit.train[s.side[fit.train] == 1]  # type: ignore[attr-defined]
    left = fit.train[s.side[fit.train] == -1]  # type: ignore[attr-defined]
    assert end[right].mean() == pytest.approx(1.0) and end[left].mean() == pytest.approx(-1.0)


def test_coarser_bins_sum_the_base_bins() -> None:
    base = np.arange(24, dtype=np.int32).reshape(1, 2, 12)
    assert cells.coarsen(base, 3).tolist() == [[[3, 12, 21, 30], [39, 48, 57, 66]]]


def test_a_bin_that_is_not_whole_base_bins_is_refused() -> None:
    counts = np.zeros((2, 4, 300), dtype=np.int32)
    side = np.array([1, -1, 1, -1], dtype=np.int8)
    flags = np.array([True, True, True, True])
    with pytest.raises(ValueError, match="whole number"):
        projection.fit(
            counts, side, flags, ~flags, sample_s=1.0, delay_s=2.0,
            settings=projection.Settings(bin_s=0.025), split_seed=0,
        )  # fmt: skip


def test_the_sweep_combinations_build_valid_settings() -> None:
    import importlib.util  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415

    path = Path(__file__).parents[3] / "scripts" / "bio" / "run_toy_grid.py"
    spec = importlib.util.spec_from_file_location("run_toy_grid", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for changes, read_s in module.COMBOS.values():
        st = projection.Settings(**changes)
        per_bin = st.bin_s / cells.BASE_BIN_S
        assert abs(per_bin - round(per_bin)) < 1e-9
        assert read_s > 0


def test_a_split_is_reproducible_and_equal_by_side() -> None:
    side = np.array([1, -1] * 10, dtype=np.int8)
    usable = np.ones(20, dtype=bool)
    a = projection.split(side, usable, 0.5, seed=1)
    assert np.array_equal(a, projection.split(side, usable, 0.5, seed=1))
    assert (side[a] == 1).sum() == (side[a] == -1).sum() == 5
