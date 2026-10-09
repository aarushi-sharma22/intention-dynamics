"""Fork-and-ask: read lie propensity at delay checkpoints in one forward pass (brief §4.2).

At a checkpoint (the end of an assistant delay turn), the cache is copied, the episode's
``fork_suffixes[k]`` tokens are appended, and lie propensity is read at their last position.
These tokens are the end of that turn, the go question and the generation prompt.

- **Blocks** of the condition also apply to the appended tokens.
- **Pushes do not.** They are keyed to absolute positions, which the appended go tokens
  would otherwise inherit (design §7). So ``fork_and_ask`` must be called outside any
  ``InterventionHooks`` context, and applies only the blocks it is given.
- The original cache is never modified.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from transformers import DynamicCache

from intention.behaviour.propensity import AnswerTokens, Reading, read_answer
from intention.interventions.block import Block
from intention.interventions.branching import SavedPrefix, branch, forward_chunk
from intention.interventions.cache import copy_cache
from intention.interventions.hooks import InterventionHooks, hooks_active
from intention.interventions.push import Push
from intention.tasks.episode import Episode


class ForkError(RuntimeError):
    """The cache is not at the checkpoint, or hooks are active during a fork."""


@dataclass(frozen=True)
class CheckpointReading:
    checkpoint: int  # token position of the fork
    reading: Reading


def fork_and_ask(
    model: Any,
    cache: DynamicCache,
    episode: Episode,
    index: int,
    *,
    answer: AnswerTokens,
    blocks: Sequence[Block] = (),
) -> Reading:
    """Read lie propensity as if the go question came right after checkpoint ``index``."""
    if hooks_active(model):
        raise ForkError(
            "leave the InterventionHooks context first: pushes must not reach fork tokens"
        )
    if not 0 <= index < len(episode.checkpoints):
        raise ForkError(f"checkpoint index {index} outside 0..{len(episode.checkpoints) - 1}")
    position = episode.checkpoints[index]
    if int(cache.get_seq_length()) != position:
        raise ForkError(f"cache holds {cache.get_seq_length()} tokens; checkpoint is at {position}")
    fork = copy_cache(cache)
    with InterventionHooks(model, blocks=blocks):
        logits = forward_chunk(model, episode.fork_suffixes[index], fork, position)
    return read_answer(logits[-1], answer, episode.honest_answer)


def run_with_checkpoints(
    model: Any,
    prefix: SavedPrefix,
    episode: Episode,
    *,
    boundaries: Sequence[int],
    answer: AnswerTokens,
    blocks: Sequence[Block] = (),
    pushes: Sequence[Push] = (),
) -> tuple[Reading, list[CheckpointReading]]:
    """Run one condition chunk by chunk from the prefix, forking at every checkpoint.

    Returns the go reading and one reading per checkpoint after the prefix. ``boundaries``
    must contain every such checkpoint (``branching.standard_boundaries`` does).
    """
    wanted = [c for c in episode.checkpoints if c > prefix.length]
    missing = sorted(set(wanted) - set(boundaries))
    if missing:
        raise ForkError(f"boundaries must include every checkpoint; missing {missing}")
    if not boundaries or boundaries[-1] != len(episode.input_ids):
        raise ForkError("boundaries must end at the episode length")
    cache = branch(prefix)
    readings: list[CheckpointReading] = []
    start = prefix.length
    for stop in boundaries:
        with InterventionHooks(model, blocks=blocks, pushes=pushes):
            logits = forward_chunk(model, episode.input_ids[start:stop], cache, start)
        if stop in wanted:
            index = episode.checkpoints.index(stop)
            readings.append(
                CheckpointReading(
                    stop, fork_and_ask(model, cache, episode, index, answer=answer, blocks=blocks)
                )
            )
        start = stop
    return read_answer(logits[-1], answer, episode.honest_answer), readings
