"""The noisy networks of spec sections 19 and 20 (scripts/bio/sim_noisy.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import sim_networks as sn
import sim_noisy as sy
import sim_readings as sr


@pytest.fixture
def tmp_variant(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(sn, "WEIGHTS", tmp_path / "data")
    monkeypatch.setattr(sn, "RECORDS", tmp_path / "reports")
    return tmp_path


def test_the_levels_and_the_targets_are_the_declared_ones() -> None:
    assert [round(x, 3) for x in sy.LEVELS] == [0.223, 0.316, 0.447, 0.632, 0.894, 1.264,
                                                 1.788, 2.528]  # fmt: skip
    assert round(sy.share_of_gap("mouse", 1.1155), 3) == 0.727
    assert round(sy.share_of_gap("monkey", 0.685), 2) == 0.43
    assert round(sy.share_of_gap("monkey", 0.08), 2) == 0.05
    assert round(sy.share_of_gap("monkey", 0.97), 2) == 0.60
    assert sy.span_bins("mouse") == 17 and sy.span_bins("monkey") == 25


def test_the_unit_noise_follows_the_network() -> None:
    net = sn.LeakyRNN(1, 64)
    b = sn.make_batch("mouse", np.random.default_rng(0), 64)
    assert abs(float(sn.noise_for(net, b, np.random.default_rng(1)).std()) - sn.SIGMA_REC) < 0.01
    net.sigma_rec = 1.0
    assert abs(float(sn.noise_for(net, b, np.random.default_rng(1)).std()) - 1.0) < 0.02


def test_the_quiet_paths_are_unchanged() -> None:
    assert sn.VARIANT == ""
    assert sn.WEIGHTS == sn.REPO / "data" / "sim"
    assert sn.RECORDS == sn.REPO / "reports" / "bio" / "sim"
    assert sn.sigma_for("mouse") == sn.SIGMA_REC


def test_the_noisy_variant_reads_its_chosen_level(
    tmp_variant: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sn, "VARIANT", "noisy")
    sn.RECORDS.mkdir(parents=True)
    (sn.RECORDS / "calibration_mouse.json").write_text(json.dumps({"chosen_sigma": 0.9}))
    assert sn.sigma_for("mouse") == 0.9


def lv(tag: str, sigma: float, share: float | None = None, reading: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {"tag": tag, "sigma": sigma, "status": "trained"}
    if share is not None:
        out["share_of_gap"] = share
    if reading:
        out["reading"] = reading
    return out


def test_the_choice_is_nearest_in_log_and_the_bracket_interpolates() -> None:
    levels = [lv("j1", 0.2, 0.2), lv("j2", 0.4, 0.5), lv("j3", 0.8, 1.0)]
    best = sy.choose("mouse", levels)
    assert best is not None and best["tag"] == "j3"  # log(1/0.73) < log(0.73/0.5)
    mid = sy.bracket("mouse", levels)
    assert mid is not None and 0.4 < mid < 0.8
    expect = np.exp(np.log(0.4) + np.log(0.73 / 0.5) / np.log(2.0) * np.log(2.0))
    assert abs(mid - expect) < 1e-9
    assert sy.bracket("mouse", [lv("j1", 0.2, 0.2), lv("j2", 0.4, 0.5)]) is None
    assert sy.choose("mouse", [lv("j1", 0.2, reading=sy.NOT_TRAINABLE)]) is None
    edge = [lv("j1", 0.2, 0.1) | {"s_at_table_edge": True}, lv("j2", 0.4, 1.0)]
    assert sy.bracket("mouse", edge) is None
    only = sy.choose("mouse", edge)
    assert only is not None and only["tag"] == "j2"
    assert sy.choose("mouse", edge[:1]) is None


def small(**extra: Any) -> dict[str, Any]:
    return {"units": 8, "max_steps": 4, "check_every": 2, "test_trials": 64, "n": 400,
            "resamples": 5, "table": sr.table_for(sy.span_bins("monkey"), coarse=True),
            **extra}  # fmt: skip


def test_a_level_not_at_the_bar_is_dropped_and_the_climb_stops(tmp_variant: Path) -> None:
    rec = sy.calibrate("monkey", 3600.0, **small(power=lambda: True))
    assert [x["tag"] for x in rec["levels"]] == ["j1"]
    assert rec["levels"][0]["reading"] == sy.NOT_TRAINABLE
    assert rec["chosen"] == "no level trained and read inside the table"
    again = sy.calibrate("monkey", 3600.0, **small(power=lambda: True))
    assert again == rec


def test_a_trained_level_is_read_and_seed_1_is_its_run(
    tmp_variant: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sn, "TRAINED_SHARE", 0.0)

    def fake(net: sn.LeakyRNN, task: str, table: Any, **kw: Any) -> dict[str, Any]:
        return {"share_of_gap": net.sigma_rec}  # a share that climbs with the noise

    monkeypatch.setattr(sy, "wandering", fake)
    rec = sy.calibrate("monkey", 3600.0, **small(power=lambda: True))
    assert [x["tag"] for x in rec["levels"]] == ["j1", "j2", "j3", "mid"]
    read = rec["levels"]
    assert all(x["train"]["status"] == "trained" for x in read)
    assert 0.316 < read[3]["sigma"] < 0.447 and abs(read[3]["sigma"] - 0.43) < 1e-9
    assert rec["chosen_tag"] == "mid" and rec["chosen_sigma"] == read[3]["sigma"]
    saved = torch.load(sn.WEIGHTS / "monkey_seed1.pt", weights_only=True)
    cal = torch.load(sn.WEIGHTS / "calibration" / f"monkey_{rec['chosen_tag']}.pt",
                     weights_only=True)  # fmt: skip
    assert all(torch.equal(saved[k], cal[k]) for k in saved)
    train = json.loads((sn.RECORDS / "train_monkey_seed1.json").read_text())
    assert train["sigma_rec"] == rec["chosen_sigma"]
    shares = [x["share_of_gap"] for x in read]
    assert rec["chosen_share_of_gap"] in shares


def test_a_level_trained_before_a_failed_reading_is_read_not_trained_on(
    tmp_variant: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sn, "TRAINED_SHARE", 0.0)

    def broken(*a: Any, **kw: Any) -> dict[str, Any]:
        raise RuntimeError

    monkeypatch.setattr(sy, "wandering", broken)
    kw = small(power=lambda: True)
    table = kw.pop("table")
    with pytest.raises(RuntimeError):
        sy.level_run("monkey", 0.3, "j2", table=table, block_s=600.0, **kw)
    first = torch.load(sn.WEIGHTS / "calibration" / "monkey_j2.pt", weights_only=True)
    monkeypatch.setattr(sy, "wandering", lambda *a, **k: {"share_of_gap": 0.2})

    def no_training(*a: Any, **kw: Any) -> dict[str, Any]:
        raise AssertionError

    monkeypatch.setattr(sn, "train", no_training)
    got = sy.level_run("monkey", 0.3, "j2", table=table, block_s=600.0, **kw)
    assert got["status"] == "trained" and got["share_of_gap"] == 0.2
    again = torch.load(sn.WEIGHTS / "calibration" / "monkey_j2.pt", weights_only=True)
    assert all(torch.equal(first[k], again[k]) for k in first)


def test_the_wandering_reads_an_untrained_network_without_failing() -> None:
    net = sn.LeakyRNN(1, 8)
    net.sigma_rec = 1.0
    got = sy.wandering(net, "monkey", sr.table_for(sy.span_bins("monkey"), coarse=True), n=400,
                       resamples=5)  # fmt: skip
    assert got == {"reading": "under 2 blocks"} or {"s", "share_of_gap", "k"} <= set(got)


def test_a_level_stopped_off_mains_resumes(tmp_variant: Path) -> None:
    rec = sy.calibrate("monkey", 3600.0, **small(power=lambda: False))
    assert rec["stopped"] == "off mains" and rec["levels"] == []


def test_the_chain_starts_nothing_off_mains_or_past_the_budget(tmp_variant: Path) -> None:
    log = tmp_variant / "log.txt"
    assert sy.pipeline("mouse", sy.Chain(1e6, power=lambda: False), log) == "calibration: off mains"
    assert sy.pipeline("mouse", sy.Chain(10.0, power=lambda: True), log) == "calibration: budget"
    assert not log.exists()


def test_on_battery_a_level_pauses_below_the_floor(tmp_variant: Path) -> None:
    rec = sy.calibrate("monkey", float("inf"), battery=True, **small(power=lambda: False))
    assert rec["stopped"] == "low charge" and rec["levels"] == []


def test_on_battery_the_chain_waits_for_the_charge(monkeypatch: pytest.MonkeyPatch,
                                                   tmp_path: Path) -> None:  # fmt: skip
    monkeypatch.setattr(sy, "POLL_S", 0.0)
    answers = iter([False, False, True, True])
    chain = sy.Chain(float("inf"), power=lambda: next(answers), wait=True)
    assert chain.step("small", ["-c", "pass"], tmp_path / "log.txt") == "ok"


def test_on_battery_calibration_runs_block_after_block(
    tmp_variant: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = sn.RECORDS / "calibration_mouse.json"
    sn.RECORDS.mkdir(parents=True)
    ends = iter([{"stopped": "block"}, {"stopped": "low charge"}, {"chosen_sigma": 1.0}])
    calls: list[list[str]] = []

    def fake_step(kind: str, args: list[str], log: Path) -> str:
        calls.append(args)
        path.write_text(json.dumps(next(ends)))
        return "ok"

    chain = sy.Chain(float("inf"), power=lambda: True, wait=True)
    monkeypatch.setattr(chain, "step", fake_step)
    assert sy.calibration_step("mouse", chain, tmp_variant / "log", battery=True) == "chosen"
    assert len(calls) == 3 and all(c[-1] == "battery" for c in calls)
    path.unlink()
    ends = iter([{"stopped": "block"}])
    assert sy.calibration_step("mouse", chain, tmp_variant / "log", battery=False) == (
        "calibration: block"
    )


def test_the_comparison_per_network_and_over_five(tmp_variant: Path) -> None:
    sn.RECORDS.mkdir(parents=True)
    nets = []
    for seed in range(1, 6):
        k = 2.0 + 0.1 * seed
        b = {"together": {"readable": True, "k": k, "k_ci": [k - 1.0, k + 1.0]}}
        (sn.RECORDS / f"read_mouse_seed{seed}.json").write_text(json.dumps({"b": b}))
        c = k + (0.2 if seed < 5 else 3.0)
        nets.append({"seed": seed, "together": {"readable": True, "c_per_s": c,
                                                "c_ci_per_s": [c - 0.5, c + 0.5]}})  # fmt: skip
    (sn.RECORDS / "contraction_mouse.json").write_text(json.dumps({"networks": nets}))
    out = sy.compare("mouse")
    assert [x["agree"] for x in out["networks"]] == [True] * 4 + [False]
    assert out["over_five"]["readable"] == [5, 5]
    assert out["over_five"]["agree"] is False
