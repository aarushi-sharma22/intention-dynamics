"""The held-out lock of the preregistration, section 5 (D-127), and the v2 lock for Chen
(D-157), on the same pattern."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from intention.bio.data import chen2021, lock
from intention.bio.data.format import Session, read_session, write_session
from intention.bio.score import heldout

REPO = Path(__file__).resolve().parents[2]
HALVES = {3: "fit", 4: "score", 5: "score"}  # the fixture session's perturbed trials
V2_RECORD = (
    "| D-157 | 2026-10-24 | The fixture's lock. Its SHA-256 is `{}`. | Aarushi | fixture |\n"
)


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


@pytest.fixture
def locked_v2(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    columns: dict[str, Any],
    build: Callable[[dict[str, Any]], Session],
) -> Path:
    """The fixture session under the v2 lock: its dataset counted as v2's, a fixture v2 list
    and a fixture decision log recording the list's hash, with the lock pointed at all three.
    v1's list is pointed at a missing file, so a read that consulted it would fail."""
    processed = tmp_path / "processed"
    (processed / "synthetic").mkdir(parents=True)
    npz, _ = write_session(build(columns), processed / "synthetic")
    list_file = tmp_path / "v2_heldout.tsv"
    _write_list(list_file, HALVES)
    record = tmp_path / "decisions.md"
    record.write_text(V2_RECORD.format(lock.sha256(list_file)), encoding="utf-8")
    monkeypatch.setattr(lock, "V2_DATASETS", ("synthetic",))
    monkeypatch.setattr(lock, "V2_LIST_FILE", list_file)
    monkeypatch.setattr(lock, "V2_RECORD_FILE", record)
    monkeypatch.setattr(lock, "PROCESSED_ROOT", processed)
    monkeypatch.setattr(lock, "LIST_FILE", tmp_path / "absent.tsv")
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


def test_v2_listed_outcomes_are_refused(locked_v2: Path, columns: dict[str, Any]) -> None:
    trials = read_session(locked_v2).trials
    stored = columns["trials"]
    for i, trial in enumerate(trials["trial_id"].tolist()):
        for field in lock.OUTCOME_FIELDS:
            want = lock.LOCKED if trial in HALVES else stored[field][i]
            assert trials[field][i] == want, (trial, field)


def test_v2_the_scoring_function_receives_the_score_half(
    locked_v2: Path, columns: dict[str, Any]
) -> None:
    received = heldout.score_held_out("synthetic", "s1", lambda outcomes: outcomes)
    stored = columns["trials"]
    want = {
        trial: (stored["outcome"][i], stored["lick_side_actual"][i])
        for i, trial in enumerate(stored["trial_id"])
        if HALVES.get(trial) == "score"
    }
    assert received == want


def test_v2_a_changed_list_is_refused(locked_v2: Path) -> None:
    _write_list(lock.V2_LIST_FILE, {**HALVES, 3: "score"})
    with pytest.raises(lock.LockError):
        read_session(locked_v2)


def test_a_dataset_blinded_at_load_reads_the_score_half_from_its_raw_file(
    locked_v2: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []

    def raw(relative: str, trial_ids: list[int]) -> dict[int, tuple[str, str]]:
        calls.append((relative, sorted(trial_ids)))
        return {t: ("correct", "left") for t in trial_ids}

    monkeypatch.setattr(lock, "BLINDED_AT_LOAD", ("synthetic",))
    monkeypatch.setattr(chen2021, "_unblinded_outcomes", raw)
    received = heldout.score_held_out("synthetic", "s1", lambda outcomes: outcomes)
    score = sorted(t for t, h in HALVES.items() if h == "score")
    assert calls == [("synthetic/s1.mat", score)]
    assert sorted(received) == score


def test_the_v2_list_file_hash_matches_d157() -> None:
    text = (REPO / "docs" / "decisions.md").read_text(encoding="utf-8")
    recorded = re.search(r"^\| D-157 \|[^\n]*?SHA-256 is `([0-9a-f]{64})`", text, re.MULTILINE)
    assert recorded is not None, "D-157 records no SHA-256"
    assert lock.sha256(REPO / "prereg" / "bio_phase1_v2_heldout.tsv") == recorded.group(1)


@pytest.mark.slow
@pytest.mark.data("chen2021")
def test_the_v2_list_is_rebuilt_with_its_recorded_hash(tmp_path: Path) -> None:
    assert lock.write_v2_list(out=tmp_path / "v2.tsv") == lock.recorded_v2_sha256()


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
        "_unblinded_outcomes": {"bio/data/chen2021.py", "bio/data/lock.py"},
        "_outcomes_of": {"bio/data/chen2021.py"},
        "_trial_rows": {"bio/data/chen2021.py"},
    }
    root = REPO / "src" / "intention"
    modules = sorted(root.rglob("*.py"))
    assert modules
    for path in modules:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        where = path.relative_to(root).as_posix()
        for name, places in allowed.items():
            assert where in places or not _uses(tree, name), f"{where} uses {name}"
