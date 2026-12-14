"""The refit of D-415 (`intention.bio.dynamics_eiv`): per-basin widths, the half-column phase,
the twins' states kept from D-399, the two estimators on a known straight drift, and the bars."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from intention.bio import dynamics as dyn
from intention.bio import dynamics_eiv as eiv
from intention.bio.toy.config import load_config
from intention.bio.toy.routes import projection

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import dynamics_planted_eiv as run_eiv


def test_each_basin_keeps_its_own_width_over_the_gap() -> None:
    assert np.allclose(eiv.widths([1.0, -1.0], [0.2], -1.5, 1.5, 2.0), [0.6, 0.4])
    assert np.allclose(eiv.widths([0.1], [], -1.0, 0.5, 2.0), [0.2])


def test_the_half_column_phase_is_the_population_vector_on_even_columns() -> None:
    cols = np.arange(16, dtype=np.float64) * 22.5
    act = np.random.default_rng(0).normal(size=(4, 5, 16))
    pv = np.rad2deg(np.angle((act * np.exp(1j * np.deg2rad(cols))).sum(-1)))
    assert np.allclose(dyn._wrap(eiv._phase(act, cols) - pv), 0.0, atol=1e-9)
    bump = np.exp(2.0 * (np.cos(np.deg2rad(40.0 - cols[[0, 3, 5, 9, 12]])) - 1.0))
    assert abs(float(eiv._phase(bump[None, :], cols[[0, 3, 5, 9, 12]])[0]) - 40.0) < 10.0


def test_the_refit_keeps_the_d399_twins_states() -> None:
    config = load_config()
    s = dyn.Setting("two", 100, 20, 0.5, 0.5)
    old, new = dyn.fit_twin(config, s, 11), eiv.fit_twin(config, s, 11, draws=2)
    assert old["switch"] == new["switch"]
    assert new["split_draws"] == 2
    assert {"split_fit", "split_test", "lagged_fit", "lagged_test"} <= set(new)


def test_split_and_lagged_remove_the_tilt_on_a_straight_drift() -> None:
    rng = np.random.default_rng(3)
    trials, bins, k, dt, noise = 300, 60, 1.0, 0.05, 0.3
    z = np.zeros((trials, bins))
    z[:, 0] = rng.normal(0, 0.6, trials)
    for t in range(1, bins):
        z[:, t] = z[:, t - 1] - k * z[:, t - 1] * dt + rng.normal(0, 0.3 * np.sqrt(dt), trials)
    xa, xb = (z + rng.normal(0, noise, z.shape) for _ in range(2))
    starts = np.arange(bins, dtype=np.float64) * dt
    window = np.ones(bins, dtype=bool)
    rows = np.arange(trials)
    go = bins * dt

    def slope(now: np.ndarray, step: np.ndarray) -> float:
        return float(np.polyfit(now, step / dt, 1)[0])

    now, step, _, _ = eiv._pairs(xa, xa, rows, window, {}, starts=starts, bin_s=dt, go=go)
    plain = slope(now, step)
    now, step, _, _ = eiv._pairs(xa, xb, rows, window, {}, starts=starts, bin_s=dt, go=go)
    split = slope(now, step)
    now, step, earlier, _ = eiv._pairs(
        xa, xa, rows, window, {}, starts=starts, bin_s=dt, go=go, lag=2
    )
    lagged = slope(eiv._predicted(now, earlier, projection.Settings()), step)
    assert plain < -3.0  # the tilt
    assert -1.0 < split < 0.0  # no tilt, flattened by the position's noise
    assert -1.6 < lagged < -0.6


def test_the_bars_read_the_registered_fit_and_the_mouse_decides() -> None:
    def row(
        kind: str, shape: str, right: int, ratios: list[float], n: int = 16
    ) -> dict[str, object]:
        if kind == "mouse":
            s: object = dyn.Setting(shape, 200, 60, 0.5, 0.5)
        else:
            s = dyn.FlySetting(shape, n, push=0.3)
        share = {"hits": right, "n": 1000, "share": right / 1000}
        fit = {"right_count_fit_half": share,
               "slope_ratio_per_basin": [{"median": r} for r in ratios]}  # fmt: skip
        return {"kind": kind, "setting": s.__dict__, "split": fit}

    rows = [row(k, "flat", 960, []) for k in ("mouse", "fly")]
    rows += [row(k, "two", 850, [1.2, 0.9]) for k in ("mouse", "fly")]
    rows += [row(k, "one", 990, [1.1]) for k in ("mouse", "fly")]
    got = run_eiv.bars(rows)
    assert got["passes"] and got["fly_condition"]["stretches"] == 16
    rows[1]["split"]["right_count_fit_half"]["share"] = 0.5  # type: ignore[index]
    got = run_eiv.bars(rows)
    assert got["passes"] and not got["fly"]["readable_at_base"]  # the fly does not decide
    rows += [row("fly", "flat", 990, [], 64), row("fly", "two", 900, [1.0, 1.0], 64)]
    assert run_eiv.bars(rows)["fly_condition"]["stretches"] == 64
    rows[0]["split"]["right_count_fit_half"]["share"] = 0.94  # type: ignore[index]
    got = run_eiv.bars(rows)
    assert not got["passes"] and not got["mouse"]["flat_called_flat"]["passes"]


def test_the_open_floor_has_no_walls_and_changes_no_other_shape() -> None:
    config = load_config()
    wide = dyn.Setting("flat", 40, 1, 0.0, 0.0, sigma=3.0)
    walled = dyn.simulate(config, wide, np.random.default_rng(3))
    free = dyn.simulate(config, wide, np.random.default_rng(3), open_floor=True)
    bound = dyn._config(config).z_bound
    assert np.abs(walled.z).max() <= bound + 1e-5 < np.abs(free.z).max()
    two = dyn.Setting("two", 40, 1, 0.5, 0.5)
    a = dyn.simulate(config, two, np.random.default_rng(4))
    b = dyn.simulate(config, two, np.random.default_rng(4), open_floor=True)
    assert np.array_equal(a.z, b.z)


def test_a_stable_point_needs_drift_excluding_zero_on_both_sides() -> None:
    centres = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    assert eiv.called([0.25], centres, np.array([0, 0, 1, -1, 0])) == [0.25]
    assert eiv.called([0.25], centres, np.array([0, 0, 1, 0, -1])) == []
    assert eiv.called([0.9], centres, np.array([-1, 0, 0, 0, 1]), period=None) == []
    ring = np.array([-150.0, -90.0, -30.0, 30.0, 90.0, 150.0])
    assert eiv.called([175.0], ring, np.array([-1, 0, 0, 0, 0, 1]), period=360.0) == [175.0]


def test_the_call_finds_two_wells_inside_the_region_and_none_on_a_flat_floor() -> None:
    assert eiv.CENTRAL == 1.2
    rng = np.random.default_rng(5)
    st = projection.Settings()
    trial = np.repeat(np.arange(200, dtype=np.int64), 200)
    x = rng.uniform(-1.4, 1.4, trial.size)

    def fitted(drift: np.ndarray, noise: float) -> dict[str, object]:
        step = drift * st.bin_s + rng.normal(0.0, noise, x.size)
        return eiv.curve([(x, step, trial)], st)

    two = fitted(-2.0 * (x**3 - x), 0.002)  # stable at -1 and +1, a ridge at 0
    assert len(two["stable"]) == 2  # type: ignore[arg-type]
    flat = [fitted(np.zeros_like(x), 0.05) for _ in range(5)]
    assert all(f["stable"] == [] for f in flat)
