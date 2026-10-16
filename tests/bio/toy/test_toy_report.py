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
