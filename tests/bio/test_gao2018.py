"""Gao 2018's blinded reader and its held-out list, on a synthetic file (D-437 item 5)."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import h5py
import numpy as np
import pytest

from intention.bio.data import gao2018, lock


def _file(path: Path, outcomes: bool) -> Path:
    n = 60
    start = 10.0 * np.arange(n)
    with h5py.File(path, "w") as f:
        t = f.create_group("intervals/trials")
        t["id"] = np.arange(n)
        t["photo_stim_id"] = [str(v) for v in np.resize([0, 0, 5, 6], n)]
        for name, at in zip(gao2018.TIMES, (0.0, 0.5, 1.8, 3.1, 5.0), strict=True):
            t[name] = start + at
        if outcomes:
            t["response"] = ["HitR"] * n
            t["lick_early"] = np.zeros(n, dtype=int)
    return path


def test_the_reader_needs_no_outcome_column(tmp_path: Path) -> None:
    table = gao2018.trials(_file(tmp_path / "a.nwb", outcomes=False))
    assert not set(gao2018.OUTCOME_COLUMNS) & set(table.dtype.names or ())
    assert set(table["lick_side_instructed"].tolist()) == {gao2018.NOT_READ}
    assert np.allclose(table["cue_time"] - table["pole_out_time"], 1.3)


def test_the_split_is_the_same_with_and_without_outcomes(tmp_path: Path) -> None:
    (tmp_path / "x").mkdir()
    (tmp_path / "y").mkdir()
    rows = [
        list(gao2018.rows_of([_file(tmp_path / d / "s.nwb", outcomes=o)]))
        for d, o in (("x", False), ("y", True))
    ]
    assert rows[0] == rows[1]
    assert Counter(r[3] for r in rows[0]) == {"fit": 14, "score": 16}  # 15 a code, rounded down


def test_the_committed_list_matches_its_hash_and_its_counts() -> None:
    halves = gao2018.halves()
    assert Counter(halves.values()) == {"fit": 1889, "score": 1937}
    assert len({session for session, _ in halves}) == 54


def test_a_changed_list_is_refused(tmp_path: Path) -> None:
    changed = tmp_path / "list.tsv"
    changed.write_text(gao2018.LIST_FILE.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(lock.LockError):
        gao2018.halves(changed)
