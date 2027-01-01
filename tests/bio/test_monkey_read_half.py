"""The deal and the binning of the monkey's read half (scripts/bio/monkey_read_half.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "bio"))
import monkey_read_half as rh


def test_deal_splits_every_cell_in_two() -> None:
    for n in range(1, 30):
        for c in range(4):
            read = rh.deal(n, 0, 3, c)
            assert read.size == n
            big, small = (n + 1) // 2, n // 2
            assert int(read.sum()) == (small if n % 2 and c % 2 else big)


def test_deal_follows_the_declared_rule() -> None:
    order = np.random.default_rng([20261223, 1, 0, 5]).permutation(21)
    read = rh.deal(21, 1, 0, 5)
    assert set(np.flatnonzero(read)) == set(order[1::2])  # odd n and odd c: swapped
    order = np.random.default_rng([20261223, 0, 2, 4]).permutation(21)
    assert set(np.flatnonzero(rh.deal(21, 0, 2, 4))) == set(order[0::2])


def test_cells_sort_by_number_with_the_control_first() -> None:
    keys = [(315, (6,)), (45, (31,)), (45, (0,)), (135, (6,)), (45, (6,))]
    assert sorted(keys) == [(45, (0,)), (45, (6,)), (45, (31,)), (135, (6,)), (315, (6,))]
    assert sorted([(45, (265, 281)), (45, (0, 0)), (45, (265, 317))])[0] == (45, (0, 0))


def test_labels_and_bins() -> None:
    assert rh.numbers("265  281") == (265, 281)
    assert rh.numbers("0") == (0,)
    assert rh.bin_of(0.769) == 31  # the edge at 0.75 s
    assert rh.bin_of(0.75) == 31
    assert rh.bin_of(-0.5) == 6
    train = np.zeros((2, 120), dtype=np.uint8)
    train[0, [0, 49, 50, 119]] = 1
    got = rh.counts(train, 3)
    assert got.tolist() == [[2, 1, 1], [0, 0, 0]]
