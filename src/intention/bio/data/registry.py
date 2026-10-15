"""The dataset registry, the raw-file checksum manifest and the guard every loader calls.

``data/registry.yaml`` has one entry per dataset: where it came from, its licence, when
and by whom it was downloaded, where it lives and how big it is. ``data/manifest.json``
maps the path of every raw file, relative to ``data/raw/``, to its SHA-256 and size in
bytes. Both files are committed. The raw files are not (ADR-0010).

A loader calls ``require_verified`` with the raw files it is about to read. The call
raises ``ManifestError`` unless every file is listed in the manifest, present on disk, and
matches its listed size and SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path, PurePosixPath

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

from intention.bio.data.format import NAME_PATTERN

REPO_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = REPO_ROOT / "data"
REGISTRY_PATH = DATA_DIR / "registry.yaml"
MANIFEST_PATH = DATA_DIR / "manifest.json"
RAW_ROOT = DATA_DIR / "raw"
PROCESSED_ROOT = DATA_DIR / "processed"

#: Files the operating system writes into folders. They are never data.
IGNORED_NAMES = frozenset({".DS_Store", "Thumbs.db"})

REGISTRY_HEADER = """\
# One entry per dataset (ADR-0010). The download scripts in scripts/bio/ write the
# entries. local_path is relative to the repository root. Raw files are git-ignored, and
# data/manifest.json records the SHA-256 and size of each one.
"""


class ManifestError(RuntimeError):
    """Raw files do not match data/manifest.json, so nothing may read them."""


# --- registry -------------------------------------------------------------------------------


class AdditionalSource(BaseModel):
    """A second repository holding another copy of the same dataset, such as CRCNS for Li."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    citation: str = Field(min_length=1)
    doi: str = Field(min_length=1)
    repository_url: str = Field(pattern=r"^https://")
    licence: str = Field(min_length=1)
    licence_url: str = Field(pattern=r"^https://")
    date_downloaded: date | None = None
    downloaded_by: str | None = None
    files: list[str] = Field(default_factory=list)  # manifest paths fetched from this source
    notes: str = ""


class DatasetEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    citation: str = Field(min_length=1)
    doi: str = Field(min_length=1)
    repository_url: str = Field(pattern=r"^https://")
    licence: str = Field(min_length=1)
    licence_url: str = Field(pattern=r"^https://")
    date_downloaded: date | None = None
    downloaded_by: str | None = None
    local_path: str
    file_count: int | None = Field(default=None, ge=0)
    total_bytes: int | None = Field(default=None, ge=0)  # the manifest files of this dataset
    #: Every file of the repository record, as the repository's API reports it (D-44).
    repository_bytes: int | None = Field(default=None, ge=0)
    #: For a dataset fetched in parts: the manifest paths of the session files fetched.
    sessions_fetched: list[str] | None = None
    additional_sources: list[AdditionalSource] = Field(default_factory=list)
    notes: str = ""

    @field_validator("local_path")
    @classmethod
    def _under_raw(cls, value: str) -> str:
        path = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts or path.parts[:2] != ("data", "raw"):
            raise ValueError(f"local_path must be a relative path under data/raw/, got {value!r}")
        return value


class Registry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    datasets: dict[str, DatasetEntry] = Field(default_factory=dict)

    @field_validator("datasets")
    @classmethod
    def _names(cls, value: dict[str, DatasetEntry]) -> dict[str, DatasetEntry]:
        bad = [k for k in value if not _is_name(k)]
        if bad:
            raise ValueError(f"dataset keys must match {NAME_PATTERN}: {bad}")
        return value


def _is_name(text: str) -> bool:
    return re.fullmatch(NAME_PATTERN, text) is not None


def load_registry(path: Path = REGISTRY_PATH) -> Registry:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return Registry.model_validate(data)


def save_registry(registry: Registry, path: Path = REGISTRY_PATH) -> None:
    body = yaml.safe_dump(
        registry.model_dump(mode="json"), sort_keys=False, allow_unicode=True, width=100
    )
    path.write_text(REGISTRY_HEADER + body, encoding="utf-8")


# --- manifest -------------------------------------------------------------------------------


class FileRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    bytes: int = Field(ge=0)


class Manifest(BaseModel):
    """Raw-file path (relative to data/raw/, POSIX, first part the dataset) -> record."""

    model_config = ConfigDict(extra="forbid")

    files: dict[str, FileRecord] = Field(default_factory=dict)

    @field_validator("files")
    @classmethod
    def _paths(cls, value: dict[str, FileRecord]) -> dict[str, FileRecord]:
        for key in value:
            check_relative(key)
        return value

    def dataset_files(self, dataset: str) -> list[str]:
        return sorted(k for k in self.files if PurePosixPath(k).parts[0] == dataset)


def check_relative(path: str) -> str:
    """Refuse a manifest path that could point outside its dataset's folder."""
    parts = path.split("/")  # not PurePosixPath, which silently drops "." and "//"
    if (
        "\\" in path
        or len(parts) < 2
        or any(p in {"", ".", ".."} for p in parts)
        or not _is_name(parts[0])
    ):
        raise ValueError(f"manifest paths are <dataset>/<relative path>, got {path!r}")
    return path


def load_manifest(path: Path = MANIFEST_PATH) -> Manifest:
    return Manifest.model_validate_json(path.read_text(encoding="utf-8"))


def save_manifest(manifest: Manifest, path: Path = MANIFEST_PATH) -> None:
    data = {"files": {k: manifest.files[k].model_dump() for k in sorted(manifest.files)}}
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while block := fh.read(chunk):
            digest.update(block)
    return digest.hexdigest()


def record_files(manifest: Manifest, raw_root: Path, paths: Iterable[str]) -> Manifest:
    """A copy of ``manifest`` with each path's SHA-256 and size read from disk."""
    files = dict(manifest.files)
    for rel in paths:
        target = raw_root / check_relative(rel)
        files[rel] = FileRecord(sha256=sha256_file(target), bytes=target.stat().st_size)
    return Manifest(files=files)


@dataclass
class VerifyReport:
    """The result of checking raw files against the manifest."""

    verified: list[str] = field(default_factory=list)
    not_listed: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    wrong_size: list[str] = field(default_factory=list)
    wrong_sha256: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return bool(self.verified) and not (
            self.not_listed or self.missing or self.wrong_size or self.wrong_sha256
        )

    def failures(self) -> list[str]:
        groups = {
            "not in the manifest": self.not_listed,
            "missing on disk": self.missing,
            "size differs from the manifest": self.wrong_size,
            "SHA-256 differs from the manifest": self.wrong_sha256,
        }
        out = [f"{path}: {what}" for what, paths in groups.items() for path in paths]
        if not (self.verified or out):
            out.append("no files to verify")
        return out


def verify(manifest: Manifest, raw_root: Path, paths: Iterable[str]) -> VerifyReport:
    """Check each raw file against the manifest. Sizes are compared before hashing."""
    report = VerifyReport()
    for rel in sorted(set(paths)):
        listed = manifest.files.get(rel)
        target = raw_root / check_relative(rel)
        if listed is None:
            report.not_listed.append(rel)
        elif not target.is_file():
            report.missing.append(rel)
        elif target.stat().st_size != listed.bytes:
            report.wrong_size.append(rel)
        elif sha256_file(target) != listed.sha256:
            report.wrong_sha256.append(rel)
        else:
            report.verified.append(rel)
    return report


def unlisted_on_disk(manifest: Manifest, raw_root: Path, dataset: str) -> list[str]:
    """Files under ``data/raw/<dataset>/`` that the manifest does not list."""
    folder = raw_root / dataset
    if not folder.is_dir():
        return []
    found = (
        p.relative_to(raw_root).as_posix()
        for p in folder.rglob("*")
        if p.is_file() and p.name not in IGNORED_NAMES
    )
    return sorted(set(found) - set(manifest.files))


def require_verified(
    paths: Iterable[str], *, manifest_path: Path = MANIFEST_PATH, raw_root: Path = RAW_ROOT
) -> None:
    """Raise ``ManifestError`` unless every path is listed, present and matches the manifest.

    Every loader calls this with the raw files it is about to read, before reading them.
    """
    report = verify(load_manifest(manifest_path), raw_root, paths)
    if not report.ok:
        raise ManifestError(
            "refusing to read raw data that does not match the manifest:\n  "
            + "\n  ".join(report.failures())
        )
