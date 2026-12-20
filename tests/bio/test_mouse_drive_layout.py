"""The layout record of D-398 item 1, on synthetic files in Chen's layout: it tells chunked from
contiguous storage, finds the trial axis from the shapes alone, and names the sessions the score
stage read from their raw files."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import h5py
import numpy as np

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "mouse_drive_layout", SCRIPTS / "mouse_drive_layout.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ml = _load()


def _write(path: Path, n: int, k: int, chunks: tuple[int, int] | None) -> None:
    with h5py.File(path, "w") as f:
        obj = f.create_group("obj")
        obj.create_dataset("trialIds", data=np.arange(n, dtype=float)[None, :])
        obj.create_dataset("trialTypeStr", shape=(1, k), dtype=h5py.ref_dtype)
        rows = np.zeros((n, k))
        if chunks is None:
            obj.create_dataset("trialTypeMat", data=rows)
        else:
            obj.create_dataset("trialTypeMat", data=rows, chunks=chunks, compression="gzip")


def test_the_layout_is_read_from_metadata(tmp_path: Path) -> None:
    _write(tmp_path / "a.mat", 300, 8, (100, 8))
    _write(tmp_path / "b.mat", 300, 8, None)
    a, b = ml.layout(tmp_path / "a.mat"), ml.layout(tmp_path / "b.mat")
    assert a["layout"] == "chunked" and a["trials_per_chunk"] == 100
    assert a["compression"] == "gzip" and a["trials"] == 300
    assert b["layout"] == "contiguous" and b["chunks"] is None and b["trials_per_chunk"] is None
    s = ml.summary({"a": a, "b": b})
    assert s["layout"] == {"chunked": 1, "contiguous": 1}
    assert s["trials_per_chunk"] == [100, 100] and s["chunk_holds_every_trial"] == 0


def test_only_chen_sessions_with_a_declared_trial_count() -> None:
    def counts(n: int) -> dict[str, dict[str, dict[str, int]]]:
        return {"cell": {"left": {"correct": n}, "right": {"correct": 0}}}

    rec = {"per_session": [
        {"dataset": "chen2021", "session": "c1", "silenced": counts(3), "other": {}},
        {"dataset": "chen2021", "session": "c2", "silenced": {}, "other": {}},
        {"dataset": "chen2021", "session": "c3", "silenced": {}, "other": {"x": 1}},
        {"dataset": "map2024", "session": "m1", "silenced": counts(5), "other": {}},
    ]}  # fmt: skip
    assert ml.decoded_sessions(rec) == ["c1", "c3"]
