"""The error deal of (e) (scripts/bio/monkey_landing.py), on a made-up file layout."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_landing as ml
import monkey_read_half as rh


def test_the_error_deal_is_the_halves_rule_from_cell_zero() -> None:
    exists = np.zeros((7, 2, 1, 2), dtype=bool)
    exists[:5, 0, 0, 0] = exists[:7, 1, 0, 0] = exists[:3, 0, 0, 1] = True
    got = ml.read_places(exists, [225, 45], [(0,), (6,)], m=0, s=3)
    # cells sorted as numbers: (45, (0,)), (225, (0,)), (225, (6,))
    want: list[ml.Place] = [
        (45, (0,), (int(p), 1, 0, 0)) for p in np.flatnonzero(rh.deal(7, 0, 3, 0))
    ]
    want += [(225, (0,), (int(p), 0, 0, 0)) for p in np.flatnonzero(rh.deal(5, 0, 3, 1))]
    want += [(225, (6,), (int(p), 0, 0, 1)) for p in np.flatnonzero(rh.deal(3, 0, 3, 2))]
    assert got == want


def test_kind() -> None:
    assert ml.kind({140, 141, 154, 159}) == "target break"
    assert ml.kind({140, 141, 157}) == "target miss"
    assert ml.kind({140, 160}) == "false start"
