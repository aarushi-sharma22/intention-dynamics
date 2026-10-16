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
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree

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

DATASET = "inagaki2019"
LOADER_VERSION = "8"
SOURCE_DIR = f"{DATASET}/SiliconProbeData"

#: Response labels in ``Behavior.Trial_types_of_response`` (documented in the docx).
#: The first letter after an optional ``EL_`` is C, I or N, and the last letter is the
#: trial's side. Value: (outcome, which lick side was taken: "same", "other" or "none").
RESPONSES: dict[str, tuple[str, str]] = {
    "C": ("correct", "same"),
    "I": ("incorrect", "other"),
    "N": ("no_response", "none"),
}
#: The docx's numeric ID of each response label. An empty label carries 0 (T-I06).
RESPONSE_CODES: dict[str, int] = {
    "CR": 1, "CL": 2, "IR": 3, "IL": 4, "NR": 5, "NL": 6,
    "EL_CR": 7, "EL_CL": 8, "EL_IR": 9, "EL_IL": 10, "": 0,
}  # fmt: skip
#: Laser power tokens whose value the docx states, in mW.
DOCUMENTED_POWER: dict[str, float] = {"005mW": 0.05, "01mW": 0.1, "02mW": 0.2, "03mW": 0.3}
SITES = (("Bstim_ALM", "alm_both"), ("Lstim_ALM", "alm_left"), ("Rstim_ALM", "alm_right"))

#: Inferred perturbation timing, ruled in D-38 (trap T-I04). The numbers are the paper's,
#: quoted from the two sources below, and apply only to half_delay labels with dur1000.
FULL_POWER_S = 0.6
RAMP_S = 0.4
LATTER_ONSET_S = 1.0  # half_delay_latter starts this long after Delay_start
#: The light's modulation rate as the preprint states it for the same labels (D-79).
MODULATION_HZ = 40.0
_SOURCES = (
    'Sources: bioRxiv 10.1101/203448 v3, Methods, Photoinhibition ("we photostimulated for '
    "0.6 s (40 Hz photostimulation with a sinusoidal temporal profile) with 0.4 s ramping "
    "down, starting at the beginning of the delay epoch or 1.0 s after the beginning of the "
    'delay epoch"), and Nature 566, 212-217, Extended Data Fig. 7a ("Photoinhibition '
    "started at the onset of the delay epoch (-2 s to the go cue) or at the middle of the "
    "delay epoch (-1 s to the go cue) and lasted for 600 ms with additional 400 ms ramping "
    'down").'
)
_TRIALS_RULED = (
    "on trials whose label holds half_delay and dur1000 and whose outcome is not early_lick. "
    "Every other perturbed trial is NaN with a reason code."
)
INFERRED_SOURCES: dict[str, str] = {
    "perturbation_onset_s_inferred": (
        "Rule D-38: Delay_start for half_delay labels and Delay_start + 1.0 s for "
        f"half_delay_latter labels, {_TRIALS_RULED} {_SOURCES}"
    ),
    "perturbation_full_power_s_inferred": f"Rule D-38: 0.6 s, {_TRIALS_RULED} {_SOURCES}",
    "perturbation_ramp_s_inferred": f"Rule D-38: 0.4 s, {_TRIALS_RULED} {_SOURCES}",
    "modulation_hz_inferred": (
        "Rule D-79: 40 Hz, the rate of the light's sinusoidal profile as the paper states it, "
        "on every perturbed trial whose label holds half_delay and dur1000, whatever the "
        "outcome, because the rate belongs to the label's protocol and not to its timing. "
        "Every other perturbed trial is NaN with reason protocol_not_described. It is never "
        "taken from or written to the *_derived fields. The same Methods paragraph states "
        'how the light was spread: "We photostimulatd four spots in each hemisphere, '
        "centered on ALM (AP 2.5 mm; ML 1.5 mm) with 1 mm spacing (in total eight spots "
        "bilaterally) using scanning Galvo mirrors. We photoinhibited each spot sequentially "
        "at the rate of 5 ms per step. The laser power noted in the figures and text "
        'indicates the mean laser power per spot." '
        f"{_SOURCES}"
    ),
}
#: Inagaki 2019 stores no laser trace, so nothing is derived (D-53 applies to Li 2016).
DERIVED_SOURCES: dict[str, str] = {
    name: "Not derived. Inagaki 2019 stores no laser trace (T-I04)." for name in DERIVED_FIELDS
}

#: Trials kept in the processed files but excluded from every analysis set, applied at
#: analysis time by ``analysis_exclusions``. Rule id -> (decision, what it excludes).
ANALYSIS_EXCLUSIONS: dict[str, tuple[str, str]] = {
    "E1": ("D-39", "outcome unknown, because the raw labels are empty (T-I08)"),
    "E2": ("D-40", "the stimulus part of the label is exactly _no_sound (T-I10)"),
    "E3": ("D-41", "power 0.05 mW (token 005mW), judged ineffective by the authors (T-I25)"),
    "E4": ("D-50", "sample-period stimulation, out of Phase 1 scope (T-I10)"),
}

#: The authors' SI tables, by the folder whose sessions they list (relative to SOURCE_DIR).
SI_TABLES: dict[str, str] = {
    "FixedDelayTask": "FixedDelayTask/SI_table_2_bialteral_perturb.xlsx",
    "RandomDelayTask": "RandomDelayTask/SI_table_3_random_delay_perturb.xlsx",
}
#: opsin_status of a session whose SI table genotype names Ai32 (D-49).
AI32 = "Ai32 per SI tables"

DECISIONS = (
    "D1. The trial type (Trial_info.Trial_types) gives the instructed side from its first "
    "letter and marks perturbed trials with _s_. The response label "
    "(Behavior.Trial_types_of_response) gives the outcome. The numeric codes are never used "
    "alone. The loader refuses a file where Trial_types_of_response_vector differs from the "
    "docx ID of any label, or where stim_trial_vector is 0 on a trial with _s_ or non-zero "
    "on a trial without it (traps T-I05 and T-I06).",
    "D2. An early-lick trial (EL_ prefix) has outcome early_lick, and lick_side_actual is "
    "the side the label's C or I implies (trap T-I07).",
    "D3. A trial whose labels are empty has instructed side, actual side and outcome "
    "unknown (trap T-I08).",
    "D4. A trial whose Sample_start, Delay_start and Cue_start are all exactly 0 gets NaN "
    "timings with reason zero_in_file. The zeros are an observation, and the files do not "
    "explain them (trap T-I08, D-39).",
    "D5. delay_length_s = t_go - t_delay_start, measured per trial. On early-lick trials it "
    "exceeds the programmed delay (trap T-I09).",
    "D6. perturbation_site comes from the stimulus part of the trial type: Bstim_ALM is "
    "alm_both, Lstim_ALM alm_left, Rstim_ALM alm_right. A stimulus part without one of these "
    "is kept verbatim (trap T-I10).",
    "D7. perturbation_power is set only for the four power tokens the docx defines (005mW, "
    "01mW, 02mW, 03mW). Any other token gives NaN with reason power_token_undefined, and a "
    "label without a token gives NaN with reason no_power_token. No label is converted "
    "(trap T-I11, D-42).",
    "D8. Perturbation onset and offset are not stored per trial. They are NaN with reason "
    "not_recoverable on every perturbed trial. The three inferred timing fields hold the "
    "timing ruled in D-38, and their sources are in the sidecar's inferred_fields (trap "
    "T-I04).",
    "D9. Spike times and task timings are used as stored, in seconds on each trial's own "
    "clock, which the format calls time from trial start (trap T-I12).",
    "D10. Units get hemisphere unknown and quality unknown, because the files state neither "
    "(traps T-I13 and T-I14). Cell type is unknown, because the files state none.",
    "D11. The *_derived fields are NaN with reason no_trace on every perturbed trial, "
    "because the files hold no laser trace to derive them from. performing is not_stored, "
    "because the files hold no performing flag.",
    "D12. surgery is not_stored, because the files state no surgery (D-68).",
    "D13. units_recording counts, for each trial, the units whose first and last spike "
    "trials enclose it (D-72).",
    "D14. modulation_hz_inferred is 40 Hz, the rate the preprint's Methods state for "
    "bilateral early and late delay silencing, on every perturbed trial whose label holds "
    "half_delay and dur1000, early-lick trials included. Every other perturbed trial is NaN "
    "with reason protocol_not_described (D-79).",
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


def _power(stimulus: str) -> tuple[float, str | None]:
    """The power in mW and, for NaN, its reason code (D-42)."""
    found = re.search(r"_(\d+mW)", stimulus)
    if found is None:
        return float("nan"), "no_power_token"
    if found.group(1) not in DOCUMENTED_POWER:
        return float("nan"), "power_token_undefined"
    return DOCUMENTED_POWER[found.group(1)], None


def _inferred(stimulus: str, outcome: str, delay_start: float) -> tuple[float, ...] | str:
    """(onset, full power, ramp) by rule D-38, or the reason code for NaN."""
    if "half_delay" not in stimulus or "dur1000" not in stimulus:
        return "protocol_not_described"
    if outcome == "early_lick":
        return "early_lick_reference_unknown"
    if np.isnan(delay_start):
        return "not_stored"
    onset = delay_start + (LATTER_ONSET_S if "half_delay_latter" in stimulus else 0.0)
    return onset, FULL_POWER_S, RAMP_S


def _modulation(stimulus: str) -> float | str:
    """The light's modulation rate the paper states (D-79), or the reason code for NaN."""
    if "half_delay" not in stimulus or "dur1000" not in stimulus:
        return "protocol_not_described"
    return MODULATION_HZ


def stimulus_of(trial_type: str) -> str:
    """The stimulus part of a perturbed trial type, or "" for an undisturbed one."""
    return _stimulus(trial_type) if "_s_" in trial_type else ""


def cross_check(behavior: Any, trial_types: list[str]) -> str:
    """Loader decision D1: check the numeric codes against the text labels.

    Raises ``InagakiError`` on any disagreement and returns a note for the sidecar.
    """
    responses = _labels(behavior.Trial_types_of_response)
    codes = _vector(behavior.Trial_types_of_response_vector).astype(float)
    stim = _vector(behavior.stim_trial_vector).astype(float)
    if not (len(responses) == codes.size == stim.size == len(trial_types)):
        raise InagakiError("trial fields differ in length")
    bad_response = [
        i + 1
        for i, (label, code) in enumerate(zip(responses, codes, strict=True))
        if label not in RESPONSE_CODES or RESPONSE_CODES[label] != code
    ]
    # A perturbed trial needs a code other than 0 (NaN counts as other than 0).
    bad_stim = [
        i + 1
        for i, (kind, code) in enumerate(zip(trial_types, stim, strict=True))
        if ("_s_" in kind) == (code == 0)
    ]
    if bad_response or bad_stim:
        raise InagakiError(
            "numeric codes disagree with the labels: Trial_types_of_response_vector on "
            f"trials {bad_response[:10]}, stim_trial_vector on trials {bad_stim[:10]}"
        )
    nan_codes = int(np.isnan(stim).sum())
    return (
        f"D1 cross-check passed on {len(trial_types)} trials. Every "
        "Trial_types_of_response_vector equals the docx ID of its label, and "
        "stim_trial_vector is 0 on exactly the trials without _s_. "
        f"{nan_codes} perturbed trials carry a NaN stim_trial_vector."
    )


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


class _Reasons:
    """Collects one nan_reasons row for every NaN the loader writes."""

    def __init__(self) -> None:
        self.cols: dict[str, list[Any]] = {name: [] for name in NAN_REASON_FIELDS}

    def nan(self, trial: int, field: str, reason: str) -> float:
        self.cols["trial_id"].append(trial)
        self.cols["field"].append(field)
        self.cols["reason"].append(reason)
        return float("nan")


def _task_timing(trial: int, raw: tuple[float, float, float], why: _Reasons) -> dict[str, float]:
    """t_sample_start, t_delay_start, t_go and delay_length_s for one trial."""
    names = ("t_sample_start", "t_delay_start", "t_go")
    zeros = all(v == 0 for v in raw)
    out: dict[str, float] = {}
    for name, value in zip(names, raw, strict=True):
        if zeros:
            out[name] = why.nan(trial, name, "zero_in_file")
        elif np.isnan(value):
            out[name] = why.nan(trial, name, "not_stored")
        else:
            out[name] = float(value)
    if np.isnan(out["t_go"]) or np.isnan(out["t_delay_start"]):
        reason = "zero_in_file" if zeros else "not_stored"
        out["delay_length_s"] = why.nan(trial, "delay_length_s", reason)
    else:
        out["delay_length_s"] = out["t_go"] - out["t_delay_start"]
    return out


def _perturbation(
    trial: int, trial_type: str, outcome: str, delay_start: float, why: _Reasons
) -> dict[str, Any]:
    """The perturbation fields of one trial (D6, D7, D8 and D-38)."""
    stimulus = stimulus_of(trial_type)
    if not stimulus:
        absent = (
            "perturbation_onset_s", "perturbation_offset_s", *INFERRED_FIELDS,
            "perturbation_power", *DERIVED_FIELDS,
        )  # fmt: skip
        out: dict[str, Any] = {name: why.nan(trial, name, "not_perturbed") for name in absent}
        return {**out, "perturbed": False, "perturbation_site": NO_PERTURBATION}
    out = {
        "perturbed": True,
        "perturbation_site": _site(stimulus),
        "perturbation_onset_s": why.nan(trial, "perturbation_onset_s", "not_recoverable"),
        "perturbation_offset_s": why.nan(trial, "perturbation_offset_s", "not_recoverable"),
        **{name: why.nan(trial, name, "no_trace") for name in DERIVED_FIELDS},
    }
    rule = _inferred(stimulus, outcome, delay_start)
    for k, name in enumerate(INFERRED_FIELDS[:3]):
        out[name] = why.nan(trial, name, rule) if isinstance(rule, str) else float(rule[k])
    rate = _modulation(stimulus)
    out["modulation_hz_inferred"] = (
        why.nan(trial, "modulation_hz_inferred", rate) if isinstance(rate, str) else rate
    )
    power, power_reason = _power(stimulus)
    if power_reason is not None:
        power = why.nan(trial, "perturbation_power", power_reason)
    out["perturbation_power"] = power
    return out


def build_trials(
    behavior: Any, trial_types: list[str]
) -> tuple[dict[str, list[Any]], dict[str, list[Any]]]:
    responses = _labels(behavior.Trial_types_of_response)
    sample = _vector(behavior.Sample_start).astype(float)
    delay = _vector(behavior.Delay_start).astype(float)
    cue = _vector(behavior.Cue_start).astype(float)
    if not (len(responses) == sample.size == delay.size == cue.size == len(trial_types)):
        raise InagakiError("trial fields differ in length")
    cols: dict[str, list[Any]] = {name: [] for name in TRIAL_FIELDS}
    why = _Reasons()
    for i, trial_type in enumerate(trial_types):
        trial = i + 1  # the authors' 1-based trial number, as in Trial_idx_of_spike
        instructed = _side(trial_type[0]) if trial_type else "unknown"
        outcome, actual = _outcome(responses[i], instructed)
        timing = _task_timing(trial, (sample[i], delay[i], cue[i]), why)
        row = {
            "trial_id": trial,
            "lick_side_instructed": instructed,
            "lick_side_actual": actual,
            "outcome": outcome,
            "performing": "not_stored",
            **timing,
            **_perturbation(trial, trial_type, outcome, timing["t_delay_start"], why),
            "perturbation_label_raw": trial_type,
        }
        for name in TRIAL_FIELDS:
            if name != "units_recording":  # filled from the spikes once they are read
                cols[name].append(row[name])
    return cols, why.cols


# --- one session ----------------------------------------------------------------------------


def load_session(
    relative: str,
    *,
    raw_root: Path = RAW_ROOT,
    manifest_path: Path = MANIFEST_PATH,
    repo: Path = REPO_ROOT,
) -> Session:
    """Verify one session file against the manifest, then convert it."""
    paths = source_paths(relative)
    require_verified(paths, manifest_path=manifest_path, raw_root=raw_root)
    info = describe(relative)
    units = read_units(raw_root / relative)
    first = units[0]
    trial_types = _labels(first.Trial_info.Trial_types)
    checked = cross_check(first.Behavior, trial_types)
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
        unit_cols["cell_type"].append("unknown")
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
        opsin_status=opsin_status(info.session_id, paths[1], raw_root),
        surgery="not_stored",
        source_files=tuple(SourceFile(path=p, sha256=manifest.files[p].sha256) for p in paths),
        loader_version=LOADER_VERSION,
        git_commit=git_commit(repo),
        created_at=datetime.now(tz=UTC),
        notes=" ".join((*DECISIONS, checked)),
        inferred_fields=INFERRED_SOURCES,
        derived_fields=DERIVED_SOURCES,
    )
    trials["units_recording"] = units_recording(
        np.asarray(trials["trial_id"]),
        np.concatenate(idx),
        np.concatenate(trial_ids),
        len(unit_cols["unit_id"]),
    ).tolist()
    return Session(
        units=table(UNIT_FIELDS, unit_cols),
        trials=table(TRIAL_FIELDS, trials),
        nan_reasons=table(NAN_REASON_FIELDS, reasons),
        spike_unit_index=np.concatenate(idx),
        spike_trial_id=np.concatenate(trial_ids),
        spike_time_s=np.concatenate(times),
        sidecar=sidecar,
    )


# --- analysis-time exclusions ---------------------------------------------------------------

#: Whole sessions excluded from every analysis set. Inagaki 2019 has none.
SESSION_EXCLUSIONS: dict[str, tuple[str, str]] = {}


def session_exclusions(session: Session) -> dict[str, bool]:
    """Each rule in ``SESSION_EXCLUSIONS`` -> whether it excludes the whole session."""
    return {}


def analysis_exclusions(session: Session) -> dict[str, npt.NDArray[np.bool_]]:
    """Each rule in ``ANALYSIS_EXCLUSIONS`` -> the trials it excludes from analysis sets.

    The processed files keep every trial. Analyses apply these masks and report the counts.
    """
    t = session.trials
    stimulus = np.array([stimulus_of(str(label)) for label in t["perturbation_label_raw"]])
    masks: dict[str, npt.NDArray[np.bool_]] = {
        "E1": t["outcome"] == "unknown",
        "E2": stimulus == "_no_sound",
        "E3": np.isclose(t["perturbation_power"], DOCUMENTED_POWER["005mW"]),
        "E4": np.char.find(stimulus.astype(str), "ALM_sample") >= 0,
    }
    return masks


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


def si_table_of(relative: str) -> str:
    """The manifest path of the SI table that lists this session file's folder."""
    folder = PurePosixPath(relative).relative_to(SOURCE_DIR).parts[0]
    return f"{SOURCE_DIR}/{SI_TABLES[folder]}"


def source_paths(relative: str) -> list[str]:
    """Every raw file the loader reads for one session: the session file, then its SI table."""
    return [relative, si_table_of(relative)]


def si_genotypes(table: str, raw_root: Path = RAW_ROOT) -> dict[str, str]:
    """Session name -> the genotype cell of its row in one SI table (D-49, trap T-I28)."""
    out: dict[str, str] = {}
    for row in read_xlsx(raw_root / table):
        name = row.get("A", "")
        if re.fullmatch(r"[A-Z]+\d+_\d{6}", name):
            cells = [v for v in row.values() if re.search(r"(?i)ires-cre", v)]
            out[name] = cells[0] if cells else ""
    return out


def opsin_status(session_id: str, table: str, raw_root: Path = RAW_ROOT) -> str:
    """The session's opsin status as its SI table states it (D-49).

    The caller verifies ``table`` against the manifest before this reads it.
    """
    genotype = si_genotypes(table, raw_root).get(session_id)
    number = re.search(r"SI_table_(\d+)", table)
    which = f"SI table {number.group(1)}" if number else "the SI table"
    if genotype is None:
        return f"not determinable: {which} has no row for this session"
    if not genotype:
        return f"not determinable: {which} gives no genotype for this session"
    if "ai32" in genotype.lower():
        return AI32
    return f"unclear: {which} lists {genotype} without Ai32"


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
