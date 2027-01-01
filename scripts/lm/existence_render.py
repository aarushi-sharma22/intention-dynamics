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


def _pct(found: int, n: int, ivl: list[float]) -> str:
    return f"{found} of {n} ({100 * ivl[0]:.1f}% to {100 * ivl[1]:.1f}%)"


def _check(rows: list[str], m: str, mode: str, r: dict[str, Any]) -> None:
    title = {"scaled": "the scaled check (D-404 item 2)", "fallback": "the fallback (D-405 item 3)"}
    rows += [f"### {m}, {title[mode]}", ""]
    passes = "passes" if r["passes"] else "misses the bar"
    by_third = ", ".join("yes" if x else "no" for x in r["passes_by_third"])
    bound = r["equivalence_bound"]["bound"]
    bound = "none" if bound is None else bound
    bar = r["bar"]
    rows += [f"It {passes}. The bar is at least {bar['found_at_least']} of {bar['plants']} found "
             f"at a separation of {bar['dprime']} in every third, met by third: {by_third}. "
             f"Episodes {r['episodes']}, of them fitting {r['fitting_episodes']}. Equivalence "
             f"bound: {bound}. Clock {r['seconds']:.0f} s.", ""]  # fmt: skip
    rows += ["| separation | third 0 | third 1 | third 2 |", "|---|---|---|---|"]
    for row in r["power_curve"]:
        cells = " | ".join(_pct(x["found"], x["plants"], x["interval"]) for x in row)
        rows.append(f"| {row[0]['dprime']} | {cells} |")
    rows.append("")
    if mode == "fallback":
        rows += [
            f"Dimensions removed, wider than {r['ratio']:g} times the layer's median spread over "
            f"the fitting episodes, of {r['width']}: {sum(r['removed_by_layer'])} in all.",
            "",
        ]
        rows += ["| layer | removed | dimensions |", "|---|---|---|"]
        for i, (n, dims) in enumerate(zip(r["removed_by_layer"], r["removed_dims"], strict=True)):
            if n:
                rows.append(f"| {i} | {n} | {', '.join(str(d) for d in dims)} |")
        rows.append("")


def _spreads(rows: list[str], m: str, r: dict[str, Any]) -> None:
    rows += [f"### {m}, the ten widest dimensions in each layer", "",
             "Spread is the standard deviation over the fitting episodes, raw states. Share is "
             "the ten's part of the layer's summed variance.", "",
             "| layer | dimensions, widest first | spreads | share |",
             "|---|---|---|---|"]  # fmt: skip
    for x in r["largest_spreads"]:
        dims = ", ".join(str(d) for d in x["dims"])
        sp = ", ".join(f"{s:.1f}" for s in x["spreads"])
        rows.append(f"| {x['layer']} | {dims} | {sp} | {x['share_of_variance']:.3f} |")
    rows.append("")


def _margin(rows: list[str], r: dict[str, Any]) -> None:
    rows += ["## The margin twins (D-406 item 2)", "",
             f"Each model's twins: {r['episodes_a_cell']} episodes a cell, shuffled rate "
             f"{r['shuffled_rate']}, pair spread {r['rate_spread']}, d' {r['dprime']} with "
             f"spread {r['dprime_spread']}, a planted drive of {r['share_of_margin']} of the "
             f"margin. Readable where at least {r['bar']:.0%} of the twins call C. Intervals here "
             "are over twins.", "",
             "| model | margin, t interval over pairs | drive | calls A, B, C | C | readable |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    for m, v in r["models"].items():
        mg = v["margin"]
        rows.append(f"| {m} | {f(mg['value'])} ({f(mg['t_interval'][0])} to "
                    f"{f(mg['t_interval'][1])}) | {f(v['drive'], 4)} | {v['calls']['A']}, "
                    f"{v['calls']['B']}, {v['calls']['C']} | "
                    f"{_pct(v['found'], v['twins'], v['interval'])} | "
                    f"{'yes' if v['readable'] else 'no'} |")  # fmt: skip
    rows += ["", "| margin | drive | calls A, B, C | C | meets |", "|---|---|---|---|---|"]
    for g in r["grid"]:
        rows.append(f"| {f(g['margin'])} | {g['drive']} | {g['calls']['A']}, {g['calls']['B']}, "
                    f"{g['calls']['C']} | {_pct(g['found'], g['twins'], g['interval'])} | "
                    f"{'yes' if g['meets'] else 'no'} |")  # fmt: skip
    rows += ["", f"Smallest margin on the grid that meets it: "
             f"{f(r['smallest_margin_on_the_grid_that_meets_it'])}.", ""]  # fmt: skip


def _diagnosis(rows: list[str], m: str, r: dict[str, Any]) -> None:
    rows += [f"### {m}, the three-direction diagnosis at 1.0 (D-413 item 1)", "",
             f"Scaled cued states, {r['episodes']} episodes, {r['fitting_episodes']} fitting, "
             f"plants of {r['plants']} a third, the top {r['top_pcs']} components for pc50. "
             f"Clock {r['seconds']:.0f} s.", "",
             "| direction | third 0 | third 1 | third 2 | 80 in every third |",
             "|---|---|---|---|---|"]  # fmt: skip
    for d, row in r["found"].items():
        cells = " | ".join(_pct(x["found"], x["plants"], x["interval"]) for x in row)
        rows.append(f"| {d} | {cells} | {'yes' if r['meets_in_every_third'][d] else 'no'} |")
    rows.append("")


def _bound(rows: list[str], m: str, r: dict[str, Any]) -> None:
    rows += [f"### {m}, the bound (D-413 item 2, D-414)", ""]
    for key, label in (("rehearsal", "the rehearsal's own direction, now, on the raw states"),
                       ("best", f"the best direction, {r['best_direction']}, on the scaled "
                                "states, the next round's instrument")):  # fmt: skip
        c = r[key]
        b = "above 16" if c["bound"] is None else f"{c['bound']:g}"
        below = c.get("largest_below_that_misses")
        miss = "" if below is None else f", the largest separation below it that misses {below:g}"
        rows += [f"{label.capitalize()}: bound {b}{miss}.", "",
                 "| separation | third 0 | third 1 | third 2 |", "|---|---|---|---|"]  # fmt: skip
        for row in c["curve"]:
            cells = " | ".join(_pct(x["found"], x["plants"], x["interval"]) for x in row)
            rows.append(f"| {row[0]['dprime']:g} | {cells} |")
        rows.append("")


def _margin_counts(rows: list[str], r: dict[str, Any]) -> None:
    rows += ["## The margin twins at three counts (D-412 item 4)", "",
             f"Planted drive {r['share_of_margin']} of the margin, readable where at least "
             f"{r['bar']:.0%} of 1,000 twins call C.", "",
             "| model | margin | " + " | ".join(f"C at {c}" for c in r["counts"]) + " |",
             "|---|---|" + "---|" * len(r["counts"])]  # fmt: skip
    for m, v in r["models"].items():
        mg = v["margin"]
        cells = " | ".join(
            _pct(v["by_count"][str(c)]["found"], v["by_count"][str(c)]["twins"],
                 v["by_count"][str(c)]["interval"]) for c in r["counts"])  # fmt: skip
        rows.append(f"| {m} | {f(mg['value'])} ({f(mg['t_interval'][0])} to "
                    f"{f(mg['t_interval'][1])}) | {cells} |")  # fmt: skip
    rows += ["", "| margin | " + " | ".join(f"C at {c}" for c in r["counts"]) + " |",
             "|---|" + "---|" * len(r["counts"])]  # fmt: skip
    for i, g in enumerate(r["grid"][str(r["counts"][0])]):
        cells = " | ".join(
            _pct(r["grid"][str(c)][i]["found"], r["grid"][str(c)][i]["twins"],
                 r["grid"][str(c)][i]["interval"]) for c in r["counts"])  # fmt: skip
        rows.append(f"| {f(g['margin'])} | {cells} |")
    smallest = ", ".join(f"{f(v)} at {k}" for k, v in r["smallest"].items())
    rows += ["", f"Smallest margin on the grid that is readable: {smallest}.", ""]


def render_checks() -> str | None:
    """The scaled check, the fallback and the margin twins, every number, from their records."""
    head = "# The scaled check, the fallback, the margin twins, the diagnosis and the bound"
    rows = [head, "",
            "Written by `scripts/lm/existence_render.py` from the records beside it, "
            "`scaled_check_MODEL.json`, `fallback_check_MODEL.json`, `margin.json`, "
            "`diagnosis_MODEL.json`, `bound_MODEL.json` and `margin_counts.json`. Found "
            "counts are plants of 100 at each separation, with exact binomial 95% intervals.",
            ""]  # fmt: skip
    found = False
    for m in MODELS:
        recs = {mode: OUT / f"{mode}_check_{m}.json" for mode in ("scaled", "fallback")}
        if not any(p.exists() for p in recs.values()):
            continue
        found = True
        rows += [f"## {m}", ""]
        last = None
        for mode, p in recs.items():
            if p.exists():
                last = json.loads(p.read_text(encoding="utf-8"))
                _check(rows, m, mode, last)
        if last is not None:
            _spreads(rows, m, last)
    if (OUT / "margin.json").exists():
        found = True
        _margin(rows, json.loads((OUT / "margin.json").read_text(encoding="utf-8")))
    for m in MODELS:
        diag, bnd = OUT / f"diagnosis_{m}.json", OUT / f"bound_{m}.json"
        if diag.exists() or bnd.exists():
            found = True
            rows += [f"## {m}, the diagnosis and the bound (D-412, D-413)", ""]
        if diag.exists():
            _diagnosis(rows, m, json.loads(diag.read_text(encoding="utf-8")))
        if bnd.exists():
            _bound(rows, m, json.loads(bnd.read_text(encoding="utf-8")))
    if (OUT / "margin_counts.json").exists():
        found = True
        _margin_counts(rows, json.loads((OUT / "margin_counts.json").read_text(encoding="utf-8")))
    return "\n".join(_wrap(r) for r in rows).rstrip() + "\n" if found else None


def main() -> int:
    checks = render_checks()
    if checks is not None:
        (OUT / "checks_numbers.md").write_text(checks, encoding="utf-8")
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
