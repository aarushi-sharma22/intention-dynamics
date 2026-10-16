"""The Li 2016 CRCNS loader, on a synthetic session written by make_fixtures.py."""

from __future__ import annotations

import dataclasses
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from intention.bio.data import li2016
from intention.bio.data.format import (
    DERIVED_FIELDS,
    NAN_REASON_FIELDS,
    Session,
    problems,
    table,
)
from intention.bio.data.registry import Manifest, record_files, save_manifest

FIXTURES = Path(__file__).parent / "fixtures" / "li2016"
SESSION = f"{li2016.SESSION_DIR}/data_structure_ANM000001_20200101.mat"


@pytest.fixture
def raw(tmp_path: Path) -> dict[str, Path]:
    root = tmp_path / "raw"
    shutil.copytree(FIXTURES / "crcns", root / "li2016" / "crcns")
    manifest = tmp_path / "manifest.json"
    save_manifest(record_files(Manifest(), root, li2016.source_paths(SESSION)), manifest)
    return {"root": root, "manifest": manifest}


def _load(raw: dict[str, Path]) -> Session:
    return li2016.load_session(SESSION, raw_root=raw["root"], manifest_path=raw["manifest"])


def _row(s: Session, trial: int) -> dict[str, Any]:
    t = s.trials
    i = int(np.flatnonzero(t["trial_id"] == trial)[0])
    return {name: t[name][i].item() for name in t.dtype.names or ()}


def _reasons(s: Session, trial: int) -> dict[str, str]:
    return {f: r for t, f, r in s.nan_reasons.tolist() if t == trial}


def test_the_session_is_valid_and_names_its_sources(raw: dict[str, Path]) -> None:
    s = _load(raw)
    assert problems(s) == []
    sc = s.sidecar
    assert (sc.session_id, sc.subject_id, sc.session_date) == (
        "ANM000001_20200101", "ANM000001", "2020-01-01",
    )  # fmt: skip
    assert sc.opsin_status == "VGAT-ChR2 per the CRCNS metadata (VGAT-ChR2-EYFP)"
    assert [f.path for f in sc.source_files] == li2016.source_paths(SESSION)
    assert set(sc.derived_fields) == set(DERIVED_FIELDS)
    assert "1 units have spikes on more than one channel, 1 spikes" in sc.notes
    assert "1 spikes name a trial that trialIds does not hold" in sc.notes


def test_units_take_the_main_channel_and_the_cell_type(raw: dict[str, Path]) -> None:
    u = _load(raw).units
    assert u["channel"].tolist() == [3, 7]
    assert u["cell_type"].tolist() == ["pyramidal", "unclassified"]
    assert u["hemisphere"].tolist() == ["left", "left"]
    assert np.isnan(u["depth_um"]).all()


def test_outcomes_follow_the_rows_and_performing_follows_good_trials(
    raw: dict[str, Path],
) -> None:
    t = _load(raw).trials
    assert t["outcome"].tolist() == [
        "correct", "early_lick", "incorrect", "no_response", "unknown", "correct", "correct",
    ]  # fmt: skip
    assert t["lick_side_actual"].tolist() == [
        "right", "left", "left", "none", "unknown", "right", "left",
    ]  # fmt: skip
    assert t["performing"].tolist() == ["yes", "yes", "yes", "yes", "no", "no", "yes"]


def test_sites_come_from_the_code_descriptions(raw: dict[str, Path]) -> None:
    t = _load(raw).trials
    assert t["perturbation_site"].tolist() == [
        "none", "alm_left", "alm_both", "alm_left", "none", "alm_right", "alm_right",
    ]  # fmt: skip
    assert str(t["perturbation_label_raw"][6]).startswith('"9"--  Right ALM (ipsilateral)')


def test_a_step_with_a_ramp_gives_onset_full_power_ramp_and_peak(raw: dict[str, Path]) -> None:
    row = _row(_load(raw), 2)
    derived = [row[name] for name in DERIVED_FIELDS[:4]]
    # Full power 1.805 to 2.205 s, then a linear ramp to 0 over 0.1 s (1 kHz samples):
    # 90% of the peak is passed 0.01 s into the ramp and 10% at 0.09 s.
    assert derived == pytest.approx([1.805, 0.41, 0.08, 4.0], abs=0.0015)
    # A step rises once, so no rise rate is defined (D-77).
    assert row["light_rises_derived"] == 1.0 and np.isnan(row["modulation_hz_derived"])
    s = _load(raw)
    assert _reasons(s, 2)["modulation_hz_derived"] == "no_modulation"


def test_modulated_light_is_followed_to_within_one_cycle(raw: dict[str, Path]) -> None:
    row = _row(_load(raw), 3)
    onset, full, ramp, peak, rises, rate = (row[name] for name in DERIVED_FIELDS)
    assert 1.8 <= onset <= 1.805
    # 0.6 s of a 40 Hz sinusoid rises 24 times. Over the window from onset to light off,
    # which ends a little before 2.4 s, the rate comes out near 40 Hz.
    assert rises == 24.0 and rate == pytest.approx(40.0, abs=1.0)
    assert 2.375 <= onset + full <= 2.4  # the last crest of a 40 Hz sinusoid ending at 2.4 s
    assert ramp < 0.025 and peak == pytest.approx(12.0, abs=0.05)


def test_missing_and_infinite_traces_get_reasons(raw: dict[str, Path]) -> None:
    s = _load(raw)
    assert {_reasons(s, 4)[name] for name in DERIVED_FIELDS} == {"trace_missing"}
    assert {_reasons(s, 6)[name] for name in DERIVED_FIELDS} == {"trace_not_finite"}
    assert _reasons(s, 2)["perturbation_power"] == "no_power_token"
    assert _reasons(s, 2)["perturbation_onset_s_inferred"] == "derived_instead"
    assert _reasons(s, 5)["t_sample_start"] == "not_stored"


def test_spikes_are_timed_from_their_trial_start(raw: dict[str, Path]) -> None:
    s = _load(raw)
    assert s.spike_trial_id.tolist() == [1, 1, 2, 2, 3, 5, 6]
    assert s.spike_time_s == pytest.approx([0.6, 2.0, 0.6, 2.0, 1.0, 0.5, -0.02])


def test_exclusions_e5_e6_and_e7(raw: dict[str, Path]) -> None:
    masks = li2016.analysis_exclusions(_load(raw))
    assert np.flatnonzero(masks["E5"]).tolist() == [4, 5]  # rows of trials 5 and 6
    assert np.flatnonzero(masks["E6"]).tolist() == [3]  # trial 4, code -2
    # Trial 4 is performing, carries a code and has no trace: no measured light (D-67).
    # Trial 6 has no finite trace too, but it is not performing, so E5 holds it.
    assert np.flatnonzero(masks["E7"]).tolist() == [3]


def test_e8_excludes_a_trace_that_ends_before_the_light(raw: dict[str, Path]) -> None:
    s = _load(raw)
    assert not li2016.analysis_exclusions(s)["E8"].any()
    # Trial 7 as if its trace stopped before its light did (T-L26, D-80).
    rows = [
        *s.nan_reasons.tolist(),
        (7, "perturbation_full_power_s_derived", "trace_ends_before_off"),
    ]
    reasons = table(
        NAN_REASON_FIELDS, {k: [r[i] for r in rows] for i, k in enumerate(NAN_REASON_FIELDS)}
    )
    s = dataclasses.replace(s, nan_reasons=reasons)
    assert np.flatnonzero(li2016.analysis_exclusions(s)["E8"]).tolist() == [6]
    assert li2016.ANALYSIS_EXCLUSIONS["E8"][0] == "D-80"


def test_a_callosotomy_session_is_excluded_by_s1(raw: dict[str, Path]) -> None:
    s = _load(raw)
    assert s.sidecar.surgery == "callosotomy"
    assert li2016.session_exclusions(s) == {"S1": True}


@pytest.mark.parametrize(
    ("rel", "power", "expected"),
    [
        (np.empty(0), np.empty(0), "trace_missing"),
        (np.arange(3.0), np.full(3, np.nan), "trace_not_finite"),
        (np.arange(3.0), np.array([0.0, 0.05, 0.0]), "no_light_in_trace"),
    ],
    ids=["no samples", "not finite", "below the floor"],
)
def test_derive_light_gives_a_reason_when_there_is_no_light(
    rel: Any, power: Any, expected: Any
) -> None:
    assert li2016.derive_light(rel, power) == expected


def test_derive_light_on_a_short_step_and_on_pulses() -> None:
    step = li2016.derive_light(np.arange(5.0), np.array([0.0, 2.0, 2.0, 1.0, 0.0]))
    assert not isinstance(step, str)
    assert step[:5] == (1.0, 1.0, 1.0, 2.0, 1.0) and np.isnan(step[5])
    t = np.arange(0, 1, 0.001)
    on = (t >= 0.2) & (t < 0.7)
    power = np.where(on, 3.0 * (0.5 - 0.5 * np.cos(2 * np.pi * 20 * (t - 0.2))), 0.0)
    pulses = li2016.derive_light(t, power)
    assert not isinstance(pulses, str)
    assert pulses[4] == 10.0 and pulses[5] == pytest.approx(20.0, abs=1.0)


def test_noise_at_the_ten_percent_line_is_not_counted_as_rises() -> None:
    t = np.arange(0, 1, 0.0001)  # 10 kHz, as in the CRCNS files (T-L25)
    step = np.where((t >= 0.2) & (t < 0.6), 4.0, 0.0)
    ramp = (t >= 0.6) & (t < 0.7)
    step[ramp] = 4.0 * (0.7 - t[ramp]) / 0.1
    near = np.flatnonzero((t >= 0.689) & (t < 0.691))  # where the ramp crosses 10%
    step[near] = np.where(np.arange(near.size) % 2, 0.3, 0.5)
    light = li2016.derive_light(t, step)
    assert not isinstance(light, str)
    assert light[4] == 1.0 and np.isnan(light[5])
    on = (t >= 0.2) & (t < 0.8)
    sine = np.where(on, 4.0 * (0.5 - 0.5 * np.cos(2 * np.pi * 40 * (t - 0.2))), 0.0)
    sine += np.where(on, 0.2 * (-1.0) ** np.arange(t.size), 0.0)  # chatter on every edge
    light = li2016.derive_light(t, sine)
    assert not isinstance(light, str)
    assert light[4] == 24.0 and light[5] == pytest.approx(40.0, abs=1.0)


@pytest.mark.parametrize(("gap_s", "rises"), [(0.0019, 1.0), (0.0021, 2.0)])
def test_a_rise_needs_two_ms_below_the_line_before_it(gap_s: float, rises: float) -> None:
    t = np.arange(0, 0.1, 0.0001)
    power = np.where((t >= 0.02) & (t < 0.04), 4.0, 0.0)
    power[(t >= 0.04 + gap_s - 1e-9) & (t < 0.06)] = 4.0
    light = li2016.derive_light(t, power)
    assert not isinstance(light, str) and light[4] == rises


def test_a_trace_that_stops_with_the_light_on_keeps_only_its_onset() -> None:
    t = np.arange(0, 1, 0.001)
    light = li2016.derive_light(t, np.where(t >= 0.5, 4.0, 0.0))
    assert not isinstance(light, str)
    assert light[0] == pytest.approx(0.5) and all(np.isnan(v) for v in light[1:])
    why = li2016._Reasons()
    row = li2016._derived_row(7, light, why)
    assert row["perturbation_onset_s_derived"] == pytest.approx(0.5)
    assert set(why.cols["reason"]) == {"trace_ends_before_off"} and len(why.cols["reason"]) == 5
    # A sinusoid cut off in a trough: the trace is below the line at its end, but for less
    # time than the light paused between rises, so light off is not known.
    t = np.arange(0, 0.5, 0.0001)
    sine = np.where(t >= 0.2, 4.0 * (0.5 - 0.5 * np.cos(2 * np.pi * 40 * (t - 0.2))), 0.0)
    cut = li2016.derive_light(t[t < 0.4985], sine[t < 0.4985])
    assert not isinstance(cut, str) and all(np.isnan(v) for v in cut[1:])
    whole = li2016.derive_light(t, np.where(t < 0.45, sine, 0.0))
    assert not isinstance(whole, str) and whole[4] == 10.0


def test_parse_codes_reads_sites_and_keeps_lines() -> None:
    codes = li2016.parse_codes(np.array([
        '"0"--non-stimulation trials;',
        '"7"--  Bilateral; Early delay; 1 spot, 800ms (200ms ramp offset);',
        '"11"-- CCX, Right ALM (contralateral); Early delay; 1 spot, 800ms (200ms ramp offset);',
        '"NaN and others"--discard',
    ]))  # fmt: skip
    assert {c: site for c, (site, _) in codes.items()} == {7: "alm_both", 11: "alm_right"}
    assert li2016.code_of(codes[11][1]) == 11 and li2016.code_of("") == 0


def test_units_recording_counts_the_units_spanning_each_trial(raw: dict[str, Path]) -> None:
    # Unit 1 spans trials 1 to 2 (its spike past the last trial is dropped) and unit 2
    # spans trials 3 to 6, so trial 7 has no unit recording.
    assert _load(raw).trials["units_recording"].tolist() == [1, 1, 1, 1, 1, 1, 0]
