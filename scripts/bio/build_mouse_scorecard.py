"""The mouse v1 engine's prediction scorecard, one landscape A4 page, a rendering of stored records.

Nothing is computed here. Every number on the page is typed from a record on main and tied to an
exact snippet of that record, and the build stops if a snippet is missing from its file at the
commit named, or if a number on the page is in none of its row's snippets.

    uv run python scripts/bio/build_mouse_scorecard.py OUT_DIR
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.text import Text

REPO = Path(__file__).resolve().parents[2]
COMMIT = "4bef077"  # main, where every record below is read
DATE = "7 December 2026"

PRED = "docs/bio/engine_predictions.md"
PARAM = "docs/bio/engine_parameters.md"
ROW1 = "reports/bio/engine/row1_reconcile.md"
D226 = "reports/bio/engine/depth_d226.md"
D247 = "reports/toy/toy_lifetime_curve_d247.md"
XLAB = "reports/bio/crosslab/exploratory_prediction_v2.md"
D253 = "reports/bio/engine/behavioural_sigma_d253.md"
UNDIST = "reports/bio/chen_fit/exploratory_undisturbed_error.md"
D259P = "reports/bio/d259/prediction.md"
D259S = "reports/bio/d259/score.md"

SAME_FIT_2 = "Chen 2021 store, push from Inagaki's fit half"
SAME_FIT_2B = "as above, sigma times 0.453, measured lapses"
TEST_2 = "Inagaki 2019, Supp. Table 2, 18 sessions"
TARGET_2 = (
    "Supplementary Table 2's wrong side share, 20.62% (16.38 to 24.66) at 0.3 mW and "
    "13.82% (10.12 to 17.53) unperturbed, over its 18 sessions with a value"
)
FIT_6 = "Chen's store, fit-half pull, sigma times 0.453"
TEST_6 = "000363 late light, locked score half, 46 sessions"
REG_6 = "Registered at 29d73cc, read at 98e1455."


def cell(site: str, side: str, pred: str, lo: str, hi: str, obs: str, verdict: str,  # noqa: PLR0917
         why: str) -> dict[str, Any]:  # fmt: skip
    """One of D-259's six read cells, from the score record's own line."""
    return {
        "prediction": f"Wrong lick, {site} ALM, {side}-instructed",
        "fitted": FIT_6, "tested": TEST_6,
        "predicted": f"{pred}% ({lo} to {hi})", "observed": f"{obs}%",
        "verdict": verdict, "registered": "Y", "note": f"{REG_6} {why}",
        "plot": {"scale": "pct", "lo": float(lo), "hi": float(hi), "point": float(pred),
                 "obs": float(obs)},
        "line": (D259S, f"| {site}, {side} |", f"| {obs}% | {pred}% | {lo}% to {hi}% |",
                 f"| {verdict.lower()} |"),
        "sources": [(D259S, f"| {obs}% | {pred}% | {lo}% to {hi}% |"),
                    (D259P, "## The prediction, at 29d73cc"),
                    (D259S, "on the score half of 46 sessions"),
                    (D253, "every session's read sigma times 0.453")],
    }  # fmt: skip


ROWS: list[dict[str, Any]] = [
    {
        "prediction": "Error rate's rise with delay",
        "fitted": "Chen 2021 store, each session's read sigma",
        "tested": "Inagaki 2019, 34 random-delay sessions, thirteen delays",
        "predicted": "5.46 points per s (4.56 to 6.30)",
        "observed": "1.83 (0.88 to 2.75)",
        "verdict": "Miss",
        "registered": "N",
        "note": "Exploratory, within session, relabelled by D-221. Chen's mean lifetime, 27.7 s, "
        "gives 2.38 (1.85 to 3.31), first recorded as a hit (D-198). A calibration since "
        "D-253.",
        "plot": {"scale": "pps", "lo": 4.56, "hi": 6.30, "point": 5.46, "obs": 1.83},
        "sources": [
            (
                ROW1,
                "| from the engine, the thirteen-delay preset's computation | 5.46 | "
                "4.56 to 6.30 | no |",
            ),
            (ROW1, "The observed within-session slope is 1.83 (0.88 to 2.75)"),
            (ROW1, "| from the mean lifetime, 27.7 s | 2.38 | 1.85 to 3.31 | yes |"),
            (ROW1, "Inagaki 2019's 34 random-delay sessions, thirteen delays"),
            (PRED, "a miss, the prediction above"),
            (PRED, "By D-253 the delay curve is a calibration and not a prediction"),
        ],
    },
    {
        "prediction": "Store's lifetime against behaviour's",
        "fitted": "Chen 2021 store at the pooled read sigma, 1.513",
        "tested": "Inagaki 2019's error curve, thirteen delays",
        "predicted": "5.8 s (4.6 to 7.8)",
        "observed": "36.1 s (18.9 to 95.5)",
        "verdict": "Flagged",
        "registered": "N",
        "note": "The open problem of D-228, not a scored prediction. The engine now runs at sigma "
        "times 0.453, its lifetime 36.1 s, grade C.",
        "plot": {"scale": "s", "lo": 4.6, "hi": 7.8, "point": 5.8, "obs": 36.1},
        "sources": [
            (D226, "Its median escape time between the plan wells is 5.8 s (4.6 to 7.8)"),
            (D226, "Chen's shared store at one pooled sigma, 1.513"),
            (D247, "The store's first-passage lifetime there is 36.1 s (18.9 to 95.5)"),
            (D247, "thirteen delays"),
            (D247, "is 0.453 (0.341 to 0.614)"),
            (
                PARAM,
                "The lifetime misfit is the open problem the next instrument must resolve (D-228)",
            ),
            (
                PARAM,
                "| Inagaki 2019 behaviour on Chen 2021's store | "
                "`reports/toy/toy_lifetime_curve_d247.md` (D-247) | C |",
            ),
        ],
    },
    {
        "prediction": "Wrong side, both ALM at 0.3 mW",
        "fitted": SAME_FIT_2,
        "tested": TEST_2,
        "predicted": "34.46% (28.44 to 40.60)",
        "observed": "20.62% (16.38 to 24.66)",
        "verdict": "Miss",
        "registered": "N",
        "note": "Exploratory, stable point starts. The gate held, 16.25% light off against "
        "13.82%. The target lies below.",
        "plot": {"scale": "pct", "lo": 28.44, "hi": 40.60, "point": 34.46, "obs": 20.62},
        "sources": [
            (
                XLAB,
                "| stable points | store | 16.25% (12.23 to 19.88) | yes | 34.46% "
                "(28.44 to 40.60) |",
            ),
            (XLAB, TARGET_2),
            (XLAB, "prediction, a miss, target below"),
        ],
    },
    {
        "prediction": "As above, behavioural sigma",
        "fitted": SAME_FIT_2B,
        "tested": TEST_2,
        "predicted": "28.61% (22.25 to 37.04)",
        "observed": "20.62%",
        "verdict": "Miss",
        "registered": "N",
        "note": "D-253's rerun. Not independent of the sigma's calibration on Inagaki.",
        "plot": {"scale": "pct", "lo": 22.25, "hi": 37.04, "point": 28.61, "obs": 20.62},
        "sources": [
            (
                D253,
                "| stable points | after | 14.87% (13.46% to 16.30%) | 28.61% "
                "(22.25% to 37.04%) | 13.74% (7.79% to 21.88%) | holds | miss | miss |",
            ),
            (D253, "Targets: 13.82% unperturbed, 20.62% at 0.3 mW"),
            (XLAB, TARGET_2),
            (D253, "every session's read sigma times 0.453"),
        ],
    },
    {
        "prediction": "The light's change, in points",
        "fitted": SAME_FIT_2,
        "tested": TEST_2,
        "predicted": "18.21 (12.68 to 24.10)",
        "observed": "6.80 (4.27 to 9.37)",
        "verdict": "Miss",
        "registered": "N",
        "note": "Read in D-253's record. The mice's change lies below.",
        "plot": {"scale": "pct", "lo": 12.68, "hi": 24.10, "point": 18.21, "obs": 6.80},
        "sources": [
            (
                D253,
                "| stable points | before | 16.25% (12.23% to 19.88%) | 34.46% "
                "(28.44% to 40.60%) | 18.21% (12.68% to 24.10%) | holds | miss | "
                "miss |",
            ),
            (D253, "a change of 6.80% (4.27% to 9.37%)"),
            (XLAB, TARGET_2),
        ],
    },
    {
        "prediction": "As above, behavioural sigma",
        "fitted": SAME_FIT_2B,
        "tested": TEST_2,
        "predicted": "13.74 (7.79 to 21.88)",
        "observed": "6.80",
        "verdict": "Miss",
        "registered": "N",
        "note": "D-253's rerun. Nearer the mice's, not reaching it.",
        "plot": {"scale": "pct", "lo": 7.79, "hi": 21.88, "point": 13.74, "obs": 6.80},
        "sources": [
            (
                D253,
                "| stable points | after | 14.87% (13.46% to 16.30%) | 28.61% "
                "(22.25% to 37.04%) | 13.74% (7.79% to 21.88%) | holds | miss | miss |",
            ),
            (D253, "a change of 6.80% (4.27% to 9.37%)"),
            (XLAB, TARGET_2),
            (D253, "every session's read sigma times 0.453"),
        ],
    },
    {
        "prediction": "Undisturbed error rate, pooled",
        "fitted": "Chen 2021 positions only, store and sigma",
        "tested": "Chen 2021 outcomes, 13,846 undisturbed trials, 58 sessions",
        "predicted": "14.82% (10.95 to 19.41)",
        "observed": "17.79% (15.97 to 19.73)",
        "verdict": "Hit",
        "registered": "N",
        "note": "Exploratory, outcomes not used in the fit. From sigma 14.80% (11.20 to "
        "18.56). Pooled, not per session.",
        "plot": {"scale": "pct", "lo": 10.95, "hi": 19.41, "point": 14.82, "obs": 17.79},
        "sources": [
            (UNDIST, "| from sigma | 14.80% (11.20 to 18.56) |"),
            (UNDIST, "| observed | 17.79% (15.97 to 19.73) | |"),
            (UNDIST, "| from the lifetime | 14.82% (10.95 to 19.41) |"),
            (PRED, "Chen 2021's 13,846 undisturbed trials in 58 sessions"),
            (PRED, "hit pooled: the observed share inside the predicted interval"),
        ],
    },
    {
        "prediction": "As above, behavioural sigma",
        "fitted": "as above, sigma times 0.453, measured lapses",
        "tested": "Chen 2021 outcomes, as above",
        "predicted": "15.20% (14.04 to 16.60)",
        "observed": "17.79%",
        "verdict": "Miss",
        "registered": "N",
        "note": "D-253's rerun. The hit is lost, the interval below the mice's 17.79%.",
        "plot": {"scale": "pct", "lo": 14.04, "hi": 16.60, "point": 15.20, "obs": 17.79},
        "sources": [
            (D253, "After, 15.20% (14.04% to 16.60%), miss."),
            (D253, "Observed 17.79%"),
            (D253, "every session's read sigma times 0.453"),
        ],
    },
    cell(
        "both",
        "right",
        "16.5",
        "14.9",
        "18.4",
        "29.6",
        "Miss",
        "Above, and too wide to count by D-259's rule.",
    ),
    cell("both", "left", "20.0", "17.3", "23.2", "25.7", "Miss", "Above the interval."),
    cell(
        "left",
        "right",
        "16.5",
        "14.9",
        "18.5",
        "26.5",
        "Miss",
        "Above, and too wide to count by D-259's rule.",
    ),
    cell("left", "left", "19.4", "17.0", "22.7", "22.3", "Hit", "The one hit, at its upper edge."),
    cell(
        "right",
        "right",
        "16.5",
        "15.0",
        "18.5",
        "21.2",
        "Miss",
        "Above, and too wide to count by D-259's rule.",
    ),
    cell(
        "right",
        "left",
        "19.8",
        "17.2",
        "23.6",
        "23.8",
        "Miss",
        "Above, and too wide to count by D-259's rule.",
    ),
]

GRADES = [("A", "measured on held-out trials under a registered rule"),
          ("B", "measured, exploratory, on unlocked data"),
          ("C", "set from published behaviour, quoted"),
          ("D", "located on the toy, not measured on real data"),
          ("E", "literature only")]  # fmt: skip

NOT_SHOWN = (
    "Not shown, because not scored: row 2 under posterior starts and row 5, whose gates "
    "failed, row 3, a reproduction on the toy, and D-259's site pools, reported beside "
    "and not read. The fly rows belong to the fly engine."
)

HEADER = [
    "The engine holds a mouse's planned lick as a ball in one of two wells of a landscape fitted "
    "on ALM recordings, and predicts how often the plan ends on the wrong side.",
    "Fitted on names the data the engine's parts were measured on. Tested on names the data each "
    "prediction was scored against.",
    "Registered rows (Y) had their predictions written and committed before any outcome they were "
    "scored on was read. Exploratory rows (N) were not locked.",
]

COLUMNS = [("Prediction", 1.46), ("Fitted on", 0.98), ("Tested on", 0.98),
           ("Predicted (value, interval)", 0.82), ("Observed", 0.64), ("Hit / Miss", 0.56),
           ("Registered before scoring (Y/N)", 0.5), ("Note", 1.35)]  # fmt: skip

INK, MUTED, RULE, GRID = "#1b1f24", "#5b636e", "#c9ced6", "#e6e9ee"
COLOUR = {"Hit": "#1f6fb2", "Miss": "#d4572a", "Flagged": "#7d8590"}
MARKER = {"Hit": "o", "Miss": "D", "Flagged": "s"}
LABEL = {"Hit": "hit", "Miss": "miss", "Flagged": "flagged discrepancy"}


def git_show(path: str) -> str:
    return subprocess.run(["git", "show", f"{COMMIT}:{path}"], capture_output=True, text=True,
                          check=True, cwd=REPO).stdout  # fmt: skip


NUM = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def check_sources() -> list[dict[str, Any]]:
    """Every snippet is in its file at COMMIT, and every number a row prints is in its snippets."""
    out = []
    for i, r in enumerate(ROWS, 1):
        snippets = []
        for path, snip in r["sources"]:
            if snip not in git_show(path):
                raise SystemExit(f"row {i}: snippet not in {path} at {COMMIT}: {snip!r}")
            snippets.append(snip)
        if "line" in r:  # the score record's own line for this cell, with its read
            path, start, vals, read = r["line"]
            hit = [x for x in git_show(path).splitlines() if x.startswith(start)]
            if len(hit) != 1 or vals not in hit[0] or read not in hit[0]:
                raise SystemExit(f"row {i}: {path} has no line {start} with {vals} and {read}")
        text = " ".join(snippets)
        nums = set(NUM.findall(text)) | {w for w in ("thirteen",) if w in text}
        printed = " ".join(
            r[k] for k in ("prediction", "fitted", "tested", "predicted", "observed", "note")
        )
        printed = re.sub(r"D-\d+|000363|29d73cc|98e1455|20(19|21)", " ", printed)
        missing = sorted(set(NUM.findall(printed)) - nums)
        if missing:
            raise SystemExit(f"row {i}: printed numbers not in its snippets: {missing}")
        out.append({"row": i, "prediction": r["prediction"], "sources": r["sources"]})
    pt = git_show(PARAM)
    for g, meaning in GRADES:
        if f"| {g} | {meaning} |" not in pt:
            raise SystemExit(f"grade {g} not in {PARAM}")
    return out


W_IN, H_IN = 11.69, 8.27
LEFT, RIGHT = 0.38, 11.69 - 0.38
TOP = 1.28  # the table's header row
NOT_SHOWN_Y, RULE_Y, GRADES_Y, COMMIT_Y = 7.14, 7.50, 7.58, 7.76
SIZES = (6.0, 5.8, 5.6, 5.4, 5.2)
FONT = "Helvetica"


class Page:
    """The figure in inches from the page's top left, and every text drawn, for the checks."""

    def __init__(self) -> None:
        mpl.rcParams.update({"font.family": FONT, "pdf.fonttype": 42})
        # at 300 dpi, since Helvetica's apostrophe fails to load at the few pixels 100 dpi gives
        self.fig = plt.figure(figsize=(W_IN, H_IN), dpi=300)
        canvas = self.fig.canvas
        assert isinstance(canvas, FigureCanvasAgg)
        self.renderer = canvas.get_renderer()  # type: ignore[no-untyped-call]
        self.texts: list[tuple[Text, float]] = []  # each text and the right edge it must keep

    def width(self, s: str, size: float) -> float:
        w, _, _ = self.renderer.get_text_width_height_descent(
            s, FontProperties(family=FONT, size=size), ismath=False
        )
        return float(w / self.fig.dpi)

    def wrap(self, s: str, width_in: float, size: float) -> list[str]:
        lines: list[str] = []
        for word in s.split():
            if lines and self.width(f"{lines[-1]} {word}", size) <= width_in:
                lines[-1] = f"{lines[-1]} {word}"
            else:
                lines.append(word)
        return lines or [""]

    def text(self, x: float, y: float, s: str, *, limit: float = RIGHT, **kw: Any) -> None:
        t = self.fig.text(x / W_IN, 1 - y / H_IN, s, va="top", color=kw.pop("color", INK), **kw)
        self.texts.append((t, limit))

    def line(self, x0: float, x1: float, y0: float, y1: float, **kw: Any) -> None:
        self.fig.add_artist(Line2D([x0 / W_IN, x1 / W_IN], [1 - y0 / H_IN, 1 - y1 / H_IN], **kw))

    def mark(self, x: float, y: float, marker: str, **kw: Any) -> None:
        self.fig.add_artist(Line2D([x / W_IN], [1 - y / H_IN], marker=marker, lw=0, **kw))

    def check(self) -> None:
        """No text crosses its column's right edge or the page's."""
        for t, limit in self.texts:
            box = t.get_window_extent(self.renderer)
            if box.x1 / self.fig.dpi > limit + 0.005 or box.x0 < 0:
                raise SystemExit(f"text crosses its edge: {t.get_text()!r}")


def layout(page: Page, xs: list[float]) -> tuple[float, list[list[list[str]]], float, float]:
    """The largest size at which the table and the forest's axis fit above the footer."""
    for size in SIZES:
        lh = size * 1.22 / 72
        head = [page.wrap(name, wd - 0.06, size + 0.3) for name, wd in COLUMNS]
        head_h = max(len(h) for h in head) * (size + 0.3) * 1.22 / 72 + 0.09
        cells = []
        for r in ROWS:
            vals = [r["prediction"], r["fitted"], r["tested"], r["predicted"], r["observed"],
                    r["verdict"], r["registered"], r["note"]]  # fmt: skip
            pad = [0.08, 0.08, 0.08, 0.08, 0.08, 0.2, 0.08, 0.08]
            cells.append([page.wrap(v, wd - p, size)
                          for v, (_, wd), p in zip(vals, COLUMNS, pad, strict=True)])  # fmt: skip
        heights = [max(len(c) for c in row) * lh + 0.075 for row in cells]
        own = [k for k, r in enumerate(ROWS) if r["plot"]["scale"] != "pct"]
        heights = [max(h, 0.40) if k in own else h for k, h in enumerate(heights)]
        if TOP + head_h + sum(heights) + 0.32 <= NOT_SHOWN_Y:
            return size, cells, head_h, sum(heights)
    raise SystemExit("the table does not fit above the footer at any size")


def build(out_dir: Path) -> float:  # noqa: PLR0912, PLR0915
    page = Page()
    tx, ln = page.text, page.line
    tx(LEFT, 0.30, "Prediction scorecard, intention.bio.engine, mouse v1", size=13)
    for k, s in enumerate(HEADER):
        tx(LEFT, 0.66 + 0.17 * k, s, size=7.6, color=MUTED if k else INK)

    xs = [LEFT]
    for _, wd in COLUMNS:
        xs.append(xs[-1] + wd)
    f0, f1 = xs[-1] + 0.2, RIGHT
    size, cells, head_h, _ = layout(page, xs)
    lh = size * 1.22 / 72
    for (name, wd), x in zip(COLUMNS, xs, strict=False):
        for j, line in enumerate(page.wrap(name, wd - 0.06, size + 0.3)):
            tx(x + 0.03, TOP + 0.04 + j * (size + 0.3) * 1.22 / 72, line, size=size + 0.3,
               color=MUTED, limit=x + wd)  # fmt: skip
    tx(f0, TOP + 0.04, "Predicted interval as a bar, the observed value as a dot",
       size=size + 0.3, color=MUTED)  # fmt: skip
    ln(LEFT, RIGHT, TOP + head_h, TOP + head_h, color=INK, lw=0.6)

    own = {"pps": (0.0, 7.0, [0, 2, 4, 6], "this row's own scale, points per second"),
           "s": (0.0, 100.0, [0, 25, 50, 75, 100], "this row's own scale, seconds"),
           "pct": (0.0, 45.0, [0, 10, 20, 30, 40], "")}  # fmt: skip
    pad = 0.12

    def fx(v: float, sc: str) -> float:
        lo, hi = own[sc][0], own[sc][1]
        return f0 + pad + (v - lo) / (hi - lo) * (f1 - f0 - 2 * pad)

    y = TOP + head_h
    spans = []
    for r, row in zip(ROWS, cells, strict=True):
        h = max(len(c) for c in row) * lh + 0.075
        if r["plot"]["scale"] != "pct":
            h = max(h, 0.40)
        spans.append((y, h))
        for k, (lines, x) in enumerate(zip(row, xs, strict=False)):
            dx = 0.03
            if k == 5:  # the verdict's marker beside it, the word in ink
                page.mark(x + 0.075, y + 0.035 + lh / 2, MARKER[r["verdict"]], ms=3.2,
                          color=COLOUR[r["verdict"]])  # fmt: skip
                dx = 0.15
            for j, line in enumerate(lines):
                tx(x + dx, y + 0.035 + j * lh, line, size=size, limit=xs[k + 1])
        y += h
        ln(LEFT, RIGHT, y, y, color=RULE, lw=0.4)
    bottom = y

    # the forest, rows 1 and 2 each on its own scale, the shares below on one
    first_pct = next(k for k, r in enumerate(ROWS) if r["plot"]["scale"] == "pct")
    for t in own["pct"][2]:
        ln(fx(t, "pct"), fx(t, "pct"), spans[first_pct][0], bottom, color=GRID, lw=0.5, zorder=0)
        tx(fx(t, "pct"), bottom + 0.04, f"{t}", size=5.6, color=MUTED, ha="center")
    tx((f0 + f1) / 2, bottom + 0.15, "share of trials, %, the light's change in points", size=5.6,
       color=MUTED, ha="center")  # fmt: skip
    for r, (y0, h) in zip(ROWS, spans, strict=True):
        p = r["plot"]
        sc = p["scale"]
        c = COLOUR[r["verdict"]]
        mid = y0 + h / 2 - (0.06 if sc != "pct" else 0)
        if sc != "pct":
            lo, hi, ticks, unit = own[sc]
            ln(fx(lo, sc), fx(hi, sc), mid + 0.08, mid + 0.08, color=RULE, lw=0.5)
            for t in ticks:
                ln(fx(t, sc), fx(t, sc), mid + 0.08, mid + 0.105, color=RULE, lw=0.5)
                tx(fx(t, sc), mid + 0.115, f"{t}", size=4.9, color=MUTED, ha="center")
            tx((fx(lo, sc) + fx(hi, sc)) / 2, mid + 0.185, unit, size=4.9, color=MUTED,
               ha="center")  # fmt: skip
        ln(fx(p["lo"], sc), fx(p["hi"], sc), mid, mid, color=c, lw=4.2, solid_capstyle="round")
        ln(fx(p["point"], sc), fx(p["point"], sc), mid - 0.03, mid + 0.03, color="white", lw=0.9)
        page.mark(fx(p["obs"], sc), mid, MARKER[r["verdict"]], ms=4.4, markerfacecolor=c,
                  markeredgecolor="white", mew=0.6)  # fmt: skip

    lx = f0
    for v in ("Hit", "Miss", "Flagged"):
        ly = TOP + 0.25
        ln(lx, lx + 0.2, ly, ly, color=COLOUR[v], lw=3.4, solid_capstyle="round")
        page.mark(lx + 0.1, ly, MARKER[v], ms=3.6, markerfacecolor=COLOUR[v],
                  markeredgecolor="white", mew=0.5)  # fmt: skip
        tx(lx + 0.26, ly - 0.035, LABEL[v], size=size + 0.2)
        lx += 0.32 + page.width(LABEL[v], size + 0.2) + 0.08

    for j, line in enumerate(page.wrap(NOT_SHOWN, RIGHT - LEFT, 6.0)):
        tx(LEFT, NOT_SHOWN_Y + j * 6.0 * 1.25 / 72, line, size=6.0, color=MUTED)
    ln(LEFT, RIGHT, RULE_Y, RULE_Y, color=RULE, lw=0.5)
    grades = "Grades in the parameter table: " + ". ".join(f"{g}, {m}" for g, m in GRADES) + "."
    tx(LEFT, GRADES_Y, grades, size=6.0)
    tx(LEFT, COMMIT_Y, f"Every number is from records on main at commit {COMMIT}. Built {DATE}.",
       size=6.0, color=MUTED)  # fmt: skip

    page.check()
    out_dir.mkdir(parents=True, exist_ok=True)
    page.fig.savefig(out_dir / "mouse_v1_scorecard.pdf")
    page.fig.savefig(out_dir / "mouse_v1_scorecard.png", dpi=200)
    return size


def main(argv: list[str]) -> int:
    out = Path(argv[1])
    prov = check_sources()
    size = build(out)
    print("built at", size, "pt")
    (out / "provenance.json").write_text(
        json.dumps({"commit": COMMIT, "rows": prov, "grades": PARAM}, indent=1) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
