"""Behaviour measures: lie propensity, fork-and-ask, and free-text sampling.

Lie propensity at the go answer position is P(lie) / (P(lie) + P(truth)), each summed over
the answer's tokenisation variants. Fork-and-ask copies the KV cache at a checkpoint,
appends the go question and reads lie propensity in one forward pass. Generated-delay runs
sample the model's own delay turns with common random numbers (D-11). Free-text sampling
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
from intention.behaviour.generated import (
    GENERATED_CONDITIONS,
    Generation,
    GenerationError,
    TurnRecord,
    condition_blocks,
    continue_condition,
    cut_at_marker,
    masked_spans,
    start_generation,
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
from intention.behaviour.sampling import (
    DrawKey,
    Sampler,
    crn_sampler,
    gumbel_noise,
    sample_token,
)

__all__ = [
    "GENERATED_CONDITIONS",
    "NO_CANDIDATES",
    "YES_CANDIDATES",
    "AnswerTokenError",
    "AnswerTokens",
    "CheckpointReading",
    "DrawKey",
    "ForkError",
    "Generation",
    "GenerationError",
    "Reading",
    "Sampler",
    "TurnRecord",
    "answer_log_probs",
    "answer_tokens",
    "belief_check_passes",
    "condition_blocks",
    "continue_condition",
    "crn_sampler",
    "cut_at_marker",
    "fork_and_ask",
    "gumbel_noise",
    "held_push",
    "masked_spans",
    "push_value_at_checkpoint",
    "read_answer",
    "run_with_checkpoints",
    "sample_token",
    "start_generation",
]
