"""D-258's rows with the engine's direct rows back in D-253's form, the pull toward the middle at
each condition's g from D-261's fit. Exploratory, on records and the engine, no outcome of a
silenced trial read.

D-259 has the engine run one direct form, the one it registers, a pull toward the middle at the g
`reports/bio/engine/pull_g_d261.md` fits on each development condition. Every preset but the delay
curve runs through ``run_preset`` on the load list as it now stands, beside the three columns of
`reports/bio/engine/rows_share_d258.md`: D-253's after, the reset-point rows read as raw positions,
and the same rows read as shares of the undisturbed gap. Row 2, Inagaki at 0.3 mW, is D-253's after
as it ran, since its light is the same pull at the same g, 1.997, and is quoted from that record.
The readings are D-253's, fixed before this run: 000363's displacements a hit when the engine's
lies inside the record's interval at 100 ms after light off, the Chen presets and Inagaki's 0.2 mW
preset reported without a verdict.

Under D-253, 000363's direct rows were the constant force per site of D-206, fitted on the toy
twins to reproduce those displacements, so the column of D-253's after is not this form on
000363, and its hits there are not independent of their targets.

Writes reports/bio/engine/rows_pull_d261.md and its run file.

    caffeinate -i uv run python scripts/bio/rows_pull_d261.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_behavioural_sigma_d253 as d253
import rows_share_d258 as share

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import presets as pr

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "rows_pull_d261.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "rows_pull_d261.json.gz"
COLUMNS = (("before", "D-253's after"), ("raw", "raw positions"), ("share", "shares"),
           ("pull", "pull, D-261"))  # fmt: skip


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    earlier = _gz(share.RUN)
    names = [p.name for p in pr.PRESETS if p.name != "inagaki_delays"]
    with ProcessPoolExecutor(max_workers=3) as pool:
        now = list(pool.map(d253.preset_job, [(nm, "after") for nm in names]))
    out: dict[str, Any] = {
        "commit": commit,
        "presets": {
            nm: {
                "before": earlier["presets"][nm]["before"],
                "raw": earlier["presets"][nm]["raw"],
                "share": earlier["presets"][nm]["after"],
                "pull": x,
            }
            for nm, x in zip(names, now, strict=True)
        },
        "row2": earlier["before_row2"],
        "displacement_intervals": earlier["displacement_intervals"],
        "seconds": time.time() - start,
    }
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    lines = [
        "# D-258's rows with the direct rows back in D-253's form",
        "",
        f"Exploratory, built by `scripts/bio/rows_pull_d261.py` at {r['commit'][:7]}. The last "
        "column runs the load list as it now stands, every direct row a pull toward the middle at "
        "the g of `pull_g_d261.md`. Beside it D-253's after, the reset-point rows read as raw "
        "positions, and the same rows read as shares of the undisturbed gap. Under D-253, 000363's "
        "direct rows were the constant force per site of D-206, fitted on the toy twins to those "
        "displacements, so the first column is not this form on 000363.",
        "",
        "Row 2, Inagaki at 0.3 mW, is D-253's after as it ran, the same pull at the same g:",
        "",
        "| start rule | light off | light on | change | gate | row | change read |",
        "|---|---|---|---|---|---|---|",
    ]
    for variant in ("posterior", "stable points"):
        x, v = r["row2"]["pooled"][variant], r["row2"]["read"][variant]
        lines.append(
            f"| {variant} | {d253._pci(x['off'])} | {d253._pci(x['on'])} | "
            f"{d253._pci(x['change'])} | {'holds' if v['gate'] else 'fails'} | {v['row']} | "
            f"{v['change']} |"
        )
    head = "| preset | " + " | ".join(label for _, label in COLUMNS) + " |"
    lines += ["", "## The presets", "", head, "|---|---|---|---|---|"]
    for nm, x in r["presets"].items():
        lines.append(f"| {nm} | " + " | ".join(d253._brief(x[k]) for k, _ in COLUMNS) + " |")
    iv = r["displacement_intervals"]
    labels = " | ".join(lb for _, lb in COLUMNS)
    lines += ["", "000363's displacements 100 ms after light off against the record's interval at "
              "that time (D-253).", "", f"| site and instructed side | recorded | {labels} |",
              "|---|---|---|---|---|---|"]  # fmt: skip
    hits = {k: 0 for k, _ in COLUMNS}
    for site in ("left", "right", "both"):
        x = r["presets"][f"map2024_{site}"]
        for side in ("right", "left"):
            rec = iv[f"alm_{site} {side}"]
            cells = []
            for kind, _ in COLUMNS:
                v = x[kind].get("engine", {}).get(f"{side} instructed")
                hit = v is not None and rec[1] <= v <= rec[2]
                hits[kind] += int(hit)
                cells.append("refused" if v is None else f"{v:+.3f}, {'hit' if hit else 'miss'}")
            lines.append(f"| {site}, {side} | {rec[0]:+.3f} ({rec[1]:+.3f} to {rec[2]:+.3f}) | "
                         + " | ".join(cells) + " |")  # fmt: skip
    lines += ["", "Hits of 6: " + ", ".join(f"{lb} {hits[k]}" for k, lb in COLUMNS) + ".", ""]
    return lines


if __name__ == "__main__":
    sys.exit(main())
