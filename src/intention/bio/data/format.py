"""The common trial format for one recording session (ADR-0010).

A session is an ``.npz`` file and a ``.json`` sidecar with the same stem, the session id.
The ``.npz`` holds three tables and three flat spike arrays:

``units``
    One row per unit: ``unit_id``, ``channel``, ``depth_um``, ``hemisphere``, ``quality``,
    ``cell_type``.
``trials``
    One row per trial: the instructed and actual lick side, the outcome, whether the
    authors flag the mouse as performing, the number of units recording on the trial
    (``units_recording``, D-72), the task timing, and the perturbation (silencing) site,
    timing, power and the authors' label verbatim.
``nan_reasons``
    One row for each NaN in a field of ``REASONED_FIELDS`` (the trial timings and the
    perturbation power), giving the trial, the field and a reason code from
    ``NAN_REASONS``.
``spike_unit_index``, ``spike_trial_id``, ``spike_time_s``
    One entry per spike. Times are in seconds from the start of the spike's trial.

The sidecar records provenance: the dataset, the session, the source files with their
SHA-256, the loader version, the git commit, the creation time, the loader's notes, and
the source of every inferred field (``inferred_fields``).

Fields whose names end in ``_inferred`` hold values the raw files do not store, filled by
a rule Aarushi approved, with the rule and its sources named in the sidecar. Fields whose
names end in ``_derived`` hold values computed by a stated rule from a time series the raw
files do store, such as a laser power trace (D-53), with the rule and the series named in
the sidecar's ``derived_fields``. Neither kind replaces the stored fields beside them, and
no trial holds both kinds (D-79).

``problems`` lists every rule a session breaks. ``write_session`` refuses to write an
invalid session and ``read_session`` refuses to return one.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import numpy as np
import numpy.typing as npt
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

Kind = Literal["str", "int", "float", "bool"]
Table = npt.NDArray[np.void]

#: Dataset names and session ids: they become directory and file names.
NAME_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"

UNIT_FIELDS: dict[str, Kind] = {
    "unit_id": "str",
    "channel": "int",
    "depth_um": "float",
    "hemisphere": "str",
    "quality": "str",
    "cell_type": "str",
}
TRIAL_FIELDS: dict[str, Kind] = {
    "trial_id": "int",
    "lick_side_instructed": "str",
    "lick_side_actual": "str",
    "outcome": "str",
    "performing": "str",
    "units_recording": "int",
    "t_sample_start": "float",
    "t_delay_start": "float",
    "t_go": "float",
    "delay_length_s": "float",
    "perturbed": "bool",
    "perturbation_site": "str",
    "perturbation_onset_s": "float",
    "perturbation_offset_s": "float",
    "perturbation_onset_s_inferred": "float",
    "perturbation_full_power_s_inferred": "float",
    "perturbation_ramp_s_inferred": "float",
    "modulation_hz_inferred": "float",
    "perturbation_power": "float",
    "perturbation_onset_s_derived": "float",
    "perturbation_full_power_s_derived": "float",
    "perturbation_ramp_s_derived": "float",
    "perturbation_power_derived": "float",
    "light_rises_derived": "float",
    "modulation_hz_derived": "float",
    "perturbation_label_raw": "str",
}
NAN_REASON_FIELDS: dict[str, Kind] = {"trial_id": "int", "field": "str", "reason": "str"}

#: Inferred perturbation timing (D-38): onset in seconds from trial start, then the
#: durations at full power and of the ramp-down. Then the light's modulation rate in Hz as
#: the paper states it (D-79), kept apart from the rate a laser trace gives (D-77).
INFERRED_FIELDS = (
    "perturbation_onset_s_inferred",
    "perturbation_full_power_s_inferred",
    "perturbation_ramp_s_inferred",
    "modulation_hz_inferred",
)
#: Derived perturbation timing, power and waveform (D-53, D-77): onset in seconds from
#: trial start, the durations at full power and of the ramp-down, the peak in mW, the number
#: of times the light rises, and the rise rate in Hz. A whole number is held as a float so
#: that it can be NaN with a reason.
DERIVED_FIELDS = (
    "perturbation_onset_s_derived",
    "perturbation_full_power_s_derived",
    "perturbation_ramp_s_derived",
    "perturbation_power_derived",
    "light_rises_derived",
    "modulation_hz_derived",
)
#: Trial timings. Each is finite, or NaN with a row in ``nan_reasons``.
TIMING_FIELDS = (
    "t_sample_start",
    "t_delay_start",
    "t_go",
    "delay_length_s",
    "perturbation_onset_s",
    "perturbation_offset_s",
    *INFERRED_FIELDS[:3],
    *DERIVED_FIELDS[:3],
)
#: Fields whose every NaN needs a reason code: the timings, the powers and the waveform
#: (D-42, D-77, D-79).
REASONED_FIELDS = (
    *TIMING_FIELDS,
    "perturbation_power",
    *INFERRED_FIELDS[3:],
    *DERIVED_FIELDS[3:],
)
#: Fields that only a perturbed trial may fill.
PERTURBATION_FIELDS = (
    "perturbation_onset_s",
    "perturbation_offset_s",
    *INFERRED_FIELDS,
    "perturbation_power",
    *DERIVED_FIELDS,
)

#: "unknown" in the trial vocabularies marks a trial whose raw labels are empty.
HEMISPHERES = frozenset({"left", "right", "unknown"})
LICK_SIDES_INSTRUCTED = frozenset({"left", "right", "unknown"})
#: "locked" marks a silenced trial's outcome fields in a dataset blinded at load, as Chen is
#: for the next preregistration (#136). The raw files keep the outcome.
LICK_SIDES_ACTUAL = frozenset({"left", "right", "none", "unknown", "locked"})
OUTCOMES = frozenset({"correct", "incorrect", "no_response", "early_lick", "unknown", "locked"})
#: The authors' flag for whether the mouse was performing the task on a trial.
PERFORMING = frozenset({"yes", "no", "not_stored"})
#: Surgery on the mouse before recording, at session level (D-68).
SURGERIES = frozenset({"callosotomy", "none", "not_stored"})
#: The authors' cell types. "unclassified" is a unit the authors left without a type,
#: "unknown" a dataset that states no type.
CELL_TYPES = frozenset({"pyramidal", "FS", "unclassified", "unknown"})
#: ``perturbation_site`` of an undisturbed trial. Mapped sites are ``alm_left``,
#: ``alm_right`` and ``alm_both``, and Finkelstein's distractor light ``vs1_left``. A label that
#: does not map is kept verbatim.
NO_PERTURBATION = "none"

#: Why a value in ``REASONED_FIELDS`` is NaN. Add a code only when a loader needs it.
NAN_REASONS: dict[str, str] = {
    "not_stored": "the raw files do not store this value for this trial",
    "not_recoverable": "the raw files hold a label, but the value cannot be read from it",
    "not_perturbed": "the trial is undisturbed, so perturbation fields do not apply",
    "zero_in_file": "the raw file holds 0 for every task timing of this trial, unexplained",
    "early_lick_reference_unknown": (
        "an early-lick trial, where no source states that the delay start marks the light"
    ),
    "protocol_not_described": "no source read describes the stimulation protocol of this label",
    "power_token_undefined": "the label holds a power token that no source defines",
    "no_power_token": "the label holds no power token",
    "derived_instead": (
        "the dataset stores a laser trace, so the value is derived from it in the "
        "*_derived fields, not inferred from a label or a paper"
    ),
    "no_trace": "the dataset stores no laser trace to derive this from",
    "trace_missing": "the laser trace holds no samples for this trial",
    "trace_not_finite": "the laser trace holds no finite sample for this trial",
    "no_light_in_trace": "the laser trace for this trial never rises above the rule's floor",
    "trace_ends_before_off": (
        "the laser trace for this trial stops before the light is known to be off, so a value "
        "that needs the light's end cannot be read from it"
    ),
    "no_modulation": "the light rises at most once on this trial, so no rise rate is defined",
    "stored_instead": (
        "the raw files store this trial's perturbation timing, so nothing is inferred from a "
        "label or a paper"
    ),
}

NPZ_KEYS = frozenset(
    {"units", "trials", "nan_reasons", "spike_unit_index", "spike_trial_id", "spike_time_s"}
)
_NUMPY_KIND: dict[Kind, str] = {"str": "U", "int": "i", "float": "f", "bool": "b"}
_SHOWN = 5  # offending values quoted per problem


class FormatError(ValueError):
    """A session breaks the common trial format. ``problems`` lists every rule broken."""

    def __init__(self, problems: Sequence[str]) -> None:
        self.problems = list(problems)
        super().__init__("invalid session:\n  " + "\n  ".join(self.problems))


class SourceFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(min_length=1)  # relative to data/raw/, as in data/manifest.json
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


class Sidecar(BaseModel):
    """Provenance of one processed session."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    dataset: str = Field(pattern=NAME_PATTERN)
    session_id: str = Field(pattern=NAME_PATTERN)
    subject_id: str = Field(min_length=1)  # the animal, as the raw files name it
    session_date: str = Field(pattern=r"^(\d{4}-\d{2}-\d{2}|unknown)$")
    #: Whether the mouse expresses the opsin, as the dataset's own files state it (D-49).
    opsin_status: str = Field(min_length=1)
    #: Surgery before recording, as the dataset's own files state it (D-68).
    surgery: str = Field(min_length=1)
    source_files: tuple[SourceFile, ...] = Field(min_length=1)
    loader_version: str = Field(min_length=1)
    git_commit: str = Field(pattern=r"^([0-9a-f]{40}(-dirty)?|unknown)$")
    created_at: AwareDatetime
    notes: str = ""
    #: Every ``*_inferred`` trial field -> the rule that filled it and its sources.
    inferred_fields: dict[str, str]
    #: Every ``*_derived`` trial field -> the rule that computed it and the series it read.
    derived_fields: dict[str, str]


@dataclass(frozen=True, eq=False)
class Session:
    units: Table
    trials: Table
    nan_reasons: Table
    spike_unit_index: npt.NDArray[np.int64]
    spike_trial_id: npt.NDArray[np.int64]
    spike_time_s: npt.NDArray[np.float64]
    sidecar: Sidecar


# --- building tables ------------------------------------------------------------------------


def _column(name: str, kind: Kind, values: Sequence[Any] | npt.NDArray[Any]) -> npt.NDArray[Any]:
    """One column as a numpy array of the right kind, refusing any lossy conversion."""
    arr = np.asarray(values)
    if arr.ndim != 1:
        raise FormatError([f"column {name!r} must be one-dimensional, got shape {arr.shape}"])
    if arr.size == 0:
        empty = {"str": "<U1", "int": "<i8", "float": "<f8", "bool": "?"}
        return np.empty(0, dtype=np.dtype(empty[kind]))
    allowed = {"str": "U", "int": "iu", "float": "fiu", "bool": "b"}[kind]
    mixed = kind == "str" and not all(isinstance(v, str | np.str_) for v in values)
    if arr.dtype.kind not in allowed or mixed:
        raise FormatError([f"column {name!r} must hold {kind} values, got dtype {arr.dtype}"])
    if kind == "int":
        return arr.astype(np.int64)
    if kind == "float":
        return arr.astype(np.float64)
    return arr


def table(
    schema: Mapping[str, Kind], columns: Mapping[str, Sequence[Any] | npt.NDArray[Any]]
) -> Table:
    """Build a structured array with exactly the schema's fields, in the schema's order."""
    missing, extra = set(schema) - set(columns), set(columns) - set(schema)
    if missing or extra:
        raise FormatError([f"columns missing {sorted(missing)}, unexpected {sorted(extra)}"])
    arrays = {name: _column(name, kind, columns[name]) for name, kind in schema.items()}
    lengths = {name: len(a) for name, a in arrays.items()}
    if len(set(lengths.values())) > 1:
        raise FormatError([f"columns differ in length: {lengths}"])
    out = np.empty(next(iter(lengths.values())), dtype=[(n, a.dtype) for n, a in arrays.items()])
    for name, arr in arrays.items():
        out[name] = arr
    return out


# --- validation -----------------------------------------------------------------------------


def _sample(values: Iterable[Any]) -> str:
    items = list(values)
    shown = ", ".join(repr(v.item() if isinstance(v, np.generic) else v) for v in items[:_SHOWN])
    return f"{shown}, ... ({len(items)} in all)" if len(items) > _SHOWN else shown


def _schema_problems(name: str, arr: npt.NDArray[Any], schema: Mapping[str, Kind]) -> list[str]:
    if arr.ndim != 1 or arr.dtype.names is None:
        return [f"{name}: must be a one-dimensional structured array"]
    have = list(arr.dtype.names)
    if have != list(schema):
        return [f"{name}: fields must be {list(schema)} in that order, got {have}"]
    out = []
    for field, kind in schema.items():
        got = arr.dtype[field].kind
        if got != _NUMPY_KIND[kind]:
            out.append(f"{name}.{field}: must be {kind}, got dtype {arr.dtype[field]}")
    return out


def _vocabulary(name: str, values: npt.NDArray[Any], allowed: frozenset[str]) -> list[str]:
    bad = sorted(set(values.tolist()) - allowed)
    return [f"{name}: values outside {sorted(allowed)}: {_sample(bad)}"] if bad else []


def _duplicates(name: str, values: npt.NDArray[Any]) -> list[str]:
    uniq, counts = np.unique(values, return_counts=True)
    dup = uniq[counts > 1]
    return [f"{name}: duplicated values: {_sample(dup)}"] if dup.size else []


def _unit_problems(units: Table) -> list[str]:
    out = _duplicates("units.unit_id", units["unit_id"])
    if np.any(units["unit_id"] == ""):
        out.append("units.unit_id: empty identifiers")
    out += _vocabulary("units.hemisphere", units["hemisphere"], HEMISPHERES)
    if np.any(units["channel"] < -1):
        out.append("units.channel: values below -1 (use -1 when the channel is not stored)")
    if np.any(np.isinf(units["depth_um"])):
        out.append("units.depth_um: infinite values (use NaN when the depth is not stored)")
    if np.any(units["quality"] == ""):
        out.append('units.quality: empty strings (use "unknown" when not stored)')
    out += _vocabulary("units.cell_type", units["cell_type"], CELL_TYPES)
    return out


def _trial_problems(trials: Table) -> list[str]:
    ids = trials["trial_id"]
    out = _duplicates("trials.trial_id", ids)
    out += _vocabulary(
        "trials.lick_side_instructed", trials["lick_side_instructed"], LICK_SIDES_INSTRUCTED
    )
    out += _vocabulary("trials.lick_side_actual", trials["lick_side_actual"], LICK_SIDES_ACTUAL)
    out += _vocabulary("trials.outcome", trials["outcome"], OUTCOMES)
    out += _vocabulary("trials.performing", trials["performing"], PERFORMING)
    site = trials["perturbation_site"]
    if np.any(site == ""):
        out.append(f'trials.perturbation_site: empty strings (use "{NO_PERTURBATION}")')
    disagree = ids[trials["perturbed"] != (site != NO_PERTURBATION)]
    if disagree.size:
        out.append(
            "trials: perturbed disagrees with perturbation_site "
            f'(perturbed must equal site != "{NO_PERTURBATION}") on trials {_sample(disagree)}'
        )
    for field in REASONED_FIELDS:
        inf = ids[np.isinf(trials[field])]
        if inf.size:
            out.append(f"trials.{field}: infinite on trials {_sample(inf)}")
    for field in ("perturbation_power", *INFERRED_FIELDS[1:], *DERIVED_FIELDS[1:]):
        negative = ids[trials[field] < 0]
        if negative.size:
            out.append(f"trials.{field}: negative on trials {_sample(negative)}")
    rises, rate = trials["light_rises_derived"], trials["modulation_hz_derived"]
    counted = np.isfinite(rises)
    fractional = ids[counted & (rises != np.round(rises))]
    if fractional.size:
        out.append(
            f"trials.light_rises_derived: not a whole number on trials {_sample(fractional)}"
        )
    mismatch = ids[np.isfinite(rate) != (counted & (rises >= 2))]
    if mismatch.size:
        out.append(
            "trials.modulation_hz_derived: must be set exactly where light_rises_derived is 2 "
            f"or more, not on trials {_sample(mismatch)}"
        )
    inferred = np.column_stack([np.isfinite(trials[f]) for f in INFERRED_FIELDS]).any(axis=1)
    derived = np.column_stack([np.isfinite(trials[f]) for f in DERIVED_FIELDS]).any(axis=1)
    mixed = ids[inferred & derived]
    if mixed.size:
        out.append(
            "trials: both *_inferred and *_derived values, which are never mixed (D-79), "
            f"on trials {_sample(mixed)}"
        )
    return out


def _nan_reason_problems(trials: Table, reasons: Table) -> list[str]:
    out = _vocabulary("nan_reasons.field", reasons["field"], frozenset(REASONED_FIELDS))
    out += _vocabulary("nan_reasons.reason", reasons["reason"], frozenset(NAN_REASONS))
    keys = list(zip(reasons["trial_id"].tolist(), reasons["field"].tolist(), strict=True))
    dup = sorted(k for k, n in Counter(keys).items() if n > 1)
    if dup:
        out.append(f"nan_reasons: duplicated (trial_id, field) rows: {_sample(dup)}")
    given = dict(zip(keys, reasons["reason"].tolist(), strict=True))
    row = {int(t): i for i, t in enumerate(trials["trial_id"].tolist())}
    unknown = sorted({t for t, _ in given if t not in row})
    if unknown:
        out.append(f"nan_reasons: trial ids not in trials: {_sample(unknown)}")
    for field in REASONED_FIELDS:
        values = trials[field]
        nan_ids = [int(t) for t in trials["trial_id"][np.isnan(values)]]
        uncoded = [t for t in nan_ids if (t, field) not in given]
        if uncoded:
            out.append(f"trials.{field}: NaN without a reason code on trials {_sample(uncoded)}")
        stored = [t for (t, f) in given if f == field and t in row and not np.isnan(values[row[t]])]
        if stored:
            out.append(f"nan_reasons: a reason for a stored {field} on trials {_sample(stored)}")
    perturbed = dict(zip(trials["trial_id"].tolist(), trials["perturbed"].tolist(), strict=True))
    for (t, field), reason in given.items():
        if t not in row:
            continue
        undisturbed = not perturbed[t]
        if (reason == "not_perturbed") != (undisturbed and field in PERTURBATION_FIELDS):
            out.append(
                f"nan_reasons: trial {t} {field} has reason {reason!r}. "
                '"not_perturbed" is the reason for, and only for, the perturbation fields '
                "of undisturbed trials"
            )
    for field in PERTURBATION_FIELDS:
        timed = trials["trial_id"][~trials["perturbed"] & ~np.isnan(trials[field])]
        if timed.size:
            out.append(f"trials.{field}: set on undisturbed trials {_sample(timed)}")
    return out


def units_recording(
    trial_ids: npt.NDArray[Any],
    spike_unit_index: npt.NDArray[np.int64],
    spike_trial_id: npt.NDArray[np.int64],
    n_units: int,
) -> npt.NDArray[np.int64]:
    """For each trial id, the units whose recording span covers it (D-72).

    A unit's recording span runs from the first to the last trial holding one of its
    spikes, inclusive, on the trial ids as numbers. Takes the trial ids in table order, the
    spike arrays of the format and the number of units, and returns one count per trial.
    """
    ids = np.asarray(trial_ids)
    counts = np.zeros(ids.size, dtype=np.int64)
    for u in range(n_units):
        mine = spike_trial_id[spike_unit_index == u]
        if mine.size:
            counts += (ids >= mine.min()) & (ids <= mine.max())
    return counts


def _spike_problems(session: Session, n_units: int, trial_ids: npt.NDArray[Any]) -> list[str]:
    arrays = {
        "spike_unit_index": (session.spike_unit_index, "i"),
        "spike_trial_id": (session.spike_trial_id, "i"),
        "spike_time_s": (session.spike_time_s, "f"),
    }
    out = []
    for name, (arr, kind) in arrays.items():
        if arr.ndim != 1 or arr.dtype.kind != kind:
            out.append(f"{name}: must be one-dimensional of kind {kind!r}, got {arr.dtype}")
    if out:
        return out
    lengths = {len(arr) for arr, _ in arrays.values()}
    if len(lengths) > 1:
        return ["spike arrays differ in length"]
    idx = session.spike_unit_index
    bad_unit = np.unique(idx[(idx < 0) | (idx >= n_units)])
    if bad_unit.size:
        out.append(f"spike_unit_index: outside [0, {n_units}): {_sample(bad_unit)}")
    orphan = np.setdiff1d(session.spike_trial_id, trial_ids)
    if orphan.size:
        out.append(f"spike_trial_id: trial ids not in trials: {_sample(orphan)}")
    if not np.all(np.isfinite(session.spike_time_s)):
        out.append("spike_time_s: non-finite spike times")
    if out:
        return out
    want = units_recording(trial_ids, session.spike_unit_index, session.spike_trial_id, n_units)
    wrong = trial_ids[session.trials["units_recording"] != want]
    if wrong.size:
        out.append(f"trials.units_recording: differs from the spikes on trials {_sample(wrong)}")
    return out


def problems(session: Session) -> list[str]:
    """Every rule of the common trial format that ``session`` breaks (empty when valid)."""
    out = _schema_problems("units", session.units, UNIT_FIELDS)
    out += _schema_problems("trials", session.trials, TRIAL_FIELDS)
    out += _schema_problems("nan_reasons", session.nan_reasons, NAN_REASON_FIELDS)
    if out:
        return out  # the content checks below assume the schema
    out += _unit_problems(session.units)
    out += _trial_problems(session.trials)
    out += _nan_reason_problems(session.trials, session.nan_reasons)
    out += _spike_problems(session, len(session.units), session.trials["trial_id"])
    out += _sidecar_problems(session.sidecar)
    return out


def _sidecar_problems(sidecar: Sidecar) -> list[str]:
    out = []
    if sidecar.surgery not in SURGERIES:
        out.append(f"sidecar.surgery: {sidecar.surgery!r} is not one of {sorted(SURGERIES)}")
    for name, given, wanted in (
        ("inferred_fields", sidecar.inferred_fields, INFERRED_FIELDS),
        ("derived_fields", sidecar.derived_fields, DERIVED_FIELDS),
    ):
        missing, extra = set(wanted) - set(given), set(given) - set(wanted)
        if missing or extra:
            out.append(f"sidecar.{name}: missing {sorted(missing)}, unexpected {sorted(extra)}")
        empty = sorted(k for k, v in given.items() if not v.strip())
        if empty:
            out.append(f"sidecar.{name}: no source given for {empty}")
    return out


def check(session: Session) -> None:
    """Raise ``FormatError`` listing every rule ``session`` breaks."""
    found = problems(session)
    if found:
        raise FormatError(found)


# --- reading and writing --------------------------------------------------------------------


def session_paths(directory: Path, session_id: str) -> tuple[Path, Path]:
    """The ``.npz`` and ``.json`` paths of a session in ``directory``."""
    return directory / f"{session_id}.npz", directory / f"{session_id}.json"


def _atomic_write(path: Path, write: Callable[[Any], None]) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            write(fh)
        Path(tmp).replace(path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def write_session(session: Session, directory: Path) -> tuple[Path, Path]:
    """Validate ``session`` and write it as ``<session_id>.npz`` and ``<session_id>.json``.

    Each file is written to a temporary name and renamed, and the sidecar is written last,
    so a sidecar exists only for a complete ``.npz``.
    """
    check(session)
    directory.mkdir(parents=True, exist_ok=True)
    npz, sidecar = session_paths(directory, session.sidecar.session_id)
    arrays = {key: getattr(session, key) for key in sorted(NPZ_KEYS)}
    _atomic_write(npz, lambda fh: np.savez_compressed(fh, **arrays))
    text = json.dumps(session.sidecar.model_dump(mode="json"), indent=2, sort_keys=True) + "\n"
    _atomic_write(sidecar, lambda fh: fh.write(text.encode("utf-8")))
    return npz, sidecar


def read_session(npz: Path) -> Session:
    """Read a session and its sidecar, refuse to return it unless it is valid, and return
    every trial the held-out list names with its outcome fields locked (preregistration,
    section 5). It raises ``LockError`` when the list does not match its recorded hash."""
    from intention.bio.data import lock  # noqa: PLC0415  # lock imports this module

    return lock.mask(_read_unmasked(npz))


def _read_unmasked(npz: Path) -> Session:
    """The session as stored, outcomes included. Only this module and the lock use it."""
    sidecar_path = npz.with_suffix(".json")
    try:
        sidecar = Sidecar.model_validate_json(sidecar_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise FormatError([f"{sidecar_path.name}: sidecar missing"]) from None
    except ValidationError as err:
        raise FormatError([f"{sidecar_path.name}: {err}"]) from None
    if sidecar.session_id != npz.stem:
        raise FormatError([f"{npz.name}: sidecar session_id is {sidecar.session_id!r}"])
    with np.load(npz, allow_pickle=False) as data:
        if set(data.files) != NPZ_KEYS:
            raise FormatError([f"{npz.name}: arrays must be {sorted(NPZ_KEYS)}, got {data.files}"])
        arrays = {key: data[key] for key in data.files}
    session = Session(sidecar=sidecar, **arrays)
    check(session)
    return session


def git_commit(repo: Path) -> str:
    """HEAD's commit, with ``-dirty`` when the tree has uncommitted changes."""
    try:
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return f"{head}-dirty" if status else head
