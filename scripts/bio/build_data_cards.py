"""Build a dataset's data card from its processed sessions and raw files (ADR-0010).

Writes reports/data_cards/<dataset>.md and its figures under reports/data_cards/figures/.
Every raw file it reads is verified against data/manifest.json first.

    uv run python scripts/bio/build_data_cards.py inagaki2019
    uv run python scripts/bio/build_data_cards.py li2016
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from types import ModuleType
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt

from intention.bio.data import chen2021, finkelstein2021, inagaki2019, li2016
from intention.bio.data.format import Session, read_session
from intention.bio.data.registry import (
    MANIFEST_PATH,
    PROCESSED_ROOT,
    RAW_ROOT,
    REGISTRY_PATH,
    REPO_ROOT,
    load_manifest,
    load_registry,
    require_verified,
)
from intention.bio.fit import reading
from intention.bio.fit.reading import reading_error
from intention.bio.reports import datacard

CARDS = REPO_ROOT / "reports" / "data_cards"


def load_sessions(folder: Path) -> list[Session]:
    sessions = [read_session(p) for p in sorted(folder.glob("*.npz"))]
    return sorted(sessions, key=lambda s: s.sidecar.source_files[0].path)


def inagaki_inputs(spec: dict[str, Any], sessions: list[Session], args: Any) -> dict[str, Any]:
    files = inagaki2019.session_files(args.raw_root, args.manifest)
    raw = inagaki2019.raw_fields(files, raw_root=args.raw_root, manifest_path=args.manifest)
    tables = [f"{inagaki2019.DATASET}/{spec['documents'][k]}" for k in ("si2", "si3")]
    si = inagaki2019.si_unit_counts(tables, raw_root=args.raw_root, manifest_path=args.manifest)
    groups = {
        s.sidecar.session_id: datacard.group_of(s, "inagaki2019", spec["source_dir"])
        for s in sessions
    }
    regular: dict[str, list[float]] = {"fixed": [], "random": []}
    for s in sessions:
        t = s.trials
        keep = np.isin(t["outcome"], datacard.REGULAR) & np.isfinite(t["delay_length_s"])
        kind = "fixed" if groups[s.sidecar.session_id] == "FixedDelayTask" else "random"
        regular[kind] += t["delay_length_s"][keep].tolist()
    fixed = np.asarray(regular["fixed"])
    fixed_text = f"between {fixed.min():.4f} s and {fixed.max():.4f} s"
    random_values = sorted({round(v, 2) for v in regular["random"]})
    units = {s.sidecar.session_id: len(s.units) for s in sessions}
    si_text = {k: f"{v} ({'equal' if units.get(k) == v else 'differs'})" for k, v in si.items()}
    return {
        "raw_fields": raw,
        "extra_columns": {
            "SI table units": si_text,
            EXCLUDED_COLUMN: excluded_text(sessions, inagaki2019),
        },
        "extra_sections": [
            exclusions_section(sessions, inagaki2019),
            silenced_by_size_section(sessions),
            inferred_section(sessions),
            rate_section(sessions),
            labels_section(sessions),
        ],
        "prose": {
            "fixed_delay": fixed_text,
            "fixed_delay_n": f"{fixed.size:,}",
            "random_delays": ", ".join(f"{v:g}" for v in random_values) + " s",
        },
    }


def silenced_by_size_section(sessions: list[Session]) -> tuple[str, str]:
    """Inagaki's silenced analysis-set trials by their own ``units_recording`` (D-120)."""
    rows = []
    at_40 = 0
    for k in datacard.SIZES:
        per = []
        for s in sessions:
            excluded = np.zeros(len(s.trials["perturbed"]), dtype=bool)
            for mask in inagaki2019.analysis_exclusions(s).values():
                excluded |= mask
            silenced = np.asarray(s.trials["perturbed"], dtype=bool) & ~excluded
            per.append(int((silenced & (datacard.spanning(s) >= k)).sum()))
        rows.append([k, f"{sum(per):,}", sum(n > 0 for n in per)])
        if k == 40:
            at_40 = sum(per)
    body = (
        "Silenced trials are the perturbed trials left after rules E1 to E4. Each is counted by "
        "its own `units_recording`, as decision 5 will be applied (D-72), whose draft value is "
        "40 (D-120). The held-out test scores about half of each session's silenced trials, "
        f"its score half (D-91), so at 40 or more units about {at_40 // 2:,} silenced trials "
        "would be scored.\n\n"
        + datacard.markdown_table(["at least", "silenced trials", "sessions with any"], rows)
    )
    return "Silenced trials by units recording", body


def excluded_column(module: ModuleType) -> str:
    return "excluded " + " / ".join(module.ANALYSIS_EXCLUSIONS)


EXCLUDED_COLUMN = excluded_column(inagaki2019)


def excluded_text(sessions: list[Session], module: ModuleType) -> dict[str, str]:
    out = {}
    for s in sessions:
        masks = module.analysis_exclusions(s)
        out[s.sidecar.session_id] = " / ".join(str(int(m.sum())) for m in masks.values())
    return out


def exclusions_section(sessions: list[Session], module: ModuleType) -> tuple[str, str]:
    totals = {rule: [0, 0] for rule in module.ANALYSIS_EXCLUSIONS}
    for s in sessions:
        for rule, mask in module.analysis_exclusions(s).items():
            totals[rule][0] += int(mask.sum())
            totals[rule][1] += int(mask.any())
    rows = [
        [rule, decision, what, totals[rule][0], totals[rule][1]]
        for rule, (decision, what) in module.ANALYSIS_EXCLUSIONS.items()
    ]
    body = (
        "These trials stay in the processed files. Every analysis set excludes them, by the "
        f'rule named, and reports the count. The column "{excluded_column(module)}" in the '
        "sessions table gives the count per session. Source: "
        f"`{module.__name__}.analysis_exclusions` on the processed sessions.\n\n"
        + datacard.markdown_table(
            ["rule", "decision", "excludes", "trials", "sessions with any"], rows
        )
    )
    session_rules = getattr(module, "SESSION_EXCLUSIONS", {})
    if session_rules:
        hit: dict[str, list[Session]] = {rule: [] for rule in session_rules}
        for s in sessions:
            for rule, excluded in module.session_exclusions(s).items():
                if excluded:
                    hit[rule].append(s)
        session_rows = [
            [rule, decision, what, len(hit[rule]), sum(len(s.trials) for s in hit[rule])]
            for rule, (decision, what) in session_rules.items()
        ]
        body += (
            "\n\nWhole sessions are excluded by session rules, applied the same way. The "
            'column "session rule" in the sessions table names the rule that excludes each '
            f"session. Source: `{module.__name__}.session_exclusions`.\n\n"
            + datacard.markdown_table(
                ["rule", "decision", "excludes", "sessions", "trials in them"], session_rows
            )
        )
    return "Analysis exclusions ruled by Aarushi", body


def session_rule_text(sessions: list[Session], module: ModuleType) -> dict[str, str]:
    out = {}
    for s in sessions:
        rules = [r for r, excluded in module.session_exclusions(s).items() if excluded]
        out[s.sidecar.session_id] = ", ".join(rules) or "none"
    return out


def inferred_section(sessions: list[Session]) -> tuple[str, str]:
    timing: Counter[str] = Counter()
    rate: Counter[str] = Counter()
    for s in sessions:
        t = s.trials
        reasons = {(int(trial), field): reason for trial, field, reason in s.nan_reasons.tolist()}
        for trial in t["trial_id"][t["perturbed"]].tolist():
            timing[
                reasons.get((trial, "perturbation_onset_s_inferred"), "filled by rule D-38")
            ] += 1
            rate[reasons.get((trial, "modulation_hz_inferred"), "40 Hz by rule D-79")] += 1
    sources = sessions[0].sidecar.inferred_fields
    body = (
        "Silencing onset and offset are not stored per trial, so `perturbation_onset_s` and "
        "`perturbation_offset_s` stay NaN on every perturbed trial. Three `*_inferred` "
        "fields hold the timing Aarushi ruled in D-38. Perturbed trials by the state of "
        "`perturbation_onset_s_inferred` (the other two timing fields follow it):\n\n"
        + datacard.markdown_table(
            ["state", "perturbed trials"], [[k, n] for k, n in sorted(timing.items())]
        )
        + "\n\nThe rule and its sources, as every sidecar records them: "
        + sources["perturbation_onset_s_inferred"]
        + "\n\n`modulation_hz_inferred` holds the light's modulation rate as the paper "
        "states it (D-79). The files hold no laser trace, so the `*_derived` fields stay NaN "
        "and no trial holds both. The rate is descriptive only (D-78). Perturbed trials by "
        "its state:\n\n"
        + datacard.markdown_table(
            ["state", "perturbed trials"], [[k, n] for k, n in sorted(rate.items())]
        )
        + "\n\nIts rule and sources, as every sidecar records them: "
        + sources["modulation_hz_inferred"]
    )
    return "Inferred silencing timing (D-38) and light protocol (D-79)", body


def rate_section(sessions: list[Session]) -> tuple[str, str]:
    rates = np.concatenate([datacard.unit_mean_rates(s) for s in sessions])
    known = rates[np.isfinite(rates)]
    q1, median, q3 = np.percentile(known, [25, 50, 75])
    body = (
        "Each unit's mean firing rate is its spikes from the sample start to the go cue, "
        "divided by the summed length of that window, over the trials within its first and "
        "last spike trial whose sample start and go cue are both stored. Silenced trials "
        "count like any other. Source: `intention.bio.reports.datacard.unit_mean_rates` on "
        "the processed sessions. The toy mouse of Phase 1b reads its baseline rates from "
        "this table.\n\n"
        + datacard.markdown_table(
            [
                "units with a rate",
                "units without",
                "median (Hz)",
                "25th percentile (Hz)",
                "75th percentile (Hz)",
                "minimum (Hz)",
                "maximum (Hz)",
            ],
            [
                [
                    f"{known.size:,}",
                    f"{rates.size - known.size:,}",
                    f"{median:.2f}",
                    f"{q1:.2f}",
                    f"{q3:.2f}",
                    f"{known.min():.2f}",
                    f"{known.max():.2f}",
                ]
            ],
        )
    )
    return "Per-unit mean firing rate", body


def labels_section(sessions: list[Session]) -> tuple[str, str]:
    rows = []
    for s in sessions:
        t = s.trials
        labels = Counter(str(x) for x in t["perturbation_label_raw"][t["perturbed"]])
        cell = "<br>".join(f"`{label}` ({n})" for label, n in sorted(labels.items()))
        rows.append([s.sidecar.session_id, cell or "none"])
    body = (
        "Perturbed trials per raw trial-type label, verbatim, per session (D-42). No power "
        "label is converted beyond the four the docx defines.\n\n"
        + datacard.markdown_table(["session", "raw label (trials)"], rows)
    )
    return "Perturbed trials per raw label", body


# --- Li 2016 --------------------------------------------------------------------------------


def li_condition(session: Session) -> list[str]:
    """Site and code of each perturbed trial, such as "alm_left, code 4"."""
    t = session.trials
    return [
        f"{site}, code {li2016.code_of(str(label))}"
        for site, label in zip(
            t["perturbation_site"][t["perturbed"]],
            t["perturbation_label_raw"][t["perturbed"]],
            strict=True,
        )
    ]


def li_codes_section(sessions: list[Session]) -> tuple[str, str]:
    lines: dict[int, str] = {}
    counts: Counter[tuple[int, str]] = Counter()
    where: dict[int, set[str]] = {}
    for s in sessions:
        t = s.trials
        for label, perf in zip(
            t["perturbation_label_raw"][t["perturbed"]],
            t["performing"][t["perturbed"]],
            strict=True,
        ):
            code = li2016.code_of(str(label))
            lines[code] = str(label)
            counts[code, str(perf)] += 1
            where.setdefault(code, set()).add(s.sidecar.session_id)
    rows = [
        [
            code,
            f"`{lines[code]}`",
            counts[code, "yes"] + counts[code, "no"],
            counts[code, "yes"],
            len(where[code]),
        ]
        for code in sorted(lines, key=lambda c: (c < 0, abs(c)))
    ]
    body = (
        "Each silencing code that occurs, with its line from the file's own description of "
        "`PhotostimulationType`, verbatim (T-L13, T-L18). Codes 10 to 12 come from mice "
        "with a cut corpus callosum (CCX). Negative codes are excluded by E6 (D-62).\n\n"
        + datacard.markdown_table(
            ["code", "description in the file", "trials", "performing trials", "sessions"], rows
        )
    )
    return "Silencing codes", body


def li_derived_section(sessions: list[Session]) -> tuple[str, str]:
    state: Counter[tuple[str, str]] = Counter()
    per_code: dict[int, dict[str, list[float]]] = {}
    for s in sessions:
        t = s.trials
        why = {
            int(trial): r
            for trial, f, r in s.nan_reasons.tolist()
            if f == "perturbation_full_power_s_derived"
        }
        for i in np.flatnonzero(t["perturbed"]):
            trial = int(t["trial_id"][i])
            reason = why.get(trial, "derived by rule C6")
            state[reason, str(t["performing"][i])] += 1
            if reason != "derived by rule C6":
                continue
            code = li2016.code_of(str(t["perturbation_label_raw"][i]))
            d = per_code.setdefault(code, {"onset": [], "full": [], "ramp": [], "peak": []})
            d["onset"].append(float(t["perturbation_onset_s_derived"][i] - t["t_delay_start"][i]))
            d["full"].append(float(t["perturbation_full_power_s_derived"][i]))
            d["ramp"].append(float(t["perturbation_ramp_s_derived"][i]))
            d["peak"].append(float(t["perturbation_power_derived"][i]))

    def spread(v: list[float], digits: int = 3) -> str:
        a = np.asarray(v)
        return f"{np.median(a):.{digits}f} ({a.min():.{digits}f} to {a.max():.{digits}f})"

    state_rows = [[r, state[r, "yes"], state[r, "no"]] for r in sorted({k for k, _ in state})]
    code_rows = [
        [
            code,
            len(d["onset"]),
            spread(d["onset"]),
            spread(d["full"]),
            spread(d["ramp"]),
            spread(d["peak"], 2),
            f"{np.std(d['peak'], ddof=1) if len(d['peak']) > 1 else 0.0:.3f}",
        ]
        for code, d in sorted(per_code.items(), key=lambda kv: (kv[0] < 0, abs(kv[0])))
    ]
    rule = sessions[0].sidecar.derived_fields["perturbation_onset_s_derived"]
    body = (
        "The CRCNS files store the laser power on every trial as a trace (T-L14), so the "
        "`*_derived` fields hold the silencing timing, power and waveform measured from it. "
        "The stored onset and offset, and the `*_inferred` fields, are NaN with a reason code "
        "(loader decision C5). Silenced trials by the state of "
        "`perturbation_full_power_s_derived` and by `performing`. The other derived fields "
        "follow it, except that a trace which stops before the light is known to be off "
        "keeps its onset (T-L26):\n\n"
        + datacard.markdown_table(["state", "performing", "not performing"], state_rows)
        + "\n\nPer code, over the trials with derived timing: onset relative to the delay "
        "start (`PoleOutTime`), the time at full power, the ramp-down and the peak, as median "
        "(minimum to maximum), and the standard deviation of the peak. A condition is the "
        "code, and the measured peak stays per trial as the input's strength, so the last two "
        "columns show the jitter within each condition (D-71).\n\n"
        + datacard.markdown_table(
            [
                "code",
                "trials",
                "onset - delay start (s)",
                "full power (s)",
                "ramp (s)",
                "peak (mW)",
                "peak SD (mW)",
            ],
            code_rows,
        )
        + f"\n\nThe rule, as every sidecar records it: {rule}"
    )
    return "Silencing timing derived from the laser trace (rule C6)", body


def li_role_section(sessions: list[Session]) -> tuple[str, str]:
    sites = ("alm_left", "alm_right", "alm_both")
    per: list[dict[str, int]] = []
    for s in sessions:
        t = s.trials
        ok = t["perturbed"] & (t["performing"] == "yes")
        codes = np.array([li2016.code_of(str(x)) for x in t["perturbation_label_raw"]])
        ok &= (codes > 0) & (codes < 10)
        per.append({site: int((ok & (t["perturbation_site"] == site)).sum()) for site in sites})
    rows = []
    for n in (10, 20, 40):
        one = sum(max(r["alm_left"], r["alm_right"]) >= n and r["alm_both"] >= n for r in per)
        rows.append([f"at least {n}", *[sum(r[site] >= n for r in per) for site in sites], one])
    body = (
        "Li's Phase 1 role needs one-sided and two-sided silencing in the same sessions "
        "(D-62). A silenced trial counts here when its code is positive and below 10, so "
        "not from a callosotomy session, which S1 excludes (D-68), and the mouse is "
        "performing. Sessions by such trials per site, from the "
        "processed files. `reports/data_cards/li2016_silencing_counts.md` gives the same "
        "count from the raw files, per session and per epoch, with the CCX sessions.\n\n"
        + datacard.markdown_table(
            ["threshold", "alm_left", "alm_right", "alm_both", "one-sided and bilateral"], rows
        )
    )
    return "Sessions for Li's Phase 1 role", body


def li_waveform_section(sessions: list[Session], pulses: dict[str, list[int]]) -> tuple[str, str]:
    kinds: Counter[tuple[str, str]] = Counter()
    for s in sessions:
        counts = pulses.get(s.sidecar.session_id, [])
        if not counts:
            continue
        kind = "1 to 5 rises" if float(np.median(counts)) <= 5 else "more than 5 rises"
        kinds[kind, s.sidecar.opsin_status.split(" per ")[0]] += 1
    opsins = sorted({o for _, o in kinds})
    rows = [[k, *[kinds[k, o] for o in opsins]] for k in ("1 to 5 rises", "more than 5 rises")]
    body = (
        "How the light is delivered, read from the raw laser trace by "
        "`intention.bio.data.li2016.light_pulses`: for each silenced trial with derived "
        "timing, the number of times the power rises to 10% of the trial's peak after at "
        "least 2 ms below it (T-L25). Sessions by the median of that number. A step gives 1, "
        "and many rises mean modulated light (T-L20). The count is descriptive only (D-78). "
        'The column "light pulses per trial" in the sessions table gives the median per '
        "session.\n\n" + datacard.markdown_table(["median rises per trial", *opsins], rows)
    )
    return "Light waveform", body


def li_analysable(session: Session) -> npt.NDArray[np.bool_]:
    """Trials left for analysis after the session rule S1 and the trial rules E5 to E8."""
    if any(li2016.session_exclusions(session).values()):
        return np.zeros(len(session.trials), dtype=bool)
    keep = np.ones(len(session.trials), dtype=bool)
    for mask in li2016.analysis_exclusions(session).values():
        keep &= ~mask
    return keep


def li_recording_text(sessions: list[Session]) -> dict[str, str]:
    out = {}
    for s in sessions:
        v = datacard.spanning(s)[li_analysable(s)]
        out[s.sidecar.session_id] = (
            " / ".join(f"{q:g}" for q in np.percentile(v, [0, 25, 50, 75, 100]))
            if v.size
            else "none"
        )
    return out


def li_recording_section(sessions: list[Session]) -> tuple[str, str]:
    rows = []
    every = np.concatenate([datacard.spanning(s) for s in sessions])
    kept = [datacard.spanning(s)[li_analysable(s)] for s in sessions]
    kept_sessions = [v for v in kept if v.size]
    pooled = np.concatenate(kept_sessions)
    for k in datacard.SIZES:
        rows.append(
            [
                k,
                sum(float(np.median(datacard.spanning(s))) >= k for s in sessions),
                f"{int((every >= k).sum()):,} ({(every >= k).mean():.1%})",
                sum(float(np.median(v)) >= k for v in kept_sessions),
                f"{int((pooled >= k).sum()):,} ({(pooled >= k).mean():.1%})",
            ]
        )
    body = (
        "Decision 5 will be applied per trial to the analysable set (D-72, D-73): the "
        "trials left after session rule S1 and trial rules E5 to E8. The table counts "
        "sessions by their median `units_recording` and trials by their own, over all "
        f"trials ({every.size:,} trials in {len(sessions)} sessions) and over the analysable "
        f"set ({pooled.size:,} trials in {len(kept_sessions)} sessions). The column "
        '"units recording an analysable trial" in the sessions table gives each session\'s '
        "distribution over its analysable trials.\n\n"
        + datacard.markdown_table(
            [
                "at least",
                "sessions, all trials",
                "trials, all",
                "sessions, analysable set",
                "trials, analysable set",
            ],
            rows,
        )
    )
    return "Units recording a trial, over the analysable set", body


def li_inputs(spec: dict[str, Any], sessions: list[Session], args: Any) -> dict[str, Any]:
    files = li2016.session_files(args.raw_root, args.manifest)
    raw = li2016.raw_fields(files, raw_root=args.raw_root, manifest_path=args.manifest)
    pulses = {
        li2016.describe(f).session_id: li2016.light_pulses(
            f, raw_root=args.raw_root, manifest_path=args.manifest
        )
        for f in files
    }
    regular: list[float] = []
    for s in sessions:
        t = s.trials
        keep = np.isin(t["outcome"], datacard.REGULAR) & np.isfinite(t["delay_length_s"])
        regular += t["delay_length_s"][keep].tolist()
    cells = {
        s.sidecar.session_id: " / ".join(
            str(int((s.units["cell_type"] == c).sum())) for c in ("pyramidal", "FS", "unclassified")
        )
        for s in sessions
    }
    ccx = sum(s.sidecar.surgery == "callosotomy" for s in sessions)
    opsins = Counter(s.sidecar.opsin_status.split(" per ")[0] for s in sessions)
    registry = load_registry(args.registry).datasets["li2016"]
    crcns = next(x for x in registry.additional_sources if x.name == "CRCNS alm-3")
    return {
        # The processed sessions come from the CRCNS copy (D-53), so the card cites it.
        "registry_entry": crcns.model_dump(mode="json"),
        "raw_fields": raw,
        "condition_of": li_condition,
        "extra_columns": {
            "units pyramidal / FS / unclassified": cells,
            "light pulses per trial": {
                k: f"{np.median(v):g}" if v else "none" for k, v in pulses.items()
            },
            excluded_column(li2016): excluded_text(sessions, li2016),
            "session rule": session_rule_text(sessions, li2016),
            "units recording an analysable trial (min / 25% / median / 75% / max)": (
                li_recording_text(sessions)
            ),
        },
        "extra_sections": [
            exclusions_section(sessions, li2016),
            li_codes_section(sessions),
            li_derived_section(sessions),
            li_waveform_section(sessions, pulses),
            li_role_section(sessions),
            li_recording_section(sessions),
        ],
        "prose": {
            "n_vgat": str(opsins["VGAT-ChR2"]),
            "n_reachr": str(opsins["ReaChR"]),
            "n_ccx": str(ccx),
            "delays": ", ".join(f"{v:g}" for v in sorted({round(x, 2) for x in regular})) + " s",
        },
    }


CHEN_SAMPLE_S, CHEN_DELAY_S = reading.CHEN_SAMPLE_S, reading.CHEN_DELAY_S


def chen_task(session: Session) -> str:
    """The session's task, which the loader writes into the sidecar's notes."""
    found = re.search(r"Task: ([^.]+)\.", session.sidecar.notes)
    return found.group(1) if found else "not stated"


def chen_condition(session: Session) -> list[str]:
    """Site and code of each silenced trial, such as "alm_left, code 1"."""
    t = session.trials
    out = []
    for site, label in zip(
        t["perturbation_site"][t["perturbed"]],
        t["perturbation_label_raw"][t["perturbed"]],
        strict=True,
    ):
        found = li2016.CODE_LINE.match(str(label))
        out.append(f"{site}, code {found.group(1)}" if found else f"{site}, {label}")
    return out


def chen_excluded(session: Session) -> npt.NDArray[np.bool_]:
    out = np.zeros(len(session.trials), dtype=bool)
    for mask in chen2021.analysis_exclusions(session).values():
        out |= mask
    return out


def chen_excluded_text(sessions: list[Session]) -> dict[str, str]:
    out = {}
    for s in sessions:
        masks = chen2021.analysis_exclusions(s)
        counts = " / ".join(str(int(m.sum())) for m in masks.values())
        out[s.sidecar.session_id] = f"{counts}, {int(chen_excluded(s).sum())}"
    return out


def chen_r(sessions: list[Session]) -> dict[str, dict[str, Any]]:
    """R per session, from the tuned decode on its undisturbed trials (#136)."""
    out = {}
    for s in sessions:
        rows, removed = reading.chen_rows(s)
        result = reading_error(
            s, rows, dataset=chen2021.DATASET, span_s=CHEN_SAMPLE_S + CHEN_DELAY_S
        )
        out[s.sidecar.session_id] = {**result, "removed": removed}
        print(f"{s.sidecar.session_id}: R {result.get('R', float('nan')):.3g}", flush=True)
    return out


def chen_exclusions_section(sessions: list[Session]) -> tuple[str, str]:
    heading, body = exclusions_section(sessions, chen2021)
    body = body.replace(f'"{excluded_column(chen2021)}"', f'"{excluded_column(chen2021)}, union"')
    masks = [chen2021.analysis_exclusions(s) for s in sessions]
    both = sum(int((m["CE5"] & m["CE6"]).sum()) for m in masks)
    union = sum(int(chen_excluded(s).sum()) for s in sessions)
    body += (
        f"\n\nCE5 and CE6 overlap on {both} trials, all in BAYLORGC90_2019_11_21, whose 51 trials "
        "coded NaN and others are all non-performing. Over the four rules together the "
        f"analysis sets lose {union:,} trials. The rules apply when an analysis set is built "
        "and never to the files (D-137)."
    )
    return heading, body


def chen_blinding_section(sessions: list[Session]) -> tuple[str, str]:
    silenced = sum(int(s.trials["perturbed"].sum()) for s in sessions)
    locked = sum(
        int((s.trials["outcome"][s.trials["perturbed"]] == chen2021.LOCKED).sum()) for s in sessions
    )
    body = (
        "Chen is the held-out data of the next preregistration, so it is blinded at load "
        "(loader decision CH2, Aarushi's ruling of 22 October, #136). A trial is silenced when "
        "its PhotostimulationType is not 0, NaN included, or its StimTrials row is set. Its "
        "outcome rows are dropped as the file is read, and its `outcome` and `lick_side_actual` "
        f"are written locked. Of the {silenced:,} silenced trials, {locked:,} read locked in the "
        "processed files, and `tests/bio/test_chen_blinding.py` checks every file. This card "
        "reads outcomes of undisturbed trials only. The Chen held-out list and its hash belong "
        "to the next preregistration's section 5, written before any Chen fit."
    )
    return "Blinding", body


def chen_tasks_section(sessions: list[Session]) -> tuple[str, str]:
    tasks: dict[str, list[Session]] = {}
    for s in sessions:
        tasks.setdefault(chen_task(s), []).append(s)
    rows = [
        [
            task,
            len(group),
            len({s.sidecar.subject_id for s in group}),
            f"{sum(len(s.trials) for s in group):,}",
            f"{sum(int(s.trials['perturbed'].sum()) for s in group):,}",
        ]
        for task, group in sorted(tasks.items())
    ]
    body = (
        "Each session names its task in `obj.task` (T-C09). The counts match the paper's 59 "
        "standard, 14 reversed contingency, 21 reversed tactile and 41 fully reversed sessions. "
        "Every session is counted. Whether reversed sessions enter any set is the next "
        "preregistration's decision, and this card takes none.\n\n"
        + datacard.markdown_table(["task", "sessions", "mice", "trials", "silenced"], rows)
    )
    return "Tasks", body


def chen_silencing_section(sessions: list[Session]) -> tuple[str, str]:
    rows = []
    for site in ("alm_left", "alm_right", "alm_both", "other"):
        values: dict[str, list[float]] = {"peak": [], "onset": [], "full": [], "ramp": []}
        n = 0
        for s in sessions:
            t = s.trials
            mine = t["perturbed"] & (t["perturbation_site"] == site)
            n += int(mine.sum())
            values["peak"] += t["perturbation_power_derived"][mine].tolist()
            values["onset"] += (t["perturbation_onset_s_derived"] - t["t_delay_start"])[
                mine
            ].tolist()
            values["full"] += t["perturbation_full_power_s_derived"][mine].tolist()
            values["ramp"] += t["perturbation_ramp_s_derived"][mine].tolist()
        med = {
            k: f"{np.nanmedian(v):.{2 if k == 'peak' else 3}f}" if np.isfinite(v).any() else "none"
            for k, v in values.items()
        }
        rows.append([site, f"{n:,}", med["peak"], med["onset"], med["full"], med["ramp"]])
    body = (
        "Silenced trials by site, with the medians of what rule C6 measures on each trial's "
        "laser trace (loader decision CH6): the peak power delivered to tissue, the light's "
        "onset from the delay's start, its time at full power and its ramp. The description "
        "states 800 ms with a 200 ms ramp. Rule C6 counts full power from 90% of the peak and "
        "the ramp down to 10%, so its ramp is shorter than the description's. Code 3 lights "
        "four spots on each side, eight in all (T-C03).\n\n"
        + datacard.markdown_table(
            [
                "site",
                "trials",
                "peak (mW)",
                "onset from delay start (s)",
                "full power (s)",
                "ramp (s)",
            ],
            rows,
        )
    )
    return "Silencing by site and power", body


def chen_r_section(results: dict[str, dict[str, Any]]) -> tuple[str, str]:
    rows = []
    for sid, r in results.items():
        rows.append(
            [
                sid,
                r.get("trials", 0),
                r.get("training", 0),
                "none" if "R" not in r else f"{r['R']:.3g}",
                "none" if r.get("sigma") is None else f"{r['sigma']:.3g}",
                "none" if r.get("ratio") is None else f"{r['ratio']:.3g}",
            ]
        )
    rs = np.array([r["R"] for r in results.values() if "R" in r])
    removed: Counter[str] = Counter()
    for r in results.values():
        removed.update(r["removed"])
    body = (
        "The reading error R of the tuned decode on each session's undisturbed trials, "
        "computed as the Inagaki fit computed it (`intention.bio.fit.reading`), with no drift "
        "or landscape fitted and no silenced trial read. The trials are the undisturbed correct "
        "and incorrect trials left by CE5 to CE8 at the 1.7 s delay with at least 40 units "
        "recording, cut 3.0 s back from the go cue. Half the correct ones, drawn equal by side "
        "with a seed from the session's id, train the decode, and the multi-lag line through "
        "lags 1 to 8 on the others' bins in the last 600 ms of the delay gives sigma and R, half "
        "its intercept, in the rescaled position's units squared. Over all sessions the steps "
        "remove, in order: "
        + ", ".join(f"{k} {v:,}" for k, v in removed.items())
        + f". Over the {rs.size} sessions R runs from {rs.min():.3g} to {rs.max():.3g}, median "
        f"{np.median(rs):.3g}.\n\n"
        + datacard.markdown_table(["session", "trials", "training", "R", "sigma", "ratio"], rows)
    )
    return "The reading error R", body


def chen_inputs(spec: dict[str, Any], sessions: list[Session], args: Any) -> dict[str, Any]:
    files = chen2021.session_files(args.raw_root, args.manifest)
    raw = chen2021.raw_fields(files, raw_root=args.raw_root, manifest_path=args.manifest)
    results = chen_r(sessions)
    regular: list[float] = []
    for s in sessions:
        t = s.trials
        keep = ~t["perturbed"] & np.isin(t["outcome"], datacard.REGULAR)
        keep &= np.isfinite(t["delay_length_s"])
        regular += t["delay_length_s"][keep].tolist()
    opsins = Counter(s.sidecar.opsin_status.split(" per ")[0] for s in sessions)
    tasks = Counter(chen_task(s) for s in sessions)
    return {
        "raw_fields": raw,
        "condition_of": chen_condition,
        "extra_columns": {
            "task": {s.sidecar.session_id: chen_task(s) for s in sessions},
            "units left / right": {
                s.sidecar.session_id: " / ".join(
                    str(int((s.units["hemisphere"] == h).sum())) for h in ("left", "right")
                )
                for s in sessions
            },
            "units pyramidal / FS / unclassified": {
                s.sidecar.session_id: " / ".join(
                    str(int((s.units["cell_type"] == c).sum()))
                    for c in ("pyramidal", "FS", "unclassified")
                )
                for s in sessions
            },
            "excluded CE5 / CE6 / CE7 / CE8, union": chen_excluded_text(sessions),
            "training pool": {
                s.sidecar.session_id: str(
                    int(
                        np.sum(
                            ~s.trials["perturbed"]
                            & ~chen_excluded(s)
                            & (s.trials["outcome"] == "correct")
                        )
                    )
                )
                for s in sessions
            },
            "R": {sid: "none" if "R" not in r else f"{r['R']:.3g}" for sid, r in results.items()},
        },
        "extra_sections": [
            chen_blinding_section(sessions),
            chen_exclusions_section(sessions),
            chen_tasks_section(sessions),
            chen_silencing_section(sessions),
            chen_r_section(results),
        ],
        "prose": {
            "n_vgat": str(opsins["VGAT-ChR2"]),
            "n_reachr": str(opsins["ReaChR"]),
            "tasks": ", ".join(f"{k} {v}" for k, v in sorted(tasks.items())),
            "delays": ", ".join(f"{v:g}" for v in sorted({round(x, 2) for x in regular})) + " s",
        },
        "r_results": results,
    }


def finkelstein_area(session: Session) -> str:
    match = re.search(r"Recorded area: ([^.]*)\.", session.sidecar.notes)
    return match.group(1) if match else "unknown"


def finkelstein_condition(session: Session) -> list[str]:
    """Each perturbed trial's distractor by its onset before the go cue and strength (FK5)."""
    out = []
    for label in session.trials["perturbation_label_raw"][session.trials["perturbed"]]:
        match = finkelstein2021.DISTRACTOR_TOKEN.search(str(label))
        assert match is not None
        out.append(f"-{match.group(1)} s, {str(label)[match.end(1) :]}")
    return out


def finkelstein_blinded(session: Session) -> npt.NDArray[np.bool_]:
    return np.asarray(session.trials["perturbation_label_raw"] != "")


def finkelstein_early_shown(session: Session) -> npt.NDArray[np.bool_]:
    """Blinded trials whose delay exceeds 2.05 s, the trace an early lick that restarts the
    delay leaves (FK2, T-F05)."""
    delay = session.trials["delay_length_s"]
    shown: npt.NDArray[np.bool_] = (
        finkelstein_blinded(session) & np.isfinite(delay) & (delay > 2.05)
    )
    return shown


def finkelstein_blinding_section(sessions: list[Session]) -> tuple[str, str]:
    by_type: Counter[str] = Counter()
    perturbed: Counter[str] = Counter()
    for s in sessions:
        t = s.trials
        blinded = finkelstein_blinded(s)
        by_type.update(t["perturbation_label_raw"][blinded].tolist())
        perturbed.update(t["perturbation_label_raw"][blinded & t["perturbed"]].tolist())
    total = sum(len(s.trials) for s in sessions)
    shown = sum(int(finkelstein_early_shown(s).sum()) for s in sessions)
    rows = [[f"`{k}`", f"{v:,}", f"{perturbed[k]:,}"] for k, v in sorted(by_type.items())]
    body = (
        f"Of {total:,} trials, {sum(by_type.values()):,} are blinded at load, every trial whose "
        "type is not plain l or r (FK2, Aarushi's ruling of 26 October). Their `outcome` and "
        "`lick_side_actual` read locked, their `outcome` and `early_lick` entries were never "
        "read, and no lick event was read for any trial. Each carries its type in "
        "`perturbation_label_raw`. Their event times are stored as measured, so on "
        f"{shown:,} blinded trials a delay longer than 2.05 s shows an early lick's class, not "
        "its side or the outcome, as ruled (T-F05). The sessions table counts these per "
        "session. S2, sub-365942_ses-20170724, and S5, sub-353936_ses-20170617, whose distractor "
        "outcomes the scout read, go to the fit half by rule in the held-out design and are "
        "never scored (D-172).\n\n"
        + datacard.markdown_table(["trial type", "blinded trials", "perturbed"], rows)
    )
    return "Blinding (FK2, D-172)", body


def finkelstein_distractor_section(sessions: list[Session]) -> tuple[str, str]:
    rows: dict[str, dict[str, list[float]]] = {}
    for s in sessions:
        t = s.trials
        hit = np.flatnonzero(t["perturbed"])
        for row, name in zip(hit.tolist(), finkelstein_condition(s), strict=True):
            d = rows.setdefault(name, {"before": [], "length": [], "power": [], "missing": []})
            onset = float(t["perturbation_onset_s"][row])
            if not np.isfinite(onset):
                d["missing"].append(1.0)
                continue
            d["before"].append(float(t["t_go"][row]) - onset)
            d["length"].append(float(t["perturbation_offset_s"][row]) - onset)
            d["power"].append(round(float(t["perturbation_power"][row]), 3))
    table = []
    for name, d in sorted(rows.items()):
        named = float(name.split(" s,")[0].lstrip("-"))
        before = np.asarray(d["before"])
        on_time = np.abs(before - named) <= finkelstein2021.ONSET_TOLERANCE_S
        powers = sorted(set(d["power"]))
        table.append(
            [
                name,
                f"{before.size + len(d['missing']):,}",
                f"{int(on_time.sum()):,}",
                f"{int((~on_time).sum()):,}",
                f"{np.median(before[on_time]):.3f}" if on_time.any() else "none",
                f"{np.median(d['length']):.3f}" if d["length"] else "none",
                ", ".join(f"{p:g}" for p in powers[:6]) + (" and more" if len(powers) > 6 else ""),
                str(len(d["missing"])),
            ]
        )
    body = (
        "Each perturbed trial's distractor pulse, from `PhotostimEvents` (FK5). On time means "
        "the pulse starts within 0.05 s of its named onset before the go cue, and late means the "
        "go cue came later, after a delay an early lick restarted (T-F05). Powers are the start "
        "events' values in mW.\n\n"
        + datacard.markdown_table(
            [
                "distractor",
                "trials",
                "on time",
                "go cue late",
                "median onset before the go cue on time (s)",
                "median pulse length (s)",
                "powers (mW)",
                "no pulse found",
            ],
            table,
        )
    )
    return "The distractors", body


def finkelstein_area_section(sessions: list[Session]) -> tuple[str, str]:
    areas: Counter[str] = Counter(finkelstein_area(s) for s in sessions)
    units: Counter[str] = Counter()
    for s in sessions:
        units[finkelstein_area(s)] += len(s.units)
    rows = [[a, n, f"{units[a]:,}"] for a, n in sorted(areas.items())]
    body = (
        "Sessions and units by recorded area and hemisphere, from the electrodes' locations "
        "(FK10). The preprint counts 49 left ALM, 22 right ALM and 26 vS1 sessions, 97 in all "
        "(S3), one fewer than the files.\n\n"
        + datacard.markdown_table(["area", "sessions", "units"], rows)
    )
    return "Areas", body


def finkelstein_timing_section(sessions: list[Session], args: Any) -> tuple[str, str]:
    """The sample epoch on correct and incorrect plain trials, from the processed timings and
    the raw sample stop and sample-end chirp events, which the format does not hold."""
    parts: dict[str, list[float]] = {"sample": [], "chirp": [], "start to start": []}
    short = 0
    for s in sessions:
        t = s.trials
        keep = ~finkelstein_blinded(s) & np.isin(t["outcome"], datacard.REGULAR)
        relative = s.sidecar.source_files[0].path
        require_verified([relative], manifest_path=args.manifest, raw_root=args.raw_root)
        with h5py.File(args.raw_root / relative, "r") as f:
            tr = finkelstein2021.read_trials(f)
            stop = finkelstein2021.event_times(
                f, "sample_stop_times", tr.start, tr.stop, first=True
            )
            chirp = finkelstein2021.event_times(
                f, "sample-end chirp_start_times", tr.start, tr.stop
            )
        parts["sample"] += (stop - t["t_sample_start"])[keep].tolist()
        parts["chirp"] += (t["t_delay_start"] - chirp)[keep].tolist()
        parts["start to start"] += (t["t_delay_start"] - t["t_sample_start"])[keep].tolist()
        short += int(np.sum(np.isfinite(t["delay_length_s"]) & (t["delay_length_s"] < 1.95)))
    med = {k: float(np.nanmedian(v)) for k, v in parts.items()}
    body = (
        "On correct and incorrect plain trials, the sample epoch runs a median of "
        f"{med['sample']:.3f} s from `sample_start_times` to `sample_stop_times`, where the "
        "preprint states 1 s (T-F02). The sample-end chirp starts at the sample's stop, and the "
        f"delay starts a median of {med['chirp']:.3f} s after it, so `delay_start_times - "
        f"sample_start_times` has a median of {med['start to start']:.3f} s. {short} trials "
        "over all sessions have a delay shorter than 1.95 s, stored as measured, and where a "
        "trial holds two sample stops or chirps the earlier is used here (T-F07)."
    )
    return "Trial timing", body


def finkelstein_inputs(spec: dict[str, Any], sessions: list[Session], args: Any) -> dict[str, Any]:
    files = finkelstein2021.session_files(args.raw_root, args.manifest)
    raw = finkelstein2021.raw_fields(files, raw_root=args.raw_root, manifest_path=args.manifest)
    collected = {}
    for s in sessions:
        relative = s.sidecar.source_files[0].path
        require_verified([relative], manifest_path=args.manifest, raw_root=args.raw_root)
        with h5py.File(args.raw_root / relative, "r") as f:
            collected[s.sidecar.session_id] = finkelstein2021._text(
                f["general/data_collection"][()]
            )
    regular: list[float] = []
    for s in sessions:
        t = s.trials
        keep = ~finkelstein_blinded(s) & np.isin(t["outcome"], datacard.REGULAR)
        keep &= np.isfinite(t["delay_length_s"])
        regular += t["delay_length_s"][keep].tolist()
    areas: Counter[str] = Counter(finkelstein_area(s) for s in sessions)
    area_text = [f"{n} in {a.split()[1]} {a.split()[0]}" for a, n in sorted(areas.items())]
    return {
        "raw_fields": raw,
        "condition_of": finkelstein_condition,
        "extra_columns": {
            "area": {s.sidecar.session_id: finkelstein_area(s) for s in sessions},
            "data collection": collected,
            "blinded": {
                s.sidecar.session_id: f"{int(finkelstein_blinded(s).sum()):,}" for s in sessions
            },
            "early lick shown": {
                s.sidecar.session_id: str(int(finkelstein_early_shown(s).sum())) for s in sessions
            },
            "units left / right": {
                s.sidecar.session_id: " / ".join(
                    str(int((s.units["hemisphere"] == h).sum())) for h in ("left", "right")
                )
                for s in sessions
            },
            "units pyramidal / FS / unclassified": {
                s.sidecar.session_id: " / ".join(
                    str(int((s.units["cell_type"] == c).sum()))
                    for c in ("pyramidal", "FS", "unclassified")
                )
                for s in sessions
            },
        },
        "extra_sections": [
            finkelstein_blinding_section(sessions),
            finkelstein_distractor_section(sessions),
            finkelstein_area_section(sessions),
            finkelstein_timing_section(sessions, args),
        ],
        "prose": {
            "areas": ", ".join(area_text[:-1]) + " and " + area_text[-1],
            "delays": ", ".join(f"{v:g}" for v in sorted({round(x, 2) for x in regular})) + " s",
            "blinded": f"{sum(int(finkelstein_blinded(s).sum()) for s in sessions):,}",
            "perturbed": f"{sum(int(s.trials['perturbed'].sum()) for s in sessions):,}",
            "bad": str(sum(v == "bad behavior" for v in collected.values())),
        },
    }


HOOKS = {
    "chen2021": chen_inputs,
    "finkelstein2021": finkelstein_inputs,
    "inagaki2019": inagaki_inputs,
    "li2016": li_inputs,
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("dataset", choices=sorted(HOOKS))
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    ap.add_argument("--processed", type=Path, default=PROCESSED_ROOT)
    ap.add_argument("--out", type=Path, default=CARDS)
    args = ap.parse_args(argv)

    spec = datacard.load_spec(args.out / "sources" / f"{args.dataset}.yaml")
    sessions = load_sessions(args.processed / args.dataset)
    if not sessions:
        print(f"no processed sessions under {args.processed / args.dataset}")
        return 1
    entry = load_registry(args.registry).datasets[args.dataset].model_dump(mode="json")
    n_files = len(load_manifest(args.manifest).dataset_files(args.dataset))
    hooks = HOOKS[args.dataset](spec, sessions, args)
    entry = hooks.pop("registry_entry", entry)
    r_results = hooks.pop("r_results", None)
    if r_results is not None:
        record = args.out / "runs" / f"{args.dataset}_reading_error.json"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps(r_results, indent=1, default=float) + "\n", encoding="utf-8")
    inputs = datacard.CardInputs(
        spec=spec, registry_entry=entry, sessions=sessions, manifest_files=n_files, **hooks
    )
    out_md = args.out / f"{args.dataset}.md"
    fig_dir = args.out / "figures"
    datacard.build(inputs, out_md, fig_dir, lambda p: os.path.relpath(p, out_md.parent))
    print(f"wrote {out_md} and its figures in {fig_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
