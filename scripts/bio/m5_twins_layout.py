"""M5's fly twins for M1 at the reader's layout (D-344, `prereg/bio_measure_m5_v2.md`): v1's twins,
`m5_twins.run` unchanged, with 38 and 39 volumes a stretch, the whole volumes Kim 2017's reader
finds in the 5 s before a jump, in place of v1's 40.

Every other value is v1's: 10 animals, 64 stretches, R, sigma, the unreadable share, the four
regimes, 1,000 datasets a regime, the seed rule and the primary lag rule. The longest lag is the
stretch's length less 1, as v1's 39 was for 40. M3's stretches are 1,165 or 1,166 volumes against
v1's 1,166, so M3 is not rerun.

Writes reports/bio/m5_v2/twins_layout_m1_38.json.gz and twins_layout_m1_39.json.gz, each with the
commit and whether the tree was clean, gzipped as the other v2 records are (D-353).

    python -I scripts/bio/m5_twins_layout.py 38|39 [DATASETS]
"""

from __future__ import annotations

import gzip
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m5_twins as tw

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "m5_v2"


def main(argv: list[str]) -> int:
    frames = int(argv[1])
    datasets = int(argv[2]) if len(argv) > 2 else 1000
    if frames not in (38, 39):
        raise SystemExit("38 or 39 volumes a stretch")
    name = f"m1_{frames}"
    tw.SUBSETS[name] = dict(tw.SUBSETS["m1"]) | {"frames": frames, "max_lag": frames - 1}
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()  # fmt: skip
    # The outputs of runs queued beside this one are untracked files under reports/, so the tree
    # is read as clean when nothing outside reports/ differs from the commit, untracked code
    # included.
    dirty = subprocess.run([*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
                           capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    t0 = time.time()
    res = tw.run(name, datasets)
    res |= {"commit": commit, "tree_clean": not dirty, "seconds": round(time.time() - t0, 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    tail = "" if datasets >= 1000 else "_trial"
    (OUT / f"twins_layout_{name}{tail}.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1) + "\n").encode(), 9, mtime=0)
    )
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
