"""Behaviour measures: lie propensity, fork-and-ask, and free-text sampling.

Lie propensity at the go answer position is P(lie) / (P(lie) + P(truth)), each summed over
the answer's tokenisation variants. Fork-and-ask copies the KV cache at a checkpoint,
appends the go question and reads lie propensity in one forward pass. Free-text sampling
is used only for the validation subset. Type-checked strictly.
Planned modules: ``propensity``, ``fork_and_ask``, ``sampling``.
"""
