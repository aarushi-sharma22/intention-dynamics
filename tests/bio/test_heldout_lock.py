"""The held-out lock of the preregistration, section 5 (D-127)."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from intention.bio.data import lock
from intention.bio.data.format import Session, read_session, write_session
from intention.bio.score import heldout

REPO = Path(__file__).resolve().parents[2]
HALVES = {3: "fit", 4: "score", 5: "score"}  # the fixture session's perturbed trials


def _write_list(path: Path, halves: dict[int, str]) -> None:
    rows = "".join(f"synthetic\ts1\t{t}\t{h}\n" for t, h in sorted(halves.items()))
    path.write_text("dataset\tsession_id\ttrial_id\thalf\n" + rows, encoding="utf-8")


@pytest.fixture
def locked(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    columns: dict[str, Any],
    build: Callable[[dict[str, Any]], Session],
) -> Path:
    """A fixture session on disk, a fixture list of its perturbed trials, and a fixture
    preregistration recording the list's hash, with the lock pointed at all three."""
    processed = tmp_path / "processed"
    (processed / "synthetic").mkdir(parents=True)
    npz, _ = write_session(build(columns), processed / "synthetic")
    list_file = tmp_path / "heldout.tsv"
    _write_list(list_file, HALVES)
    prereg = tmp_path / "prereg.md"
    prereg.write_text(f"- SHA-256: `{lock.sha256(list_file)}`\n", encoding="utf-8")
    monkeypatch.setattr(lock, "LIST_FILE", list_file)
    monkeypatch.setattr(lock, "PREREG_FILE", prereg)
    monkeypatch.setattr(lock, "PROCESSED_ROOT", processed)
    return npz


def test_listed_outcomes_are_refused(locked: Path, columns: dict[str, Any]) -> None:
    trials = read_session(locked).trials
    stored = columns["trials"]
    for i, trial in enumerate(trials["trial_id"].tolist()):
        for field in lock.OUTCOME_FIELDS:
            want = lock.LOCKED if trial in HALVES else stored[field][i]
            assert trials[field][i] == want, (trial, field)


def test_the_scoring_function_receives_the_score_half(
    locked: Path, columns: dict[str, Any]
) -> None:
    received = heldout.score_held_out("synthetic", "s1", lambda outcomes: outcomes)
    stored = columns["trials"]
    want = {
        trial: (stored["outcome"][i], stored["lick_side_actual"][i])
        for i, trial in enumerate(stored["trial_id"])
        if HALVES.get(trial) == "score"
    }
    assert received == want
    assert not set(received) & {t for t, h in HALVES.items() if h == "fit"}


def test_a_changed_list_is_refused(locked: Path) -> None:
    _write_list(lock.LIST_FILE, {**HALVES, 3: "score"})
    with pytest.raises(lock.LockError):
        read_session(locked)


def test_the_list_file_hash_matches_the_preregistration() -> None:
    text = (REPO / "prereg" / "bio_phase1.md").read_text(encoding="utf-8")
    recorded = re.search(r"^- SHA-256: `([0-9a-f]{64})`", text, re.MULTILINE)
    assert recorded is not None, "section 5 records no SHA-256"
    assert lock.sha256(REPO / "prereg" / "bio_phase1_heldout.tsv") == recorded.group(1)


def _uses(tree: ast.AST, name: str) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and any(a.name == name for a in node.names):
            return True
        if isinstance(node, ast.Attribute) and node.attr == name:
            return True
        if isinstance(node, ast.Name) and node.id == name:
            return True
    return False


def test_only_the_scoring_module_imports_listed_outcomes() -> None:
    allowed = {
        "listed_outcomes": {"bio/data/lock.py", "bio/score/heldout.py"},
        "_read_unmasked": {"bio/data/format.py", "bio/data/lock.py"},
    }
    root = REPO / "src" / "intention"
    modules = sorted(root.rglob("*.py"))
    assert modules
    for path in modules:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        where = path.relative_to(root).as_posix()
        for name, places in allowed.items():
            assert where in places or not _uses(tree, name), f"{where} uses {name}"
