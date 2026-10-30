"""The bio engine, mouse v1. Its purpose and its two perturbation channels are in README.md
(D-212, D-217, D-218). ``run_trial`` is the one entry point, ``Parameters`` reads the parameter
table's load list, and ``PRESETS`` are the experiments the engine was built from or predicted."""

from intention.bio.engine.params import Parameters, Refusal
from intention.bio.engine.presets import PRESETS, Preset, run_preset
from intention.bio.engine.trial import SPECIES, Direct, Input, Outcome, TrialSpec, run_trial

__all__ = [
    "PRESETS",
    "SPECIES",
    "Direct",
    "Input",
    "Outcome",
    "Parameters",
    "Preset",
    "Refusal",
    "TrialSpec",
    "run_preset",
    "run_trial",
]
