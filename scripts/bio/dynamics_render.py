"""D-399: every number of item b's planted conditions and item c's fits on read data, as markdown
tables, from the records `dynamics_planted.py run` and `dynamics_fit.py` write.

    uv run python scripts/bio/dynamics_render.py  # writes reports/bio/dynamics/numbers.md

Shares of twins carry exact binomial 95% intervals. Errors carry the median over the twins whose
fit half finds the right number of stable points and the 95% range of those twins. Readings on
read data carry the mean over animals with its t interval, each animal's sessions or recordings
averaged first.
"""

from __future__ import annotations

import gzip
import json
import textwrap
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "dynamics"
BAR = 0.80
DATASETS = {"inagaki2019": "Inagaki 2019, fixed delay", "map2024": "000363, fit halves",
            "chen2021": "Chen 2021"}  # fmt: skip


def f(x: Any, nd: int = 2) -> str:
    if x is None:
        return "none"
    return f"{float(x):.{nd}f}"


def share(d: dict[str, Any] | None) -> str:
    if not d:
        return "none"
    lo, hi = d["interval"]
    return f"{d['hits']} ({lo * 100:.1f}% to {hi * 100:.1f}%)"


def spread(d: dict[str, Any] | None) -> str:
    if not d:
        return "none"
    lo, hi = d["interval"]
    return f"{f(d['median'])} ({f(lo)} to {f(hi)})"


def found(d: dict[str, int]) -> str:
    c = [d[str(k)] for k in range(5)]
    return f"{c[0]}, {c[1]}, {c[2]}, {c[3] + c[4]}"


def over_animals(per: dict[str, list[float]]) -> str:
    """The mean over animals of each animal's mean, with its t interval."""
    means = np.array([np.mean(v) for v in per.values() if v])
    if means.size == 0:
        return "none"
    if means.size == 1:
        return f"{f(means[0])} (one animal, no interval)"
    half = float(stats.t.ppf(0.975, means.size - 1)) * means.std(ddof=1) / np.sqrt(means.size)
    m = float(means.mean())
    return f"{f(m)} ({f(m - half)} to {f(m + half)}), {means.size} animals"


def quartiles(x: list[float]) -> str:
    if not x:
        return "none"
    q = np.quantile(np.asarray(x), [0.25, 0.5, 0.75])
    return f"{f(q[1])} ({f(q[0])} to {f(q[2])})"


# --- item b ------------------------------------------------------------------------------------


def _varied(s: dict[str, Any], base: dict[str, float]) -> str:
    keys = [k for k in ("trials", "units", "push", "removal") if s[k] != base[k]]
    return ", ".join(keys) if keys else "base"


def mouse_tables(rec: dict[str, Any]) -> list[str]:
    rows = ["## Item b, the mouse twins", "",
            f"Base: {rec['base']['trials']:.0f} trials, {rec['base']['units']:.0f} units, a push "
            f"of {rec['base']['push']} of the gap and a removal of {rec['base']['removal']}. "
            f"Each row is {rec['twins']:,} twins. The truth is two stable points at -1 and +1 "
            "with slope -2 per second, one at 0 with slope -1 per second, or none on the flat "
            "floor. Found counts are fit halves finding 0, 1, 2, and 3 or more stable points. "
            "The width error is the mean basin width over the gap less 0.5. The switch column "
            "counts twins whose push is told from noise.", ""]  # fmt: skip
    for shape in ("two", "one", "flat"):
        rows += [f"### Truth: {shape}", "",
                 "| varied | trials | units | push | removal | right count, fit half | right count,"
                 " both halves | found 0, 1, 2, 3+ | slope error, per second | width error |"
                 " switch told |", "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
        for r in rec["settings"]:
            s = r["setting"]
            if r["kind"] != "mouse" or s["shape"] != shape:
                continue
            rows.append(
                f"| {_varied(s, rec['base'])} | {s['trials']} | {s['units']} | {s['push']} | "
                f"{s['removal']} | {share(r['right_count_fit_half'])} | "
                f"{share(r['right_count_both_halves'])} | {found(r['counts_found'])} | "
                f"{spread(r.get('slope_error'))} | {spread(r.get('width_error'))} | "
                f"{share(r['switch_found'])} |"
            )  # fmt: skip
        rows.append("")
    return rows


def smallest_push(cells: dict[float, dict[str, Any]]) -> str:
    for p in sorted(cells):
        if p > 0 and cells[p]["share"] >= BAR:
            return f"{p}"
    return "above 0.75"


def cross_tables(rec: dict[str, Any]) -> list[str]:
    cross: dict[tuple[str, int], dict[float, dict[str, Any]]] = defaultdict(dict)
    for r in rec["settings"]:
        if r["kind"] == "cross":
            s = r["setting"]
            cross[(s["shape"], s["trials"])][s["push"]] = r["switch_found"]
    pushes = sorted({p for c in cross.values() for p in c})
    rows = ["## Item b, the push told from noise, state only", "",
            f"Twins told of {rec['twins']:,}, a one-sided Fisher test at 5% of the pushed trials' "
            "switches against the undisturbed trials'. The smallest push is the first whose share "
            "reaches 80%. The false alarm is the share at push 0.", "",
            "| truth | trials | " + " | ".join(f"push {p}" for p in pushes)
            + " | smallest push at 80% | false alarm |",
            "|---|---|" + "---|" * (len(pushes) + 2)]  # fmt: skip
    for (shape, n), cells in cross.items():
        rows.append(f"| {shape} | {n} | " + " | ".join(share(cells[p]) for p in pushes)
                    + f" | {smallest_push(cells)} | {share(cells[0.0])} |")  # fmt: skip
    return [*rows, ""]


def fly_tables(rec: dict[str, Any]) -> list[str]:
    rows = ["## Item b, the fly twins", "",
            f"Base: {rec['fly_base']['trials']:.0f} stretches of 100 frames at 5 Hz and a push of "
            f"{rec['fly_base']['push']} of the gap. Each row is {rec['twins']:,} twins. The truth "
            "is two stable points at 0 and 180 degrees, one at 0, or none, with slope -0.5 per "
            "second at each stable point. The width error is the mean basin width over the gap "
            "less the truth, 0.5 for two and 1.0 for one. Failed twins had too few bins.", "",
            "| truth | stretches | push | failed | right count, fit half | right count, both "
            "halves | found 0, 1, 2, 3+ | slope error, per second | width error | switch told |",
            "|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for shape in ("two", "one", "flat"):
        for r in rec["settings"]:
            s = r["setting"]
            if r["kind"] != "fly" or s["shape"] != shape:
                continue
            rows.append(
                f"| {shape} | {s['trials']} | {s['push']} | {r['failed']} | "
                f"{share(r['right_count_fit_half'])} | {share(r['right_count_both_halves'])} | "
                f"{found(r['counts_found'])} | {spread(r.get('slope_error'))} | "
                f"{spread(r.get('width_error'))} | {share(r['switch_found'])} |"
            )  # fmt: skip
    return [*rows, ""]


# --- item c ------------------------------------------------------------------------------------


def _count(c: dict[str, Any]) -> str:
    return "failed" if "failure" in c else str(min(len(c["stable"]), 3))


def mouse_fits(rec: dict[str, Any]) -> list[str]:
    rows = [
        "## Item c, the mouse fits on read data",
        "",
        f"Clock {rec['seconds']} s. A session is read when it has at least 20 undisturbed "
        "trials in the rows the earlier fits read. Counts are fit halves and test halves "
        "finding 0, 1, 2, and 3 or more stable points. Slopes are per second, at the stable "
        "points, averaged over a half's stable points, in the session's rescaled projection. "
        "Widths are over the gap, the gap being 2 where there is one stable point.",
        "",
    ]
    by: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in rec["sessions"]:
        by[s["dataset"]].append(s)
    for d, label in DATASETS.items():
        ss = by[d]
        ok = [s for s in ss if "failure" not in s]
        fails = Counter(s["failure"] for s in ss if "failure" in s)
        both = [s for s in ok if "failure" not in s["fit"] and "failure" not in s["test"]]
        agree = sum(_count(s["fit"]) == _count(s["test"]) for s in both)
        two: dict[str, list[float]] = defaultdict(list)
        one: dict[str, list[float]] = defaultdict(list)
        slope: dict[str, list[float]] = defaultdict(list)
        width: dict[str, list[float]] = defaultdict(list)
        for s in ok:
            c = s["fit"]
            if "failure" in c:
                continue
            two[s["subject"]].append(float(len(c["stable"]) == 2))
            one[s["subject"]].append(float(len(c["stable"]) == 1))
            if c["slope"]:
                slope[s["subject"]].append(float(np.mean(c["slope"])))
                width[s["subject"]].append(float(np.mean(c["width_over_gap"])))
        diffs = [float(np.mean(s["fit"]["slope"]) - np.mean(s["test"]["slope"])) for s in both
                 if s["fit"]["slope"] and s["test"]["slope"]]  # fmt: skip

        def med(key: str, xs: list[dict[str, Any]] = ok) -> str:
            v = [s[key] for s in xs]
            return f"{np.median(v):.0f} ({min(v)} to {max(v)})" if v else "none"

        fit_c = Counter(_count(s["fit"]) for s in ok)
        test_c = Counter(_count(s["test"]) for s in ok)

        def dist(c: Counter[str]) -> str:
            return ", ".join(str(c.get(k, 0)) for k in ("failed", "0", "1", "2", "3"))

        rows += [f"### {label}", "", "| reading | value |", "|---|---|",
                 f"| sessions, read | {len(ss)}, {len(ok)} |",
                 "| sessions not read | " + (", ".join(f"{n} {k}" for k, n in fails.items())
                                          or "none") + " |",
                 f"| animals read | {len({s['subject'] for s in ok})} |",
                 f"| units, median (range) | {med('units')} |",
                 f"| drift trials | {med('drift_trials')} |",
                 f"| recovery trials | {med('recovery_trials')} |",
                 f"| fit half, failed, 0, 1, 2, 3+ | {dist(fit_c)} |",
                 f"| test half, failed, 0, 1, 2, 3+ | {dist(test_c)} |",
                 f"| test half finds the fit half's count | {agree} of {len(both)} |",
                 f"| share of sessions with two stable points, fit half | {over_animals(two)} |",
                 f"| share with one | {over_animals(one)} |",
                 f"| slope, fit half, over animals | {over_animals(slope)} |",
                 "| slope, fit half, sessions, median (quartiles) | "
                 f"{quartiles([v for x in slope.values() for v in x])} |",
                 f"| slope, fit half less test half, median (quartiles) | {quartiles(diffs)} |",
                 f"| width over the gap, fit half, over animals | {over_animals(width)} |",
                 ""]  # fmt: skip
    return rows


def fly_fits(rec: dict[str, Any]) -> list[str]:
    rows = ["## Item c, the fly fits on read data", "",
            f"Clock {rec['seconds']} s. Every EPG and FC2 recording of the bar-jump set. Usable "
            "frames are readable, walking, inside one of the authors' goal-directed bouts and "
            "outside each jump's open loop and the 2 s after it. A recording with no bout has no "
            "behaviourally defined goal and no usable frame. Positions are the phase less the "
            "goal, in degrees. Slopes are per second.", "",
            "| state | recordings | with usable frames | flies | fit half, failed, 0, 1, 2, 3+ "
            "| test half, failed, 0, 1, 2, 3+ | test finds the fit half's count | stable point, "
            "fit half, degrees, median (range) | slope, fit half, over flies | slope, test half, "
            "over flies | width over the gap, fit half, over flies |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for state in ("EPG", "FC2"):
        rs = [r for r in rec["recordings"] if r["state"] == state]
        used = [r for r in rs if r["frames"] > 0]
        both = [r for r in rs if "failure" not in r["fit"] and "failure" not in r["test"]]
        agree = sum(_count(r["fit"]) == _count(r["test"]) for r in both)
        pos = [p for r in rs if "failure" not in r["fit"] for p in r["fit"]["stable"]]
        per: dict[str, dict[str, list[float]]] = {k: defaultdict(list)
                                                   for k in ("fit", "test", "width")}  # fmt: skip
        for r in rs:
            for h in ("fit", "test"):
                if "failure" not in r[h] and r[h]["slope"]:
                    per[h][str(r["fly"])].append(float(np.mean(r[h]["slope"])))
            if "failure" not in r["fit"] and r["fit"]["width_over_gap"]:
                per["width"][str(r["fly"])].append(float(np.mean(r["fit"]["width_over_gap"])))
        fit_c = Counter(_count(r["fit"]) for r in rs)
        test_c = Counter(_count(r["test"]) for r in rs)

        def dist(c: Counter[str]) -> str:
            return ", ".join(str(c.get(k, 0)) for k in ("failed", "0", "1", "2", "3"))

        p = f"{np.median(pos):.0f} ({min(pos):.0f} to {max(pos):.0f})" if pos else "none"
        rows.append(f"| {state} | {len(rs)} | {len(used)} | {len({r['fly'] for r in rs})} | "
                    f"{dist(fit_c)} | {dist(test_c)} | {agree} of {len(both)} | {p} | "
                    f"{over_animals(per['fit'])} | {over_animals(per['test'])} | "
                    f"{over_animals(per['width'])} |")  # fmt: skip
    rows += [
        "",
        "Each recording:",
        "",
        "| state | fly | recording | usable frames | runs | fit half: count, position, "
        "slope | test half: count, position, slope |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rec["recordings"]:

        def half(c: dict[str, Any]) -> str:
            if "failure" in c:
                return str(c["failure"])
            return (f"{len(c['stable'])}, " + (", ".join(f"{p:.0f}" for p in c["stable"]) or "none")
                    + ", " + (", ".join(f(s) for s in c["slope"]) or "none"))  # fmt: skip

        rows.append(f"| {r['state']} | {r['fly']} | {r['recording']} | {r['frames']} | "
                    f"{r['runs']} | {half(r['fit'])} | {half(r['test'])} |")  # fmt: skip
    return [*rows, ""]


def render() -> str:
    planted = json.loads((OUT / "planted.json").read_text(encoding="utf-8"))
    with gzip.open(OUT / "fit_mouse.json.gz", "rt", encoding="utf-8") as fh:
        mouse = json.load(fh)
    with gzip.open(OUT / "fit_fly.json.gz", "rt", encoding="utf-8") as fh:
        fly = json.load(fh)
    rows = [
        "# The wait-period dynamics, every number (D-399 items b and c)",
        "",
        "Written by `scripts/bio/dynamics_render.py` from `planted.json`, `fit_mouse.json.gz` "
        f"and `fit_fly.json.gz` beside it. Item b's clock {planted['seconds']} s.",
        "",
    ]
    rows += mouse_tables(planted) + cross_tables(planted) + fly_tables(planted)
    rows += mouse_fits(mouse) + fly_fits(fly)
    prose = [r if r.startswith(("|", "#")) else textwrap.fill(r, 100) for r in rows]
    return "\n".join(prose).rstrip() + "\n"


def main() -> int:
    (OUT / "numbers.md").write_text(render(), encoding="utf-8")
    print("wrote", OUT / "numbers.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
