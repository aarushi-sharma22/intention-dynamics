"""Fetch the smoke test's filler sources (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285) into
`data/raw/lm_smoke/`, outside git, and record each file's size and SHA-256 in the markdown listing
`reports/lm/smoke/sources.md`, each hash line carrying the secrets scan's allowlist pragma, as the
L-06 listing's do.

- Neutral prose: five Project Gutenberg books, 1342, 84, 1661, 98 and 2701, public domain in the
  United States, each as its UTF-8 plain-text file from PGLAF's mirror, gutenberg.org refusing
  automated requests.
- The transcript: SQuAD 1.1's validation set (CC BY-SA 4.0), its JSON as the authors publish it.

A file already present with the recorded hash is not fetched again.

    uv run python scripts/lm/fetch_fillers.py
"""

from __future__ import annotations

import hashlib
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw" / "lm_smoke"
OUT = REPO / "reports" / "lm" / "smoke" / "sources.md"
PRAGMA = "<!-- pragma: allowlist secret -->"
BOOKS = (1342, 84, 1661, 98, 2701)


def mirror(book: int) -> str:
    """The book's UTF-8 plain text on PGLAF's mirror, gutenberg.org refusing automated requests
    with a 503 on 1 December 2026. The mirror's folders are the number's digits but the last."""
    digits = "/".join(str(book)[:-1])
    return f"https://gutenberg.pglaf.org/{digits}/{book}/{book}-0.txt"


SOURCES = {
    **{f"gutenberg_{b}.txt": mirror(b) for b in BOOKS},
    "squad_v1.1_dev.json": "https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v1.1.json",
}
LICENCES = {
    **{
        f"gutenberg_{b}.txt": "public domain in the United States (Project Gutenberg)"
        for b in BOOKS
    },
    "squad_v1.1_dev.json": "CC BY-SA 4.0",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def listed(path: Path) -> dict[str, str]:
    """File name to SHA-256, from a listing this script wrote."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        cells = [c.strip(" `") for c in line.split("|")]
        if len(cells) > 5 and cells[1].endswith((".txt", ".json")):
            out[cells[1]] = cells[5].split()[0].strip("`")
    return out


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    known = {k: {"sha256": v} for k, v in listed(OUT).items()}
    record: dict[str, Any] = {
        "fetched": datetime.now(tz=UTC).date().isoformat(),
        "root": "data/raw/lm_smoke",
        "files": {},
    }
    for name, url in SOURCES.items():
        path = RAW / name
        old = known.get(name, {}).get("sha256")
        if not (path.exists() and old and sha256(path) == old):
            req = urllib.request.Request(url, headers={"User-Agent": "intention-dynamics/0.1"})
            with urllib.request.urlopen(req, timeout=120) as r:
                path.write_bytes(r.read())
        record["files"][name] = {
            "url": url,
            "licence": LICENCES[name],
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        print(name, record["files"][name]["bytes"], flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# The smoke test's filler sources",
        "",
        f"Fetched by `scripts/lm/fetch_fillers.py` on {record['fetched']} into "
        f"`{record['root']}/`, outside git. `src/intention/lm/fillers.py` checks each file against "
        "its SHA-256 here before any is used.",
        "",
        "| file | url | licence | bytes | SHA-256 |",
        "|---|---|---|---|---|",
    ]
    for name, f in record["files"].items():
        lines.append(
            f"| `{name}` | {f['url']} | {f['licence']} | {f['bytes']} | `{f['sha256']}` {PRAGMA} |"
        )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
