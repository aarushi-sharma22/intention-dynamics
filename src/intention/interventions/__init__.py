"""Interventions: block (attention masks), push (residual adds and ramps), cache surgery,
and prefix branching.

Correctness first: every intervention has an identity test (zero push / empty mask /
self-splice reproduce baseline logits) on a tiny model in CI. Type-checked strictly.
Planned modules: ``block``, ``push``, ``cache``, ``branching``, ``hooks``.
"""
