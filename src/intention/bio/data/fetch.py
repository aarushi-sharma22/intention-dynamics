"""Helpers for the download scripts: checksums, resumable downloads and safe zip extraction.

Downloaded archives are untrusted. ``extract_zip`` refuses any member name that could
write outside the destination folder, and it never creates links.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import urllib.request
import zipfile
import zlib
from collections.abc import Callable
from pathlib import Path, PurePosixPath

from intention.bio.data.registry import REPO_ROOT

CHUNK = 1 << 20


class FetchError(RuntimeError):
    """A download or an archive failed a check, and nothing was accepted."""


def md5_file(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as fh:
        while block := fh.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


def crc32_file(path: Path) -> int:
    crc = 0
    with path.open("rb") as fh:
        while block := fh.read(CHUNK):
            crc = zlib.crc32(block, crc)
    return crc


def is_macos_metadata(member: str) -> bool:
    """Folder metadata that macOS adds to archives (``__MACOSX/``, ``.DS_Store``, ``._*``)."""
    name = PurePosixPath(member).name
    return member.startswith("__MACOSX/") or name == ".DS_Store" or name.startswith("._")


def matches(path: Path, size: int, md5: str) -> bool:
    """True when ``path`` exists with this size and MD5. Size is checked first."""
    return path.is_file() and path.stat().st_size == size and md5_file(path) == md5


def download(url: str, dest: Path, *, size: int, md5: str, progress: bool = True) -> None:
    """Download ``url`` to ``dest``, resuming a partial ``.part`` file, and check its MD5.

    A ``dest`` that already matches is left alone. A finished download with the wrong size
    or MD5 is deleted and raises ``FetchError``.
    """
    if matches(dest, size, md5):
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    start = part.stat().st_size if part.exists() else 0
    headers = {"Range": f"bytes={start}-"} if 0 < start < size else {}
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=120) as resp:
        resumed = bool(headers) and resp.status == 206
        done = start if resumed else 0
        with part.open("ab" if resumed else "wb") as fh:
            while block := resp.read(CHUNK):
                fh.write(block)
                done += len(block)
                if progress:
                    print(f"\r  {dest.name}: {done / 1e6:,.1f} of {size / 1e6:,.1f} MB", end="")
    if progress:
        print()
    if not matches(part, size, md5):
        part.unlink()
        raise FetchError(f"{dest.name}: size or MD5 differs from the repository's listing")
    part.replace(dest)


def copy_local(source: Path, dest: Path, *, size: int, md5: str) -> None:
    """Copy a file downloaded earlier, keeping its timestamps, and check its MD5."""
    if matches(dest, size, md5):
        return
    if not matches(source, size, md5):
        raise FetchError(f"{source}: size or MD5 differs from the repository's listing")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    if not matches(dest, size, md5):
        dest.unlink()
        raise FetchError(f"{dest}: the copy does not match its source")


def _safe_target(dest: Path, member: str) -> Path:
    parts = member.split("/")
    if (
        "\\" in member
        or member.startswith("/")
        or any(p in {".", ".."} for p in parts)
        or ":" in parts[0]
    ):
        raise FetchError(f"refusing unsafe archive member {member!r}")
    target = (dest / member).resolve()
    if not target.is_relative_to(dest.resolve()):
        raise FetchError(f"refusing archive member outside the destination: {member!r}")
    return target


def extract_zip(
    archive: Path, dest: Path, *, skip: Callable[[str], bool] = is_macos_metadata
) -> tuple[list[str], list[str]]:
    """Extract ``archive`` into ``dest``, leaving out members that ``skip`` names.

    Every member name is checked before anything is written. A member already on disk with
    the same size and CRC-32 is not written again. Returns the extracted file paths
    relative to ``dest`` (POSIX) and the skipped member names.
    """
    with zipfile.ZipFile(archive) as zf:
        infos = zf.infolist()
        targets = {i.filename: _safe_target(dest, i.filename) for i in infos}
        kept: list[str] = []
        skipped: list[str] = []
        for info in infos:
            if info.is_dir():
                continue
            if skip(info.filename):
                skipped.append(info.filename)
                continue
            target = targets[info.filename]
            kept.append(info.filename)
            if (
                target.is_file()
                and target.stat().st_size == info.file_size
                and crc32_file(target) == info.CRC
            ):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, target.open("wb") as out:
                shutil.copyfileobj(src, out, CHUNK)
            if crc32_file(target) != info.CRC:
                target.unlink()
                raise FetchError(f"{info.filename}: CRC-32 differs after extraction")
    return sorted(kept), sorted(skipped)


def git_user(repo: Path = REPO_ROOT) -> str:
    """The git user name, recorded as ``downloaded_by`` in the registry."""
    try:
        out = subprocess.run(
            ["git", "config", "user.name"], cwd=repo, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return out.stdout.strip() or "unknown"
