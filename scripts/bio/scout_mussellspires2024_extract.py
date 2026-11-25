"""Scout of Mussells Pires et al. 2024, step 2: extract only the two imaging folders step 4 uses,
and read every folder's `summary.csv` inside the zip without extracting the rest (D-266).

Members are extracted one by one, each checked to stay inside the target directory. Writes
reports/bio/mussellspires2024_scout/zip_summaries.json.

    python -I scripts/bio/scout_mussellspires2024_extract.py ZIP_PATH TARGET_DIR
"""

from __future__ import annotations

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mussellspires2024_scout"
KEEP = ("EPG_FC2_imaging/", "FC2_stimulation/")


def main(argv: list[str]) -> int:
    zpath, target = Path(argv[1]), Path(argv[2]).resolve()
    target.mkdir(parents=True, exist_ok=True)
    summaries = {}
    extracted = 0
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            name = info.filename
            if name.endswith("summary.csv"):
                with z.open(info) as fh:
                    rows = list(csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")))
                summaries[name] = rows
            if info.is_dir() or not any(f"/{k}" in f"/{name}" for k in KEEP):
                continue
            dest = (target / name).resolve()
            if target not in dest.parents:
                print("skipped, outside the target:", name)
                continue
            z.extract(info, target)
            extracted += info.file_size
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "zip_summaries.json").write_text(
        json.dumps(summaries, indent=1) + "\n", encoding="utf-8"
    )
    print(f"extracted {extracted} bytes, {len(summaries)} summary files read in the zip")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
