"""Real-data smoke tests. They need the raw files on disk and never run in CI (ADR-0010)."""

from __future__ import annotations

from collections import Counter

import numpy as np
import pytest
from scipy.io import loadmat

from intention.bio.data import inagaki2019
from intention.bio.data.registry import RAW_ROOT
from intention.bio.reports.datacard import summarise

SESSION = "inagaki2019/SiliconProbeData/FixedDelayTask/HI124_020617_units.mat"


@pytest.mark.slow
@pytest.mark.data("inagaki2019")
def test_one_inagaki_session_matches_counts_computed_from_the_raw_file() -> None:
    session = inagaki2019.load_session(SESSION)
    row = summarise(session, "FixedDelayTask")

    # Independent counts, straight from the MAT file without the loader's helpers.
    units = loadmat(RAW_ROOT / SESSION, squeeze_me=True, struct_as_record=False)["unit"]
    first = units[0]
    types = list(first.Trial_info.Trial_types)
    labels = [x if isinstance(x, str) else "" for x in first.Behavior.Trial_types_of_response]
    counted = Counter(labels)
    assert row.n_units == len(units)
    assert row.n_trials == len(types)
    assert row.outcomes["correct", "left"] == counted["CL"]
    assert row.outcomes["correct", "right"] == counted["CR"]
    assert row.outcomes["incorrect", "left"] == counted["IL"]
    assert row.outcomes["incorrect", "right"] == counted["IR"]
    assert sum(v for (k, _), v in row.outcomes.items() if k == "early_lick") == sum(
        n for label, n in counted.items() if label.startswith("EL_")
    )
    assert sum(v for (k, _), v in row.outcomes.items() if k == "no_response") == (
        counted["NL"] + counted["NR"]
    )
    assert row.perturbed == sum("_s_" in t for t in types)
    assert len(session.spike_time_s) == sum(np.size(u.SpikeTimes) for u in units)
