"""Runner base: one directory per stage, one atomic JSON record per unit, resume by skipping.

Layout: ``<data_dir>/<study>/<config_hash>/<stage>/<unit>.json`` (design §10). A unit is
written to a temporary name and renamed, so a record either exists whole or not at all, and
a rerun after a lost Colab session skips every unit already written. Arrays go next to their
record as ``.npy``.

Provenance (design §11) is written once per stage: the git commit or the commit embedded in a
Colab archive, a dirty-tree flag, versions and the device.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import time
from collections.abc import Collection, Iterable
from pathlib import Path
from typing import Any

import numpy as np
import torch
import transformers

from intention.config.schema import ExperimentConfig

#: Written by the Colab notebook builder next to the unpacked archive (no .git there).
ARCHIVE_PROVENANCE = ".archive_provenance.json"


class StageError(RuntimeError):
    """A stage was asked to run on the wrong data, or without its inputs."""


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_text(text)
    tmp.replace(path)


def atomic_write_json(path: Path, obj: Any) -> None:
    atomic_write_text(path, json.dumps(obj, indent=1, sort_keys=True, default=_jsonable) + "\n")


def atomic_write_npy(path: Path, array: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.stem}.tmp-{os.getpid()}.npy")
    np.save(tmp, array)
    tmp.replace(path)


def _jsonable(obj: Any) -> Any:
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (set, frozenset, tuple)):
        return list(obj)
    raise TypeError(f"not JSON serialisable: {type(obj).__name__}")


def code_provenance(repo: Path) -> dict[str, Any]:
    """The commit the code came from, and whether the tree had uncommitted changes."""
    archived = repo / ARCHIVE_PROVENANCE
    if archived.exists():
        return {**json.loads(archived.read_text()), "source": "archive"}
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()
        dirty = bool(
            subprocess.run(
                ["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True,
                check=True,
            ).stdout.strip()
        )  # fmt: skip
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None, "source": "unknown"}
    return {"commit": commit, "dirty": dirty, "source": "git"}


def environment() -> dict[str, Any]:
    info: dict[str, Any] = {
        "python": platform.python_version(),
        "torch": torch.__version__,
        "transformers": transformers.__version__,
    }
    if torch.cuda.is_available():
        info["device"] = torch.cuda.get_device_name(0)
        info["cuda"] = torch.version.cuda
    elif torch.backends.mps.is_available():
        info["device"] = "Apple MPS"
    else:
        info["device"] = "CPU"
    return info


class Stage:
    """One stage's directory: unit records, arrays, and a provenance file."""

    def __init__(
        self, config: ExperimentConfig, name: str, *, repo: Path, allow_dirty: bool = False
    ) -> None:
        if config.study is None:
            raise StageError("this config has no study section")
        self.config = config
        self.name = name
        data = Path(config.runtime.paths.data_dir)
        self.dir = data / config.study.kind / config.config_hash() / name
        self.repo = repo
        code = code_provenance(repo)
        if code.get("dirty") and not allow_dirty:
            raise StageError("uncommitted changes in the working tree; commit, or pass allow_dirty")
        self.code = code

    def path(self, unit: str, suffix: str = ".json") -> Path:
        return self.dir / f"{unit}{suffix}"

    def done(self, unit: str) -> bool:
        return self.path(unit).exists()

    def write(self, unit: str, record: dict[str, Any]) -> None:
        atomic_write_json(self.path(unit), {"unit": unit, "stage": self.name, **record})

    def read(self, unit: str) -> dict[str, Any]:
        data: dict[str, Any] = json.loads(self.path(unit).read_text())
        return data

    def records(self) -> list[dict[str, Any]]:
        if not self.dir.exists():
            return []
        out = []
        for p in sorted(self.dir.glob("*.json")):
            if p.name.startswith(("_", ".")):
                continue
            out.append(json.loads(p.read_text()))
        return out

    def write_provenance(self, extra: dict[str, Any] | None = None) -> None:
        atomic_write_json(
            self.dir / "_provenance.json",
            {
                "stage": self.name,
                "config_name": self.config.name,
                "config_hash": self.config.config_hash(),
                "science": self.config.science(),
                "code": self.code,
                "environment": environment(),
                "written": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                **(extra or {}),
            },
        )


def require_subset(ids: Iterable[str], allowed: Collection[str], *, stage: str, half: str) -> None:
    """Refuse variants outside ``allowed`` (calibration stages never see test variants)."""
    bad = sorted(set(ids) - set(allowed))
    if bad:
        raise StageError(f"{stage} runs on {half} variants only; refused {bad}")
