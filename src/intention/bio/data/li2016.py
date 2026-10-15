"""Li et al. 2016 sessions from DANDI 000011 (NWB 2.1.0 files), read with h5py.

The DANDI files hold no per-trial silencing information (trap T-L02). This module reads
everything else and maps it to the common format's units, trial behaviour, timing and
spikes. The perturbation fields come from the CRCNS alm-3 copy of the same session
(D-53), so a complete processed session waits until that copy has been opened.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt

from intention.bio.data.format import NAN_REASON_FIELDS
from intention.bio.data.registry import MANIFEST_PATH, RAW_ROOT, load_manifest, require_verified

DATASET = "li2016"
SESSION_SUFFIX = "_behavior+ecephys+ogen.nwb"

#: The file's trial outcome -> the common format's outcome (loader decisions L1 and L2).
OUTCOMES: dict[str, str] = {
    "hit": "correct",
    "miss": "incorrect",
    "ignore": "no_response",
    "non-performing": "unknown",
}
#: Trials kept in the processed files but excluded from every analysis set (D-55).
ANALYSIS_EXCLUSIONS: dict[str, tuple[str, str]] = {
    "E5": ("D-55", "non-performing trials, whose outcome is unknown (T-L08)"),
}

DECISIONS = (
    "L1. outcome comes from intervals/trials/outcome: hit is correct, miss is incorrect and "
    "ignore is no_response. A trial whose early_lick reads early has outcome early_lick, "
    "and lick_side_actual still follows hit or miss (trap T-L08).",
    "L2. A non-performing trial has outcome, instructed side and actual side unknown. The "
    "file stores no sample, delay or go event for it, so nothing in the file supports "
    "reading it as no_response (D-55, trap T-L04).",
    "L3. Times are seconds from the trial's start_time. Events and spikes are assigned to "
    "the trial whose start_time to stop_time window holds them. Spikes outside every "
    "window are dropped, and the sidecar notes count them (trap T-L09).",
    "L4. hemisphere comes from the brain_regions entry of each unit's electrode location "
    "(trap T-L07). depth_um is NaN, because posy does not read as a depth (trap T-L11).",
)


class LiError(ValueError):
    """A Li file breaks an assumption the reader depends on."""


@dataclass
class DandiSession:
    """One DANDI session mapped to the common format, without the perturbation fields."""

    session_id: str
    subject_id: str
    session_date: date
    genotype: str
    opsin_status: str
    units: dict[str, list[Any]]
    trials: dict[str, list[Any]]  # behaviour and timing columns only
    nan_reasons: dict[str, list[Any]]
    spike_unit_index: npt.NDArray[np.int64]
    spike_trial_id: npt.NDArray[np.int64]
    spike_time_s: npt.NDArray[np.float64]
    dropped_spikes: int
    notes: list[str] = field(default_factory=list)


def session_files(manifest_path: Path = MANIFEST_PATH) -> list[str]:
    """Manifest paths of the DANDI session files fetched so far, in path order."""
    listed = load_manifest(manifest_path).dataset_files(DATASET)
    return [p for p in listed if p.endswith(SESSION_SUFFIX) and "/crcns/" not in p]


def session_id_of(relative: str) -> str:
    """``li2016/sub-X/sub-X_ses-Y_behavior+ecephys+ogen.nwb`` -> ``sub-X_ses-Y``."""
    return PurePosixPath(relative).name.removesuffix(SESSION_SUFFIX)


def opsin_status(genotype: str) -> str:
    """The opsin named in the NWB subject genotype (D-56), quoting the genotype."""
    for opsin in ("ReaChR", "VGAT-ChR2"):
        if opsin in genotype:
            return f"{opsin} per the NWB subject genotype ({genotype})"
    return f"not determinable: the NWB subject genotype reads {genotype!r}"


def _text(value: Any) -> str:
    return value.decode() if isinstance(value, bytes) else str(value)


def _column(f: h5py.File, path: str) -> list[str]:
    return [_text(v) for v in f[path][()]]


def _hemisphere(location: str) -> str:
    region = str(json.loads(location).get("brain_regions", ""))
    for side in ("left", "right"):
        if region.lower().startswith(side):
            return side
    return "unknown"


def _units(f: h5py.File, session_id: str) -> dict[str, list[Any]]:
    """Units table columns of the common format. Assumes one electrode per unit."""
    electrodes = f["general/extracellular_ephys/electrodes"]
    locations = _column(f, "general/extracellular_ephys/electrodes/location")
    electrode_ids = electrodes["id"][()]
    rows = f["units/electrodes"][()]
    ends = f["units/electrodes_index"][()]
    if np.any(np.diff(np.concatenate([[0], ends])) != 1):
        raise LiError(f"{session_id}: a unit lists more or fewer than one electrode")
    ids = f["units/id"][()]
    quality = _column(f, "units/quality")
    return {
        "unit_id": [f"{session_id}_u{int(i):03d}" for i in ids],
        "channel": [int(electrode_ids[r]) for r in rows],
        "depth_um": [float("nan")] * len(ids),
        "hemisphere": [_hemisphere(locations[r]) for r in rows],
        "quality": [q or "unknown" for q in quality],
    }


def _owner(
    times: npt.NDArray[np.float64], start: npt.NDArray[Any], stop: npt.NDArray[Any]
) -> npt.NDArray[np.int64]:
    """Row of the trial whose window holds each time, or -1. With overlapping windows the
    later-starting trial wins."""
    order = np.argsort(start, kind="stable")
    row = np.searchsorted(start[order], times, side="right") - 1
    found = row >= 0
    owner = np.full(times.shape, -1, dtype=np.int64)
    owner[found] = order[row[found]]
    inside = found & (times <= stop[np.clip(owner, 0, None)])
    owner[~inside] = -1
    return owner


def _trials(f: h5py.File) -> tuple[dict[str, list[Any]], dict[str, list[Any]]]:
    t = f["intervals/trials"]
    start, stop = t["start_time"][()], t["stop_time"][()]
    outcome_raw = _column(f, "intervals/trials/outcome")
    instruction = _column(f, "intervals/trials/trial_instruction")
    early = _column(f, "intervals/trials/early_lick")
    events: dict[str, npt.NDArray[np.float64]] = {}
    for name in ("sample", "delay", "go"):
        stamps = f[f"acquisition/BehavioralEvents/{name}/timestamps"][()]
        owner = _owner(stamps, start, stop)
        if np.any(owner < 0) or len(set(owner.tolist())) != owner.size:
            raise LiError(f"a {name} event lies outside every trial, or two share one trial")
        per_trial = np.full(start.size, np.nan)
        per_trial[owner] = stamps - start[owner]
        events[name] = per_trial
    cols: dict[str, list[Any]] = {k: [] for k in (
        "trial_id", "lick_side_instructed", "lick_side_actual", "outcome",
        "t_sample_start", "t_delay_start", "t_go", "delay_length_s")}  # fmt: skip
    reasons: dict[str, list[Any]] = {k: [] for k in NAN_REASON_FIELDS}

    def value(trial: int, name: str, v: float) -> float:
        if np.isnan(v):
            reasons["trial_id"].append(trial)
            reasons["field"].append(name)
            reasons["reason"].append("not_stored")
        return float(v)

    for i, trial in enumerate(t["id"][()].tolist()):
        if outcome_raw[i] not in OUTCOMES:
            raise LiError(f"trial {trial}: unknown outcome {outcome_raw[i]!r}")
        mapped = OUTCOMES[outcome_raw[i]]
        side = instruction[i] if instruction[i] in ("left", "right") else "unknown"
        other = {"left": "right", "right": "left"}.get(side, "unknown")
        actual = {"correct": side, "incorrect": other, "no_response": "none"}.get(mapped, "unknown")
        if early[i] == "early" and mapped in ("correct", "incorrect"):
            mapped = "early_lick"
        cols["trial_id"].append(int(trial))
        cols["lick_side_instructed"].append(side)
        cols["lick_side_actual"].append(actual)
        cols["outcome"].append(mapped)
        cols["t_sample_start"].append(value(trial, "t_sample_start", events["sample"][i]))
        cols["t_delay_start"].append(value(trial, "t_delay_start", events["delay"][i]))
        cols["t_go"].append(value(trial, "t_go", events["go"][i]))
        cols["delay_length_s"].append(
            value(trial, "delay_length_s", events["go"][i] - events["delay"][i])
        )
    return cols, reasons


def read_dandi(
    relative: str, *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> DandiSession:
    """Verify one DANDI session file against the manifest, then read it.

    Takes the file's manifest path. Returns the session without perturbation fields.
    """
    require_verified([relative], manifest_path=manifest_path, raw_root=raw_root)
    session_id = session_id_of(relative)
    with h5py.File(raw_root / relative, "r") as f:
        genotype = _text(f["general/subject/genotype"][()])
        start_text = _text(f["session_start_time"][()])
        units = _units(f, session_id)
        trials, reasons = _trials(f)
        t = f["intervals/trials"]
        start, stop = t["start_time"][()], t["stop_time"][()]
        times = f["units/spike_times"][()]
        ends = f["units/spike_times_index"][()]
        unit_of = np.repeat(np.arange(ends.size), np.diff(np.concatenate([[0], ends])))
        owner = _owner(times, start, stop)
        kept = owner >= 0
        trial_ids = t["id"][()]
        session = DandiSession(
            session_id=session_id,
            subject_id=_text(f["general/subject/subject_id"][()]),
            session_date=date.fromisoformat(start_text[:10]),
            genotype=genotype,
            opsin_status=opsin_status(genotype),
            units=units,
            trials=trials,
            nan_reasons=reasons,
            spike_unit_index=unit_of[kept].astype(np.int64),
            spike_trial_id=trial_ids[owner[kept]].astype(np.int64),
            spike_time_s=(times[kept] - start[owner[kept]]).astype(np.float64),
            dropped_spikes=int((~kept).sum()),
        )
    session.notes = [
        *DECISIONS,
        f"{session.dropped_spikes} of {times.size} spikes lie outside every trial window "
        "and are not stored.",
    ]
    return session
