"""Write the held-out list of Gao 2018 and its count of trials and units per session (D-437 item 5).

It opens each file's trial ids, light codes, trial times, unit classes and subject fields, and no
outcome column. The list goes to prereg/bio_gao2018_heldout.tsv and its SHA-256 is printed, to be
recorded in src/intention/bio/data/gao2018.py. The counts go to reports/bio/gao2018/sessions.tsv,
which the data card reads from.

    uv run python scripts/bio/build_gao2018_list.py
"""

from __future__ import annotations

import collections
import json

import h5py
import numpy as np

from intention.bio.data import gao2018, lock
from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "gao2018" / "sessions.tsv"


def main() -> None:
    paths = gao2018.files()
    digest = lock._write_rows(gao2018.rows_of(paths), gao2018.LIST_FILE)
    names = list(gao2018.CODES.values())
    head = ["session", "mouse", "light_side", "units", "pyramidal", "fast_spiking", "trials"]
    lines = ["\t".join([*head, *names, "delay_min_s", "delay_median_s", "delay_max_s"])]
    for path in paths:
        table = gao2018.trials(path)
        count = collections.Counter(table["perturbation_site"].tolist())
        delay = table["cue_time"] - table["pole_out_time"]
        with h5py.File(path, "r") as f:
            mouse = f["general/subject/subject_id"].asstr()[()]
            cells = collections.Counter(f["units/cell_type"].asstr()[()].tolist())
            sites = [
                json.loads(g["location"].asstr()[()]) for g in f["general/optogenetics"].values()
            ]
        (side,) = {s["hemisphere"] for s in sites}
        row = [path.stem, mouse, side, sum(cells.values()), cells["pyramidal"], cells["FS"]]
        row += [table.size, *(count[n] for n in names)]
        row += [f"{v:.3f}" for v in (delay.min(), float(np.median(delay)), delay.max())]
        lines.append("\t".join(str(v) for v in row))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(paths)} files, list SHA-256 {digest}")


if __name__ == "__main__":
    main()
