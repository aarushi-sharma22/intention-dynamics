"""The read rule of D-108 under every decoder: the position read at light off uses only bins
up to the end of the read window, so nothing after the read can enter the prediction."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from intention.bio.toy import predict
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection, tuned

BIN_S = 0.05
PER = round(BIN_S / BASE_BIN_S)
TRIALS, BINS = 200, 40  # 0.5 s of sample and 1.5 s of delay
SILENCED = np.arange(180, 200)
RECOVERY = dict.fromkeys(range(180, 190), 1.0)  # A-plus's fit half
ROW, OFF, ONSET = 195, 1.23, 0.6  # a scored trial, its light off and light onset
DECODERS = ("A", "A-plus", "tuned", "tuned_filter")


def _session() -> tuple[np.ndarray, np.ndarray]:
    """Base-bin counts of 40 sigmoid cells, shape (cells, trials, bins), and the sides."""
    rng = np.random.default_rng(20)
    z = np.zeros((TRIALS, BINS))
    z[:, 0] = rng.normal(0, 0.1, TRIALS)
    for k in range(1, BINS):
        drift = z[:, k - 1] - z[:, k - 1] ** 3  # two wells at -1 and +1
        z[:, k] = z[:, k - 1] + drift * BIN_S + 0.5 * np.sqrt(BIN_S) * rng.normal(size=TRIALS)
    z = np.clip(z, -1.5, 1.5)
    slopes = rng.choice([-1, 1], 40) * rng.uniform(1, 5, 40)
    mids = rng.uniform(-0.5, 0.5, 40)
    fine = np.repeat(z, PER, axis=1)[None]
    rate = 20.0 * (1 + 0.8 * np.tanh(slopes[:, None, None] * (fine - mids[:, None, None])))
    counts = rng.poisson(rate * BASE_BIN_S).astype(np.int32)
    return counts, np.where(z[:, -1] >= 0, 1, -1).astype(np.int8)


def _fit(counts: np.ndarray, side: np.ndarray, plus: bool) -> projection.Fit:
    silenced = np.zeros(TRIALS, dtype=bool)
    silenced[SILENCED] = True
    return projection.fit(
        counts, side, np.ones(TRIALS, dtype=bool), silenced, sample_s=0.5, delay_s=1.5,
        settings=projection.Settings(bin_s=BIN_S), split_seed=0,
        recovery=RECOVERY if plus else None,
    )  # fmt: skip


def _positions(decoder: str, counts: np.ndarray, side: np.ndarray) -> np.ndarray:
    """The positions each decoder's read takes, as the pipeline and error budget take them."""
    fit = _fit(counts, side, plus=decoder != "A")
    if decoder in ("A", "A-plus"):
        return fit.z_read
    starts = np.arange(BINS, dtype=float) * BIN_S
    out = tuned.decode(
        counts, fit.z, side, settings=fit.settings, train=fit.train,
        drift_trials=fit.drift_trials, window=starts >= 2.0 - 0.6 - 1e-9, starts=starts,
        go=2.0, recovery=RECOVERY,
    )  # fmt: skip
    if decoder == "tuned":
        return out.ml
    assert out.filtered is not None
    return out.filtered


def _read(w: np.ndarray) -> tuple[Any, ...]:
    return predict.reads(
        w, np.array([ROW]), np.array([OFF]), np.array([ONSET]), bin_s=BIN_S, read_s=0.05
    )


def _shifted(counts: np.ndarray, later: int) -> np.ndarray:
    out = counts.copy()
    out[:, ROW, later * PER : (later + 1) * PER] += 3
    return out


@pytest.mark.parametrize("decoder", DECODERS)
def test_no_bin_after_the_read_window_moves_the_read(decoder: str) -> None:
    counts, side = _session()
    first, last = predict.read_window(OFF, bin_s=BIN_S, read_s=0.05, n_bins=BINS)
    assert (first, last) == (24, 25)
    base = _positions(decoder, counts, side)
    before = _read(base)
    for later in range(last + 1, BINS):
        moved = _positions(decoder, _shifted(counts, later), side)
        for a, b in zip(before, _read(moved), strict=True):
            assert np.array_equal(a, b), (decoder, later)
        assert not np.array_equal(base[ROW, later:], moved[ROW, later:])


def test_the_two_sided_projection_reads_the_next_bins() -> None:
    """T-T13: the projection the fit uses, smoothed on both sides, would move the read."""
    counts, side = _session()
    fit = _fit(counts, side, plus=True)
    moved = _fit(_shifted(counts, 26), side, plus=True)
    assert _read(fit.z)[0] != _read(moved.z)[0]
    assert _read(fit.z_read)[0] == _read(moved.z_read)[0]


def test_the_one_sided_smoothing_keeps_the_gaussian_weights_on_past_bins() -> None:
    x = np.zeros(20)
    x[10] = 1.0
    y = projection.one_sided(x, 1.0)
    assert np.all(y[:10] == 0)  # no bin sees a later one
    weights = np.exp(-0.5 * np.arange(5) ** 2)
    assert np.allclose(y[10:15], weights / weights.sum())
    assert np.allclose(projection.one_sided(np.ones((3, 20)), 1.0), 1.0)
