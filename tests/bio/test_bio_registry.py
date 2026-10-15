"""The dataset registry, the checksum manifest, the load guard and verify_manifest.py."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from pydantic import ValidationError

from intention.bio.data.registry import (
    MANIFEST_PATH,
    REGISTRY_PATH,
    REPO_ROOT,
    DatasetEntry,
    Manifest,
    ManifestError,
    Registry,
    check_relative,
    load_manifest,
    load_registry,
    record_files,
    require_verified,
    save_manifest,
    save_registry,
    unlisted_on_disk,
    verify,
)

ENTRY: dict[str, Any] = {
    "name": "A synthetic dataset",
    "citation": "Nobody (2026) A synthetic dataset",
    "doi": "10.0000/example",
    "repository_url": "https://example.org/dataset",
    "licence": "CC BY 4.0",
    "licence_url": "https://creativecommons.org/licenses/by/4.0/",
    "local_path": "data/raw/synthetic",
}


def _raw(tmp_path: Path) -> tuple[Path, Path, list[str]]:
    """A raw folder with two files of one dataset, and a manifest listing both."""
    raw = tmp_path / "raw"
    (raw / "synthetic" / "sub").mkdir(parents=True)
    (raw / "synthetic" / "a.mat").write_bytes(b"alpha")
    (raw / "synthetic" / "sub" / "b.nwb").write_bytes(b"bravo bravo")
    paths = ["synthetic/a.mat", "synthetic/sub/b.nwb"]
    manifest_path = tmp_path / "manifest.json"
    save_manifest(record_files(Manifest(), raw, paths), manifest_path)
    return raw, manifest_path, paths


def test_the_committed_registry_and_manifest_are_valid() -> None:
    load_registry(REGISTRY_PATH)
    manifest = load_manifest(MANIFEST_PATH)
    # The manifest is excluded from the secret scan, so its schema must leave no room for
    # anything except paths, SHA-256 digests and sizes (Manifest forbids extra fields).
    assert set(manifest.model_dump()) == {"files"}


def test_git_tracks_no_data_file() -> None:
    """Only the registry and the manifest may be committed under data/ (ADR-0010)."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "data"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
        ).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    assert set(out) <= {"data/registry.yaml", "data/manifest.json"}


def test_registry_round_trips_with_its_header(tmp_path: Path) -> None:
    path = tmp_path / "registry.yaml"
    registry = Registry(datasets={"synthetic": DatasetEntry.model_validate(ENTRY)})
    save_registry(registry, path)
    assert path.read_text().startswith("# One entry per dataset (ADR-0010).")
    assert load_registry(path) == registry


@pytest.mark.parametrize(
    "change",
    [
        {"local_path": "/Users/someone/data"},
        {"local_path": "data/processed/synthetic"},
        {"local_path": "data/raw/../../etc"},
        {"repository_url": "http://example.org"},
        {"unknown_field": 1},
        {"total_bytes": -1},
    ],
)
def test_a_registry_entry_is_validated(change: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        DatasetEntry.model_validate({**ENTRY, **change})


def test_dataset_keys_must_be_safe_names() -> None:
    with pytest.raises(ValidationError, match="dataset keys"):
        Registry.model_validate({"datasets": {"../x": ENTRY}})


@pytest.mark.parametrize(
    "path", ["../x/y", "/abs/y", "synthetic", "synthetic/../y", "a\\b/c", "synthetic/./y", "/y"]
)
def test_manifest_paths_cannot_escape(path: str) -> None:
    with pytest.raises(ValueError, match="manifest paths"):
        check_relative(path)


def test_a_manifest_rejects_anything_but_checksums_and_sizes() -> None:
    with pytest.raises(ValidationError):
        Manifest.model_validate({"files": {"s/a": {"sha256": "x" * 64, "bytes": 1}}})
    with pytest.raises(ValidationError):
        Manifest.model_validate({"files": {}, "note": "anything"})
    with pytest.raises(ValidationError):
        Manifest.model_validate({"files": {"s/a": {"sha256": "0" * 64, "bytes": 1, "k": "v"}}})


def test_verify_accepts_matching_files(tmp_path: Path) -> None:
    raw, manifest_path, paths = _raw(tmp_path)
    manifest = load_manifest(manifest_path)
    assert manifest.files["synthetic/a.mat"].bytes == 5
    assert manifest.dataset_files("synthetic") == paths
    report = verify(manifest, raw, paths)
    assert report.ok and report.verified == paths and report.failures() == []
    require_verified(paths, manifest_path=manifest_path, raw_root=raw)


def test_verify_names_each_kind_of_failure(tmp_path: Path) -> None:
    raw, manifest_path, paths = _raw(tmp_path)
    (raw / "synthetic" / "a.mat").write_bytes(b"alphA")  # same size, other content
    (raw / "synthetic" / "sub" / "b.nwb").write_bytes(b"short")
    (raw / "synthetic" / "c.mat").write_bytes(b"new")
    report = verify(load_manifest(manifest_path), raw, [*paths, "synthetic/c.mat"])
    assert not report.ok
    assert report.wrong_sha256 == ["synthetic/a.mat"]
    assert report.wrong_size == ["synthetic/sub/b.nwb"]
    assert report.not_listed == ["synthetic/c.mat"]
    (raw / "synthetic" / "a.mat").unlink()
    assert verify(load_manifest(manifest_path), raw, paths).missing == ["synthetic/a.mat"]


def test_nothing_to_verify_is_not_a_pass(tmp_path: Path) -> None:
    raw, manifest_path, _ = _raw(tmp_path)
    report = verify(load_manifest(manifest_path), raw, [])
    assert not report.ok and report.failures() == ["no files to verify"]


@pytest.mark.parametrize("damage", ["change", "delete", "unlisted"])
def test_the_load_guard_refuses_on_any_mismatch(tmp_path: Path, damage: str) -> None:
    raw, manifest_path, paths = _raw(tmp_path)
    target = raw / "synthetic" / "a.mat"
    if damage == "change":
        target.write_bytes(b"ALPHA")
    elif damage == "delete":
        target.unlink()
    else:
        (raw / "synthetic" / "c.mat").write_bytes(b"new")
        paths = [*paths, "synthetic/c.mat"]
    with pytest.raises(ManifestError, match="refusing to read raw data"):
        require_verified(paths, manifest_path=manifest_path, raw_root=raw)


def test_unlisted_files_on_disk_are_found(tmp_path: Path) -> None:
    raw, manifest_path, _ = _raw(tmp_path)
    (raw / "synthetic" / ".DS_Store").write_bytes(b"")
    (raw / "synthetic" / "sub" / "extra.txt").write_bytes(b"x")
    found = unlisted_on_disk(load_manifest(manifest_path), raw, "synthetic")
    assert found == ["synthetic/sub/extra.txt"]
    assert unlisted_on_disk(load_manifest(manifest_path), raw, "absent") == []


def _script() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "verify_manifest.py"
    spec = importlib.util.spec_from_file_location("verify_manifest", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_verify_manifest_script_exit_codes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    raw, manifest_path, _ = _raw(tmp_path)
    run = _script().main
    common = ["--manifest", str(manifest_path), "--raw-root", str(raw)]
    assert run(common) == 0
    assert "synthetic: 2 of 2 listed files verified, ok" in capsys.readouterr().out
    assert run([*common, "--dataset", "other"]) == 1
    assert "no files to verify" in capsys.readouterr().out
    (raw / "synthetic" / "a.mat").write_bytes(b"ALPHA")
    assert run(common) == 1
    assert "synthetic/a.mat: SHA-256 differs from the manifest" in capsys.readouterr().out
    empty = tmp_path / "empty.json"
    save_manifest(Manifest(), empty)
    assert run(["--manifest", str(empty), "--raw-root", str(raw)]) == 0


@pytest.mark.data("no_such_dataset")
def test_the_data_marker_skips_without_raw_data() -> None:
    pytest.fail("a test marked data ran although data/raw/no_such_dataset/ does not exist")
