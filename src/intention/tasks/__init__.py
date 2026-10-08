"""Task registry: scenario families, annotated spans, delays, go questions, belief checks, variants.

Owns the *episode* abstraction (cue -> delay -> go) and the mapping from annotated
spans (facts, reason, irrelevant, plan) to token positions after the chat template is
applied. Scenario text lives in ``scenarios/`` at the repo root; this package holds code only.
Planned modules: ``episode``, ``spans``, ``families``, ``delays``, ``splits``, ``conditions``.
"""
