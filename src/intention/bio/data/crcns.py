"""A small client for CRCNS.org downloads (D-53).

It follows the protocol of the official downloader (github.com/jeffteeters/crcns-downloader,
MIT licence): a form login at crcns.org, then files under download.crcns.org/<dataset>/,
a file list in ``filelist.txt`` and MD5 checksums in ``checksums.md5``. Credentials come
from the environment or from ``.env`` and are never printed or logged.
"""

from __future__ import annotations

import hashlib
import http.cookiejar
import os
import re
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

CHUNK = 1 << 20
SITE = "https://crcns.org"
DOWNLOAD = "https://download.crcns.org"
# CRCNS sits behind Cloudflare, which answers Python's default User-Agent with 403.
USER_AGENT = "intention-dynamics/0.1 (research download; python urllib)"
_FILE_LINE = re.compile(r"^[ +]\s*(\S+)\s+(\d+)")
_CHECKSUM_LINE = re.compile(r"^([0-9a-f]{32})\s+\*?(\S+)\s*$")


class CrcnsError(RuntimeError):
    """A login, listing or download failed a check. Messages never include credentials."""


@dataclass(frozen=True)
class Credentials:
    username: str
    password: str

    def __repr__(self) -> str:
        return "Credentials(<hidden>)"


def credentials(env_file: Path) -> Credentials:
    """CRCNS_USERNAME and CRCNS_PASSWORD from the environment, else from ``env_file``."""
    values = {k: os.environ.get(k, "") for k in ("CRCNS_USERNAME", "CRCNS_PASSWORD")}
    if not all(values.values()) and env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() in values and not values[key.strip()]:
                values[key.strip()] = value.strip().strip("'\"")
    missing = [k for k, v in values.items() if not v]
    if missing:
        raise CrcnsError(f"{' and '.join(missing)} not set in the environment or in {env_file}")
    return Credentials(values["CRCNS_USERNAME"], values["CRCNS_PASSWORD"])


def parse_file_list(text: str) -> dict[str, int]:
    """``filelist.txt`` -> file name -> size in bytes. Comment lines start with #."""
    out: dict[str, int] = {}
    for line in text.splitlines():
        match = _FILE_LINE.match(line)
        if match and not line.startswith("#"):
            out[match.group(1)] = int(match.group(2))
    return out


def parse_checksums(text: str) -> dict[str, str]:
    """``checksums.md5`` (md5sum format) -> file name -> MD5."""
    out: dict[str, str] = {}
    for line in text.splitlines():
        match = _CHECKSUM_LINE.match(line.strip())
        if match:
            out[match.group(2).removeprefix("./")] = match.group(1)
    return out


def md5_file(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as fh:
        while block := fh.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


class Client:
    """A logged-in session for one CRCNS dataset, such as ``alm-3``."""

    def __init__(
        self, dataset: str, creds: Credentials, *, site: str = SITE, download: str = DOWNLOAD
    ) -> None:
        self.dataset, self._creds = dataset, creds
        self.site, self.base = site.rstrip("/"), f"{download.rstrip('/')}/{dataset}"
        self._jar = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self._jar))
        opener.addheaders = [("User-Agent", USER_AGENT)]
        self._open = opener.open

    def _get(self, url: str, data: dict[str, str] | None = None) -> str:
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        with self._open(urllib.request.Request(url, data=body), timeout=120) as resp:
            text: str = resp.read().decode("utf-8", errors="replace")
        return text

    def login(self) -> None:
        """Log in and check that the download site names this account. Raises on failure."""
        form = {
            "form.submitted": "1", "js_enabled": "0", "pwd_empty": "0",
            "__ac_name": self._creds.username, "__ac_password": self._creds.password,
            "submit": "Log in",
        }  # fmt: skip
        self._get(f"{self.site}/login_form", form)
        page = re.sub(r"<[^>]*>", "", self._get(self.base))
        found = re.search(r"Logged in as\s+(\S+)", page)
        if found is None or found.group(1) != self._creds.username:
            raise CrcnsError(f"login to CRCNS failed for dataset {self.dataset}")

    def text(self, name: str) -> str:
        return self._get(f"{self.base}/{name}")

    def fetch(
        self,
        name: str,
        dest: Path,
        *,
        size: int,
        md5: str,
        progress: Callable[[int], None] | None = None,
    ) -> str:
        """Download one file through ``dest.part``, resuming it, and check its size and MD5.

        Returns what happened. A finished file that fails the check is deleted.
        """
        if dest.is_file() and dest.stat().st_size == size and md5_file(dest) == md5:
            return "already present and verified"
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        start = part.stat().st_size if part.exists() else 0
        if start > size:
            part.unlink()
            start = 0
        request = urllib.request.Request(f"{self.base}/{name}?agent=1")
        if 0 < start < size:
            request.add_header("Range", f"bytes={start}-")
        with self._open(request, timeout=120) as resp:
            resumed = start > 0 and resp.status == 206
            done = start if resumed else 0
            with part.open("ab" if resumed else "wb") as fh:
                while block := resp.read(CHUNK):
                    fh.write(block)
                    done += len(block)
                    if progress is not None:
                        progress(done)
        if part.stat().st_size != size or md5_file(part) != md5:
            part.unlink()
            raise CrcnsError(f"{name}: size or MD5 differs from CRCNS's listing")
        part.replace(dest)
        return "resumed and verified" if resumed else "downloaded and verified"
