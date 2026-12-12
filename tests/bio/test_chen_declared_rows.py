"""D-397: Chen's raw reader decodes the declared trials alone. Two synthetic sessions in Chen's
layout, one stored in MATLAB's transpose and one not, each with a declared list smaller than the
session. The trials that reach the decoder are counted session by session and must equal the
declared trials, and a reader that hands the decoder one trial more is refused before any is
decoded."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import pytest

from intention.bio.data import chen2021

NAMES = ["HitR", "HitL", "ErrR", "ErrL", "NoLickR", "NoLickL", "LickEarly", "StimTrials"]
PATTERNS = [("HitR",), ("ErrL", "StimTrials"), ("NoLickR",), ("HitL", "LickEarly"), ("ErrR",)]
#: session file -> (trial ids, stored in MATLAB's transpose, declared trial ids)
SESSIONS: dict[str, tuple[list[int], bool, list[int]]] = {
    "s1.mat": (list(range(11, 19)), True, [12, 15, 17]),
    "s2.mat": (list(range(21, 31)), False, [30, 21]),
}


def _rows(n: int) -> np.ndarray:
    rows = np.zeros((len(NAMES), n), dtype=float)
    for i in range(n):
        for name in PATTERNS[i % len(PATTERNS)]:
            rows[NAMES.index(name), i] = 1.0
    return rows


def _write(path: Path, ids: list[int], transposed: bool) -> None:
    """A session file holding Chen's trial fields, trialIds, trialTypeStr and trialTypeMat."""
    with h5py.File(path, "w") as f:
        obj = f.create_group("obj")
        obj.create_dataset("trialIds", data=np.asarray(ids, dtype=float)[None, :])
        refs = []
        for i, name in enumerate(NAMES):
            codes = np.asarray([ord(c) for c in name], dtype=np.uint16)[:, None]
            node = f.create_dataset(f"#refs#/n{i}", data=codes)
            node.attrs["MATLAB_class"] = np.bytes_(b"char")
            refs.append(node.ref)
        obj.create_dataset("trialTypeStr", data=np.asarray(refs, dtype=h5py.ref_dtype)[None, :])
        rows = _rows(len(ids))
        obj.create_dataset("trialTypeMat", data=rows.T if transposed else rows)


@pytest.fixture
def sessions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The two session files under a raw root, with the checksum check stubbed out, since the
    files are synthetic and the check decodes nothing."""
    for name, (ids, transposed, _) in SESSIONS.items():
        _write(tmp_path / name, ids, transposed)
    monkeypatch.setattr(chen2021, "source_paths", lambda relative: [relative])
    monkeypatch.setattr(chen2021, "require_verified", lambda *a, **k: None)
    return tmp_path


@pytest.fixture
def decoded(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """The number of trials each call of the decoder receives, in call order."""
    seen: list[int] = []
    decode = chen2021._outcomes

    def counted(names: list[str], rows: np.ndarray, silenced: np.ndarray) -> Any:
        seen.append(rows.shape[1])
        return decode(names, rows, silenced)

    monkeypatch.setattr(chen2021, "_outcomes", counted)
    return seen


def _expected(ids: list[int], declared: list[int]) -> dict[int, tuple[str, str]]:
    out = chen2021._outcomes(NAMES, _rows(len(ids)).astype(bool), np.zeros(len(ids), dtype=bool))
    return {t: (o, a) for t, (o, _, a) in zip(ids, out, strict=True) if t in declared}


def test_the_trials_decoded_equal_the_trials_declared_session_by_session(
    sessions: Path, decoded: list[int]
) -> None:
    for name, (ids, _, declared) in SESSIONS.items():
        want = _expected(ids, declared)
        decoded.clear()
        got = chen2021._unblinded_outcomes(name, declared, raw_root=sessions)
        why = f"{name}: {sum(decoded)} decoded, {len(declared)} declared"
        assert decoded == [len(declared)], why
        assert got == want, name


def _one_more(f: h5py.File, wanted: list[int]) -> tuple[np.ndarray, list[str], np.ndarray]:
    """A reader that returns one undeclared trial beside the declared ones."""
    ids, names, rows = chen2021._trial_rows(f)
    extra = next(int(t) for t in ids if int(t) not in set(wanted))
    cols = np.flatnonzero(np.isin(ids, [*wanted, extra]))
    return ids[cols], names, rows[:, cols]


def _every_trial(f: h5py.File, wanted: list[int]) -> tuple[np.ndarray, list[str], np.ndarray]:
    """v1's reader: every trial of the session."""
    return chen2021._trial_rows(f)


@pytest.mark.parametrize("reader", [_one_more, _every_trial])
def test_a_reader_that_returns_an_undeclared_trial_fails(
    sessions: Path,
    decoded: list[int],
    monkeypatch: pytest.MonkeyPatch,
    reader: Callable[[h5py.File, list[int]], tuple[np.ndarray, list[str], np.ndarray]],
) -> None:
    monkeypatch.setattr(chen2021, "_declared_rows", reader)
    for name, (_, _, declared) in SESSIONS.items():
        with pytest.raises(chen2021.ChenError, match="D-397"):
            chen2021._unblinded_outcomes(name, declared, raw_root=sessions)
    assert decoded == [], "a trial reached the decoder"


def test_an_undeclared_id_is_refused(sessions: Path, decoded: list[int]) -> None:
    with pytest.raises(chen2021.ChenError):
        chen2021._unblinded_outcomes("s1.mat", [12, 99], raw_root=sessions)
    assert decoded == []
