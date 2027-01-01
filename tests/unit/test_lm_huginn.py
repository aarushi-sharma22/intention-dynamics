"""The masks of Huginn's shortened pass after the cut (Part 5b, D-498)."""

from __future__ import annotations

import torch

from intention.lm import huginn as hg


def test_the_slot_reads_the_same_positions_in_the_shortened_pass() -> None:
    slot, cue = torch.tensor([9, 7]), torch.tensor([[5, 6], [3, 5]])
    full = hg.masks(slot, cue, 10)["cut"][:, 0]
    at, see = hg.needed(slot, cue)
    assert at.tolist() == [[0, 1, 2, 3, 4, 9], [0, 1, 2, 3, 4, 7]]
    for row in range(2):
        s, c = int(slot[row]), int(cue[row, 0])
        want = full[row, s].nonzero()[:, 0].tolist()
        assert at[row][see[row, 0, -1]].tolist() == want == [*range(c), s]
        for k in range(c):  # the positions before the cue word read what they read in full
            assert at[row][see[row, 0, k]].tolist() == full[row, k].nonzero()[:, 0].tolist()


def test_no_position_before_the_cue_word_reads_the_slot() -> None:
    _, see = hg.needed(torch.tensor([9, 7]), torch.tensor([[5, 6], [3, 5]]))
    assert not see[:, 0, :-1, -1].any()
    assert see[:, 0].any(-1).all()  # no query is left with nothing to read
