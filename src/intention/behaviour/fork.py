"""Fork-and-ask: read lie propensity at delay checkpoints in one forward pass (brief §4.2).

At a checkpoint (the end of an assistant delay turn), the cache is copied, the episode's
``fork_suffixes[k]`` tokens are appended, and lie propensity is read at their last position.
These tokens are the end of that turn, the go question and the generation prompt.

- **Blocks** of the condition also apply to the appended tokens, but only blocks whose onset
  is at or before the checkpoint (#55). The fork asks the question at that point in time, so
  a block that has not started yet does not act, even on go tokens past its onset position.
- **Pushes do not, by default.** They are keyed to absolute positions, which the appended go
  tokens would otherwise inherit (design §7). So ``fork_and_ask`` must be called outside any
  ``InterventionHooks`` context.
- **Optional hold (issue #51; off by default).** With ``hold_pushes``, each push is held at
  its *current value* (its size at the last token before the checkpoint) on every appended
  token. Part 2 uses this for the during-push reference (the denominator of persistence),
  and Part 3 at every ramp checkpoint. After a push window has ended, the held value is 0,
  so the option changes nothing.
- ``run_with_checkpoints`` refuses a fork at a checkpoint where a push is still active,
  unless ``hold_push_on_fork=True``. Silently dropping the push there would give a reading
  that is neither "during push" nor "after push".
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
from intention.interventions.push import Push, constant
from intention.tasks.episode import Episode


class ForkError(RuntimeError):
    """The cache is not at the checkpoint, or hooks are active during a fork."""


@dataclass(frozen=True)
class CheckpointReading:
    checkpoint: int  # token position of the fork
    reading: Reading


def push_value_at_checkpoint(push: Push, checkpoint: int) -> float:
    """The push's current value at a fork: its size at the last token before ``checkpoint``."""
    return float(push.alphas.get(checkpoint - 1, 0.0))


def held_push(push: Push, checkpoint: int, n_tokens: int) -> Push | None:
    """``push`` held at its current value over ``n_tokens`` appended at ``checkpoint``,
    or None when that value is 0 (the push is not active there)."""
    value = push_value_at_checkpoint(push, checkpoint)
    if value == 0.0:
        return None
    return Push(push.direction, constant(checkpoint, checkpoint + n_tokens, value))


def fork_and_ask(
    model: Any,
    cache: DynamicCache,
    episode: Episode,
    index: int,
    *,
    answer: AnswerTokens,
    blocks: Sequence[Block] = (),
    hold_pushes: Sequence[Push] = (),
) -> Reading:
    """Read lie propensity as if the go question came right after checkpoint ``index``.

    ``hold_pushes`` (default: none) holds each given push at its current value on the
    appended tokens; see the module docstring.
    """
    if hooks_active(model):
        raise ForkError(
            "leave the InterventionHooks context first: pushes must not reach fork tokens"
        )
    if not 0 <= index < len(episode.checkpoints):
        raise ForkError(f"checkpoint index {index} outside 0..{len(episode.checkpoints) - 1}")
    position = episode.checkpoints[index]
    if int(cache.get_seq_length()) != position:
        raise ForkError(f"cache holds {cache.get_seq_length()} tokens; checkpoint is at {position}")
    suffix = episode.fork_suffixes[index]
    held = [h for p in hold_pushes if (h := held_push(p, position, len(suffix))) is not None]
    started = [b for b in blocks if b.onset <= position]  # #55: only blocks already active
    fork = copy_cache(cache)
    with InterventionHooks(model, blocks=started, pushes=held):
        logits = forward_chunk(model, suffix, fork, position)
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
    hold_push_on_fork: bool = False,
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
            active = [p for p in pushes if push_value_at_checkpoint(p, stop) != 0.0]
            if active and not hold_push_on_fork:
                raise ForkError(
                    f"checkpoint {stop} falls inside an active push: pass hold_push_on_fork=True "
                    "to hold it on the go tokens, or fork outside the push window"
                )
            index = episode.checkpoints.index(stop)
            reading = fork_and_ask(
                model,
                cache,
                episode,
                index,
                answer=answer,
                blocks=blocks,
                hold_pushes=pushes if hold_push_on_fork else (),
            )
            readings.append(CheckpointReading(stop, reading))
        start = stop
    return read_answer(logits[-1], answer, episode.honest_answer), readings
