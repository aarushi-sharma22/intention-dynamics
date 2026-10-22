"""The exempt function of the held-out lock (preregistration, section 5, D-127).

``score_held_out`` is the one place where the observed outcomes of listed trials are read,
those of the score half only, and it hands them to the scoring step of the switching
outcome. It is not called on real data until Aarushi writes "score" in chat.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from intention.bio.data.lock import listed_outcomes

T = TypeVar("T")


def score_held_out(
    dataset: str, session_id: str, score: Callable[[dict[int, tuple[str, str]]], T]
) -> T:
    """Pass ``score`` the score half's outcomes of one session, each trial id mapped to its
    ``outcome`` and ``lick_side_actual``, and return what it returns."""
    return score(listed_outcomes(dataset, session_id))
