"""Build the progress page, reports/progress/index.html, from files in the repository.

The page is one HTML file. Plotly comes from a CDN and everything else is inline. It is
built in two stages, because CI holds no processed data.

--refresh-recordings reads data/processed/ and writes reports/progress/recordings.json:
binned summaries only, the same kind of numbers the data cards report.
--project chooses where the phases come from. "auto", the default, asks GitHub for the
board, milestones and issue states, writes them to reports/progress/project.json, and uses
that committed snapshot when GitHub cannot be reached. "api" fails instead, and "snapshot"
does not ask. CI uses "snapshot" because a workflow token cannot read a user's project.
The page is built from those two JSON files, the charter, the registry, the prereg shell,
the trap ledger, the decision log and the status notes. It stops with an error naming the
file when a source is missing, instead of filling a gap.

The build is deterministic, so the page is committed only when an input changes. The two
JSON files keep only what the page shows and are rewritten, with a new date, only when
that content changes. The page carries no build time and is not rewritten when the new
build is identical to the file on disk.

    uv run python scripts/bio/build_progress_page.py --refresh-recordings --only DATASET [...]
    uv run python scripts/bio/build_progress_page.py --project snapshot
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named_datasets as nd

from intention.bio.data import chen2021, inagaki2019, li2016
from intention.bio.data.format import read_session
from intention.bio.reports.datacard import group_of, spanning

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "progress"
RECORDINGS = OUT / "recordings.json"
PROJECT = OUT / "project.json"
PLOTLY = "https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.35.2/plotly.min.js"
RASTER_BIN_S = 0.01  # display only: raster spikes are stored as 10 ms bins
PCA_BIN_S = 0.1  # display only
PCA_WINDOW_S = (-2.0, 1.0)  # display only, from the go cue
RASTER_TRIALS = 8  # trials kept per session for the raster picker
PCA_TRIALS_PER_SIDE = 25
QUESTION_WORDS = 80


class SourceError(SystemExit):
    """A source the page needs is missing or malformed. The build stops."""

    def __init__(self, message: str) -> None:
        super().__init__(f"progress page: {message}")


def need(path: Path) -> str:
    if not path.is_file():
        raise SourceError(f"{path.relative_to(ROOT)} is missing")
    return path.read_text(encoding="utf-8")


# --- stage 1: recordings ---------------------------------------------------------------------


#: Each dataset's loader module and the folder its session files sit in, under its raw folder.
DATASETS = {
    "chen2021": (chen2021, ""),
    "inagaki2019": (inagaki2019, "SiliconProbeData"),
    "li2016": (li2016, "crcns/alm-3/data"),
}
#: Datasets summarised by counts and the sessions table only, with no raster or PCA view: Chen,
#: whose 135 sessions would take the page past its size limit (#136).
COUNTS_ONLY = {"chen2021"}
#: The registry source each dataset's processed sessions come from, when not its main entry.
PROCESSED_FROM = {"li2016": "CRCNS alm-3"}


def _timed(t: Any) -> Any:
    """Perturbed trials whose whole silencing window is known: inferred by a rule or derived
    from a laser trace. A trace that stops before light off gives an onset only (T-L26)."""
    return t["perturbed"] & (
        np.isfinite(t["perturbation_ramp_s_inferred"])
        | np.isfinite(t["perturbation_ramp_s_derived"])
    )


def _pick_raster_trials(session: Any) -> list[int]:
    """Up to RASTER_TRIALS rows: two correct undisturbed trials per side, two perturbed trials
    with a known window, then two other perturbed trials, filled from the start."""
    t = session.trials
    regular = ~t["perturbed"] & (t["outcome"] == "correct") & np.isfinite(t["t_go"])
    groups = [
        np.flatnonzero(regular & (t["lick_side_instructed"] == "left")),
        np.flatnonzero(regular & (t["lick_side_instructed"] == "right")),
        np.flatnonzero(_timed(t)),
        np.flatnonzero(t["perturbed"] & ~_timed(t)),
    ]
    rows: list[int] = []
    for g in groups:
        rows += [int(r) for r in g[:2]]
    for r in np.flatnonzero(regular):
        if len(rows) >= RASTER_TRIALS:
            break
        if int(r) not in rows:
            rows.append(int(r))
    return sorted(rows[:RASTER_TRIALS])


def _num(v: Any) -> float | None:
    return None if not np.isfinite(v) else round(float(v), 4)


def _raster(session: Any) -> dict[str, Any]:
    t = session.trials
    out = []
    for row in _pick_raster_trials(session):
        trial = int(t["trial_id"][row])
        sel = session.spike_trial_id == trial
        units = session.spike_unit_index[sel]
        bins = np.floor(session.spike_time_s[sel] / RASTER_BIN_S).astype(np.int64)
        # Plain lists of bin numbers, one per unit. Base64 would be shorter per number but
        # trips the secret scanner, and a bin with several spikes draws as one tick anyway.
        spikes = [np.unique(bins[units == u]).tolist() for u in range(len(session.units))]
        out.append(
            {
                "id": trial,
                "outcome": str(t["outcome"][row]),
                "side": str(t["lick_side_instructed"][row]),
                "perturbed": bool(t["perturbed"][row]),
                "label": str(t["perturbation_label_raw"][row]),
                "sample": _num(t["t_sample_start"][row]),
                "delay": _num(t["t_delay_start"][row]),
                "go": _num(t["t_go"][row]),
                "stored": None
                if not np.isfinite(t["perturbation_onset_s"][row])
                else [_num(t["perturbation_onset_s"][row]), _num(t["perturbation_offset_s"][row])],
                "inferred": None
                if not np.isfinite(t["perturbation_onset_s_inferred"][row])
                else [
                    _num(t["perturbation_onset_s_inferred"][row]),
                    _num(t["perturbation_full_power_s_inferred"][row]),
                    _num(t["perturbation_ramp_s_inferred"][row]),
                ],
                "derived": None
                if not np.isfinite(t["perturbation_ramp_s_derived"][row])
                else [
                    _num(t["perturbation_onset_s_derived"][row]),
                    _num(t["perturbation_full_power_s_derived"][row]),
                    _num(t["perturbation_ramp_s_derived"][row]),
                ],
                "spikes": spikes,
            }
        )
    return {"units": len(session.units), "trials": out}


def _pca(session: Any, spanning: np.ndarray) -> dict[str, Any] | None:
    """Display only. PCA of binned rates on undisturbed correct trials during which every
    unit was recording. No choice direction is computed."""
    t = session.trials
    n_units = len(session.units)
    keep = (
        ~t["perturbed"]
        & (t["outcome"] == "correct")
        & np.isfinite(t["t_go"])
        & (spanning == n_units)
    )
    edges = np.arange(PCA_WINDOW_S[0], PCA_WINDOW_S[1] + PCA_BIN_S / 2, PCA_BIN_S)
    rows = np.flatnonzero(keep)
    if rows.size < 4 or n_units < 3:
        return None
    rates = np.zeros((rows.size, edges.size - 1, n_units))
    for k, row in enumerate(rows):
        sel = session.spike_trial_id == t["trial_id"][row]
        rel = session.spike_time_s[sel] - t["t_go"][row]
        for u in range(n_units):
            rates[k, :, u] = np.histogram(rel[session.spike_unit_index[sel] == u], bins=edges)[0]
    rates /= PCA_BIN_S
    flat = rates.reshape(-1, n_units)
    centred = flat - flat.mean(axis=0)
    _, s, vt = np.linalg.svd(centred, full_matrices=False)
    explained = (s**2 / np.sum(s**2))[:2]
    proj = (centred @ vt[:2].T).reshape(rows.size, edges.size - 1, 2)
    sides = t["lick_side_instructed"][rows]
    out = []
    for side in ("left", "right"):
        for k in np.flatnonzero(sides == side)[:PCA_TRIALS_PER_SIDE]:
            out.append(
                {
                    "side": side,
                    "pc1": [round(float(x), 2) for x in proj[k, :, 0]],
                    "pc2": [round(float(x), 2) for x in proj[k, :, 1]],
                }
            )
    centres = (edges[:-1] + edges[1:]) / 2
    return {
        "t": [round(float(x), 3) for x in centres],
        "explained": [round(float(x), 3) for x in explained],
        "trials_used": int(rows.size),
        "trials": out,
    }


CARDS = ROOT / "reports" / "data_cards"
#: Every count the page shows comes from a data card's committed sessions table, and the page
#: recomputes nothing that needs an outcome, since the held-out lock hides silenced trials'
#: outcomes from the processed files' readers (D-138).
COUNT_NOTE = (
    "Counts come from the data card's committed sessions table. The page cannot recompute a "
    "rule that reads an outcome, such as E1, under the held-out lock (D-138)."
)


def card_sessions(name: str) -> dict[str, dict[str, str]]:
    """The first table of section 3 of a committed data card, the sessions table, its rows
    keyed by session and their cells by the header's names."""
    text = need(CARDS / f"{name}.md")
    section = text.split("## 3. The sessions table", 1)[1].split("\n## ", 1)[0]
    lines = section.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| session |"))
    header = [c.strip() for c in lines[start].strip().strip("|").split(" | ")]
    out = {}
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        out[cells[0]] = dict(zip(header, cells, strict=True))
    return out


def _card_counts(row: dict[str, str], rules: list[str], session_rules: list[str]) -> dict[str, Any]:
    """One session's counts from its card row: units, trials, silenced, the fewest units on a
    trial, each rule's excluded trials and each session rule."""
    column = next(k for k in row if k.startswith("excluded ")) if rules else ""
    values = row[column].split(",")[0].split(" / ") if rules else []
    recording = next(k for k in row if k.startswith("units recording"))
    named = row.get("session rule", "none")
    return {
        "units": int(row["units"].replace(",", "")),
        "units_min": int(float(row[recording].split(" / ")[0])),
        "trials": int(row["trials"].replace(",", "")),
        "perturbed": int(row["perturbed"].replace(",", "")),
        "opsin": row["opsin status"],
        **{rule: int(v) for rule, v in zip(rules, values, strict=True)},
        **{rule: rule in named for rule in session_rules},
    }


def _summarise(name: str) -> dict[str, Any] | None:
    """The card counts, sessions table, raster trials and PCA views of one dataset, or None
    when it has no processed sessions."""
    module, source_dir = DATASETS[name]
    files = sorted((ROOT / "data" / "processed" / name).glob("*.npz"))
    if not files:
        return None
    rows, raster, pca = [], {}, {}
    totals: Counter[str] = Counter()
    session_totals: Counter[str] = Counter()
    card = card_sessions(name)
    rules, session_rules = list(module.ANALYSIS_EXCLUSIONS), list(module.SESSION_EXCLUSIONS)
    for path in files:
        s = read_session(path)
        sid = s.sidecar.session_id
        span = spanning(s)
        counts = _card_counts(card[sid], rules, session_rules)
        rows.append(
            {
                "session": sid,
                "folder": group_of(s, name, source_dir),
                "mouse": s.sidecar.subject_id,
                "date": s.sidecar.session_date,
                **counts,
            }
        )
        totals.update({k: counts[k] for k in rules})
        session_totals.update({k: int(counts[k]) for k in session_rules})
        if name in COUNTS_ONLY:
            continue
        raster[sid] = _raster(s)
        view = _pca(s, span)
        if view is not None:
            pca[sid] = view
    return {
        "sessions": len(rows),
        "units": sum(r["units"] for r in rows),
        "trials": sum(r["trials"] for r in rows),
        "perturbed": sum(r["perturbed"] for r in rows),
        "exclusions": dict(totals),
        "exclusion_rules": {k: v[1] for k, v in module.ANALYSIS_EXCLUSIONS.items()},
        "count_note": COUNT_NOTE,
        "session_exclusions": {k: session_totals[k] for k in module.SESSION_EXCLUSIONS},
        "session_exclusion_rules": {k: v[1] for k, v in module.SESSION_EXCLUSIONS.items()},
        "sessions_table": rows,
        "raster": raster,
        "pca": pca,
    }


def refresh_recordings(only: list[str]) -> None:
    """Summarise the datasets named, keeping the others' summaries from the file on disk. A
    refresh names its datasets and fails on any outside the page's table (D-389 item 1)."""
    only = list(nd.check(only, DATASETS, "the page's dataset table"))
    datasets = {name: _summarise(name) for name in only}
    if RECORDINGS.is_file():
        old = json.loads(need(RECORDINGS))["datasets"]
        datasets = {
            name: datasets[name] if name in datasets else old.get(name) for name in DATASETS
        }
    if not any(datasets.values()):
        raise SourceError("data/processed holds no processed sessions")
    meta = {
        "raster_bin_s": RASTER_BIN_S,
        "raster_trials_per_session": RASTER_TRIALS,
        "pca_bin_s": PCA_BIN_S,
        "pca_trials_per_side": PCA_TRIALS_PER_SIDE,
        "pca_window_s": list(PCA_WINDOW_S),
    }
    write_snapshot(RECORDINGS, {"meta": meta, "datasets": datasets}, "summarised_at", indent=None)


def write_snapshot(path: Path, data: dict[str, Any], stamp_key: str, indent: int | None) -> bool:
    """Write ``data`` to ``path`` with today's time under ``stamp_key``, unless the file
    already holds the same data. Returns whether it wrote. Keeping the old file keeps its
    date, so the date says when the content last changed."""
    if path.is_file():
        old = json.loads(path.read_text(encoding="utf-8"))
        old.pop(stamp_key, None)
        if old == json.loads(json.dumps(data)):
            print(f"{path.relative_to(ROOT)} unchanged")
            return False
    stamped = {stamp_key: datetime.now(tz=UTC).isoformat(timespec="seconds"), **data}
    separators = (",", ":") if indent is None else None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stamped, indent=indent, separators=separators) + "\n")
    print(f"wrote {path.relative_to(ROOT)}, {path.stat().st_size:,} B")
    return True


# --- stage 1: project ------------------------------------------------------------------------


def _gh(*args: str) -> Any:
    out = subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def refresh_project(repo: str, owner: str, number: str) -> None:
    """Write the fields of the board, milestones and issues that the page shows to PROJECT.
    Board status and issue counts are left out, so moving a card does not change the file.
    Raises if gh fails."""
    milestones = _gh("api", f"repos/{repo}/milestones?state=all&per_page=100")
    items = _gh(
        "project", "item-list", number, "--owner", owner, "--format", "json", "--limit", "1000"
    )["items"]
    issues = _gh(
        "issue",
        "list",
        "--repo",
        repo,
        "--state",
        "all",
        "--limit",
        "1000",
        "--json",
        "number,state",
    )
    snapshot = {
        "milestones": sorted(
            ({"title": m["title"], "state": m["state"]} for m in milestones),
            key=lambda m: m["title"],
        ),
        "items": sorted(
            (
                {
                    "number": i["content"]["number"],
                    "title": i["content"].get("title"),
                    "phase": i.get("phase"),
                }
                for i in items
                if i.get("content", {}).get("type") == "Issue"
            ),
            key=lambda i: i["number"],
        ),
        "issues": {str(i["number"]): {"state": i["state"]} for i in issues},
    }
    write_snapshot(PROJECT, snapshot, "fetched_at", indent=1)


# --- stage 2: parsing the sources ------------------------------------------------------------


def sections(markdown: str) -> dict[str, str]:
    """Level-two headings -> their text. "## 1. Question and law" is keyed "1"."""
    out: dict[str, str] = {}
    for block in re.split(r"^## ", markdown, flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        key = title.split(".")[0].strip()
        out[key] = body.strip()
    return out


def table_rows(markdown: str) -> list[list[str]]:
    """Every body row of every Markdown table, as stripped cells. A pipe escaped inside a
    cell, as in an absolute value, comes back unescaped."""
    rows = []
    for line in markdown.splitlines():
        if line.startswith("|") and not re.match(r"^\|[-| :]+\|$", line):
            cells = line.strip().strip("|").split(" | ")
            rows.append([c.strip().replace("\\|", "|") for c in cells])
    return rows


def charter() -> dict[str, Any]:
    text = need(ROOT / "docs" / "charter.md")
    parts = sections(text)
    for key in ("1", "4", "5", "6"):
        if key not in parts:
            raise SourceError(f"docs/charter.md has no section {key}")
    question = " ".join(parts["1"].split())
    if len(question.split()) > QUESTION_WORDS:
        raise SourceError(f"charter section 1 has {len(question.split())} words, over 80")
    model_rows = table_rows(parts["4"])
    model = [r for r in model_rows if len(r) == 5 and r[0] != "Part"]
    inputs = [r for r in model_rows if len(r) == 2 and r[0] != "Input"]
    if not model:
        raise SourceError("charter section 4 has no table of model parts")
    return {"question": question, "model": model, "inputs": inputs, "sections": parts}


def traps() -> list[dict[str, str]]:
    keys = ["id", "dataset", "field", "expected", "found", "resolution", "date"]
    out = []
    for row in table_rows(need(ROOT / "docs" / "bio" / "traps.md")):
        if row and re.match(r"^T-[ILCTF]\d+$", row[0]) and len(row) == len(keys):
            out.append(dict(zip(keys, row, strict=True)))
    if not out:
        raise SourceError("docs/bio/traps.md has no trap rows")
    return out


def prereg_decisions() -> list[dict[str, str]]:
    rows = table_rows(need(ROOT / "prereg" / "bio_phase1.md"))
    out = [
        {"n": r[0], "decision": r[1], "status": r[2], "issue": r[3]}
        for r in rows
        if len(r) == 4 and r[0].isdigit()
    ]
    if len(out) < 8:
        raise SourceError("prereg/bio_phase1.md lists fewer than 8 decisions")
    return out


def decision_log(last: int = 10) -> list[dict[str, str]]:
    rows = [
        r for r in table_rows(need(ROOT / "docs" / "decisions.md")) if r and r[0].startswith("D-")
    ]
    out = []
    for r in rows[-last:][::-1]:
        text = r[2].replace("**", "")
        title = re.split(r"(?<=\.)\s", text, maxsplit=1)[0].rstrip(".").replace("`", "")
        out.append({"id": r[0], "date": r[1], "title": title, "text": text})
    return out


def status_notes(last: int = 5) -> list[dict[str, str]]:
    notes = sorted((ROOT / "docs" / "status").glob("*.md"))
    if not notes:
        raise SourceError("docs/status holds no status notes")
    out = []
    for path in notes[-last:][::-1]:
        text = path.read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip() if text else path.stem
        out.append(
            {"title": title, "html": md_to_html(text.split("\n", 1)[1] if "\n" in text else "")}
        )
    return out


# --- stage 2: rendering ----------------------------------------------------------------------

GLOSS = {
    "ALM": "Anterior lateral motor cortex, an area of the mouse frontal cortex.",
    "silencing": "Switching a brain area off for a moment with light.",
    "silenced": "Switched off for a moment with light.",
    "unit": "The spikes assigned to one putative neuron.",
    "units": "Spikes grouped into putative neurons.",
    "opsin": "A light-sensitive protein that lets light drive or silence neurons.",
    "trap": "An entry in docs/bio/traps.md: an expectation about the data, and what we found.",
    "gate": "The checklist a phase must pass before the next one starts.",
    "store": "The part of the bio model that holds a plan.",
    "PCA": "Principal component analysis: the directions along which activity varies most.",
    "raster": "A plot with one row per unit and one tick per spike.",
    "prereg": "The preregistration: the analysis plan, fixed before any fitting.",
    "NWB": "Neurodata Without Borders, a standard file format for neurophysiology.",
    "PoC A": "A one-day proof of concept of the language-model pilot.",
}


def gloss(text: str) -> str:
    """Escape ``text`` and wrap the first use of each glossary term in a hover note."""
    out = html.escape(text)
    for term, note in GLOSS.items():
        pattern = re.compile(rf"(?<![\w-]){re.escape(html.escape(term))}(?![\w-])")
        out = pattern.sub(
            f'<abbr title="{html.escape(note)}">{html.escape(term)}</abbr>', out, count=1
        )
    return out


def _inline(text: str) -> str:
    out = html.escape(text)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', out)


def md_to_html(text: str) -> str:
    """A small Markdown subset: headings, bullet and numbered lists, tables, paragraphs."""
    out: list[str] = []
    para: list[str] = []

    def flush() -> None:
        if para:
            out.append(f"<p>{_inline(' '.join(para))}</p>")
            para.clear()

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            flush()
        elif stripped.startswith("#"):
            flush()
            level = min(6, len(stripped) - len(stripped.lstrip("#")) + 2)
            out.append(f"<h{level}>{_inline(stripped.lstrip('# '))}</h{level}>")
        elif re.match(r"^(- |\d+\. )", stripped):
            flush()
            depth = (len(line) - len(line.lstrip())) // 2
            item = re.sub(r"^(- |\d+\. )", "", stripped)
            out.append(
                f'<div class="li" style="margin-left:{depth * 1.2 + 0.4}em">{_inline(item)}</div>'
            )
        elif stripped.startswith("|"):
            flush()
            if not re.match(r"^\|[-| :]+\|$", stripped):
                cells = "".join(
                    f"<td>{_inline(c.strip())}</td>" for c in stripped.strip("|").split(" | ")
                )
                out.append(f"<table class='mini'><tr>{cells}</tr></table>")
        elif line.startswith("  ") and out and out[-1].startswith('<div class="li"'):
            out[-1] = out[-1].replace("</div>", f" {_inline(stripped)}</div>")
        else:
            para.append(stripped)
    flush()
    return "\n".join(out)


def registry_cards(recordings: dict[str, Any]) -> list[dict[str, Any]]:
    entries = yaml.safe_load(need(ROOT / "data" / "registry.yaml"))["datasets"]
    cards = []
    for key, entry in entries.items():
        if key not in recordings["datasets"]:
            raise SourceError(f"recordings.json has no entry for dataset {key}")
        summary = recordings["datasets"][key]
        if isinstance(summary, dict):  # the views below carry raster and PCA themselves
            summary = {k: v for k, v in summary.items() if k not in ("raster", "pca")}
        source = entry
        if key in PROCESSED_FROM:
            named = [
                x for x in entry.get("additional_sources") or [] if x["name"] == PROCESSED_FROM[key]
            ]
            if not named:
                raise SourceError(
                    f"data/registry.yaml lists no source {PROCESSED_FROM[key]!r} for {key}"
                )
            source = named[0]
        cards.append({"key": key, "entry": entry, "source": source, "summary": summary})
    return cards


def page_data() -> dict[str, Any]:
    recordings = json.loads(need(RECORDINGS))
    project = json.loads(need(PROJECT))
    trap_rows = traps()
    open_traps = [
        t for t in trap_rows if re.search(r"(^|\. )Open|still open|stays open", t["resolution"])
    ]
    authors = [
        t for t in trap_rows if re.search(r"authors' reply|until the authors", t["resolution"])
    ]
    decisions = prereg_decisions()
    for d in decisions:
        num = d["issue"].lstrip("#")
        d["state"] = project["issues"].get(num, {}).get("state", "unknown")
    return {
        "charter": charter(),
        "project": project,
        "cards": registry_cards(recordings),
        "recordings": recordings,
        "decisions": decisions,
        "open_traps": open_traps,
        "authors": authors,
        "log": decision_log(),
        "notes": status_notes(),
    }


def render(data: dict[str, Any]) -> str:
    template = need(Path(__file__).with_name("progress_page_template.html"))
    ch = data["charter"]
    model = [
        {"part": r[0], "sentence": r[1], "dataset": r[2], "phase": r[3], "status": r[4]}
        for r in ch["model"]
    ]
    inputs = [{"input": r[0], "sentence": r[1]} for r in ch["inputs"]]
    rec = data["recordings"]
    payload = {
        "model": model,
        "inputs": inputs,
        "project": data["project"],
        "cards": data["cards"],
        "meta": rec["meta"],
        "raster": {k: v["raster"] for k, v in rec["datasets"].items() if v and isinstance(v, dict)},
        "pca": {k: v["pca"] for k, v in rec["datasets"].items() if v and isinstance(v, dict)},
        "decisions": data["decisions"],
        "open_traps": data["open_traps"],
        "authors": data["authors"],
        "log": data["log"],
        "notes": data["notes"],
        "gloss": GLOSS,
    }
    return (
        template.replace("{{PLOTLY}}", PLOTLY)
        .replace("{{QUESTION}}", gloss(ch["question"]))
        .replace(
            "{{BUILT}}",
            f"Board snapshot taken {html.escape(data['project']['fetched_at'][:10])}. "
            f"Recordings summarised {html.escape(rec['summarised_at'][:10])}.",
        )
        .replace("{{DATA}}", json.dumps(payload, separators=(",", ":")).replace("</", "<\\/"))
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--refresh-recordings", action="store_true")
    ap.add_argument("--only", nargs="+", choices=sorted(DATASETS), help="refresh these datasets")
    ap.add_argument("--project", choices=("auto", "api", "snapshot"), default="auto")
    ap.add_argument("--repo", default="aarushi-sharma22/intention-dynamics")
    ap.add_argument("--project-owner", default="aarushi-sharma22")
    ap.add_argument("--project-number", default="1")
    ap.add_argument("--out", type=Path, default=OUT / "index.html")
    args = ap.parse_args(argv)
    if args.refresh_recordings:
        refresh_recordings(args.only or [])
    if args.project != "snapshot":
        try:
            refresh_project(args.repo, args.project_owner, args.project_number)
        except (OSError, subprocess.CalledProcessError, json.JSONDecodeError, KeyError) as err:
            if args.project == "api":
                raise SourceError(f"GitHub could not be read: {err}") from err
            print(f"GitHub could not be read ({type(err).__name__}), using the snapshot")
    page = render(page_data())
    if args.out.is_file() and args.out.read_text(encoding="utf-8") == page:
        print(f"{args.out} unchanged")
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(page, encoding="utf-8")
    print(f"wrote {args.out}, {args.out.stat().st_size:,} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
