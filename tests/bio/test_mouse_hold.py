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


def test_plain_halves_split_within_side_and_are_seeded() -> None:
    s = fake_session()
    h = mh.plain_halves(s)
    assert sorted(h) == list(range(40))
    for side in ("left", "right"):
        ids = [t for t in h if s.trials["lick_side_instructed"][t] == side]
        assert sum(h[t] == "axis" for t in ids) == 10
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


def test_admission_needs_both_inputs_to_have_moved_the_state() -> None:
    rng = np.random.default_rng(0)
    real = {f"s{k}": 1.0 + 0.1 * k for k in range(8)}
    sham = {f"s{k}": 0.0 for k in range(8)}
    good = mh.admission(real, sham, {"interval": [0.5, 1.5]}, rng)
    assert good["admitted"] and good["denominator_above_0"]
    dead = mh.admission(real, sham, {"interval": [-0.5, 1.5]}, rng)
    assert not dead["admitted"]
    same = mh.admission(real, real, {"interval": [0.5, 1.5]}, rng)
    assert not same["admitted"]


def test_ratio_difference_resamples_each_group() -> None:
    rng = np.random.default_rng(0)
    a = ({f"a{k}": 3.0 for k in range(6)}, {f"a{k}": 4.0 for k in range(6)})
    b = ({f"b{k}": 1.0 for k in range(6)}, {f"b{k}": 4.0 for k in range(6)})
    out = mh.ratio_difference(a, b, rng)
    assert abs(out["difference"] - 0.5) < 1e-9 and out["above_0"]


def test_design_lists_every_key() -> None:
    d = mh.design()
    assert set(d) == set(mh.DESIGN_KEYS) and d["MIN_UNITS"] == 5 and d["READ_TO_S"] == 0.8
