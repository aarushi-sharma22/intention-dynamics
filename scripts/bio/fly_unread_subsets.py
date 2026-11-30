"""The subsets of Kim 2017 and Kim 2019 that no step has read, from the inventories alone, for the
engine fly v1 brief's section 6 as Aarushi rewrote it. No position is read: each file of an unread
subset is hashed as bytes, and its sessions are listed from the inventory. A subset whose positions
any step read is listed as read, with the step named.

Writes reports/bio/fly_unread_subsets.md: each subset's status, and for each unread subset its files
by path under data/raw and bytes with their SHA-256, each hash line carrying the inline allowlist
pragma for the secret scan, as the v2 preregistration records its list's hash.

    python -I scripts/bio/fly_unread_subsets.py KIM2017_PROCESSED_DIR KIM2019_SESSION_DIR
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_unread_subsets.md"
PRAGMA = "<!-- pragma: allowlist secret -->"

# What each step read, by protocol or group, from the records and notes named.
K17_READ = {
    "bump shifting": (
        "D-273 step 4, every session, and the note of 2 November 2026 on four sessions"
    ),
    "control, no CsChrimson": "D-273 step 4, every session, and the note of 2 November 2026 on one",
    "two-site power": "D-273 step 4, every session, and the note of 2 November 2026 on one",
    "three-site power": "D-273 step 4, every session, and the note of 2 November 2026 on one",
    "visual environments": (
        "D-273 step 4: the dark trials' phases for the read noise, and every volume's phase "
        "computed in memory for the session's floor, the bar and scene trials recorded nowhere"
    ),
}
K19_READ = {
    "OFFSET04: Optogenetic bump shift with a natural scene": (
        "D-274 step 4, and its offsets in the inventory"
    ),
    "Experimental group 1-bar: SS96 x 3": "D-274 step 4",
    "opposite stim rotation direction": "D-274 step 4",
    "control: 1-bar Without CsChrimson": "D-274 step 4",
    "Control 1-bar: with CsChrimson, without visual stim": "D-274 step 4",
    "Two-bar Without CsChrimson": "D-274 step 4",
    "OFFSET07: half ring remapping": "D-274 step 4, and its offsets in the inventory",
    "OFFSET07v2: 60d span only": "D-274 step 4",
    "OFFSET07v4 60d with some testing begin in the stim domain": "D-274 step 4",
    "OFFSET07v5, 180d with natural scene": "D-274 step 4",
    "OFFSET12: 4-obj with different elevations, with two different orders": (
        "the inventory, D-274 step 3, which recorded the authors' deposited per-trial offsets "
        "of its 10 flies from OFFSET10_data.mat"
    ),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def under_raw(p: Path) -> str:
    """A path from the data root, data/raw, on, the same on every machine."""
    parts = p.resolve().parts
    return "/".join(parts[len(parts) - parts[::-1].index("raw") :])


def kim2017(root: Path) -> list[dict[str, Any]]:
    inv = json.loads((REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
    by: dict[str, list[dict[str, Any]]] = {}
    for s in inv["sessions"]:
        by.setdefault(s["protocol"], []).append(s)
    out = []
    for prot, ss in sorted(by.items()):
        row: dict[str, Any] = {
            "dataset": "Kim 2017",
            "subset": prot,
            "sessions": len(ss),
            "flies_inferred": len({s["fly_inferred"] for s in ss}),
            "records": sum(s["trials"] for s in ss),
            "zip": sorted({s["zip"] for s in ss}),
        }
        if prot in K17_READ:
            row |= {"status": "read", "read_by": K17_READ[prot]}
        else:
            files = []
            for zname in sorted({s["zip"] for s in ss}):
                z = zipfile.ZipFile(root / zname)
                mine = [s for s in ss if s["zip"] == zname]
                keys = {s["file"][: -len("_compact.mat")] for s in mine}
                # every member carrying a session's id: its compact and Bayesian files by their
                # stem, and the authors' own files, `..._<session>_<time>...`, by the id between
                # separators, so that 20170111a never takes 20170111a2's files
                ids = re.compile(
                    r"(^|_)(" + "|".join(re.escape(s["session"]) for s in mine) + r")(_|\.)"
                )
                for info in z.infolist():
                    base = info.filename.split("/")[-1]
                    stem = base.rsplit("_", 1)[0] if base.endswith(".mat") else base
                    if base.startswith("._") or info.is_dir():
                        continue
                    if stem not in keys and not ids.search(base):
                        continue
                    files.append(
                        {
                            "path": f"{under_raw(root / zname)}: {info.filename}",
                            "bytes": info.file_size,
                            "sha256": sha(z.read(info.filename)),
                        }
                    )
            row |= {"status": "unread by any step", "files": files}
        out.append(row)
    return out


def kim2019(session_dir: Path) -> list[dict[str, Any]]:
    inv = json.loads((REPO / "reports/bio/kim2019_scout/inventory.json").read_text())
    by: dict[str, list[dict[str, Any]]] = {}
    for s in inv["sessions"]:
        by.setdefault(s.get("group", ""), []).append(s)
    out = []
    for grp, ss in sorted(by.items()):
        row: dict[str, Any] = {
            "dataset": "Kim 2019",
            "subset": grp,
            "experiment": ss[0]["experiment"],
            "sessions": len(ss),
            "trials_a_session": sorted({s["trials"] for s in ss}),
            "trial_kinds": sorted({d for s in ss for d in s["trial_descriptions"]}),
        }
        if grp in K19_READ:
            row |= {"status": "read", "read_by": K19_READ[grp]}
        else:
            files = []
            for s in ss:
                for name in (s["file"], s["stack_file"]):
                    p = session_dir / name
                    files.append(
                        {
                            "path": under_raw(p),
                            "bytes": p.stat().st_size,
                            "sha256": sha(p.read_bytes()),
                        }
                    )
            row |= {"status": "unread by any step", "files": files}
        out.append(row)
    return out


def listing(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# The unread subsets' files and their hashes",
        "",
        "Written by `scripts/bio/fly_unread_subsets.py` from the inventories, every file of",
        "each unread subset hashed as bytes and not parsed, for L-06 and for any later lock on",
        "them. The subsets and their claims are in `docs/bio/2026-11-30_fly_unread_subsets.md`.",
        "Paths are from `data/raw/` on, and a Kim 2017 file is a member of the deposit's zip",
        "archive named before the colon. Each hash line carries the secret scan's inline",
        "allowlist pragma, as the v2 preregistration records its list's hash.",
        "",
        "| dataset | subset | sessions | status | files | megabytes |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        files = r.get("files", [])
        status = r["status"] if r["status"] != "read" else f"read, {r['read_by']}"
        mb = f"{sum(f['bytes'] for f in files) / 1e6:,.0f}" if files else ""
        lines.append(
            f"| {r['dataset']} | {r['subset']} | {r['sessions']} | {status} | {len(files)} | {mb} |"
        )
    for r in rows:
        if not r.get("files"):
            continue
        lines += ["", f"## {r['dataset']}, {r['subset']}", "", "| file | bytes | SHA-256 |",
                  "|---|---|---|"]  # fmt: skip
        lines += [
            f"| `{f['path']}` | {f['bytes']:,} | `{f['sha256']}` {PRAGMA} |" for f in r["files"]
        ]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    rows = kim2017(Path(argv[1])) + kim2019(Path(argv[2]))
    OUT.write_text(listing(rows), encoding="utf-8")
    for r in rows:
        n = len(r.get("files", []))
        print(
            f"{r['dataset']} | {r['subset'][:60]} | {r['sessions']} sessions | {r['status']} | {n}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
