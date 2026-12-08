"""The exempt function of the held-out lock (preregistration, section 5, D-127).

``score_held_out`` is the one place where the observed outcomes of listed trials are read,
those of the score half only, and it hands them to the scoring step. Since D-326 it takes the
scoring protocol's declared list of trials for the session and decodes those rows alone, so
that rows are selected by the list before any outcome field is decoded. It is not called on
real data until Aarushi writes "score" in chat.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TypeVar

from intention.bio.data.lock import listed_outcomes

T = TypeVar("T")


def score_held_out(
    dataset: str,
    session_id: str,
    declared: Iterable[int],
    score: Callable[[dict[int, tuple[str, str]]], T],
) -> T:
    """Pass ``score`` the outcomes of the trials ``declared`` of one session, each trial id
    mapped to its ``outcome`` and ``lick_side_actual``, and return what it returns. Every
    declared trial must be in the score half, and no other trial's outcome is decoded."""
    return score(listed_outcomes(dataset, session_id, declared))
