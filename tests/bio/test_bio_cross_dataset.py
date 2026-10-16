"""The cross-dataset page builder, on the synthetic CRCNS session."""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path
from types import ModuleType

import pytest

from intention.bio.data import li2016
from intention.bio.data.format import Session
from intention.bio.data.registry import REPO_ROOT, Manifest, record_files, save_manifest

FIXTURES = Path(__file__).parent / "fixtures" / "li2016"
SESSION = f"{li2016.SESSION_DIR}/data_structure_ANM000001_20200101.mat"


@pytest.fixture
def session(tmp_path: Path) -> Session:
    root = tmp_path / "raw"
    shutil.copytree(FIXTURES / "crcns", root / "li2016" / "crcns")
    manifest = tmp_path / "manifest.json"
    save_manifest(record_files(Manifest(), root, li2016.source_paths(SESSION)), manifest)
    return li2016.load_session(SESSION, raw_root=root, manifest_path=manifest)


@pytest.fixture
def page() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "build_cross_dataset.py"
    spec = importlib.util.spec_from_file_location("build_cross_dataset", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_li_column_counts_from_the_session(page: ModuleType, session: Session) -> None:
    col = page.summarise("li2016", [session])
    assert (col["sessions"], col["trials"], col["silenced trials"]) == ("1", "7", "5")
    assert col["performing flag"] == "yes 5, no 2"
    assert col["units by cell type"] == "pyramidal 1, unclassified 1"
    assert col["silencing window measured from a laser trace"] == "3 trials"
    assert col["silencing window inferred from a label"] == "0 trials"
    rules = col["analysis exclusions"]
    assert rules.startswith("E5, 2 trials: ") and "<br>E6, 1 trials: " in rules
    assert "CRCNS" in col["source"]


def test_the_page_stops_without_processed_sessions(page: ModuleType, tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="holds no processed sessions"):
        page.build(tmp_path)
