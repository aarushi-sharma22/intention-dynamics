"""Chen et al. 2021, CRCNS alm-7 from Zenodo 6713616 -> the common trial format (#136).

Each session is a MATLAB 7.3 file, HDF5 underneath, read with h5py: ``data_structure_<session>.mat``
holds one struct ``obj`` in the alm-3 layout that Li 2016's CRCNS loader reads, and
``meta_data_<session>.mat`` the session's metadata. The loader follows ``li2016``'s CRCNS
decisions C2 to C10 wherever the layout is the same, and its own decisions are listed in
``DECISIONS``, each with a ledger entry in docs/bio/traps.md.

Chen is the held-out data of the next preregistration, so the loader blinds it now (Aarushi's
ruling of 22 October, #136): every silenced trial's ``outcome`` and ``lick_side_actual`` are
written ``locked`` into the processed files, and only the raw files keep them. The outcome rows
of a silenced trial are dropped as the file is read, before any other step sees them, and its
instructed side is read from the rows' sides alone.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from functools import lru_cache
from pathlib import Path, PurePosixPath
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
from intention.bio.data.li2016 import (
    CODE_LINE,
    DERIVED_SOURCES,
    INFERRED_SOURCES,
    OUTCOME_ROWS,
    derive_light,
    opsin_status,
)
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REPO_ROOT,
    load_manifest,
    require_verified,
)

DATASET = "chen2021"
LOADER_VERSION = "1"
LOCKED = "locked"
SESSION_FILE = re.compile(r"(?:^|/)data_structure_((BAYLORGC\d+)_(\d{4})_(\d{2})_(\d{2}))\.mat$")

DECISIONS = (
    "CH1. The session comes from Zenodo 6713616's data_structure file and its meta_data "
    "file, MATLAB 7.3 files read with h5py (T-C14).",
    "CH2. Blinding. A trial is silenced when its PhotostimulationType is not 0, NaN "
    "included, or its StimTrials row is set. Its outcome rows are dropped as the file is read, "
    "its outcome and lick_side_actual are locked, and its instructed side is the side of the "
    "rows it sits in, right for HitR, ErrR or NoLickR and left for HitL, ErrL or NoLickL "
    "(Aarushi, 22 October, #136).",
    "CH3. An undisturbed trial's outcome, instructed side and actual side follow li2016's C2. "
    "performing is yes or no from GoodTrials.",
    "CH4. t_sample_start is PoleInTime and t_delay_start PoleOutTime, in seconds from the "
    "trial start. t_go is the first column of CueTime, which is NaN exactly where the pole "
    "times are, while the second column is set on every trial and equals the first wherever "
    "the first is set (T-C15). NaN timings get reason not_stored.",
    "CH5. The site comes from the code's line in the file's own description: left ALM is "
    "alm_left, right ALM alm_right, and both is alm_both. A code the description lists only "
    "as NaN and others is kept with perturbation_site other and perturbation_label_raw "
    "holding the code, and rule CE6 excludes it.",
    "CH6. The *_derived fields come from the laser_power channel of EphusVars by rule C6 with "
    "Li's thresholds, as li2016's C6. perturbation_power is NaN with reason no_power_token.",
    "CH7. Units keep the file's order. channel is the per-spike channel that holds most of "
    "the unit's spikes, depth_um the unit's depth, hemisphere the first word of the unit's own "
    "field, which reads left ALM or right ALM, quality "
    "the manual_quality_score as text, and cell_type the file's cellType.",
    "CH8. Spike times follow li2016's C8: eventTimes less the trialStartTimes of eventTrials, "
    "every spike kept except those whose eventTrials names no trial in trialIds, counted in "
    "the notes (T-C08).",
    "CH9. units_recording follows li2016's C10 (D-72).",
    "CH10. opsin_status comes from animalGeneModification in the session's metadata, as "
    "li2016's C9. surgery is the metadata's surgicalManipulation where it has one, and none "
    "where it has no such field.",
)
UNIT_SIDE = {"left": "left", "right": "right", "l": "left", "r": "right"}


class ChenError(ValueError):
    """A Chen file breaks an expectation the loader relies on."""


@dataclass(frozen=True)
class ChenFile:
    relative: str
    session_id: str
    subject_id: str
    session_date: date


def describe(relative: str) -> ChenFile:
    match = SESSION_FILE.search(relative)
    if match is None:
        raise ChenError(f"{relative}: not a data_structure file")
    sid, subject, y, m, d = match.groups()
    return ChenFile(relative, sid, subject, date(int(y), int(m), int(d)))


def session_files(raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH) -> list[str]:
    """The manifest paths of every Chen session file, loose or extracted from a zip."""
    files = load_manifest(manifest_path).dataset_files(DATASET)
    return sorted(p for p in files if SESSION_FILE.search(p) and not p.endswith(".zip"))


def source_paths(relative: str) -> list[str]:
    return [relative, meta_path(relative)]


def meta_path(relative: str, manifest_path: Path = MANIFEST_PATH) -> str:
    """The metadata file of a session, found by name among the manifest's Chen files. A
    session file extracted from a zip has its metadata beside it, while the 18 loose session
    files have theirs in datafiles_6_of_8/ (T-C01)."""
    name = f"meta_data_{describe(relative).session_id}.mat"
    found = [p for p in _chen_files(manifest_path) if PurePosixPath(p).name == name]
    if len(found) != 1:
        raise ChenError(f"{relative}: {len(found)} metadata files named {name}")
    return found[0]


@lru_cache(maxsize=4)
def _chen_files(manifest_path: Path) -> tuple[str, ...]:
    return tuple(load_manifest(manifest_path).dataset_files(DATASET))


# --- reading HDF5 -------------------------------------------------------------------------


def text(f: h5py.File, node: Any) -> Any:
    """A MATLAB char array as a str, a cell of them as a list, anything else as an array."""
    value = np.asarray(node[()])
    if value.dtype == object:
        return [text(f, f[ref]) for ref in value.ravel()]
    if node.attrs.get("MATLAB_empty", 0):
        return ""
    if node.attrs.get("MATLAB_class", b"") == b"char":
        return "".join(map(chr, value.ravel())) if value.dtype.kind == "u" else ""
    return value


def hash_values(f: h5py.File, group: Any) -> dict[str, Any]:
    """An alm-3 hash, its keyNames -> the nodes its value cell points to."""
    keys = text(f, group["keyNames"])
    refs = np.asarray(group["value"][()]).ravel()
    return {str(k): f[r] for k, r in zip(keys, refs, strict=True)}


def hash_descr(f: h5py.File, group: Any) -> dict[str, Any]:
    keys = text(f, group["keyNames"])
    return dict(zip([str(k) for k in keys], text(f, group["descr"]), strict=True))


def parse_codes(descr: Any) -> dict[int, tuple[str, str]]:
    """``PhotostimulationType`` description lines -> code -> (site, the line verbatim), by CH5.
    Chen's lines read "left ALM", "right ALM" and "both left and right ALM", where Li's read
    "Left ALM", "Right ALM" and "Bilateral". Code 0 and the "NaN and others" line are skipped."""
    out: dict[int, tuple[str, str]] = {}
    for raw in np.atleast_1d(descr):
        line = str(raw).strip()
        match = CODE_LINE.match(line)
        if match is None or int(match.group(1)) == 0:
            continue
        what = match.group(2).lower()
        site = (
            "alm_both" if "both left and right alm" in what else "alm_right" if "right alm" in what
            else "alm_left" if "left alm" in what else what
        )  # fmt: skip
        out[int(match.group(1))] = (site, line)
    return out


def read_meta(f: h5py.File) -> dict[str, Any]:
    """The metadata the sidecar and the card read: the genotype, surgery, task code and the
    photostimulation location as the file states them."""
    m = f["meta_data"]
    genotype = " x ".join(str(g) for g in np.atleast_1d(text(f, m["animalGeneModification"])))
    surgery = _first(text(f, m["surgicalManipulation"])) if "surgicalManipulation" in m else ""
    location = (
        [str(x) for x in np.atleast_1d(text(f, m["photostim"]["photostimLocation"]))]
        if "photostim" in m and "photostimLocation" in m["photostim"]
        else []
    )
    return {
        "genotype": genotype,
        "opsin_status": opsin_status(genotype, "the Zenodo metadata"),
        "surgery": surgery.lower() if surgery else "none",
        "animal": _first(text(f, m["animalID"])),
        "photostim_location": location,
    }


def task_of(f: h5py.File) -> str:
    return str(text(f, f["obj"]["task"]))


@dataclass(frozen=True)
class Trials:
    """One session's trials as read, the silenced trials' outcome rows already dropped."""

    ids: npt.NDArray[np.int64]
    starts: npt.NDArray[np.float64]
    code: npt.NDArray[np.float64]
    stim_row: npt.NDArray[np.bool_]
    silenced: npt.NDArray[np.bool_]
    performing: npt.NDArray[np.bool_]
    timing: dict[str, npt.NDArray[np.float64]]
    outcomes: list[tuple[str, str, str]]
    codes: dict[int, tuple[str, str]]
    cue_second: npt.NDArray[np.float64]


def _trial_rows(f: h5py.File) -> tuple[npt.NDArray[np.int64], list[str], npt.NDArray[np.bool_]]:
    """The trial ids, the names of trialTypeMat's rows and the rows, one column a trial, as
    stored, outcome rows included. Only this module uses it, which a test checks."""
    obj = f["obj"]
    ids = np.asarray(obj["trialIds"][()]).ravel().astype(np.int64)
    n = ids.size
    names = [str(x) for x in text(f, obj["trialTypeStr"])]
    rows = np.asarray(obj["trialTypeMat"][()]).astype(bool)
    rows = rows.T if rows.shape == (n, len(names)) else rows  # h5py reads MATLAB's transpose
    if rows.shape != (len(names), n):
        raise ChenError(f"trialTypeMat is {rows.shape}, not {len(names)} x {n}")
    return ids, names, rows


def read_trials(f: h5py.File) -> Trials:
    """The trials of one open session, blinded by CH2 as they are read."""
    obj = f["obj"]
    props = hash_values(f, obj["trialPropertiesHash"])
    descr = hash_descr(f, obj["trialPropertiesHash"])
    ids, names, rows = _trial_rows(f)
    n = ids.size
    code = np.asarray(props["PhotostimulationType"][()], dtype=float).ravel()
    stim_row = rows[names.index("StimTrials")] if "StimTrials" in names else np.zeros(n, bool)
    silenced = (code != 0) | stim_row  # NaN != 0, so a NaN code counts as silenced
    outcomes = _outcomes(names, rows, silenced)
    del rows  # nothing past this point holds a silenced trial's outcome rows
    cue = np.asarray(props["CueTime"][()], dtype=float)
    cue = cue if cue.shape[0] == 2 else cue.T
    timing = {
        "t_sample_start": np.asarray(props["PoleInTime"][()], dtype=float).ravel(),
        "t_delay_start": np.asarray(props["PoleOutTime"][()], dtype=float).ravel(),
        "t_go": cue[0].ravel(),
    }
    return Trials(
        ids=ids,
        starts=np.asarray(obj["trialStartTimes"][()], dtype=float).ravel(),
        code=code,
        stim_row=stim_row,
        silenced=silenced,
        performing=np.asarray(props["GoodTrials"][()], dtype=float).ravel() == 1,
        timing=timing,
        outcomes=outcomes,
        codes=parse_codes(descr["PhotostimulationType"]),
        cue_second=cue[1].ravel(),
    )


def _outcomes(
    names: list[str], rows: npt.NDArray[np.bool_], silenced: npt.NDArray[np.bool_]
) -> list[tuple[str, str, str]]:
    """(outcome, instructed side, actual side) per trial: li2016's C2 for an undisturbed trial,
    and for a silenced trial its instructed side alone with both outcome fields locked (CH2)."""
    early = (
        rows[names.index("LickEarly")] if "LickEarly" in names else np.zeros(rows.shape[1], bool)
    )
    out = []
    for i in range(rows.shape[1]):
        hits = [OUTCOME_ROWS[nm] for nm, row in zip(names, rows, strict=True)
                if nm in OUTCOME_ROWS and row[i]]  # fmt: skip
        if len(hits) > 1:
            raise ChenError(f"trial {i + 1}: {len(hits)} outcome rows (CH3)")
        side = hits[0][1] if hits else "unknown"
        if silenced[i]:
            out.append((LOCKED, side, LOCKED))
            continue
        if not hits:
            out.append(("unknown", "unknown", "unknown"))
            continue
        outcome = hits[0][0]
        other = "left" if side == "right" else "right"
        actual = {"correct": side, "incorrect": other, "no_response": "none"}[outcome]
        if early[i] and outcome in ("correct", "incorrect"):
            outcome = "early_lick"
        out.append((outcome, side, actual))
    return out


def read_trace(
    f: h5py.File, ids: npt.NDArray[np.int64], starts: npt.NDArray[np.float64]
) -> dict[str, Any]:
    """The EphusVars series: its field names, channel names and shapes, and per trial the
    laser_power samples with their times from the trial start."""
    obj = f["obj"]
    ref = np.asarray(obj["timeSeriesArrayHash"]["value"][()]).ravel()[0]
    series = f[ref]
    names = [str(x) for x in text(f, series["idStr"])]
    time = np.asarray(series["time"][()], dtype=float)  # samples x trials
    trial = np.asarray(series["trial"][()], dtype=float)
    values = np.asarray(series["valueMatrix"][()], dtype=float)  # channels stacked x trials
    per = time.shape[0]
    if values.shape[0] != per * len(names):
        raise ChenError(f"valueMatrix holds {values.shape[0]} rows for {len(names)} channels "
                        f"of {per} samples")  # fmt: skip
    power = values[names.index("laser_power") * per : (names.index("laser_power") + 1) * per]
    out = {}
    start_of = dict(zip(ids.tolist(), starts.tolist(), strict=True))
    for col in range(time.shape[1]):
        tid = trial[:, col]
        tid = tid[np.isfinite(tid)]
        if tid.size == 0:
            continue
        t = int(tid[0])
        if t not in start_of:
            continue
        keep = np.isfinite(time[:, col])
        out[t] = (time[keep, col] - start_of[t], power[keep, col])
    return {
        "fields": sorted(series.keys()),
        "channels": names,
        "channels_detailed": [str(x) for x in text(f, series["idStrDetailed"])],
        "shape": {k: list(series[k].shape) for k in ("time", "trial", "valueMatrix")},
        "by_trial": out,
    }


def read_units(
    f: h5py.File, ids: npt.NDArray[np.int64], starts: npt.NDArray[np.float64], session_id: str
) -> tuple[dict[str, list[Any]], tuple[npt.NDArray[Any], ...], list[str]]:
    """The units table columns, the three spike arrays and the notes, by CH7 and CH8."""
    obj = f["obj"]
    start_of = dict(zip(ids.tolist(), starts.tolist(), strict=True))
    cols: dict[str, list[Any]] = {name: [] for name in UNIT_FIELDS}
    idx, trial_ids, times = [], [], []
    mixed = stray = dropped = waveform_mismatch = 0
    for k, ref in enumerate(np.asarray(obj["eventSeriesHash"]["value"][()]).ravel()):
        unit = f[ref]
        channel = np.asarray(unit["channel"][()]).ravel()
        values, counts = np.unique(channel, return_counts=True)
        if values.size > 1:
            mixed += 1
            stray += int(counts.sum() - counts.max())
        spike_t = np.asarray(unit["eventTimes"][()], dtype=np.float64).ravel()
        spike_tr = np.asarray(unit["eventTrials"][()], dtype=np.float64).ravel().astype(np.int64)
        if spike_t.size != spike_tr.size:
            raise ChenError(f"{session_id}: unit {k + 1} has {spike_t.size} spike times and "
                            f"{spike_tr.size} spike trials (CH8)")  # fmt: skip
        waveform_mismatch += int(np.asarray(unit["waveforms"]).shape[-1] != spike_t.size)
        known = np.isin(spike_tr, ids)
        dropped += int((~known).sum())
        spike_t, spike_tr = spike_t[known], spike_tr[known]
        side = _first(text(f, unit["hemisphere"])).strip().lower()
        cell = _first(text(f, unit["cellType"])) or "unclassified"
        cols["unit_id"].append(f"{session_id}_u{k + 1:03d}")
        cols["channel"].append(int(values[np.argmax(counts)]))
        cols["depth_um"].append(float(np.asarray(unit["depth"][()]).ravel()[0]))
        cols["hemisphere"].append(UNIT_SIDE.get(side.split(" ")[0], "unknown"))
        score = float(np.asarray(unit["manual_quality_score"][()]).ravel()[0])
        cols["quality"].append(f"manual_quality_score {score:g}")
        cols["cell_type"].append(cell)
        idx.append(np.full(spike_t.size, k, dtype=np.int64))
        trial_ids.append(spike_tr)
        times.append(spike_t - np.array([start_of[t] for t in spike_tr.tolist()]))
    spikes = (
        np.concatenate(idx) if idx else np.empty(0, np.int64),
        np.concatenate(trial_ids) if trial_ids else np.empty(0, np.int64),
        np.concatenate(times) if times else np.empty(0, np.float64),
    )
    notes = [
        f"{mixed} units have spikes on more than one channel, {stray} spikes in all off their "
        "main channel (CH7).",
        f"{dropped} spikes name a trial that trialIds does not hold and are not stored (CH8).",
        f"{waveform_mismatch} units hold a different number of waveforms than spikes (T-C16).",
    ]
    return cols, spikes, notes


def _first(value: Any) -> str:
    """A text field that may come as one string, a cell of one, or an empty."""
    if isinstance(value, list):
        return _first(value[0]) if value else ""
    if isinstance(value, np.ndarray):
        return "" if value.size == 0 else str(value.ravel()[0])
    return str(value or "")


class _Reasons:
    def __init__(self) -> None:
        self.cols: dict[str, list[Any]] = {name: [] for name in NAN_REASON_FIELDS}

    def nan(self, trial: int, name: str, reason: str) -> float:
        self.cols["trial_id"].append(trial)
        self.cols["field"].append(name)
        self.cols["reason"].append(reason)
        return float("nan")


def _derived_row(trial: int, light: tuple[float, ...] | str, why: _Reasons) -> dict[str, float]:
    """The *_derived fields of one silenced trial, as li2016's C6."""
    out: dict[str, float] = {}
    for k, name in enumerate(DERIVED_FIELDS):
        if isinstance(light, str):
            out[name] = why.nan(trial, name, light)
        elif np.isnan(light[k]):
            reason = "trace_ends_before_off" if np.isnan(light[1]) else "no_modulation"
            out[name] = why.nan(trial, name, reason)
        else:
            out[name] = float(light[k])
    return out


def trial_columns(trials: Trials, trace: dict[int, Any]) -> tuple[dict[str, list[Any]], _Reasons]:
    """The trials table columns and their NaN reasons, by CH2 to CH6."""
    cols: dict[str, list[Any]] = {name: [] for name in TRIAL_FIELDS}
    why = _Reasons()
    for i, trial in enumerate(trials.ids.tolist()):
        outcome, side, actual = trials.outcomes[i]
        row: dict[str, Any] = {
            "trial_id": trial, "lick_side_instructed": side, "lick_side_actual": actual,
            "outcome": outcome, "performing": "yes" if trials.performing[i] else "no",
        }  # fmt: skip
        for name, arr in trials.timing.items():
            row[name] = why.nan(trial, name, "not_stored") if np.isnan(arr[i]) else float(arr[i])
        if np.isnan(row["t_go"]) or np.isnan(row["t_delay_start"]):
            row["delay_length_s"] = why.nan(trial, "delay_length_s", "not_stored")
        else:
            row["delay_length_s"] = row["t_go"] - row["t_delay_start"]
        c = trials.code[i]
        if not trials.silenced[i]:
            absent = ("perturbation_onset_s", "perturbation_offset_s", *INFERRED_FIELDS,
                      "perturbation_power", *DERIVED_FIELDS)  # fmt: skip
            row.update({name: why.nan(trial, name, "not_perturbed") for name in absent})
            row.update(
                perturbed=False, perturbation_site=NO_PERTURBATION, perturbation_label_raw=""
            )
        else:
            known = np.isfinite(c) and int(c) in trials.codes
            site, line = trials.codes[int(c)] if known else ("other", f"PhotostimulationType {c:g}")
            row.update(perturbed=True, perturbation_site=site, perturbation_label_raw=line)
            row["perturbation_onset_s"] = why.nan(trial, "perturbation_onset_s", "not_stored")
            row["perturbation_offset_s"] = why.nan(trial, "perturbation_offset_s", "not_stored")
            row.update({name: why.nan(trial, name, "derived_instead") for name in INFERRED_FIELDS})
            row["perturbation_power"] = why.nan(trial, "perturbation_power", "no_power_token")
            light = derive_light(*trace.get(trial, (np.empty(0), np.empty(0))))
            row.update(_derived_row(trial, light, why))
        for name in TRIAL_FIELDS:
            if name != "units_recording":  # filled from the spikes once they are read
                cols[name].append(row[name])
    return cols, why


def _declared_rows(
    f: h5py.File, wanted: Iterable[int]
) -> tuple[npt.NDArray[np.int64], list[str], npt.NDArray[np.bool_]]:
    """The ids of the declared trials, the names of trialTypeMat's rows and the declared trials'
    columns alone, read from the file by those columns (D-397): no other trial's column is
    returned. Only this module uses it, which a test checks."""
    obj = f["obj"]
    ids = np.asarray(obj["trialIds"][()]).ravel().astype(np.int64)
    n = ids.size
    names = [str(x) for x in text(f, obj["trialTypeStr"])]
    keep = sorted({int(t) for t in wanted})
    cols = np.flatnonzero(np.isin(ids, keep))
    if cols.size != len(keep) or sorted(ids[cols].tolist()) != keep:
        raise ChenError(f"{len(keep)} trial ids declared, {cols.size} columns found for them")
    stored = obj["trialTypeMat"]
    if stored.shape == (n, len(names)):  # h5py reads MATLAB's transpose, as in _trial_rows
        rows = np.asarray(stored[cols, :]).astype(bool).T
    elif stored.shape == (len(names), n):
        rows = np.asarray(stored[:, cols]).astype(bool)
    else:
        raise ChenError(f"trialTypeMat is {stored.shape}, not {len(names)} x {n}")
    return ids[cols], names, rows


def _outcomes_of(
    ids: npt.NDArray[np.int64],
    names: list[str],
    rows: npt.NDArray[np.bool_],
    wanted: Iterable[int],
) -> dict[int, tuple[str, str]]:
    """Each wanted trial id -> its ``outcome`` and ``lick_side_actual`` by li2016's C2, CH2's
    blinding not applied. It decodes the columns it is given, and refuses before decoding any
    unless they are the wanted trials exactly, one column each (D-397). Only this module uses
    it, which a test checks."""
    keep = sorted({int(t) for t in wanted})
    if rows.shape[1] != ids.size or sorted(ids.tolist()) != keep:
        raise ChenError(f"{rows.shape[1]} trials given to decode, {len(keep)} declared (D-397)")
    unblinded = _outcomes(names, rows, np.zeros(ids.size, dtype=bool))
    if len(unblinded) != len(keep):
        raise ChenError(f"{len(unblinded)} trials decoded, {len(keep)} declared (D-397)")
    return {
        int(t): (outcome, actual)
        for t, (outcome, _, actual) in zip(ids.tolist(), unblinded, strict=True)
    }


def _unblinded_outcomes(
    relative: str,
    trial_ids: Iterable[int],
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
) -> dict[int, tuple[str, str]]:
    """The one exception to CH2, for the v2 held-out lock (D-157): the outcome and
    lick_side_actual of each of ``trial_ids``, read from the verified raw session file named by
    its manifest path, at those trials' columns alone (D-397). The checksum check reads the raw
    bytes and decodes nothing. Only ``intention.bio.data.lock.listed_outcomes`` calls it, with
    a protocol's declared trials, which a test checks. It is not called on real data before
    scoring."""
    paths = source_paths(relative)
    require_verified(paths, manifest_path=manifest_path, raw_root=raw_root)
    wanted = sorted({int(t) for t in trial_ids})
    with h5py.File(raw_root / relative, "r") as f:
        ids, names, rows = _declared_rows(f, wanted)
    return _outcomes_of(ids, names, rows, wanted)


def load_session(
    relative: str,
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
    repo: Path = REPO_ROOT,
) -> Session:
    """Verify one Chen session file and its metadata file, then convert the session, blinded
    by CH2. Takes the session file's manifest path. Returns a valid Session."""
    paths = source_paths(relative)
    require_verified(paths, manifest_path=manifest_path, raw_root=raw_root)
    info = describe(relative)
    with h5py.File(raw_root / relative, "r") as f:
        trials = read_trials(f)
        trace = read_trace(f, trials.ids, trials.starts)
        unit_cols, spikes, unit_notes = read_units(f, trials.ids, trials.starts, info.session_id)
        task = task_of(f)
    with h5py.File(raw_root / paths[1], "r") as f:
        meta = read_meta(f)
    cols, why = trial_columns(trials, trace["by_trial"])
    cols["units_recording"] = units_recording(
        np.asarray(cols["trial_id"]), spikes[0], spikes[1], len(unit_cols["unit_id"])
    ).tolist()
    manifest = load_manifest(manifest_path)
    sidecar = Sidecar(
        dataset=DATASET,
        session_id=info.session_id,
        subject_id=info.subject_id,
        session_date=info.session_date.isoformat(),
        opsin_status=meta["opsin_status"],
        surgery=meta["surgery"],
        source_files=tuple(SourceFile(path=p, sha256=manifest.files[p].sha256) for p in paths),
        loader_version=LOADER_VERSION,
        git_commit=git_commit(repo),
        created_at=datetime.now(tz=UTC),
        notes=" ".join((*DECISIONS, f"Task: {task}.", *unit_notes)),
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


def audit_info(relative: str, *, raw_root: Path = RAW_ROOT) -> dict[str, Any]:
    """What the audit reads from the raw files beside the processed session: the task, the
    metadata, the EphusVars fields and their shapes, how many trials' StimTrials row disagrees
    with their code, and how often CueTime's two columns differ where the first is set. It
    reads no outcome row."""
    with h5py.File(raw_root / relative, "r") as f:
        obj = f["obj"]
        props = hash_values(f, obj["trialPropertiesHash"])
        code = np.asarray(props["PhotostimulationType"][()], dtype=float).ravel()
        names = [str(x) for x in text(f, obj["trialTypeStr"])]
        stim_col = np.asarray(obj["trialTypeMat"][()])
        stim_col = stim_col.T if stim_col.shape[0] != len(names) else stim_col
        stim = stim_col[names.index("StimTrials")].astype(bool)
        del stim_col
        cue = np.asarray(props["CueTime"][()], dtype=float)
        cue = cue if cue.shape[0] == 2 else cue.T
        ref = np.asarray(obj["timeSeriesArrayHash"]["value"][()]).ravel()[0]
        series = f[ref]
        first_time = np.asarray(series["time"][:, 0], dtype=float)
        step = np.diff(first_time[np.isfinite(first_time)])
        mismatched = []
        for k, uref in enumerate(np.asarray(obj["eventSeriesHash"]["value"][()]).ravel()):
            unit = f[uref]
            n_spikes = int(np.asarray(unit["eventTimes"]).size)
            n_waves = int(unit["waveforms"].shape[-1])
            if n_waves != n_spikes:
                mismatched.append({"unit": k + 1, "waveforms": n_waves, "spikes": n_spikes})
        out = {
            "task": task_of(f),
            "waveform_mismatch": mismatched,
            "trace_fields": {k: list(series[k].shape) for k in series},
            "trace_channels": [str(x) for x in text(f, series["idStr"])],
            "trace_channels_detailed": [str(x) for x in text(f, series["idStrDetailed"])],
            "trace_sample_s": float(np.median(step)) if step.size else float("nan"),
            "stim_row_disagrees": int(np.sum(stim != (np.nan_to_num(code, nan=-1) > 0))),
            "cue_columns_differ": int(np.sum(np.isfinite(cue[0]) & (cue[0] != cue[1]))),
            "cue_first_nan": int(np.sum(~np.isfinite(cue[0]))),
        }
    with h5py.File(raw_root / meta_path(relative), "r") as f:
        out["meta"] = read_meta(f)
    return out


#: The exclusion rules, drafted from Li's E5 to E8 and approved by Aarushi as drafted (D-137).
#: They apply when an analysis set is built and never to the files.
ANALYSIS_EXCLUSIONS: dict[str, tuple[str, str]] = {
    "CE5": ("D-137", "non-performing trials, GoodTrials 0 (T-C10)"),
    "CE6": ("D-137", "a PhotostimulationType the description lists only as NaN and others (T-C04)"),
    "CE7": ("D-137", "performing silenced trials with no light measured in the trace"),
    "CE8": ("D-137", "silenced trials whose trace ends before the light is off"),
}
SESSION_EXCLUSIONS: dict[str, tuple[str, str]] = {}


def analysis_exclusions(session: Session) -> dict[str, npt.NDArray[np.bool_]]:
    """Each rule in ``ANALYSIS_EXCLUSIONS`` -> the trials it excludes from analysis sets."""
    drafts = draft_exclusions(session)
    return {k: drafts[k] for k in ANALYSIS_EXCLUSIONS}


def session_exclusions(session: Session) -> dict[str, bool]:
    """Each rule in ``SESSION_EXCLUSIONS`` -> whether it excludes the whole session."""
    return {}


#: The rules as drafted from Li's E5 to E8, which D-137 approved unchanged (#136).
DRAFT_RULES = (
    ("CE5", "E5", "non-performing trials, GoodTrials 0"),
    ("CE6", "E6", "a PhotostimulationType the description lists only as NaN and others"),
    ("CE7", "E7", "performing silenced trials with no light measured in the trace"),
    ("CE8", "E8", "silenced trials whose trace ends before the light is off"),
)


def draft_exclusions(session: Session) -> dict[str, npt.NDArray[np.bool_]]:
    """Each rule -> the trials it excludes."""
    t = session.trials
    perturbed = t["perturbed"].astype(bool)
    no_light = (
        perturbed & (t["performing"] == "yes") & ~np.isfinite(t["perturbation_onset_s_derived"])
    )
    cut = [
        trial for trial, field, reason in session.nan_reasons.tolist()
        if field == "perturbation_full_power_s_derived" and reason == "trace_ends_before_off"
    ]  # fmt: skip
    return {
        "CE5": t["performing"] == "no",
        "CE6": perturbed & (t["perturbation_site"] == "other"),
        "CE7": no_light,
        "CE8": np.isin(t["trial_id"], cut),
    }


def site_readable(session: Session) -> npt.NDArray[np.bool_]:
    """Whether each silenced trial's site names its hemisphere, left, right or both, which the
    next preregistration reads after unilateral silencing."""
    t = session.trials
    return t["perturbed"].astype(bool) & np.isin(
        t["perturbation_site"], ["alm_left", "alm_right", "alm_both"]
    )


# --- describing the raw files (for the data card) -------------------------------------------


@dataclass(frozen=True)
class RawField:
    path: str  # e.g. "obj.trialPropertiesHash.value", with {} marking a cell element
    matlab_class: str  # double, char, logical, cell, struct, integer
    files: int  # how many files contain the field
    size: str  # MATLAB size in the example file
    example: str
    example_file: str
    values: str  # the distinct values over every file, for short one-element fields


def _class_of(node: Any) -> str:
    if isinstance(node, h5py.Group):
        return "struct"
    cls = node.attrs.get("MATLAB_class", b"").decode()
    return {"uint8": "integer", "uint16": "integer", "uint64": "integer"}.get(cls, cls or "double")


def _size_of(node: Any) -> str:
    if isinstance(node, h5py.Group):
        return "1 x 1"
    if node.attrs.get("MATLAB_empty", 0):
        return "0 x 0"
    return " x ".join(str(d) for d in reversed(node.shape))  # h5py reads MATLAB's transpose


#: Fields whose example would show a trial's outcome, which a silenced trial's must not (CH2).
BLINDED_FIELDS = frozenset({"/obj/trialTypeMat"})


def _example(f: h5py.File, node: Any) -> tuple[str, str | None]:
    """A short example of the node and, for a one-element value, its text."""
    if isinstance(node, h5py.Group):
        return "(struct)", None
    if node.name in BLINDED_FIELDS:
        return "(not shown, it holds outcomes, CH2)", None
    return _value_example(f, node)


def _value_example(f: h5py.File, node: Any) -> tuple[str, str | None]:
    if node.attrs.get("MATLAB_empty", 0):
        return "(empty)", ""
    cls = node.attrs.get("MATLAB_class", b"")
    if cls == b"char":
        value = "".join(map(chr, np.asarray(node[()]).ravel()))
        return (value if len(value) <= 60 else value[:57] + "..."), value
    if cls == b"cell":
        first = f[np.asarray(node[()]).ravel()[0]]
        if isinstance(first, h5py.Group):
            return "(struct)", None
        return _example(f, first)[0], None
    if node.size == 1:
        v = float(np.asarray(node[()]).ravel()[0])
        return f"{v:.6g}", f"{v:.6g}"
    first = np.asarray(node[(0,) * node.ndim]).ravel()[0]
    return f"{float(first):.6g}", None


def _walk_fields(f: h5py.File, prefix: str, node: Any, found: dict[str, list[Any]]) -> None:
    """Every field path under ``node``. A cell whose elements are structs is walked as
    ``prefix{}``, every element visited so that the values seen cover all of them."""
    found.setdefault(prefix, []).append(node)
    if isinstance(node, h5py.Group):
        for name in node:
            _walk_fields(f, f"{prefix}.{name}", node[name], found)
    elif node.attrs.get("MATLAB_class", b"") == b"cell" and node.dtype == object:
        for ref in np.asarray(node[()]).ravel():
            element = f[ref]
            if isinstance(element, h5py.Group):
                _walk_fields(f, f"{prefix}{{}}", element, found)


def raw_fields(
    relatives: list[str], *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> list[RawField]:
    """Every field path of ``obj`` in the session files and of ``meta_data`` in their metadata
    files, with class, size and an example from the first file holding it, and the distinct
    values of short one-element fields over all files (at most 6 shown)."""
    first: dict[str, tuple[str, str, str, str]] = {}
    files: dict[str, int] = {}
    seen: dict[str, set[str] | None] = {}
    for relative in relatives:
        meta_rel = meta_path(relative, manifest_path)
        require_verified([relative, meta_rel], manifest_path=manifest_path, raw_root=raw_root)
        for rel, root in ((relative, "obj"), (meta_rel, "meta_data")):
            found: dict[str, list[Any]] = {}
            with h5py.File(raw_root / rel, "r") as f:
                _walk_fields(f, root, f[root], found)
                for path, nodes in found.items():
                    files[path] = files.get(path, 0) + 1
                    if path not in first:
                        example, _ = _example(f, nodes[0])
                        first[path] = (_class_of(nodes[0]), _size_of(nodes[0]), example, rel)
                    bucket = seen.setdefault(path, set())
                    for node in nodes:
                        if bucket is None:
                            break
                        text = _example(f, node)[1] if isinstance(node, h5py.Dataset) else None
                        if text is None:
                            seen[path] = bucket = None
                        elif len(bucket) <= 6:
                            bucket.add(text)
    out = []
    for path, (cls, size, example, where) in first.items():
        bucket = seen.get(path)
        shown = "" if bucket is None else (
            ", ".join(sorted(bucket)) if len(bucket) <= 6 else "more than 6 distinct values"
        )  # fmt: skip
        out.append(RawField(path, cls, files[path], size, example, where, shown))
    return out
