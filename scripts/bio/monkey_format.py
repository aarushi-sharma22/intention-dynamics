"""The check of size and format on Soldado-Magraner 2025, which reads no outcome (D-494 item 5,
`docs/bio/2026-12-20_monkey_halves.md`).

    uv run python scripts/bio/monkey_format.py list ZIP      # names and sizes in the archive
    uv run python scripts/bio/monkey_format.py design ZIP    # the timing fields of every session

The authors' computed results, the folders named stats and figures, are listed by name and size and
are never opened. `design` reads the delay and pulse settings that occur in each session, from the
files whose fields can be read one at a time. No event code, eye trace, time stamp or neural value
is read, and how often a setting occurs is not written, since the files keep trials apart by
outcome. Monkey W's files of correct trials are in an older format that loads the eye traces along
with the settings, so they are left unread here.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import h5py

CLOSED = ("/stats/", "/figures/")
OUT = (Path(__file__).resolve().parents[2] / "reports" / "bio" / "hold_drive_law"
       / "monkey_format.json")  # fmt: skip
VARIES = ("preStimFix", "postStimFix", "fixDuration")
TIMING = (*VARIES, "targetDuration", "xippmexStimDur", "xippmexStimAmp", "xippmexStimFreq",
          "saccadeInitiate", "saccadeTime")  # fmt: skip


def members(z: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    return [i for i in z.infolist() if not i.is_dir() and "__MACOSX" not in i.filename]


def listing(path: str) -> int:
    with zipfile.ZipFile(path) as z:
        by: dict[str, list[zipfile.ZipInfo]] = defaultdict(list)
        for i in members(z):
            by[i.filename.rpartition("/")[0]].append(i)
        for folder, files in sorted(by.items()):
            gb, packed = (sum(getattr(i, k) for i in files) / 1e9
                          for k in ("file_size", "compress_size"))  # fmt: skip
            print(f"{folder}: {len(files)} files, {gb:.2f} GB, {packed:.2f} packed")
            if not any(c in f"/{folder}/" for c in CLOSED):
                for i in files:
                    print("    ", i.filename.rpartition("/")[2], i.file_size)
    return 0


def _numbers(x: Any) -> list[float] | None:
    if x.dtype.kind not in "fiu" or x.attrs.get("MATLAB_empty", 0):
        return None
    return [round(float(v), 4) for v in x[()].ravel()]


def design(path: str) -> int:
    rec: dict[str, Any] = {"decision": "D-494 item 5", "sessions": {}}
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as tmp:
        for i in members(z):
            folder, _, name = i.filename.rpartition("/")
            if any(c in f"/{folder}/" for c in CLOSED) or not name.endswith(".mat"):
                continue
            with z.open(i) as raw:
                if not raw.read(64).startswith(b"MATLAB 7.3"):
                    continue
            one = Path(tmp) / "one.mat"
            with z.open(i) as raw, one.open("wb") as out:
                shutil.copyfileobj(raw, out, 1 << 22)
            with h5py.File(one, "r") as f:
                found: dict[str, set[str]] = defaultdict(set)
                sets: set[str] = set()
                for r in f["behavior"][()].ravel():
                    if f[r].attrs.get("MATLAB_empty", 0):
                        continue
                    info = f[r]["trialinfo"]
                    got = {k: _numbers(info[k]) for k in TIMING if k in info}
                    for k, v in got.items():
                        found[k].add(json.dumps(v))
                    sets.add(json.dumps([got.get(k) for k in VARIES]))
                rec["sessions"].setdefault(name.split(".")[0].removesuffix("_err"), {})[
                    folder.rpartition("/")[2]] = {
                    "settings": {k: [json.loads(v) for v in sorted(vs)] for k, vs in found.items()},
                    "sets_of_" + "_".join(VARIES): [json.loads(v) for v in sorted(sets)],
                }  # fmt: skip
            print(name, "read", flush=True)
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    steps = {"list": listing, "design": design}
    if len(sys.argv) != 3 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    raise SystemExit(steps[sys.argv[1]](sys.argv[2]))
