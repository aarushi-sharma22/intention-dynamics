"""Each run names its datasets, and a run fails on any dataset its ruling did not name (D-389).

No script keeps a default list of datasets to read. A script holds the datasets its ruling
named, with that ruling, and each run takes the datasets it reads from its own command line.
``check`` refuses an empty list, a repeated name and any name outside the ruling's, before any
file is opened.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence


class UnnamedDatasetError(ValueError):
    """A run named no dataset, named one twice, or named one its ruling did not name."""


def check(asked: Sequence[str], named: Iterable[str], ruling: str) -> tuple[str, ...]:
    """The datasets ``asked`` for, in order, once each is shown to be one ``ruling`` named."""
    allowed = tuple(named)
    listing = ", ".join(allowed)
    if not asked:
        raise UnnamedDatasetError(
            f"name the datasets to read, from those {ruling} named: {listing}"
        )
    if len(set(asked)) != len(asked):
        raise UnnamedDatasetError(f"a dataset is named twice: {', '.join(asked)}")
    outside = [d for d in asked if d not in allowed]
    if outside:
        raise UnnamedDatasetError(
            f"{', '.join(outside)} not named by {ruling}, which named {listing}"
        )
    return tuple(asked)


def check_all(asked: Sequence[str], named: Iterable[str], ruling: str) -> tuple[str, ...]:
    """As ``check``, for a run that reads every dataset its ruling named together: it refuses a
    list that leaves one out, so that the run still names each dataset it reads."""
    allowed = tuple(named)
    names = check(asked, allowed, ruling)
    missing = [d for d in allowed if d not in names]
    if missing:
        raise UnnamedDatasetError(
            f"this run reads every dataset {ruling} named, so name all of them:"
            f" {', '.join(allowed)}. Missing: {', '.join(missing)}"
        )
    return names
