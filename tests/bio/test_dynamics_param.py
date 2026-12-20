"""D-421's parametric drift models: the grid filter against the exact Kalman filter, and each
model recovered from sequences planted with it."""

from __future__ import annotations

import numpy as np

from intention.bio import dynamics_param as dp

DT = 0.05


def _kalman(ys: np.ndarray, a: float, b: float, q: float, r: float) -> np.ndarray:
    """Exact log likelihood of readings after the first given the first, for x' = a x + b +
    noise of variance q, read with noise of variance r, from a flat start."""
    out = np.zeros(ys.shape[0])
    for i, y in enumerate(ys):
        m, v = y[0], r  # a flat start updated by the first reading
        for t in range(1, y.size):
            m, v = a * m + b, a * a * v + q
            s = v + r
            out[i] += -0.5 * (np.log(2 * np.pi * s) + (y[t] - m) ** 2 / s)
            gain = v / s
            m, v = m + gain * (y[t] - m), (1 - gain) * v
    return out


def _simulate(rng: np.random.Generator, model: str, p: dict[str, float], *, n: int, m: int,
              space: dp.Space) -> np.ndarray:  # fmt: skip
    x = rng.uniform(-1.2, 1.2, n) if space.period is None else rng.uniform(-180, 180, n)
    ys = np.empty((n, m))
    for t in range(m):
        if space.period is None:
            ys[:, t] = x + rng.normal(0, np.sqrt(p["r"]), n)
        else:
            ys[:, t] = dp._wrap(x + np.rad2deg(rng.vonmises(0, 1 / p["r"], n)), 360.0)
        x = x + dp.drift(model, p, x, space) * space.dt
        x = x + rng.normal(0, p["sigma"] * np.sqrt(space.dt), n)
        x = dp._wrap(x, space.period)
    return ys


def test_the_grid_filter_matches_the_kalman_filter_on_a_walk_and_a_well() -> None:
    space = dp.mouse_space(DT)
    rng = np.random.default_rng(0)
    q_floor = space.step**2 / 4
    walk = {"sigma": 0.6, "r": 0.04}
    ys = _simulate(rng, "flat", walk, n=30, m=25, space=space)
    exact = _kalman(ys, 1.0, 0.0, walk["sigma"] ** 2 * DT + q_floor, walk["r"])
    assert np.allclose(dp.loglik("flat", walk, list(ys), space), exact, atol=0.05)
    well = {"k": 2.0, "c": 0.2, "sigma": 0.6, "r": 0.04}
    ys = _simulate(rng, "one", well, n=30, m=25, space=space)
    a, b = 1 - well["k"] * DT, well["k"] * well["c"] * DT
    exact = _kalman(ys, a, b, well["sigma"] ** 2 * DT + q_floor, well["r"])
    assert np.allclose(dp.loglik("one", well, list(ys), space), exact, atol=0.05)


def test_each_planted_mouse_shape_is_called_as_itself() -> None:
    space = dp.mouse_space(DT)
    rng = np.random.default_rng(1)
    planted = {"flat": {"sigma": 0.5, "r": 0.05},
               "one": {"k": 3.0, "c": 0.0, "sigma": 0.5, "r": 0.05},
               "two": {"k": 4.0, "a": 1.0, "sigma": 0.5, "r": 0.05}}  # fmt: skip
    for model, p in planted.items():
        ys = _simulate(rng, model, p, n=240, m=30, space=space)
        got = dp.compare(list(ys[::2]), list(ys[1::2]), space)
        assert got["call"] == model, (model, got["call"])
        if model != "flat":
            assert 0.5 < -got["fits"][model]["slope"] / p["k"] < 2.0


def test_a_planted_fly_well_is_called_one_and_its_place_found() -> None:
    space = dp.fly_space(0.2)
    rng = np.random.default_rng(2)
    p = {"k": 0.5, "c": 40.0, "sigma": 20.0, "r": 0.05}
    ys = _simulate(rng, "one", p, n=80, m=100, space=space)
    got = dp.compare(list(ys[::2]), list(ys[1::2]), space)
    assert got["call"] == "one"
    assert abs(dp._wrap(got["fits"]["one"]["stable"][0] - 40.0, 360.0)) < 15.0


def test_the_pooled_fit_finds_each_sessions_gain() -> None:
    space = dp.mouse_space(DT)
    rng = np.random.default_rng(3)
    p = {"k": 3.0, "c": 0.0, "sigma": 0.5, "r": 0.05}
    sessions = []
    for gain in (0.7, 1.0, 1.4):
        ys = _simulate(rng, "one", p, n=60, m=30, space=space)
        sessions.append(list(ys * gain))
    got = dp.fit_pooled("one", sessions, space)
    found = [s["g"] for s in got["sessions"]]
    assert found[0] < found[1] < found[2]
    assert abs(found[2] / found[0] - 2.0) < 0.4


def test_sequences_of_different_lengths_give_the_same_likelihood_in_any_order() -> None:
    space = dp.mouse_space(DT)
    rng = np.random.default_rng(4)
    p = {"k": 2.0, "c": 0.0, "sigma": 0.5, "r": 0.05}
    ys = _simulate(rng, "one", p, n=9, m=20, space=space)
    seqs = [ys[i, : 5 + 2 * i] for i in range(9)]
    alone = np.array([dp.loglik("one", p, [s], space)[0] for s in seqs])
    together = dp.loglik("one", p, dp.batch(seqs, size=4), space)
    assert np.allclose(alone, together)


def test_a_moments_goal_is_the_last_bout_ended_before_it_and_open_loop_is_left_out() -> None:
    import sys  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
    import dynamics_fit_param as fp  # noqa: PLC0415

    t = np.arange(0.1, 30.0, 0.2)
    r = {"t": t, "readable": np.ones(t.size, dtype=bool), "columns": np.ones((t.size, 16)),
         "walking_frames": t < 25.0}  # fmt: skip
    bouts = [{"start_s": 0.0, "end_s": 10.0, "goal_bar_deg": 5.0},
             {"start_s": 10.0, "end_s": 20.0, "goal_bar_deg": float("nan")},
             {"start_s": 20.0, "end_s": 30.0, "goal_bar_deg": 7.0}]  # fmt: skip
    got = fp.moments(r, bouts, [{"onset": 12.0}], walking=False, jump_s=2.0)
    goals = {float(got["goal"][g[0]]) for g in got["runs"]}
    assert goals == {5.0}  # 10 to 20 s takes bout 0's goal, 20 s on takes bout 1's, which has none
    first = {round(float(t[g[0]]), 1) for g in got["runs"]}
    assert first == {10.1, 14.1}  # the jump's open loop, 12 to 14 s, cuts the run
    assert got["excluded"] == {"no bout before": 50, "bout before has no goal": 50}
    walking = fp.moments(r, bouts, [], walking=True, jump_s=2.0)
    assert walking["closed_loop_readable"] == int((t < 25.0).sum())
