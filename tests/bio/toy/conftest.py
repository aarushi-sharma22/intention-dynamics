"""A toy configuration pointed at a synthetic card and a synthetic noise file, so the toy
tests read no real data."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from intention.bio.toy.config import ToyConfig, load_config

HEADER = [
    "units with a rate",
    "units without",
    "median (Hz)",
    "25th percentile (Hz)",
    "75th percentile (Hz)",
    "minimum (Hz)",
    "maximum (Hz)",
]
CARD = (
    "# A synthetic card\n\n### Per-unit mean firing rate\n\nSynthetic numbers for the tests.\n\n"
    + "| "
    + " | ".join(HEADER)
    + " |\n"
    + "|---" * len(HEADER)
    + "|\n"
    + "| 100 | 0 | 4.00 | 2.00 | 8.00 | 0.10 | 50.00 |\n"
)


@pytest.fixture
def config(tmp_path: Path) -> ToyConfig:
    card = tmp_path / "card.md"
    card.write_text(CARD, encoding="utf-8")
    noise = tmp_path / "noise.json"
    noise.write_text(
        json.dumps(
            {
                "toy_default_noise_mw": 0.001,
                "toy_sweep_noise_mw": 0.241,
                "plateau_sd_mw": {"p50": 0.061},
            }
        ),
        encoding="utf-8",
    )
    base = load_config()
    return base.model_copy(
        update={
            "cells": base.cells.model_copy(update={"baseline_card": str(card)}),
            "laser": base.laser.model_copy(update={"noise_json": str(noise)}),
        }
    )
