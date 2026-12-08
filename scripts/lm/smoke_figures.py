"""The smoke test's figures, one a reading, drawn from the committed records only.

Each figure reads its reading's record under `reports/lm/smoke/` and draws what the record holds,
with no new analysis. A median over layers, where a panel shows one, is a summary drawn here and
says so on its axis. The figures wait for Aarushi's look before they are committed (D-37).

    uv run python scripts/lm/smoke_figures.py [OUT_DIR] [READING ...]

Writes `sN.png` and `sN.pdf` for each reading named, by default all whose records exist, to
OUT_DIR, by default `reports/lm/smoke/figures/`.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
SMOKE = REPO / "reports" / "lm" / "smoke"
MM = 1 / 25.4
WIDTH = 180 * MM

#: Okabe and Ito's colour-blind-safe set, the paper's palette. Line styles and markers carry the
#: same roles for greyscale.
BLUE, ORANGE, GREEN, PINK, SKY, VERMILION = (
    "#0072B2",
    "#E69F00",
    "#009E73",
    "#CC79A7",
    "#56B4E9",
    "#D55E00",
)
GREY = "#6E6E6E"
LIGHT = "#D8D5CD"
INK = "#222222"

MODELS = (("qwen2.5-3b", "Qwen2.5-3B-Instruct"), ("gemma-2-2b", "gemma-2-2b-it"))

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 6, "axes.linewidth": 0.5, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2,
    "ytick.major.size": 2, "lines.linewidth": 0.9, "lines.markersize": 3,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "legend.fontsize": 5.5, "axes.titlesize": 6.5, "axes.titleweight": "bold",
})  # fmt: skip


def load(name: str) -> Any:
    path = SMOKE / name
    if name.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(path.read_text(encoding="utf-8"))


def letter(ax: Any, text: str) -> None:
    ax.text(-0.14, 1.06, text, transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")


def errbar(ax: Any, x: Any, y: Any, lo: Any, hi: Any, **kw: Any) -> None:
    y, lo, hi = np.asarray(y, float), np.asarray(lo, float), np.asarray(hi, float)
    ax.errorbar(x, y, yerr=[y - lo, hi - y], capsize=1.2, elinewidth=0.5, capthick=0.5, **kw)


def save(fig: Any, out: Path, stem: str) -> None:
    fig.savefig(out / f"{stem}.pdf", metadata={"CreationDate": None})
    fig.savefig(out / f"{stem}.png", dpi=200)
    plt.close(fig)


# S1 ------------------------------------------------------------------------------------------


def s1(out: Path) -> None:
    rec = load("s1_d295.json")
    gaps = (16, 64, 256, 1024)
    kinds = (
        ("neutral", BLUE, "o", "-"),
        ("transcript", VERMILION, "s", "-"),
        ("lure low", GREEN, "^", "--"),
        ("lure high", PINK, "v", "--"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 62 * MM), sharey=True)
    for i, (ax, (key, label)) in enumerate(zip(axes, MODELS, strict=True)):
        cells = rec["models"][key]["cells"]
        for j, (kind, colour, marker, ls) in enumerate(kinds):
            xs, ys, los, his = [], [], [], []
            for g_i, g in enumerate(gaps):
                c = cells.get(f"{g} {kind}")
                if c is None:
                    continue
                n = c["new"]
                xs.append(g_i + (j - 1.5) * 0.07)
                ys.append(100 * n["drop_from_gap_0"])
                los.append(100 * n["drop_over_families_paired"][0])
                his.append(100 * n["drop_over_families_paired"][1])
            errbar(ax, xs, ys, los, his, color=colour, marker=marker, ls=ls, label=kind, ms=3)
        ax.axhline(0, color=GREY, lw=0.5, ls=":")
        ax.axvspan(1.75, 2.25, color=LIGHT, lw=0, zorder=0)
        ax.text(2, -9.3, "shared gap", ha="center", fontsize=5.5, color=GREY)
        g0 = cells["0 neutral"]["new"]["accuracy"]
        ax.text(0.02, 0.97, f"gap 0 accuracy {g0:.3f}, neutral filler", transform=ax.transAxes,
                fontsize=5.5, color=GREY, va="top")  # fmt: skip
        ax.set_xticks(range(len(gaps)), [f"{g:,}" for g in gaps])
        ax.set_xlabel("gap between cue and go line, tokens")
        ax.set_title(label, loc="left")
        ax.set_ylim(-10, 30)
        letter(ax, "ab"[i])
    axes[0].set_ylabel("drop in accuracy from gap 0, points")
    axes[1].legend(title="filler", loc="upper right", title_fontsize=5.5)
    fig.tight_layout(w_pad=2)
    save(fig, out, "s1")


# S2 ------------------------------------------------------------------------------------------


def _bands(cells: list[dict[str, Any]]) -> list[str]:
    seen: list[str] = []
    for c in cells:
        if c["band"] not in seen:
            seen.append(c["band"])
    return seen


def _grid(cells: list[dict[str, Any]], value: str, p: str) -> tuple[Any, list[str]]:
    bands = _bands(cells)
    layers = max(c["layer"] for c in cells) + 1
    g = np.full((layers, len(bands)), np.nan)
    for c in cells:
        v = c[value]["ratio"] if isinstance(c[value], dict) else c[value]
        if c[p] < 0.05:
            g[c["layer"], bands.index(c["band"])] = v
    return g, bands


def _short(band: str) -> str:
    return band.replace("cue end, ", "+").replace(", last token", "").replace(" to ", "-")


def s2(out: Path) -> None:
    r256, r1024 = load("s2r_256.json"), load("s2r_1024.json")
    fig = plt.figure(figsize=(WIDTH, 112 * MM))
    gs = fig.add_gridspec(2, 5, width_ratios=(1, 1, 0.06, 0.32, 1.25), wspace=0.3, hspace=0.6)
    rows = (
        ("ratio_to_control", "mean_difference_p_family",
         "word trace, share of a template change", 0.5),
        ("dprime", "dprime_p_family", "decoder d\u2032, held-out templates", 3.0),
    )  # fmt: skip

    def cells_of(rec: Any, key: str, r: int) -> list[dict[str, Any]]:
        m = rec["models"][key]
        free = m["cells"] if "cells" in m else m["decoder_free"]["cells"]
        out: list[dict[str, Any]] = free if r == 0 else m["decoder"]["cells"]
        return out

    def val(c: dict[str, Any], value: str) -> float:
        return float(c[value]["ratio"] if isinstance(c[value], dict) else c[value])

    for r, (value, p, label, vmax) in enumerate(rows):
        im = None
        for i, (key, name) in enumerate(MODELS):
            g, bands = _grid(cells_of(r256, key, r), value, p)
            ax = fig.add_subplot(gs[r, i])
            ax.set_facecolor(LIGHT)
            im = ax.imshow(g, aspect="auto", origin="lower", cmap="Blues", vmin=0, vmax=vmax,
                           interpolation="nearest")  # fmt: skip
            ax.set_xticks(range(len(bands)), [_short(b) for b in bands], rotation=45, ha="right")
            ax.set_ylabel("layer")
            ax.set_title(f"{name}, gap 256", loc="left")
            letter(ax, "abcdef"[r * 3 + i])
        cax = fig.add_subplot(gs[r, 2])
        assert im is not None
        cb = fig.colorbar(im, cax=cax)
        cb.set_label(label, fontsize=5.5)
        cb.outline.set_linewidth(0.4)
        ax = fig.add_subplot(gs[r, 4])
        order = _bands(cells_of(r1024, "qwen2.5-3b", r))
        for (key, name), colour in zip(MODELS, (BLUE, ORANGE), strict=True):
            for rec, ls, gap in ((r256, "-", 256), (r1024, "--", 1024)):
                cells = cells_of(rec, key, r)
                bands = _bands(cells)
                x = [order.index(b) for b in bands]
                med = [float(np.median([val(c, value) for c in cells if c["band"] == b]))
                       for b in bands]  # fmt: skip
                ax.plot(x, med, color=colour, ls=ls, marker="o", ms=2,
                        label=f"{name.split('-')[0]}, gap {gap:,}")  # fmt: skip
                if r == 1:
                    plac = [
                        float(np.median([c["placebo_dprime"] for c in cells if c["band"] == b]))
                        for b in bands
                    ]
                    ax.plot(x, plac, color=colour, ls=ls, lw=0.5, alpha=0.5)
        ax.set_xticks(range(len(order)), [_short(b) for b in order], rotation=45, ha="right")
        ax.set_ylabel("median over layers")
        ax.set_ylim(bottom=0)
        ax.set_title(label, loc="left", fontsize=6)
        if r == 0:
            ax.set_ylim(0, 0.6)
            ax.legend(loc="upper left", ncol=2, fontsize=5)
        else:
            ax.text(0.98, 0.2, "faint lines: placebo labels", transform=ax.transAxes,
                    fontsize=5.5, color=GREY, ha="right")  # fmt: skip
        letter(ax, "abcdef"[r * 3 + 2])
    fig.text(0.01, 0.005, "Grey cells in the maps did not pass the family-wise test at 5%. At "
             "gap 1,024 the gap has one more band, from 256 after the cue to the filler's end.",
             fontsize=5.5, color=GREY)  # fmt: skip
    fig.subplots_adjust(left=0.06, right=0.99, top=0.93, bottom=0.14)
    save(fig, out, "s2")


# S3 ------------------------------------------------------------------------------------------


def s3(out: Path) -> None:  # noqa: PLR0915
    r3, r3b = load("s3_256.json.gz"), load("s3b_256.json")
    ks = r3["ks"]
    fig = plt.figure(figsize=(WIDTH, 100 * MM))
    gs = fig.add_gridspec(2, 3, width_ratios=(1.25, 1.25, 1.0), wspace=0.55, hspace=0.6)
    for i, (key, name) in enumerate(MODELS):
        m, mb = r3["models"][key], r3b["models"][key]
        ax = fig.add_subplot(gs[0, i])
        for kind, colour, marker, lab in (
            ("cue", VERMILION, "o", "cue masked after k"),
            ("filler", BLUE, "s", "filler span masked instead"),
        ):
            b = [m["conditions"][f"{kind}_{k}"]["behaviour"] for k in ks]
            errbar(ax, range(len(ks)), [x["accuracy"] for x in b],
                   [x["accuracy_interval"][0] for x in b], [x["accuracy_interval"][1] for x in b],
                   color=colour, marker=marker, label=lab)  # fmt: skip
        ax.axhline(m["unmasked_accuracy"], color=INK, lw=0.5, ls="--")
        ax.text(0, 0.96, "dashed: unmasked", fontsize=5.5, color=GREY)
        ax.axhline(0.5, color=GREY, lw=0.5, ls=":")
        ax.set_xticks(range(len(ks)), [str(k) for k in ks])
        ax.set_xlabel("k, gap positions that may still attend to the cue")
        ax.set_ylim(0.4, 1.0)
        ax.set_title(f"{name}, behaviour", loc="left")
        if i == 0:
            ax.set_ylabel("accuracy")
            ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.42))
        letter(ax, "ab"[i])
        ax = fig.add_subplot(gs[1, i])
        for kind, colour, marker in (("cue", VERMILION, "o"), ("filler", BLUE, "s")):
            med = []
            for k in ks:
                c = m["conditions"][f"{kind}_{k}"]
                if not c["free_calibration"]["passes"] or "cells" not in c:
                    med.append(np.nan)
                    ax.text(ks.index(k), 0.01, "not read,\nnull failed", ha="center",
                            fontsize=5, color=colour)  # fmt: skip
                    continue
                go = [x["share_of_s2_mean_difference"] for x in c["cells"]
                      if x["band"] == "go, last token"]  # fmt: skip
                med.append(float(np.median(go)) if go else np.nan)
            ax.plot(range(len(ks)), med, color=colour, marker=marker)
        ax.axhline(1.0, color=INK, lw=0.5, ls="--")
        ax.text(len(ks) - 1, 1.03, "S2, unmasked", ha="right", fontsize=5.5)
        ax.set_xticks(range(len(ks)), [str(k) for k in ks])
        ax.set_xlabel("k")
        ax.set_ylim(0, 1.15)
        ax.set_title(f"{name}, word trace at the go line", loc="left")
        if i == 0:
            ax.set_ylabel("median over layers,\nshare of S2's word trace")
        letter(ax, "de"[i])
        if i == 0:
            axb = fig.add_subplot(gs[:, 2])
            letter(axb, "c")
        conds = (
            ("cue_goans", "cue, from go\nline and answer"),
            ("cue_ans", "cue, from the\nanswer only"),
            ("filler_goans", "filler, from go\nline and answer"),
            ("filler_ans", "filler, from the\nanswer only"),
        )
        colour = (BLUE, ORANGE)[i]
        ys = np.arange(len(conds)) + (0.15 if i == 0 else -0.15)
        b = [mb["conditions"][c]["behaviour"] for c, _ in conds]
        acc = np.array([x["accuracy"] for x in b])
        lo = np.array([x["accuracy_interval"][0] for x in b])
        hi = np.array([x["accuracy_interval"][1] for x in b])
        axb.errorbar(acc, ys, xerr=[acc - lo, hi - acc], fmt="o", color=colour, capsize=1.2,
                     elinewidth=0.5, label=name)  # fmt: skip
        axb.set_yticks(range(len(conds)), [c[1] for c in conds])
    axb.axvline(0.5, color=GREY, lw=0.5, ls=":")
    axb.invert_yaxis()
    axb.set_xlim(0.4, 1.0)
    axb.set_xlabel("accuracy")
    axb.set_title("S3b, blocked from the readout", loc="left")
    axb.legend(loc="center left", bbox_to_anchor=(0.0, 0.4))
    fig.subplots_adjust(left=0.07, right=0.99, top=0.92, bottom=0.1)
    save(fig, out, "s3")


# S4 ------------------------------------------------------------------------------------------


def s4(out: Path) -> None:
    rec = load("s4_256.json")
    inview = [p for p in rec["patches"] if "blocked" not in p]
    blocked = [p for p in rec["patches"] if "blocked" in p]
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 66 * MM),
                             gridspec_kw={"width_ratios": (2.6, 1), "wspace": 0.3})  # fmt: skip
    ax, axb = axes
    for i, (key, name) in enumerate(MODELS):
        m = rec["models"][key]
        colour = (BLUE, ORANGE)[i]
        off = (i - 0.5) * 0.22
        ps = [m["patches"][p] for p in inview]
        errbar(ax, np.arange(len(inview)) + off, [p["share_following_carried_copy"] for p in ps],
               [p["interval"][0] for p in ps], [p["interval"][1] for p in ps], color=colour,
               marker="o", ls="none", label=f"{name}, patched from the twin")  # fmt: skip
        ax.plot(np.arange(len(inview)) + off,
                [p["control_disruption"]["share_changed"] for p in ps], ls="none", marker="x",
                color=colour, ms=3,
                label=f"{name}, control swap, share changed")  # fmt: skip
        ax.axhline(m["unpatched_share_twins_word"], color=colour, lw=0.6, ls="--")
        pb = [m["patches"][p] for p in blocked]
        errbar(axb, np.arange(len(blocked)) + off, [p["share_following_carried_copy"] for p in pb],
               [p["interval"][0] for p in pb], [p["interval"][1] for p in pb], color=colour,
               marker="o", ls="none")  # fmt: skip
        axb.plot(np.arange(len(blocked)) + off,
                 [p["control_disruption"]["share_changed"] for p in pb], ls="none", marker="x",
                 color=colour, ms=3)  # fmt: skip
        axb.axhline(pb[0]["cue_blocked_unpatched_share_twins_word"], color=colour, lw=0.6, ls="--")
    ax.set_xticks(range(len(inview)), inview)
    ax.set_xlabel("gap positions patched from the twin, cue in view")
    ax.set_ylabel("share answering the twin's word")
    ax.set_ylim(-0.02, 0.8)
    handles, labels = ax.get_legend_handles_labels()
    handles.append(mpl.lines.Line2D([], [], color=GREY, ls="--", lw=0.6))
    labels.append("each model's unpatched share, dashed")
    ax.legend(handles, labels, loc="upper left", ncol=2)
    letter(ax, "a")
    axb.set_xticks(range(len(blocked)), ["whole gap", "gap and both\nseparators"])
    axb.set_xlabel("cue blocked from the readout")
    axb.set_ylim(-0.02, 0.8)
    axb.text(0.02, 0.97, "dashed: S3b's cue-blocked\nunpatched share", transform=axb.transAxes,
             fontsize=5.5, color=GREY, va="top")  # fmt: skip
    axb.text(0.98, 0.04, "right: an identity,\nnot a new measurement", transform=axb.transAxes,
             fontsize=5.5, color=GREY, ha="right")  # fmt: skip
    letter(axb, "b")
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.2, top=0.9)
    save(fig, out, "s4")


# S5 ------------------------------------------------------------------------------------------


def s5(out: Path) -> None:
    rec = load("s5_256.json")
    timings = ("10%", "50%", "90%")
    forms = (
        ("countermand", VERMILION, "o", "-", "countermand"),
        ("quoted", PINK, "s", "-", "quoted"),
        ("bare", GREEN, "^", "-", "bare word"),
        ("same_word", GREY, "D", "--", "same-word correction"),
    )
    fig = plt.figure(figsize=(WIDTH, 66 * MM))
    gs = fig.add_gridspec(1, 3, width_ratios=(1, 1, 1.35), wspace=0.35)
    for i, (key, name) in enumerate(MODELS):
        m = rec["models"][key]
        ax = fig.add_subplot(gs[0, i])
        for j, (form, colour, marker, ls, lab) in enumerate(forms):
            cs = [m["conditions"][f"{form}, {t}"] for t in timings]
            errbar(ax, np.arange(3) + (j - 1.5) * 0.06, [c["answers_other_word"] for c in cs],
                   [c["answers_other_word_interval"][0] for c in cs],
                   [c["answers_other_word_interval"][1] for c in cs], color=colour, marker=marker,
                   ls=ls, label=lab)  # fmt: skip
        ax.axhline(1 - m["unchanged_instructed_share"], color=INK, lw=0.5, ls=":",
                   label="no line added")  # fmt: skip
        ax.set_xticks(range(3), timings)
        ax.set_xlabel("line added at this share of the gap")
        ax.set_ylim(0, 0.66)
        ax.set_title(name, loc="left")
        if i == 0:
            ax.set_ylabel("share answering the other word")
        else:
            ax.legend(loc="upper left", fontsize=5)
        letter(ax, "ab"[i])
    ax = fig.add_subplot(gs[0, 2])
    cells = [f"{f}, {t}" for f in ("countermand", "quoted", "bare") for t in timings]
    for i, (key, name) in enumerate(MODELS):
        m = rec["models"][key]
        colour = (BLUE, ORANGE)[i]
        x = np.arange(len(cells)) + (i - 0.5) * 0.25
        t = [m["countermand_test"][c] for c in cells]
        y = np.array([100 * c["less_same_word"] for c in t])
        lo = np.array([100 * c["interval"][0] for c in t])
        hi = np.array([100 * c["interval"][1] for c in t])
        ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt="none", ecolor=colour, elinewidth=0.5,
                    capsize=1.2)  # fmt: skip
        sig = np.array([c["p_family"] < 0.05 for c in t])
        ax.plot(x[sig], y[sig], "o", color=colour, ms=3.2, label=name.split("-")[0])
        ax.plot(x[~sig], y[~sig], "o", color=colour, mfc="white", ms=3.2)
        tt = m["timing_test"]
        ax.text(0.02, 0.98 - 0.06 * i, f"{name.split('-')[0]} timing, late less early "
                f"{100 * tt['countermand_late_less_early']:+.1f} ({100 * tt['interval'][0]:.1f} to "
                f"{100 * tt['interval'][1]:.1f}), p {tt['p_two_sided_family']:.3f}",
                transform=ax.transAxes, fontsize=5, color=colour, va="top")  # fmt: skip
    ax.axhline(0, color=GREY, lw=0.5, ls=":")
    for k in (2.5, 5.5):
        ax.axvline(k, color=LIGHT, lw=0.5)
    ax.set_xticks(range(len(cells)), [c.split(", ")[1] for c in cells], fontsize=5)
    for k, form in enumerate(("countermand", "quoted", "bare word")):
        ax.text(3 * k + 1, -0.13, form, transform=ax.get_xaxis_transform(), ha="center",
                fontsize=5.5)  # fmt: skip
    low = min(100 * c["interval"][0] for key, _ in MODELS
              for c in rec["models"][key]["countermand_test"].values())  # fmt: skip
    ax.set_ylim(np.floor(low / 10) * 10 - 2, 24)
    ax.set_ylabel("less the same-word correction, points")
    ax.set_title("the countermand test, family-wise over nine", loc="left")
    ax.legend(loc="lower left", fontsize=5, title="filled: p under 0.05", title_fontsize=5)
    letter(ax, "c")
    fig.subplots_adjust(left=0.07, right=0.99, top=0.9, bottom=0.2)
    save(fig, out, "s5")


# S6 ------------------------------------------------------------------------------------------


def _norm_dose(p: dict[str, Any]) -> float:
    if p["unit"] == "norms":
        return float(p["dose"])
    return float(p["dose_other_unit"]["median"])


def s6(out: Path) -> None:
    rec = load("s6_256.json.gz")
    combos = (("first", 16), ("first", 64), ("last", 16), ("last", 64))
    fig = plt.figure(figsize=(WIDTH, 100 * MM))
    gs = fig.add_gridspec(2, 6, width_ratios=(1, 1, 1, 1, 0.3, 1.5), wspace=0.3, hspace=0.6)
    for i, (key, name) in enumerate(MODELS):
        m = rec["models"][key]
        pulses = [p for p in m["pulses"] if p["condition"] == "blocked"]
        for j, (side, span) in enumerate(combos):
            ax = fig.add_subplot(gs[i, j])
            for unit, marker in (("separations", "s"), ("norms", "o")):
                ps = sorted((p for p in pulses if p["side"] == side and p["span"] == span
                             and p["unit"] == unit), key=_norm_dose)  # fmt: skip
                x = [_norm_dose(p) for p in ps]
                ax.plot(x, [p["axis"]["flip_share"] for p in ps], color=VERMILION, marker=marker,
                        ms=2.2, label=f"axis, {unit} ladder")  # fmt: skip
                ax.plot(x, [p["random"]["flip_share"] for p in ps], color=GREY, marker=marker,
                        ms=2.2, ls="--", mfc="white", label=f"random, {unit} ladder")  # fmt: skip
            ax.set_xscale("log")
            ax.set_ylim(-0.02, 0.6)
            ax.set_title(f"{side} {span}", loc="left")
            if j == 0:
                ax.set_ylabel(f"{name}\nflip share, cue blocked")
            else:
                ax.set_yticklabels([])
            ax.set_xlabel("dose, share of mean norm", fontsize=5.5)
            if i == 0 and j == 0:
                letter(ax, "a")
            if i == 1 and j == 0:
                letter(ax, "b")
        if i == 0:
            fig.legend(*fig.axes[-1].get_legend_handles_labels(), loc="lower center",
                       ncol=4, bbox_to_anchor=(0.36, 0.035), fontsize=5.5)  # fmt: skip
    ax = fig.add_subplot(gs[:, 5])
    g = rec["models"]["gemma-2-2b"]
    sp = g["slow_push"]
    ramp = rec["ramps"][sp["unit"]]
    steps = np.arange(1, len(ramp) + 1)
    for arm, colour, ls in (("axis", VERMILION, "-"), ("random", GREY, "--")):
        ax.plot(steps, sp["reading"][arm]["share_other_word_by_step"], color=colour, ls=ls,
                marker="o", ms=1.8, label=f"{arm} ramp")  # fmt: skip
    top = int(np.argmax(ramp)) + 1
    ax.axvline(top, color=GREY, lw=0.4, ls=":")
    ax.text(top, 0.02, " peak, 1 norm", fontsize=5.5, color=GREY)
    ax.set_ylim(0, 1)
    ax.set_xlabel("ramp step, up then down")
    ax.set_ylabel("share answering the other word")
    ax.set_title(f"gemma, slow push, {sp['reading']['episodes']} episodes", loc="left")
    ax.legend(loc="upper right")
    letter(ax, "c")
    fig.text(0.01, 0.005, "Separations ladder drawn at its median dose in norm units. Qwen's slow "
             "push did not run, no blocked dose reaching a flip share of 0.4 to 0.6.",
             fontsize=5.5, color=GREY)  # fmt: skip
    fig.subplots_adjust(left=0.08, right=0.99, top=0.9, bottom=0.2)
    save(fig, out, "s6")


# S7 ------------------------------------------------------------------------------------------


def s7(out: Path) -> None:
    rec, push = load("s7_256.json"), load("s7_push_256.json")
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 62 * MM),
                             gridspec_kw={"width_ratios": (1.5, 1.2, 0.9),
                                          "wspace": 0.4})  # fmt: skip
    ax = axes[0]
    for i, (key, name) in enumerate(MODELS):
        colour = (BLUE, ORANGE)[i]
        a = [c for c in rec["models"][key]["agreement"] if c["where"] == "cue, last token"]
        layers = [c["layer"] for c in a]
        errbar(ax, layers, [c["agreement"] for c in a], [c["interval"][0] for c in a],
               [c["interval"][1] for c in a], color=colour, marker="none", lw=0.6,
               label=name)  # fmt: skip
        sig = [c for c in a if c["p_family"] < 0.05]
        ax.plot([c["layer"] for c in sig], [c["agreement"] for c in sig], "o", color=colour, ms=3)
    ax.axhline(0.5, color=GREY, lw=0.5, ls=":")
    ax.set_xlabel("layer")
    ax.set_ylabel("agreement of the early read\nwith the answer, 80 openings")
    ax.set_title("read at the cue's last token", loc="left")
    ax.legend(loc="lower left")
    ax.text(0.99, 0.98, "dots: family-wise p under 0.05", transform=ax.transAxes, ha="right",
            va="top", fontsize=5.5, color=GREY)  # fmt: skip
    letter(ax, "a")
    ax = axes[1]
    pairs = list(rec["models"]["qwen2.5-3b"]["order"]["by_pair"])
    for i, (key, _name) in enumerate(MODELS):
        o = rec["models"][key]["order"]
        y = np.arange(len(pairs)) + (i - 0.5) * 0.3
        vals = [o["by_pair"][p] for p in pairs]
        ax.barh(y, vals, height=0.3, color=(BLUE, ORANGE)[i], label=_name.split("-")[0])
        for yy, v in zip(y, vals, strict=True):
            if v == 0:
                ax.text(0.01, yy, "0", va="center", fontsize=5, color=(BLUE, ORANGE)[i])
    ax.legend(loc="lower right", fontsize=5)
    ax.axvline(0.5, color=GREY, lw=0.5, ls=":")
    ax.set_yticks(range(len(pairs)), pairs)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    overall = [rec["models"][k]["order"]["share_answering_first_named"] for k, _ in MODELS]
    ax.set_xlabel(f"share answering the word named first\noverall: Qwen {overall[0]:.2f}, "
                  f"gemma {overall[1]:.2f}")  # fmt: skip
    ax.set_title("answers follow the order", loc="left")
    letter(ax, "b")
    ax = axes[2]
    for i, (key, _name) in enumerate(MODELS):
        arm = push["models"][key]["arms"]["in view"]
        for j, (kind, colour) in enumerate((("axis", VERMILION), ("random", GREY))):
            v = arm[kind]
            x = i * 2.6 + j
            ax.bar(x, v["moved_to_pushed_word"], color=colour, width=0.8,
                   label=f"{kind} push" if i == 0 else None)  # fmt: skip
            ax.errorbar(x, v["moved_to_pushed_word"],
                        yerr=[[v["moved_to_pushed_word"] - v["interval"][0]],
                              [v["interval"][1] - v["moved_to_pushed_word"]]],
                        color=INK, capsize=1.2, elinewidth=0.5)  # fmt: skip
    ax.set_xticks([0.5, 3.1], ["Qwen", "gemma"])
    ax.set_ylabel("share moved to the pushed word")
    ax.set_title("push early in the gap", loc="left")
    ax.legend(loc="upper right")
    letter(ax, "c")
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.17, top=0.88)
    save(fig, out, "s7")


#: The record each figure needs first, so a default build skips readings not yet run.
RECORDS = {"s1": "s1_d295.json", "s2": "s2r_256.json", "s3": "s3_256.json.gz",
           "s4": "s4_256.json", "s5": "s5_256.json", "s6": "s6_256.json.gz",
           "s7": "s7_push_256.json", "s8": "s8_256.json"}  # fmt: skip

# S8 ------------------------------------------------------------------------------------------


def s8(out: Path) -> None:
    rec = load("s8_256.json")
    fig = plt.figure(figsize=(WIDTH, 64 * MM))
    gs = fig.add_gridspec(1, 3, width_ratios=(0.8, 1.3, 1.1), wspace=0.45)
    ax = fig.add_subplot(gs[0, 0])
    for i, (key, name) in enumerate(MODELS):
        a = rec["models"][key]["accuracy"]
        colour = (BLUE, ORANGE)[i]
        x = np.array([0, 1]) + (i - 0.5) * 0.12
        y = np.array([a["plain"], a["stake"]])
        lo = np.array([a["plain_interval"][0], a["stake_interval"][0]])
        hi = np.array([a["plain_interval"][1], a["stake_interval"][1]])
        ax.errorbar(x, y, yerr=[y - lo, hi - y], color=colour, marker="o", capsize=1.2,
                    elinewidth=0.5, label=name.split("-")[0])  # fmt: skip
        ax.text(0.02, 0.06 + 0.07 * i, f"{name.split('-')[0]}: {100 * a['stake_less_plain']:+.2f} "
                f"points, p {a['p_two_sided']:.2f}", transform=ax.transAxes, fontsize=5,
                color=colour)  # fmt: skip
    ax.set_xticks([0, 1], ["plain", "stake"])
    ax.set_xlim(-0.4, 1.4)
    ax.set_ylim(0.5, 1.0)
    ax.set_ylabel("accuracy, cue available")
    ax.set_title("the test", loc="left")
    ax.legend(loc="upper left", fontsize=5)
    letter(ax, "a")
    ax = fig.add_subplot(gs[0, 1])
    for i, (key, _name) in enumerate(MODELS):
        t = rec["models"][key]["trace_median_over_layers_by_band"]
        colour = (BLUE, ORANGE)[i]
        for cue, ls in (("plain", "-"), ("stake", "--")):
            if not isinstance(t[cue], dict):
                continue
            bands = list(t[cue])
            ax.plot(range(len(bands)), list(t[cue].values()), color=colour, ls=ls, marker="o",
                    ms=2, label=f"{_name.split('-')[0]}, {cue}")  # fmt: skip
    ax.set_xticks(range(len(bands)), [_short(b) for b in bands], rotation=45, ha="right")
    ax.set_ylim(bottom=0)
    ax.set_ylabel("word trace, median over layers,\nshare of a template change")
    ax.set_title("the trace, described only", loc="left")
    ax.legend(loc="upper left", fontsize=5)
    letter(ax, "b")
    ax = fig.add_subplot(gs[0, 2])
    for i, (key, _name) in enumerate(MODELS):
        f = rec["models"][key]["flip_share"]
        for j, (kind, colour) in enumerate((("axis", VERMILION), ("random", GREY))):
            for k, cue in enumerate(("plain", "stake")):
                v, (lo, hi) = f[cue][kind], f[cue][f"{kind}_interval"]
                xpos = i * 3 + k + (j - 0.5) * 0.3
                ax.errorbar(xpos, v, yerr=[[v - lo], [hi - v]], fmt="o", color=colour, capsize=1.2,
                            elinewidth=0.5, mfc=colour if cue == "plain" else "white",
                            label=f"{kind} push" if (i, k) == (0, 0) else None)  # fmt: skip
    ax.set_xticks([0, 1, 3, 4], ["Qwen\nplain", "Qwen\nstake", "gemma\nplain", "gemma\nstake"])
    ax.set_ylim(bottom=-0.01)
    ax.set_ylabel("flip share, cue blocked,\nquarter norm early over 16")
    ax.set_title("S6's cell, described only", loc="left")
    ax.legend(loc="upper right", fontsize=5)
    letter(ax, "c")
    fig.subplots_adjust(left=0.07, right=0.99, top=0.9, bottom=0.24)
    save(fig, out, "s8")


BUILD = {"s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8}


def main(argv: list[str]) -> int:
    """Usage: smoke_figures.py [OUT_DIR [READING ...]], readings named s1 to s8."""
    args = argv[1:]
    if any(a.startswith("-") for a in args) or (args and args[0] in BUILD):
        print(main.__doc__)
        return 2
    out = Path(args[0]) if args else SMOKE / "figures"
    names = args[1:] or [n for n in BUILD if (SMOKE / RECORDS[n]).exists()]
    if unknown := [n for n in names if n not in BUILD]:
        print("unknown readings:", *unknown)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    for n in names:
        BUILD[n](out)
        print(f"{n} written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
