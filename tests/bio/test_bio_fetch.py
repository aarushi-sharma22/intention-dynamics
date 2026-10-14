"""Download helpers: MD5 checks, local copies and safe zip extraction."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

import pytest

from intention.bio.data.fetch import (
    FetchError,
    copy_local,
    extract_zip,
    is_macos_metadata,
    md5_file,
)


def _zip(path: Path, members: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return path


def test_extract_skips_macos_metadata_and_is_idempotent(tmp_path: Path) -> None:
    archive = _zip(
        tmp_path / "a.zip",
        {
            "Data/x.mat": b"x",
            "Data/sub/y.m": b"yy",
            "Data/.DS_Store": b"",
            "__MACOSX/Data/._x.mat": b"",
        },
    )
    dest = tmp_path / "out"
    kept, skipped = extract_zip(archive, dest)
    assert kept == ["Data/sub/y.m", "Data/x.mat"]
    assert skipped == ["Data/.DS_Store", "__MACOSX/Data/._x.mat"]
    assert not (dest / "__MACOSX").exists()
    before = (dest / "Data/x.mat").stat().st_mtime_ns
    assert extract_zip(archive, dest)[0] == kept  # nothing rewritten
    assert (dest / "Data/x.mat").stat().st_mtime_ns == before


@pytest.mark.parametrize("name", ["../escape.mat", "/abs.mat", "a/../../b.mat", "C:/x.mat"])
def test_extract_refuses_unsafe_member_names(tmp_path: Path, name: str) -> None:
    archive = _zip(tmp_path / "bad.zip", {"ok.mat": b"1", name: b"2"})
    with pytest.raises(FetchError, match="refusing"):
        extract_zip(archive, tmp_path / "out")
    assert not (tmp_path / "out").exists()  # every name is checked before any write


def test_macos_metadata_names() -> None:
    assert is_macos_metadata("__MACOSX/a/._b.mat")
    assert is_macos_metadata("a/.DS_Store")
    assert is_macos_metadata("a/._b")
    assert not is_macos_metadata("a/b.mat")


def test_copy_local_checks_size_and_md5(tmp_path: Path) -> None:
    source = tmp_path / "src.zip"
    source.write_bytes(b"payload")
    md5 = hashlib.md5(b"payload", usedforsecurity=False).hexdigest()
    assert md5_file(source) == md5
    dest = tmp_path / "raw" / "src.zip"
    copy_local(source, dest, size=7, md5=md5)
    assert dest.read_bytes() == b"payload"
    with pytest.raises(FetchError, match="differs from the repository"):
        copy_local(source, tmp_path / "other.zip", size=7, md5="0" * 32)
    assert not (tmp_path / "other.zip").exists()
