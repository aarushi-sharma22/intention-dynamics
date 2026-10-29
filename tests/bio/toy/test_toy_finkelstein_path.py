"""Tests of the Finkelstein toy twins' path test, the four engine forms (D-179, #202)."""

from __future__ import annotations

import numpy as np

from intention.bio.toy.routes import filtered, tuned
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp


def test_each_form_packs_and_unpacks_its_own_parameters() -> None:
    beta = np.linspace(1.0, -1.0, fp.COEFFICIENTS)
    for form in fp.FORMS:
        p = fp.Params(
            beta,
            0.4 if form in ("depth", "both") else 0.0,
            (3.0, 1.0) if form in ("gate", "both") else (2.0, 2.0),
        )
        x = fp.pack(form, p)
        assert x.size == fp.size(form)
        q = fp.unpack(form, x)
        np.testing.assert_allclose(q.beta, beta)
        assert q.log_ratio == p.log_ratio and q.gain == p.gain
    assert [fp.size(f) for f in fp.FORMS] == [11, 12, 12, 13]


def test_the_depth_scale_averages_one_and_the_push_falls_on_its_pulse_steps_only() -> None:
    p = fp.Params(np.zeros(fp.COEFFICIENTS), float(np.log(3.0)), (3.0, 1.0))
    scale, tau = fp.steps(p, 41)
    start, end = 2.0 / 4.0, 6.0 / 4.0
    np.testing.assert_allclose(scale, start + (end - start) * tau / fk.DELAY_S)
    assert tau[0] == fp.BIN_S and abs(tau[-1] - fk.DELAY_S) < 1e-12
    early_full = fp.pulse_force(p, tau, 1)
    late_mini = fp.pulse_force(p, tau, 4)
    on = np.flatnonzero(early_full)
    assert tau[on[0]] == fk.ONSETS["early"] and on.size == round(fk.PULSE_S / fp.BIN_S)
    middle = fk.ONSETS["early"] + fk.PULSE_S / 2
    assert np.allclose(early_full[on], 3.0 + (1.0 - 3.0) * middle / fk.DELAY_S)
    middle = fk.ONSETS["late"] + fk.PULSE_S / 2
    assert np.allclose(
        late_mini[late_mini != 0], fk.MINI * (3.0 + (1.0 - 3.0) * middle / fk.DELAY_S)
    )
    assert not fp.pulse_force(p, tau, 0).any()


def test_the_forward_pass_with_one_step_throughout_is_the_v2_filters() -> None:
    rng = np.random.default_rng(0)
    grid = np.linspace(-2.0, 2.0, 41)
    step = tuned.transition(grid, -1.5 * grid, np.full(grid.size, 0.8), fp.BIN_S)
    loglik = rng.normal(size=(5, 9, grid.size)).astype(np.float32)
    np.testing.assert_allclose(
        fp.forward(loglik, [step] * 8), filtered.forward(loglik, step), rtol=1e-10
    )


def test_a_static_form_with_the_push_off_scores_as_its_spline_does_in_the_v2_filter() -> None:
    rng = np.random.default_rng(1)
    grid = np.linspace(-2.0, 2.0, 41)
    emissions = rng.normal(size=(6, 10, grid.size)).astype(np.float32)
    code = np.array([0, 0, 1, 2, 3, 4], dtype=np.int8)
    session = fp.Session("s", grid, 0.7, (emissions, code), (emissions, code), {})
    beta = np.linspace(2.0, -2.0, fp.COEFFICIENTS)
    x = fp.pack("neither", fp.Params(beta, 0.0, (0.0, 0.0)))
    got = fp.log_likelihood("neither", x, session, "fit", lo=-1.5, hi=1.5)
    model = filtered.spline_model(beta, -1.5, 1.5)
    want = filtered.log_likelihood(model, filtered.Trials("s", grid, 0.7, [(emissions, code)]))
    assert abs(got - want) < 1e-8 * abs(want)


def test_a_downward_grid_is_reversed_with_its_emissions_and_scores_the_same() -> None:
    rng = np.random.default_rng(2)
    grid = np.linspace(-2.0, 2.0, 41)
    emissions = rng.normal(size=(4, 8, grid.size)).astype(np.float32)
    code = np.zeros(4, dtype=np.int8)
    down, flipped = grid[::-1].copy(), emissions[:, :, ::-1].copy()
    up, back = fp.ascending(down, flipped)
    np.testing.assert_array_equal(up, grid)
    np.testing.assert_array_equal(back, emissions)
    assert fp.ascending(grid, emissions)[0] is grid
    x = fp.pack("neither", fp.Params(np.linspace(2.0, -2.0, fp.COEFFICIENTS), 0.0, (0.0, 0.0)))
    a = fp.Session("a", grid, 0.7, (emissions, code), (emissions, code), {})
    b = fp.Session("b", up, 0.7, (back, code), (back, code), {})
    assert fp.log_likelihood("neither", x, a, "fit", lo=-1.5, hi=1.5) == fp.log_likelihood(
        "neither", x, b, "fit", lo=-1.5, hi=1.5
    )


def test_the_depth_form_may_only_deepen_under_d186() -> None:
    rng = np.random.default_rng(6)
    grid = np.linspace(-2.0, 2.0, 21)
    emissions = rng.normal(size=(6, 8, grid.size)).astype(np.float32)
    code = np.zeros(6, dtype=np.int8)
    session = fp.Session("s", grid, 0.7, (emissions, code), (emissions, code), {})
    start = fp.Params(np.linspace(1.0, -1.0, fp.COEFFICIENTS), 0.0, (0.0, 0.0))
    p, info = fp.fit("depth", [session], start, lo=-1.5, hi=1.5, max_evaluations=60)
    assert p.log_ratio >= 0.0 and info["ratio"] >= 1.0
