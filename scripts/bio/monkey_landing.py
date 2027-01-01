"""(e) of the monkey rules, its first check: the end codes of the read half's error trials (D-513).

    uv run python scripts/bio/monkey_landing.py codes ZIP

Each error file is dealt by the halves rule before any trial in it is opened. Its cells are its
targets and electrode settings sorted as numbers, the cell index starts from 0 within the file, and
a cell's trials are counted from which entries of the file hold a trial. Only the read half's trials
without current are then opened, and of those only their event codes. The record counts, for each
session, the completed error types the authors count, target breaks (code 154) and target misses
(code 157), and how many of each carry code 150, the code a landing is read after. D-513 stops (e)
if an error type carries no code 150.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_read_half as rh

OUT = rh.REPORT.parent / "error_codes.json"
TYPES = {154: "target break", 157: "target miss"}


Place = tuple[int, tuple[int, ...], tuple[int, ...]]


def read_places(exists: npt.NDArray[np.bool_], angles: list[int], conds: list[tuple[int, ...]],
                *, m: int, s: int) -> list[Place]:  # fmt: skip
    """The read half's trials of a file laid out as trial, target, amplitude and condition."""
    cells: dict[tuple[int, tuple[int, ...]], list[tuple[int, ...]]] = {}
    for idx in zip(*np.nonzero(exists), strict=True):
        place, ti, ai, ci = (int(v) for v in idx)
        cells.setdefault((angles[ti], conds[ci]), []).append((place, ti, ai, ci))
    out = []
    for c, key in enumerate(sorted(cells)):
        trials = sorted(cells[key])
        assert [t[0] for t in trials] == list(range(len(trials))), key
        mask = rh.deal(len(trials), m, s, c)
        out += [(key[0], key[1], t) for t, r in zip(trials, mask, strict=True) if r]
    return out


def kind(codes: set[int]) -> str:
    for code, name in TYPES.items():
        if code in codes:
            return name
    return "false start" if 160 in codes else "other"


def one_file(path: Path, *, m: int, s: int) -> dict[str, Any]:
    with h5py.File(path, "r") as f:

        def text(ref: Any) -> str:
            return "".join(chr(int(v)) for v in np.asarray(f[ref]).ravel())

        p = f["params"]
        conds = [rh.numbers(text(r)) for r in np.asarray(p["cond_uStimChan"]).ravel()]
        angles = [rh.numbers(text(r))[0] for r in np.asarray(p["cond_targetAngle"]).ravel()]
        refs = np.asarray(f["behavior"])
        assert refs.shape[1] == len(angles) and refs.shape[3] == len(conds)
        exists = np.zeros(refs.shape, dtype=bool)
        for idx in np.ndindex(refs.shape):
            exists[idx] = isinstance(f[refs[idx]], h5py.Group)  # existence only, nothing read
        read = read_places(exists, angles, conds, m=m, s=s)
        counts: dict[str, dict[str, int]] = {}
        for _, cond, idx in read:
            if any(cond):
                continue
            g = f[refs[idx]]
            codes = np.asarray(g["codes"], dtype=float)
            codes = codes if codes.shape[0] == 3 else codes.T
            got = {int(c) for c in codes[0]}
            row = counts.setdefault(kind(got), {"trials": 0, "with_code_150": 0})
            row["trials"] += 1
            row["with_code_150"] += int(150 in got)
    return {"trials_in_file": int(exists.sum()), "read_half": len(read),
            "read_half_without_current": sum(not any(c) for _, c, _ in read),
            "without_current_by_type": counts}  # fmt: skip


def codes(zip_path: str) -> int:
    done = json.loads(rh.REPORT.read_text(encoding="utf-8"))["sessions"]
    rec: dict[str, Any] = {"rule": "D-513, the error deal by the halves seed", "sessions": {}}
    with zipfile.ZipFile(zip_path) as z, tempfile.TemporaryDirectory() as tmp:
        names = sorted(i.filename for i in z.infolist()
                       if i.filename.startswith(rh.PREFIX + "error/")
                       and i.filename.endswith("_err.mat"))  # fmt: skip
        for m, monkey in enumerate(("W", "S")):
            mine = [n for n in names if n.rpartition("/")[2].startswith(monkey)]
            assert [n.rpartition("/")[2].removesuffix("_err.mat") for n in mine] == sorted(
                k for k in done if k.startswith(monkey))  # fmt: skip
            for s, member in enumerate(mine):
                t0 = time.time()
                name = member.rpartition("/")[2].removesuffix("_err.mat")
                local = Path(tmp) / "err.mat"
                with z.open(member) as raw, local.open("wb") as fh:
                    shutil.copyfileobj(raw, fh, 1 << 22)
                rec["sessions"][name] = one_file(local, m=m, s=s)
                print(name, round(time.time() - t0, 1), "s", flush=True)
    total: dict[str, dict[str, int]] = {}
    for r in rec["sessions"].values():
        for k, v in r["without_current_by_type"].items():
            row = total.setdefault(k, {"trials": 0, "with_code_150": 0})
            for j in row:
                row[j] += v[j]
    rec["without_current_total"] = total
    rec["stops"] = [name for name in TYPES.values()
                    if total.get(name, {}).get("with_code_150", 0) == 0]  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"total": total, "stops": rec["stops"]}, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "codes":
        raise SystemExit(str(__doc__))
    raise SystemExit(codes(sys.argv[2]))
