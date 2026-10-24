"""The held-out scoring of the v2 Chen fit (#168), on synthetic Chen-like sessions: the models are
checked against the fit record, only the score half is scored, no outcome is read, a changed
sigma is refused, the cue's side follows each task's mapping, and the scoring runs once."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from test_chen_fit import chen_like, halves_of, no_outcome  # noqa: F401  # fixture

from intention.bio.fit import chen, reading
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.routes import filtered

LO, HI = -3.0, 3.0
STORE = [6.0, 4.0, 1.0, -1.0, -0.5, 0.5, 1.0, -1.0, -4.0, -6.0]
FALLING = [6.0, 4.0, 2.0, 1.0, 0.0, 0.0, -1.0, -2.0, -4.0, -6.0]


def pooled() -> dict[str, Any]:
    """A fit record's pooled part for three hand-set shapes, with their own fixed points."""
    coef = {"store": STORE, "single_well": FALLING, "cue_driven right": FALLING,
            "cue_driven left": [c - 0.5 for c in FALLING]}  # fmt: skip
    out: dict[str, Any] = {"range": [LO, HI], "shapes": {"coefficients": coef, "fixed_points": {}}}
    models = cs.models_from_unchecked(out)
    out["shapes"]["fixed_points"] = {n: filtered.fixed_points(m, LO, HI) for n, m in models.items()}
    return out


def test_the_models_are_checked_against_the_record() -> None:
    record = pooled()
    assert set(cs.models_from(record)) == set(cs.MODELS)
    changed = copy.deepcopy(record)
    changed["shapes"]["coefficients"]["store"][4] += 3.0
    with pytest.raises(ValueError, match="differ from the fit record"):
        cs.models_from(changed)


def test_the_cue_side_follows_each_tasks_mapping() -> None:
    side = np.array([1, -1, 1], dtype=np.int8)
    for task in cs.SAME_MAPPING:
        assert cs.cue_sides(side, task).tolist() == [1, -1, 1]
    for task in cs.REVERSED_MAPPING:
        assert cs.cue_sides(side, task).tolist() == [-1, 1, -1]
    with pytest.raises(ValueError):
        cs.cue_sides(side, "Some other task")


def _sigma(session: Any) -> float:
    rows, _ = reading.chen_rows(session)
    inst = reading.instrument(session, rows, dataset=chen.DATASET, span_s=chen.SPAN_S)
    assert not isinstance(inst, str)
    sigma = reading.noise(inst)["sigma"]
    assert sigma is not None
    return float(sigma)


def test_only_the_score_half_is_scored_and_no_outcome_is_read(no_outcome: None) -> None:  # noqa: F811
    s = chen_like("syn1", 1)
    halves = halves_of(s)
    models = cs.models_from(pooled())
    out = cs.score_session(s, halves, models, {"sigma": _sigma(s)})
    assert out["failure"] == ""
    score = {t for t, h in halves.items() if h == "score"}
    assert set(out["trial_ids"]) == score
    assert out["trials"] == sum(x["trials"] for x in out["sites"].values())
    assert all(np.isfinite(out[m]) for m in cs.MODELS)
    assert set(out["recovery"]) == set(chen.SITES)


def test_a_changed_sigma_is_refused() -> None:
    s = chen_like("syn1", 1)
    with pytest.raises(ValueError, match="differs from the fit record"):
        cs.score_session(s, halves_of(s), cs.models_from(pooled()), {"sigma": _sigma(s) + 1e-9})


@pytest.mark.parametrize(
    ("task", "same"),
    [("Reversed tactile stimulus task", True), ("Reversed contingency task", False)],
)
def test_a_reversed_session_scores_cue_driven_both_ways(task: str, same: bool) -> None:
    s = chen_like("syn2", 2, task=task)
    out = cs.score_session(s, halves_of(s), cs.models_from(pooled()), None)
    assert out["failure"] == ""
    assert "store" not in out and np.isfinite(out["lick"]) and np.isfinite(out["cue"])
    assert (out["lick"] == out["cue"]) is same


def test_the_fixed_point_table_counts_bins_on_each_side() -> None:
    points = {"both stable": [-1.0, 2.5], "both unstable": [0.5]}
    bins = ([-2.0, -1.5, 0.0, 1.0, 2.8], [30, 10, 40, 25, 50])
    rows = cs.fixed_point_table(points, -3.0, 3.0, bins)
    assert [r["position"] for r in rows] == [-1.0, 0.5, 2.5]
    assert [(r["bins_below"], r["bins_above"]) for r in rows] == [(1, 3), (2, 2), (3, 1)]
    assert rows[2]["from_upper_edge"] == pytest.approx(0.5)


def test_the_scoring_runs_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import importlib.util  # noqa: PLC0415

    from intention.bio.data.registry import REPO_ROOT  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location(
        "score_chen", REPO_ROOT / "scripts" / "bio" / "score_chen.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    record = tmp_path / "score.json.gz"
    record.write_text("ran", encoding="utf-8")
    monkeypatch.setattr(module, "RECORD", record)
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    assert module.main([]) == 1
