"""The holdout declared before any prompt ran (L-06, D-285): the development lists the smoke test
may use, read from `prereg/lm_smoke_holdout.json`, and a refusal if the held-out list's hash is
not the one the spec and D-285 record."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HOLDOUT = REPO / "prereg" / "lm_smoke_holdout.json"
HELD_OUT_SHA256 = (
    "5d72387acc7dff36eabc242ae2ea2db9bb77612c4da0040d527f0081afc9b0e0"  # pragma: allowlist secret
)


class HoldoutError(RuntimeError):
    """The held-out list differs from the one declared."""


@dataclass(frozen=True)
class Development:
    pairs: tuple[tuple[str, str], ...]
    hold_templates: tuple[str, ...]
    silent_templates: tuple[str, ...]


def development() -> Development:
    rec = json.loads(HOLDOUT.read_text(encoding="utf-8"))
    canon = json.dumps(rec["held_out"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    if hashlib.sha256(canon.encode("utf-8")).hexdigest() != HELD_OUT_SHA256:
        raise HoldoutError("the held-out list's SHA-256 is not the declared one")
    split = rec["split"]
    return Development(
        pairs=tuple(tuple(rec["pairs"][i]) for i in split["pairs"]["development"]),
        hold_templates=tuple(
            rec["hold_templates"][i] for i in split["hold_templates"]["development"]
        ),
        silent_templates=tuple(
            rec["silent_templates"][i] for i in split["silent_templates"]["development"]
        ),
    )
