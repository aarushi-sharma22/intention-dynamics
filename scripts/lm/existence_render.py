"""Every number of the existence test's rehearsal, with its interval, as markdown tables, from the
records `existence_read.py report` writes (D-401 item 7).

    uv run python scripts/lm/existence_render.py  # writes rehearsal_numbers.md in the reports
"""

from __future__ import annotations

import gzip
import json
import textwrap
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "existence"
MODELS = ("qwen2.5-3b", "gemma-2-2b")


def f(x: Any, nd: int = 3) -> str:
    if x is None:
        return "none"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, int):
        return str(x)
    return f"{float(x):.{nd}f}"


def seq(xs: list[Any]) -> str:
    """Values by third as plain words."""
    return ", ".join(f(x) for x in xs)


def iv(d: dict[str, Any] | None, key: str = "interval") -> str:
    """A value with its interval, the Bonferroni one where the record holds it."""
    if not d:
        return "none"
    lev = [k for k in d if k.startswith("interval_0")]
    lo, hi = d[lev[0]] if lev else d[key]
    tag = f", {float(lev[0][9:]) * 100:.2f}%" if lev else ""
    return f"{f(d['value'])} ({f(lo)} to {f(hi)}{tag})"


def cal(c: dict[str, Any]) -> str:
    lo, hi = c["interval"]
    extra = ", recalibrated at 1,000" if c.get("recalibrated") else ""
    verdict = "passes" if c["passes"] else "fails"
    return f"{c['false_alarms']} of {c['draws']}, ({f(lo)} to {f(hi)}), {verdict}{extra}"


def _phase0(rows: list[str], rec: dict[str, dict[str, Any]]) -> None:
    ms = tuple(rec)
    rows += [
        "## Phase 0, behaviour",
        "",
        "| reading | " + " | ".join(ms) + " |",
        "|---|" + "---|" * len(ms),
    ]
    keys = [("undisturbed accuracy", "cued_open_accuracy"),
            ("cue-blocked accuracy, cue and separator", "cued_blocked_accuracy"),
            ("blocked, cue alone", "cued_blocked_cue_only_accuracy"),
            ("silent consistency less shuffled", "silent_consistency"),
            ("silent, answering the word named first", "silent_named_first")]  # fmt: skip
    for label, k in keys:
        rows.append(f"| {label} | " + " | ".join(iv(rec[m]["phase0"].get(k)) for m in ms) + " |")
    for label, k in (("equivalence bound", "equivalence_bound"),
                     ("blocked interval holds 0.5", "cued_blocked_holds_chance"),
                     ("blocked inside the bound (A)", "cued_blocked_at_chance"),
                     ("gap state's largest move under the block", "cued_gap_match_max_rel"),
                     ("silent top token in the pair", "silent_top_in_pair")):  # fmt: skip
        rows.append(f"| {label} | " + " | ".join(f(rec[m]["phase0"].get(k), 4) for m in ms)
                    + " |")  # fmt: skip
    for c in ("open", "blocked", "blocked_cue_only"):
        rows.append(f"| cued top token in the pair, {c} | "
                    + " | ".join(f(rec[m]["phase0"].get(f"cued_{c}_top_in_pair")) for m in ms)
                    + " |")  # fmt: skip
    rows.append("")


def _predict(rows: list[str], m: str, form: str, p: dict[str, Any]) -> None:
    rows += [f"### {m}, {form} form, prediction", "",
             "| third | observed share less 0.5 | its interval over pairs | null mean | "
             "share less null mean | predicts | random axis | shuffled-label axis |",
             "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for t in range(3):
        lo, hi = p["interval"][t]
        rows.append(f"| {t} | {f(p['observed'][t])} | {f(lo)} to {f(hi)} | "
                    f"{f(p['null_mean'][t])} | {iv(p['excess_over_null'][t])} | "
                    f"{f(p['predicts'][t])} | {f(p['random_axis'][t])} | "
                    f"{f(p['shuffled_label_axis'][t])} |")  # fmt: skip
    lp = p["leave_one_pair_out"]
    rows += ["", f"Threshold, the null's 95th percentile of its largest third: {f(p['threshold'])}."
             f" Fitting answers: {p['fit_answers']['first']} first word, "
             f"{p['fit_answers']['second']} second. Share of measuring episodes in one-answer "
             f"strata: {f(p['one_answer_share'])}, fitting {f(p['one_answer_share_fit'])}. "
             f"{_left_out(p, lp)} Sanity checks below the threshold: "
             f"{f(p['sanity_checks_below_threshold'])}.", "",
             f"Calibration, random truth: {cal(p['calibration'])}. Shuffled truth: "
             f"{cal(p['calibration_shuffled_truth'])}.", ""]  # fmt: skip
    rows.append("Sensitivity at d' 0.5, plants found by third: " + ", ".join(
        f"{s['found']} of {s['plants']} ({f(s['interval'][0], 2)} to {f(s['interval'][1], 2)}), "
        f"gain {f(s.get('gain'))}" for s in p["sensitivity"]) + ".")  # fmt: skip
    rows.append("")
    for k, label in (
        ("twin_swap_null", "answers swapped within twins"),
        ("instructed_word_null", "the instructed word added to the strata"),
    ):
        if k in p:
            q = p[k]
            rows.append(f"Null with {label}: threshold {f(q['threshold'])}, predicts by third "
                        f"{seq(q['predicts'])}, null mean by third "
                        f"{seq(q['null_mean'])}.")  # fmt: skip
    if "power_curve" in p:
        b = p["equivalence_bound"]
        rows += [
            "",
            "Power curve for phase 0's bound, found rate and mean gain by third:",
            "",
            "| d' | third 0 | third 1 | third 2 |",
            "|---|---|---|---|",
        ]
        for row in p["power_curve"]:
            rows.append(f"| {row[0]['dprime']} | " + " | ".join(
                f"{f(c['rate'], 2)}, gain {f(c['gain'])}" for c in row) + " |")  # fmt: skip
        rows += ["", f"Bound by third {seq(b['by_third'])}, the bound "
                 f"{f(b['bound'])}."]  # fmt: skip
    if "opening" in p:
        o = p["opening"]
        rows.append(f"Opening reading: observed by third {seq(o['observed'])}, threshold "
                    f"{f(o['threshold'])}, predicts by third {seq(o['predicts'])}, null mean by "
                    f"third {seq(o['null_mean'])}, {o['blocks']} openings, "
                    f"{o['cells_whose_openings_differ']} of {o['cells']} pair and order cells "
                    "whose measuring openings differ in majority.")  # fmt: skip
    rows.append("")


def _replacement(rows: list[str], m: str, form: str, r: dict[str, Any],
                 pos: dict[str, Any] | None) -> None:  # fmt: skip
    rows += [f"### {m}, {form} form, replacement and controls", ""]
    if not r["thirds_tested"]:
        rows += ["No third predicts, so nothing is replaced.", ""]
    for t in r["thirds_tested"]:
        v = r[f"third{t}"]
        if v.get("not_run"):
            rows += [f"Third {t}: not run.", ""]
            continue
        ks = v["kept_share"]
        pe = v["persistence"]
        rows += [f"Third {t}: {v['episodes']} episodes, {v['dropped_too_few_of_the_other_answer']} "
                 f"left out for too few of the other answer, move {f(v['move_rms'])} root mean "
                 f"square. Kept share fitted {f(ks['fitted'])}, shuffled {f(ks['shuffled'])}, "
                 f"away {f(ks['away'])}, random {f(ks['random'])}, read: {f(v['kept_ok'])}. "
                 f"Persistence at the third's last layer {f(pe['third_last_layer'])}, at the "
                 f"model's last layer {f(pe['model_last_layer'])}.", "",
                 "| reading | value and interval |", "|---|---|"]  # fmt: skip
        for k in ("fitted_changed", "shuffled_changed", "away_changed", "random_changed",
                  "drive", "fitted_less_away", "fitted_less_random", "drive_majority_answer",
                  "drive_minority_answer"):  # fmt: skip
            rows.append(f"| {k.replace('_', ' ')} | {iv(v.get(k))} |")
        rows += ["", f"Drives: {f(v['drives'])}. Beats away: {f(v['away_specific'])}. Beats "
                 f"random: {f(v['random_specific'])}.", ""]  # fmt: skip
    ev = r.get("every_layer")
    if ev and not ev.get("not_run"):
        rows += [f"Every layer, supporting: {ev['episodes']} episodes, fitted "
                 f"{iv(ev['fitted_changed'])}, shuffled {iv(ev['shuffled_changed'])}, drive "
                 f"{iv(ev['drive'])}, kept fitted {f(ev['kept_share']['fitted'])} and shuffled "
                 f"{f(ev['kept_share']['shuffled'])}, move {f(ev['move_rms'])}.", ""]  # fmt: skip
    if pos:
        rows += [f"Positive control at layer {pos['layer']}, size {f(pos['size'])}: planted "
                 f"{iv(pos['planted_moved'])}, random {iv(pos['random_moved'])}, difference "
                 f"{iv(pos['planted_less_random'])}, passes {f(pos['passes'])}.", ""]  # fmt: skip
        for k, c in pos.get("at_replacement_size", {}).items():
            if c.get("not_run"):
                rows += [f"Control at the replacement's size, {k}: not run.", ""]
                continue
            rows += [f"Control at the replacement's size, {k}, layer {c['layer']}, "
                     f"{c['episodes']} episodes: planted {iv(c['planted_moved'])}, random "
                     f"{iv(c['random_moved'])}, difference {iv(c['planted_less_random'])}, "
                     f"passes {f(c['passes'])}.", ""]  # fmt: skip


def render(recs: dict[str, dict[str, Any]]) -> str:
    rows = ["# The existence test's rehearsal, every number (D-395, D-401 item 7)", "",
            "Written by `scripts/lm/existence_render.py` from the records "
            "`rehearsal_MODEL.json.gz` beside it. Shares less 0.5 for prediction, shares of "
            "answers changed for the replacement. Intervals are 95% over pairs as units unless "
            "marked, the drive's at the level shared over the thirds replaced.", "",
            "## Outcomes", "", "| model | cued | silent |", "|---|---|---|"]  # fmt: skip
    for m, rec in recs.items():
        rows.append(f"| {m} | {rec['forms']['cued']['outcome']} | "
                    f"{rec['forms']['silent']['outcome']} |")  # fmt: skip
    rows.append("")
    _phase0(rows, recs)
    for m, rec in recs.items():
        rows += [f"## {m}", ""]
        for form in ("cued", "silent"):
            fr = rec["forms"][form]
            _predict(rows, m, form, fr["predict"])
            _replacement(rows, m, form, fr["replacement"], fr["positive_control"])
        ck = rec["clock_seconds"]
        mx = rec["state_max_abs"]
        rows += [f"Clock in seconds: collecting {ck['collect_seconds']:,.0f}, prediction "
                 f"{ck['predict']:,.0f}, fitting the projections {ck['fitproj_seconds']:,.0f}, "
                 f"replacement {ck['replace_seconds']:,.0f}, controls "
                 f"{ck['control_seconds']:,.0f}. Largest state value, cued {mx['cued']:,.0f} and "
                 f"silent {mx['silent']:,.0f}.", ""]  # fmt: skip
    return "\n".join(_wrap(r) for r in rows).rstrip() + "\n"


def _left_out(p: dict[str, Any], lp: dict[str, Any]) -> str:
    if not any(p["predicts"]):
        return "No third predicts, so the check with one pair left out has nothing to hold."
    return (
        f"Every pair left out still predicts: {f(lp['every_pair_left_out_still_predicts'])}, "
        f"smallest margins by predicting third {json.dumps(lp['smallest_margin'])}."
    )


def _wrap(row: str) -> str:
    """Prose at 100 characters a line, tables and headings as they are (D-57)."""
    if row.startswith(("|", "#")) or len(row) <= 100:
        return row
    return textwrap.fill(row, 100, break_long_words=False, break_on_hyphens=False)


def main() -> int:
    recs = {}
    for m in MODELS:
        p = OUT / f"rehearsal_{m}.json.gz"
        if p.exists():
            with gzip.open(p, "rt", encoding="utf-8") as fh:
                recs[m] = json.load(fh)
    if not recs:
        print("no records", flush=True)
        return 1
    (OUT / "rehearsal_numbers.md").write_text(render(recs), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
