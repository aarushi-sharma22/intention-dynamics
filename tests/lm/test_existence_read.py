"""The existence test's reading end to end on small synthetic arrays: prediction finds a planted
state in the first third, and the report reads the replacement and control arrays to an outcome."""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import existence as run
import existence_read as rd

from intention.lm import existence as ex

N_L, WIDTH, PAIRS = 6, 24, 20


def _tables() -> dict[str, dict[str, list[Any]]]:
    keys = ("pair", "template", "order_first", "chosen_first", "twin", "fit", "length")
    cued: dict[str, list[Any]] = {k: [] for k in keys}
    silent: dict[str, list[Any]] = {k: [] for k in cued}
    for p in range(PAIRS):
        for k in range(20):
            for chosen_first in (True, False):
                t = k % 8
                row = (
                    f"a{p}/b{p}",
                    t,
                    k % 2 == 0,
                    chosen_first,
                    p * 100 + k,
                    t in (1, 2, 5, 7),
                    300,
                )
                for key, v in zip(cued, row, strict=True):
                    cued[key].append(v)
        for t in range(4):
            for o in range(10):
                row = (f"a{p}/b{p}", t, o % 2 == 0, True, -1, t in (2, 3), 300)
                for key, v in zip(silent, row, strict=True):
                    silent[key].append(v)
    return {"cued": cued, "silent": silent}


@pytest.fixture
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(run, "DATA", tmp_path)
    monkeypatch.setattr(rd, "DRAWS", 40)
    monkeypatch.setattr(rd, "PLANTS", 3)
    monkeypatch.setattr(rd, "BOUND_DPRIMES", (0.5, 2.0))
    monkeypatch.setattr(rd, "OUT", tmp_path / "out")
    d = tmp_path / "synthetic"
    d.mkdir()
    rng = np.random.default_rng(0)
    tables = _tables()
    meta: dict[str, Any] = {"model": "synthetic", "layers": N_L, "width": WIDTH,
                            "cued_conditions": ["open", "blocked", "blocked_cue_only"],
                            "silent_conditions": ["open"], "control_layer": 4}  # fmt: skip
    direction = rng.normal(size=WIDTH)
    direction /= np.linalg.norm(direction)
    for form, tb in tables.items():
        n = len(tb["pair"])
        meta[f"{form}_table"], meta[f"{form}_done"] = tb, n
        if form == "cued":
            sign = np.where(tb["chosen_first"], 1.0, -1.0)
            y = np.where(rng.random(n) < 0.8, sign, -sign)
        else:
            y = np.where(rng.random(n) < 0.5, 1.0, -1.0)
        diffs = np.stack([y * 2.0] * len(meta[f"{form}_conditions"]))
        np.save(d / f"{form}_diffs.npy", diffs)
        np.save(d / f"{form}_top.npy", np.ones_like(diffs, dtype=bool))
        states = rng.normal(size=(n, N_L, WIDTH)).astype(np.float32)
        states[:, :2] += (1.5 * y[:, None, None] * direction).astype(np.float32)
        np.save(d / f"{form}_states.npy", states)
        lab = run.labels(meta, form)
        np.save(d / f"{form}_axes.npy", run.unit_axes(states, lab).astype(np.float32))
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return d


def _write_replacement_arrays(data: Path, meta: dict[str, Any], pred: dict[str, Any]) -> None:
    # the replacement and control arrays for every predicting third: in the cued form the fitted
    # pass moves every answer and the others none, so it reads C. In the silent form the away pass
    # moves them too and the control at the replacement's size moves none, so it reads a labelled B
    rng = np.random.default_rng(1)
    for form in run.FORMS:
        lab = run.labels(meta, form)
        n_meas = int((~lab["fit"]).sum())
        base = np.load(data / f"{form}_diffs.npy")[1 if form == "cued" else 0][~lab["fit"]]
        away = base if form == "cued" else -base
        for t, ok in enumerate(pred[form]["predicts"]):
            if not ok:
                continue
            key = f"{form}_replace_third{t}"
            diffs = np.stack([-base, base, away, base])
            diffs[:, 0] = np.nan  # one episode with too few of the other answer
            np.save(data / f"{key}.npy", diffs)
            n_layers = len(ex.thirds(N_L)[t])
            np.save(data / f"{key}_kept.npy", np.ones((4, n_meas, n_layers)))
            np.save(data / f"{key}_size.npy", np.ones(n_meas))
            np.save(data / f"{key}_after.npy", rng.normal(size=(n_meas, N_L)))
            np.save(data / f"{key}_target_last.npy", rng.normal(size=(n_meas, N_L)))
            meta[f"{key}_done"] = n_meas
            sized = np.stack([-base if form == "cued" else base, base])
            sized[:, 0] = np.nan
            np.save(data / f"{form}_control_third{t}.npy", sized)
            meta[f"{form}_control_third{t}_done"] = n_meas
        key = f"{form}_replace_all"
        every = np.stack([-base, base, base * np.nan, base * np.nan])
        np.save(data / f"{key}.npy", every)
        np.save(data / f"{key}_kept.npy", np.ones((4, n_meas, N_L)))
        np.save(data / f"{key}_size.npy", np.ones(n_meas))
        meta[f"{key}_done"] = n_meas
        np.save(data / f"{form}_control.npy", np.stack([-base, base]))
        meta[f"{form}_control_done"], meta[f"{form}_control_size"] = n_meas, 1.0


def test_prediction_finds_the_planted_third_and_the_report_reaches_an_outcome(data: Path) -> None:
    meta = run._meta(data)
    pred = {}
    for k, form in enumerate(run.FORMS):
        states = np.load(data / f"{form}_states.npy")
        pred[form] = rd.predict_form(states, run.labels(meta, form), k, form)
    assert pred["cued"]["predicts"][0] and pred["silent"]["predicts"][0]
    assert {"twin_swap_null", "instructed_word_null"} <= set(pred["cued"])
    assert len(pred["cued"]["sensitivity"]) == 3
    assert len(pred["cued"]["power_curve"]) == 2 and "bound" in pred["cued"]["equivalence_bound"]
    assert pred["silent"]["opening"]["blocks"] == PAIRS * 2 * 2
    assert "every_pair_left_out_still_predicts" in pred["cued"]["leave_one_pair_out"]
    for form in run.FORMS:  # 40 draws are too few for the 10% bar, so the path is tested here
        for which in ("calibration", "calibration_shuffled_truth"):
            assert pred[form][which]["draws"] == 40 and pred[form][which]["false_alarms"] <= 6
            pred[form][which]["passes"] = True
    (data / "predict.json").write_text(json.dumps(pred, default=float), encoding="utf-8")
    _write_replacement_arrays(data, meta, pred)
    (data / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    assert rd.report("synthetic") == 0
    with gzip.open(rd.OUT / "rehearsal_synthetic.json.gz", "rt", encoding="utf-8") as fh:
        rec = json.load(fh)
    assert rec["forms"]["cued"]["outcome"] == "C", rec["forms"]["cued"]["outcome"]
    silent = rec["forms"]["silent"]["outcome"]
    assert silent.startswith("B, the drive not shown apart from the away push"), silent
    assert "own size fails in third0" in silent
    for form in run.FORMS:
        rep = rec["forms"][form]["replacement"]
        assert rep["third0"]["dropped_too_few_of_the_other_answer"] == 1
        assert rep["third0"]["kept_ok"] and rep["third0"]["drives"]
        assert rep["every_layer"]["drives"] and rep["every_layer"]["episodes"] == 400
        sized = rec["forms"][form]["positive_control"]["at_replacement_size"]["third0"]
        assert sized["episodes"] == 399 and sized["passes"] == (form == "cued")
    assert rec["forms"]["cued"]["replacement"]["third0"]["direction_specific"]
    assert rec["phase0"]["cued_blocked_accuracy"]["value"] > 0.7
    assert not rec["phase0"]["cued_blocked_at_chance"]


def test_scaled_plants_match_the_plants_in_raw_states(monkeypatch: pytest.MonkeyPatch) -> None:
    """D-404 item 2: a plant made through the scaled states at spreads of one is the plant made
    in the raw states, and at other spreads it is the raw plant, scaled after it is added."""
    monkeypatch.setattr(rd, "PLANTS", 3)
    monkeypatch.setattr(rd, "DRAWS", 20)
    rng = np.random.default_rng(21)
    n, n_l, width = 160, 3, 8
    fit = np.arange(n) % 2 == 0
    lab = {"fit": fit, "cells": (np.arange(n) % 4).astype(np.int64),
           "strata": (np.arange(n) % 8).astype(np.int64), "y": np.ones(n)}  # fmt: skip
    raw = rng.normal(size=(n, n_l, width)).astype(np.float32)
    plain = rd._sensitivity(raw, lab, rd._grams(raw, fit), 0, 1.0)
    ones = rd._sensitivity(raw, lab, rd._grams(raw, fit), 0, 1.0, np.ones((n_l, width)))
    assert [c["found"] for c in plain] == [c["found"] for c in ones]
    assert np.allclose([c["gain"] for c in plain], [c["gain"] for c in ones])
    x = raw[:, 0].astype(np.float64) * 4.0 + 2.0
    sd, mu = rng.uniform(0.5, 3.0, size=width), x[fit].mean(0)
    u = rng.normal(size=width)
    u /= np.linalg.norm(u)
    yf, ym = np.where(rng.random(80) < 0.5, 1.0, -1.0), np.where(rng.random(80) < 0.5, 1.0, -1.0)
    s = (x - mu) / sd
    got = rd._plant(ex.grams(s[fit], s[~fit]), s, fit, u, yf, ym, 0.7, sd)
    h = 0.7 * float(np.std(x @ u)) / 2.0
    want = ex.grams(
        (x[fit] + h * yf[:, None] * u - mu) / sd, (x[~fit] + h * ym[:, None] * u - mu) / sd
    )
    assert np.allclose(got.fit, want.fit) and np.allclose(got.meas, want.meas)
    keep = np.ones(width, dtype=bool)
    keep[[1, 4]] = False
    xk = x * keep
    got = rd._plant(ex.grams(xk[fit], xk[~fit]), x, fit, u, yf, ym, 0.7, keep=keep)
    want = ex.grams((x[fit] + h * yf[:, None] * u) * keep, (x[~fit] + h * ym[:, None] * u) * keep)
    assert np.allclose(got.fit, want.fit) and np.allclose(got.meas, want.meas)


def test_the_best_direction_is_the_one_with_the_most_found_in_its_worst_third() -> None:
    def rows(*counts: int) -> list[dict[str, Any]]:
        return [{"found": c} for c in counts]

    found = {"now": rows(24, 37, 21), "pooled": rows(30, 22, 25), "pc50": rows(20, 60, 22)}
    assert rd.best_direction(found) == "pooled"
    tie = {"now": rows(5, 5, 5), "pooled": rows(5, 9, 5), "pc50": rows(5, 9, 5)}
    assert rd.best_direction(tie) == "pooled"


def test_the_bound_is_the_smallest_separation_found_at_the_bar_in_every_third() -> None:
    def row(sep: float, *counts: int) -> list[dict[str, Any]]:
        return [{"dprime": sep, "found": c} for c in counts]

    curve = [row(1.0, 20, 30, 40), row(2.0, 70, 90, 95), row(4.0, 80, 99, 100)]
    got = rd._curve_bound(curve)
    assert (got["bound"], got["largest_below_that_misses"]) == (4.0, 2.0)
    none = rd._curve_bound(curve[:2])
    assert none["bound"] is None and none["above"] == 2.0
