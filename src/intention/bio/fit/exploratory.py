"""Exploratory sections the results notes carry after scoring, built from committed records.

``delay_prediction_lines`` gives D-197 and D-198's cross-dataset prediction: Chen's fitted lifetime
carried to Inagaki's random-delay sessions, as a static store's slope of errors against delay. It
is exploratory and not registered, and it returns no line when its record is absent.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Any

from intention.bio.data.registry import REPO_ROOT

DELAY_RECORD = REPO_ROOT / "reports" / "bio" / "runs" / "exploratory_delay_errors.json.gz"


def _read(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def delay_prediction_lines(heading: str, record: Path = DELAY_RECORD) -> list[str]:
    """The section on the cross-dataset prediction, under ``heading``, with its arithmetic, the
    observed and predicted slopes' intervals pooled and within session, and the caveat that the
    level is offset by errors that are not switches (D-196 to D-198)."""
    rec = _read(record)
    if rec is None or "within" not in rec:
        return []
    life, low, high = rec["lifetime_s"]
    pred, within = rec["predicted_slope"], rec["within"]
    rows = rec["rows"]
    first = rows[0]
    one_s = 100 * (1 - 2 ** (-1 / life))
    return [
        heading,
        "",
        "Exploratory and not registered, added after scoring at Aarushi's request of 29 October "
        "(D-197, D-198). A static store with Chen's fitted lifetime, "
        f"{life:.1f} s, interval {low:.1f} to {high:.1f} s over 57 sessions with the flagged "
        "session out (`reports/bio/chen_fit/exploratory_lifetime.md`), predicts that the share of "
        "trials switched by the end of a delay d is 1 - 2^(-d / lifetime). Carried across "
        f"datasets to Inagaki's {rec['sessions']} random-delay sessions, whose undisturbed trials "
        f"run at delays from {rows[0]['delay_s']:.1f} to {rows[-1]['delay_s']:.1f} s, its slope "
        f"against delay is the prediction. The arithmetic: at {life:.1f} s the predicted share "
        f"after 1 s of delay is 1 - 2^(-1 / {life:.1f}), {one_s:.1f}%, and a least-squares line "
        "through the predicted shares at the sessions' delays, weighted by their trials, rises "
        f"{100 * pred['lifetime']:.2f} points per second, {100 * pred['long']:.2f} to "
        f"{100 * pred['short']:.2f} over the lifetime's interval. Observed, pooled over sessions, "
        f"the error rate rises {100 * rec['observed_slope']:.2f} points per second, 95% interval "
        f"{100 * rec['observed_interval'][0]:.2f} to {100 * rec['observed_interval'][1]:.2f} over "
        "1,000 resamples of sessions. Within session, each session's own slope pooled over "
        f"sessions rises {100 * within['slope']:.2f} points per second, "
        f"{100 * within['interval'][0]:.2f} to {100 * within['interval'][1]:.2f}, against the "
        f"prediction's {100 * within['predicted']['lifetime']:.2f}, "
        f"{100 * within['predicted']['long']:.2f} to {100 * within['predicted']['short']:.2f}, "
        "taken the same way (`reports/bio/exploratory_delay_errors.md`).",
        "",
        f"The level is not predicted. At {first['delay_s']:.1f} s the observed error rate is "
        f"{100 * first['error']:.1f}% against {100 * first['predicted']:.1f}% predicted, since the "
        "store predicts switches only and errors made for other reasons offset the level, as the "
        "decomposition in the Finkelstein draft's Known limits proposes (D-196). The slope, not "
        "the level, is what is compared.",
        "",
    ]
