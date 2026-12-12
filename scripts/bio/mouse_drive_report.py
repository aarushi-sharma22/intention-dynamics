"""The score report of the registered drive test (D-392 item 4), written from the score record
alone. Its wording is fixed before any held-out outcome is decoded, and no sentence in it
interprets a result beyond the readings.

    uv run python scripts/bio/mouse_drive_report.py note NOTE_JSON LABEL
    uv run python scripts/bio/mouse_drive_report.py render SCORE_RECORD NOTE_JSON OUT_MD \
        [LAYOUT_JSON]

``note`` adds one snapshot to the run note: the time, the power source, every other Python
process with its state, and the repository's untracked paths (D-392 item 3). It runs once just
before the score stage and once just after. ``render`` writes the report from the score record,
the twins' record, the run note and the layout record of ``mouse_drive_layout`` (D-398 item 1),
and decodes nothing. Neither is imported by the score stage, so neither is among the files frozen
at the protocol's tag.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
TWINS = REPO / "reports" / "bio" / "mouse_drive" / "twins" / "numbers.json.gz"
TAG = "prereg-bio-mouse-drive-v2"
WIDTH = 100

#: The four two sided cells whose reading above 0 is primary, and the early cell's rival reading.
PRIMARY = (
    "map_early_both",
    "map_late_both",
    "chen_early_standard_both",
    "chen_early_reversed_both",
)
NAMES = {
    "map_early_both": "000363 early, both ALM",
    "map_early_left": "000363 early, left ALM",
    "map_early_right": "000363 early, right ALM",
    "map_late_both": "000363 late, not scored, both ALM",
    "map_late_left": "000363 late, not scored, left ALM",
    "map_late_right": "000363 late, not scored, right ALM",
    "inagaki_early_0.2": "Inagaki, unread, both ALM 0.2 mW",
    "inagaki_early_0.3": "Inagaki, unread, both ALM 0.3 mW",
    "chen_early_standard_both": "Chen, standard mapping, both ALM",
    "chen_early_standard_left": "Chen, standard mapping, left ALM",
    "chen_early_standard_right": "Chen, standard mapping, right ALM",
    "chen_early_reversed_both": "Chen, reversed mappings, both ALM",
    "chen_early_reversed_left": "Chen, reversed mappings, left ALM",
    "chen_early_reversed_right": "Chen, reversed mappings, right ALM",
}
#: The protocol's predictions table: a prediction is not blind when the paper reports the cell or
#: the other half of the same cell was read here.
BLIND = {
    "map_early_both": True,
    "map_early_left": True,
    "map_early_right": True,
    "map_late_both": False,
    "map_late_left": False,
    "map_late_right": False,
    "inagaki_early_0.2": False,
    "inagaki_early_0.3": False,
    "chen_early_standard_both": True,
    "chen_early_standard_left": False,
    "chen_early_standard_right": False,
    "chen_early_reversed_both": True,
    "chen_early_reversed_left": False,
    "chen_early_reversed_right": False,
}
DIFFERENCES = {
    "map_early_both_less_map_late_both": "000363 early less 000363 late, both ALM",
    "chen_early_standard_both_less_map_late_both": "Chen standard less 000363 late, both ALM",
    "inagaki_early_0.3_less_map_late_both": "Inagaki 0.3 mW less 000363 late, both ALM",
}
RIVALS = {
    "A only": "rival A (0.85) alone",
    "B only": "rival B (0.30) alone",
    "both": "both rivals",
    "neither": "neither rival",
    "no interval": "no interval, so neither rival",
}
#: D-397 item 3: the sham, removed before any outcome was decoded, and why.
SHAM_REMOVED = (
    "The sham was removed before any outcome was decoded (D-397 item 3). Its cells, SC043's"
    " late-light trials, held all 107 of SC043's score-half light trials that the reserve's record"
    " marks for D-259 (section 4), which no other protocol may use until D-259 is scored or"
    " withdrawn by a logged decision. Those 107 trials stay with D-259, and D-389 item 8 and D-390"
    " item 2 are superseded for this protocol."
)
#: D-397 item 4: why v1 was superseded, before any outcome was decoded.
SUPERSEDED = (
    "The protocol is frozen at the tag `prereg-bio-mouse-drive-v2` (D-397). v1, at the tag"
    " `prereg-bio-mouse-drive-v1`, was superseded before any outcome was decoded, for three"
    " reasons: Chen's raw reader decoded every trial of a session in memory and kept the declared"
    " ones, and now decodes the declared trials alone, the protocol did not quote section 3 of the"
    " reserve's record in full, and the sham cells held SC043's 107 trials marked for D-259. No"
    " other cell, prediction, interval, twin or reading changed."
)
#: D-398 item 2: Chen's processing pass of October, a prior exposure, in one line.
CH2_EXPOSURE = (
    "Chen's processing pass of October (CH2, #136) read every trial's trialTypeMat rows from each"
    " raw session file, looked up each silenced trial's outcome row in memory to take its"
    " instructed side, and wrote that side, with the outcome and the actual lick side as locked,"
    " into the processed files, writing or tallying no silenced outcome, and it does not run at"
    " score."
)
#: D-392 item 2: the two flaws in v1's frozen text, which v2 keeps, since D-397 limits v2's diff
#: to its own items.
FLAWS = (
    "The dry run's table in the protocol gives the frozen check as failing, since the tag did not"
    " exist yet, and the rehearsal's table says the same of its refusal before the tag. Both were"
    " true when those runs were made. The tag was made after them, and the frozen check of this"
    " run is given above.",
    "A blank line is missing before the protocol's paragraph on the rehearsal, so in a rendered"
    " view that paragraph joins the one on the units check.",
)
#: D-400 item 3: the duration pattern, recorded after the score as a proposal, post hoc, untested.
PROPOSAL_HEAD = (
    "Recorded under D-400 item 3, after the readings above were committed. It is a proposal, post"
    " hoc, drawn from three datasets after their numbers were seen, and no test is run on it."
)
#: What the record holds beside the proposal. Each line is a fact from a committed record.
PROPOSAL_EARLY = (
    "The 000363 early light's 0.5 s and 5.5 mW are constants that the ingest code writes for every"
    " light trial, and its start at the delay's start is a label the code sets by recording rig and"
    " protocol type. One session's spikes show the light early (D-400 item 2,"
    " `docs/bio/2026-12-12_d400_early_light_and_li_durations.md`)."
)
PROPOSAL_LI = (
    "Li's 0.76 and 0.96 differ by the number of spots a hemisphere, not by the light's length, and"
    " Li's files hold lights of 0.5 s and 0.8 s by the laser trace, none of 1.3 s (the Li 2016 data"
    " card, section 3)."
)
PROPOSAL_AUTHORS = (
    "All three papers list Li and Druckmann among their authors, and Li 2016 and the 000363 paper"
    " list Svoboda too, so the three datasets come from overlapping groups, not from three separate"
    " laboratories."
)
#: Found after D-392 and noted beside them: the text and the code differ on untracked files.
UNTRACKED_FLAW = (
    "The protocol says the stage decodes only when nothing untracked sits in the repository. The"
    " code checks for untracked files among the frozen files alone."
)


# --- the run note, D-392 item 3 ----------------------------------------------------------------


def _out(*cmd: str) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=False).stdout
    except OSError:
        return ""


def _python(cmd: str) -> bool:
    """Whether the process is a Python interpreter, not a wrapper or a helper naming Python."""
    words = cmd.split()
    return bool(words) and Path(words[0]).name.lower().startswith("python")


def _script(cmd: str) -> str | None:
    return next((Path(w).name for w in cmd.split() if w.endswith(".py")), None)


def processes(skip: set[int]) -> list[dict[str, Any]]:
    """Every Python interpreter on the machine other than the ones in skip, each named by the
    script it runs or, for a pool worker, by the script of the nearest parent that names one."""
    rows: dict[int, dict[str, Any]] = {}
    for line in _out("ps", "-axo", "pid=,ppid=,stat=,pcpu=,command=").splitlines():
        parts = line.split(None, 4)
        if len(parts) == 5:
            rows[int(parts[0])] = {"parent": int(parts[1]), "stat": parts[2],
                                   "cpu": float(parts[3]), "cmd": parts[4]}  # fmt: skip

    def named(pid: int, depth: int = 0) -> str | None:
        r = rows.get(pid)
        if r is None or depth > 10:
            return None
        return (_script(r["cmd"]) if _python(r["cmd"]) else None) or named(r["parent"], depth + 1)

    out = []
    for pid, r in sorted(rows.items()):
        if pid in skip or not _python(r["cmd"]):
            continue
        stat = r["stat"]
        state = "stopped" if "T" in stat else "running" if "R" in stat else "sleeping"
        out.append({"pid": pid, "parent": r["parent"], "state": state, "cpu": r["cpu"],
                    "what": named(pid) or "an unnamed Python process"})  # fmt: skip
    return out


def power() -> str:
    line = _out("pmset", "-g", "batt").splitlines()
    return line[0].split("'")[1] if line and "'" in line[0] else "unknown"


def untracked() -> list[str]:
    out = _out("git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=normal")
    return [line[3:] for line in out.splitlines() if line.startswith("?? ")]


def note(path: Path, label: str) -> dict[str, Any]:
    """Adds one snapshot to the run note at path and returns it."""
    snap = {
        "label": label,
        "time": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "power": power(),
        "others": processes({os.getpid(), os.getppid()}),
        "untracked": untracked(),
    }
    notes = json.loads(path.read_text()) if path.exists() else []
    notes.append(snap)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(notes, indent=1) + "\n", encoding="utf-8")
    return snap


# --- the report, D-392 item 4 -------------------------------------------------------------------


def load(path: Path) -> Any:
    raw = path.read_bytes()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return json.loads(raw)


def num(x: Any, places: int = 3) -> str:
    return "none" if x is None else f"{x:.{places}f}"


def span(iv: Any) -> str:
    return "none" if not iv else f"{num(iv[0])} to {num(iv[1])}"


def para(*sentences: str) -> str:
    return textwrap.fill(" ".join(sentences), WIDTH, break_on_hyphens=False)


def at_least_one(false_alarms: list[float]) -> float:
    """The chance that at least one of independent readings is a false hit."""
    return 1.0 - math.prod(1.0 - p for p in false_alarms)


def false_alarms(twins: dict[str, Any]) -> dict[str, list[float]]:
    """Each primary cell's false alarm in its twins at a planted 0: with no spread from its arm,
    and at both spreads from the power table."""
    table = twins["power_table"]
    out: dict[str, list[float]] = {"none": [], "0.168": [], "0.388": []}
    for cell in PRIMARY:
        arm = next(a for a in twins["arms"]
                   if a["cell"] == cell and a["planted"] == 0 and a["between"] == 0)  # fmt: skip
        out["none"].append(arm["over_mice_t"]["above_zero"])
        out["0.168"].append(table[cell]["weighted"]["false_alarm"])
        out["0.388"].append(table[cell]["unweighted"]["false_alarm"])
    return out


def powered(name: str, r: dict[str, Any]) -> str:
    if r.get("powered") is None:
        return "no number to power"
    return "powered" if r["powered"] else "not powered"


def covered(r: dict[str, Any]) -> str:
    preds = r.get("predictions") or {}
    if not preds:
        return "no number"
    return ", ".join(f"{k} {'covered' if v else 'not covered'}" for k, v in preds.items())


def snapshot_line(s: dict[str, Any]) -> str:
    others = s.get("others") or []
    if not others:
        return (
            f"{s['label'].capitalize()}, at {s['time']}, on {s['power']}: no other Python process."
        )
    groups: dict[str, dict[str, int]] = {}
    for p in others:
        g = groups.setdefault(p["what"], {})
        g[p["state"]] = g.get(p["state"], 0) + 1
    parts = [
        f"{what}, {sum(g.values())} processes ("
        + ", ".join(f"{n} {state}" for state, n in sorted(g.items()))
        + ")"
        for what, g in sorted(groups.items())
    ]
    return (
        f"{s['label'].capitalize()}, at {s['time']}, on {s['power']}, other Python processes: "
        + ", ".join(parts)
        + "."
    )


def item(i: int, text: str) -> str:
    return textwrap.fill(f"{i}. {text}", WIDTH, subsequent_indent="   ", break_on_hyphens=False)


def _head(rec: dict[str, Any], notes: list[dict[str, Any]]) -> list[str]:
    lines = [
        "# The drive test on held-out trials, scored",
        "",
        para(
            "Written for Aarushi under D-392 item 4, to be read without the repository. It sets"
            " out the readings of the registered drive test of `prereg/bio_mouse_drive.md`,"
            f" tagged `{TAG}`, as the score stage computed them. No sentence here interprets a"
            " result beyond those readings, apart from the last section, a proposal recorded post"
            " hoc under D-400 item 3. Every number comes from the score record,"
            " `reports/bio/mouse_drive/score_stage/score.json.gz`, or from the twins' record"
            " where it says so."
        ),
        "",
        "## When it ran, and what else was running (D-392 item 3)",
        "",
    ]
    if notes:
        lines += [
            para(
                f"The score stage ran between {notes[0]['time']} and {notes[-1]['time']}, taking"
                f" {num(rec.get('seconds'), 1)} s inside the stage."
            ),
            "",
        ]
        for s in notes:
            lines += [para(snapshot_line(s)), ""]
    else:
        lines += ["No run note was kept.", ""]
    ch = rec.get("checks", {})
    matched = ch.get("map_sessions_matching_bookkeeping", [None, None])
    tally = rec.get("tally", {})
    declared = sum(v["declared"] for v in tally.values())
    counted = sum(v["counted"] for v in tally.values())
    return [
        *lines,
        para(
            f"The frozen check: {rec.get('frozen', 'not recorded')}. The checks before decoding:"
            f" the cells match the twins' record, {ch.get('cells_match_twins')}. 000363's"
            f" sessions match the bookkeeping, {matched[0]} of {matched[1]}. Declared trials that"
            f" are not silenced, {ch.get('declared_not_silenced')}. Declared Inagaki trials that"
            f" D-131 read, {ch.get('declared_read_by_d131')}. Chen's raw files verified,"
            f" {ch.get('chen_raw_files_verified')}. Decoded: {counted:,} silenced trials of"
            f" {declared:,} declared, over {len(tally)} cells."
        ),
        "",
        "## What the readings are",
        "",
        para(
            "The drive share is the control share less the silenced share, over the control"
            " share less 0.5, each share the mean of the two instructed sides' goal-matching"
            " shares on responded trials. The registered interval is the t interval over mice. A"
            " cell's verdict (D-391 item 4): a hit when its interval lies wholly above 0, a miss"
            " when it does not and its twins powered the cell at the spread of 0.388 between"
            " mice, and a miss that is not informative when they did not. A cell is full removal"
            " or a lower bound by the strength of removal, blind when its prediction was written"
            " with no part of its outcome reported in the paper or read here, and powered when"
            " its twins passed at 0.388."
        ),
        "",
    ]


def _primary(rd: dict[str, Any]) -> list[str]:
    cells = rd["cells"]
    lines = ["## The primary readings (D-392 item 4a)", ""]
    for i, name in enumerate(PRIMARY, 1):
        r = cells.get(name)
        text = (
            f"{NAMES[name]}: not in the record."
            if r is None
            else f"{NAMES[name]}: drive share {num(r['drive'])}, t interval over mice"
            f" {span(r['over_mice_t'])}, {r['verdict']}."
        )
        lines.append(item(i, text))
    chances = rd.get("rival_chances", {}).get("unweighted", {})
    kind = "a registered reading" if rd.get("rivals_registered") else "a described reading"
    rivals = rd.get("rivals", "no interval")
    lines.append(
        item(
            len(PRIMARY) + 1,
            f"{NAMES['map_early_both']}, the rivals: the interval covers"
            f" {RIVALS.get(rivals, rivals)}, {kind}, its chances at 0.388"
            f" {num(chances.get('A'))} under rival A and {num(chances.get('B'))} under rival B.",
        )
    )
    below = [NAMES.get(n, n) for n, r in cells.items() if r.get("below_zero")]
    flagged = ", ".join(below) + "." if below else "none."
    return [*lines, "", para("Flagged apart, an interval wholly below 0: " + flagged), ""]


def _cells(rd: dict[str, Any]) -> list[str]:
    cells = rd["cells"]
    lines = [
        "## Every cell, with its labels (D-392 item 4b)",
        "",
        "| cell | label | blind | at 0.388 | sessions | mice | control share | silenced share |"
        " drive share | t interval over mice | interval over sessions | prediction |"
        " no response, control | no response, silenced | verdict |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for name, label in NAMES.items():
        r = cells.get(name)
        if r is None:
            continue
        nr = r.get("no_response_rate") or {}
        lines.append(
            f"| {label} | {r['reading']} | {'blind' if BLIND[name] else 'not blind'} |"
            f" {powered(name, r)} | {r['sessions']} | {r['mice']} | {num(r['control_share'])} |"
            f" {num(r['silenced_share'])} | {num(r['drive'])} | {span(r['over_mice_t'])} |"
            f" {span(r['over_sessions'])} | {covered(r)} | {num(nr.get('control'))} |"
            f" {num(nr.get('silenced'))} | {r['verdict']} |"
        )
    return [
        *lines,
        "",
        para(
            "Covering a prediction is a consistency check, not a test, and covering one that is"
            " not blind is never counted as support."
        ),
        "",
    ]


def _derived(twins: dict[str, Any]) -> list[str]:
    fa = false_alarms(twins)
    return [
        "## The chance of at least one false hit (D-392 item 4c)",
        "",
        para(
            "Derived: if all four two sided cells had a drive share of 0, the chance that at"
            f" least one reads as a hit is {num(at_least_one(fa['0.388']))} at the spread of"
            f" 0.388 between mice ({num(at_least_one(fa['0.168']))} at 0.168 and"
            f" {num(at_least_one(fa['none']))} with no spread), one less the product of one less"
            " each cell's false alarm in its 1,000 twins, taking the four cells as independent"
            " since no two of them share a mouse."
        ),
        "",
    ]


def _orderings(rd: dict[str, Any]) -> list[str]:
    lines = [
        "## The orderings, secondary readings",
        "",
        para(
            "Each one sided cell against its two sided cell on the paired interval. A violation"
            " is the interval of the two sided less the one sided lying wholly below 0."
        ),
        "",
        "| ordering | difference | t interval | mice | violation |",
        "|---|---|---|---|---|",
    ]
    for key, o in sorted(rd.get("orderings", {}).items()):
        full, part = key.split(" less ")
        lines.append(
            f"| {NAMES.get(full, full)} less {NAMES.get(part, part)} | {num(o.get('point'))} |"
            f" {span(o.get('interval_t'))} | {o.get('mice')} |"
            f" {'yes' if o.get('violation') else 'no'} |"
        )
    return [*lines, ""]


def _described() -> list[str]:
    return ["## Described lines (D-392 item 4d)", "", para(SHAM_REMOVED), ""]


def layout_line(layout: dict[str, Any] | None) -> str:
    """D-398 item 1: how trialTypeMat is stored in the Chen files the stage decoded."""
    if not layout:
        return "How trialTypeMat is stored in Chen's raw files was not recorded."
    s = layout["summary"]
    kinds = ", ".join(f"{k} in {v}" for k, v in sorted(s["layout"].items()))
    text = (
        f"How trialTypeMat is stored, read from the layout metadata of the {s['sessions']} Chen"
        f" sessions the stage decoded (D-398 item 1): {kinds}."
    )
    if s.get("trials_per_chunk"):
        lo, hi = s["trials_per_chunk"]
        comp = ", ".join(
            f"{'none' if k == 'None' else k} in {v}" for k, v in sorted(s["compression"].items())
        )
        text += (
            f" A chunk holds {lo} to {hi} trials, in {s['chunk_holds_every_trial']} sessions every"
            f" trial of the session, and the compression is {comp}."
        )
    return text + (
        " In each layout the library may read raw bytes beside the declared columns into its own"
        " buffer, and none of them is decoded (D-397, D-398 item 1)."
    )


def _exposure(layout: dict[str, Any] | None) -> list[str]:
    return [
        "## Exposure (D-398)",
        "",
        para(
            "The exposure before this stage is set out in the protocol's section on what was read"
            " and in its quote of section 3 of the reserve's record."
        ),
        "",
        item(1, CH2_EXPOSURE),
        item(2, layout_line(layout)),
        "",
    ]


def _units(rec: dict[str, Any]) -> list[str]:
    lines = [
        "The units check, from open control outcomes, the control share with its t interval over"
        " sessions:",
        "",
        "| group | 40 units or more: sessions, mice | control share | fewer than 40: sessions,"
        " mice | control share | 40 or more less fewer |",
        "|---|---|---|---|---|---|",
    ]
    for group, g in rec.get("units_check", {}).items():
        a, b, d = g["40 units or more"], g["fewer than 40"], g["40 or more less fewer"]
        diff = "none" if d is None else f"{num(d['point'])} ({span(d['interval_t'])})"
        lines.append(
            f"| {group} | {a['sessions']}, {a.get('mice', 0)} | {num(a['share'])}"
            f" ({span(a.get('interval_t'))}) | {b['sessions']}, {b.get('mice', 0)} |"
            f" {num(b['share'])} ({span(b.get('interval_t'))}) | {diff} |"
        )
    f40 = rec.get("described_40_units")
    if not f40:
        return [*lines, "", f"{NAMES['map_late_both']} has no 40-unit session in the record.", ""]
    return [
        *lines,
        "",
        para(
            f"{NAMES['map_late_both']}, on its 40-unit sessions alone, described with no pass or"
            f" fail: {f40['sessions']} sessions of {f40['mice']} mice, control share"
            f" {num(f40['control_share'])}, silenced share {num(f40['silenced_share'])}, drive"
            f" share {num(f40['drive'])}, t interval over mice {span(f40.get('over_mice_t'))},"
            f" interval over sessions {span(f40.get('over_sessions'))}."
        ),
        "",
    ]


def _differences(rd: dict[str, Any]) -> list[str]:
    lines = [
        "## The differences, reported and not registered (D-392 item 4e)",
        "",
        "| difference | point | t interval | twins at 0.388 | standing |",
        "|---|---|---|---|---|",
    ]
    for key, label in DIFFERENCES.items():
        d = rd.get("differences", {}).get(key)
        if d is not None:
            p = d.get("twins_pass", {}).get("spread 0.388")
            lines.append(
                f"| {label} | {num(d.get('point'))} | {span(d.get('interval_t'))} |"
                f" {'pass' if p else 'fail'} | reported, not registered |"
            )
    return [*lines, ""]


def _frozen(notes: list[dict[str, Any]]) -> list[str]:
    loose = notes[0].get("untracked", []) if notes else []
    third = UNTRACKED_FLAW + (
        " At this run the repository's untracked paths were " + ", ".join(loose) + "."
        if loose
        else " At this run nothing untracked sat in the repository."
    )
    return [
        "## The frozen text (D-392 item 2)",
        "",
        para(SUPERSEDED),
        "",
        para(
            "Two flaws in v1's frozen text are noted here, as D-392 item 2 rules, and a third found"
            " after it beside them. v2 keeps all three, since D-397 limits its diff from v1 to its"
            " own items."
        ),
        "",
        *(item(i, flaw) for i, flaw in enumerate((*FLAWS, third), 1)),
    ]


def _proposal(rd: dict[str, Any]) -> list[str]:
    """D-400 item 3: the duration pattern in the report's own readings, post hoc, with no test."""
    cells = rd["cells"]

    def d(name: str) -> str:
        return num(cells[name]["drive"]) if name in cells else "not in the record"

    pattern = (
        "The proposal: the drive share grows with the length of the light from the delay's start."
        f" 0.5 s of light reads near 0, {NAMES['map_early_both']} at {d('map_early_both')}. 0.8 s"
        f" reads near 0.5, Chen's both ALM cells at {d('chen_early_standard_both')} under the"
        f" standard mapping and {d('chen_early_reversed_both')} under the reversed ones. Li 2016's"
        " 0.8 to 1.3 s reads 0.76 to 0.96 by its published numbers on Chen's control (the"
        " protocol's section on the strength of removal)."
    )
    beside = (
        PROPOSAL_EARLY,
        f"The 000363 late light also lasts 0.5 s and reads {d('map_late_both')}, so the pattern is"
        " for light from the delay's start alone.",
        "Inagaki's light from the delay's start, 0.6 s with a 0.4 s ramp at 0.2 and 0.3 mW a spot,"
        f" a partial removal by the authors' description, reads {d('inagaki_early_0.2')} and"
        f" {d('inagaki_early_0.3')}, and is left out of the pattern.",
        PROPOSAL_LI,
        PROPOSAL_AUTHORS,
    )
    return [
        "",
        "## A proposal, post hoc (D-400 item 3)",
        "",
        para(PROPOSAL_HEAD),
        "",
        para(pattern),
        "",
        para("What the record holds beside it, each from a committed record:"),
        "",
        *(item(i, text) for i, text in enumerate(beside, 1)),
    ]


def render(
    rec: dict[str, Any],
    twins: dict[str, Any],
    notes: list[dict[str, Any]],
    layout: dict[str, Any] | None = None,
) -> str:
    rd = rec["readings"]
    parts = [
        _head(rec, notes),
        _primary(rd),
        _cells(rd),
        _derived(twins),
        _orderings(rd),
        _described(),
        _units(rec),
        _differences(rd),
        _exposure(layout),
        _frozen(notes),
        _proposal(rd),
    ]
    return "\n".join(line for part in parts for line in part) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "note":
        print(json.dumps(note(Path(argv[1]), argv[2]), indent=1))
        return 0
    if len(argv) in (4, 5) and argv[0] == "render":
        rec = load(Path(argv[1]))
        notes_path = Path(argv[2])
        notes = load(notes_path) if notes_path.exists() else []
        layout = load(Path(argv[4])) if len(argv) == 5 else None
        Path(argv[3]).write_text(render(rec, load(TWINS), notes, layout), encoding="utf-8")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
