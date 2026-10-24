"""The progress page builder, on the committed sources and on small copies of them."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from intention.bio.data.registry import REPO_ROOT

SOURCES = [
    "docs/charter.md",
    "docs/bio/traps.md",
    "docs/decisions.md",
    "prereg/bio_phase1.md",
    "data/registry.yaml",
    "reports/progress/recordings.json",
    "reports/progress/project.json",
]
LIMIT = 10 * 2**20


@pytest.fixture
def page() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "build_progress_page.py"
    spec = importlib.util.spec_from_file_location("build_progress_page", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def copy(page: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A copy of the page's sources, with the builder pointed at it."""
    for name in SOURCES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO_ROOT / name, tmp_path / name)
    shutil.copytree(REPO_ROOT / "docs" / "status", tmp_path / "docs" / "status")
    out = tmp_path / "reports" / "progress"
    monkeypatch.setattr(page, "ROOT", tmp_path)
    monkeypatch.setattr(page, "OUT", out)
    monkeypatch.setattr(page, "RECORDINGS", out / "recordings.json")
    monkeypatch.setattr(page, "PROJECT", out / "project.json")
    return tmp_path


def _payload(html: str) -> dict[str, Any]:
    found = re.search(r'<script id="page-data" type="application/json">(.*?)</script>', html, re.S)
    assert found is not None
    data: dict[str, Any] = json.loads(found.group(1))
    return data


def test_the_page_builds_from_the_committed_files(page: ModuleType, tmp_path: Path) -> None:
    out = tmp_path / "index.html"
    assert page.main(["--project", "snapshot", "--out", str(out)]) == 0
    html = out.read_text(encoding="utf-8")
    assert out.stat().st_size < LIMIT and "{{" not in html
    for section in ("question", "model", "phases", "data", "explore", "decisions", "changelog"):
        assert f'<section id="{section}">' in html
    data = _payload(html)
    assert len(data["decisions"]) == 10 and len(data["log"]) == 10 and len(data["notes"]) == 5
    assert html.count('id="page-data"') == 1


def test_an_unchanged_build_leaves_the_page_alone(
    page: ModuleType, copy: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = copy / "index.html"
    args = ["--project", "snapshot", "--out", str(out)]
    assert page.main(args) == 0
    first, stamp = out.read_bytes(), out.stat().st_mtime_ns
    capsys.readouterr()
    assert page.main(args) == 0
    assert "unchanged" in capsys.readouterr().out
    assert out.read_bytes() == first and out.stat().st_mtime_ns == stamp
    note = copy / "docs" / "status" / "2099-01-01.md"
    note.write_text("# Status: 2099-01-01\n\nA new note.\n", encoding="utf-8")
    assert page.main(args) == 0
    assert out.read_bytes() != first


def test_a_snapshot_keeps_its_date_while_its_content_is_the_same(
    page: ModuleType, copy: Path
) -> None:
    path = copy / "reports" / "progress" / "board.json"
    data = {"issues": {"1": {"state": "OPEN"}}}
    assert page.write_snapshot(path, data, "fetched_at", indent=1)
    before = path.read_bytes()
    assert not page.write_snapshot(path, dict(data), "fetched_at", indent=1)
    assert path.read_bytes() == before
    assert page.write_snapshot(path, {"issues": {"1": {"state": "CLOSED"}}}, "fetched_at", 1)


def test_moving_a_card_does_not_change_the_board_snapshot(
    page: ModuleType, copy: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = {"content": {"type": "Issue", "number": 5, "title": "t"}, "phase": "LM M1"}
    replies: dict[str, Any] = {
        "api": [{"title": "M1", "state": "open", "open_issues": 1, "closed_issues": 0}],
        "project": {"items": [{**item, "status": "Backlog"}]},
        "issue": [{"number": 5, "state": "OPEN"}],
    }
    monkeypatch.setattr(page, "_gh", lambda *args: replies[args[0]])
    snapshot = copy / "reports" / "progress" / "project.json"
    page.refresh_project("r", "o", "1")
    before = snapshot.read_bytes()
    replies["project"]["items"][0]["status"] = "In progress"
    replies["api"][0]["open_issues"] = 2
    page.refresh_project("r", "o", "1")
    assert snapshot.read_bytes() == before
    replies["issue"][0]["state"] = "CLOSED"
    page.refresh_project("r", "o", "1")
    assert snapshot.read_bytes() != before


def test_the_committed_summaries_stay_under_the_size_limit() -> None:
    for name in ("recordings.json", "project.json", "index.html"):
        assert (REPO_ROOT / "reports" / "progress" / name).stat().st_size < LIMIT


def test_the_raster_holds_binned_spikes_only() -> None:
    rec = json.loads((REPO_ROOT / "reports" / "progress" / "recordings.json").read_text())
    for sessions in (d["raster"] for d in rec["datasets"].values() if isinstance(d, dict)):
        for session in sessions.values():
            assert len(session["trials"]) <= rec["meta"]["raster_trials_per_session"]
            for trial in session["trials"]:
                assert set(trial) == {
                    "id", "outcome", "side", "perturbed", "label",
                    "sample", "delay", "go", "stored", "inferred", "derived", "spikes",
                }  # fmt: skip


@pytest.mark.parametrize("missing", [*SOURCES, "docs/status"])
def test_a_missing_source_stops_the_build_and_names_it(
    page: ModuleType, copy: Path, missing: str
) -> None:
    target = copy / missing
    shutil.rmtree(target) if target.is_dir() else target.unlink()
    with pytest.raises(page.SourceError) as err:
        page.main(["--project", "snapshot", "--out", str(copy / "index.html")])
    assert missing in str(err.value)
    assert not (copy / "index.html").exists()


def test_a_long_question_fails_rather_than_being_cut(page: ModuleType, copy: Path) -> None:
    charter = copy / "docs" / "charter.md"
    text = charter.read_text(encoding="utf-8")
    charter.write_text(
        re.sub(r"(## 1\.[^\n]*\n)", r"\1" + "word " * 81 + "\n", text, count=1), encoding="utf-8"
    )
    with pytest.raises(page.SourceError, match="over 80"):
        page.charter()


def test_decision_titles_stop_at_the_first_sentence(page: ModuleType, copy: Path) -> None:
    (copy / "docs" / "decisions.md").write_text(
        "| ID | Date | Decision |\n|---|---|---|\n"
        "| D-1 | 2026-10-01 | **Bio, rule E2.** Scope is `_no_sound`. More text. |\n"
        "| D-2 | 2026-10-02 | Bio, power 0.05 mW. Second sentence. |\n",
        encoding="utf-8",
    )
    log = page.decision_log()
    assert [d["id"] for d in log] == ["D-2", "D-1"]
    assert [d["title"] for d in log] == ["Bio, power 0.05 mW", "Bio, rule E2"]
    assert "**" not in log[1]["text"]


def test_an_escaped_pipe_in_a_cell_stays_in_its_cell(page: ModuleType) -> None:
    rows = page.table_rows("| ID | Text |\n|---|---|\n| D-1 | U = 0 for \\|z\\| < 1. |\n")
    assert rows == [["ID", "Text"], ["D-1", "U = 0 for |z| < 1."]]


def test_the_phases_fall_back_to_the_snapshot(
    page: ModuleType,
    copy: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def offline(*args: str) -> None:
        raise subprocess.CalledProcessError(1, ["gh", *args])

    monkeypatch.setattr(page, "_gh", offline)
    before = (copy / "reports" / "progress" / "project.json").read_bytes()
    assert page.main(["--out", str(copy / "index.html")]) == 0
    assert "using the snapshot" in capsys.readouterr().out
    assert (copy / "reports" / "progress" / "project.json").read_bytes() == before
    with pytest.raises(page.SourceError, match="GitHub could not be read"):
        page.main(["--project", "api", "--out", str(copy / "index.html")])


def test_traps_and_prereg_decisions_parse(page: ModuleType) -> None:
    ids = [t["id"] for t in page.traps()]
    assert all(any(i.startswith(p) for i in ids) for p in ("T-I", "T-L", "T-C", "T-T", "T-F"))
    decisions = page.prereg_decisions()
    assert [d["n"] for d in decisions] == [str(n) for n in range(1, 11)]
    assert all(re.fullmatch(r"#\d+", d["issue"]) for d in decisions)


def test_gloss_escapes_and_marks_the_first_use_only(page: ModuleType) -> None:
    out = page.gloss("ALM <b> and ALM again")
    assert out.count("<abbr") == 1 and "&lt;b&gt;" in out


def test_md_to_html_covers_the_status_note_subset(page: ModuleType) -> None:
    out = page.md_to_html(
        "## Head\n\nA `code` and **bold** [link](x.md).\n\n- one\n  more\n1. two\n"
    )
    assert "<h4>Head</h4>" in out and "<code>code</code>" in out and "<strong>bold</strong>" in out
    assert '<a href="x.md">link</a>' in out and "one more" in out and "two" in out
