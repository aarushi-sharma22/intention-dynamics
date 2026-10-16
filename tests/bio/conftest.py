"""Synthetic sessions for the bio tests, and the skip rule for the ``data`` marker.

A test marked ``@pytest.mark.data("inagaki2019")`` needs that dataset's raw files under
data/raw/. It is skipped when the folder is absent or empty, so it never runs in CI.
"""

from __future__ import annotations

import copy
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pytest

from intention.bio.data.format import (
    DERIVED_FIELDS,
    INFERRED_FIELDS,
    NAN_REASON_FIELDS,
    TRIAL_FIELDS,
    UNIT_FIELDS,
    Session,
    Sidecar,
    table,
)
from intention.bio.data.registry import RAW_ROOT

NAN = float("nan")
LATER_FIELDS = [*INFERRED_FIELDS, "perturbation_power", *DERIVED_FIELDS]

# Four trials: two undisturbed, one silenced with known timing, one silenced with a label
# whose timing cannot be read. Values are invented for the tests and mean nothing.
BASE: dict[str, Any] = {
    "units": {
        "unit_id": ["s1_u0", "s1_u1", "s1_u2"],
        "channel": [3, 17, -1],
        "depth_um": [400.0, 650.0, NAN],
        "hemisphere": ["left", "left", "unknown"],
        "quality": ["good", "fair", "unknown"],
        "cell_type": ["pyramidal", "FS", "unknown"],
    },
    "trials": {
        "trial_id": [1, 2, 3, 4],
        "lick_side_instructed": ["left", "right", "right", "left"],
        "lick_side_actual": ["left", "left", "right", "none"],
        "outcome": ["correct", "incorrect", "correct", "no_response"],
        "performing": ["yes", "yes", "no", "not_stored"],
        "units_recording": [1, 1, 2, 2],
        "t_sample_start": [0.5, 0.5, 0.5, 0.5],
        "t_delay_start": [1.8, 1.8, 1.8, 1.8],
        "t_go": [3.0, 3.0, 3.0, NAN],
        "delay_length_s": [1.2, 1.2, 1.2, 1.2],
        "perturbed": [False, False, True, True],
        "perturbation_site": ["none", "none", "alm_both", "label X"],
        "perturbation_onset_s": [NAN, NAN, 1.8, NAN],
        "perturbation_offset_s": [NAN, NAN, 2.8, NAN],
        "perturbation_onset_s_inferred": [NAN, NAN, 1.8, NAN],
        "perturbation_full_power_s_inferred": [NAN, NAN, 0.6, NAN],
        "perturbation_ramp_s_inferred": [NAN, NAN, 0.4, NAN],
        "perturbation_power": [NAN, NAN, 1.5, NAN],
        "perturbation_onset_s_derived": [NAN, NAN, 1.81, NAN],
        "perturbation_full_power_s_derived": [NAN, NAN, 0.7, NAN],
        "perturbation_ramp_s_derived": [NAN, NAN, 0.08, NAN],
        "perturbation_power_derived": [NAN, NAN, 3.5, NAN],
        "light_rises_derived": [NAN, NAN, 1.0, NAN],
        "modulation_hz_derived": [NAN, NAN, NAN, NAN],
        "perturbation_label_raw": ["", "", "both 1.5", "label X"],
    },
    # Rows 0 to 6 are the ones the rule-break tests edit by index. The rest follow.
    "nan_reasons": {
        "trial_id": [1, 1, 2, 2, 4, 4, 4, *[1] * 10, *[2] * 10, *[4] * 10, 3],
        "field": [
            "perturbation_onset_s",
            "perturbation_offset_s",
            "perturbation_onset_s",
            "perturbation_offset_s",
            "t_go",
            "perturbation_onset_s",
            "perturbation_offset_s",
            *(LATER_FIELDS * 3),
            "modulation_hz_derived",
        ],
        "reason": [
            "not_perturbed",
            "not_perturbed",
            "not_perturbed",
            "not_perturbed",
            "not_stored",
            "not_recoverable",
            "not_recoverable",
            *["not_perturbed"] * 20,
            *["protocol_not_described"] * 3,
            "no_power_token",
            *["trace_missing"] * 6,
            "no_modulation",
        ],
    },
    "spikes": {
        "unit_index": [0, 0, 1, 2, 2, 1],
        "trial_id": [1, 1, 2, 3, 4, 4],
        "time_s": [0.61, 2.2, 1.95, 0.02, 3.4, 2.75],
    },
    "sidecar": {
        "dataset": "synthetic",
        "session_id": "s1",
        "subject_id": "m1",
        "session_date": "2026-10-14",
        "opsin_status": "Ai32 per SI tables",
        "surgery": "none",
        "source_files": [{"path": "synthetic/s1.mat", "sha256": "0" * 64}],
        "loader_version": "test",
        "git_commit": "unknown",
        "created_at": datetime(2026, 10, 14, tzinfo=UTC),
        "notes": "",
        "inferred_fields": {name: "a test rule, no source" for name in INFERRED_FIELDS},
        "derived_fields": {name: "a test rule, no series" for name in DERIVED_FIELDS},
    },
}


def build_session(cols: dict[str, Any]) -> Session:
    spikes = cols["spikes"]
    return Session(
        units=table(UNIT_FIELDS, cols["units"]),
        trials=table(TRIAL_FIELDS, cols["trials"]),
        nan_reasons=table(NAN_REASON_FIELDS, cols["nan_reasons"]),
        spike_unit_index=np.asarray(spikes["unit_index"], dtype=np.int64),
        spike_trial_id=np.asarray(spikes["trial_id"], dtype=np.int64),
        spike_time_s=np.asarray(spikes["time_s"], dtype=np.float64),
        sidecar=Sidecar.model_validate(cols["sidecar"]),
    )


@pytest.fixture
def columns() -> dict[str, Any]:
    """A fresh, editable copy of the synthetic session's columns."""
    return copy.deepcopy(BASE)


@pytest.fixture
def build() -> Callable[[dict[str, Any]], Session]:
    return build_session


def pytest_runtest_setup(item: pytest.Item) -> None:
    for mark in item.iter_markers(name="data"):
        if not mark.args:
            pytest.fail("@pytest.mark.data needs the dataset name, e.g. data('inagaki2019')")
        for name in mark.args:
            folder = RAW_ROOT / name
            if not folder.is_dir() or not any(folder.iterdir()):
                pytest.skip(f"raw data for {name} is not on disk under {folder}")
