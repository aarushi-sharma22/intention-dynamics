"""The held-out lock of the preregistration, section 5 (D-127), the v2 lock for Chen (D-157)
and the Finkelstein lock (D-188), on the same pattern."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

from intention.bio.data import chen2021, finkelstein2021, lock
from intention.bio.data.format import Session, read_session, write_session
from intention.bio.score import heldout

REPO = Path(__file__).resolve().parents[2]
HALVES = {3: "fit", 4: "score", 5: "score"}  # the fixture session's perturbed trials
SCORE = sorted(t for t, h in HALVES.items() if h == "score")
DECLARED = [5]  # a scoring protocol's declared list, smaller than the score half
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
    received = heldout.score_held_out("synthetic", "s1", SCORE, lambda outcomes: outcomes)
    stored = columns["trials"]
    want = {
        trial: (stored["outcome"][i], stored["lick_side_actual"][i])
        for i, trial in enumerate(stored["trial_id"])
        if HALVES.get(trial) == "score"
    }
    assert received == want
    assert not set(received) & {t for t, h in HALVES.items() if h == "fit"}


def test_scoring_decodes_the_declared_rows_alone(
    locked: Path, columns: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """D-326: rows are selected by the declared list before any outcome field is decoded. The
    decoders are replaced by recorders, and the test fails if any of them is asked for a row
    outside the declared list, or if a row outside it comes back."""
    from intention.bio.data import map2024  # noqa: PLC0415

    stored = columns["trials"]
    received = heldout.score_held_out("synthetic", "s1", DECLARED, lambda outcomes: outcomes)
    want = {
        trial: (stored["outcome"][i], stored["lick_side_actual"][i])
        for i, trial in enumerate(stored["trial_id"])
        if trial in DECLARED
    }
    assert received == want, "the processed table's outcomes were read beyond the declared rows"

    asked: list[tuple[str, list[int]]] = []

    def recorder(path: str, rows: list[int]) -> dict[int, tuple[str, str]]:
        asked.append((path, sorted(rows)))
        return {t: ("correct", "left") for t in rows}

    monkeypatch.setattr(lock, "MAP_DATASETS", ("synthetic",))
    monkeypatch.setattr(lock, "listed", lambda dataset, session_id: HALVES)
    monkeypatch.setattr(map2024, "unblinded_outcomes", recorder)
    received = heldout.score_held_out("synthetic", "s1", DECLARED, lambda outcomes: outcomes)
    assert asked == [("synthetic/s1.mat", DECLARED)], "a row outside the declared list was decoded"
    assert sorted(received) == DECLARED


def test_a_declared_trial_outside_the_score_half_is_refused(locked: Path) -> None:
    decoded = []
    for declared in ([3], [4, 3], [99]):
        with pytest.raises(lock.LockError):
            heldout.score_held_out("synthetic", "s1", declared, decoded.append)
    assert decoded == []
    assert heldout.score_held_out("synthetic", "s1", [], lambda outcomes: outcomes) == {}


def _calls(tree: ast.AST, name: str) -> list[ast.Call]:
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            called = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
            if called == name:
                found.append(node)
    return found


def test_every_scoring_call_passes_a_declared_list() -> None:
    """D-326, read from the code: every call of ``score_held_out`` in the package and the
    scripts passes its declared list, the third argument, and ``listed_outcomes`` is called
    with one too."""
    arity = {"score_held_out": 4, "listed_outcomes": 3}
    paths = sorted((REPO / "src").rglob("*.py")) + sorted((REPO / "scripts").rglob("*.py"))
    seen = 0
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for name, n in arity.items():
            for call in _calls(tree, name):
                seen += 1
                given = len(call.args) + len(call.keywords)
                named = {k.arg for k in call.keywords}
                where = f"{path.relative_to(REPO)}:{call.lineno}"
                assert given == n or "declared" in named, f"{where}: {name} without a declared list"
    assert seen >= 3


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
    received = heldout.score_held_out("synthetic", "s1", SCORE, lambda outcomes: outcomes)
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
    received = heldout.score_held_out("synthetic", "s1", SCORE, lambda outcomes: outcomes)
    assert calls == [("synthetic/s1.mat", SCORE)]
    assert sorted(received) == SCORE
    calls.clear()
    received = heldout.score_held_out("synthetic", "s1", DECLARED, lambda outcomes: outcomes)
    assert calls == [("synthetic/s1.mat", DECLARED)], "a row outside the declared list was decoded"
    assert sorted(received) == DECLARED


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
        "_unblinded_outcomes": {
            "bio/data/chen2021.py",
            "bio/data/finkelstein2021.py",
            "bio/data/lock.py",
        },
        "_read_outcomes": {"bio/data/finkelstein2021.py"},
        "scouted_outcomes": {"bio/data/finkelstein2021.py"},
        "_outcomes_of": {"bio/data/chen2021.py"},
        "_trial_rows": {"bio/data/chen2021.py"},
        "_declared_rows": {"bio/data/chen2021.py"},
    }
    root = REPO / "src" / "intention"
    modules = sorted(root.rglob("*.py"))
    assert modules
    for path in modules:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        where = path.relative_to(root).as_posix()
        for name, places in allowed.items():
            assert where in places or not _uses(tree, name), f"{where} uses {name}"


FINKELSTEIN_RECORD = (
    "| D-188 | 2026-10-29 | The fixture's lock. Its SHA-256 is `{}`. | Aarushi | fixture |\n"
)


@pytest.fixture
def locked_finkelstein(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    columns: dict[str, Any],
    build: Callable[[dict[str, Any]], Session],
) -> Path:
    """The fixture session under the Finkelstein lock: its dataset counted as Finkelstein's and
    blinded at load, a fixture list and a fixture decision log recording its hash, and v1's list
    pointed at a missing file, so a read that consulted it would fail."""
    processed = tmp_path / "processed"
    (processed / "synthetic").mkdir(parents=True)
    npz, _ = write_session(build(columns), processed / "synthetic")
    list_file = tmp_path / "finkelstein_heldout.tsv"
    _write_list(list_file, HALVES)
    record = tmp_path / "decisions.md"
    record.write_text(FINKELSTEIN_RECORD.format(lock.sha256(list_file)), encoding="utf-8")
    monkeypatch.setattr(lock, "FINKELSTEIN_DATASETS", ("synthetic",))
    monkeypatch.setattr(lock, "FINKELSTEIN_LIST_FILE", list_file)
    monkeypatch.setattr(lock, "FINKELSTEIN_RECORD_FILE", record)
    monkeypatch.setattr(lock, "PROCESSED_ROOT", processed)
    monkeypatch.setattr(lock, "LIST_FILE", tmp_path / "absent.tsv")
    return npz


def test_finkelstein_listed_outcomes_are_refused(
    locked_finkelstein: Path, columns: dict[str, Any]
) -> None:
    trials = read_session(locked_finkelstein).trials
    stored = columns["trials"]
    for i, trial in enumerate(trials["trial_id"].tolist()):
        for field in lock.OUTCOME_FIELDS:
            want = lock.LOCKED if trial in HALVES else stored[field][i]
            assert trials[field][i] == want, (trial, field)


def test_finkelstein_a_changed_list_is_refused(locked_finkelstein: Path) -> None:
    _write_list(lock.FINKELSTEIN_LIST_FILE, {**HALVES, 3: "score"})
    with pytest.raises(lock.LockError):
        read_session(locked_finkelstein)


def test_finkelstein_reads_the_score_half_from_its_raw_file(
    locked_finkelstein: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []

    def raw(relative: str, trial_ids: list[int]) -> dict[int, tuple[str, str]]:
        calls.append((relative, sorted(trial_ids)))
        return {t: ("correct", "left") for t in trial_ids}

    def refused(relative: str, trial_ids: list[int]) -> dict[int, tuple[str, str]]:
        raise AssertionError("Chen's raw reader was called for Finkelstein")

    monkeypatch.setattr(lock, "BLINDED_AT_LOAD", ("synthetic",))
    monkeypatch.setattr(finkelstein2021, "_unblinded_outcomes", raw)
    monkeypatch.setattr(chen2021, "_unblinded_outcomes", refused)
    received = heldout.score_held_out("synthetic", "s1", SCORE, lambda outcomes: outcomes)
    assert calls == [("synthetic/s1.mat", SCORE)]
    assert sorted(received) == SCORE
    calls.clear()
    received = heldout.score_held_out("synthetic", "s1", DECLARED, lambda outcomes: outcomes)
    assert calls == [("synthetic/s1.mat", DECLARED)], "a row outside the declared list was decoded"
    assert sorted(received) == DECLARED


def _stub(session_id: str, area: str, kinds: list[tuple[int, str, str, bool]]) -> Any:
    trials = np.array(
        kinds,
        dtype=[
            ("trial_id", "<i8"),
            ("lick_side_instructed", "<U8"),
            ("perturbation_label_raw", "<U16"),
            ("perturbed", "?"),
        ],
    )
    sidecar = SimpleNamespace(
        dataset="finkelstein2021",
        session_id=session_id,
        notes=f"Recorded area: {area}. Other notes.",
    )
    return SimpleNamespace(sidecar=sidecar, trials=trials)


def test_the_finkelstein_list_keeps_alm_distractor_trials_and_puts_s5_in_the_fit_half() -> None:
    kinds = [
        (1, "left", "", False),
        (2, "left", "l_-0.8Full", True),
        (3, "left", "l_-0.8Full", True),
        (4, "right", "r_-1.6Mini", True),
        (5, "right", "r_-1.6Mini", True),
        (6, "right", "r_-2.5FullX2", False),
    ]
    sessions = [
        _stub("sub-1_ses-20170101", "ALM left", kinds),
        _stub("sub-2_ses-20170101", "vS1 left", kinds),
        _stub(lock.FINKELSTEIN_FIT_ONLY[0], "ALM right", kinds),
    ]
    rows = list(lock.finkelstein_rows_of(sessions))
    assert {s for _, s, _, _ in rows} == {"sub-1_ses-20170101", lock.FINKELSTEIN_FIT_ONLY[0]}
    alm = {t: h for _, s, t, h in rows if s == "sub-1_ses-20170101"}
    assert sorted(alm) == [2, 3, 4, 5]
    assert sorted(alm.values()) == ["fit", "fit", "score", "score"]
    assert {h for _, s, _, h in rows if s == lock.FINKELSTEIN_FIT_ONLY[0]} == {"fit"}


def test_the_finkelstein_raw_reader_returns_only_the_trials_asked_for(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import h5py  # noqa: PLC0415

    relative = "finkelstein2021/sub-1/sub-1_ses-20170101_behavior+ecephys+ogen.nwb"
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    with h5py.File(path, "w") as f:
        t = f.create_group("intervals/trials")
        t["id"] = np.array([10, 11, 12, 13])
        t["trial_instruction"] = np.array([b"left", b"left", b"right", b"right"])
        t["outcome"] = np.array([b"hit", b"miss", b"ignore", b"hit"])
        t["early_lick"] = np.array([b"no early", b"no early", b"no early", b"early"])
    monkeypatch.setattr(finkelstein2021, "require_verified", lambda *a, **k: None)
    got = finkelstein2021._unblinded_outcomes(relative, [11, 13], raw_root=tmp_path)
    assert got == {11: ("incorrect", "right"), 13: ("early_lick", "right")}
    with pytest.raises(finkelstein2021.FinkelsteinError):
        finkelstein2021._unblinded_outcomes(relative, [11, 99], raw_root=tmp_path)


def test_the_finkelstein_list_file_hash_matches_d188() -> None:
    text = (REPO / "docs" / "decisions.md").read_text(encoding="utf-8")
    recorded = re.search(r"^\| D-188 \|[^\n]*?SHA-256 is `([0-9a-f]{64})`", text, re.MULTILINE)
    assert recorded is not None, "D-188 records no SHA-256"
    assert lock.sha256(REPO / "prereg" / "bio_phase1_finkelstein_heldout.tsv") == recorded.group(1)


@pytest.mark.slow
@pytest.mark.data("finkelstein2021")
def test_the_finkelstein_list_is_rebuilt_with_its_recorded_hash(tmp_path: Path) -> None:
    out = tmp_path / "finkelstein.tsv"
    assert lock.write_finkelstein_list(out=out) == lock.recorded_finkelstein_sha256()


def test_the_scouted_reader_refuses_every_session_but_s2_and_s5(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    relative = "finkelstein2021/sub-1/sub-1_ses-20170101_behavior+ecephys+ogen.nwb"
    with pytest.raises(finkelstein2021.FinkelsteinError, match="scouted"):
        finkelstein2021.scouted_outcomes("sub-1_ses-20170101", relative, [1], raw_root=tmp_path)
    assert set(finkelstein2021.SCOUTED) == {"sub-365942_ses-20170724", "sub-353936_ses-20170617"}


MAP_RECORD = (
    "| D-204 | 2026-10-29 | The fixture's lock. Its SHA-256 is `{}`. | Aarushi | fixture |\n"
)


@pytest.fixture
def locked_map(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    columns: dict[str, Any],
    build: Callable[[dict[str, Any]], Session],
) -> tuple[Path, dict[int, str]]:
    """The fixture session under the v3 MAP lock: every trial listed, alternate trials in the
    score half, its dataset counted as the MAP's, and v1's list pointed at a missing file."""
    processed = tmp_path / "processed"
    (processed / "synthetic").mkdir(parents=True)
    npz, _ = write_session(build(columns), processed / "synthetic")
    ids = [int(t) for t in columns["trials"]["trial_id"]]
    halves = {t: "score" if k % 2 else "fit" for k, t in enumerate(ids)}
    list_file = tmp_path / "map_heldout.tsv"
    _write_list(list_file, halves)
    record = tmp_path / "decisions.md"
    record.write_text(MAP_RECORD.format(lock.sha256(list_file)), encoding="utf-8")
    monkeypatch.setattr(lock, "MAP_DATASETS", ("synthetic",))
    monkeypatch.setattr(lock, "MAP_LIST_FILE", list_file)
    monkeypatch.setattr(lock, "MAP_RECORD_FILE", record)
    monkeypatch.setattr(lock, "PROCESSED_ROOT", processed)
    monkeypatch.setattr(lock, "LIST_FILE", tmp_path / "absent.tsv")
    return npz, halves


def test_map_locks_the_score_half_and_every_silenced_trial(
    locked_map: tuple[Path, dict[int, str]], columns: dict[str, Any]
) -> None:
    npz, halves = locked_map
    trials = read_session(npz).trials
    stored = columns["trials"]
    for i, trial in enumerate(trials["trial_id"].tolist()):
        hidden = halves[trial] == "score" or bool(stored["perturbed"][i])
        for field in lock.OUTCOME_FIELDS:
            want = lock.LOCKED if hidden else stored[field][i]
            assert trials[field][i] == want, (trial, field)


def test_the_map_list_file_hash_matches_d204() -> None:
    text = (REPO / "docs" / "decisions.md").read_text(encoding="utf-8")
    recorded = re.search(r"^\| D-204 \|[^\n]*?SHA-256 is `([0-9a-f]{64})`", text, re.MULTILINE)
    assert recorded is not None, "D-204 records no SHA-256"
    assert lock.sha256(REPO / "prereg" / "bio_phase1_v3_map_heldout.tsv") == recorded.group(1)
