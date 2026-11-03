"""Build a data card in Markdown from processed sessions, a curated spec and the raw files.

The spec (reports/data_cards/sources/<dataset>.yaml) holds text only: field meanings and
their sources, prose with placeholders, the glossary and the list of open traps. Every
number comes from the processed sessions or the raw files, and the card names which.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

import numpy as np
import numpy.typing as npt
import yaml

from intention.bio.data.format import TRIAL_FIELDS, Session
from intention.bio.reports import figures

LATE_DELAY_S = 0.5  # figure (b) only: the display window before the go cue
BIN_S = 0.1  # figure (b) only: display bin width
REGULAR = ("correct", "incorrect")  # outcomes whose timings define the epochs shown


@dataclass
class Row:
    """One line of the sessions table."""

    session_id: str
    group: str
    subject_id: str
    session_date: str
    source: str
    n_units: int
    n_trials: int
    outcomes: Counter[tuple[str, str]]  # (outcome, instructed side) -> trials
    perturbed: int
    conditions: Counter[str]
    delays: list[float]
    hemispheres: list[str]
    #: units_recording over the session's trials: min, quartiles, median and max (D-72)
    spanning: tuple[float, float, float, float, float]
    opsin_status: str = ""
    extra: dict[str, str] = field(default_factory=dict)


#: The rows of the sizes tables: units recording at least this many. 40 is decision 5's
#: draft value (D-120).
SIZES = (5, 10, 15, 20, 40)


def group_of(session: Session, dataset: str, source_dir: str) -> str:
    source = PurePosixPath(session.sidecar.source_files[0].path)
    return str(source.parent.relative_to(f"{dataset}/{source_dir}"))


def condition(site: str, power: float) -> str:
    return f"{site}, {power:g} mW" if np.isfinite(power) else f"{site}, power unknown"


def spanning(session: Session) -> npt.NDArray[np.int64]:
    """Units recording each trial, the stored ``units_recording`` column (D-72)."""
    counts: npt.NDArray[np.int64] = session.trials["units_recording"].astype(np.int64)
    return counts


def unit_mean_rates(session: Session) -> npt.NDArray[np.float64]:
    """Each unit's mean firing rate in Hz, in unit order.

    The rate is the unit's spikes from the sample start to the go cue, divided by the
    summed length of that window, over the trials whose ids lie within the unit's first
    and last spike trial and whose sample start and go cue are both stored. A unit with no
    such trial gets NaN.
    """
    t = session.trials
    ids, start, go = t["trial_id"], t["t_sample_start"], t["t_go"]
    timed = np.isfinite(start) & np.isfinite(go)
    order = np.argsort(ids)
    pos = np.clip(np.searchsorted(ids[order], session.spike_trial_id), 0, ids.size - 1)
    row = order[pos]
    known = ids[row] == session.spike_trial_id
    time = session.spike_time_s
    inside = known & timed[row] & (time >= start[row]) & (time < go[row])
    rates = np.full(len(session.units), np.nan)
    for u in range(len(session.units)):
        mine = session.spike_unit_index == u
        if not mine.any():
            continue
        trials = session.spike_trial_id[mine]
        span = timed & (ids >= trials.min()) & (ids <= trials.max())
        length = float((go[span] - start[span]).sum())
        if length > 0:
            rates[u] = int((inside & mine & span[row]).sum()) / length
    return rates


def summarise(
    session: Session, group: str, condition_of: Callable[[Session], list[str]] | None = None
) -> Row:
    """One sessions-table row. ``condition_of`` names each perturbed trial's condition, and
    defaults to site and power."""
    trials = session.trials
    outcomes: Counter[tuple[str, str]] = Counter(
        zip(trials["outcome"].tolist(), trials["lick_side_instructed"].tolist(), strict=True)
    )
    hit = trials["perturbed"]
    if condition_of is not None:
        conditions = Counter(condition_of(session))
    else:
        conditions = Counter(
            condition(s, p)
            for s, p in zip(
                trials["perturbation_site"][hit], trials["perturbation_power"][hit], strict=True
            )
        )
    regular = np.isin(trials["outcome"], REGULAR) & np.isfinite(trials["delay_length_s"])
    span = spanning(session)
    q = np.percentile(span, [0, 25, 50, 75, 100])
    return Row(
        session_id=session.sidecar.session_id,
        group=group,
        subject_id=session.sidecar.subject_id,
        session_date=session.sidecar.session_date,
        source=session.sidecar.source_files[0].path,
        n_units=len(session.units),
        n_trials=len(trials),
        outcomes=outcomes,
        perturbed=int(hit.sum()),
        conditions=conditions,
        delays=sorted({round(float(d), 2) for d in trials["delay_length_s"][regular]}),
        hemispheres=sorted(set(session.units["hemisphere"].tolist())),
        spanning=(float(q[0]), float(q[1]), float(q[2]), float(q[3]), float(q[4])),
        opsin_status=session.sidecar.opsin_status,
    )


# --- tables ---------------------------------------------------------------------------------


def _cell(value: Any) -> str:
    if isinstance(value, float | np.floating):
        return "NaN" if np.isnan(value) else f"{value:.4f}".rstrip("0").rstrip(".")
    return str(value).replace("|", "\\|")


def markdown_table(header: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def sessions_table(rows: Sequence[Row], extra: Sequence[str] = ()) -> str:
    header = [
        "session", "folder", "mouse", "date", "units", "trials",
        "correct L", "correct R", "incorrect L", "incorrect R", "early lick", "no response",
        "unknown", "perturbed", "conditions (trials)", "delay lengths (s)",
        "units recording a trial (min / 25% / median / 75% / max)", "hemisphere",
        "opsin status", *extra,
    ]  # fmt: skip
    out = []
    for r in rows:
        o = r.outcomes
        out.append([
            r.session_id, r.group, r.subject_id, r.session_date, r.n_units, r.n_trials,
            o["correct", "left"], o["correct", "right"],
            o["incorrect", "left"], o["incorrect", "right"],
            sum(v for (k, _), v in o.items() if k == "early_lick"),
            sum(v for (k, _), v in o.items() if k == "no_response"),
            sum(v for (k, _), v in o.items() if k == "unknown"),
            r.perturbed,
            "<br>".join(f"{c} ({n})" for c, n in sorted(r.conditions.items())) or "none",
            ", ".join(f"{d:g}" for d in r.delays),
            " / ".join(f"{q:g}" for q in r.spanning),
            ", ".join(r.hemispheres), r.opsin_status,
            *[r.extra.get(k, "") for k in extra],
        ])  # fmt: skip
    return markdown_table(header, out)


def first_trials(session: Session, n: int = 20) -> str:
    trials = session.trials[:n]
    reasons: dict[int, list[str]] = {}
    for t, f, why in session.nan_reasons.tolist():
        reasons.setdefault(int(t), []).append(f"{f}: {why}")
    rows = [
        [*(row[name] for name in TRIAL_FIELDS), "<br>".join(reasons.get(int(row["trial_id"]), []))]
        for row in trials
    ]
    return markdown_table([*TRIAL_FIELDS, "NaN reasons"], rows)


# --- figure inputs --------------------------------------------------------------------------


def regular_trials(session: Session) -> npt.NDArray[np.bool_]:
    t = session.trials
    finite = np.isfinite(t["t_sample_start"]) & np.isfinite(t["t_delay_start"])
    keep: npt.NDArray[np.bool_] = np.isin(t["outcome"], REGULAR) & finite & np.isfinite(t["t_go"])
    return keep


def epochs_of(sessions: Sequence[Session]) -> tuple[list[figures.Epoch], int, str]:
    """Median epoch boundaries over the regular trials of a group of sessions."""
    sample, delay, go = [], [], []
    for s in sessions:
        keep = regular_trials(s)
        sample.append(s.trials["t_sample_start"][keep])
        delay.append(s.trials["t_delay_start"][keep])
        go.append(s.trials["t_go"][keep])
    ss, ds, gs = (np.concatenate(x) for x in (sample, delay, go))
    n = int(ss.size)
    pre, smp, dly = float(np.median(ss)), float(np.median(ds - ss)), float(np.median(gs - ds))
    lo, hi = float(np.min(gs - ds)), float(np.max(gs - ds))
    spread = f"median {dly:.3f} s"
    if hi - lo >= 1e-3:
        spread += f", range {lo:.3f} to {hi:.3f} s"
    epochs = [
        figures.Epoch("pre-sample", 0.0, pre, f"{pre:.3f} s"),
        figures.Epoch("sample", pre, pre + smp, f"{smp:.3f} s"),
        figures.Epoch("delay", pre + smp, pre + smp + dly, spread),
    ]
    return epochs, n, f"medians over {n:,} correct and incorrect trials"


def pick_raster_trial(session: Session) -> int:
    t = session.trials
    ok = regular_trials(session) & (t["outcome"] == "correct") & ~t["perturbed"]
    return int(t["trial_id"][ok][0])


def rate_inputs(session: Session) -> dict[str, Any]:
    """Figure (b): pick the unit by the display rule and average its rate by side."""
    t = session.trials
    keep = regular_trials(session) & (t["outcome"] == "correct") & ~t["perturbed"]
    go = dict(zip(t["trial_id"].tolist(), t["t_go"].tolist(), strict=True))
    side = dict(zip(t["trial_id"].tolist(), t["lick_side_instructed"].tolist(), strict=True))
    chosen = [int(x) for x in t["trial_id"][keep]]
    best, best_diff = -1, -1.0
    for u in range(len(session.units)):
        sel = session.spike_unit_index == u
        trial_of, time_of = session.spike_trial_id[sel], session.spike_time_s[sel]
        if not trial_of.size:
            continue
        lo, hi = trial_of.min(), trial_of.max()
        mean: dict[str, list[float]] = {"left": [], "right": []}
        for tr in chosen:
            if lo <= tr <= hi:
                rel = time_of[trial_of == tr] - go[tr]
                in_window = (rel >= -LATE_DELAY_S) & (rel < 0)
                mean[side[tr]].append(float(np.sum(in_window)) / LATE_DELAY_S)
        if mean["left"] and mean["right"]:
            diff = abs(float(np.mean(mean["left"])) - float(np.mean(mean["right"])))
            if diff > best_diff:
                best, best_diff = u, diff
    sel = session.spike_unit_index == best
    trial_of, time_of = session.spike_trial_id[sel], session.spike_time_s[sel]
    lo, hi = trial_of.min(), trial_of.max()
    span = t["t_go"][keep] - t["t_sample_start"][keep]
    start = -float(np.ceil((np.median(span) + 0.3) / BIN_S) * BIN_S)
    edges = np.arange(start, 1.5 + BIN_S / 2, BIN_S)
    rates: dict[str, Any] = {}
    counts: dict[str, int] = {}
    for s in ("left", "right"):
        trs = [tr for tr in chosen if side[tr] == s and lo <= tr <= hi]
        hist = np.zeros(edges.size - 1)
        for tr in trs:
            hist += np.histogram(time_of[trial_of == tr] - go[tr], bins=edges)[0]
        rates[s] = hist / max(len(trs), 1) / BIN_S
        counts[s] = len(trs)
    delay = float(np.median(t["t_go"][keep] - t["t_delay_start"][keep]))
    return {
        "unit": best, "unit_id": str(session.units["unit_id"][best]), "diff": best_diff,
        "edges": edges, "left": rates["left"], "right": rates["right"],
        "n_left": counts["left"], "n_right": counts["right"], "delay_span": (-delay, 0.0),
        "trials_range": (int(lo), int(hi)),
    }  # fmt: skip


# --- the card -------------------------------------------------------------------------------


@dataclass
class CardInputs:
    spec: dict[str, Any]
    registry_entry: Mapping[str, Any]
    sessions: Sequence[Session]  # in source path order
    raw_fields: Sequence[Any]  # RawField-like objects, see inagaki2019.raw_fields
    extra_columns: Mapping[str, Mapping[str, str]] = field(default_factory=dict)
    prose: Mapping[str, str] = field(default_factory=dict)  # dataset-specific placeholders
    #: (heading, Markdown) blocks added at the end of section 3, in order.
    extra_sections: Sequence[tuple[str, str]] = ()
    manifest_files: int = 0
    #: The condition of each perturbed trial, for datasets that do not use site and power.
    condition_of: Callable[[Session], list[str]] | None = None
    #: Each session's group, for a dataset streamed and not downloaded, whose source paths are
    #: the repository's and not under data/raw/ (D-203).
    groups: Mapping[str, str] | None = None


def load_spec(path: Path) -> dict[str, Any]:
    spec: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return spec


def check_dictionary(spec: Mapping[str, Any], raw: Sequence[Any]) -> None:
    curated = {f["path"] for f in spec["fields"]}
    found = {r.path for r in raw}
    if curated != found:
        raise ValueError(
            "the spec and the raw files disagree on the field list: "
            f"missing from the spec {sorted(found - curated)}, "
            f"not in any raw file {sorted(curated - found)}"
        )


#: Raw names of the three task timings, for datasets whose spec does not give its own.
TIMING_NAMES = {"sample": "Sample_start", "delay": "Delay_start", "go": "Cue_start"}
DICTIONARY_INTRO = (
    "Every field of the `unit` struct in the {n} session files. "
    '"Files" counts the files that contain the field. "Values seen" lists the distinct '
    "values over every unit of every file, for one-element fields with at most 6 of them. "
    'The example comes from the file named in the last column. "Source" says whether '
    "the meaning is documented by the authors or inferred here. Inferred meanings are "
    "marked inferred."
)


def draw(
    spec: Mapping[str, Any],
    sessions: Sequence[Session],
    rows: Sequence[Row],
    groups: Mapping[str, str],
    fig_dir: Path,
) -> dict[str, Any]:
    """Draw the timeline and figures (a) to (d), and return what the captions need."""
    dataset = spec["dataset"]
    names = {k: fig_dir / f"{dataset}_{k}.png" for k in ("timeline", "a", "b", "c", "d1", "d2")}
    by_group: dict[str, list[Session]] = {}
    for s in sessions:
        by_group.setdefault(groups[s.sidecar.session_id], []).append(s)
    timeline_rows, timeline_notes, timeline_n = {}, {}, {}
    for g, members in by_group.items():
        epochs, n, note = epochs_of(members)
        title = spec["groups"].get(g, g)
        timeline_rows[title] = epochs
        timeline_n[g] = n
        timeline_notes[title] = f"{note} in {len(members)} sessions. {spec['notes']['timeline']}"
    figures.timeline(timeline_rows, timeline_notes, names["timeline"])

    detail = sessions[0]
    did = detail.sidecar.session_id
    dsrc = detail.sidecar.source_files[0].path
    trial = pick_raster_trial(detail)
    t = detail.trials
    row_of = int(np.flatnonzero(t["trial_id"] == trial)[0])
    in_trial = detail.spike_trial_id == trial
    per_unit = [
        detail.spike_time_s[in_trial & (detail.spike_unit_index == u)]
        for u in range(len(detail.units))
    ]
    marks = (("sample", "t_sample_start"), ("delay", "t_delay_start"), ("go", "t_go"))
    events = {k: float(t[f][row_of]) for k, f in marks}
    figures.raster(per_unit, events, f"{did}, trial {trial}", names["a"])
    rate = rate_inputs(detail)
    figures.unit_rates(
        edges=rate["edges"], left=rate["left"], right=rate["right"], n_left=rate["n_left"],
        n_right=rate["n_right"], delay_span=rate["delay_span"],
        title=f"{did}, unit {rate['unit_id']}", path=names["b"],
    )  # fmt: skip
    figures.histogram(
        [r.n_units for r in rows], "units in the session file", "Units per session", names["c"]
    )
    figures.histogram(
        [r.perturbed for r in rows], "perturbed trials", "Perturbed trials per session",
        names["d1"],
    )  # fmt: skip
    totals: Counter[str] = Counter()
    for r in rows:
        totals.update(r.conditions)
    figures.condition_counts(
        dict(sorted(totals.items())),
        spec.get("conditions_title", "Perturbed trials by condition (site, power)"),
        names["d2"],
    )

    return {
        "names": names, "by_group": by_group, "timeline_n": timeline_n, "detail": detail,
        "did": did, "dsrc": dsrc, "trial": trial, "rate": rate,
    }  # fmt: skip


def build(inputs: CardInputs, out_md: Path, fig_dir: Path, link: Callable[[Path], str]) -> str:
    """Write the card and its figures. ``link`` turns a figure path into a Markdown link."""
    spec, sessions = inputs.spec, inputs.sessions
    dataset, source_dir = spec["dataset"], spec["source_dir"]
    check_dictionary(spec, inputs.raw_fields)
    groups = (
        dict(inputs.groups)
        if inputs.groups is not None
        else {s.sidecar.session_id: group_of(s, dataset, source_dir) for s in sessions}
    )
    rows = [summarise(s, groups[s.sidecar.session_id], inputs.condition_of) for s in sessions]
    tn = spec.get("timing_names", TIMING_NAMES)
    unknown_def = spec.get("unknown_definition", "counts trials whose raw labels are empty.")
    conditions_def = spec.get(
        "conditions_definition", "lists perturbation site and power with trial counts."
    )
    for r in rows:
        r.extra = {k: v.get(r.session_id, "not listed") for k, v in inputs.extra_columns.items()}
    processed = f"data/processed/{dataset}/"
    raw = f"data/raw/{dataset}/"

    drawn = draw(spec, sessions, rows, groups, fig_dir)
    names, by_group, timeline_n = drawn["names"], drawn["by_group"], drawn["timeline_n"]
    detail, did, dsrc = drawn["detail"], drawn["did"], drawn["dsrc"]
    trial, rate = drawn["trial"], drawn["rate"]

    numbers = {
        "n_sessions": str(len(sessions)),
        "n_subjects": str(len({r.subject_id for r in rows})),
        "n_units": f"{sum(r.n_units for r in rows):,}",
        **inputs.prose,
    }
    experiment = " ".join(spec["experiment"].split()).format(**numbers)

    entry = inputs.registry_entry
    if entry.get("date_downloaded") is None:  # streamed and not downloaded (D-203)
        fetched = (
            f"- Streamed and not downloaded, so no raw file is listed in `data/manifest.json` "
            f"under `{dataset}/` (the registry's notes)."
        )
        sourced = "names its source file in the repository and the repository's SHA-256."
    else:
        fetched = (
            f"- Downloaded {entry['date_downloaded']} by {entry['downloaded_by']}. "
            f"{inputs.manifest_files} raw files are listed in `data/manifest.json` under "
            f"`{dataset}/`."
        )
        sourced = f"names its raw source file under `{raw}` and that file's SHA-256."
    md: list[str] = [
        f"# Data card: {spec['title']}",
        "",
        f"- Citation: {entry['citation']}",
        f"- DOI: {entry['doi']}. Licence: {entry['licence']} ({entry['licence_url']}).",
        fetched,
        f"- Built by `scripts/bio/build_data_cards.py {dataset}` from the {len(sessions)} "
        f"processed sessions in `{processed}`. Each processed session's sidecar {sourced}",
        "- Every number below comes from those files unless its sentence names another file. "
        "Derived quantities give their formula.",
        "",
        "## 1. The experiment",
        "",
        experiment,
        "",
        f"![Trial timeline]({link(names['timeline'])})",
        "",
        "*Timeline of one trial, by folder. Bars show the median start of the sample epoch "
        f"(`{tn['sample']}`), the median sample duration (`{tn['delay']} - {tn['sample']}`) and "
        f"the median delay (`{tn['go']} - {tn['delay']}`). The trials used are the correct and "
        "incorrect trials with all three timings stored: "
        + ", ".join(f"{timeline_n[g]:,} in {g}" for g in by_group)
        + f". {spec['notes']['timeline_caption']} Source: `{processed}`.*",
        "",
        "## 2. The data dictionary",
        "",
        spec.get("dictionary_intro", DICTIONARY_INTRO).format(n=len(sessions)),
        "",
    ]
    spec_fields = {f["path"]: f for f in spec["fields"]}
    dict_rows = []
    for r in inputs.raw_fields:
        f = spec_fields[r.path]
        dict_rows.append([
            f"`{r.path}`", r.matlab_class, r.size, f"{r.files} of {len(sessions)}", f["units"],
            f["meaning"], r.example, r.values, f"{f['source']}: {f['basis']}",
            PurePosixPath(r.example_file).name,
        ])  # fmt: skip
    md.append(markdown_table(
        ["field", spec.get("class_header", "MATLAB class"), "size in example file", "files",
         "units", "meaning", "example", "values seen", "source", "example file"],
        dict_rows,
    ))  # fmt: skip
    md += ["", "Other files in the archive:", ""]
    others = [[f"`{o['file']}`", o["holds"]] for o in spec["other_files"]]
    md.append(markdown_table(["file", "what it holds"], others))
    md += [
        "",
        "## 3. The sessions table",
        "",
        f"One row per session, computed from `{processed}<session>.npz`. "
        f"{spec['notes']['row_source']}",
        "",
        "- Correct and incorrect counts are by the trial's side (`lick_side_instructed`).",
        f'- "Unknown" {unknown_def} {spec["notes"]["unknown"]}',
        f'- "Conditions" {conditions_def} {spec["notes"]["conditions"]}',
        '- "Delay lengths" lists the distinct values of round(`t_go - t_delay_start`, 2) over '
        "correct and incorrect trials.",
        '- "Units recording a trial" summarises `units_recording`, the trials-table column '
        "that counts, for each trial, the units whose first and last spike trials enclose it "
        "(D-72). It gives the minimum, the quartiles, the median and the maximum over the "
        f"session's trials. {spec['notes']['spanning']}",
        f'- "Hemisphere" comes from the units table. {spec["notes"]["hemisphere"]}',
        f'- "Opsin status" comes from each sidecar. {spec["notes"]["opsin"]}',
    ]
    for name, note in spec.get("extra_column_notes", {}).items():
        md.append(f'- "{name}": {note}')
    md += ["", sessions_table(rows, list(inputs.extra_columns)), ""]
    medians = [r.spanning[2] for r in rows]
    recording = np.concatenate([spanning(s) for s in sessions])
    md += [
        'Sessions and trials by size. "Units in file" counts the units in the session file. '
        '"Median units recording" is the median of `units_recording` over the session\'s '
        'trials. "Trials" counts the trials of all sessions by their own `units_recording`, '
        "which is how decision 5 will be applied (D-72).",
        "",
        markdown_table(
            [
                "at least",
                "sessions by units in file",
                "sessions by median units recording",
                f"trials, of {recording.size:,}",
            ],
            [
                [
                    k,
                    sum(r.n_units >= k for r in rows),
                    sum(m >= k for m in medians),
                    f"{int((recording >= k).sum()):,} ({(recording >= k).mean():.1%})",
                ]
                for k in SIZES
            ],
        ),
        "",
    ]
    for heading, body in inputs.extra_sections:
        md += [f"### {heading}", "", body, ""]
    md += [
        "## 4. One session in detail",
        "",
        f"The first 20 trials of `{did}` (the first session file in path order, "
        f"`{dsrc}`), as stored in `{processed}{did}.npz`. Every column of the trials table is "
        "shown. The last column lists the reason code of each NaN timing.",
        "",
        first_trials(detail),
        "",
        "## 5. Figures",
        "",
        f"![Figure a]({link(names['a'])})",
        "",
        f"*(a) Spikes of all {len(detail.units)} units of `{did}` in trial {trial}, the first "
        "trial of the session that is correct, unperturbed and has every task timing stored. "
        f"Dotted lines mark `{tn['sample']}`, `{tn['delay']}` and `{tn['go']}`. Source: `{dsrc}`, "
        f"via `{processed}{did}.npz`.*",
        "",
        f"![Figure b]({link(names['b'])})",
        "",
        f"*(b) Trial-averaged firing rate of unit `{rate['unit_id']}` of `{did}` on correct, "
        "unperturbed left and right trials within the unit's first and last spike trials "
        f"({rate['trials_range'][0]} to {rate['trials_range'][1]}). The unit is the one with "
        "the largest absolute difference in mean rate between left and right trials in the "
        f"last {LATE_DELAY_S:g} s before the go cue ({rate['diff']:.2f} spikes/s). That window "
        f"and the {BIN_S:g} s bins are display only, not a preregistered setting. The shading "
        "runs from the median delay start to the go cue. No choice direction is computed. "
        f"Source: `{dsrc}`, via `{processed}{did}.npz`.*",
        "",
        f"![Figure c]({link(names['c'])})",
        "",
        f"*(c) Units per session file, over the {len(rows)} sessions. Source: `{processed}`.*",
        "",
        f"![Figure d, counts]({link(names['d1'])})",
        "",
        f"![Figure d, conditions]({link(names['d2'])})",
        "",
        f"*(d) Perturbed trials per session (top), and perturbed trials by condition over all "
        f"sessions (bottom). {spec['notes']['silencing_caption']} Source: `{processed}`.*",
        "",
        "## 6. What is missing or ambiguous",
        "",
    ]
    md += [f"- [{m['id']}](../../docs/bio/traps.md): {m['text']}" for m in spec["missing"]]
    md += ["", "## 7. Glossary", ""]
    md += [f"- **{g['term']}.** {g['text']}" for g in spec["glossary"]]
    text = "\n".join(md) + "\n"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(text, encoding="utf-8")
    return text
