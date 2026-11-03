"""D-258's rows rerun with the repaired read, every reset point a share of the undisturbed gap
placed between the engine's wells. Exploratory, on records and the engine, no outcome of a
silenced trial read.

Everything is ``rows_d258``'s but the read: Inagaki's bilateral row under both start rules, the
light a pull toward the 0.3 mW reset point from `reports/bio/engine/reset_points_share_d258.md` at
the first read's rate, with each resample of Chen's sessions paired with one of the read's own
resampled pairs, and every preset but the delay curve with the load list's direct rows taken from
the same repaired read. Three columns stand side by side: D-253's after, the rows of the raw
positions as they ran (`reports/bio/engine/rows_d258.md`), and these. The readings are D-253's, as
``rows_d258`` states them, fixed before this run.

Writes reports/bio/engine/rows_share_d258.md and its run file.

    caffeinate -i uv run python scripts/bio/rows_share_d258.py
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
import reset_points_share_d258 as rs
import rows_d258 as rows

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import presets as pr

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "rows_share_d258.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "rows_share_d258.json.gz"


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    x = _gz(rs.RUN)["datasets"]["inagaki2019"][rows.CONDITION]
    read = {"reset": x["reset"], "g": x["g"], "boot": x["boot"],
            "intervals": {"g": x["g_interval"], "reset": x["reset_interval"]}}  # fmt: skip
    raw = _gz(rows.RUN)
    names = [p.name for p in pr.PRESETS if p.name != "inagaki_delays"]
    with ProcessPoolExecutor(max_workers=3) as pool:
        out: dict[str, Any] = {"commit": commit, "row2": rows.row2_part(pool, read)}
        print(f"row 2, {time.time() - start:.0f} s", flush=True)
        after = list(pool.map(d253.preset_job, [(nm, "after") for nm in names]))
    out["presets"] = {
        nm: {"before": raw["presets"][nm]["before"], "raw": raw["presets"][nm]["after"], "after": a}
        for nm, a in zip(names, after, strict=True)
    }
    out["before_row2"], out["raw_row2"] = raw["before_row2"], raw["row2"]
    out["displacement_intervals"] = raw["displacement_intervals"]
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    t = r["row2"]["target"]
    lines = [
        "# D-258's rows with the repaired read",
        "",
        f"Exploratory, built by `scripts/bio/rows_share_d258.py` at {r['commit'][:7]}. The light "
        f"pulls toward Inagaki's 0.3 mW reset point read as a share of the undisturbed gap, "
        f"{r['row2']['reset']:+.3f} on the engine's coordinate, at {r['row2']['g']:.2f} per "
        "second. Beside it D-253's after and the rows of the raw positions as they ran. Intervals "
        "are 95% over 1,000 resamples of sessions, each paired with one of the read's pairs.",
        "",
        "## Row 2, Inagaki at 0.3 mW",
        "",
        "Not independent of the sigma's calibration. Targets "
        f"{d253._pc(t['off'])} with no light, {d253._pc(t['on'])} at 0.3 mW, a change of "
        f"{d253._pc(t['change'])}.",
        "",
        "| start rule | | light off | light on | change | gate | row | change read |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for variant in ("posterior", "stable points"):
        for label, block in (("D-253's after", r["before_row2"]), ("raw positions", r["raw_row2"]),
                             ("repaired read", r["row2"])):  # fmt: skip
            x, v = block["pooled"][variant], block["read"][variant]
            lines.append(
                f"| {variant} | {label} | {d253._pci(x['off'])} | {d253._pci(x['on'])} | "
                f"{d253._pci(x['change'])} | {'holds' if v['gate'] else 'fails'} | {v['row']} | "
                f"{v['change']} |"
            )
    head = "| preset | D-253's after | raw positions | repaired read |"
    lines += ["", "## The presets", "", head, "|---|---|---|---|"]
    for nm, x in r["presets"].items():
        lines.append(f"| {nm} | {d253._brief(x['before'])} | {d253._brief(x['raw'])} | "
                     f"{d253._brief(x['after'])} |")  # fmt: skip
    iv = r["displacement_intervals"]
    lines += ["", "000363's displacements 100 ms after light off against the record's interval at "
              "that time (D-253).", "",
              "| site and instructed side | recorded | D-253's after | raw positions | repaired |",
              "|---|---|---|---|---|"]  # fmt: skip
    for site in ("left", "right", "both"):
        x = r["presets"][f"map2024_{site}"]
        for side in ("right", "left"):
            rec = iv[f"alm_{site} {side}"]
            cells = []
            for kind in ("before", "raw", "after"):
                v = x[kind].get("engine", {}).get(f"{side} instructed")
                cells.append("refused" if v is None else
                             f"{v:+.3f}, {'hit' if rec[1] <= v <= rec[2] else 'miss'}")  # fmt: skip
            lines.append(f"| {site}, {side} | {rec[0]:+.3f} ({rec[1]:+.3f} to {rec[2]:+.3f}) | "
                         f"{cells[0]} | {cells[1]} | {cells[2]} |")  # fmt: skip
    lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main())
