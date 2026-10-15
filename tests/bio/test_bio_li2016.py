"""The Li 2016 DANDI reader, on a synthetic NWB session written by make_fixtures.py."""

from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import pytest

from intention.bio.data import li2016
from intention.bio.data.registry import Manifest, ManifestError, record_files, save_manifest

FIXTURES = Path(__file__).parent / "fixtures" / "li2016"
SESSION = "li2016/sub-000001/sub-000001_ses-20200101_behavior+ecephys+ogen.nwb"


@pytest.fixture
def raw(tmp_path: Path) -> dict[str, Path]:
    root = tmp_path / "raw"
    shutil.copytree(FIXTURES, root / "li2016")
    manifest = tmp_path / "manifest.json"
    save_manifest(record_files(Manifest(), root, [SESSION]), manifest)
    return {"root": root, "manifest": manifest}


def _read(raw: dict[str, Path]) -> li2016.DandiSession:
    return li2016.read_dandi(SESSION, raw_root=raw["root"], manifest_path=raw["manifest"])


def test_session_metadata_comes_from_the_file(raw: dict[str, Path]) -> None:
    s = _read(raw)
    assert (s.session_id, s.subject_id, str(s.session_date)) == (
        "sub-000001_ses-20200101", "000001", "2020-01-01",
    )  # fmt: skip
    assert s.opsin_status == (
        "ReaChR per the NWB subject genotype (PV-ires-Cre x rosa-Cag-lsl-ReaChR-mCitrine)"
    )
    assert s.units["unit_id"] == ["sub-000001_ses-20200101_u000", "sub-000001_ses-20200101_u001"]
    assert s.units["hemisphere"] == ["left", "left"]
    assert s.units["channel"] == [1, 3]  # electrode ids of rows 1 and 3
    assert all(np.isnan(s.units["depth_um"]))


def test_trial_labels_map_by_the_loader_decisions(raw: dict[str, Path]) -> None:
    t = _read(raw).trials
    assert t["outcome"] == [
        "unknown",
        "correct",
        "incorrect",
        "no_response",
        "early_lick",
        "unknown",
    ]
    assert t["lick_side_instructed"] == ["unknown", "left", "right", "left", "right", "unknown"]
    assert t["lick_side_actual"] == ["unknown", "left", "left", "none", "right", "unknown"]
    assert t["t_sample_start"][1:5] == pytest.approx([0.5] * 4)
    assert t["delay_length_s"][1:5] == pytest.approx([1.3] * 4)


def test_non_performing_trials_have_no_stored_timing(raw: dict[str, Path]) -> None:
    s = _read(raw)
    why = {(t, f): r for t, f, r in zip(*s.nan_reasons.values(), strict=True)}
    for trial in (0, 5):  # the two non-performing trials. pynwb numbers trials from 0
        for name in ("t_sample_start", "t_delay_start", "t_go", "delay_length_s"):
            assert why[trial, name] == "not_stored"
    assert len(why) == 8


def test_spikes_are_relative_to_their_trial_and_outsiders_are_counted(raw: dict[str, Path]) -> None:
    s = _read(raw)
    # Unit 0 spikes at 10.6, 12.0, 21.0, 45.0 and 57.0 s. 57.0 lies in no trial window.
    assert s.dropped_spikes == 1
    first = s.spike_unit_index == 0
    assert s.spike_trial_id[first].tolist() == [1, 1, 2, 4]  # the file's own trial ids
    assert s.spike_time_s[first] == pytest.approx([0.6, 2.0, 1.0, 5.0])
    assert "1 of 8 spikes lie outside every trial window" in s.notes[-1]


def test_the_reader_refuses_a_file_that_differs_from_the_manifest(raw: dict[str, Path]) -> None:
    target = raw["root"] / SESSION
    data = bytearray(target.read_bytes())
    data[-1] ^= 0xFF
    target.write_bytes(bytes(data))
    with pytest.raises(ManifestError):
        _read(raw)


@pytest.mark.parametrize(
    ("genotype", "expected"),
    [
        ("VGAT-ChR2-EYFP", "VGAT-ChR2 per the NWB subject genotype (VGAT-ChR2-EYFP)"),
        ("wild type", "not determinable: the NWB subject genotype reads 'wild type'"),
    ],
)
def test_opsin_status_names_the_opsin_or_says_it_cannot(genotype: str, expected: str) -> None:
    assert li2016.opsin_status(genotype) == expected
