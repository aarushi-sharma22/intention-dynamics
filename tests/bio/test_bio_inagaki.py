"""The Inagaki 2019 loader and the data-card builder, on the synthetic MATLAB fixtures."""

from __future__ import annotations

import importlib.util
import re
import shutil
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

from intention.bio.data import inagaki2019
from intention.bio.data.format import DERIVED_FIELDS, INFERRED_FIELDS, Session, problems
from intention.bio.data.registry import (
    REPO_ROOT,
    DatasetEntry,
    Manifest,
    ManifestError,
    Registry,
    record_files,
    save_manifest,
    save_registry,
)

FIXTURES = Path(__file__).parent / "fixtures" / "inagaki2019"
FIXED = "inagaki2019/SiliconProbeData/FixedDelayTask/TS001_010120_units.mat"
RANDOM = "inagaki2019/SiliconProbeData/RandomDelayTask/withPerturbation/TS002_010220_units.mat"


@pytest.fixture
def raw(tmp_path: Path) -> dict[str, Path]:
    """The fixtures copied into a raw folder, with a manifest and a registry entry."""
    root = tmp_path / "raw"
    shutil.copytree(FIXTURES, root / "inagaki2019")
    files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    manifest = tmp_path / "manifest.json"
    save_manifest(record_files(Manifest(), root, files), manifest)
    registry = tmp_path / "registry.yaml"
    entry = DatasetEntry(
        name="synthetic", citation="none", doi="none", repository_url="https://example.org",
        licence="none", licence_url="https://example.org", local_path="data/raw/inagaki2019",
        date_downloaded="2026-10-14", downloaded_by="test",
    )  # fmt: skip
    save_registry(Registry(datasets={"inagaki2019": entry}), registry)
    return {"root": root, "manifest": manifest, "registry": registry, "tmp": tmp_path}


def _load(raw: dict[str, Path], relative: str) -> Session:
    return inagaki2019.load_session(
        relative, raw_root=raw["root"], manifest_path=raw["manifest"], repo=REPO_ROOT
    )


def _row(session: Session, trial: int) -> dict[str, Any]:
    t = session.trials
    i = int(np.flatnonzero(t["trial_id"] == trial)[0])
    return {name: t[name][i].item() for name in t.dtype.names}


def _reasons(session: Session, trial: int) -> dict[str, str]:
    return {f: r for t, f, r in session.nan_reasons.tolist() if t == trial}


def _inferred(row: dict[str, Any]) -> tuple[float, ...]:
    return tuple(row[name] for name in INFERRED_FIELDS)


def test_the_fixed_delay_session_maps_every_label(raw: dict[str, Path]) -> None:
    s = _load(raw, FIXED)
    assert problems(s) == []
    assert s.sidecar.session_id == "TS001_010120" and s.sidecar.subject_id == "TS001"
    assert s.sidecar.session_date == "2020-01-01"
    assert s.units["unit_id"].tolist() == ["TS001_010120_u001", "TS001_010120_u002"]
    assert s.units["hemisphere"].tolist() == ["unknown", "unknown"]
    assert len(s.spike_time_s) == 11

    first = _row(s, 1)
    assert (first["lick_side_instructed"], first["lick_side_actual"], first["outcome"]) == (
        "left", "left", "correct",
    )  # fmt: skip
    assert first["delay_length_s"] == pytest.approx(2.0)
    wrong = _row(s, 3)  # IR: a right trial licked left, silenced at 0.3 mW
    assert (wrong["lick_side_actual"], wrong["outcome"], wrong["perturbation_site"]) == (
        "left", "incorrect", "alm_both",
    )  # fmt: skip
    assert wrong["perturbation_power"] == pytest.approx(0.3)
    assert _reasons(s, 3) == {
        "perturbation_onset_s": "not_recoverable", "perturbation_offset_s": "not_recoverable",
        **{name: "no_trace" for name in DERIVED_FIELDS},
    }  # fmt: skip
    assert s.units["cell_type"].tolist() == ["unknown", "unknown"]
    assert set(s.sidecar.derived_fields) == set(DERIVED_FIELDS)
    assert _inferred(wrong) == pytest.approx((2.35, 0.6, 0.4, 40.0))  # D-38: onset = Delay_start
    early = _row(s, 4)  # an early-lick trial silenced at 0.2 mW
    assert (early["outcome"], early["lick_side_actual"]) == ("early_lick", "left")
    assert early["delay_length_s"] == pytest.approx(2.75)
    assert early["perturbation_power"] == pytest.approx(0.2)
    assert {_reasons(s, 4)[f] for f in INFERRED_FIELDS[:3]} == {"early_lick_reference_unknown"}
    assert early["modulation_hz_inferred"] == 40.0  # the label's protocol, not its timing (D-79)
    blank = _row(s, 5)  # empty labels and all-zero timings (T-I08)
    assert (blank["outcome"], blank["lick_side_instructed"], blank["perturbed"]) == (
        "unknown", "unknown", False,
    )  # fmt: skip
    assert _reasons(s, 5)["t_go"] == "zero_in_file"
    assert _reasons(s, 5)["delay_length_s"] == "zero_in_file"
    assert _reasons(s, 5)["perturbation_power"] == "not_perturbed"
    weak = _row(s, 6)
    assert (weak["outcome"], weak["lick_side_actual"]) == ("no_response", "none")
    assert weak["perturbation_power"] == pytest.approx(0.05)
    assert _inferred(weak) == pytest.approx((2.35, 0.6, 0.4, 40.0))
    assert set(s.sidecar.inferred_fields) == set(INFERRED_FIELDS)
    assert "D1 cross-check passed on 6 trials" in s.sidecar.notes


def test_the_random_delay_session_keeps_unmapped_values_as_nan(raw: dict[str, Path]) -> None:
    s = _load(raw, RANDOM)
    assert problems(s) == []
    assert [round(float(d), 2) for d in s.trials["delay_length_s"][:3]] == [0.5, 2.0, 2.0]
    tag = _row(s, 4)  # a phototagging trial with an empty response and no go cue
    assert (tag["perturbation_site"], tag["outcome"], tag["lick_side_instructed"]) == (
        "alm_left", "unknown", "left",
    )  # fmt: skip
    assert np.isnan(tag["perturbation_power"])
    assert _reasons(s, 4)["t_go"] == "not_stored"
    assert _reasons(s, 4)["perturbation_power"] == "no_power_token"
    assert _inferred(_row(s, 3)) == pytest.approx((2.6, 0.6, 0.4, 40.0))
    assert _row(s, 3)["perturbation_power"] == pytest.approx(0.1)
    latter = _row(s, 7)  # half_delay_latter: onset = Delay_start + 1.0 s (D-38)
    assert _inferred(latter) == pytest.approx((3.6, 0.6, 0.4, 40.0))
    expected = {  # trial -> (site, power reason, inferred reason)
        4: ("alm_left", "no_power_token", "protocol_not_described"),
        5: ("_no_sound", "no_power_token", "protocol_not_described"),
        6: ("alm_left", "power_token_undefined", "protocol_not_described"),
        7: ("alm_both", "power_token_undefined", None),
        8: ("alm_both", "power_token_undefined", "protocol_not_described"),
    }
    for trial, (site, power_reason, timing_reason) in expected.items():
        why = _reasons(s, trial)
        assert _row(s, trial)["perturbation_site"] == site
        assert why["perturbation_power"] == power_reason
        assert why.get("perturbation_onset_s_inferred") == timing_reason
        assert why.get("modulation_hz_inferred") == timing_reason
    assert "1 perturbed trials carry a NaN stim_trial_vector" in s.sidecar.notes


def test_analysis_exclusions_follow_the_rulings(raw: dict[str, Path]) -> None:
    def excluded(relative: str) -> dict[str, list[int]]:
        s = _load(raw, relative)
        masks = inagaki2019.analysis_exclusions(s)
        return {k: s.trials["trial_id"][m].tolist() for k, m in masks.items()}

    assert excluded(FIXED) == {"E1": [5], "E2": [], "E3": [6], "E4": []}
    assert excluded(RANDOM) == {"E1": [4], "E2": [5], "E3": [], "E4": [6]}


def test_opsin_status_comes_from_the_si_tables(raw: dict[str, Path]) -> None:
    """D-49: a genotype without Ai32 is reported as unclear, quoting the table."""
    fixed, rand = _load(raw, FIXED), _load(raw, RANDOM)
    assert fixed.sidecar.opsin_status == "Ai32 per SI tables"
    assert rand.sidecar.opsin_status == "unclear: SI table 3 lists PV-ires-cre without Ai32"
    assert [f.path for f in fixed.sidecar.source_files] == [
        FIXED, "inagaki2019/SiliconProbeData/FixedDelayTask/SI_table_2_bialteral_perturb.xlsx",
    ]  # fmt: skip
    table = inagaki2019.si_table_of(FIXED)
    status = inagaki2019.opsin_status("ZZ999_010120", table, raw["root"])
    assert status == "not determinable: SI table 2 has no row for this session"


@pytest.mark.parametrize(
    "case",
    [
        ("Trial_types_of_response_vector", 2, 2.0, "Trial_types_of_response_vector on trials [2]"),
        ("stim_trial_vector", 3, 0.0, "stim_trial_vector on trials [3]"),
        ("stim_trial_vector", 1, 4.0, "stim_trial_vector on trials [1]"),
    ],
    ids=["response code", "perturbed with code 0", "undisturbed with a code"],
)
def test_the_loader_refuses_codes_that_disagree_with_labels(
    raw: dict[str, Path], monkeypatch: pytest.MonkeyPatch, case: tuple[str, int, float, str]
) -> None:
    """Loader decision D1: the numeric codes are cross-checked against the text labels."""
    field, trial, value, which = case
    real = inagaki2019.loadmat

    def tampered(*args: Any, **kwargs: Any) -> Any:
        data = real(*args, **kwargs)
        for unit in data["unit"]:  # every unit, so the units still agree with each other
            codes = np.array(getattr(unit.Behavior, field), dtype=float)
            codes[trial - 1] = value
            setattr(unit.Behavior, field, codes)
        return data

    monkeypatch.setattr(inagaki2019, "loadmat", tampered)
    with pytest.raises(inagaki2019.InagakiError, match=re.escape(which)):
        _load(raw, FIXED)


def test_the_loader_refuses_a_file_that_differs_from_the_manifest(
    raw: dict[str, Path],
) -> None:
    target = raw["root"] / FIXED
    data = bytearray(target.read_bytes())
    data[-1] ^= 0xFF
    target.write_bytes(bytes(data))
    with pytest.raises(ManifestError, match="refusing to read raw data"):
        _load(raw, FIXED)


def test_the_loader_refuses_units_that_disagree_on_trials(
    raw: dict[str, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    real = inagaki2019.loadmat

    def tampered(*args: Any, **kwargs: Any) -> Any:
        data = real(*args, **kwargs)
        data["unit"][1].Behavior.Cue_start = data["unit"][1].Behavior.Cue_start + 1
        return data

    monkeypatch.setattr(inagaki2019, "loadmat", tampered)
    with pytest.raises(
        inagaki2019.InagakiError, match=r"differs from unit 1 in Behavior\.Cue_start"
    ):
        _load(raw, FIXED)


def test_raw_fields_lists_every_path(raw: dict[str, Path]) -> None:
    fields = inagaki2019.raw_fields(
        [FIXED, RANDOM], raw_root=raw["root"], manifest_path=raw["manifest"]
    )
    by_path = {f.path: f for f in fields}
    assert by_path["unit"].size == "1 x 2"
    assert by_path["unit.Behavior.delay_dur"].files == 1
    assert by_path["unit.shank"].values == "1, 2"
    assert by_path["unit.Trial_info.Trial_types"].matlab_class == "cell"


def _script(name: str) -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_card_builds_end_to_end_on_the_fixtures(raw: dict[str, Path]) -> None:
    common = ["--raw-root", str(raw["root"]), "--manifest", str(raw["manifest"])]
    processed = raw["tmp"] / "processed"
    process = _script("process_sessions").main
    assert process(["inagaki2019", *common, "--out", str(processed)]) == 0
    assert sorted(p.name for p in (processed / "inagaki2019").iterdir()) == [
        "TS001_010120.json", "TS001_010120.npz", "TS002_010220.json", "TS002_010220.npz",
    ]  # fmt: skip
    assert process(["inagaki2019", *common, "--out", str(processed)]) == 0  # all up to date

    cards = raw["tmp"] / "cards"
    (cards / "sources").mkdir(parents=True)
    shutil.copy(REPO_ROOT / "reports/data_cards/sources/inagaki2019.yaml", cards / "sources")
    build = _script("build_data_cards").main
    args = [*common, "--registry", str(raw["registry"]), "--processed", str(processed)]
    assert build(["inagaki2019", *args, "--out", str(cards)]) == 0
    text = (cards / "inagaki2019.md").read_text()
    for heading in ("## 1. The experiment", "## 2. The data dictionary", "## 3. The sessions",
                    "## 4. One session in detail", "## 5. Figures", "## 6. What is missing",
                    "## 7. Glossary"):  # fmt: skip
        assert heading in text
    assert "| TS001_010120 | FixedDelayTask | TS001 | 2020-01-01 | 2 | 6 | 1 | 1 | 0 | 1 |" in text
    assert "2 (equal)" in text
    figures = sorted(p.name for p in (cards / "figures").iterdir())
    assert figures == [f"inagaki2019_{k}.png" for k in ("a", "b", "c", "d1", "d2", "timeline")]
