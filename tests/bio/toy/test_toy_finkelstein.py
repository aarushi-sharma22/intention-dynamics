"""Tests of the Finkelstein toy twins' depth scale and loader (D-173, #202)."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np

from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2.realism import flat_wells


def test_the_scale_holds_through_the_sample_and_runs_linearly_over_the_delay() -> None:
    land = fk.wells("deepening")
    s0, s1 = fk.DEPTHS["deepening"]
    assert land.scale(0.0) == s0 and land.scale(fk.SAMPLE_S) == s0
    assert abs(land.scale(fk.SAMPLE_S + fk.DELAY_S / 2) - (s0 + s1) / 2) < 1e-12
    assert land.scale(fk.SAMPLE_S + fk.DELAY_S) == s1 and land.scale(9.0) == s1
    z = np.linspace(-1.4, 1.4, 29)
    flat = flat_wells(
        fk.FLAT_SHAPE["z_in"], fk.FLAT_SHAPE["z_out"], fk.FLAT_SHAPE["h"], fk.FLAT_WALL, fk.TIMING
    )
    np.testing.assert_allclose(land.drift(z, 1.85), land.scale(1.85) * flat.drift(z, 1.85))
    np.testing.assert_allclose(fk.wells("static").drift(z, 2.5), flat.drift(z, 2.5))


def test_a_session_without_a_sigma_gets_no_twin_and_counts_follow_the_types(
    tmp_path: Path,
) -> None:
    rows = [
        {"session": "a", "failure": "noise", "types": {}},
        {
            "session": "b",
            "failure": "",
            "units_recording": 41.0,
            "left_share": 1.0,
            "trials": 80,
            "R": 0.7,
            "sigma": 0.9,
            "training": 30,
            "k_net": 0.1,
            "types": {"l_-1.6Full": 7, "l_-0.8Mini": 3, "r_-1.6Full": 5, "r_NoAudCue": 4},
        },
    ]
    path = tmp_path / "n.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        json.dump({"sessions": rows}, fh)
    twins, counts, missing = fk.load(path)
    assert [t.session for t in twins] == ["b"] and "a" in missing
    assert twins[0].units == 41 and twins[0].silenced == {} and twins[0].delay_s == 2.0
    assert counts["b"]["l_early_Full"] == 7 and counts["b"]["l_late_Mini"] == 3
    assert counts["b"]["r_early_Full"] == 5 and counts["b"]["l_late_Full"] == 0
