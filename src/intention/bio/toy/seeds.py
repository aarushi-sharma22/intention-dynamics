"""Seeds for each random part of a toy run, all derived from the grid seed.

Each part draws from its own stream, so changing one setting changes no other part's
draws. A stream is named by a tag and the run's settings, given as whole numbers.
"""

from __future__ import annotations

import numpy as np

#: One tag per random part of a run. The values only need to differ.
TAGS = {
    "session": 1,
    "cells": 2,
    "subsample": 3,
    "split": 4,
    "forward": 5,
    "laser": 6,
    "lifetime": 7,
    "silenced_split": 8,
    "bootstrap": 10,  # 9 is the Route B branch's minibatch order
}


def seed_for(grid_seed: int, tag: str, *settings: int) -> int:
    """A 32-bit seed for the part named ``tag`` of the run with these settings."""
    entropy = [grid_seed, TAGS[tag], *settings]
    return int(np.random.SeedSequence(entropy).generate_state(1)[0])
