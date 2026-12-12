"""Each run names its datasets, and a run fails on any dataset its ruling did not name (D-389
item 1). Every script that reads data over more than one dataset refuses an empty list and Li
2016 where its ruling did not name it, before any file is opened. No data file is read."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"
sys.path.insert(0, str(SCRIPTS))
import named_datasets as nd  # noqa: E402


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_check_refuses_none_twice_and_outside() -> None:
    assert nd.check(["a"], ("a", "b"), "D-0") == ("a",)
    with pytest.raises(nd.UnnamedDatasetError, match="name the datasets"):
        nd.check([], ("a", "b"), "D-0")
    with pytest.raises(nd.UnnamedDatasetError, match="twice"):
        nd.check(["a", "a"], ("a", "b"), "D-0")
    with pytest.raises(nd.UnnamedDatasetError, match="c not named by D-0"):
        nd.check(["a", "c"], ("a", "b"), "D-0")


def test_check_all_refuses_a_list_that_leaves_one_out() -> None:
    assert nd.check_all(["b", "a"], ("a", "b"), "D-0") == ("b", "a")
    with pytest.raises(nd.UnnamedDatasetError, match="Missing: b"):
        nd.check_all(["a"], ("a", "b"), "D-0")
    with pytest.raises(nd.UnnamedDatasetError, match="c not named"):
        nd.check_all(["a", "b", "c"], ("a", "b"), "D-0")


def test_the_own_choice_run_refuses_li_and_an_empty_list() -> None:
    oc = load("own_choice")
    assert "li2016" not in oc.NAMED
    with pytest.raises(nd.UnnamedDatasetError):
        oc.run(Path("/no/such/root"), ("li2016",))
    with pytest.raises(nd.UnnamedDatasetError):
        oc.main(["mouse", "/no/such/out", "/no/such/root"])


@pytest.mark.parametrize(
    "name",
    [
        "noise_colour_d248",
        "noise_colour_d249",
        "comparator_d250",
        "crossing_switch_d251",
        "production_fit_d256",
        "production_fit_gap_d256",
        "noise_curvature_exploratory",
        "mouse_post_go",
    ],
)
def test_each_older_run_names_its_datasets(name: str) -> None:
    module = load(name)
    with pytest.raises(nd.UnnamedDatasetError):
        module.main([])
    with pytest.raises(nd.UnnamedDatasetError):
        module.main(["li2016"])


def test_the_dark_holding_run_names_each_dataset_with_its_root() -> None:
    module = load("fly_prediction_dark_holding")
    with pytest.raises(nd.UnnamedDatasetError):
        module.main(["prog"])
    with pytest.raises(nd.UnnamedDatasetError):
        module.main(["prog", "kim2016=/no/such/root"])
    with pytest.raises(nd.UnnamedDatasetError):
        module.main(["prog", "/no/such/root"])


def test_the_page_refresh_and_the_list_builder_name_theirs() -> None:
    page = load("build_progress_page")
    with pytest.raises(nd.UnnamedDatasetError):
        page.refresh_recordings([])
    with pytest.raises(nd.UnnamedDatasetError):
        page.refresh_recordings(["kim2017"])
    with pytest.raises(SystemExit):
        load("build_heldout_list").main([])


@pytest.mark.parametrize(
    ("name", "outside"),
    [
        ("build_nuisance_table", "li2016"),
        ("pull_g_d261", "li2016"),
        ("reset_points_d258", "li2016"),
        ("reset_points_share_d258", "li2016"),
        ("run_inagaki_fit", "chen2021"),
        ("build_cross_dataset", "chen2021"),
    ],
)
def test_each_run_that_reads_all_its_datasets_names_them(name: str, outside: str) -> None:
    module = load(name)
    named = (
        module.rp.NAMED
        if name == "reset_points_share_d258"
        else getattr(module, "NAMED", tuple(getattr(module, "MODULES", ())))
    )
    with pytest.raises(nd.UnnamedDatasetError):
        module.main([])
    with pytest.raises(nd.UnnamedDatasetError):
        module.main([*named, outside])
    with pytest.raises(nd.UnnamedDatasetError):
        module.main(list(named[:-1]))


def test_the_drive_runs_name_their_datasets() -> None:
    drive = load("mouse_drive")
    for argv in (
        ["numbers", "out", "root"],
        ["numbers", "out", "root", "li2016"],
        ["numbers", "out", "root", "map2024"],
        ["numbers", "out", "root", "map2024", "inagaki2019", "chen2021"],
    ):
        with pytest.raises(nd.UnnamedDatasetError):
            drive.main(argv)
    twins = load("mouse_drive_twins")
    for argv in (
        ["run", "out", "root"],
        ["run", "out", "root", "li2016"],
        ["run", "out", "root", "map2024", "finkelstein2021"],
    ):
        with pytest.raises(nd.UnnamedDatasetError):
            twins.main(argv)


@pytest.mark.parametrize("name", ["engine_presets", "verify_manifest"])
def test_the_two_named_exceptions_state_what_they_read_and_decode_nothing(name: str) -> None:
    """D-390 item 4: the two scripts that keep a list state it in their header, and neither
    reads a session or an outcome."""
    text = (SCRIPTS / f"{name}.py").read_text(encoding="utf-8")
    head = text.split('"""')[1]
    assert "named exception" in head and "D-390 item 4" in head
    for call in ("read_session", "score_held_out", "listed_outcomes", "_read_unmasked", ".npz"):
        assert call not in text, f"{name} uses {call}"


def test_the_drive_score_stage_names_its_datasets_and_wants_the_token() -> None:
    """The registered drive test's score stage names its datasets and refuses without her word,
    before anything is opened (D-389 item 10)."""
    ms = load("mouse_drive_score")
    assert ms.NAMED == ("map2024", "inagaki2019", "chen2021")
    with pytest.raises(nd.UnnamedDatasetError):
        ms.main(["dry-run", "out", "root", "li2016"])
    with pytest.raises(PermissionError, match="her word"):
        ms.score_stage(Path("out"), Path("root"), ("map2024",), ())
    # with the token, a list that leaves a dataset out is refused before the tag is looked at
    with pytest.raises(nd.UnnamedDatasetError):
        ms.score_stage(Path("out"), Path("root"), ("map2024",), ms.TOKEN)


def test_the_drive_score_stage_refuses_a_second_run(tmp_path: Path) -> None:
    """Threat review R2 and I6: the score stage runs once, and a record already there stops it
    before the tag or any file is looked at."""
    ms = load("mouse_drive_score")
    (tmp_path / "score.json.gz").write_bytes(b"")
    with pytest.raises(PermissionError, match="run before"):
        ms.score_stage(tmp_path, Path("root"), ms.NAMED, ms.TOKEN)


def test_the_drive_readings_are_one_way_and_count_what_they_cannot_place() -> None:
    """Threat review R10 and I3: a cell is read on whether its interval lies wholly above 0, and
    the counter keeps the outcomes and sides it cannot place beside the four kinds."""
    ms = load("mouse_drive_score")
    assert ms.above_zero([0.1, 0.4]) is True
    assert ms.above_zero([-0.4, -0.1]) is False
    assert ms.excludes_zero([-0.4, -0.1]) is True
    assert ms.above_zero(None) is None
    labels = {1: ("map_early_both", "left"), 2: ("map_early_both", "unknown"),
              3: ("map_early_both", "right")}  # fmt: skip
    got = ms.counter(labels)({1: ("correct", "left"), 2: ("correct", "left"),
                              3: ("locked", "locked")})  # fmt: skip
    assert got["cells"]["map_early_both"]["left"]["correct"] == 1
    assert sum(got["other"].values()) == 2


def test_a_miss_in_an_unpowered_cell_is_not_informative() -> None:
    """D-391 item 4: unpowered cells are scored, a hit is an interval wholly above 0, and a miss in
    a cell the twins did not power is reported as not informative."""
    ms = load("mouse_drive_score")

    def cell(above: bool | None, powered: bool | None, reading: str = "full removal") -> dict:
        return {"reading": reading, "above_zero": above, "powered": powered}

    assert ms.verdict("map_late_both", cell(True, False)) == "hit"
    assert ms.verdict("map_late_both", cell(False, False)) == "miss, not informative"
    assert ms.verdict("chen_early_standard_both", cell(False, True)) == "miss"
    assert ms.verdict("map_early_left", cell(True, None, "lower bound")) == "read for its ordering"
    assert ms.verdict("sham_SC043_late_both", cell(True, None, "sham")) == "described"


def test_the_rival_reading_is_registered_only_when_both_chances_pass_at_the_larger_spread() -> None:
    """D-391 item 5: the chance of covering the true rival and not the other, under each rival,
    must reach 80% at the unweighted spread for the rival reading to be registered."""
    ms = load("mouse_drive_score")
    spread = {"weighted": 0.168, "unweighted": 0.388}

    def arm(planted: float, between: float, a: float, b: float) -> dict:
        return {"planted": planted, "between": between,
                "rivals": {"covers A only": a, "covers B only": b}}  # fmt: skip

    arms = [arm(0.85, 0.168, 0.94, 0.0), arm(0.30, 0.168, 0.0, 0.956),
            arm(0.85, 0.388, 0.836, 0.01), arm(0.30, 0.388, 0.009, 0.814)]  # fmt: skip
    got = ms.rival_chances(arms, spread)
    assert got["unweighted"] == {"A": 0.836, "B": 0.814}
    assert got["registered"] is True
    arms[3] = arm(0.30, 0.388, 0.009, 0.79)
    assert ms.rival_chances(arms, spread)["registered"] is False


def test_the_units_check_splits_sessions_by_their_units_and_handles_an_empty_side() -> None:
    """D-391 item 2: the control share in 40-unit sessions against the rest, with an empty side
    reported as empty, and the described line read on the 40-unit sessions alone."""
    ms = load("mouse_drive_score")

    def counts(correct: int, incorrect: int) -> dict:
        return {"correct": correct, "incorrect": incorrect, "no_response": 0, "early_lick": 0}

    def entry(i: int, forty: bool, group: str) -> dict:
        side = counts(80 + i, 20)
        return {"group": group, "forty": forty, "mouse": f"m{i % 3}", "session": f"s{i}",
                "control": {"left": side, "right": side}}  # fmt: skip

    entries = [entry(i, i % 2 == 0, "000363 late") for i in range(8)]
    entries += [entry(i, False, "Inagaki") for i in range(4)]
    got = ms.units_check(entries)
    late = got["000363 late"]
    assert late["40 units or more"]["sessions"] == 4
    assert late["fewer than 40"]["sessions"] == 4
    assert late["40 or more less fewer"]["interval_t"] is not None
    assert got["Inagaki"]["40 units or more"]["share"] is None
    assert got["Inagaki"]["40 or more less fewer"] is None
    silenced = {"left": counts(60, 40), "right": counts(60, 40)}
    rows = [{"session": e["session"], "mouse": e["mouse"], "control": e["control"],
             "silenced": silenced, "forty": e["forty"]} for e in entries[:8]]  # fmt: skip
    line = ms.described_forty({"map_late_both": rows})
    assert line is not None and line["sessions"] == 4
    assert ms.described_forty({"map_late_both": [r | {"forty": False} for r in rows]}) is None
