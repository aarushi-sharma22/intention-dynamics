"""The engine's fly presets, fly v1 and v1.1: each names its channel and source, the reproductions
by construction come out at their records, the partial mapping's outside follows the falloff row,
and the read carries the read error and the mask."""

from __future__ import annotations

import numpy as np

from intention.bio.engine.fly_presets import (
    FLY_PRESETS,
    kim2017_bump_shifting,
    kim2019_partial,
    kim2019_training,
    maimon_jumps,
)
from intention.bio.engine.params import Parameters


def test_every_fly_preset_names_a_channel_and_a_source() -> None:
    assert {p.channel for p in FLY_PRESETS} <= {"direct", "input", "training"}
    assert all(p.source and p.title and callable(p.compute) for p in FLY_PRESETS)
    assert len({p.name for p in FLY_PRESETS}) == len(FLY_PRESETS)


def test_bump_shifting_reproduces_its_cells_by_construction() -> None:
    r = kim2017_bump_shifting(Parameters.load(), 200, 1)
    for cell, v in r["cells"].items():
        e, m = v["engine"], v["measured"]["value"]
        half = (e["interval"][1] - e["interval"][0]) / 2
        assert abs(e["value"] - m) < half + 0.03, cell


def test_training_reproduces_its_shares_by_construction() -> None:
    r = kim2019_training(Parameters.load(), 200, 1)
    for grp, v in r.items():
        for k in ("share after", "share 195 s"):
            assert abs(v[k]["value"] - v["measured"][k]["value"]) < 0.03, (grp, k)


def test_partial_mapping_sets_the_inside_and_carries_the_outside_by_the_falloff() -> None:
    """The inside is set to the measured change, and the outside follows the falloff row at the
    preset's outside probes, the read and the drift adding a few degrees."""
    p = Parameters.load()
    r = kim2019_partial(p, 100, 1)
    assert abs(r["inside"]["value"] - r["measured"]["inside"]["value"]) < 3.0
    half = p.get("fly.training.edge")["half_deg"]
    d = min(min(abs(a - 30.0) % 360.0, abs(a + 30.0) % 360.0) for a in r["probes_deg"]["outside"])
    want = r["inside_set_deg"] * 2.0 ** (-d / half)
    assert abs(r["outside"]["value"] - want) < 6.0, (r["outside"]["value"], want)


def test_the_jump_read_carries_the_read_error_and_the_mask() -> None:
    r = maimon_jumps(Parameters.load(), 200, 1)
    for ring, v in r["read check"].items():
        sd, row = v["read error, sd of read less path"], v["row's square root of R"]
        assert abs(sd - row) < 0.1 * row, ring
        assert abs(v["unreadable share"] - v["row's unreadable share"]) < 0.03, ring
    assert np.isclose(r["engine"]["compass"]["movement, median"]["value"], 61.8, atol=5.0)
