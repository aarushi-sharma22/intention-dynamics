"""Card helpers, on the synthetic session in conftest.py."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
import pytest

from intention.bio.data.format import Session
from intention.bio.reports import datacard


def test_unit_mean_rates_count_the_sample_to_go_window_of_each_units_span(
    columns: dict[str, Any], build: Callable[[dict[str, Any]], Session]
) -> None:
    rates = datacard.unit_mean_rates(build(columns))
    # Unit 0 spans trial 1: two spikes in 2.5 s. Unit 1 spans trials 2 to 4, and trial 4
    # has no go cue, so one spike in 5.0 s. Unit 2 spans trials 3 and 4, and its only
    # timed spike falls before the sample start.
    assert rates == pytest.approx([0.8, 0.2, 0.0])


def test_a_unit_without_a_timed_trial_gets_no_rate(
    columns: dict[str, Any], build: Callable[[dict[str, Any]], Session]
) -> None:
    columns["spikes"] = {"unit_index": [0, 1], "trial_id": [1, 4], "time_s": [0.6, 1.0]}
    columns["trials"]["units_recording"] = [1, 0, 0, 1, 0]
    rates = datacard.unit_mean_rates(build(columns))
    assert rates[0] == pytest.approx(0.4) and np.isnan(rates[1]) and np.isnan(rates[2])
