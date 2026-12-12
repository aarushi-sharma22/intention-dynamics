"""The score report's renderer (D-392 item 4): its fixed lines, its derived chance and its
labels, on a synthetic record. It decodes nothing and reads no data file."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"
MARKS = {chr(0x3B), chr(0x2014), chr(0x2013), chr(0x21)}


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "mouse_drive_report", SCRIPTS / "mouse_drive_report.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mr = _load()


def _cell(name: str, verdict: str, iv: list[float] | None, powered: bool | None) -> dict[str, Any]:
    full = name.endswith("_both") and not name.startswith("inagaki")
    return {
        "reading": "full removal" if full else "lower bound", "sessions": 10, "mice": 5,
        "control_share": 0.8, "silenced_share": 0.7, "drive": 0.33,
        "over_mice_t": iv, "over_sessions": [0.1, 0.5],
        "no_response_rate": {"control": 0.1, "silenced": 0.12},
        "predictions": {"0.3": True}, "powered": powered, "verdict": verdict,
        "below_zero": False,
    }  # fmt: skip


def _twins() -> dict[str, Any]:
    arms = [{"cell": c, "planted": 0.0, "between": 0.0, "over_mice_t": {"above_zero": 0.5}}
            for c in mr.PRIMARY]  # fmt: skip
    table = {c: {"weighted": {"false_alarm": 0.5}, "unweighted": {"false_alarm": 0.1}}
             for c in mr.PRIMARY}  # fmt: skip
    return {"arms": arms, "power_table": table}


def _record() -> dict[str, Any]:
    verdicts = {
        "map_early_both": ("hit", [0.1, 0.6], False),
        "map_late_both": ("miss, not informative", [-0.1, 0.4], False),
        "chen_early_standard_both": ("hit", [0.5, 0.9], True),
        "chen_early_reversed_both": ("miss", [-0.05, 0.3], True),
    }
    cells = {n: _cell(n, *verdicts.get(n, ("read for its ordering", [0.0, 0.2], None)))
             for n in mr.NAMES}  # fmt: skip
    group = {"40 units or more": {"sessions": 3, "mice": 2, "share": 0.8,
                                  "interval_t": [0.7, 0.9]},
             "fewer than 40": {"sessions": 0, "mice": 0, "share": None},
             "40 or more less fewer": None}  # fmt: skip
    return {
        "readings": {
            "cells": cells,
            "rivals": "A only",
            "rival_chances": {"unweighted": {"A": 0.836, "B": 0.814}},
            "rivals_registered": True,
            "orderings": {"map_late_both less map_late_left": {
                "point": 0.1, "interval_t": [-0.1, 0.3], "mice": 15, "violation": False}},
            "differences": {k: {"point": 0.2, "interval_t": [0.0, 0.4],
                                "twins_pass": {"spread 0.388": False}}
                            for k in mr.DIFFERENCES},
        },
        "units_check": {"Chen": group},
        "described_40_units": None,
        "checks": {"cells_match_twins": True, "map_sessions_matching_bookkeeping": [1, 1],
                   "declared_not_silenced": 0, "declared_read_by_d131": 0,
                   "chen_raw_files_verified": 270},
        "tally": {"map_early_both": {"declared": 5, "counted": 5, "short": 0}},
        "frozen": "unchanged", "seconds": 2.0,
    }  # fmt: skip


NOTES = [
    {"label": "just before the stage", "time": "t0", "power": "AC Power", "untracked": [],
     "others": [{"pid": 1, "parent": 0, "state": "stopped", "cpu": 0.0, "what": "a.py"}]},
    {"label": "just after the stage", "time": "t1", "power": "AC Power", "untracked": [],
     "others": []},
]  # fmt: skip


LAYOUT = {"summary": {"sessions": 135, "layout": {"chunked": 130, "contiguous": 5},
                      "compression": {"gzip": 130, "None": 5}, "trials_per_chunk": [40, 400],
                      "chunk_holds_every_trial": 12}}  # fmt: skip


@pytest.fixture(scope="module")
def report() -> str:
    text: str = mr.render(_record(), _twins(), NOTES, LAYOUT)
    return text


def test_at_least_one_false_hit_is_one_less_the_product() -> None:
    assert mr.at_least_one([0.5, 0.5]) == pytest.approx(0.75)
    assert mr.at_least_one([]) == 0.0


def test_each_primary_reading_is_one_line_with_its_verdict(report: str) -> None:
    lines = report.splitlines()
    for name, verdict in (
        ("000363 early, both ALM: drive", "hit."),
        ("000363 late, not scored, both ALM: drive", "miss, not informative."),
        ("Chen, standard mapping, both ALM: drive", "hit."),
        ("Chen, reversed mappings, both ALM: drive", "miss."),
    ):
        line = next(i for i, x in enumerate(lines) if name in x)
        joined = " ".join(x.strip() for x in lines[line : line + 2])
        assert verdict in joined
    assert "covers rival A (0.85) alone, a registered reading" in " ".join(report.split())


def test_every_cell_carries_its_three_labels(report: str) -> None:
    rows = [x for x in report.splitlines() if x.startswith("| ") and "drive share" not in x]
    early = next(x for x in rows if x.startswith("| 000363 early, both ALM |"))
    assert "| full removal | blind | not powered |" in early
    late = next(x for x in rows if x.startswith("| 000363 late, not scored, both ALM |"))
    assert "| full removal | not blind | not powered |" in late
    chen = next(x for x in rows if x.startswith("| Chen, standard mapping, both ALM |"))
    assert "| full removal | blind | powered |" in chen
    assert not any("SC043" in x for x in rows)


def test_the_report_says_the_sham_was_removed_before_any_decode_and_why(report: str) -> None:
    """D-397 item 3."""
    flat = " ".join(report.split())
    assert "The sham was removed before any outcome was decoded (D-397 item 3)." in flat
    assert "107 of SC043's score-half light trials" in flat
    assert "marks for D-259" in flat
    assert "D-389 item 8 and D-390 item 2 are superseded for this protocol" in flat


def test_the_report_names_v2_and_why_v1_was_superseded(report: str) -> None:
    """D-397 item 4."""
    flat = " ".join(report.split())
    assert "tagged `prereg-bio-mouse-drive-v2`" in flat
    assert "v1, at the tag `prereg-bio-mouse-drive-v1`, was superseded before any outcome" in flat
    for reason in ("decodes the declared trials alone", "section 3 of the reserve's record",
                   "107 trials marked for D-259"):  # fmt: skip
        assert reason in flat


def test_the_derived_chance_is_labelled_and_uses_the_twins(report: str) -> None:
    flat = " ".join(report.split())
    assert "Derived: if all four two sided cells" in flat
    assert f"is {mr.at_least_one([0.1] * 4):.3f} at the spread of 0.388" in flat
    assert f"({mr.at_least_one([0.5] * 4):.3f} at 0.168" in flat


def test_the_differences_are_reported_and_not_registered(report: str) -> None:
    assert report.count("| reported, not registered |") == 3


def test_the_run_note_and_the_flaws_are_in_the_report(report: str) -> None:
    flat = " ".join(report.split())
    assert "between t0 and t1" in flat
    assert "a.py, 1 processes (1 stopped)" in flat
    assert "no other Python process" in flat
    assert "nothing untracked sat in the repository" in flat
    assert "A blank line is missing" in flat


def test_the_exposure_section_carries_ch2_and_the_layout(report: str) -> None:
    """D-398 items 1 and 2."""
    flat = " ".join(report.split())
    assert "## Exposure (D-398)" in report
    assert "Chen's processing pass of October (CH2, #136)" in flat
    assert "it does not run at score." in flat
    assert "of the 135 Chen sessions the stage decoded (D-398 item 1): chunked in 130," in flat
    assert "contiguous in 5. A chunk holds 40 to 400 trials, in 12 sessions every trial" in flat
    assert "the compression is none in 5, gzip in 130." in flat
    bare = " ".join(mr.render(_record(), _twins(), NOTES).split())
    assert "How trialTypeMat is stored in Chen's raw files was not recorded." in bare


def test_the_proposal_is_last_post_hoc_untested_and_drawn_from_the_record(report: str) -> None:
    head, _, tail = report.partition("## A proposal, post hoc (D-400 item 3)")
    assert tail, "the proposal section is missing"
    assert "## " not in tail, "the proposal must be the last section"
    assert (
        "apart from the last section, a proposal recorded post hoc under D-400 item 3"
        in " ".join(head.split())
    )
    flat = " ".join(tail.split())
    assert "It is a proposal, post hoc," in flat
    assert "no test is run on it" in flat
    drive = {n: mr.num(c["drive"]) for n, c in _record()["readings"]["cells"].items()}
    assert f"000363 early, both ALM at {drive['map_early_both']}." in flat
    assert f"Chen's both ALM cells at {drive['chen_early_standard_both']} under" in flat
    assert f"and {drive['chen_early_reversed_both']} under the reversed ones" in flat
    assert f"also lasts 0.5 s and reads {drive['map_late_both']}," in flat
    assert "not from three separate laboratories" in flat


def test_the_report_keeps_the_writing_rule(report: str) -> None:
    for line in report.splitlines():
        assert not MARKS & set(line), line
        assert " \x2d " not in line, line
        if not line.startswith("|"):
            assert len(line) <= 100, line


def test_the_process_list_names_scripts_and_skips_wrappers(monkeypatch: pytest.MonkeyPatch) -> None:
    table = "\n".join([
        " 10 1 S 0.0 /usr/bin/time nice python /x/run.py 6",
        " 11 10 R 99.0 /v/bin/python /x/run.py 6",
        " 12 11 R 98.0 /v/bin/python -m joblib.externals.loky.backend.popen_loky_posix",
        " 13 1 S 0.0 /Applications/Code Helper (Plugin) ms-python.vscode-pylance",
        " 14 1 T 0.0 /opt/Python -I -c from multiprocessing.spawn import spawn_main",
    ])  # fmt: skip
    monkeypatch.setattr(mr, "_out", lambda *cmd: table)
    got = {p["pid"]: (p["what"], p["state"]) for p in mr.processes({99})}
    assert got == {
        11: ("run.py", "running"),
        12: ("run.py", "running"),
        14: ("an unnamed Python process", "stopped"),
    }
