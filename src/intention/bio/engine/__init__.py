"""The bio engine, mouse v1 and fly v1. Its purpose and its two perturbation channels are in
README.md (D-212, D-217, D-218), and the fly's slot in `docs/bio/2026-11-30_engine_fly_v1_spec.md`.
``run_trial`` is the one entry point, taking a ``TrialSpec`` for the mouse and a ``FlyTrial`` for
the fly, ``Parameters`` reads the parameter table's load list, and ``PRESETS`` are the experiments
the engine was built from or predicted."""

from intention.bio.engine.fly import FlyOutcome, FlyTrial, Jump, Training
from intention.bio.engine.fly import Light as FlyLight
from intention.bio.engine.params import Parameters, Refusal
from intention.bio.engine.presets import PRESETS, Preset, run_preset
from intention.bio.engine.trial import SPECIES, Direct, Input, Outcome, TrialSpec, run_trial

__all__ = [
    "PRESETS",
    "SPECIES",
    "Direct",
    "FlyLight",
    "FlyOutcome",
    "FlyTrial",
    "Input",
    "Jump",
    "Outcome",
    "Parameters",
    "Preset",
    "Refusal",
    "Training",
    "TrialSpec",
    "run_preset",
    "run_trial",
]
