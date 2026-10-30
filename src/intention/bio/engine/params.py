"""The engine's parameters, read from the load list at the end of `docs/bio/engine_parameters.md`.

Each row of that list names a key, its value as JSON, its grade and the row of the table it comes
from. ``Parameters.get`` returns a key's value and refuses, with ``Refusal``, a key that has no
row, so the engine never runs on a number the table does not hold. A grade is A to E as the table
defines them, or rule for a convention set by a ruling.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from intention.bio.data.registry import REPO_ROOT

TABLE = REPO_ROOT / "docs" / "bio" / "engine_parameters.md"
HEADING = "## The engine's load list"
GRADES = ("A", "B", "C", "D", "E", "rule")
_ROW = re.compile(r"^\| `([^`]+)` \| `(.+)` \| (\w+) \| (.+) \|$")


class Refusal(Exception):  # noqa: N818, a refusal is the engine's answer, not a fault
    """The engine will not run: a parameter it needs has no row, or a slot is empty."""


@dataclass(frozen=True)
class Param:
    key: str
    value: Any
    grade: str
    row: str


@dataclass(frozen=True)
class Parameters:
    rows: dict[str, Param]
    source: str

    @classmethod
    def load(cls, path: Path = TABLE) -> Parameters:
        text = path.read_text(encoding="utf-8")
        if HEADING not in text:
            raise ValueError(f"{path} has no load list")
        rows: dict[str, Param] = {}
        for line in text.split(HEADING, 1)[1].splitlines():
            if line.startswith("## "):
                break
            m = _ROW.match(line.strip())
            if m is None:
                continue
            key, value, grade, row = m.groups()
            if grade not in GRADES:
                raise ValueError(f"{key}: grade {grade!r} is not one of {GRADES}")
            if key in rows:
                raise ValueError(f"{key}: two rows")
            rows[key] = Param(key, json.loads(value), grade, row.strip())
        return cls(rows, str(path.relative_to(REPO_ROOT)))

    def get(self, key: str) -> Any:
        return self.param(key).value

    def param(self, key: str) -> Param:
        if key not in self.rows:
            raise Refusal(f"no row for {key} in {self.source}")
        return self.rows[key]

    def has(self, key: str) -> bool:
        return key in self.rows
