"""Tests of the Inagaki reproduction's pieces on synthetic numbers (D-105, #120)."""

from __future__ import annotations

import numpy as np
import pytest

from intention.bio.reproduction import inagaki as rep


def test_windows_count_spikes_in_the_hundred_ms_before_each_end() -> None:
    times = np.array([0.05, 0.12, 0.15, 0.31])
    rates = rep.window_rates(
        times, np.ones(4, dtype=np.int64), np.zeros(4, dtype=np.int64),
        np.array([1]), n_units=1, ends=np.array([[0.1, 0.2, 0.32]]),
    )  # fmt: skip
    assert rates[0, 0].tolist() == pytest.approx([10.0, 20.0, 10.0])


def test_the_coding_direction_points_from_left_to_right() -> None:
    rates = np.zeros((2, 4, 3))
    rates[0, :2] = 10.0  # unit 0 fires on right trials
    rates[1, 2:] = 5.0  # unit 1 fires on left trials
    right = np.array([True, True, False, False])
    cd = rep.coding_direction(rates, right, np.array([False, True, True]))
    assert cd.tolist() == pytest.approx([10 / np.hypot(10, 5), -5 / np.hypot(10, 5)])


def test_normalised_endpoints_put_the_medians_at_zero_and_one() -> None:
    endpoint = np.array([4.0, 5.0, 6.0, 1.0, 2.0, 3.0])
    right = np.array([True, True, True, False, False, False])
    ends = rep.endpoint_medians(endpoint, right)
    assert ends.normalise(np.array([2.0, 5.0])).tolist() == pytest.approx([0.0, 1.0])


def test_recovery_is_the_first_window_after_full_power_at_80_percent() -> None:
    ends = rep.window_ends(-2.0, 0.0)
    control = np.ones_like(ends)
    silenced = np.where(ends >= -1.0, 0.85, 0.2)
    # Full power ends at -1.4. The first window reaching 0.8 ends at -1.0, centred at -1.05.
    assert rep.recovery_time(silenced, control, ends, -1.4) == pytest.approx(0.35)


def test_windows_overlapping_full_power_do_not_count_as_recovered() -> None:
    ends = rep.window_ends(-2.0, 0.0)
    silenced = np.where(ends <= -1.35, 1.0, 0.1)  # high only in windows that reach back
    assert rep.recovery_time(silenced, np.ones_like(ends), ends, -1.4) is None


def test_the_bootstrap_of_equal_values_has_no_spread() -> None:
    mean, sem = rep.bootstrap_sem(np.full(5, 0.7), 200, seed=1)
    assert mean == pytest.approx(0.7) and sem == pytest.approx(0.0)
