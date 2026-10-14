"""Inagaki et al. 2019 silicon probe sessions -> the common trial format (ADR-0010).

Source: figshare 7489253 v3, ``SiliconProbeData/**/<session>_units.mat`` (MATLAB 5.0).
Each file holds a 1 x N struct array ``unit``. The trial fields under ``Behavior`` and
``Trial_info`` are repeated in every unit, and the loader refuses a file where they
differ between units.

Every mapping below is either documented by the authors (``SiliconProbeDataStructure.docx``
in the same archive) or a loader decision listed in ``DECISIONS``. Each decision is copied
into every sidecar's notes and has an entry in docs/bio/traps.md.
"""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

import numpy as np
import numpy.typing as npt
from scipy.io import loadmat

from intention.bio.data.format import (
    NAN_REASON_FIELDS,
    NO_PERTURBATION,
    TRIAL_FIELDS,
    UNIT_FIELDS,
    Session,
    Sidecar,
    SourceFile,
    git_commit,
    table,
)
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REPO_ROOT,
    load_manifest,
    require_verified,
)

DATASET = "inagaki2019"
LOADER_VERSION = "1"
SOURCE_DIR = f"{DATASET}/SiliconProbeData"

#: Response labels in ``Behavior.Trial_types_of_response`` (documented in the docx).
#: The first letter after an optional ``EL_`` is C, I or N, and the last letter is the
#: trial's side. Value: (outcome, which lick side was taken: "same", "other" or "none").
RESPONSES: dict[str, tuple[str, str]] = {
    "C": ("correct", "same"),
    "I": ("incorrect", "other"),
    "N": ("no_response", "none"),
}
#: Laser power tokens whose value the docx states, in mW.
DOCUMENTED_POWER: dict[str, float] = {"005mW": 0.05, "01mW": 0.1, "02mW": 0.2, "03mW": 0.3}
SITES = (("Bstim_ALM", "alm_both"), ("Lstim_ALM", "alm_left"), ("Rstim_ALM", "alm_right"))

DECISIONS = (
    "D1. The trial type (Trial_info.Trial_types) gives the instructed side from its first "
    "letter and marks perturbed trials with _s_. The response label "
    "(Behavior.Trial_types_of_response) gives the outcome. Numeric codes are cross-checked "
    "against both and never used alone, because the authors' two documents disagree on "
    "codes 5 to 10 (trap T-I06).",
    "D2. An early-lick trial (EL_ prefix) has outcome early_lick, and lick_side_actual is "
    "the side the label's C or I implies (trap T-I07).",
    "D3. A trial whose labels are empty has instructed side, actual side and outcome "
    "unknown (trap T-I08).",
    "D4. A trial whose Sample_start, Delay_start and Cue_start are all exactly 0 gets NaN "
    "timings with reason placeholder_zero (trap T-I08).",
    "D5. delay_length_s = t_go - t_delay_start, measured per trial. On early-lick trials it "
    "exceeds the programmed delay (trap T-I09).",
    "D6. perturbation_site comes from the stimulus part of the trial type: Bstim_ALM is "
    "alm_both, Lstim_ALM alm_left, Rstim_ALM alm_right. A stimulus part without one of these "
    "is kept verbatim (trap T-I10).",
    "D7. perturbation_power is set only for the four power tokens the docx defines (005mW, "
    "01mW, 02mW, 03mW). Other tokens give NaN (trap T-I11).",
    "D8. Perturbation onset and offset are not stored per trial. They are NaN with reason "
    "not_recoverable on every perturbed trial (trap T-I04).",
    "D9. Spike times and task timings are used as stored, in seconds on each trial's own "
    "clock, which the format calls time from trial start (trap T-I12).",
    "D10. Units get hemisphere unknown and quality unknown, because the files state neither "
    "(traps T-I13 and T-I14).",
)


class InagakiError(ValueError):
    """A session file breaks an assumption the loader depends on."""


@dataclass(frozen=True)
class SessionFile:
    session_id: str  # file stem without "_units", e.g. "HI124_020617"
    relative: str  # path relative to data/raw/, as listed in the manifest

    @property
    def subject_id(self) -> str:
        return self.session_id.split("_")[0]

    @property
    def date_from_name(self) -> date:
        """The file name's MMDDYY date (traps T-I15 and T-I16 list where other files differ)."""
        token = self.session_id.split("_")[1]
        return datetime.strptime(token, "%m%d%y").replace(tzinfo=UTC).date()


def session_files(raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH) -> list[str]:
    """Every session file the manifest lists for this dataset, as manifest paths."""
    listed = load_manifest(manifest_path).dataset_files(DATASET)
    return [p for p in listed if p.startswith(SOURCE_DIR) and p.endswith("_units.mat")]


def describe(relative: str) -> SessionFile:
    stem = Path(relative).stem
    if not stem.endswith("_units"):
        raise InagakiError(f"{relative}: expected a <session>_units.mat file")
    return SessionFile(session_id=stem.removesuffix("_units"), relative=relative)


# --- reading the MATLAB struct --------------------------------------------------------------


def _vector(value: Any) -> npt.NDArray[Any]:
    return np.atleast_1d(np.asarray(value)).ravel()


def _labels(value: Any) -> list[str]:
    """A MATLAB cell array of strings, with empty cells as ""."""
    return [item if isinstance(item, str) else "" for item in _vector(value).tolist()]


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, np.ndarray) and a.dtype == object:
        return a.shape == np.shape(b) and all(
            _same(x, y) for x, y in zip(a.ravel(), np.asarray(b).ravel(), strict=True)
        )
    if isinstance(a, np.ndarray) and a.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def read_units(path: Path) -> npt.NDArray[Any]:
    data = loadmat(path, squeeze_me=True, struct_as_record=False, mat_dtype=True)
    units = np.atleast_1d(data["unit"])
    first = units[0]
    for k, unit in enumerate(units[1:], start=2):
        for group in ("Behavior", "Trial_info"):
            for field in getattr(first, group)._fieldnames:
                if field == "Trial_range_to_analyze":
                    continue  # differs by unit by design
                mine, theirs = getattr(first, group), getattr(unit, group)
                if not _same(getattr(mine, field), getattr(theirs, field)):
                    raise InagakiError(
                        f"{path.name}: unit {k} differs from unit 1 in {group}.{field}"
                    )
    return units


# --- trials ---------------------------------------------------------------------------------


def _side(letter: str) -> str:
    return {"l": "left", "r": "right"}[letter.lower()]


def _stimulus(trial_type: str) -> str:
    """The stimulus part of a perturbed trial type, without the side and delay tokens."""
    body = re.sub(r"^[lr]_s_", "", trial_type)
    return re.sub(r"_dd_\d+$", "", body)


def _site(stimulus: str) -> str:
    for token, site in SITES:
        if token in stimulus:
            return site
    return stimulus


def _power(stimulus: str) -> float:
    found = re.search(r"_(\d+mW)", stimulus)
    return DOCUMENTED_POWER.get(found.group(1), float("nan")) if found else float("nan")


def _outcome(response: str, instructed: str) -> tuple[str, str]:
    """(outcome, lick_side_actual) from a response label such as CR, IL, NR or EL_CL."""
    if not response:
        return "unknown", "unknown"
    match = re.fullmatch(r"(EL_)?([CIN])([RL])", response)
    if match is None:
        raise InagakiError(f"unknown response label {response!r}")
    early, kind, side = match.groups()
    if instructed != "unknown" and _side(side) != instructed:
        raise InagakiError(f"response {response!r} disagrees with instructed side {instructed}")
    outcome, taken = RESPONSES[kind]
    actual = {"same": _side(side), "other": "left" if side == "R" else "right", "none": "none"}[
        taken
    ]
    return ("early_lick" if early else outcome), actual


def build_trials(
    behavior: Any, trial_types: list[str]
) -> tuple[dict[str, list[Any]], dict[str, list[Any]]]:
    responses = _labels(behavior.Trial_types_of_response)
    sample = _vector(behavior.Sample_start).astype(float)
    delay = _vector(behavior.Delay_start).astype(float)
    cue = _vector(behavior.Cue_start).astype(float)
    n = len(trial_types)
    if not (len(responses) == sample.size == delay.size == cue.size == n):
        raise InagakiError("trial fields differ in length")
    cols: dict[str, list[Any]] = {name: [] for name in TRIAL_FIELDS}
    reasons: dict[str, list[Any]] = {name: [] for name in NAN_REASON_FIELDS}

    def nan(trial: int, field: str, reason: str) -> float:
        reasons["trial_id"].append(trial)
        reasons["field"].append(field)
        reasons["reason"].append(reason)
        return float("nan")

    for i, trial_type in enumerate(trial_types):
        trial = i + 1  # the authors' 1-based trial number, as in Trial_idx_of_spike
        instructed = _side(trial_type[0]) if trial_type else "unknown"
        outcome, actual = _outcome(responses[i], instructed)
        perturbed = "_s_" in trial_type
        stimulus = _stimulus(trial_type) if perturbed else ""
        placeholder = sample[i] == 0 and delay[i] == 0 and cue[i] == 0
        timing: dict[str, float] = {}
        for field, value in (
            ("t_sample_start", sample[i]),
            ("t_delay_start", delay[i]),
            ("t_go", cue[i]),
        ):
            if placeholder:
                timing[field] = nan(trial, field, "placeholder_zero")
            elif np.isnan(value):
                timing[field] = nan(trial, field, "not_stored")
            else:
                timing[field] = float(value)
        if np.isnan(timing["t_go"]) or np.isnan(timing["t_delay_start"]):
            reason = "placeholder_zero" if placeholder else "not_stored"
            timing["delay_length_s"] = nan(trial, "delay_length_s", reason)
        else:
            timing["delay_length_s"] = timing["t_go"] - timing["t_delay_start"]
        why = "not_recoverable" if perturbed else "not_perturbed"
        row = {
            "trial_id": trial,
            "lick_side_instructed": instructed,
            "lick_side_actual": actual,
            "outcome": outcome,
            **timing,
            "perturbed": perturbed,
            "perturbation_site": _site(stimulus) if perturbed else NO_PERTURBATION,
            "perturbation_onset_s": nan(trial, "perturbation_onset_s", why),
            "perturbation_offset_s": nan(trial, "perturbation_offset_s", why),
            "perturbation_power": _power(stimulus) if perturbed else float("nan"),
            "perturbation_label_raw": trial_type,
        }
        for name in TRIAL_FIELDS:
            cols[name].append(row[name])
    return cols, reasons


# --- one session ----------------------------------------------------------------------------


def load_session(
    relative: str,
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
    repo: Path = REPO_ROOT,
) -> Session:
    """Verify one session file against the manifest, then convert it."""
    require_verified([relative], manifest_path=manifest_path, raw_root=raw_root)
    info = describe(relative)
    units = read_units(raw_root / relative)
    first = units[0]
    trial_types = _labels(first.Trial_info.Trial_types)
    trials, reasons = build_trials(first.Behavior, trial_types)

    unit_cols: dict[str, list[Any]] = {name: [] for name in UNIT_FIELDS}
    idx: list[npt.NDArray[np.int64]] = []
    trial_ids: list[npt.NDArray[np.int64]] = []
    times: list[npt.NDArray[np.float64]] = []
    for k, unit in enumerate(units):
        unit_cols["unit_id"].append(f"{info.session_id}_u{k + 1:03d}")
        unit_cols["channel"].append(int(unit.channel))
        unit_cols["depth_um"].append(float(unit.Depth))
        unit_cols["hemisphere"].append("unknown")
        unit_cols["quality"].append("unknown")
        spike_t = _vector(unit.SpikeTimes).astype(np.float64)
        spike_tr = _vector(unit.Trial_idx_of_spike)
        if spike_tr.size != spike_t.size or not np.all(spike_tr == np.round(spike_tr)):
            raise InagakiError(f"{relative}: unit {k + 1} has malformed spike trial indices")
        idx.append(np.full(spike_t.size, k, dtype=np.int64))
        trial_ids.append(spike_tr.astype(np.int64))
        times.append(spike_t)

    manifest = load_manifest(manifest_path)
    sidecar = Sidecar(
        dataset=DATASET,
        session_id=info.session_id,
        subject_id=info.subject_id,
        session_date=info.date_from_name.isoformat(),
        source_files=(SourceFile(path=relative, sha256=manifest.files[relative].sha256),),
        loader_version=LOADER_VERSION,
        git_commit=git_commit(repo),
        created_at=datetime.now(tz=UTC),
        notes=" ".join(DECISIONS),
    )
    return Session(
        units=table(UNIT_FIELDS, unit_cols),
        trials=table(TRIAL_FIELDS, trials),
        nan_reasons=table(NAN_REASON_FIELDS, reasons),
        spike_unit_index=np.concatenate(idx),
        spike_trial_id=np.concatenate(trial_ids),
        spike_time_s=np.concatenate(times),
        sidecar=sidecar,
    )


# --- describing the raw files (for the data card) -------------------------------------------


@dataclass(frozen=True)
class RawField:
    path: str  # e.g. "unit.Behavior.Cue_start"
    matlab_class: str  # double, char, cell or struct
    files: int  # how many session files contain the field
    size: str  # MATLAB size in the example file, e.g. "1 x 489"
    example: str
    example_file: str
    values: str  # the values seen across every unit of every file, when few


def _walk(prefix: str, value: Any, out: dict[str, Any]) -> None:
    out[prefix] = value
    if isinstance(value, np.ndarray) and value.dtype.names:
        for name in value.dtype.names:
            _walk(f"{prefix}.{name}", value.flat[0][name] if value.size else np.empty(0), out)


def _class(value: Any) -> str:
    if isinstance(value, np.ndarray) and value.dtype.names:
        return "struct"
    if isinstance(value, np.ndarray) and value.dtype == object:
        return "cell"
    if isinstance(value, np.ndarray) and value.dtype.kind == "U":
        return "char"
    return "double"


def _example(value: Any) -> str:
    if isinstance(value, np.ndarray) and value.dtype.names:
        return "(struct)"
    flat = [v for v in np.asarray(value, dtype=object).ravel().tolist() if not _empty(v)]
    if not flat:
        return "(empty)"
    first = flat[0]
    if isinstance(first, np.ndarray):
        first = first.ravel()[0] if first.size else ""
    text = f"{first:.6g}" if isinstance(first, float) else str(first)
    return text if len(text) <= 60 else text[:57] + "..."


def _empty(v: Any) -> bool:
    return isinstance(v, np.ndarray) and v.size == 0


def _scalar(value: Any) -> str | None:
    """A short text for a one-element field, else None."""
    arr = np.asarray(value)
    if arr.dtype.kind == "U":
        return str(arr.ravel()[0]) if arr.size == 1 else ("" if arr.size == 0 else None)
    if arr.dtype.kind == "f" and arr.size == 1:
        return f"{float(arr.ravel()[0]):.6g}"
    return None


def raw_fields(
    relatives: list[str], *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> list[RawField]:
    """Every field path in the session files, with its class, an example and its values."""
    require_verified(relatives, manifest_path=manifest_path, raw_root=raw_root)
    first_seen: dict[str, tuple[Any, str]] = {}
    files: dict[str, int] = {}
    values: dict[str, set[str] | None] = {}
    for relative in relatives:
        data = loadmat(raw_root / relative, squeeze_me=False, struct_as_record=True, mat_dtype=True)
        units = data["unit"]
        found: dict[str, Any] = {}
        for k in range(units.size):
            per_unit: dict[str, Any] = {}
            _walk("unit", units[:, k : k + 1] if units.ndim == 2 else units[k : k + 1], per_unit)
            for path, value in per_unit.items():
                found.setdefault(path, value)
                text = _scalar(value)
                seen = values.setdefault(path, set())
                if text is None or seen is None:
                    values[path] = None
                elif len(seen) <= 6:
                    seen.add(text)
        found["unit"] = units  # the whole struct array, not one element of it
        for path, value in found.items():
            files[path] = files.get(path, 0) + 1
            first_seen.setdefault(path, (value, relative))
    out = []
    for path, (value, relative) in first_seen.items():
        seen = values.get(path)
        shown = ""
        if seen is not None and path != "unit":
            shown = ", ".join(sorted(seen)) if len(seen) <= 6 else "more than 6 distinct values"
        out.append(
            RawField(
                path=path,
                matlab_class=_class(value),
                files=files[path],
                size=" x ".join(str(d) for d in np.shape(value)),
                example=_example(value),
                example_file=relative,
                values=shown,
            )
        )
    return out


def si_unit_counts(
    relatives: list[str], *, raw_root: Path = RAW_ROOT, manifest_path: Path = MANIFEST_PATH
) -> dict[str, int]:
    """Session name -> "All units" from the authors' SI tables (xlsx, read without openpyxl)."""
    require_verified(relatives, manifest_path=manifest_path, raw_root=raw_root)
    counts: dict[str, int] = {}
    for relative in relatives:
        rows = read_xlsx(raw_root / relative)
        for row in rows:
            name, units = row.get("A", ""), row.get("B", "")
            if re.fullmatch(r"[A-Z]+\d+_\d{6}", name) and units.replace(".", "", 1).isdigit():
                counts[name] = int(float(units))
    return counts


def read_xlsx(path: Path) -> list[dict[str, str]]:
    """The first sheet of an .xlsx file as rows of column letter -> text."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as zf:
        shared = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ElementTree.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{ns['m']}}}t")))
        sheet = ElementTree.fromstring(zf.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter(f"{{{ns['m']}}}row"):
        cells: dict[str, str] = {}
        for cell in row.findall("m:c", ns):
            v = cell.find("m:v", ns)
            text = v.text or "" if v is not None else ""
            if cell.get("t") == "s" and text:
                text = shared[int(text)]
            cells[re.sub(r"\d+", "", cell.get("r", ""))] = text.strip()
        rows.append(cells)
    return rows
