"""One small session through the pipeline, and the report tables built from it."""

from __future__ import annotations

from typing import Any

import pytest

from intention.bio.toy import report
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.pipeline import Plan, run_session


@pytest.fixture
def records(config: ToyConfig) -> list[dict[str, Any]]:
    plan = Plan(cell_counts=(40, 100), sigmas=(0.3,), runs=20, cap_s=0.5)
    return run_session(config, plan, "two_wells", trials=80, sigma=0.3, grid_seed=2)


def test_each_record_names_its_seeds_split_and_outcomes(records: list[dict[str, Any]]) -> None:
    assert [r["cells"] for r in records] == [40, 100]
    for r in records:
        assert r["seed"] == 2 and r["commit"] and r["config_hash"]
        assert set(r["part_seeds"]) == {"session", "cells", "subsample", "split"}
        assert r["train"] and set(r["outcomes"]) >= {"rewind", "pause", "recover", "switch"}
        assert r["cap"]["cells"] == 400
    assert records[0]["part_seeds"]["split"] != records[1]["part_seeds"]["split"]


def test_two_wells_records_carry_switching_and_lifetimes(records: list[dict[str, Any]]) -> None:
    for r in records:
        if r["failure"]:
            continue
        s = r["switching"]
        assert s["trials"] + s["unread"] == 20  # a quarter of 80 trials
        for model in ("store", "single_well", "cue_driven"):
            assert all(0 <= p <= 1 for p in s[model]["p"])
        assert "true_median_s" in r["lifetime"] and len(r["margins"]["true"]) == 2


def test_the_report_tables_build_from_the_records(records: list[dict[str, Any]]) -> None:
    assert "40 cells" in report.recovery_table(records, 0.25)
    assert "two_wells" in report.outcomes_table(records)
    assert "log-likelihood, store" in report.switching_table(records)
    assert report.tolerance_shift(records, (0.15, 0.35)) >= 0
    assert "pending the full grid" in report.decisions_markdown()
    lines = report.observations(records, [], "Route A")
    assert lines[0].startswith("At the headline tolerance, Route A found every bottom")
    lean = report.overprediction(records)
    assert set(lean) == {"store", "single_well", "cue_driven", "observed", "rewind_or_pause"}
    assert all(report.ridge_covered(r) in (True, False) for r in records if "recovery" in r)
