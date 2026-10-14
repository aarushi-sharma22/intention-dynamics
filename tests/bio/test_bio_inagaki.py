"""The Inagaki 2019 loader and the data-card builder, on the synthetic MATLAB fixtures."""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

from intention.bio.data import inagaki2019
from intention.bio.data.format import Session, problems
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
    }  # fmt: skip
    early = _row(s, 4)
    assert (early["outcome"], early["lick_side_actual"]) == ("early_lick", "left")
    assert early["delay_length_s"] == pytest.approx(2.75)
    blank = _row(s, 5)  # empty labels and all-zero timings (T-I08)
    assert (blank["outcome"], blank["lick_side_instructed"], blank["perturbed"]) == (
        "unknown", "unknown", False,
    )  # fmt: skip
    assert _reasons(s, 5)["t_go"] == "placeholder_zero"
    assert _reasons(s, 5)["delay_length_s"] == "placeholder_zero"
    weak = _row(s, 6)
    assert (weak["outcome"], weak["lick_side_actual"]) == ("no_response", "none")
    assert weak["perturbation_power"] == pytest.approx(0.05)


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
