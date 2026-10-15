"""The CRCNS client and download script, against a local fake of the CRCNS site.

The fake copies the parts of the protocol the client uses: a form login that sets a
cookie, a dataset page naming the logged-in user, filelist.txt, checksums.md5 and files
served with Range support.
"""

from __future__ import annotations

import hashlib
import importlib.util
import socketserver
import threading
import urllib.parse
from collections.abc import Iterator
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import ModuleType
from typing import Any, ClassVar

import pytest

from intention.bio.data import crcns
from intention.bio.data.registry import (
    REPO_ROOT,
    DatasetEntry,
    Manifest,
    Registry,
    load_manifest,
    load_registry,
    save_manifest,
    save_registry,
)

USER, PASSWORD = "tester", "s3cret-pw"  # pragma: allowlist secret
CONTENT = b"session data " * 1000
NAME = "data/session_01.mat"


class FakeCrcns(BaseHTTPRequestHandler):
    ranges: ClassVar[list[str]] = []
    md5: ClassVar[str] = hashlib.md5(CONTENT, usedforsecurity=False).hexdigest()

    def log_message(self, *args: Any) -> None:
        return

    def _send(self, body: bytes, status: int = 200, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _refused(self) -> bool:
        # Cloudflare in front of CRCNS refuses Python's default User-Agent.
        if self.headers.get("User-Agent", "").startswith("Python-urllib"):
            self._send(b"Forbidden", 403)
            return True
        return False

    def do_POST(self) -> None:
        if self._refused():
            return
        length = int(self.headers.get("Content-Length", 0))
        form = urllib.parse.parse_qs(self.rfile.read(length).decode())
        ok = form.get("__ac_name") == [USER] and form.get("__ac_password") == [PASSWORD]
        self._send(b"<html>" + b"x" * 2000, headers={"Set-Cookie": "__ac=ok; Path=/"} if ok else {})

    def do_GET(self) -> None:
        if self._refused():
            return
        logged_in = "__ac=ok" in self.headers.get("Cookie", "")
        path = urllib.parse.urlparse(self.path).path
        if path == "/alm-3":
            self._send((f"Logged in as {USER} (Test)" if logged_in else "Login Required").encode())
        elif not logged_in:
            self._send(b"Login Required", 403)
        elif path == "/alm-3/filelist.txt":
            self._send(f"# mode='default'\n {NAME}    {len(CONTENT)} (13.0 KB)\n".encode())
        elif path == "/alm-3/checksums.md5":
            self._send(f"{self.md5}  {NAME}\n".encode())
        elif path == f"/alm-3/{NAME}":
            want = self.headers.get("Range")
            if want:
                FakeCrcns.ranges.append(want)
                start = int(want.split("=")[1].rstrip("-"))
                self._send(CONTENT[start:], 206)
            else:
                self._send(CONTENT)
        else:
            self._send(b"not found", 404)


class _Server(ThreadingHTTPServer):
    def server_bind(self) -> None:
        # HTTPServer.server_bind looks up the host's full name, which takes seconds on macOS.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = "127.0.0.1", self.server_address[1]


@pytest.fixture
def site() -> Iterator[str]:
    FakeCrcns.ranges = []
    server = _Server(("127.0.0.1", 0), FakeCrcns)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture
def env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for key in ("CRCNS_USERNAME", "CRCNS_PASSWORD"):
        monkeypatch.delenv(key, raising=False)
    path = tmp_path / ".env"
    path.write_text(f"OTHER=1\nCRCNS_USERNAME={USER}\nCRCNS_PASSWORD='{PASSWORD}'\n")
    return path


def test_credentials_come_from_env_file_and_never_show(env: Path) -> None:
    creds = crcns.credentials(env)
    assert (creds.username, creds.password) == (USER, PASSWORD)
    assert PASSWORD not in repr(creds) and USER not in repr(creds)


def test_missing_credentials_name_the_variables_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for key in ("CRCNS_USERNAME", "CRCNS_PASSWORD"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(crcns.CrcnsError, match="CRCNS_USERNAME and CRCNS_PASSWORD not set"):
        crcns.credentials(tmp_path / "absent.env")


def test_a_wrong_password_fails_without_echoing_it(site: str) -> None:
    client = crcns.Client("alm-3", crcns.Credentials(USER, "wrong-pw"), site=site, download=site)
    with pytest.raises(crcns.CrcnsError) as err:
        client.login()
    assert "wrong-pw" not in str(err.value)


def test_parsers_read_the_crcns_formats() -> None:
    assert crcns.parse_file_list("# mode='default'\n a/b.mat 12 (12 B)\n#c.mat 3\n") == {
        "a/b.mat": 12
    }
    assert crcns.parse_checksums(f"{'0' * 32}  ./a/b.mat\n") == {"a/b.mat": "0" * 32}


def test_fetch_resumes_a_partial_download_and_checks_md5(site: str, tmp_path: Path) -> None:
    client = crcns.Client("alm-3", crcns.Credentials(USER, PASSWORD), site=site, download=site)
    client.login()
    dest = tmp_path / "out" / "session_01.mat"
    dest.parent.mkdir()
    dest.with_name(dest.name + ".part").write_bytes(CONTENT[:5000])
    md5 = FakeCrcns.md5
    assert client.fetch(NAME, dest, size=len(CONTENT), md5=md5) == "resumed and verified"
    assert FakeCrcns.ranges == ["bytes=5000-"] and dest.read_bytes() == CONTENT
    assert client.fetch(NAME, dest, size=len(CONTENT), md5=md5) == "already present and verified"
    other = tmp_path / "out" / "other.mat"
    with pytest.raises(crcns.CrcnsError, match="MD5 differs"):
        client.fetch(NAME, other, size=len(CONTENT), md5="0" * 32)
    assert not other.exists() and not other.with_name("other.mat.part").exists()


def _script() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "download_li2016_crcns.py"
    spec = importlib.util.spec_from_file_location("download_li2016_crcns", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_script_lists_downloads_and_records(
    site: str, env: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    raw, manifest, registry = (
        tmp_path / "raw",
        tmp_path / "manifest.json",
        tmp_path / "registry.yaml",
    )
    save_manifest(Manifest(), manifest)
    entry = DatasetEntry(
        name="li", citation="c", doi="d", repository_url="https://example.org",
        licence="l", licence_url="https://example.org", local_path="data/raw/li2016",
        date_downloaded=date(2026, 10, 15),
    )  # fmt: skip
    save_registry(Registry(datasets={"li2016": entry}), registry)
    common = ["--env-file", str(env), "--raw-root", str(raw), "--manifest", str(manifest),
              "--registry", str(registry), "--site", site, "--download", site]  # fmt: skip
    run = _script().main
    assert run(["--list", *common]) == 0
    assert f"{len(CONTENT):,}  {NAME}" in capsys.readouterr().out
    assert run(["--files", NAME, *common]) == 0
    out = capsys.readouterr().out
    assert PASSWORD not in out and "downloaded and verified" in out
    listed = load_manifest(manifest).dataset_files("li2016")
    assert f"li2016/crcns/alm-3/{NAME}" in listed and "li2016/crcns/alm-3/checksums.md5" in listed
    source = load_registry(registry).datasets["li2016"].additional_sources[0]
    assert source.doi == "10.6080/K0RB72JW" and f"li2016/crcns/alm-3/{NAME}" in source.files
    with pytest.raises(crcns.CrcnsError, match="not in CRCNS's file list"):
        run(["--files", "nope.mat", *common])
