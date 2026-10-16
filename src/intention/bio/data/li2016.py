"""Li et al. 2016 sessions -> the common trial format (ADR-0010).

The processed sessions come from the CRCNS alm-3 copy (D-53): one ``data_structure_*.mat``
file per session (MATLAB 5.0, a struct ``obj``) and that session's member of
``meta_data_files.zip``, read in memory without extracting the archive. ``load_session``
converts them under the loader decisions in ``CRCNS_DECISIONS``, and fills the ``*_derived``
silencing fields from the laser power trace by the rule in ``DERIVED_SOURCES``.

``read_dandi`` reads the DANDI 000011 copy (NWB 2.1.0, with h5py), which holds no per-trial
silencing information (T-L02). It is kept for the cross-copy spike check (D-63, T-L16).
"""

from __future__ import annotations

import io
import json
import re
import zipfile
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path, PurePosixPath
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt
from scipy.io import loadmat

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
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REPO_ROOT,
    load_manifest,
    require_verified,
)

DATASET = "li2016"
SESSION_SUFFIX = "_behavior+ecephys+ogen.nwb"

#: The file's trial outcome -> the common format's outcome (loader decisions L1 and L2).
OUTCOMES: dict[str, str] = {
    "hit": "correct",
    "miss": "incorrect",
    "ignore": "no_response",
    "non-performing": "unknown",
}
#: Trials kept in the processed files but excluded from every analysis set, applied at
#: analysis time by ``analysis_exclusions``. Rule id -> (decision, what it excludes).
ANALYSIS_EXCLUSIONS: dict[str, tuple[str, str]] = {
    "E5": ("D-55", "non-performing trials, GoodTrials 0 in the CRCNS file (T-L15, T-L21)"),
    "E6": ("D-62", "abrupt laser offset, marked DO NOT ANALYZE by the authors (T-L13)"),
    "E7": ("D-67", "a silencing code but no light measured in the trace (T-L23)"),
    "E8": ("D-80", "a laser trace that ends before the light does, so no light-off (T-L26)"),
}
#: Whole sessions excluded from every analysis set, applied at analysis time by
#: ``session_exclusions``. Rule id -> (decision, what it excludes).
SESSION_EXCLUSIONS: dict[str, tuple[str, str]] = {
    "S1": ("D-68", "callosotomy, out of Phase 1 scope (T-L24)"),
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


def dandi_files(manifest_path: Path = MANIFEST_PATH) -> list[str]:
    """Manifest paths of the DANDI session files fetched, in path order."""
    listed = load_manifest(manifest_path).dataset_files(DATASET)
    return [p for p in listed if p.endswith(SESSION_SUFFIX) and "/crcns/" not in p]


def session_id_of(relative: str) -> str:
    """``li2016/sub-X/sub-X_ses-Y_behavior+ecephys+ogen.nwb`` -> ``sub-X_ses-Y``."""
    return PurePosixPath(relative).name.removesuffix(SESSION_SUFFIX)


def opsin_status(genotype: str, source: str = "the NWB subject genotype") -> str:
    """The opsin named in a genotype (D-56), quoting the genotype and naming its source."""
    for opsin in ("ReaChR", "VGAT-ChR2"):
        if opsin in genotype:
            return f"{opsin} per {source} ({genotype})"
    return f"not determinable: {source} reads {genotype!r}"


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


# --- the CRCNS alm-3 copy -> processed sessions -----------------------------------------------

LOADER_VERSION = "5"
CRCNS_DIR = f"{DATASET}/crcns/alm-3/data"
SESSION_DIR = f"{CRCNS_DIR}/data_structure_files"
META_ZIP = f"{CRCNS_DIR}/meta_data_files.zip"
CODE_LINE = re.compile(r'^"(-?\d+)"--\s*(.*?);?$')

#: ``trialTypeMat`` rows that give the outcome: row name -> (outcome, instructed side).
OUTCOME_ROWS: dict[str, tuple[str, str]] = {
    "HitR": ("correct", "right"), "HitL": ("correct", "left"),
    "ErrR": ("incorrect", "right"), "ErrL": ("incorrect", "left"),
    "NoLickR": ("no_response", "right"), "NoLickL": ("no_response", "left"),
}  # fmt: skip

#: The rule that fills the ``*_derived`` fields from the laser power trace (loader decision
#: C6, T-L20). The fractions are conventional rise and fall thresholds, chosen here.
EDGE_FRACTION = 0.1  # light counts as on at or above this share of the trial's peak
FULL_FRACTION = 0.9  # and at full power at or above this share
FLOOR_MW = 0.1  # a trial whose peak stays below this holds no light
MIN_DIP_S = 0.002  # a rise counts only after at least this long below the 10% line (T-L25)
_RULE = (
    "Rule C6, read from the laser_power channel (mW) of timeSeriesArrayHash.value, sampled "
    "at 10 kHz with a trial number per sample, on the samples of the trial, timed from "
    "trialStartTimes. Onset is the first sample at or above 10% of the trial's peak, the end "
    "of full power the last sample at or above 90% of the peak, and light off the last "
    "sample at or above 10%. A trial whose peak stays below 0.1 mW holds no light. "
    "Non-finite samples are ignored. In most sessions the light is modulated, so these times "
    "follow the envelope to within one cycle (T-L20). A rise is a sample at or above 10% of "
    "the peak after at least 2 ms below it, or the first sample when it is already at or "
    "above, so noise around the 10% line is not counted (T-L25). Light off counts only when "
    "the trace then stays below 10% for longer than the longest pause between rises on the "
    "trial, or for any time at all when the light rises once. Otherwise the trace stops "
    "before the light is known to be off, the trial keeps its onset, and every other field "
    "is NaN with reason trace_ends_before_off (T-L26)."
)
_WHAT = {
    "perturbation_onset_s_derived": "the onset, in seconds from trial start",
    "perturbation_full_power_s_derived": "the end of full power minus the onset",
    "perturbation_ramp_s_derived": "light off minus the end of full power",
    "perturbation_power_derived": "the peak, in mW",
    "light_rises_derived": ("the number of rises, as defined above"),
    "modulation_hz_derived": (
        "the rises divided by the time from onset to light off, in Hz. It is NaN with "
        "reason no_modulation when the light rises once or not at all (D-77)"
    ),
}
DERIVED_SOURCES: dict[str, str] = {
    name: f"{_RULE} This field is {what}." for name, what in _WHAT.items()
}
INFERRED_SOURCES: dict[str, str] = {
    name: "Not inferred. Li 2016's CRCNS copy stores a laser trace, so the timing and the "
    "waveform are in the *_derived fields (D-53, D-77)."
    for name in INFERRED_FIELDS
}

CRCNS_DECISIONS = (
    "C1. The session comes from the CRCNS alm-3 data_structure file and its member of "
    "meta_data_files.zip (D-53, D-63). The DANDI copy is not used.",
    "C2. Outcome and instructed side come from the trialTypeMat rows HitR, HitL (correct), "
    "ErrR, ErrL (incorrect) and NoLickR, NoLickL (no_response). The actual side is the "
    "instructed side for correct, the other side for incorrect and none for no response. A "
    "trial in the LickEarly row has outcome early_lick when it is correct or incorrect, "
    "with the actual side as above. A trial in no outcome row has outcome and both sides "
    "unknown. performing is yes or no from GoodTrials, kept apart from the outcome because "
    "the two disagree on some trials (T-L21). Rule E5 reads performing (D-55). The loader "
    "refuses a trial in more than one outcome row.",
    "C3. Task timings are PoleInTime, PoleOutTime and CueTime as stored, in seconds from the "
    "trial start. delay_length_s = t_go - t_delay_start. NaN timings get reason not_stored, "
    "and a trial whose three timings are all exactly 0 gets NaN with reason zero_in_file.",
    "C4. A trial is perturbed when PhotostimulationType is not 0. The site comes from the "
    "code's line in the file's own description: Left ALM is alm_left, Right ALM alm_right "
    "and Bilateral alm_both (T-L18). perturbation_label_raw holds that line verbatim. The "
    "loader refuses a code the description does not list (T-L13).",
    "C5. perturbation_onset_s and perturbation_offset_s are NaN with reason not_stored. The "
    "*_inferred fields are NaN with reason derived_instead. perturbation_power is NaN with "
    "reason no_power_token, because the code's line names no power.",
    "C6. The *_derived fields come from the laser trace by the rule in the sidecar's "
    "derived_fields (T-L14, T-L20). A trial without samples gets reason trace_missing, one "
    "with no finite sample trace_not_finite, and one below the floor no_light_in_trace. "
    "light_rises_derived and modulation_hz_derived record the waveform without naming it "
    "(D-77), and the rate is NaN with reason no_modulation when the light rises at most once. "
    "They are descriptive only (D-78). A rise needs at least 2 ms below the 10% line before "
    "it (T-L25). A trace that stops before the light is known to be off keeps only its "
    "onset, and the other derived fields get reason trace_ends_before_off (T-L26).",
    "C7. Units keep the file's order. channel is the per-spike channel that holds most of "
    "the unit's spikes, and the notes count units with spikes on other channels (T-L22). "
    "depth_um is NaN (T-L11, T-L17). hemisphere is left, because the code descriptions call "
    "left ALM the ipsilateral side (T-L07). quality is unknown. cell_type is the file's "
    "cellType, with an empty one unclassified (T-L19).",
    "C8. Spike times are eventTimes minus the trialStartTimes of eventTrials. Every spike is "
    "kept, including those on non-performing trials (T-L16), except spikes whose eventTrials "
    "names no trial in trialIds, which the notes count (T-L22).",
    "C9. opsin_status comes from animalGeneModification in the session's metadata. surgery "
    "is callosotomy where the metadata's surgicalManipulation reads Callosotomy, and none "
    "where the metadata hold no such field (T-L24).",
    "C10. units_recording counts, for each trial, the units whose first and last stored "
    "spike trials enclose it (D-72).",
)


@dataclass(frozen=True)
class CrcnsFile:
    session_id: str  # e.g. "ANM255200_20140910"
    relative: str  # manifest path of the data_structure file

    @property
    def subject_id(self) -> str:
        return self.session_id.split("_")[0]

    @property
    def session_date(self) -> date:
        token = self.session_id.split("_")[1]
        return datetime.strptime(token, "%Y%m%d").replace(tzinfo=UTC).date()


def session_files(raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH) -> list[str]:
    """Manifest paths of the CRCNS session files, in path order."""
    listed = load_manifest(manifest_path).dataset_files(DATASET)
    return sorted(p for p in listed if p.startswith(f"{SESSION_DIR}/") and p.endswith(".mat"))


def describe(relative: str) -> CrcnsFile:
    stem = PurePosixPath(relative).stem
    if not stem.startswith("data_structure_"):
        raise LiError(f"{relative}: expected a data_structure_<session>.mat file")
    return CrcnsFile(session_id=stem.removeprefix("data_structure_"), relative=relative)


def source_paths(relative: str) -> list[str]:
    """Every raw file the loader reads for one session: the session file, then the metadata."""
    return [relative, META_ZIP]


def parse_codes(descr: Any) -> dict[int, tuple[str, str]]:
    """``PhotostimulationType`` description lines -> code -> (site, the line verbatim).

    Code 0 and the closing "NaN and others" line are skipped.
    """
    out: dict[int, tuple[str, str]] = {}
    for raw in np.atleast_1d(descr):
        line = str(raw).strip()
        match = CODE_LINE.match(line)
        if match is None or int(match.group(1)) == 0:
            continue
        text = match.group(2)
        site = (
            "alm_both" if "Bilateral" in text else "alm_right" if "Right ALM" in text
            else "alm_left" if "Left ALM" in text else text
        )  # fmt: skip
        out[int(match.group(1))] = (site, line)
    return out


def code_of(label: str) -> int:
    """The code at the start of a ``perturbation_label_raw`` line, or 0 for no label."""
    match = CODE_LINE.match(label)
    return int(match.group(1)) if match else 0


def derive_light(
    rel: npt.NDArray[np.float64], power: npt.NDArray[np.float64]
) -> tuple[float, ...] | str:
    """Onset, full-power duration, ramp duration, peak, rises and rise rate of one trial's
    laser trace, by rule C6 and D-77.

    Takes the trial's sample times in seconds from trial start, sorted, and the laser power
    in mW. Returns the six values, with the rise rate NaN when the light rises at most once
    and all but the onset NaN when the trace stops before the light is known to be off, or
    the reason code when the trace yields none of them.
    """
    if rel.size == 0:
        return "trace_missing"
    finite = np.isfinite(power)
    if not finite.any():
        return "trace_not_finite"
    t, p = rel[finite], power[finite]
    peak = float(p.max())
    if peak < FLOOR_MW:
        return "no_light_in_trace"
    lit = p >= EDGE_FRACTION * peak
    on = t[lit]
    step = np.diff(lit.astype(np.int8))
    up, down = t[1:][step == 1], t[1:][step == -1]
    before = np.searchsorted(down, up) - 1  # the last fall before each rise, or -1
    below = np.full(up.size, np.inf)  # time below the line before each rise
    below[before >= 0] = up[before >= 0] - down[before[before >= 0]]
    counted = below >= MIN_DIP_S
    pause = float(below[counted & np.isfinite(below)].max(initial=0.0))
    if lit[-1] or t[-1] - on[-1] <= pause:  # the trace may stop between two rises
        return float(on[0]), *(float("nan"),) * 5
    full = t[p >= FULL_FRACTION * peak]
    onset, full_end, off = float(on[0]), float(full[-1]), float(on[-1])
    rises = int(counted.sum() + int(lit[0]))
    rate = rises / (off - onset) if rises >= 2 and off > onset else float("nan")
    return onset, full_end - onset, off - full_end, peak, float(rises), rate


def _struct(path: Path) -> Any:
    return loadmat(path, squeeze_me=True, struct_as_record=False, variable_names=["obj"])["obj"]


def _meta(zip_path: Path, session_id: str) -> Any:
    with zipfile.ZipFile(zip_path) as z:
        member = z.read(f"meta_data_files/meta_data_{session_id}.mat")
    return loadmat(io.BytesIO(member), squeeze_me=True, struct_as_record=False)["meta_data"]


class _Reasons:
    def __init__(self) -> None:
        self.cols: dict[str, list[Any]] = {name: [] for name in NAN_REASON_FIELDS}

    def nan(self, trial: int, name: str, reason: str) -> float:
        self.cols["trial_id"].append(trial)
        self.cols["field"].append(name)
        self.cols["reason"].append(reason)
        return float("nan")


def _outcomes(obj: Any) -> list[tuple[str, str, str]]:
    """(outcome, instructed side, actual side) per trial, by loader decision C2."""
    names = [str(n) for n in np.atleast_1d(obj.trialTypeStr)]
    rows = np.atleast_2d(obj.trialTypeMat).astype(bool)
    early = (
        rows[names.index("LickEarly")] if "LickEarly" in names else np.zeros(rows.shape[1], bool)
    )
    out = []
    for i in range(rows.shape[1]):
        hits = [
            OUTCOME_ROWS[n]
            for n, row in zip(names, rows, strict=True)
            if n in OUTCOME_ROWS and row[i]
        ]
        if len(hits) > 1:
            raise LiError(f"trial {i + 1}: {len(hits)} outcome rows (C2)")
        if not hits:
            out.append(("unknown", "unknown", "unknown"))
            continue
        outcome, side = hits[0]
        other = "left" if side == "right" else "right"
        actual = {"correct": side, "incorrect": other, "no_response": "none"}[outcome]
        if early[i] and outcome in ("correct", "incorrect"):
            outcome = "early_lick"
        out.append((outcome, side, actual))
    return out


def _trace_by_trial(obj: Any) -> tuple[dict[int, tuple[Any, Any]], int]:
    """Trial id -> (sample times from trial start, laser power), and the non-finite count."""
    series = obj.timeSeriesArrayHash.value
    names = [str(n) for n in np.atleast_1d(series.idStr)]
    power = np.asarray(series.valueMatrix, dtype=float)[:, names.index("laser_power")]
    trial = np.asarray(series.trial).astype(np.int64)
    time = np.asarray(series.time, dtype=float)
    starts = dict(
        zip(
            np.asarray(obj.trialIds).astype(int).tolist(),
            np.asarray(obj.trialStartTimes, float).tolist(),
            strict=True,
        )
    )
    order = np.lexsort((time, trial))
    trial, time, power = trial[order], time[order], power[order]
    cuts = np.flatnonzero(np.diff(trial)) + 1
    out = {}
    for t_ids, t_time, t_power in zip(
        np.split(trial, cuts), np.split(time, cuts), np.split(power, cuts), strict=True
    ):
        tid = int(t_ids[0])
        if tid in starts:
            out[tid] = (t_time - starts[tid], t_power)
    return out, int((~np.isfinite(power)).sum())


def _derived_row(trial: int, light: tuple[float, ...] | str, why: _Reasons) -> dict[str, float]:
    """The *_derived fields of one perturbed trial from ``derive_light``'s result."""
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


def _trial_columns(
    ids: npt.NDArray[np.int64],
    *,
    outcomes: list[tuple[str, str, str]],
    performing: npt.NDArray[np.bool_],
    timing: dict[str, npt.NDArray[np.float64]],
    code: npt.NDArray[np.float64],
    codes: dict[int, tuple[str, str]],
    trace: dict[int, tuple[Any, Any]],
) -> tuple[dict[str, list[Any]], _Reasons]:
    """The trials table columns and their NaN reasons, by loader decisions C2 to C6."""
    cols: dict[str, list[Any]] = {name: [] for name in TRIAL_FIELDS}
    why = _Reasons()
    for i, trial in enumerate(ids.tolist()):
        outcome, side, actual = outcomes[i]
        row: dict[str, Any] = {
            "trial_id": trial, "lick_side_instructed": side, "lick_side_actual": actual,
            "outcome": outcome, "performing": "yes" if performing[i] else "no",
        }  # fmt: skip
        zeros = all(arr[i] == 0 for arr in timing.values())
        for name, arr in timing.items():
            if zeros or np.isnan(arr[i]):
                row[name] = why.nan(trial, name, "zero_in_file" if zeros else "not_stored")
            else:
                row[name] = float(arr[i])
        if np.isnan(row["t_go"]) or np.isnan(row["t_delay_start"]):
            reason = "zero_in_file" if zeros else "not_stored"
            row["delay_length_s"] = why.nan(trial, "delay_length_s", reason)
        else:
            row["delay_length_s"] = row["t_go"] - row["t_delay_start"]
        c = int(code[i])
        if c == 0:
            absent = ("perturbation_onset_s", "perturbation_offset_s", *INFERRED_FIELDS,
                      "perturbation_power", *DERIVED_FIELDS)  # fmt: skip
            row.update({name: why.nan(trial, name, "not_perturbed") for name in absent})
            row.update(
                perturbed=False, perturbation_site=NO_PERTURBATION, perturbation_label_raw=""
            )
        else:
            site, line = codes[c]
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


def _unit_columns(
    obj: Any, ids: npt.NDArray[np.int64], session_id: str
) -> tuple[dict[str, list[Any]], tuple[npt.NDArray[Any], ...], list[str]]:
    """The units table columns, the three spike arrays and the notes, by C7 and C8."""
    starts = dict(
        zip(ids.tolist(), np.asarray(obj.trialStartTimes, dtype=float).tolist(), strict=True)
    )
    unit_cols: dict[str, list[Any]] = {name: [] for name in UNIT_FIELDS}
    idx: list[npt.NDArray[np.int64]] = []
    trial_ids: list[npt.NDArray[np.int64]] = []
    times: list[npt.NDArray[np.float64]] = []
    mixed_units = stray_spikes = dropped = 0
    for k, unit in enumerate(np.atleast_1d(obj.eventSeriesHash.value)):
        channels, counts = np.unique(np.atleast_1d(unit.channel), return_counts=True)
        if channels.size > 1:
            mixed_units += 1
            stray_spikes += int(counts.sum() - counts.max())
        spike_t = np.atleast_1d(unit.eventTimes).astype(np.float64)
        spike_tr = np.atleast_1d(unit.eventTrials).astype(np.int64)
        if spike_tr.size != spike_t.size:
            raise LiError(f"{session_id}: unit {k + 1} has {spike_t.size} spike times and "
                          f"{spike_tr.size} spike trials (C8)")  # fmt: skip
        known = np.isin(spike_tr, ids)
        dropped += int((~known).sum())
        spike_t, spike_tr = spike_t[known], spike_tr[known]
        cell = str(unit.cellType) if np.size(unit.cellType) else "unclassified"
        unit_cols["unit_id"].append(f"{session_id}_u{k + 1:03d}")
        unit_cols["channel"].append(int(channels[np.argmax(counts)]))
        unit_cols["depth_um"].append(float("nan"))
        unit_cols["hemisphere"].append("left")
        unit_cols["quality"].append("unknown")
        unit_cols["cell_type"].append(cell)
        idx.append(np.full(spike_t.size, k, dtype=np.int64))
        trial_ids.append(spike_tr)
        times.append(spike_t - np.array([starts[t] for t in spike_tr.tolist()]))
    empty_i, empty_f = np.empty(0, np.int64), np.empty(0, np.float64)
    spikes = (
        np.concatenate(idx) if idx else empty_i,
        np.concatenate(trial_ids) if trial_ids else empty_i,
        np.concatenate(times) if times else empty_f,
    )
    notes = [
        f"{mixed_units} units have spikes on more than one channel, {stray_spikes} spikes "
        "in all off their main channel (C7).",
        f"{dropped} spikes name a trial that trialIds does not hold and are not stored (C8).",
    ]
    return unit_cols, spikes, notes


def load_session(
    relative: str,
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
    repo: Path = REPO_ROOT,
) -> Session:
    """Verify one CRCNS session file and the metadata archive, then convert the session.

    Takes the session file's manifest path. Returns a valid Session.
    """
    paths = source_paths(relative)
    require_verified(paths, manifest_path=manifest_path, raw_root=raw_root)
    info = describe(relative)
    obj = _struct(raw_root / relative)
    meta = _meta(raw_root / META_ZIP, info.session_id)

    props = obj.trialPropertiesHash
    values = dict(zip([str(k) for k in props.keyNames], props.value, strict=True))
    codes = parse_codes(
        dict(zip([str(k) for k in props.keyNames], props.descr, strict=True))[
            "PhotostimulationType"
        ]
    )
    ids = np.asarray(obj.trialIds).astype(np.int64)
    code = np.asarray(values["PhotostimulationType"], dtype=float)
    performing = np.asarray(values["GoodTrials"], dtype=float) == 1
    unlisted = sorted(
        {float(c) for c in code if c != 0 and (not np.isfinite(c) or int(c) not in codes)}
    )
    if unlisted:
        raise LiError(f"{relative}: PhotostimulationType values not described: {unlisted} (C4)")
    outcomes = _outcomes(obj)
    trace, nonfinite = _trace_by_trial(obj)
    timing = {
        "t_sample_start": np.asarray(values["PoleInTime"], dtype=float),
        "t_delay_start": np.asarray(values["PoleOutTime"], dtype=float),
        "t_go": np.asarray(values["CueTime"], dtype=float),
    }

    cols, why = _trial_columns(
        ids, outcomes=outcomes, performing=performing, timing=timing, code=code, codes=codes,
        trace=trace,
    )  # fmt: skip

    unit_cols, spikes, unit_notes = _unit_columns(obj, ids, info.session_id)

    genotype = " x ".join(str(g) for g in np.atleast_1d(meta.animalGeneModification))
    surgery = str(getattr(meta, "surgicalManipulation", "") or "")
    if surgery not in ("", "Callosotomy"):
        raise LiError(f"{relative}: surgicalManipulation reads {surgery!r} (C9)")
    manifest = load_manifest(manifest_path)
    notes = (
        *CRCNS_DECISIONS,
        f"The laser trace holds {nonfinite} non-finite power samples, ignored by rule C6.",
        *unit_notes,
    )
    sidecar = Sidecar(
        dataset=DATASET,
        session_id=info.session_id,
        subject_id=info.subject_id,
        session_date=info.session_date.isoformat(),
        opsin_status=opsin_status(genotype, "the CRCNS metadata"),
        surgery="callosotomy" if surgery == "Callosotomy" else "none",
        source_files=tuple(SourceFile(path=p, sha256=manifest.files[p].sha256) for p in paths),
        loader_version=LOADER_VERSION,
        git_commit=git_commit(repo),
        created_at=datetime.now(tz=UTC),
        notes=" ".join(notes),
        inferred_fields=INFERRED_SOURCES,
        derived_fields=DERIVED_SOURCES,
    )
    cols["units_recording"] = units_recording(
        np.asarray(cols["trial_id"]), spikes[0], spikes[1], len(unit_cols["unit_id"])
    ).tolist()
    return Session(
        units=table(UNIT_FIELDS, unit_cols),
        trials=table(TRIAL_FIELDS, cols),
        nan_reasons=table(NAN_REASON_FIELDS, why.cols),
        spike_unit_index=spikes[0],
        spike_trial_id=spikes[1],
        spike_time_s=spikes[2],
        sidecar=sidecar,
    )


def analysis_exclusions(session: Session) -> dict[str, npt.NDArray[np.bool_]]:
    """Each rule in ``ANALYSIS_EXCLUSIONS`` -> the trials it excludes from analysis sets.

    The processed files keep every trial. Analyses apply these masks and report the counts.
    """
    t = session.trials
    codes = np.array([code_of(str(label)) for label in t["perturbation_label_raw"]])
    no_light = t["perturbed"] & (t["performing"] == "yes")
    no_light &= ~np.isfinite(t["perturbation_onset_s_derived"])
    cut = [
        trial
        for trial, field, reason in session.nan_reasons.tolist()
        if field == "perturbation_full_power_s_derived" and reason == "trace_ends_before_off"
    ]
    return {
        "E5": t["performing"] == "no",
        "E6": codes < 0,
        "E7": no_light,
        "E8": np.isin(t["trial_id"], cut),
    }


def session_exclusions(session: Session) -> dict[str, bool]:
    """Each rule in ``SESSION_EXCLUSIONS`` -> whether it excludes the whole session."""
    return {"S1": session.sidecar.surgery == "callosotomy"}


# --- describing the raw files (for the data card) -------------------------------------------


@dataclass(frozen=True)
class RawField:
    path: str  # e.g. "obj.trialPropertiesHash.value", with {} marking a cell element
    matlab_class: str  # double, char, logical, cell or struct
    files: int  # how many files contain the field
    size: str  # MATLAB size in the example file
    example: str
    example_file: str
    values: str  # the distinct values over every file, for short one-element fields


def _matlab_class(value: Any) -> str:
    if isinstance(value, np.ndarray) and value.dtype.names:
        return "struct"
    if isinstance(value, np.ndarray) and value.dtype == object:
        return "cell"
    if isinstance(value, np.ndarray) and value.dtype.kind == "U":
        return "char"
    if isinstance(value, np.ndarray) and value.dtype.kind == "b":
        return "logical"
    return "double" if np.asarray(value).dtype.kind == "f" else "integer"


def _walk(prefix: str, value: Any, out: dict[str, list[Any]]) -> None:
    """Every field path under ``value``. Cell elements that are structs are walked as
    ``prefix{}``, and every element is visited so that values seen cover all of them."""
    out.setdefault(prefix, []).append(value)
    if isinstance(value, np.ndarray) and value.dtype.names:
        for name in value.dtype.names:
            for element in value.ravel():
                _walk(f"{prefix}.{name}", element[name], out)
    elif isinstance(value, np.ndarray) and value.dtype == object:
        for element in value.ravel():
            if isinstance(element, np.ndarray) and element.dtype.names:
                _walk(f"{prefix}{{}}", element, out)


def _short(value: Any) -> str | None:
    arr = np.asarray(value)
    if arr.dtype.kind == "U":
        return str(arr.ravel()[0]) if arr.size == 1 else ("" if arr.size == 0 else None)
    if arr.dtype.kind in "fiub" and arr.size == 1:
        return f"{float(arr.ravel()[0]):.6g}"
    return None


def _show(value: Any) -> str:
    if isinstance(value, np.ndarray) and value.dtype.names:
        return "(struct)"
    flat = [v for v in np.asarray(value, dtype=object).ravel().tolist()
            if not (isinstance(v, np.ndarray) and v.size == 0)]  # fmt: skip
    if not flat:
        return "(empty)"
    first = flat[0]
    while isinstance(first, np.ndarray):
        first = first.ravel()[0] if first.size else ""
    text = f"{first:.6g}" if isinstance(first, float) else str(first)
    return text if len(text) <= 60 else text[:57] + "..."


def raw_fields(
    relatives: list[str], *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> list[RawField]:
    """Every field path of ``obj`` in the session files and of ``meta_data`` in their
    metadata members, with class, size and an example from the first file holding it, and
    the distinct values of short one-element fields over all files (at most 6 shown)."""
    require_verified([*relatives, META_ZIP], manifest_path=manifest_path, raw_root=raw_root)
    first: dict[str, tuple[Any, str]] = {}
    files: dict[str, int] = {}
    seen: dict[str, set[str] | None] = {}
    with zipfile.ZipFile(raw_root / META_ZIP) as z:
        for relative in relatives:
            sid = describe(relative).session_id
            member = f"meta_data_files/meta_data_{sid}.mat"
            found: dict[str, list[Any]] = {}
            obj = loadmat(raw_root / relative, squeeze_me=False, struct_as_record=True)["obj"]
            _walk("obj", obj, found)
            meta = loadmat(io.BytesIO(z.read(member)), squeeze_me=False, struct_as_record=True)
            _walk("meta_data", meta["meta_data"], found)
            for path, values in found.items():
                files[path] = files.get(path, 0) + 1
                where = relative if path.startswith("obj") else f"{META_ZIP}:{member}"
                first.setdefault(path, (values[0], where))
                for v in values:
                    text = _short(v)
                    bucket = seen.setdefault(path, set())
                    if text is None or bucket is None:
                        seen[path] = None
                    elif len(bucket) <= 6:
                        bucket.add(text)
    out = []
    for path, (value, where) in first.items():
        bucket = seen.get(path)
        shown = "" if bucket is None else (
            ", ".join(sorted(bucket)) if len(bucket) <= 6 else "more than 6 distinct values"
        )  # fmt: skip
        out.append(RawField(
            path=path, matlab_class=_matlab_class(value), files=files[path],
            size=" x ".join(str(d) for d in np.shape(value)), example=_show(value),
            example_file=where, values=shown,
        ))  # fmt: skip
    return out


def light_pulses(
    relative: str, *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> list[int]:
    """For each silenced trial whose trace holds the whole light, the number of times the
    laser power rises to 10% of the trial's peak (rule C6). A step gives 1, modulated light
    many."""
    require_verified([relative], manifest_path=manifest_path, raw_root=raw_root)
    obj = _struct(raw_root / relative)
    props = obj.trialPropertiesHash
    values = dict(zip([str(k) for k in props.keyNames], props.value, strict=True))
    code = np.asarray(values["PhotostimulationType"], dtype=float)
    trace, _ = _trace_by_trial(obj)
    out = []
    for trial, c in zip(np.asarray(obj.trialIds).astype(int).tolist(), code.tolist(), strict=True):
        light = derive_light(*trace[trial]) if c != 0 and trial in trace else "not_perturbed"
        if not isinstance(light, str) and np.isfinite(light[4]):
            out.append(int(light[4]))  # the rises, the same count as light_rises_derived
    return out
