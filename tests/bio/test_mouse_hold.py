"""Tests of the mouse hold share's pieces on made-up spikes, no data file opened."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import mouse_hold as mh


def fake_session(n_trials: int = 40, n_units: int = 4, go: float = 4.7) -> Any:
    """Trials every 10 s with the go cue at `go`, units 0 and 1 firing at 10 Hz on every trial,
    unit 2 at 10 Hz on the first half only, unit 3 at 1 Hz throughout."""
    rng = np.random.default_rng(0)
    unit, trial, time = [], [], []
    for t in range(n_trials):
        for u, rate in ((0, 10.0), (1, 10.0), (2, 10.0 if t < n_trials // 2 else 0.0), (3, 1.0)):
            n = rng.poisson(rate * 6.0)
            unit += [u] * n
            trial += [t] * n
            time += rng.uniform(0, 6.0, n).tolist()
    trials = np.zeros(
        n_trials,
        dtype=[("trial_id", "<i8"), ("t_go", "<f8"), ("lick_side_instructed", "<U5"),
               ("outcome", "<U12"), ("perturbation_label_raw", "<U12"), ("perturbed", "?"),
               ("perturbation_onset_s", "<f8"), ("t_delay_start", "<f8")],
    )  # fmt: skip
    trials["trial_id"] = np.arange(n_trials)
    trials["t_go"] = go
    trials["t_delay_start"] = go - 2.0
    trials["lick_side_instructed"] = ["left" if t % 2 else "right" for t in range(n_trials)]
    trials["outcome"] = "correct"
    trials["perturbation_label_raw"] = ""
    trials["perturbation_onset_s"] = np.nan
    return SimpleNamespace(
        trials=trials,
        units=np.zeros(n_units),
        spike_unit_index=np.array(unit, dtype=np.int64),
        spike_trial_id=np.array(trial, dtype=np.int64),
        spike_time_s=np.array(time, dtype=float),
        sidecar=SimpleNamespace(
            session_id="fake_ses-1", subject_id="m1", notes="Recorded area: ALM left."
        ),
    )


def test_rates_count_spikes_in_the_window_relative_to_the_go_cue() -> None:
    sp = mh.Spikes(fake_session())
    r = sp.rates(np.arange(40), -2.0, 0.0)
    assert r.shape == (40, 4)
    assert abs(r[:, 0].mean() - 10.0) < 1.5 and abs(r[:, 3].mean() - 1.0) < 0.5
    assert r[25:, 2].max() == 0.0


def test_span_drops_a_unit_that_stops_and_trims_no_trial_for_a_steady_one() -> None:
    sp = mh.Spikes(fake_session())
    keep, ok = sp.span(np.arange(40))
    assert keep.tolist() == [True, True, False, True]
    assert ok.all()


def test_plain_halves_split_within_side_whatever_the_outcome_and_drop_a_bad_delay() -> None:
    s = fake_session()
    s.trials["outcome"][:4] = "no_response"
    s.trials["t_delay_start"][5] = s.trials["t_go"][5] - 2.3
    mask, dropped = mh.plain_mask(s)
    assert dropped == 1 and mask.sum() == 39
    h = mh.plain_halves(s)
    assert sorted(h) == [t for t in range(40) if t != 5]
    assert all(t in h for t in range(4))
    for side in ("left", "right"):
        ids = [t for t in h if s.trials["lick_side_instructed"][t] == side]
        assert abs(sum(h[t] == "axis" for t in ids) - len(ids) / 2) <= 0.5
    assert h == mh.plain_halves(s)


def test_ratio_of_means_with_a_joint_bootstrap() -> None:
    rng = np.random.default_rng(0)
    num = {f"s{k}": 2.0 for k in range(8)}
    den = {f"s{k}": 4.0 for k in range(8)}
    out = mh.ratio_boot(num, den, rng)
    assert abs(out["mean"] - 0.5) < 1e-9 and out["sessions"] == 8
    assert abs(out["interval"][0] - 0.5) < 1e-9 and abs(out["interval"][1] - 0.5) < 1e-9
    few = mh.ratio_boot({"a": 1.0, "b": 1.0}, {"a": 2.0, "b": 2.0}, rng)
    assert "not_measurable" in few
    mixed = mh.ratio_boot({"a": 1.0, "b": float("nan")}, {"a": 2.0, "b": 2.0}, rng)
    assert mixed["sessions"] == 1


def test_cluster_weights_keep_every_session_of_a_drawn_mouse() -> None:
    rng = np.random.default_rng(0)
    keys = [f"s{k}" for k in range(6)]
    clusters = {k: f"m{i // 2}" for i, k in enumerate(keys)}
    w = mh.weights(keys, clusters, rng)
    assert w.shape == (mh.RESAMPLES, 6)
    assert np.array_equal(w[:, 0], w[:, 1]) and np.array_equal(w[:, 4], w[:, 5])
    assert np.allclose(w.sum(axis=1), 6)
    plain = mh.weights(keys, None, rng)
    assert np.allclose(plain.sum(axis=1), 6)
    few = mh.ratio_boot(dict.fromkeys(keys, 1.0), dict.fromkeys(keys, 2.0), rng, clusters)
    assert "not_measurable" in few and few["mice"] == 3


def test_permutation_null_keeps_the_group_sizes_and_centres_on_0() -> None:
    rng = np.random.default_rng(0)
    dis = np.full(12, 1.0)
    plain = np.zeros(30)
    null = mh.permutation_null(dis, plain, rng)
    assert len(null) == mh.PERMUTATIONS
    assert abs(float(np.mean(null))) < 0.15 and max(null) < 1.0
    floor = mh.null_floor({"a": null, "b": null}, {"a": 2.0, "b": 2.0})
    assert 0 < floor["floor"] < 0.5 and floor["permutations"] == mh.PERMUTATIONS


def test_admission_needs_the_three_conditions() -> None:
    follow = {"mean": 0.7, "interval": [0.5, 0.9]}
    den = {"interval": [0.5, 1.5]}
    pre = {"interval": [-0.2, 0.2]}
    floor = {"floor": 0.1}
    good = mh.admission(follow, den, pre, floor)
    assert good["admitted"]
    assert not mh.admission(follow, {"interval": [-0.5, 1.5]}, pre, floor)["admitted"]
    assert not mh.admission(follow, den, {"interval": [0.1, 0.5]}, floor)["admitted"]
    assert not mh.admission(follow, den, pre, {"floor": 0.8})["admitted"]
    assert not mh.admission(follow | {"not_measurable": "x"}, den, pre, floor)["admitted"]


def test_ratio_difference_and_the_paired_form() -> None:
    rng = np.random.default_rng(0)
    a = ({f"a{k}": 3.0 for k in range(6)}, {f"a{k}": 4.0 for k in range(6)})
    b = ({f"b{k}": 1.0 for k in range(6)}, {f"b{k}": 4.0 for k in range(6)})
    out = mh.ratio_difference(a, b, rng)
    assert abs(out["difference"] - 0.5) < 1e-9 and out["above_0"]
    keys = [f"s{k}" for k in range(6)]
    paired = mh.paired_ratio_difference(
        dict.fromkeys(keys, 3.0), dict.fromkeys(keys, 1.0), dict.fromkeys(keys, 4.0), rng
    )
    assert abs(paired["difference"] - 0.5) < 1e-9 and paired["above_0"]


def test_plan_reading_needs_errors_sorted_above_one_half() -> None:
    rng = np.random.default_rng(0)
    rows = [
        {
            "session": f"s{k}",
            "state": {
                "plan": {"errors_sorted": 8, "errors": 10, "correct_sorted": 18, "correct": 20}
            },
        }
        for k in range(6)
    ]
    out = mh.plan_reading(rows, "state", rng)
    assert out["reads_plan"] and abs(out["errors_on_lick_side"]["mean"] - 0.8) < 1e-9
    for r in rows:
        r["state"]["plan"]["errors_sorted"] = 5
    assert not mh.plan_reading(rows, "state", rng)["reads_plan"]


def test_override_changes_a_design_constant_and_the_design_shows_it() -> None:
    before = mh.SD_FLOOR_HZ
    try:
        changed = mh.override(["SD_FLOOR_HZ=0.5"])
        assert changed == {"SD_FLOOR_HZ": 0.5} and mh.design()["SD_FLOOR_HZ"] == 0.5
    finally:
        mh.SD_FLOOR_HZ = before
    d = mh.design()
    assert set(d) == set(mh.DESIGN_KEYS) and d["MIN_UNITS"] == 5 and d["TEST_ONSET"] == "late"
