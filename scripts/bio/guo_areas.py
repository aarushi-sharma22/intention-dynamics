"""The recorded area of each extracellular file of Guo 2017, DANDI 000009, from its electrode
metadata alone (D-319).

Each file is opened through ``stream.RangeFile`` by HTTP range requests of 16 KiB, and nothing of
it is written to disk. Only three things are read: the attributes of each electrode group under
``/general/extracellular_ephys``, the ``location`` column of the electrodes table, and whether the
file has a trials table at ``/intervals/trials``. The trials table's length, the units table and
every signal, event and behaviour array are left unopened, so no count of trials or units is
taken. The 36 whole-cell files are not opened.

    env -u VIRTUAL_ENV uv run python scripts/bio/guo_areas.py   # writes guo_areas.json
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import h5py
import requests

from intention.bio.data.stream import RangeFile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "bio" / "prediction_split" / "guo_areas.json"
VERSION = "0.220126.1903"
API = f"https://api.dandiarchive.org/api/dandisets/000009/versions/{VERSION}/assets/"
BLOCK = 16 * 1024
EXTRACELLULAR = ("_ecephys.nwb", "_ecephys+ogen.nwb")
GROUPS = "/general/extracellular_ephys"


def listing() -> list[dict[str, Any]]:
    """Every asset of the published version, with its path, size and S3 address."""
    out: list[dict[str, Any]] = []
    url: str | None = API + "?metadata=true&page_size=200"
    while url:
        page = requests.get(url, timeout=60).json()
        for r in page["results"]:
            s3 = [u for u in r["metadata"]["contentUrl"] if "s3.amazonaws.com" in u]
            out.append({"path": r["path"], "bytes": r["size"], "url": s3[0]})
        url = page["next"]
    return out


def text(v: Any) -> str:
    return v.decode() if isinstance(v, bytes) else str(v)


def field(label: str, key: str) -> str:
    """The value after ``key:`` in a group's location label. ``brain_region`` is the only field that
    names the area, since the scout found ALM's coordinates in a thalamic group
    (docs/bio/scouting_guo2017.md)."""
    m = re.search(key + r":\s*([^;\n]+)", label)
    return m.group(1).strip() if m else ""


def read(asset: dict[str, Any]) -> dict[str, Any]:
    raw = RangeFile(asset["url"], asset["bytes"], block=BLOCK)
    with h5py.File(raw, "r") as f:
        groups = []
        for name, g in f[GROUPS].items():
            if name == "electrodes" or not isinstance(g, h5py.Group):
                continue
            loc = text(g.attrs.get("location", ""))
            groups.append({
                "group": name,
                "location": loc,
                "description": text(g.attrs.get("description", "")),
                "brain_region": field(loc, "brain_region"),
                "hemisphere": field(loc, "hemisphere"),
            })  # fmt: skip
        locations = Counter(text(v) for v in f[GROUPS + "/electrodes/location"][()])
        trials_table = "intervals" in f and "trials" in f["intervals"]
    return {
        "path": asset["path"],
        "subject": asset["path"].split("/")[0].removeprefix("sub-"),
        "bytes": asset["bytes"],
        "groups": groups,
        "areas": sorted({g["brain_region"] for g in groups if g["brain_region"]}),
        "electrode_locations": dict(locations),
        "trials_table": trials_table,
        "range_requests": raw.requests,
        "bytes_read": raw.bytes,
    }


def main() -> int:
    assets = listing()
    ext = [a for a in assets if a["path"].endswith(EXTRACELLULAR)]
    files = []
    for i, a in enumerate(ext, 1):
        files.append(read(a))
        print(f"{i}/{len(ext)} {a['path']} {files[-1]['areas']}", flush=True)
    rec = {
        "dandiset": "000009",
        "version": VERSION,
        "decisions": ["D-319"],
        "read": "electrode group attributes and the electrodes table's location column only, "
        f"by HTTP range requests of {BLOCK} B with nothing written to disk, and whether a trials "
        "table exists without its length. No units table, signal, event or behaviour array.",
        "dataset_bytes": sum(a["bytes"] for a in assets),
        "dataset_files": len(assets),
        "extracellular_bytes": sum(a["bytes"] for a in ext),
        "extracellular_files": len(ext),
        "bytes_read": sum(r["bytes_read"] for r in files),
        "range_requests": sum(r["range_requests"] for r in files),
        "files": files,
    }  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print("written", OUT, "bytes read", rec["bytes_read"], "requests", rec["range_requests"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
