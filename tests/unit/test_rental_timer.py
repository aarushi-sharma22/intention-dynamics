"""The timer that ends a rented machine, against a stand-in for the provider on this machine."""

from __future__ import annotations

import json
import sys
import threading
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import rental_timer as rt

KEY = "stand-in"


class Provider(BaseHTTPRequestHandler):
    running: dict[str, str]
    asked: list[list[str]]
    failures: int

    def _say(self, code: int, data: Any) -> None:
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps({"data": data}).encode())

    def do_GET(self) -> None:
        if self.headers["Authorization"] != f"Bearer {KEY}":
            self._say(401, None)
            return
        self._say(200, [{"id": k, "status": v} for k, v in type(self).running.items()])

    def do_POST(self) -> None:
        ids = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["instance_ids"]
        assert self.path == "/instance-operations/terminate"
        type(self).asked.append(ids)
        if type(self).failures:
            type(self).failures -= 1
            self._say(500, None)
            return
        for i in ids:
            type(self).running.pop(i)
        self._say(200, {"terminated_instances": ids})

    def log_message(self, *args: Any) -> None:
        pass


@pytest.fixture
def url(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    Provider.running = {"ours": "active", "another": "active"}
    Provider.asked, Provider.failures = [], 0
    monkeypatch.setenv("LAMBDA_API_KEY", KEY)
    server = HTTPServer(("127.0.0.1", 0), Provider)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def _in(seconds: float) -> str:
    return (datetime.now(UTC) + timedelta(seconds=seconds)).isoformat()


def test_it_ends_the_given_machine_and_no_other(
    url: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert rt.main(["ours", _in(0.3)], url, again_s=0.01) == 0
    assert Provider.running == {"another": "active"}
    assert Provider.asked == [["ours"]]
    assert KEY not in capsys.readouterr().out


def test_it_asks_again_after_a_failure(url: str) -> None:
    Provider.failures = 2
    rt.end(url, KEY, "ours", again_s=0.01)
    assert Provider.asked == [["ours"]] * 3
    assert "ours" not in Provider.running


def test_a_wrong_key_machine_or_time_stops_it_at_the_start(
    url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    for args, why in (
        (["absent", _in(60)], "not among"),
        (["ours", _in(-60)], "within the next"),
        (["ours", _in(5 * 3600)], "within the next"),
        (["ours", "2026-12-21T15:30:00"], "offset"),
    ):
        with pytest.raises(SystemExit, match=why):
            rt.main(args, url)
    monkeypatch.setenv("LAMBDA_API_KEY", "wrong")
    with pytest.raises(SystemExit, match="refused"):
        rt.main(["ours", _in(60)], url)
    monkeypatch.delenv("LAMBDA_API_KEY")
    with pytest.raises(SystemExit, match="not in the environment"):
        rt.main(["ours", _in(60)], url)
    assert Provider.asked == []
