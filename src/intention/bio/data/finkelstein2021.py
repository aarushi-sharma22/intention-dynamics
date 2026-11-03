"""Finkelstein, Fontolan et al. 2021, DANDI 000060 -> the common trial format (#194).

Each session is one NWB 2 file, read with h5py, in the layout of Li 2016's DANDI copy, which
came from the same lab's conversion: the trials table, ``LabeledEvents`` for the task's events
and the licks, ``PhotostimEvents`` for the vS1 light, and the units table with spike times on
the session clock. The loader follows ``li2016``'s DANDI reading wherever the layout is the same,
and its own decisions are listed in ``DECISIONS``.

Finkelstein is the data of the next preregistration after Chen (D-171), so the loader blinds it
at load, as CH2 blinds Chen (Aarushi's ruling of 26 October, #194): every trial whose type is
not plain ``l`` or ``r`` has its ``outcome`` and ``lick_side_actual`` written ``locked`` into the
processed files, and only the raw files keep them. Its ``outcome`` and ``early_lick`` entries
are never read, since the reader takes those two columns at the plain trials' rows alone, no
lick event of ``LabeledEvents`` is read for any trial, and its instructed side comes from
``trial_instruction`` alone.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt

from intention.bio.data.format import (
    DERIVED_FIELDS,
    INFERRED_FIELDS,
    NAN_REASON_FIELDS,
    NO_PERTURBATION,
    TRIAL_FIELDS,
    UNIT_FIELDS,
    Session,
    Sidecar,
    SourceFile,
    git_commit,
    table,
    units_recording,
)
from intention.bio.data.li2016 import opsin_status
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REPO_ROOT,
    load_manifest,
    require_verified,
)

DATASET = "finkelstein2021"
LOADER_VERSION = "1"
LOCKED = "locked"
SUFFIX = "_behavior+ecephys+ogen.nwb"
SESSION_FILE = re.compile(r"(?:^|/)(sub-(\d+)_ses-(\d{8}))" + re.escape(SUFFIX) + "$")
#: The trial types whose outcomes are read, the task without a distractor or a change (FK2).
PLAIN = ("l", "r")
#: The lick-right instruction's pulse, in seconds before the go cue, and how far a distractor may
#: sit from the onset its type names before the go cue for the notes to count it on time (FK5).
INSTRUCTION_BEFORE_GO_S = 2.5
ONSET_TOLERANCE_S = 0.05
#: A distractor's onset in a trial type's name, in seconds before the go cue.
DISTRACTOR_TOKEN = re.compile(r"_-(\d\.\d)(Full|Mini)")
#: The file's trial outcome -> the common format's (FK3), as li2016's L1.
OUTCOMES = {"hit": "correct", "miss": "incorrect", "ignore": "no_response"}
EARLY = "early"
EARLY_VALUES = frozenset({"no early", "early", "early, presample only"})
CELL_TYPES = {"Pyr": "pyramidal", "FS": "FS", "not classified": "unclassified"}
SITE = "vs1_left"
EVENTS = {
    "t_sample_start": "sample_start_times",
    "t_delay_start": "delay_start_times",
    "t_go": "go_start_times",
}

DECISIONS = (
    "FK1. The session comes from DANDI 000060's NWB file, read with h5py, its id the file name "
    "without _behavior+ecephys+ogen.nwb, as li2016's DANDI copy (T-F01).",
    "FK2. Blinding. A trial is blinded when its trial_type_name is anything but plain l or r: "
    "the 15 distractor types, the four that change the lick-right instruction's strength and "
    "r_NoAudCue. Its outcome and early_lick are never read, the reader taking those columns at "
    "the plain trials' rows alone, its outcome and lick_side_actual are locked, and its "
    "instructed side is trial_instruction. No lick event is read for any trial (Aarushi, 26 "
    "October, #194). Its event times are stored as measured, so a delay longer than 2 s, which "
    "an early lick that restarts the delay leaves, can show the early lick's class but not its "
    "side or the outcome, as D-82 left Inagaki's class unprotected (Aarushi, 26 October, T-F05).",
    "FK3. A plain trial's outcome follows li2016's L1: hit is correct, miss is incorrect and "
    "ignore is no_response, and a hit or miss whose early_lick reads early is early_lick, with "
    "lick_side_actual still following hit or miss. early_lick reading early, presample only "
    "leaves the outcome as it is. performing is not_stored, since the file holds no such flag.",
    "FK4. Times are seconds from the trial's start_time. t_sample_start, t_delay_start and t_go "
    "are the sample_start_times, delay_start_times and go_start_times events of LabeledEvents, "
    "each assigned to the trial whose start_time to stop_time window holds it, as li2016's L3.",
    "FK5. A trial is perturbed when its trial_type_name names a distractor, by its onset "
    "before the go cue, -0.8, -1.6 or -3.8 s on either side, or -2.5 s on a lick-left trial. "
    "The types that change the lick-right instruction's strength and r_NoAudCue name none. The "
    "site is vs1_left, the site the file's optogenetics entry names. The distractor is a "
    "lick-left trial's one PhotostimEvents pulse, and of a lick-right trial's two, the earlier "
    "where the type names -3.8 s and the later where it names -1.6 or -0.8 s, the other being "
    "the instruction. Order is used and not the time before the go cue, since a late go cue "
    "moves that time. perturbation_onset_s and perturbation_offset_s are the distractor's start "
    "and stop events from the trial's start and perturbation_power its power in mW as the start "
    "event holds it, or all three NaN with reason not_recoverable where the trial does not hold "
    "the pulses its type names. The trials table's photostim_onset is not read. "
    "perturbation_label_raw is the trial_type_name, which every blinded trial carries, "
    "perturbed or not.",
    "FK6. The *_inferred timing fields are NaN with reason stored_instead, since the file "
    "stores each pulse's start and stop, and modulation_hz_inferred with reason "
    "protocol_not_described. The *_derived fields are NaN with reason no_trace.",
    "FK7. Units keep the file's order, each with one electrode. channel is that electrode's id, "
    "hemisphere its location's hemisphere, depth_um the unit's unit_dv_location, micrometres "
    "from the dura, quality the file's quality, and cell_type Pyr as pyramidal, FS as FS and "
    "not classified as unclassified.",
    "FK8. Spike times are spike_times less the start_time of the trial whose window holds them. "
    "Spikes outside every window are dropped, and the notes count them, as li2016's L3.",
    "FK9. units_recording follows D-72.",
    "FK10. opsin_status comes from the subject's genotype, as li2016's DANDI copy. surgery is "
    "not_stored. The recorded area and hemisphere, from the electrodes' locations, are in the "
    "notes.",
)
INFERRED_SOURCES: dict[str, str] = {
    name: "Not inferred. The file stores each vS1 pulse's start and stop in PhotostimEvents, "
    "so the timing is in perturbation_onset_s and perturbation_offset_s (FK6)."
    for name in INFERRED_FIELDS
}
DERIVED_SOURCES: dict[str, str] = {
    name: "Not derived. The file stores no laser trace (FK6)." for name in DERIVED_FIELDS
}


class FinkelsteinError(ValueError):
    """A Finkelstein file breaks an expectation the loader relies on."""


@dataclass(frozen=True)
class FinkelsteinFile:
    relative: str
    session_id: str
    subject_id: str
    session_date: date


def describe(relative: str) -> FinkelsteinFile:
    match = SESSION_FILE.search(relative)
    if match is None:
        raise FinkelsteinError(f"{relative}: not a Finkelstein session file")
    sid, subject, day = match.groups()
    return FinkelsteinFile(relative, sid, subject, date(int(day[:4]), int(day[4:6]), int(day[6:])))


def session_files(raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH) -> list[str]:
    """The manifest paths of every Finkelstein session file."""
    files = load_manifest(manifest_path).dataset_files(DATASET)
    return sorted(p for p in files if SESSION_FILE.search(p))


def source_paths(relative: str) -> list[str]:
    return [relative]


def _text(value: Any) -> str:
    return value.decode() if isinstance(value, bytes) else str(value)


def _column(f: h5py.File, path: str, rows: npt.NDArray[np.int64] | None = None) -> list[str]:
    """A text column, whole or at ``rows`` alone, so that nothing else of it is read."""
    node = f[path]
    if rows is None:
        return [_text(v) for v in node[()]]
    return [_text(v) for v in node[np.asarray(rows, dtype=np.int64)]] if rows.size else []


def owner_of(
    times: npt.NDArray[np.float64], start: npt.NDArray[Any], stop: npt.NDArray[Any]
) -> npt.NDArray[np.int64]:
    """Row of the trial whose window holds each time, or -1, as li2016's L3."""
    order = np.argsort(start, kind="stable")
    row = np.searchsorted(start[order], times, side="right") - 1
    found = row >= 0
    owner = np.full(times.shape, -1, dtype=np.int64)
    owner[found] = order[row[found]]
    inside = found & (times <= stop[np.clip(owner, 0, None)])
    owner[~inside] = -1
    return owner


@dataclass(frozen=True)
class Trials:
    """One session's trials as read, the blinded trials' outcomes never read."""

    ids: npt.NDArray[np.int64]
    start: npt.NDArray[np.float64]
    stop: npt.NDArray[np.float64]
    types: list[str]
    blinded: npt.NDArray[np.bool_]
    outcomes: list[tuple[str, str, str]]
    timing: dict[str, npt.NDArray[np.float64]]
    presample_early: int


def _outcomes(
    sides: list[str], blinded: npt.NDArray[np.bool_], outcome: list[str], early: list[str]
) -> list[tuple[str, str, str]]:
    """(outcome, instructed side, actual side) per trial: FK3 for a plain trial, whose outcome
    and early_lick come in ``outcome`` and ``early`` in row order, and for a blinded trial its
    instructed side alone with both outcome fields locked (FK2)."""
    plain = iter(zip(outcome, early, strict=True))
    out = []
    for i, raw_side in enumerate(sides):
        side = raw_side if raw_side in ("left", "right") else "unknown"
        if blinded[i]:
            out.append((LOCKED, side, LOCKED))
            continue
        raw, lick = next(plain)
        if raw not in OUTCOMES or lick not in EARLY_VALUES:
            raise FinkelsteinError(f"row {i}: outcome {raw!r} or early_lick {lick!r} unknown")
        mapped = OUTCOMES[raw]
        other = {"left": "right", "right": "left"}.get(side, "unknown")
        actual = {"correct": side, "incorrect": other, "no_response": "none"}[mapped]
        if lick == EARLY and mapped in ("correct", "incorrect"):
            mapped = "early_lick"
        out.append((mapped, side, actual))
    if next(plain, None) is not None:
        raise FinkelsteinError("more plain outcomes than plain trials")
    return out


#: The two sessions whose distractor outcomes the scout read before the data card, S2 and S5,
#: which go to the fit half by rule and are never scored (D-172).
SCOUTED = ("sub-365942_ses-20170724", "sub-353936_ses-20170617")


def _read_outcomes(
    relative: str, trial_ids: Iterable[int], *, raw_root: Path, manifest_path: Path
) -> dict[int, tuple[str, str]]:
    """The outcome and lick_side_actual of each of ``trial_ids``, read by FK3 from the verified
    raw session file at those trials' rows alone."""
    require_verified([relative], manifest_path=manifest_path, raw_root=raw_root)
    wanted = sorted({int(t) for t in trial_ids})
    with h5py.File(raw_root / relative, "r") as f:
        ids = np.asarray(f["intervals/trials/id"][()], dtype=np.int64)
        rows = np.flatnonzero(np.isin(ids, wanted))
        if rows.size != len(wanted):
            raise FinkelsteinError(f"{relative}: {len(wanted) - rows.size} trial ids not found")
        sides = _column(f, "intervals/trials/trial_instruction", rows)
        outcome = _column(f, "intervals/trials/outcome", rows)
        early = _column(f, "intervals/trials/early_lick", rows)
    read = _outcomes(sides, np.zeros(rows.size, dtype=bool), outcome, early)
    return {int(ids[r]): (o, actual) for r, (o, _, actual) in zip(rows, read, strict=True)}


def _unblinded_outcomes(
    relative: str,
    trial_ids: Iterable[int],
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
) -> dict[int, tuple[str, str]]:
    """The one exception to FK2 for the Finkelstein held-out lock (D-188): the outcome and
    lick_side_actual of each of ``trial_ids``, read by FK3 from the verified raw session file
    named by its manifest path, at those trials' rows alone. Only
    ``intention.bio.data.lock.listed_outcomes`` calls it, with the score half's trial ids, which
    a test checks. It is not called on real data before scoring."""
    return _read_outcomes(relative, trial_ids, raw_root=raw_root, manifest_path=manifest_path)


def scouted_outcomes(
    session_id: str,
    relative: str,
    trial_ids: Iterable[int],
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
) -> dict[int, tuple[str, str]]:
    """D-192's one-session instrument check, a second exception to FK2: the outcomes of the
    trials ``trial_ids`` of S2 or S5, whose distractor outcomes the scout already read (D-172),
    and of no other session, which it refuses."""
    if session_id not in SCOUTED:
        raise FinkelsteinError(f"{session_id}: only the scouted sessions' outcomes are read")
    return _read_outcomes(relative, trial_ids, raw_root=raw_root, manifest_path=manifest_path)


def instruction_power(
    relative: str, *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> float | None:
    """The median power in mW of the instruction pulse, the one pulse of each plain lick-right
    trial, read from the verified raw file's PhotostimEvents and its trial types alone, no
    outcome. The paper sets a weak distractor as a share of this "Stimulus" power (T-F03)."""
    require_verified([relative], manifest_path=manifest_path, raw_root=raw_root)
    with h5py.File(raw_root / relative, "r") as f:
        t = f["intervals/trials"]
        start = np.asarray(t["start_time"][()], dtype=float)
        stop = np.asarray(t["stop_time"][()], dtype=float)
        types = _column(f, "intervals/trials/trial_type_name")
        light = f["acquisition/PhotostimEvents"]
        on = np.asarray(light["photostim_start_times/timestamps"][()], dtype=float)
        power = np.asarray(light["photostim_start_times/data"][()], dtype=float)
    owner = owner_of(on, start, stop)
    found = [
        float(power[owner == i][0])
        for i, kind in enumerate(types)
        if kind == "r" and int(np.sum(owner == i)) == 1
    ]
    return float(np.median(found)) if found else None


def event_times(
    f: h5py.File,
    name: str,
    start: npt.NDArray[np.float64],
    stop: npt.NDArray[np.float64],
    *,
    first: bool = False,
) -> npt.NDArray[np.float64]:
    """Each trial's ``name`` event of LabeledEvents, in seconds from the trial's start, NaN
    where the trial holds none, and refused where it holds two unless ``first`` keeps the
    earlier. Only the label codes and that event's own timestamps are read, and ``name`` is
    never a lick (FK2)."""
    if "lick" in name:
        raise FinkelsteinError("a lick event is never read (FK2)")
    events = f["acquisition/LabeledEvents"]
    labels = [_text(x) for x in events["data"].attrs["labels"]]
    rows = np.flatnonzero(events["data"][()] == labels.index(name))
    stamps = events["timestamps"][rows] if rows.size else np.empty(0)
    owner = owner_of(stamps, start, stop)
    keep = owner >= 0
    if first:
        order = np.lexsort((stamps, owner))
        once = np.zeros(owner.size, dtype=bool)
        once[order] = np.concatenate([[True], np.diff(owner[order]) != 0])
        keep &= once
    kept = owner[keep]
    if np.unique(kept).size != kept.size:
        raise FinkelsteinError(f"two {name} events share a trial")
    per_trial = np.full(start.size, np.nan)
    per_trial[kept] = stamps[keep] - start[kept]
    return per_trial


def _events(
    f: h5py.File, start: npt.NDArray[np.float64], stop: npt.NDArray[np.float64]
) -> dict[str, npt.NDArray[np.float64]]:
    """Each task event's time from its trial's start (FK4)."""
    return {field: event_times(f, name, start, stop) for field, name in EVENTS.items()}


def read_trials(f: h5py.File) -> Trials:
    """The trials of one open session, blinded by FK2 as they are read."""
    t = f["intervals/trials"]
    ids = np.asarray(t["id"][()], dtype=np.int64)
    start = np.asarray(t["start_time"][()], dtype=float)
    stop = np.asarray(t["stop_time"][()], dtype=float)
    types = _column(f, "intervals/trials/trial_type_name")
    sides = _column(f, "intervals/trials/trial_instruction")
    for kind, side in zip(types, sides, strict=True):
        if {"l": "left", "r": "right"}.get(kind.split("_")[0]) != side:
            raise FinkelsteinError(f"trial type {kind!r} disagrees with instruction {side!r}")
    blinded = ~np.isin(types, PLAIN)
    plain = np.flatnonzero(~blinded)
    outcome = _column(f, "intervals/trials/outcome", plain)
    early = _column(f, "intervals/trials/early_lick", plain)
    presample = sum(e == "early, presample only" for e in early)
    outcomes = _outcomes(sides, blinded, outcome, early)
    del outcome, early
    return Trials(ids, start, stop, types, blinded, outcomes, _events(f, start, stop), presample)


@dataclass(frozen=True)
class Pulse:
    onset_s: float  # from the trial's start
    offset_s: float
    power_mw: float


def distractor_of(kind: str) -> float | None:
    """The distractor's onset in seconds before the go cue that a trial type names, or None for
    a type without a distractor: plain l or r, the instruction's strength changed, or
    r_NoAudCue (FK5)."""
    if kind in PLAIN or kind.startswith(("r_-2.5", "r_NoAud")):
        return None
    match = DISTRACTOR_TOKEN.search(kind)
    if match is None:
        raise FinkelsteinError(f"trial type {kind!r} names no distractor FK5 knows")
    return float(match.group(1))


@dataclass(frozen=True)
class Pulses:
    """Each perturbed trial's distractor pulse by FK5, None where the trial does not hold the
    pulses its type names, and the counts the notes give."""

    distractor: dict[int, Pulse | None]
    instructions: int
    other: int
    outside: int
    late: int  # distractors more than ONSET_TOLERANCE_S from the named onset before the go cue


def read_pulses(f: h5py.File, trials: Trials) -> Pulses:
    light = f["acquisition/PhotostimEvents"]
    on = np.asarray(light["photostim_start_times/timestamps"][()], dtype=float)
    off = np.asarray(light["photostim_stop_times/timestamps"][()], dtype=float)
    power = np.asarray(light["photostim_start_times/data"][()], dtype=float)
    if on.size != off.size or np.any(off < on):
        raise FinkelsteinError("PhotostimEvents' starts and stops do not pair")
    owner = owner_of(on, trials.start, trials.stop)
    distractor: dict[int, Pulse | None] = {}
    instructions = other = late = 0
    for row, kind in enumerate(trials.types):
        mine = np.flatnonzero(owner == row)
        mine = mine[np.argsort(on[mine], kind="stable")]
        right = trials.outcomes[row][1] == "right"
        wanted = distractor_of(kind)
        pick: int | None = None
        if wanted is not None and mine.size == (2 if right else 1):
            pick = int(mine[0] if (not right or wanted > INSTRUCTION_BEFORE_GO_S) else mine[1])
        if wanted is not None:
            start = trials.start[row]
            distractor[row] = (
                None
                if pick is None
                else Pulse(on[pick] - start, off[pick] - start, float(power[pick]))
            )
            if pick is not None:
                before_go = start + trials.timing["t_go"][row] - on[pick]
                late += int(not abs(before_go - wanted) <= ONSET_TOLERANCE_S)
        rest = mine[mine != pick] if pick is not None else mine
        if right and wanted is not None and pick is not None:
            instructions += rest.size
        elif right and rest.size == 1:
            instructions += 1
        else:
            other += rest.size
    return Pulses(distractor, instructions, other, int((owner < 0).sum()), late)


class _Reasons:
    def __init__(self) -> None:
        self.cols: dict[str, list[Any]] = {name: [] for name in NAN_REASON_FIELDS}

    def nan(self, trial: int, name: str, reason: str) -> float:
        self.cols["trial_id"].append(trial)
        self.cols["field"].append(name)
        self.cols["reason"].append(reason)
        return float("nan")


def trial_columns(
    trials: Trials, distractors: dict[int, Pulse | None]
) -> tuple[dict[str, list[Any]], _Reasons]:
    """The trials table columns and their NaN reasons, by FK2 to FK6."""
    cols: dict[str, list[Any]] = {name: [] for name in TRIAL_FIELDS}
    why = _Reasons()
    for i, trial in enumerate(trials.ids.tolist()):
        outcome, side, actual = trials.outcomes[i]
        row: dict[str, Any] = {
            "trial_id": trial,
            "lick_side_instructed": side,
            "lick_side_actual": actual,
            "outcome": outcome,
            "performing": "not_stored",
        }
        for name, arr in trials.timing.items():
            row[name] = why.nan(trial, name, "not_stored") if np.isnan(arr[i]) else float(arr[i])
        if np.isnan(row["t_go"]) or np.isnan(row["t_delay_start"]):
            row["delay_length_s"] = why.nan(trial, "delay_length_s", "not_stored")
        else:
            row["delay_length_s"] = row["t_go"] - row["t_delay_start"]
        row["perturbation_label_raw"] = trials.types[i] if trials.blinded[i] else ""
        if i not in distractors:
            absent = (
                "perturbation_onset_s",
                "perturbation_offset_s",
                *INFERRED_FIELDS,
                "perturbation_power",
                *DERIVED_FIELDS,
            )
            row.update({name: why.nan(trial, name, "not_perturbed") for name in absent})
            row.update(perturbed=False, perturbation_site=NO_PERTURBATION)
        else:
            row.update(perturbed=True, perturbation_site=SITE)
            pulse = distractors[i]
            if pulse is None:
                for name in ("perturbation_onset_s", "perturbation_offset_s", "perturbation_power"):
                    row[name] = why.nan(trial, name, "not_recoverable")
            else:
                row["perturbation_onset_s"] = pulse.onset_s
                row["perturbation_offset_s"] = pulse.offset_s
                row["perturbation_power"] = pulse.power_mw
            for name in INFERRED_FIELDS[:3]:
                row[name] = why.nan(trial, name, "stored_instead")
            row[INFERRED_FIELDS[3]] = why.nan(trial, INFERRED_FIELDS[3], "protocol_not_described")
            row.update({name: why.nan(trial, name, "no_trace") for name in DERIVED_FIELDS})
        for name in TRIAL_FIELDS:
            if name != "units_recording":  # filled from the spikes once they are read
                cols[name].append(row[name])
    return cols, why


def read_units(
    f: h5py.File, trials: Trials, session_id: str
) -> tuple[dict[str, list[Any]], tuple[npt.NDArray[Any], ...], int, list[str]]:
    """The units table columns, the three spike arrays, the spikes dropped and the recorded
    areas, by FK7 and FK8."""
    locations = [
        json.loads(x) for x in _column(f, "general/extracellular_ephys/electrodes/location")
    ]
    electrode_ids = f["general/extracellular_ephys/electrodes/id"][()]
    rows = f["units/electrodes"][()]
    ends = f["units/electrodes_index"][()]
    if np.any(np.diff(np.concatenate([[0], ends])) != 1):
        raise FinkelsteinError(f"{session_id}: a unit lists more or fewer than one electrode")
    unit_ids = f["units/id"][()]
    cells = _column(f, "units/cell_type")
    if set(cells) - set(CELL_TYPES):
        raise FinkelsteinError(f"{session_id}: cell types {sorted(set(cells) - set(CELL_TYPES))}")
    cols: dict[str, list[Any]] = {
        "unit_id": [f"{session_id}_u{int(i):03d}" for i in unit_ids],
        "channel": [int(electrode_ids[r]) for r in rows],
        "depth_um": [float(x) for x in f["units/unit_dv_location"][()]],
        "hemisphere": [str(locations[r].get("hemisphere", "unknown")) for r in rows],
        "quality": [q or "unknown" for q in _column(f, "units/quality")],
        "cell_type": [CELL_TYPES[c] for c in cells],
    }
    areas = sorted(
        {f"{locations[r].get('brain_area')} {locations[r].get('hemisphere')}" for r in rows}
    )
    times = np.asarray(f["units/spike_times"][()], dtype=float)
    spike_ends = f["units/spike_times_index"][()]
    unit_of = np.repeat(np.arange(spike_ends.size), np.diff(np.concatenate([[0], spike_ends])))
    owner = owner_of(times, trials.start, trials.stop)
    kept = owner >= 0
    spikes = (
        unit_of[kept].astype(np.int64),
        trials.ids[owner[kept]].astype(np.int64),
        (times[kept] - trials.start[owner[kept]]).astype(np.float64),
    )
    return cols, spikes, int((~kept).sum()), areas


def load_session(
    relative: str,
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
    repo: Path = REPO_ROOT,
) -> Session:
    """Verify one Finkelstein session file, then convert it, blinded by FK2. Takes the file's
    manifest path. Returns a valid Session."""
    require_verified([relative], manifest_path=manifest_path, raw_root=raw_root)
    info = describe(relative)
    with h5py.File(raw_root / relative, "r") as f:
        trials = read_trials(f)
        pulses = read_pulses(f, trials)
        unit_cols, spikes, dropped, areas = read_units(f, trials, info.session_id)
        genotype = _text(f["general/subject/genotype"][()])
        subject = _text(f["general/subject/subject_id"][()])
        n_spikes = int(f["units/spike_times"].shape[0])
    cols, why = trial_columns(trials, pulses.distractor)
    cols["units_recording"] = units_recording(
        np.asarray(cols["trial_id"]), spikes[0], spikes[1], len(unit_cols["unit_id"])
    ).tolist()
    manifest = load_manifest(manifest_path)
    notes = (
        *DECISIONS,
        f"Recorded area: {', '.join(areas)}.",
        f"{int(trials.blinded.sum())} of {trials.ids.size} trials are blinded, "
        f"{len(pulses.distractor)} of them perturbed. Of those, "
        f"{sum(p is None for p in pulses.distractor.values())} do not hold the pulses their type "
        f"names, and on {pulses.late} the distractor sits more than 0.05 s from its named onset "
        "before the go cue, the go cue late (FK5).",
        f"{pulses.instructions} lick-right instruction pulses, {pulses.other} other pulses on "
        f"trials whose type names none there, and {pulses.outside} outside every trial window.",
        f"{trials.presample_early} plain trials read early, presample only, in early_lick (FK3).",
        f"{dropped} of {n_spikes} spikes lie outside every trial window and are not stored.",
    )
    sidecar = Sidecar(
        dataset=DATASET,
        session_id=info.session_id,
        subject_id=subject or info.subject_id,
        session_date=info.session_date.isoformat(),
        opsin_status=opsin_status(genotype),
        surgery="not_stored",
        source_files=(SourceFile(path=relative, sha256=manifest.files[relative].sha256),),
        loader_version=LOADER_VERSION,
        git_commit=git_commit(repo),
        created_at=datetime.now(tz=UTC),
        notes=" ".join(notes),
        inferred_fields=INFERRED_SOURCES,
        derived_fields=DERIVED_SOURCES,
    )
    return Session(
        units=table(UNIT_FIELDS, unit_cols),
        trials=table(TRIAL_FIELDS, cols),
        nan_reasons=table(NAN_REASON_FIELDS, why.cols),
        spike_unit_index=spikes[0],
        spike_trial_id=spikes[1],
        spike_time_s=spikes[2],
        sidecar=sidecar,
    )


# --- the raw fields, for the data card ------------------------------------------------------

#: Columns read at the plain trials' rows alone, so that no blinded trial's value is shown (FK2).
BLINDED_COLUMNS = ("intervals/trials/outcome", "intervals/trials/early_lick")
#: A dataset whose values are never read for the card: the event times, a lick's among them.
UNREAD = ("acquisition/LabeledEvents/timestamps",)
VARIABLE = (
    (re.compile(r"extracellular_ephys/(?!electrodes)[^/]+"), "extracellular_ephys/{group}"),
    (re.compile(r"devices/[^/]+"), "devices/{device}"),
    (re.compile(r"optogenetics/[^/]+"), "optogenetics/{site}"),
)


@dataclass(frozen=True)
class RawField:
    path: str  # the dataset's path in the file, with {group}, {device} or {site} for a name
    matlab_class: str  # the HDF5 type, kept under the card's field name for the dictionary
    files: int  # how many files contain the field
    size: str  # its shape in the example file
    example: str
    example_file: str
    values: str  # the distinct values over every file, for scalars and text columns


def _field_path(name: str) -> str:
    for pattern, repl in VARIABLE:
        name = pattern.sub(repl, name)
    return name


def _type_of(node: h5py.Dataset) -> str:
    if node.dtype.kind == "O":
        return "reference" if h5py.check_dtype(ref=node.dtype) else "text"
    if node.dtype.kind == "S":
        return "text"
    return str(node.dtype)


def _shown(value: Any) -> str:
    text = _text(value) if not isinstance(value, float) else f"{value:g}"
    return text if len(text) <= 60 else text[:57] + "..."


def _read_for_card(node: h5py.Dataset, path: str, plain: npt.NDArray[np.int64]) -> list[Any] | None:
    """The values the card may show: none for an unread dataset or a reference, a blinded column
    at the plain rows alone, and otherwise a scalar or a one-dimensional column."""
    if path in UNREAD or _type_of(node) == "reference" or node.ndim > 1:
        return None
    if path in BLINDED_COLUMNS:
        return [_text(v) for v in node[plain]] if plain.size else []
    if node.ndim == 0:
        return [node[()]]
    if _type_of(node) != "text":
        return [node[0]] if node.shape[0] else []
    return list(node[()])


def raw_fields(
    relatives: list[str], *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> list[RawField]:
    """Every dataset of the session files, outside the NWB schema copies, with its type, shape
    and an example from the first file holding it, and the distinct values of scalars and of
    text columns over every file, at most 6 shown. A blinded trial's outcome or early lick is
    never read, nor any event time (FK2)."""
    require_verified(relatives, manifest_path=manifest_path, raw_root=raw_root)
    first: dict[str, tuple[str, str, str, str]] = {}
    files: dict[str, int] = {}
    seen: dict[str, set[str] | None] = {}
    for relative in relatives:
        with h5py.File(raw_root / relative, "r") as f:
            types = _column(f, "intervals/trials/trial_type_name")
            plain = np.flatnonzero(np.isin(types, PLAIN))
            found: dict[str, h5py.Dataset] = {}

            def visit(name: str, node: Any, found: dict[str, h5py.Dataset] = found) -> None:
                if isinstance(node, h5py.Dataset) and not name.startswith("specifications"):
                    found.setdefault(_field_path(name), node)

            f.visititems(visit)
            for path, node in found.items():
                files[path] = files.get(path, 0) + 1
                values = _read_for_card(node, path, plain)
                if path not in first:
                    if path in UNREAD:
                        example = "not shown, since a lick's time is among them (FK2)"
                    elif values is None:
                        example = f"{_type_of(node)} of shape {node.shape}"
                    else:
                        example = _shown(values[0]) if values else "none read"
                    size = " x ".join(str(n) for n in node.shape) or "1"
                    first[path] = (_type_of(node), size, example, relative)
                bucket = seen.setdefault(path, set())
                if bucket is None:
                    continue
                if values is None or (node.ndim and _type_of(node) != "text"):
                    seen[path] = None
                    continue
                bucket.update(_shown(v) for v in values)
                if len(bucket) > 6:
                    seen[path] = None if len(bucket) > 200 else bucket
    out = []
    for path, (cls, size, example, where) in sorted(first.items()):
        bucket = seen.get(path)
        quoted = sorted(f'"{v}"' if "," in v else v for v in bucket or ())
        shown = (
            ""
            if bucket is None
            else (", ".join(quoted) if len(quoted) <= 6 else "more than 6 distinct values")
        )
        out.append(RawField(path, cls, files[path], size, example, where, shown))
    return out


def first_lick_latencies(f: h5py.File, trials: Trials) -> npt.NDArray[np.float64]:
    """Each plain trial's first lick after its go cue, in seconds from the go cue, on the plain
    trials that responded, correct, incorrect or with an early lick, and NaN on every other
    trial, blinded ones included. The one exception to FK2's no lick event, ruled for plain
    trials alone (D-174): the file stores every lick in one time-ordered block of LabeledEvents,
    not beside its trial, so the block's timestamps are read and, as CH2 drops silenced trials'
    outcome rows, each responded plain trial's first lick inside its own window is kept and
    every other lick dropped at once, before any other step. No blinded trial's lick is kept,
    counted or used."""
    events = f["acquisition/LabeledEvents"]
    labels = [_text(x) for x in events["data"].attrs["labels"]]
    codes = events["data"][()]
    rows = np.flatnonzero(np.isin(codes, [labels.index("right lick"), labels.index("left lick")]))
    licks = np.sort(np.asarray(events["timestamps"][rows], dtype=float))
    out = np.full(trials.start.size, np.nan)
    responded = ("correct", "incorrect", "early_lick")
    for row in range(trials.start.size):
        if trials.blinded[row] or trials.outcomes[row][0] not in responded:
            continue
        go = float(trials.start[row] + trials.timing["t_go"][row])
        k = int(np.searchsorted(licks, go, side="left"))
        if k < licks.size and licks[k] <= trials.stop[row]:
            out[row] = float(licks[k] - go)
    del licks  # every lick but the plain trials' first ones is dropped here
    return out
