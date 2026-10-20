"""The report's fixed text carries what Aarushi asked for (D-86, D-88)."""

from __future__ import annotations

from intention.bio.toy import report


def test_the_known_limits_name_the_rise_count_definition_and_the_waveforms() -> None:
    text = report.known_limits_markdown()
    assert "true rise count is a definition" in text
    assert "5.1 ms" in text and "9.4 ms" in text
    for limit in ("non-selective ramp", "sequential activity", "correlated noise", "single"):
        assert limit in text


def test_the_sweep_notes_say_the_grid_brackets_both_waveforms() -> None:
    assert any("brackets the toy's 5.1 ms and Li's 9.4 ms" in n for n in report.SWEEP_NOTES)
    assert report.OPENING.startswith("Nothing in this report is a result about mice")


def test_the_known_limits_give_route_bs_package_defects_with_commit_and_lines() -> None:
    text = report.known_limits_markdown()
    assert "Route B fits the store only" in text
    assert text.count("commit 508cf7b") >= 2
    for where in ("lines 472 to 533", "line 508", "lines 513 to 526", "lines 303 to 314"):
        assert where in text
    assert "T-T05" in text and "T-T06" in text and "#117" in text
    assert "T-T07" in text and "MINIMUM_D" in text and "lines 635 to 639" in text
    assert "D-100" in text and "a zero contributes zero to the" in text
