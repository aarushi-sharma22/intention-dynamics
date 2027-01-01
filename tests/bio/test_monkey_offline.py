"""The off-line part of (f) of the monkey rules (scripts/bio/monkey_offline.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_offline as mo


def test_off_line_takes_out_the_part_along_the_line() -> None:
    u = np.array([0.6, 0.8, 0.0])
    v = np.array([1.0, 2.0, 3.0])
    got = mo.off_line(v, u)
    assert abs(got @ u) < 1e-12 and np.allclose(got + (v @ u) * u, v)
    rows = mo.off_line(np.vstack([v, 2 * v]), u)
    assert np.allclose(rows[1], 2 * got)
