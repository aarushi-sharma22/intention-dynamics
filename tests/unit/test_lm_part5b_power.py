"""Part 5b's training goes on without mains and waits when the charge is low (D-502)."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lm"))
import wait_axes_part5b_train as tr


def said(source: str, charge: int) -> SimpleNamespace:
    """What pmset prints, in the form it has on the Mac."""
    out = f"Now drawing from '{source}'\n -InternalBattery-0 (id=1)\t{charge}%; discharging; 3:05"
    return SimpleNamespace(stdout=out)


@pytest.mark.parametrize(
    ("source", "charge", "low"),
    [
        ("Battery Power", 100, False),
        ("Battery Power", 30, False),
        ("Battery Power", 29, True),
        ("Battery Power", 5, True),
        ("AC Power", 5, False),
    ],
)
def test_low_only_off_mains_and_below_the_floor(
    monkeypatch: pytest.MonkeyPatch, source: str, charge: int, low: bool
) -> None:
    monkeypatch.setattr(tr.subprocess, "run", lambda *a, **k: said(source, charge))
    assert tr.low() is low


def test_it_saves_once_then_waits_for_mains(monkeypatch: pytest.MonkeyPatch) -> None:
    now, kept = [0.0], []
    power = iter([("Battery Power", 29), ("Battery Power", 28), ("Battery Power", 28),
                  ("AC Power", 28)])  # fmt: skip
    monkeypatch.setattr(tr, "WAITED", [])
    monkeypatch.setattr(tr.subprocess, "run", lambda *a, **k: said(*next(power)))
    monkeypatch.setattr(tr.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(tr.time, "sleep", lambda s: now.__setitem__(0, now[0] + s))
    before = tr.clock()
    tr.hold(lambda: kept.append(now[0]))
    assert kept == [0.0]
    assert tr.WAITED == [60.0]
    assert tr.clock() == before


def test_with_enough_charge_nothing_is_saved_or_waited_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(tr, "WAITED", [])
    monkeypatch.setattr(tr.subprocess, "run", lambda *a, **k: said("Battery Power", 64))
    tr.hold(lambda: pytest.fail("it saved"))
    assert tr.WAITED == []
