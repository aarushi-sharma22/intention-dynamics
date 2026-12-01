"""Run the engine's fly presets, fly v1.1, and write their report: each preset a reproduction read
by its scout's own rule beside the record's number (`intention.bio.engine.fly_presets`). The light
on the goal is run again at the rows it missed with before D-276, the valley's width at the bound of
86° and the light's strength by the equilibrium formula, and that miss is kept in the report.

Writes reports/engine/fly_v1_presets.md, reports/engine/fly_v1_presets.json and the fly page's data,
reports/engine/fly_v1_data.json: the presets with their readings and a few of the engine's runs of
each, the fly's rows of the parameter table, its load list and its prediction rows, every number
read from its source.

    uv run python scripts/bio/engine_fly_presets.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from typing import Any

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine.fly_presets import FLY_PRESETS, maimon_light, sample
from intention.bio.engine.params import Param, Parameters

OUT_MD = REPO_ROOT / "reports" / "engine" / "fly_v1_presets.md"
OUT_JSON = REPO_ROOT / "reports" / "engine" / "fly_v1_presets.json"
OUT_PAGE = REPO_ROOT / "reports" / "engine" / "fly_v1_data.json"
RUNS, SEED = 1000, 20261202


def before_d276(p: Parameters) -> Parameters:
    """The goal's rows before D-276: the width at site A's median landing, 86.4°, and the light's
    strength k_g s / (1 - s) at each end of the stiffness, s the measured landing share."""
    rec = json.loads((REPO_ROOT / "reports/bio/engine_fly_rows.json").read_text(encoding="utf-8"))
    bound = rec["measured"]["goal.width"]["bound_before"]
    share = rec["measured"]["goal.light"]["landing_share"]
    st = p.get("fly.goal.stiffness")
    ends = {"low": st["low"], "high": st["high"], "middle": (st["low"] + st["high"]) / 2}
    light = dict(p.get("fly.light.goal.mussellspires2024_chr"))
    light["pull"] = {k: v * share / (1 - share) for k, v in ends.items()}
    rows = {
        "fly.goal.width": Param("fly.goal.width", bound, "B", "before D-276"),
        "fly.light.goal.mussellspires2024_chr": Param(
            "fly.light.goal.mussellspires2024_chr", light, "B", "before D-276"
        ),
    }
    return Parameters(p.rows | rows, p.source)


def iv(x: dict[str, Any], nd: int = 2) -> str:
    """A value with its interval, the engine's or the record's."""
    if "value" not in x:
        x = {"value": x.get("share"), "interval": x.get("interval")}
    v, i = x["value"], x.get("interval")
    if v is None:
        return "none"
    if not i or i[0] is None:
        return f"{v:.{nd}f}"
    return f"{v:.{nd}f} ({i[0]:.{nd}f} to {i[1]:.{nd}f})"


def rows_for(name: str, r: dict[str, Any]) -> list[tuple[str, str, str]]:  # noqa: PLR0912  # one reading form per preset
    out: list[tuple[str, str, str]] = []
    if name.startswith("maimon_light"):
        for k, m in r["measured"].items():
            eng = "; ".join(f"{s} {iv(r[f'stiffness {s}'][k])}" for s in ("low", "high"))
            out.append((k, eng.replace(";", ","), iv(m)))
    elif name == "maimon_jumps":
        for ring in ("compass", "goal"):
            e, m = r["engine"][ring], r["measured"][ring]
            out.append((f"{ring}, moved", iv(e["moved"]), f"{m['moved']:.2f}"))
            out.append((f"{ring}, moved at sham onsets", iv(e["moved at sham onsets"]),
                        f"{m['moved at sham onsets']:.2f}"))  # fmt: skip
            out.append((f"{ring}, movement in the jump's direction, median",
                        iv(e["movement, median"], 1),
                        f"{m['movement, median per fly']:.1f}"))  # fmt: skip
    elif name.startswith("kim2017"):
        for cell, v in r["cells"].items():
            name_ = cell.replace(" | ", ", setting ")
            out.append((f"at the site, {name_}", iv(v["engine"]), iv(v["measured"])))
        for cell, v in r.get("by distance", {}).items():
            out.append(
                (f"at the site, {cell}, settings pooled", iv(v["engine"]), iv(v["measured"]))
            )
        for db, v in r.get("share against time", {}).items():
            for t, e in v["engine"].items():
                out.append((f"mean share, {db}, {t} after the first clean volume", iv(e),
                            f"{v['measured'][t]:.2f}"))  # fmt: skip
    elif name == "kim2019_training":
        for grp, v in r.items():
            for k in ("share after", "share 195 s"):
                out.append((f"{grp.replace('_', ' ')}, {k}", iv(v[k]), iv(v["measured"][k])))
    elif name == "kim2019_partial":
        for k in ("inside", "outside"):
            out.append((f"absolute change {k} the span, degrees", iv(r[k], 1),
                        iv(r["measured"][k], 1)))  # fmt: skip
        if "outside, signed" in r:
            out.append(
                (
                    "change outside the span signed along the inside shift, degrees",
                    iv(r["outside, signed"], 1),
                    "read after the prediction, Test B",
                )
            )
    return out


NOTES = {
    "maimon_light": (
        "Run at the rows of D-276: the valley with no rim within 180° and the light's strength "
        "solved on the landing read at D-266's time. The landing share reproduces by construction. "
        "In v1.1 the goal changes act under the light and after it, so the landing and the "
        "return are a consequence of them, reported beside v1's in "
        "`reports/bio/fly_v1_1/tests.md` and not a test (D-281)."
    ),
    "maimon_light, before D-276": (
        "The miss that set D-276, kept: at the width of 86°, site A's landing 9° inside the rim, "
        "the goal's noise carries the bump over it within the 30 s light and the light drags it to "
        "the site, where it stays, and the equilibrium formula reads the landing at equilibrium "
        "and not at D-266's frame."
    ),
    "maimon_jumps": (
        "Open loop, each jump 1.99 s, read by D-266's windows and bound with the read error and "
        "the mask, as the read check confirms. The compass's median movement reproduces by "
        "construction. In v1.1 the goal carries the measured goal changes, and whether its moved "
        "shares at the jumps and at sham onsets come within the flies' intervals is Test A "
        "(D-281), reported in `reports/bio/fly_v1_1/tests.md`."
    ),
    "kim2017_bump_shifting": (
        "Each cell's strength was solved on this reading, a reproduction by construction."
    ),
    "kim2017_three_site": (
        "Each setting and distance's strength was solved on this reading. The settings pooled and "
        "the share against time, from the engine's own landings, are the engine's own."
    ),
    "kim2017_control": (
        "The control flies' light pulls nothing, by rule, and the shares are the drift's."
    ),
    "kim2019_training": (
        "The trained share is set by its row, a reproduction by construction. The attempted shift "
        "is the record's median absolute actual shift over its median share, the flies having "
        "been shifted both ways."
    ),
    "kim2019_partial": (
        "The inside shift is set to the measured change by construction. Outside the span the "
        "offset falls off by the row fitted on the two 180° groups, the outside probes at ±178°, "
        "148° from the edge, where the flies' sat. The outside, signed and absolute, is Test B's "
        "prediction across groups (D-281, D-282), reported in `reports/bio/fly_v1_1/tests.md`."
    ),
}


def table_rows(path: str, columns: int) -> list[list[str]]:
    """Every row of every markdown table in ``path`` with ``columns`` cells, header and rule rows
    left out, as the mouse page's exporter reads them."""
    out = []
    for line in (REPO_ROOT / path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or set(line.replace("|", "").strip()) <= {"-"}:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) == columns and cells[0] not in ("part", "#", "key", "grade"):
            out.append(cells)
    return out


def meta(commit: str) -> dict[str, str]:
    def git(*args: str) -> str:
        got = subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=False
        )
        return got.stdout.strip()

    remote = git("remote", "get-url", "origin")
    remote = re.sub(r"^git@github\.com:", "https://github.com/", remote).removesuffix(".git")
    return {"commit": commit[:7], "repository": remote,
            "tag": git("describe", "--tags", "--abbrev=0", "--match", "engine-fly-v1*"),
            "built": datetime.now(tz=UTC).date().isoformat()}  # fmt: skip


def page_data(p: Parameters, results: dict[str, Any], commit: str) -> dict[str, Any]:
    """What the fly page is built from, every number read from its source."""
    heads = ("part", "parameter", "value", "dataset", "record", "grade")
    params = [
        dict(zip(heads, c, strict=True))
        for c in table_rows("docs/bio/engine_parameters.md", 6)
        if c[0].startswith("fly")
    ]
    pheads = ("row", "predicted", "from", "target", "result", "verdict", "note")
    preds = [
        dict(zip(pheads, c, strict=True))
        for c in table_rows("docs/bio/engine_predictions.md", 7)
        if c[0].startswith("fly")
    ]
    load = [
        {"key": r.key, "value": r.value, "grade": r.grade, "row": r.row}
        for r in p.rows.values()
        if r.key.startswith("fly.")
    ]
    presets: list[dict[str, Any]] = []
    for k, pr in enumerate(FLY_PRESETS):
        presets.append({
            "name": pr.name, "title": pr.title, "channel": pr.channel, "source": pr.source,
            "note": NOTES[pr.name],
            "readings": [list(r) for r in rows_for(pr.name, results[pr.name])],
            "sample": sample(pr.name, p, SEED + 500 + k),
        })  # fmt: skip
    before = results["maimon_light, before D-276"]
    kept: dict[str, Any] = {
        "name": "maimon_light_before_d276",
        "title": "Mussells Pires 2024, the light on the goal at the rows before D-276, the miss "
        "kept", "channel": "direct", "source": "D-266, D-276",
        "note": NOTES["maimon_light, before D-276"],
        "readings": [list(r) for r in rows_for("maimon_light, before D-276", before)],
        "sample": None,
    }  # fmt: skip
    presets.append(kept)
    return {"meta": meta(commit), "parameters": params, "load_list": load,
            "predictions": preds, "presets": presets}  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    t0 = time.time()
    p = Parameters.load()
    results: dict[str, Any] = {}
    for k, pr in enumerate(FLY_PRESETS):
        results[pr.name] = pr.compute(p, RUNS, SEED + 1000 * k)
        print(f"{pr.name} done at {time.time() - t0:.0f} s", flush=True)
    results["maimon_light, before D-276"] = maimon_light(before_d276(p), RUNS, SEED)
    record = {"commit": commit[:7], "runs": RUNS, "seed": SEED, "results": results,
              "seconds": round(time.time() - t0, 1)}  # fmt: skip
    OUT_JSON.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    OUT_PAGE.write_text(
        json.dumps(page_data(p, results, commit), separators=(",", ":")) + "\n", encoding="utf-8"
    )
    lines = [
        "# The engine's presets, fly v1.1",
        "",
        f"Built by `scripts/bio/engine_fly_presets.py` at {commit[:7]} in "
        f"{record['seconds']:.0f} s, "
        f"each preset run by `intention.bio.engine` on its rows of `docs/bio/engine_parameters.md` "
        f"and read by its scout's own rule, {RUNS:,} runs a trial or a light's distance repeated. "
        "Every preset is a reproduction of a scout's reading, not a prediction, and the engine's "
        "intervals are over resampled runs. The record is `reports/engine/fly_v1_presets.json`.",
        "",
    ]
    titles = {pr.name: (pr.title, pr.channel, pr.source) for pr in FLY_PRESETS}
    titles["maimon_light, before D-276"] = (
        "Mussells Pires 2024, the light on the goal at the rows before D-276", "direct",
        "D-266, D-276",
    )  # fmt: skip
    for name, r in results.items():
        title, channel, source = titles[name]
        lines += [f"## {title}", "", f"Channel {channel}. Source {source}. {NOTES[name]}", ""]
        lines += ["| reading | engine | measured |", "|---|---|---|"]
        lines += [f"| {a} | {b} | {c} |" for a, b, c in rows_for(name, r)]
        if name == "maimon_jumps":
            parts = []
            for ring, v in r["read check"].items():
                err, row_r = v["read error, sd of read less path"], v["row's square root of R"]
                un, row_un = v["unreadable share"], v["row's unreadable share"]
                parts.append(
                    f"{ring} read error {err:.1f}° against the row's {row_r:.1f}°, unreadable "
                    f"{un:.2f} against {row_un:.2f}"
                )
            lines += ["", "The read check: " + ", ".join(parts) + "."]
        lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"done in {record['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
