"""The forward model's chain size (src/intention/bio/forward_fit.py), added for D-522 item 3."""

from __future__ import annotations

import numpy as np

from intention.bio import forward_fit as ff


def test_the_usual_chain_is_the_default_everywhere() -> None:
    a, b = ff.Table.build(10, more=1), ff.Table.build(10, more=1, chain=ff.CHAIN)
    assert ff.CHAIN == 201 and a.chain == 201
    assert np.array_equal(a.grid, b.grid)
    root_k, log_s, v = ff.Table.axes(more=1)
    rows = np.stack([ff.table_row(float(r), log_s, v, 10) for r in root_k])
    assert np.array_equal(rows, a.grid)


def test_a_finer_chain_gives_a_smaller_spread_when_the_noise_is_small() -> None:
    """With the table's starts reaching a variance of 4 the chain reaches far, and its 201
    positions are too coarse for a small spread but not for a wide one."""
    state = np.array([0.04, 4.0])
    coarse, _ = ff.curves(5.0, 0.06, state, 17, 1.0 / 17)
    fine, _ = ff.curves(5.0, 0.06, state, 17, 1.0 / 17, chain=1601)
    assert fine[0, -1] < 0.8 * coarse[0, -1]
    wide = np.array([0.3, 4.0])
    wide_c, _ = ff.curves(2.0, 1.4, wide, 30, 1.0 / 30)
    wide_f, _ = ff.curves(2.0, 1.4, wide, 30, 1.0 / 30, chain=1601)
    assert abs(wide_f[0, -1] / wide_c[0, -1] - 1.0) < 0.02
