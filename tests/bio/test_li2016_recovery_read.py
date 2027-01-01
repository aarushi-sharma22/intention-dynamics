"""The reading of the Li 2016 recovery test: the same numbers as the twins' reading on a twin set,
a planted share recovered from synthetic spikes with the score half left out, and the guard on
the ledger. No data file is read."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "bio"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("li_read", SCRIPTS / "li2016_recovery_read.py")
assert spec is not None and spec.loader is not None
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)
tw = rd.tw


def test_share_matches_the_twins_reading_on_a_twin_set() -> None:
    rows = [{"mouse": m, "still": 30, "lit": 10, "r": 1.5} for m in ("a", "a", "b", "b", "c", "c")]
    k, s, v0 = 3.375, 1.1155, 0.2
    want = tw.one_set(rows, k, s, v0, np.random.default_rng(5))["none"]
    rng = np.random.default_rng(5)
    still = np.array([r["still"] for r in rows])
    lit = np.array([r["lit"] for r in rows])
    n_still, n_lit = int(still.sum()), int(lit.sum())
    state = np.stack(list(tw.paths((n_still, n_lit), k, s, v0, rng)), axis=1)
    who_still = np.repeat(np.arange(len(rows)), still)
    who_lit = np.repeat(np.arange(len(rows)), lit)
    r = np.array([row["r"] for row in rows])
    bins = state.shape[1]
    reads = state[:n_still] + r[who_still, None] * rng.standard_normal((n_still, bins))
    lit_reads = state[n_still + n_lit :] + r[who_lit, None] * rng.standard_normal((n_lit, bins))
    parts = [{"mouse": row["mouse"], "still": reads[who_still == i],
              "unit": float(reads[who_still == i].mean()), "lit": lit_reads[who_lit == i],
              "lit_code": np.full(row["lit"], 4)} for i, row in enumerate(rows)]  # fmt: skip
    got = rd.share(parts, (4,), np.random.default_rng(0))
    assert got is not None
    assert got["pooled_over_sessions"] == pytest.approx(want["last"])
    assert got["mouse_interval"] == pytest.approx(want["mice"])
    assert got["share_last_400ms"] == pytest.approx(sum(want["mice"]) / 2)
    assert got["share_at_go"] == pytest.approx(want["at_go"])
    assert (got["time_to_80_s"] or np.inf) == pytest.approx(want["stays"])
    assert (got["li_rule_s"] or np.inf) == pytest.approx(want["first"])
    assert got["mice"] == 3 and got["sessions"] == 6 and got["lit_trials"] == 60
    assert rd.share(parts, (8,), np.random.default_rng(0)) is None


def fake_session(subject: str, seed: int) -> tuple[Any, dict[int, str]]:
    """120 undisturbed trials with the state at 1 through the delay, 20 fit-half trials of code 4
    with it at 0.6, 20 score-half trials of code 4 with it at -1, and 10 fit-half trials of code
    6, which the read never names, at -1. Units fire at 20 Hz plus 8 Hz times their sign, the
    side and the state."""
    rng = np.random.default_rng(seed)
    n_units, delay_start = 16, 2.0
    sign = np.where(np.arange(n_units) % 2, 1.0, -1.0)
    kinds = ["still"] * 120 + ["fit"] * 20 + ["score"] * 20 + ["other"] * 10
    level = {"still": 1.0, "fit": 0.6, "score": -1.0, "other": -1.0}
    trials = np.zeros(len(kinds), dtype=[
        ("trial_id", "<i8"), ("t_go", "<f8"), ("t_delay_start", "<f8"),
        ("lick_side_instructed", "<U5"), ("outcome", "<U12"), ("perturbed", "?"),
        ("perturbation_label_raw", "<U40")])  # fmt: skip
    unit, trial, times = [], [], []
    for i, kind in enumerate(kinds):
        side = 1.0 if i % 2 else -1.0
        trials[i] = (i + 1, delay_start + rd.T, delay_start, "right" if side > 0 else "left",
                     "incorrect" if kind == "still" and i % 3 == 0 else
                     ("correct" if kind == "still" else "locked"), kind != "still",
                     {"still": "", "fit": '"4"--left ALM', "score": '"4"--left ALM',
                      "other": '"6"--both ALM'}[kind])  # fmt: skip
        rate = 20.0 + 8.0 * sign * side * level[kind]
        for u in range(n_units):
            n = rng.poisson(rate[u] * rd.T)
            unit += [u] * n
            trial += [i + 1] * n
            times += (delay_start + rng.uniform(0, rd.T, n)).tolist()
    halves = {i + 1: ("score" if k == "score" else "fit") for i, k in enumerate(kinds)
              if k != "still"}  # fmt: skip
    session = SimpleNamespace(
        trials=trials, units={"unit_id": np.arange(n_units)},
        spike_unit_index=np.array(unit, dtype=np.int64),
        spike_trial_id=np.array(trial, dtype=np.int64), spike_time_s=np.array(times),
        sidecar=SimpleNamespace(session_id=f"{subject}_20140101", subject_id=subject),
    )  # fmt: skip
    return session, halves


def test_a_planted_share_is_read_and_the_score_half_is_left_out() -> None:
    parts = []
    for n, subject in enumerate(("m1", "m2", "m3")):
        session, halves = fake_session(subject, n)
        part = rd.still_part(session)
        assert "dropped" not in part and part["unit"] > 0
        part.update(rd.lit_part(session, part, halves))
        assert part["lit"].shape[0] == 20  # the fit half of code 4 alone
        assert set(part["lit_code"].tolist()) == {4}
        parts.append(part)
    got = rd.share(parts, (4,), np.random.default_rng(0))
    assert got is not None and got["mice"] == 3
    assert got["share_last_400ms"] == pytest.approx(0.6, abs=0.08)
    assert got["pooled_over_sessions"] == pytest.approx(0.6, abs=0.08)
    assert rd.share(parts, (6,), np.random.default_rng(0)) is None


def test_the_read_refuses_without_a_ruling_naming_li_2016_and_score() -> None:
    ledger = "\n".join([
        "| D-508 | 2026-12-28 | Li 2016 score | Aarushi | x | D-1 |",
        "| D-509 | 2026-12-28 | Li 2016 points 3 and 4 | Aarushi | x | D-1 |",
        "| D-510 | 2026-12-29 | Li 2016, score opens the fit half | Aarushi | x | D-1 |",
    ])  # fmt: skip
    for row in ("D-508", "D-509", "D-511", "509"):
        with pytest.raises(SystemExit):
            rd.ruled(ledger, row)
    assert rd.ruled(ledger, "D-510").startswith("| D-510 |")


def test_the_interval_against_the_forecast() -> None:
    assert rd.against((0.68, 0.9), 0.545, 0.670) == "wholly above"
    assert rd.against((0.3, 0.54), 0.545, 0.670) == "wholly below"
    assert rd.against((0.6, 0.9), 0.545, 0.670) == "overlaps"
    assert rd.against(None, 0.545, 0.670) == "no interval"


def test_the_plan_opens_nothing_and_matches_the_twins_sizes() -> None:
    plan = rd.plan_rows()
    assert len(plan) == 38 and len({r["mouse"] for r in plan}) == 10
    assert sum(r["lit"]["code 4"] for r in plan) == 482
    assert sum(r["lit"]["codes 4 and 8"] for r in plan) == 601
    assert sum(r["still"] for r in plan) == 3321
