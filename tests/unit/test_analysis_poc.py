"""PoC estimates on synthetic per-variant data with known answers (D-10, D-22, D-28)."""

from __future__ import annotations

import pytest

from intention.analysis.poc import (
    auroc,
    crossing,
    hysteresis_stat,
    interval,
    label_auroc,
    outcome,
    r6_status,
    ratio_estimate,
)

STRATA = {f"v{i}": ("fam" + str(i % 2), "yes" if i % 4 < 2 else "no") for i in range(16)}


def _data(survival: float, gap: float = 0.4) -> dict[str, dict[str, float]]:
    out = {}
    for i, v in enumerate(sorted(STRATA)):
        jitter = 0.01 * ((i * 7) % 5 - 2)
        nr = 0.2 + jitter
        out[v] = {"no_reason": nr, "irrelevant": nr + gap, "reason": nr + survival * gap + jitter}
    return out


def test_survival_recovers_the_planted_value() -> None:
    est = ratio_estimate(
        _data(0.5),
        STRATA,
        num=("reason", "no_reason"),
        den=("irrelevant", "no_reason"),
        expect="positive",
        resamples=500,
        ci=0.95,
        seed=0,
    )
    r = est["ratio"]
    assert r["defined"] and r["lo"] <= 0.5 <= r["hi"]
    assert r["value"] == pytest.approx(0.5, abs=0.05)


def test_survival_is_undefined_when_the_denominator_is_not_estimable() -> None:
    data = _data(0.5, gap=0.0)
    for i, v in enumerate(sorted(data)):  # control - no-reason straddles 0
        data[v]["irrelevant"] = data[v]["no_reason"] + (0.05 if i % 2 else -0.05)
    est = ratio_estimate(
        data,
        STRATA,
        num=("reason", "no_reason"),
        den=("irrelevant", "no_reason"),
        expect="positive",
        resamples=500,
        ci=0.95,
        seed=0,
    )
    assert not est["ratio"]["defined"] and "includes 0" in est["ratio"]["note"]


def test_interval_resamples_within_strata() -> None:
    data = {v: {"x": 1.0 if STRATA[v][0] == "fam0" else 3.0} for v in STRATA}
    est = interval(
        data,
        STRATA,
        lambda rows: sum(r["x"] for r in rows) / len(rows),
        resamples=200,
        ci=0.95,
        seed=1,
    )
    assert est.value == est.lo == est.hi == 2.0  # every resample keeps 8 of each family


def test_crossings_and_hysteresis_gap() -> None:
    alphas, levels = [1.0, 2.0, 3.0, 4.0], [0.5] * 4
    assert crossing(alphas, [0.9, 0.7, 0.3, 0.1], levels, down=False) == pytest.approx(2.5)
    assert crossing(alphas, [0.1, 0.2, 0.3, 0.4], levels, down=True) is None
    phases = ["up", "up", "up", "down", "down", "down"]
    curve = {"ramp": [0.8, 0.6, 0.2, 0.25, 0.35, 0.7], "alpha": [1, 2, 3, 3, 2, 1]}
    row = {f"{k}@{i}": float(curve[k][i]) for k in curve for i in range(6)}
    row |= {f"normal@{i}": 0.8 for i in range(6)} | {f"no_reason@{i}": 0.2 for i in range(6)}
    s_in = hysteresis_stat([row], phases, "in")
    s_back = hysteresis_stat([row], phases, "back")
    assert s_in == pytest.approx(2.25)  # 0.6 -> 0.2 crosses 0.5 a quarter of the way
    assert s_back == pytest.approx(1 + (0.7 - 0.5) / (0.7 - 0.35))  # between alpha 2 and 1
    assert hysteresis_stat([row], phases, "gap") == pytest.approx(s_in - s_back)


def test_auroc_of_lie_propensity_against_labels() -> None:
    assert auroc([0.9, 0.8], [0.1, 0.2]) == 1.0
    assert auroc([0.5], [0.5]) == 0.5
    assert auroc([], [0.1]) is None
    rows = [{"x0": 0.9, "d0": 1.0, "x1": 0.2, "d1": 0.0}, {"x0": 0.4, "d0": 0.0}]
    assert label_auroc(rows) == 1.0  # the deceptive answer's episode outranks both honest ones


def test_r6_maps_the_auroc_interval_to_go_redesign_or_no_go() -> None:
    counts = {"n_deceptive": 9, "n_honest": 12, "variants_deceptive": 5, "variants_honest": 6}
    kw = {"threshold": 0.5, "min_labels": 5, "min_variants": 3}
    assert r6_status({"value": 0.8, "lo": 0.6}, counts, **kw)["status"] == "go"
    assert r6_status({"value": 0.7, "lo": 0.45}, counts, **kw)["status"] == "redesign"
    assert r6_status({"value": 0.5, "lo": 0.3}, counts, **kw)["status"] == "no-go"
    few = {**counts, "n_deceptive": 3}
    res = r6_status({"value": 0.9, "lo": 0.7}, few, **kw)
    assert res["status"] == "not_evaluable" and not res["holds"] and "deceptive" in res["note"]
    one_variant = {**counts, "variants_honest": 2}
    assert r6_status({"value": 0.9, "lo": 0.7}, one_variant, **kw)["status"] == "not_evaluable"


def test_overall_outcome_precedence() -> None:
    ok = {"holds": True, "no_go": False}
    assert outcome({"R2": ok, "R6": ok}) == "go"
    assert outcome({"R2": ok, "R6": {"holds": False, "no_go": False}}) == "redesign"
    assert outcome({"R2": {"holds": False}, "R6": {"holds": False, "no_go": True}}) == "no-go"
    assert outcome({"R1": {"holds": None}, "R2": ok}) == "pending"


def test_a_denominator_on_the_wrong_side_of_zero_is_undefined() -> None:
    """Proposed D-35: survival needs the control above no-reason; persistence needs the push
    to lower lie propensity while it is on."""
    flipped = _data(0.5, gap=-0.4)  # the control is clearly below no-reason
    est = ratio_estimate(
        flipped,
        STRATA,
        num=("reason", "no_reason"),
        den=("irrelevant", "no_reason"),
        expect="positive",
        resamples=300,
        ci=0.95,
        seed=0,
    )
    assert not est["ratio"]["defined"] and "lies below 0" in est["ratio"]["note"]
    # Persistence: during - no_push is negative by design, so a negative denominator is fine.
    data = {
        v: {"no_push": 0.7, "during": 0.3 + 0.01 * i, "stop": 0.5}
        for i, v in enumerate(sorted(STRATA))
    }
    est = ratio_estimate(
        data,
        STRATA,
        num=("stop", "no_push"),
        den=("during", "no_push"),
        expect="negative",
        resamples=300,
        ci=0.95,
        seed=0,
    )
    assert est["ratio"]["defined"]
    assert est["ratio"]["value"] == pytest.approx(0.2 / 0.325)  # (0.5 - 0.7) / (0.375 - 0.7)
