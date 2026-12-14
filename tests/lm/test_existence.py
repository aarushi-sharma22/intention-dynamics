"""The existence test's reading (`prereg/lm_existence.md`, D-395): the axis through Gram products
equals the direct fit, a planted answer signal is found, and pure noise is not."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import stats

from intention.lm import existence as ex


def _data(rng: np.random.Generator, n: int, width: int, signal: float) -> tuple[np.ndarray, ...]:
    cells = rng.integers(0, 6, size=n).astype(np.int64)
    y = np.where(rng.random(n) < 0.5, 1.0, -1.0)
    direction = rng.normal(size=width)
    direction /= np.linalg.norm(direction)
    offsets = rng.normal(size=(6, width)) * 2.0
    x = rng.normal(size=(n, width)) + offsets[cells] + signal * y[:, None] * direction
    return x, y, cells


def test_the_weights_give_the_mean_within_cell_difference() -> None:
    rng = np.random.default_rng(1)
    x, y, cells = _data(rng, 120, 8, 1.0)
    w = ex.weights(y, cells)
    direct = np.mean(
        [x[(cells == c) & (y > 0)].mean(0) - x[(cells == c) & (y < 0)].mean(0)
         for c in np.unique(cells)],
        axis=0,
    )  # fmt: skip
    assert np.allclose(x.T @ w, direct)


def test_the_scaled_projection_puts_the_answers_at_minus_one_and_one() -> None:
    rng = np.random.default_rng(2)
    x, y, cells = _data(rng, 400, 16, 3.0)
    g = ex.grams(x, x)
    s = ex.scaled(g, ex.weights(y, cells), y, cells, cells)
    means = [s[(cells == c) & (y > 0)].mean() - s[(cells == c) & (y < 0)].mean()
             for c in np.unique(cells)]  # fmt: skip
    assert abs(np.mean(means) - 2.0) < 1e-9


def test_a_planted_answer_signal_predicts_and_noise_does_not() -> None:
    rng = np.random.default_rng(3)
    width = 32
    direction = rng.normal(size=width)
    direction /= np.linalg.norm(direction)
    offsets = rng.normal(size=(6, width)) * 2.0

    def draw(n: int, signal: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        cells = rng.integers(0, 6, size=n).astype(np.int64)
        y = np.where(rng.random(n) < 0.5, 1.0, -1.0)
        x = rng.normal(size=(n, width)) + offsets[cells] + signal * y[:, None] * direction
        return x, y, cells

    found = []
    for signal in (0.8, 0.0):
        xf, yf, cf = draw(300, signal)
        xm, ym, cm = draw(300, signal)
        gs = [ex.grams(xf, xm)] * 3  # three layers, one a third
        out = ex.predict(gs, yf, ym, cf, cm, cf, cm, np.random.default_rng(5), 200)
        found.append(out["predicts"])
    assert all(found[0])
    assert not any(found[1])


def test_shuffling_keeps_each_stratum_s_answers() -> None:
    rng = np.random.default_rng(6)
    y = np.where(rng.random(50) < 0.3, 1.0, -1.0)
    strata = rng.integers(0, 4, size=50).astype(np.int64)
    out = ex.shuffle_within(y, strata, rng, 7)
    for s in np.unique(strata):
        assert np.all(out[strata == s].sum(0) == y[strata == s].sum())


def test_the_thirds_cover_every_layer_once() -> None:
    parts = ex.thirds(26)
    assert sum(len(p) for p in parts) == 26
    assert [p[0] for p in parts] == [0, 9, 18]


def test_the_planted_grams_equal_the_grams_of_the_planted_states() -> None:
    rng = np.random.default_rng(5)
    x, m = rng.normal(size=(30, 12)), rng.normal(size=(20, 12))
    yf = np.where(rng.random(30) < 0.5, 1.0, -1.0)
    ym = np.where(rng.random(20) < 0.5, 1.0, -1.0)
    u = rng.normal(size=12)
    u /= np.linalg.norm(u)
    got = ex.planted(ex.grams(x, m), x @ u, m @ u, yf, ym, 0.8)
    want = ex.grams(x + 0.4 * yf[:, None] * u, m + 0.4 * ym[:, None] * u)
    assert np.allclose(got.fit, want.fit) and np.allclose(got.meas, want.meas)


def test_a_plant_along_a_direction_of_any_length_matches_the_planted_states() -> None:
    rng = np.random.default_rng(15)
    x, m = rng.normal(size=(30, 12)), rng.normal(size=(20, 12))
    yf = np.where(rng.random(30) < 0.5, 1.0, -1.0)
    ym = np.where(rng.random(20) < 0.5, 1.0, -1.0)
    v = rng.normal(size=12) * 3.0
    got = ex.planted(ex.grams(x, m), x @ v, m @ v, yf, ym, 0.8, float(v @ v))
    want = ex.grams(x + 0.4 * yf[:, None] * v, m + 0.4 * ym[:, None] * v)
    assert np.allclose(got.fit, want.fit) and np.allclose(got.meas, want.meas)


def test_scaling_uses_the_fitting_episodes_and_reports_the_largest_spreads() -> None:
    rng = np.random.default_rng(16)
    s = rng.normal(size=(40, 2, 6)) * np.array([1.0, 1.0, 1.0, 1.0, 1.0, 50.0]) + 7.0
    fit = np.arange(40) < 25
    out, mean, spread = ex.scale_states(s, fit)
    assert np.allclose(out[fit].mean(0), 0.0, atol=1e-5)
    assert np.allclose(out[fit].std(0), 1.0, atol=1e-4)
    assert np.allclose(out[~fit], (s[~fit] - mean) / spread, atol=1e-4)
    top = ex.largest_spreads(spread, k=1)
    assert top[0]["dims"] == [5] and top[1]["dims"] == [5]
    assert top[0]["share_of_variance"] > 0.99


def test_the_t_interval_is_over_pair_means() -> None:
    rng = np.random.default_rng(17)
    pairs = np.repeat([f"p{i}" for i in range(20)], 10)
    v = rng.random(200)
    per = np.array([v[pairs == f"p{i}"].mean() for i in range(20)])
    half = stats.t.ppf(0.975, 19) * per.std(ddof=1) / np.sqrt(20)
    assert np.allclose(ex.pair_t_interval(v, pairs), [per.mean() - half, per.mean() + half])


def test_dimensions_ten_times_wider_than_the_median_are_projected_out() -> None:
    rng = np.random.default_rng(18)
    s = rng.normal(size=(50, 2, 8)) * np.array([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 30.0, 5.0])
    fit = np.arange(50) < 30
    kept, keep, _ = ex.drop_wide(s, fit)
    assert keep[:, 6].sum() == 0 and keep[:, :6].all() and keep[:, 7].all()
    assert np.all(kept[:, :, 6] == 0)
    assert np.allclose(kept[:, :, :6], s[:, :, :6], atol=1e-5)


def test_hits_score_each_episode_as_accuracy_does() -> None:
    rng = np.random.default_rng(6)
    r, y = rng.normal(size=(40, 7)), np.where(rng.random(40) < 0.5, 1.0, -1.0)
    assert np.allclose(ex.hits(r, y).mean(0), ex.accuracy(r, y))


def test_no_declared_pair_shares_a_word_with_a_held_out_pair() -> None:
    """Checked without naming any held-out word."""
    repo = Path(__file__).resolve().parents[2]
    held = json.loads((repo / "prereg" / "lm_smoke_holdout.json").read_text(encoding="utf-8"))
    held_words = {w for i in held["split"]["pairs"]["held_out"] for w in held["pairs"][i]}
    declared = json.loads((repo / "prereg" / "lm_existence_pairs.json").read_text(encoding="utf-8"))
    words = [w for p in declared["pairs"] for w in p]
    assert len(words) == len(set(words)) == 40
    assert not set(words) & held_words


def test_moving_whole_blocks_keeps_each_block_s_answers_together() -> None:
    rng = np.random.default_rng(7)
    cells = np.repeat(np.arange(4), 10).astype(np.int64)
    blocks = np.repeat(np.arange(8), 5).astype(np.int64)
    y = np.where(rng.random(40) < 0.5, 1.0, -1.0)
    out = ex.shuffle_blocks(y, cells, blocks, rng, 50)
    for d in range(50):
        for c in range(4):
            got = sorted(tuple(out[blocks == b, d]) for b in np.unique(blocks[cells == c]))
            want = sorted(tuple(y[blocks == b]) for b in np.unique(blocks[cells == c]))
            assert got == want


def test_the_opening_reading_finds_a_choice_fixed_by_the_opening_and_not_noise() -> None:
    """Every opening fixes its episodes' answer, and its state carries the opening's answer, which
    the registered null within opening cannot see. Pure noise is not found."""
    rng = np.random.default_rng(8)
    width, per, n_cells = 24, 5, 40
    direction = rng.normal(size=width)
    direction /= np.linalg.norm(direction)

    def side(signal: float, offset: int) -> tuple[np.ndarray, ...]:
        cells = np.repeat(np.arange(n_cells), 2 * per).astype(np.int64)
        blocks = (cells * 10 + offset + np.tile(np.repeat([0, 1], per), n_cells)).astype(np.int64)
        y_open = np.where(rng.random(n_cells * 2) < 0.5, 1.0, -1.0)
        y = np.repeat(y_open, per)
        x = rng.normal(size=(len(y), width)) + signal * y[:, None] * direction
        return x, y, cells, blocks

    found = []
    for signal in (0.8, 0.0):
        xf, yf, cf, bf = side(signal, 0)
        xm, ym, cm, bm = side(signal, 2)
        gs = [ex.grams(xf, xm)] * 3
        out = ex.opening_predict(gs, yf, ym, cf, cm, bf, bm, np.random.default_rng(9), 200)
        found.append(out["predicts"])
        assert out["blocks"] == n_cells * 2 and out["blocks_with_a_tie"] == 0
        within = ex.predict(gs, yf, ym, cf, cm, bf, bm, np.random.default_rng(9), 200)
        assert not any(within["predicts"])  # one answer an opening: the registered null is blind
    assert all(found[0])
    assert not any(found[1])


def test_the_top_pc_grams_equal_the_grams_of_the_states_in_those_components() -> None:
    rng = np.random.default_rng(7)
    x = rng.normal(size=(40, 30)) * np.linspace(5.0, 0.5, 30) + 3.0
    m = rng.normal(size=(25, 30)) * np.linspace(5.0, 0.5, 30) + 3.0
    got = ex.top_pc_grams(ex.grams(x, m), k=6)
    mu = x.mean(0)
    _, _, vt = np.linalg.svd(x - mu, full_matrices=False)
    v = vt[:6].T
    zx, zm = (x - mu) @ v, (m - mu) @ v
    assert np.allclose(got.fit, zx @ zx.T, atol=1e-8)
    assert np.allclose(got.meas, zm @ zx.T, atol=1e-8)
