"""The common trial format's validator, on synthetic sessions (ADR-0010)."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from pydantic import ValidationError

from intention.bio.data.format import (
    DERIVED_FIELDS,
    INFERRED_FIELDS,
    TRIAL_FIELDS,
    FormatError,
    Session,
    Sidecar,
    problems,
    read_session,
    session_paths,
    table,
    write_session,
)

Build = Callable[[dict[str, Any]], Session]
NAN = float("nan")


def test_the_synthetic_session_is_valid(columns: dict[str, Any], build: Build) -> None:
    assert problems(build(columns)) == []


def test_a_session_round_trips_through_disk(
    tmp_path: Path, columns: dict[str, Any], build: Build
) -> None:
    session = build(columns)
    npz, sidecar = write_session(session, tmp_path / "out")
    assert (npz.name, sidecar.name) == ("s1.npz", "s1.json")
    assert sorted(p.name for p in npz.parent.iterdir()) == ["s1.json", "s1.npz"]  # no temp files
    back = read_session(npz)
    for name in ("units", "trials", "nan_reasons"):
        a, b = getattr(session, name), getattr(back, name)
        assert a.dtype == b.dtype
        for field in a.dtype.names:
            np.testing.assert_array_equal(a[field], b[field])
    np.testing.assert_array_equal(back.spike_time_s, session.spike_time_s)
    assert back.sidecar == session.sidecar
    assert json.loads(sidecar.read_text())["created_at"] == "2026-10-14T00:00:00Z"


def _set(cols: dict[str, Any], path: str, index: int, value: Any) -> None:
    group, field = path.split(".")
    cols[group][field][index] = value


# (description, edits as (group.field, row, new value), text expected in a problem)
RULE_BREAKS: list[tuple[str, list[tuple[str, int, Any]], str]] = [
    ("spike in an unknown trial", [("spikes.trial_id", 0, 99)], "trial ids not in trials"),
    ("non-finite spike time", [("spikes.time_s", 2, NAN)], "non-finite spike times"),
    ("spike of an unknown unit", [("spikes.unit_index", 1, 3)], "spike_unit_index: outside"),
    ("negative unit index", [("spikes.unit_index", 1, -1)], "spike_unit_index: outside"),
    (
        "perturbed without a site",
        [("trials.perturbed", 0, True)],
        "perturbed disagrees with perturbation_site",
    ),
    (
        "a site on an undisturbed trial",
        [("trials.perturbation_site", 1, "alm_left")],
        "perturbed disagrees with perturbation_site",
    ),
    ("NaN timing without a reason", [("trials.t_go", 0, NAN)], "NaN without a reason code"),
    (
        "a reason for a stored timing",
        [("trials.t_go", 3, 3.0)],
        "a reason for a stored t_go",
    ),
    (
        "not_perturbed on a silenced trial",
        [("nan_reasons.reason", 5, "not_perturbed")],
        '"not_perturbed" is the reason for',
    ),
    (
        "not_stored on an undisturbed trial's perturbation timing",
        [("nan_reasons.reason", 0, "not_stored")],
        '"not_perturbed" is the reason for',
    ),
    (
        "perturbation timing on an undisturbed trial",
        [("trials.perturbation_onset_s", 0, 1.8)],
        "set on undisturbed trials",
    ),
    ("unknown reason code", [("nan_reasons.reason", 4, "lost")], "nan_reasons.reason: values"),
    ("reason for a non-timing field", [("nan_reasons.field", 4, "outcome")], "nan_reasons.field"),
    ("reason for an unknown trial", [("nan_reasons.trial_id", 4, 99)], "trial ids not in trials"),
    (
        "duplicated reason row",
        [("nan_reasons.trial_id", 2, 1), ("nan_reasons.field", 2, "perturbation_onset_s")],
        "duplicated (trial_id, field)",
    ),
    ("infinite timing", [("trials.t_delay_start", 1, float("inf"))], "infinite on trials"),
    ("unknown outcome", [("trials.outcome", 0, "rewarded")], "trials.outcome: values outside"),
    ("bad instructed side", [("trials.lick_side_instructed", 0, "none")], "lick_side_instructed"),
    ("bad actual side", [("trials.lick_side_actual", 0, "up")], "lick_side_actual"),
    ("duplicated trial id", [("trials.trial_id", 1, 1)], "trials.trial_id: duplicated"),
    ("duplicated unit id", [("units.unit_id", 1, "s1_u0")], "units.unit_id: duplicated"),
    ("empty unit id", [("units.unit_id", 1, "")], "empty identifiers"),
    ("bad hemisphere", [("units.hemisphere", 0, "both")], "units.hemisphere"),
    ("channel below -1", [("units.channel", 0, -2)], "units.channel"),
    ("infinite depth", [("units.depth_um", 0, float("inf"))], "units.depth_um"),
    ("empty quality", [("units.quality", 0, "")], "units.quality"),
    ("empty site", [("trials.perturbation_site", 0, "")], "perturbation_site: empty"),
    ("negative power", [("trials.perturbation_power", 2, -1.0)], "perturbation_power"),
    (
        "negative inferred ramp",
        [("trials.perturbation_ramp_s_inferred", 2, -0.4)],
        "perturbation_ramp_s_inferred: negative",
    ),
    (
        "power NaN without a reason",
        [("trials.perturbation_power", 2, NAN)],
        "perturbation_power: NaN without a reason code",
    ),
    (
        "power on an undisturbed trial",
        [("trials.perturbation_power", 0, 0.3)],
        "perturbation_power: set on undisturbed trials",
    ),
    (
        "inferred onset on an undisturbed trial",
        [("trials.perturbation_onset_s_inferred", 1, 1.8)],
        "perturbation_onset_s_inferred: set on undisturbed trials",
    ),
    (
        "inferred onset NaN without a reason",
        [("trials.perturbation_onset_s_inferred", 2, NAN)],
        "perturbation_onset_s_inferred: NaN without a reason code",
    ),
    ("unknown cell type", [("units.cell_type", 0, "interneuron")], "units.cell_type"),
    ("bad performing flag", [("trials.performing", 0, "maybe")], "trials.performing"),
    (
        "a fractional rise count",
        [("trials.light_rises_derived", 4, 1.5)],
        "light_rises_derived: not a whole number",
    ),
    (
        "a rise rate where the light rose once",
        [("trials.modulation_hz_derived", 4, 40.0)],
        "modulation_hz_derived: must be set exactly where",
    ),
    (
        "no rise rate where the light rose often",
        [("trials.light_rises_derived", 4, 24.0)],
        "modulation_hz_derived: must be set exactly where",
    ),
    (
        "units_recording disagrees with the spikes",
        [("trials.units_recording", 2, 3)],
        "trials.units_recording: differs from the spikes",
    ),
    (
        "negative derived ramp",
        [("trials.perturbation_ramp_s_derived", 4, -0.08)],
        "perturbation_ramp_s_derived: negative",
    ),
    (
        "negative derived power",
        [("trials.perturbation_power_derived", 4, -3.5)],
        "perturbation_power_derived: negative",
    ),
    (
        "derived onset on an undisturbed trial",
        [("trials.perturbation_onset_s_derived", 0, 1.8)],
        "perturbation_onset_s_derived: set on undisturbed trials",
    ),
    (
        "inferred and derived values on one trial",
        [("trials.perturbation_power_derived", 2, 3.5)],
        "never mixed",
    ),
    (
        "paper-stated rate NaN without a reason",
        [("trials.modulation_hz_inferred", 2, NAN)],
        "modulation_hz_inferred: NaN without a reason code",
    ),
    (
        "negative paper-stated rate",
        [("trials.modulation_hz_inferred", 2, -40.0)],
        "modulation_hz_inferred: negative",
    ),
    (
        "derived power NaN without a reason",
        [("trials.perturbation_power_derived", 4, NAN)],
        "perturbation_power_derived: NaN without a reason code",
    ),
]


@pytest.mark.parametrize(
    ("edits", "expected"), [(e, x) for _, e, x in RULE_BREAKS], ids=[d for d, _, _ in RULE_BREAKS]
)
def test_each_rule_break_is_reported(
    columns: dict[str, Any], build: Build, edits: list[tuple[str, int, Any]], expected: str
) -> None:
    for path, row, value in edits:
        _set(columns, path, row, value)
    found = problems(build(columns))
    assert any(expected in p for p in found), found


def test_a_wrong_dtype_in_a_stored_table_is_reported(columns: dict[str, Any], build: Build) -> None:
    session = build(columns)
    trials = session.trials
    dtype = [(n, np.float64 if n == "trial_id" else trials.dtype[n]) for n in trials.dtype.names]
    wrong = np.empty(len(trials), dtype=dtype)
    for name in trials.dtype.names:
        wrong[name] = trials[name]
    bad = Session(**{**session.__dict__, "trials": wrong})
    assert problems(bad) == ["trials.trial_id: must be int, got dtype float64"]


def test_fields_must_match_the_schema_in_order(columns: dict[str, Any], build: Build) -> None:
    session = build(columns)
    names = list(TRIAL_FIELDS)[::-1]
    reordered = np.empty(len(session.trials), dtype=[(n, session.trials.dtype[n]) for n in names])
    bad = Session(**{**session.__dict__, "trials": reordered})
    assert "in that order" in problems(bad)[0]


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (lambda c: c["trials"].pop("t_go"), "columns missing ['t_go']"),
        (lambda c: c["trials"].update(extra=[1, 2, 3, 4]), "unexpected ['extra']"),
        (lambda c: c["trials"]["outcome"].pop(), "columns differ in length"),
        (lambda c: c["trials"].update(trial_id=[1.0, 2.5, 3.0, 4.0]), "must hold int values"),
        (lambda c: c["trials"].update(perturbed=[0, 0, 1, 1]), "must hold bool values"),
        (lambda c: c["units"].update(unit_id=["a", "b", 3]), "must hold str values"),
    ],
    ids=["missing", "extra", "length", "lossy int", "int as bool", "mixed str"],
)
def test_table_refuses_bad_columns(
    columns: dict[str, Any], build: Build, change: Callable[[dict[str, Any]], Any], expected: str
) -> None:
    change(columns)
    with pytest.raises(FormatError, match=expected.replace("[", r"\[").replace("]", r"\]")):
        build(columns)


def test_an_empty_table_has_the_right_kinds() -> None:
    empty = table(TRIAL_FIELDS, {name: [] for name in TRIAL_FIELDS})
    assert len(empty) == 0
    assert empty.dtype["trial_id"].kind == "i" and empty.dtype["perturbed"].kind == "b"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("source_files", [{"path": "x/y.mat", "sha256": "abc"}]),
        ("source_files", []),
        ("created_at", datetime(2026, 10, 14)),  # a time without a zone is refused
        ("git_commit", "main"),
        ("session_id", "../escape"),
        ("dataset", ""),
    ],
)
def test_the_sidecar_refuses_bad_provenance(
    columns: dict[str, Any], field: str, value: Any
) -> None:
    with pytest.raises(ValidationError):
        Sidecar.model_validate({**columns["sidecar"], field: value})


def test_write_refuses_an_invalid_session(
    tmp_path: Path, columns: dict[str, Any], build: Build
) -> None:
    columns["spikes"]["trial_id"][0] = 99
    with pytest.raises(FormatError, match="trial ids not in trials"):
        write_session(build(columns), tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_read_refuses_a_file_changed_after_writing(
    tmp_path: Path, columns: dict[str, Any], build: Build
) -> None:
    session = build(columns)
    npz, _ = write_session(session, tmp_path)
    arrays = {k: getattr(session, k) for k in ("units", "trials", "nan_reasons")}
    np.savez_compressed(
        npz,
        **arrays,
        spike_unit_index=session.spike_unit_index,
        spike_trial_id=np.full_like(session.spike_trial_id, 99),
        spike_time_s=session.spike_time_s,
    )
    with pytest.raises(FormatError, match="trial ids not in trials"):
        read_session(npz)


def test_read_refuses_a_missing_or_mismatched_sidecar(
    tmp_path: Path, columns: dict[str, Any], build: Build
) -> None:
    npz, sidecar = write_session(build(columns), tmp_path)
    moved = npz.with_name("s2.npz")
    npz.rename(moved)
    with pytest.raises(FormatError, match="sidecar missing"):
        read_session(moved)
    sidecar.rename(moved.with_suffix(".json"))
    with pytest.raises(FormatError, match="sidecar session_id is 's1'"):
        read_session(moved)


def test_read_refuses_unexpected_arrays(
    tmp_path: Path, columns: dict[str, Any], build: Build
) -> None:
    session = build(columns)
    npz, _ = session_paths(tmp_path, "s1")
    write_session(session, tmp_path)
    keep = {k: getattr(session, k) for k in ("units", "trials", "nan_reasons")}
    np.savez_compressed(npz, **keep, extra=np.zeros(1))
    with pytest.raises(FormatError, match="arrays must be"):
        read_session(npz)


@pytest.mark.parametrize(
    ("sources", "expected"),
    [
        ({"perturbation_onset_s_inferred": "rule"}, "missing"),
        ({**{n: "rule" for n in INFERRED_FIELDS}, "other_inferred": "x"}, "unexpected"),
        ({n: " " for n in INFERRED_FIELDS}, "no source given"),
    ],
    ids=["missing", "extra", "blank"],
)
def test_every_inferred_field_names_its_source(
    columns: dict[str, Any], build: Build, sources: dict[str, str], expected: str
) -> None:
    columns["sidecar"]["inferred_fields"] = sources
    assert any(expected in p for p in problems(build(columns)))


@pytest.mark.parametrize(
    ("rules", "expected"),
    [
        ({"perturbation_onset_s_derived": "rule"}, "missing"),
        ({**{n: "rule" for n in DERIVED_FIELDS}, "other_derived": "x"}, "unexpected"),
        ({n: " " for n in DERIVED_FIELDS}, "no source given"),
    ],
    ids=["missing", "extra", "blank"],
)
def test_every_derived_field_names_its_rule(
    columns: dict[str, Any], build: Build, rules: dict[str, str], expected: str
) -> None:
    columns["sidecar"]["derived_fields"] = rules
    found = problems(build(columns))
    assert any(p.startswith("sidecar.derived_fields") and expected in p for p in found), found


def test_the_surgery_must_be_a_known_value(columns: dict[str, Any], build: Build) -> None:
    columns["sidecar"]["surgery"] = "craniotomy"
    found = problems(build(columns))
    assert any(p.startswith("sidecar.surgery") for p in found), found
