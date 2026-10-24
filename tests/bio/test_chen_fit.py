"""The v2 fit on Chen 2021, the stages that read no outcome (#159): the fit half's rows, the
recovery groups, a session's preparation on synthetic Chen-like sessions, which must read no
score-half trial and call nothing that returns an outcome, and the same check on the fit's own
record once it exists."""

from __future__ import annotations

import gzip
import json
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pytest

from intention.bio.data import chen2021, lock
from intention.bio.data.format import (
    DERIVED_FIELDS,
    INFERRED_FIELDS,
    NAN_REASON_FIELDS,
    TRIAL_FIELDS,
    UNIT_FIELDS,
    Session,
    Sidecar,
    table,
)
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import chen, reading
from intention.bio.score import heldout

NAN = float("nan")
RECORD = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"


def chen_like(
    sid: str, seed: int, trials: int = 160, units: int = 45, task: str = "Standard task"
) -> Session:
    """A synthetic session in Chen's layout: the 1.3 s sample and 1.7 s delay, silenced trials
    at the three ALM sites with the light measured from the delay's start, 0.6 s at full power
    and a 0.2 s ramp, their outcomes locked as Chen's processed files hold them, and units whose
    rates follow a position that moves toward the trial's side through the sample and delay and
    diffuses, so that the multi-lag line has a positive slope."""
    rng = np.random.default_rng(seed)
    side = rng.choice(["left", "right"], size=trials)
    silenced = np.zeros(trials, dtype=bool)
    silenced[rng.choice(trials, size=trials * 2 // 5, replace=False)] = True
    site = np.where(silenced, rng.choice(list(chen.SITES), size=trials), "none")
    good = rng.random(trials) < 0.85
    other = np.where(side == "left", "right", "left")
    outcome = np.where(silenced, "locked", np.where(good, "correct", "incorrect"))
    actual = np.where(silenced, "locked", np.where(good, side, other))
    sample, delay, go = 0.57, 1.87, 3.57
    lit = {"onset": np.where(silenced, delay, NAN), "full": np.where(silenced, 0.6, NAN),
           "ramp": np.where(silenced, 0.2, NAN)}  # fmt: skip
    nan = np.full(trials, NAN)
    cols: dict[str, Any] = {
        "trial_id": np.arange(1, trials + 1),
        "lick_side_instructed": side,
        "lick_side_actual": actual,
        "outcome": outcome,
        "performing": np.full(trials, "yes"),
        "units_recording": np.full(trials, units),
        "t_sample_start": np.full(trials, sample),
        "t_delay_start": np.full(trials, delay),
        "t_go": np.full(trials, go),
        "delay_length_s": np.full(trials, go - delay),
        "perturbed": silenced,
        "perturbation_site": site,
        "perturbation_onset_s": nan,
        "perturbation_offset_s": nan,
        "perturbation_onset_s_inferred": nan,
        "perturbation_full_power_s_inferred": nan,
        "perturbation_ramp_s_inferred": nan,
        "modulation_hz_inferred": nan,
        "perturbation_power": nan,
        "perturbation_onset_s_derived": lit["onset"],
        "perturbation_full_power_s_derived": lit["full"],
        "perturbation_ramp_s_derived": lit["ramp"],
        "perturbation_power_derived": nan,
        "light_rises_derived": nan,
        "modulation_hz_derived": nan,
        "perturbation_label_raw": site,
    }
    assert set(cols) == set(TRIAL_FIELDS)
    sign = rng.choice([-1.0, 1.0], size=units)
    base = rng.uniform(3, 15, size=units)
    depth = rng.uniform(2, 10, size=units)
    edges = np.arange(0.0, go + 0.5, 0.01)
    during = (edges[:-1] >= sample) & (edges[:-1] <= go)
    ramp = np.clip((edges[:-1] - sample) / 1.0, 0.0, 1.0) * during
    s = np.where(side == "right", 1.0, -1.0)
    walk = np.cumsum(
        rng.normal(0.0, 0.6 * np.sqrt(0.01), size=(trials, ramp.size)) * during, axis=1
    )
    x = s[:, None] * ramp[None, :] + walk  # each trial's position, drifting about its side
    rate = base[:, None, None] + depth[:, None, None] * sign[:, None, None] * x[None]
    counts = rng.poisson(np.maximum(rate, 0.5) * 0.01)
    unit, trial, k = np.nonzero(counts)
    reps = counts[unit, trial, k]
    unit, trial, k = (np.repeat(x, reps) for x in (unit, trial, k))
    times = edges[k] + rng.uniform(0, 0.01, size=k.size)
    return Session(
        units=table(UNIT_FIELDS, {
            "unit_id": [f"{sid}_u{u}" for u in range(units)],
            "channel": list(range(units)),
            "depth_um": [500.0] * units,
            "hemisphere": ["left" if u % 2 else "right" for u in range(units)],
            "quality": ["good"] * units,
            "cell_type": ["pyramidal"] * units,
        }),
        trials=table(TRIAL_FIELDS, cols),
        nan_reasons=table(NAN_REASON_FIELDS, {"trial_id": [], "field": [], "reason": []}),
        spike_unit_index=unit.astype(np.int64),
        spike_trial_id=(trial + 1).astype(np.int64),
        spike_time_s=times.astype(np.float64),
        sidecar=Sidecar.model_validate({
            "dataset": chen.DATASET, "session_id": sid, "subject_id": "m1",
            "session_date": "2026-10-24", "opsin_status": "test", "surgery": "none",
            "source_files": [{"path": f"chen2021/{sid}.mat", "sha256": "0" * 64}],
            "loader_version": "test", "git_commit": "unknown",
            "created_at": datetime(2026, 10, 24, tzinfo=UTC), "notes": f"Task: {task}.",
            "inferred_fields": {name: "a test rule" for name in INFERRED_FIELDS},
            "derived_fields": {name: "a test rule" for name in DERIVED_FIELDS},
        }),
    )  # fmt: skip


def halves_of(session: Session) -> dict[int, str]:
    """The v2 list's split of the synthetic session's silenced trials, by v2's rule."""
    t = session.trials
    silenced = t[t["perturbed"].astype(bool)]
    return lock.split(chen.DATASET, session.sidecar.session_id, silenced, lock.V2_CONDITION)


@pytest.fixture
def no_outcome(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every function that returns a listed trial's outcome fails the test if it is called."""

    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("an outcome function was called")

    monkeypatch.setattr(lock, "listed_outcomes", refuse)
    monkeypatch.setattr(chen2021, "_unblinded_outcomes", refuse)
    monkeypatch.setattr(heldout, "score_held_out", refuse)


def test_the_fit_half_follows_the_list_and_the_steps() -> None:
    s = chen_like("syn1", 1)
    halves = halves_of(s)
    ids = s.trials["trial_id"]
    fit_ids = sorted(t for t, h in halves.items() if h == "fit")
    rows, removed = chen.fit_half_rows(s, halves)
    assert ids[rows].tolist() == fit_ids and not any(removed.values())
    late, few = (int(np.flatnonzero(ids == t)[0]) for t in fit_ids[:2])
    s.trials["delay_length_s"][late] = 2.0
    s.trials["units_recording"][few] = 10
    rows, removed = chen.fit_half_rows(s, halves)
    assert ids[rows].tolist() == fit_ids[2:]
    assert removed["delay"] == 1 and removed["decision 5"] == 1


def test_a_list_that_disagrees_with_the_perturbed_field_is_refused() -> None:
    s = chen_like("syn1", 1)
    halves = halves_of(s)
    halves.pop(next(iter(halves)))
    with pytest.raises(ValueError, match="disagree"):
        chen.fit_half_rows(s, halves)


def test_recovery_starts_at_each_trials_own_light_off() -> None:
    starts = np.arange(60) * 0.05
    groups = chen.recovery_groups(np.array([0.9, 1.0, 2.95, 2.13]), starts, 3.0, 0.05)
    assert {c: g.tolist() for c, g in groups.items()} == {18: [0], 20: [1], 43: [3]}


def test_a_prepared_session_reads_no_score_half_trial(no_outcome: None) -> None:
    s = chen_like("syn1", 1)
    halves = halves_of(s)
    p = chen.prepare(s, halves)
    assert not p.failure, p.failure
    assert chen.touched_score_half({"sessions": [p.record]}, {"syn1": halves}) == []
    assert sorted(p.record["trial_ids"]["fit"]) == sorted(
        t for t, h in halves.items() if h == "fit"
    )
    assert p.trials is not None and p.record["sigma"] > 0
    groups = sum(e.shape[0] for e, _ in p.trials.groups)
    assert groups == p.record["recovery_trials"] + p.record["drift_trials"]


def test_the_check_finds_a_score_half_trial() -> None:
    s = chen_like("syn1", 1)
    halves = halves_of(s)
    score = next(t for t, h in halves.items() if h == "score")
    record = {"sessions": [{"session": "syn1", "trial_ids": {"undisturbed": [], "fit": [score]}}]}
    assert chen.touched_score_half(record, {"syn1": halves}) == [f"syn1/{score}"]


def test_the_fit_record_touched_no_score_half_trial() -> None:
    """Runs on the fit's own record once it is committed: no trial the fit read is in the v2
    list's score half, and every silenced trial it read is in the fit half."""
    if not RECORD.is_file():
        pytest.skip("the Chen fit has not run, so there is no record to check")
    with gzip.open(RECORD, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    assert record["list_sha256"] == lock.recorded_v2_sha256()
    halves: dict[str, dict[int, str]] = {}
    for line in lock.V2_LIST_FILE.read_text(encoding="utf-8").splitlines()[1:]:
        _, session, trial, half = line.split("\t")
        halves.setdefault(session, {})[int(trial)] = half
    assert chen.touched_score_half(record, halves) == []


@pytest.mark.slow
def test_the_pooled_fit_runs_on_synthetic_sessions(no_outcome: None) -> None:
    prepared = [chen.prepare(s, halves_of(s)) for s in (chen_like(f"syn{i}", i) for i in range(3))]
    assert not any(p.failure for p in prepared)
    out = chen.fit(prepared)
    assert out["failure"] == "" and out["sessions"] == 3
    assert set(out["shapes"]["edf"]) == {"store", "single_well", "cue_driven"}
    assert out["shapes"]["edf"]["store"] == chen.COEFFICIENTS
    assert "both stable" in out["shapes"]["fixed_points"]["store"]


@pytest.mark.slow
@pytest.mark.data("chen2021")
def test_the_instrument_gives_the_nuisance_tables_sigma_and_r() -> None:
    from intention.bio.data.format import read_session  # noqa: PLC0415

    with gzip.open(REPO_ROOT / "reports/bio/runs/nuisance_table.json.gz", "rt") as fh:
        rows = {r["session"]: r for r in json.load(fh)["sessions"] if r["dataset"] == "chen2021"}
    sid = sorted(rows)[0]
    s = read_session(REPO_ROOT / "data" / "processed" / "chen2021" / f"{sid}.npz")
    got = reading.reading_error(s, reading.chen_rows(s)[0], dataset="chen2021", span_s=chen.SPAN_S)
    assert got["R"] == rows[sid]["R"] and got["sigma"] == rows[sid]["sigma"]
