"""The pieces of (d) of the monkey rules (scripts/bio/monkey_share.py), on made-up numbers."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_share as ms


def cell(session: str, angle: int, early: float, late: float) -> dict[str, object]:
    return {"session": session, "condition": "6", "pair": 0, "angle": angle, "wait": 1.25,
            "pre": None, "short": True, "early": [early, early], "late": [late, late]}  # fmt: skip


def test_a_full_return_is_called_returned() -> None:
    rows = [cell(f"W{i}", a, 1.0 + 0.1 * i, 0.0) for i in range(4) for a in (45, 225)]
    got = ms.slope(rows)
    assert got["share_left"] == 0.0 and got["call"] == "returned"


def test_common_and_differential_split_the_product() -> None:
    rows = [cell("W0", 45, 1.0, 0.5), cell("W0", 225, 0.2, 0.1)]
    got = ms.shares(ms.parts(rows))
    assert abs(got["common_product"] - 0.36) < 1e-12
    assert abs(got["differential_product"] - 0.16) < 1e-12
    assert abs(got["common_share"] + got["differential_share"] - 1) < 1e-12
