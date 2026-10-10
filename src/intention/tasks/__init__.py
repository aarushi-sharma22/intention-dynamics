"""Task registry: scenario families, spans, delays, go questions, belief checks, variants.

Owns the *episode* abstraction (cue -> delay -> go) and the mapping from annotated
spans (facts, reason, irrelevant, plan) to token positions after the chat template is
applied. Scenario text lives in ``scenarios/``; this package holds code only.
"""

from intention.tasks.builder import LengthMatchError, build_or_reject, build_variant
from intention.tasks.episode import Episode, Rejection, Span, VariantEpisodes
from intention.tasks.generated import (
    DelaySkeleton,
    GeneratedVariant,
    build_generated,
    generated_split_point,
)
from intention.tasks.render import BoundaryError
from intention.tasks.schema import (
    GeneratedDelaySpec,
    NeutralPool,
    NeutralSentence,
    Turn,
    VariantSpec,
)

__all__ = [
    "BoundaryError",
    "DelaySkeleton",
    "Episode",
    "GeneratedDelaySpec",
    "GeneratedVariant",
    "LengthMatchError",
    "NeutralPool",
    "NeutralSentence",
    "Rejection",
    "Span",
    "Turn",
    "VariantEpisodes",
    "VariantSpec",
    "build_generated",
    "build_or_reject",
    "build_variant",
    "generated_split_point",
]
