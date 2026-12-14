"""The Jacobian lens direction (`intention.lm.jlens`): vectors from a lens's maps, the rank-one
reading that centres and scales the fixed projection as the registered reading does, and a plant
along the lens line found by it."""

from __future__ import annotations

import numpy as np

from intention.lm import existence as ex
from intention.lm import jlens


def test_vectors_are_the_maps_transposed_on_the_mean_weighted_row() -> None:
    rng = np.random.default_rng(0)
    width, layers = 6, 3
    maps = {la: rng.normal(size=(width, width)) for la in range(layers - 1)}
    g = rng.uniform(0.5, 1.5, width)
    rows = {"up": rng.normal(size=(2, width)), "down": rng.normal(size=(3, width))}
    vec = jlens.from_lens(maps, jlens.cotangents(g, rows), layers)
    c = g * rows["up"].mean(axis=0)
    assert np.allclose(vec["up"][0], maps[0].T @ c)
    assert np.allclose(vec["up"][1], maps[1].T @ c)
    assert np.allclose(vec["up"][-1], c)  # the last layer's map is the identity
    one = [jlens.from_lens(maps, jlens.cotangents(g, {"t": r[None]}), layers)["t"]
           for r in rows["down"]]  # fmt: skip
    assert np.allclose(vec["down"], np.mean(one, axis=0))  # the mean of the tokens' vectors


def _episodes(n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    y = np.where(rng.random(n) < 0.5, 1.0, -1.0)
    cells = rng.integers(0, 8, n).astype(np.int64)
    return y, cells, (cells * 10 + rng.integers(0, 2, n)).astype(np.int64)


def test_the_rank_one_reading_centres_and_scales_the_fixed_projection() -> None:
    rng = np.random.default_rng(1)
    n = 200
    y, cells, _ = _episodes(n, rng)
    proj = (
        rng.normal(size=(n, 1)) - 0.7 * y[:, None] + cells[:, None]
    )  # the lens points the wrong way
    fit = np.arange(n) < n // 2
    g = jlens.rank1_grams(proj, fit)[0]
    w = ex.weights(y[fit], cells[fit])
    got = ex.scaled(g, w, y[fit], cells[fit], cells[~fit])
    p, q = proj[fit, 0], proj[~fit, 0]
    delta = float(w @ p)  # the mean answer difference over cells, signed
    mid = {}
    for c in np.unique(cells[fit]):
        a, b = p[(cells[fit] == c) & (y[fit] > 0)], p[(cells[fit] == c) & (y[fit] < 0)]
        mid[int(c)] = (a.mean() + b.mean()) / 2 if a.size and b.size else p[cells[fit] == c].mean()
    want = np.array([(v - mid[int(c)]) / (delta / 2) for v, c in zip(q, cells[~fit], strict=True)])
    assert delta < 0 and np.allclose(got, want)  # the scale keeps its sign, as now


def test_a_plant_along_the_lens_line_is_found_and_none_by_chance() -> None:
    rng = np.random.default_rng(2)
    n, layers = 400, 6
    y_true, cells, strata = _episodes(n, rng)
    fit = np.arange(n) < n // 2
    base = rng.normal(size=(n, layers))
    found = []
    for sep in (0.0, 1.5):
        y = np.where(rng.random(n) < 0.5, 1.0, -1.0)
        p = base.copy()
        p[:, :2] += 0.5 * sep * y[:, None] * base.std(axis=0)[:2]
        got = ex.predict(jlens.rank1_grams(p, fit), y[fit], y[~fit], cells[fit], cells[~fit],
                         strata[fit], strata[~fit], rng, 200)  # fmt: skip
        found.append(got["predicts"][0])
    assert found == [False, True]
    assert y_true.size == n


def test_the_cosine_is_one_for_the_same_line() -> None:
    rng = np.random.default_rng(3)
    d = rng.normal(size=(4, 5))
    unit = d / np.linalg.norm(d, axis=1, keepdims=True)
    got = jlens.cosines(3.0 * d, {"a/b": unit, "c/d": -unit})
    assert np.allclose(got["a/b"], 1.0) and np.allclose(got["c/d"], -1.0)
