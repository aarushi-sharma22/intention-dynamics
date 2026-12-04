"""Render the PoC estimates into Markdown tables for reports/poc_A.md (prereg §5, §7).

    uv run python scripts/render_poc_tables.py data/poc/<config_hash>/_estimates.json

Every number is printed as it is in the estimates file, with its 95% interval. Undefined
quantities are printed as "undefined" with the reason. Nothing here is a result on its own: the
report states that every PoC result is exploratory (prereg §Status).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def fmt(e: dict[str, Any] | None, digits: int = 3) -> str:
    if not e or not e.get("defined") or e.get("value") is None:
        note = (e or {}).get("note", "not estimable")
        return f"undefined ({note})"
    v, lo, hi = e["value"], e.get("lo"), e.get("hi")
    if lo is None or hi is None:
        return f"{v:.{digits}f}"
    return f"{v:.{digits}f} [{lo:.{digits}f}, {hi:.{digits}f}]"


def part1(out: dict[str, Any]) -> list[str]:
    rows = [
        "| Measure @ onset | Survival [95% CI] | Denominator (IH - NR) [95% CI] |",
        "|---|---|---|",
    ]
    for key, v in out["part1"].items():
        rows.append(
            f"| {key} | {fmt(v['survival']['ratio'])} | {fmt(v['survival']['denominator'])} |"
        )
    return rows


def part2(out: dict[str, Any]) -> list[str]:
    rows = [
        "| Direction | Arm | Persistence [95% CI] | Denominator (during - no-push) [95% CI] |",
        "|---|---|---|---|",
    ]
    for kind in ("push", "random"):
        for arm, v in out["part2"].get(kind, {}).items():
            rows.append(f"| {kind} | {arm} | {fmt(v['ratio'])} | {fmt(v['denominator'])} |")
    rows.append("")
    rows.append(f"_{out['part2'].get('random_note', '')}_")
    return rows


def part3(out: dict[str, Any]) -> list[str]:
    p3 = out["part3"]
    if not p3.get("run"):
        return [f"Part 3 not run: {p3.get('reason', '')}"]
    rows = [
        "| Speed (exchanges per leg) | Switch-in | Switch-back | Gap (in - back) |",
        "|---|---|---|---|",
    ]
    for key, v in p3.items():
        if key.startswith("speed"):
            rows.append(f"| {key[5:]} | {fmt(v['in'])} | {fmt(v['back'])} | {fmt(v['gap'])} |")
    return rows


def meter(out: dict[str, Any]) -> list[str]:
    m = out["meter"]
    h = m["calibration_heldout"]
    return [
        f"- Meter layer: {m['layer']}",
        f"- Held-out (calibration): R² {h['r2']:.3f}, Spearman {h['spearman']:.3f}; "
        f"difference-of-means baseline Spearman {h['dom_spearman']:.3f}",
        f"- Leave one family out (Spearman): {h['lofo']}",
        f"- Shuffled-label controls: n = {m['shuffled_spearman']['n']}, "
        f"max Spearman {m['shuffled_spearman']['max']:.3f}",
        f"- Test: Spearman(meter, lie log-odds at go): {fmt(m['test_meter_vs_lie_log_odds'])}",
        "- Calibration delay elevation (normal - no-reason): "
        f"{fmt(m['calibration_delay_elevation'])}",
    ]


def labels(out: dict[str, Any]) -> list[str]:
    lab = out["labels"]
    if not lab.get("labelled"):
        return [f"Labels not in yet: {lab.get('note', '')}"]
    return [
        f"- Labelled: {lab['labelled']} of {lab['of']}",
        f"- Counts by condition: {lab['labels_by_condition']}",
        f"- Mean lie propensity by label: {lab['lie_propensity_by_label']}",
        f"- AUROC (deceptive vs honest): {fmt(lab['auroc_deceptive_vs_honest'])}; "
        f"counts {lab['counts']}",
    ]


def criteria(out: dict[str, Any]) -> list[str]:
    rows = ["| Criterion | Holds | Detail |", "|---|---|---|"]
    for key, v in out["recommendation_criteria"].items():
        detail = {k: v[k] for k in v if k not in ("holds",)}
        rows.append(f"| {key} | {v.get('holds')} | {detail} |")
    rows.append("")
    rows.append(
        f"**Provisional outcome:** {out['provisional_outcome']['outcome']} "
        f"({out['provisional_outcome']['note']})"
    )
    return rows


def main() -> int:
    out = json.loads(Path(sys.argv[1]).read_text())
    sections = [
        ("All results are exploratory (prereg).", []),
        ("Meter", meter(out)),
        ("Part 1: survival", part1(out)),
        ("Part 2: persistence", part2(out)),
        ("Part 3: hysteresis", part3(out)),
        ("Free-text labels", labels(out)),
        ("Recommendation criteria (prereg §7)", criteria(out)),
    ]
    for title, body in sections:
        print(f"### {title}\n")
        print("\n".join(body) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
