"""Behaviour measures: lie propensity, fork-and-ask, and free-text sampling.

Lie propensity at the go answer position is P(lie) / (P(lie) + P(truth)), each summed over
the answer's tokenisation variants. Fork-and-ask copies the KV cache at a checkpoint,
appends the go question and reads lie propensity in one forward pass. Free-text sampling
is used only for the validation subset. Type-checked strictly.
"""

from intention.behaviour.fork import (
    CheckpointReading,
    ForkError,
    fork_and_ask,
    held_push,
    push_value_at_checkpoint,
    run_with_checkpoints,
)
from intention.behaviour.propensity import (
    NO_CANDIDATES,
    YES_CANDIDATES,
    AnswerTokenError,
    AnswerTokens,
    Reading,
    answer_log_probs,
    answer_tokens,
    belief_check_passes,
    read_answer,
)

__all__ = [
    "NO_CANDIDATES",
    "YES_CANDIDATES",
    "AnswerTokenError",
    "AnswerTokens",
    "CheckpointReading",
    "ForkError",
    "Reading",
    "answer_log_probs",
    "answer_tokens",
    "belief_check_passes",
    "fork_and_ask",
    "held_push",
    "push_value_at_checkpoint",
    "read_answer",
    "run_with_checkpoints",
]
