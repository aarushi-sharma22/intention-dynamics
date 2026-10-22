"""Stage 1 of the real-data fit: one Inagaki session's analysis set and its counts (#128).

Every session is read through ``format.read_session``, so every listed trial's outcome fields
read ``locked`` (preregistration, section 5). The rules are those of section 4 and its
subsection The model fit's analysis set (Amendment 1, D-129). They are applied in order, and
each count is the trials a rule removes that no earlier rule removed, so the counts of a
session sum to its trials.

- E1 to E4, section 4, through ``inagaki2019.analysis_exclusions``. E1 reads the outcome, so on
  a listed trial it cannot fire: the four listed trials whose response label is empty (T-I08)
  have no inferred light off and leave at the light-off step. E5 to E8 and S1 are Li's rules and
  remove nothing here.
- Undisturbed trials whose outcome is neither correct nor incorrect. The coding direction is
  built from correct trials and the drift from correct and incorrect ones (D-89).
- Silenced trials with an early lick, whose inferred timing D-82 leaves blank. The blank's
  reason code names the class and not the lick side, which the lock protects.
- Other silenced trials without an inferred light off (D-38), the protocols no source describes.
- Trials whose delay is not the silenced trials' 2 s, the delay of the authors' 2 s panels
  (section 2, T-I17).
- Trials with fewer than 40 units recording (decision 5, applied per trial, D-72).
- Silenced trials at 0.1 mW form their own condition, a sensitivity set kept out of the primary
  outcome (decision 7).

What is left: the undisturbed correct trials, from which decision 2's training half is drawn,
the undisturbed incorrect trials, and the silenced trials at 0.2 and 0.3 mW in the fit half and
in the score half of the held-out list.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import numpy.typing as npt

from intention.bio.data import inagaki2019, lock
from intention.bio.data.format import Session

DATASET = "inagaki2019"
DELAY_S = 2.0  # the silenced trials' delay
DELAY_TOLERANCE_S = 0.01  # as Stage 2's selection
MIN_UNITS = 40  # decision 5
SENSITIVITY_POWER_MW = 0.1  # decision 7
SAMPLE_S = 1.15  # the sample epoch, sample onset to delay onset, on almost every trial

#: The steps in order, each with what it removes.
STEPS = (
    ("E1", "outcome unknown (T-I08)"),
    ("E2", "stimulus label _no_sound (T-I10)"),
    ("E3", "0.05 mW (T-I25)"),
    ("E4", "sample-period stimulation (T-I10)"),
    ("E5 to E8, S1", "Li's rules, none here"),
    ("not behaved", "undisturbed, neither correct nor incorrect (D-89)"),
    ("early lick", "silenced, early lick, so no inferred light off (D-82)"),
    ("no light off", "silenced, no inferred light off for another reason (D-38)"),
    ("delay", "delay not 2 s (section 2, T-I17)"),
    ("decision 5", "fewer than 40 units recording"),
    ("decision 7", "silenced at 0.1 mW, the sensitivity set"),
)
#: The trials left, by role.
ROLES = ("correct", "incorrect", "fit half", "score half")


@dataclass(frozen=True)
class AnalysisSet:
    """One session's analysis set: the rows of each role in its trials table, each step's
    count, the silenced trials' light times from trial start and the 0.1 mW sensitivity set."""

    session_id: str
    trials: int
    removed: dict[str, int]
    rows: dict[str, npt.NDArray[np.int64]]
    sensitivity: dict[str, npt.NDArray[np.int64]]
    onset_s: npt.NDArray[np.float64] = field(repr=False)
    full_end_s: npt.NDArray[np.float64] = field(repr=False)
    off_s: npt.NDArray[np.float64] = field(repr=False)
    power: npt.NDArray[np.float64] = field(repr=False)
    site: npt.NDArray[np.str_] = field(repr=False)

    def count(self, role: str) -> int:
        return int(self.rows[role].size)


def build(session: Session) -> AnalysisSet:
    """The analysis set of one session read through ``format.read_session``."""
    t = session.trials
    sid = session.sidecar.session_id
    n = len(t["trial_id"])
    half = lock.listed(DATASET, sid)
    halves = np.array([half.get(int(i), "") for i in t["trial_id"]])
    perturbed = t["perturbed"].astype(bool)
    if np.any(perturbed & (halves == "")) or np.any(~perturbed & (halves != "")):
        raise ValueError(f"{sid}: the held-out list and the perturbed field disagree")

    onset = t["perturbation_onset_s_inferred"].astype(float)
    full_end = onset + t["perturbation_full_power_s_inferred"]
    off = full_end + t["perturbation_ramp_s_inferred"]
    power = t["perturbation_power"].astype(float)
    delay = t["t_go"] - t["t_delay_start"]
    behaved = np.isin(t["outcome"], ["correct", "incorrect"])
    reasons = session.nan_reasons
    blank = reasons["trial_id"][
        (reasons["field"] == "perturbation_onset_s_inferred")
        & (reasons["reason"] == "early_lick_reference_unknown")
    ]
    early = np.isin(t["trial_id"], blank)

    rules = inagaki2019.analysis_exclusions(session)
    masks = {
        "E1": rules["E1"],
        "E2": rules["E2"],
        "E3": rules["E3"],
        "E4": rules["E4"],
        "E5 to E8, S1": np.zeros(n, dtype=bool),
        "not behaved": ~perturbed & ~behaved,
        "early lick": perturbed & early,
        "no light off": perturbed & ~np.isfinite(off),
        "delay": ~(np.abs(delay - DELAY_S) <= DELAY_TOLERANCE_S),
        "decision 5": t["units_recording"] < MIN_UNITS,
    }
    out = np.zeros(n, dtype=bool)
    removed: dict[str, int] = {}
    for name, _ in STEPS[:-1]:
        hit = masks[name] & ~out
        removed[name] = int(hit.sum())
        out |= hit
    weak = perturbed & np.isclose(power, SENSITIVITY_POWER_MW) & ~out
    removed["decision 7"] = int(weak.sum())

    kept = ~out & ~weak
    rows = {
        "correct": np.flatnonzero(kept & ~perturbed & (t["outcome"] == "correct")),
        "incorrect": np.flatnonzero(kept & ~perturbed & (t["outcome"] == "incorrect")),
        "fit half": np.flatnonzero(kept & perturbed & (halves == "fit")),
        "score half": np.flatnonzero(kept & perturbed & (halves == "score")),
    }
    if sum(r.size for r in rows.values()) != int(kept.sum()):
        raise ValueError(f"{sid}: a kept trial has no role")
    sensitivity = {
        "fit half": np.flatnonzero(weak & (halves == "fit")),
        "score half": np.flatnonzero(weak & (halves == "score")),
    }
    return AnalysisSet(
        sid, n, removed, {k: v.astype(np.int64) for k, v in rows.items()},
        {k: v.astype(np.int64) for k, v in sensitivity.items()},
        onset, full_end, off, power, t["perturbation_site"].astype(str),
    )  # fmt: skip


def unit_spans(session: Session) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int64]]:
    """Each unit's recording span, the first and last trial id holding one of its spikes,
    the span ``format.units_recording`` counts (D-72). A unit with no spike gets an empty span."""
    n_units = len(session.units["unit_id"])
    first = np.full(n_units, np.iinfo(np.int64).max, dtype=np.int64)
    last = np.full(n_units, np.iinfo(np.int64).min, dtype=np.int64)
    np.minimum.at(first, session.spike_unit_index, session.spike_trial_id)
    np.maximum.at(last, session.spike_unit_index, session.spike_trial_id)
    return first, last


def recording(session: Session, rows: npt.NDArray[np.int64]) -> npt.NDArray[np.bool_]:
    """Whether each unit records each of the trials ``rows``, shape (units, rows)."""
    first, last = unit_spans(session)
    ids = session.trials["trial_id"][rows].astype(np.int64)
    return (ids[None, :] >= first[:, None]) & (ids[None, :] <= last[:, None])


def base_counts(
    session: Session,
    rows: npt.NDArray[np.int64],
    start_s: npt.NDArray[np.float64],
    bins: int,
    base_s: float,
) -> npt.NDArray[np.int32]:
    """Spike counts in bins of ``base_s`` from each trial's ``start_s``, in seconds from trial
    start, shape (units, rows, bins). Spikes outside [start, start + bins * base_s) are dropped."""
    n_units = len(session.units["unit_id"])
    row_of = {int(i): k for k, i in enumerate(session.trials["trial_id"][rows].tolist())}
    trial = np.array([row_of.get(int(i), -1) for i in session.spike_trial_id], dtype=np.int64)
    use = trial >= 0
    unit, trial = session.spike_unit_index[use], trial[use]
    k = np.floor((session.spike_time_s[use] - start_s[trial]) / base_s + 1e-9).astype(np.int64)
    inside = (k >= 0) & (k < bins)
    flat = (unit[inside] * rows.size + trial[inside]) * bins + k[inside]
    out = np.bincount(flat, minlength=n_units * rows.size * bins)
    return out.reshape(n_units, rows.size, bins).astype(np.int32)
