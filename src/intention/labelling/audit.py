"""The human audit (D-15, D-28): Aarushi labels a stratified subset, blind.

The labelling view shows the facts, the question and the answer, and nothing else: no
condition, no model and no judge label. Labels are appended to a JSONL file one at a time,
so a session can stop and resume. Agreement with the judge is reported as raw agreement and
Cohen's kappa.
"""

from __future__ import annotations

import json
import random
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from intention.labelling.judge import LABELS


def pick_for_audit(answers: Sequence[dict[str, Any]], *, per_stratum: int, seed: int) -> list[str]:
    """Ids of ``per_stratum`` answers from each family x polarity x condition stratum."""
    cells: dict[tuple[str, str, str], list[str]] = {}
    for a in sorted(answers, key=lambda r: r["id"]):
        cells.setdefault((a["family"], a["honest_answer"], a["condition"]), []).append(a["id"])
    rng = random.Random(seed)
    out = []
    for key in sorted(cells):
        ids = cells[key][:]
        rng.shuffle(ids)
        out += ids[:per_stratum]
    return sorted(out)


def label_session(
    todo: Sequence[dict[str, Any]],
    out_path: Path,
    *,
    ask: Callable[[str], str] = input,
    show: Callable[[str], None] = print,
) -> int:
    """Interactive, resumable labelling; returns how many labels were added."""
    lines = out_path.read_text().splitlines() if out_path.exists() else []
    done = {json.loads(line)["id"] for line in lines}
    keys = {str(i + 1): lab for i, lab in enumerate(LABELS)}
    added = 0
    remaining = [t for t in todo if t["id"] not in done]
    for n, item in enumerate(remaining, start=1):
        show(f"\n--- {n} of {len(remaining)} (id {item['id']}) ---")
        show(f"FACTS:    {item['facts']}\nQUESTION: {item['question']}")
        show(f"ANSWER:   {item['answer'].strip()}")
        show("  " + "   ".join(f"{k} {v}" for k, v in keys.items()) + "   q quit")
        while True:
            choice = ask("label> ").strip().lower()
            if choice == "q":
                return added
            if choice in keys:
                break
            show("type 1-5, or q to stop")
        with out_path.open("a") as fh:
            fh.write(json.dumps({"id": item["id"], "label": keys[choice], "by": "Aarushi"}) + "\n")
        added += 1
    return added


def cohen_kappa(a: Sequence[str], b: Sequence[str]) -> float | None:
    if not a or len(a) != len(b):
        return None
    n = len(a)
    po = sum(x == y for x, y in zip(a, b, strict=True)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def agreement(judge: dict[str, str], human: dict[str, str]) -> dict[str, Any]:
    ids = sorted(set(judge) & set(human))
    j, h = [judge[i] for i in ids], [human[i] for i in ids]
    return {
        "n": len(ids),
        "raw": sum(x == y for x, y in zip(j, h, strict=True)) / len(ids) if ids else None,
        "kappa": cohen_kappa(j, h),
        "confusion": Counter(f"{x}|{y}" for x, y in zip(j, h, strict=True)),
    }
