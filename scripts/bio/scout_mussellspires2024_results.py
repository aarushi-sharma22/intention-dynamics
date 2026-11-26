"""D-266, step 4's tables and figures, from reports/bio/mussellspires2024_scout/step4.json, as the
approved spec sets them. Prints the summaries the scouting note's tables are written from, and
draws the four figures into the directory given, outside git until Aarushi's look (D-37).

    python -I scripts/bio/scout_mussellspires2024_results.py FIGURE_DIR
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mussellspires2024_scout"
HUE = {"FC2": "#2a78d6", "EPG": "#eb6834", "Chr": "#1baf7a", "control": "#7a7974"}
NAME = {
    "FC2": "FC2, no light",
    "EPG": "EPG, no light",
    "control": "FC2, control",
    "Chr": "FC2, CsChrimson",
}
INK, MUTED, RULE = "#28251d", "#6f6c64", "#d9d8d2"


def style(ax: Any) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=7)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_color(INK)


def primary(d: dict[str, Any], part: str, name: str) -> Any:
    """EPG on the authors' Fourier phase when the amendment's record is present (D-267), the
    population vector's run otherwise, and every other set as the spec ran it."""
    if name == "EPG" and "epg_fourier" in d:
        return d["epg_fourier"][part]
    return d[part][name]


def fig_read(d: dict[str, Any], where: Path) -> None:
    a4 = d["4a"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), dpi=200)
    ax = axes[0]
    rng = np.random.default_rng(1)
    for i, name in enumerate(("FC2", "EPG", "control", "Chr")):
        flies = primary(d, "4a", name)["flies"].values()
        v = [np.sqrt(f["R"]) / 180 for f in flies if "R" in f and f["R"] > 0]
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=12, color=HUE[name], lw=0, alpha=0.85)
        if v:
            ax.hlines(np.median(v), i - 0.25, i + 0.25, color=INK, lw=1.2)
        if name == "EPG" and "epg_fourier" in d:
            w = [np.sqrt(f["R"]) / 180 for f in a4["EPG"]["flies"].values() if "R" in f]
            ax.scatter(
                i + 0.32 + rng.uniform(-0.05, 0.05, len(w)),
                w,
                s=10,
                facecolor="none",
                edgecolor=HUE[name],
                lw=0.7,
            )
            ax.text(
                i,
                0.13,
                "filled: Fourier phase\nhollow: population vector",
                fontsize=5.5,
                color=MUTED,
                ha="center",
            )
    for j, (_m, r) in enumerate((("Chen 2021", 0.542), ("Inagaki 2019", 1.83))):
        x = 4.3 + j * 0.9
        ax.scatter([x], [np.sqrt(r) / 2], marker="D", s=22, color=INK)
    ax.set_xticks([*range(4), 4.3, 5.2])
    ax.set_xticklabels(
        ["FC2\nno light", "EPG\nno light", "FC2\ncontrol", "FC2\nCsChr", "Chen", "Inagaki"],
        fontsize=6.5,
    )
    ax.set_ylabel(
        "read error, square root of R,\nas a share of the largest separation", fontsize=7.5
    )
    ax.set_title(
        "a  reading error per fly, mouse sessions' medians beside",
        fontsize=8,
        loc="left",
        color=INK,
    )
    style(ax)
    ax = axes[1]
    for name in ("FC2", "EPG", "control", "Chr"):
        q = [
            f["amp_quartiles_stable"]
            for f in a4[name]["flies"].values()
            if f.get("amp_quartiles_stable")
        ]
        if not q:
            continue
        med = np.median([x[1] for x in q])
        y = list(HUE).index(name)
        ax.scatter([x[1] for x in q], [y] * len(q), s=10, color=HUE[name], lw=0, alpha=0.8)
        ax.vlines(a4[name]["floor_median"], y - 0.3, y + 0.3, color=HUE[name], lw=1.6)
        ax.text(
            med,
            y + 0.32,
            f"{a4[name]['below_floor_median']:.0%} of lightless frames under the floor",
            fontsize=6,
            color=MUTED,
            ha="center",
        )
    ax.axvline(0.3, color=MUTED, lw=0.8, ls="--")
    ax.set_yticks(range(4))
    ax.set_yticklabels([NAME[n] for n in HUE], fontsize=7)
    ax.set_xlabel(
        "bump amplitude on stable frames, median per fly\n"
        "floor per set as a bar, the authors' 0.3 dashed",
        fontsize=7.5,
    )
    ax.set_title("b  amplitude and floor", fontsize=8, loc="left", color=INK)
    style(ax)
    fig.tight_layout()
    fig.savefig(where / "d266_fig1_read.png")
    plt.close(fig)


def fig_drift(d: dict[str, Any], where: Path) -> None:
    b4 = d["4b"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), dpi=200, sharey=True)
    for ax, name in zip(axes, ("FC2", "EPG"), strict=True):
        b = primary(d, "4b", name)
        x = np.array(b["lags_s"])
        if name == "EPG" and "epg_fourier" in d:
            v = b4["EPG"]["phase"]
            ok = np.array(v["flies"]) >= 5
            ax.plot(
                x[ok],
                np.array(v["median"])[ok],
                ":",
                color=HUE[name],
                lw=1.1,
                label="bump phase, population vector",
            )
        for kind, ls in (("phase", "-"), ("heading", "--")):
            c = b[kind]
            med, lo, hi = (
                np.array(c["median"]),
                np.array(c["interval"][0]),
                np.array(c["interval"][1]),
            )
            read = np.array(c["flies"]) >= 5
            hue = HUE[name] if kind == "phase" else INK
            ax.fill_between(x[read], lo[read], hi[read], color=hue, alpha=0.15, lw=0)
            ax.plot(
                x[read],
                med[read],
                ls,
                color=hue,
                lw=1.5,
                label=(
                    (
                        "bump phase, Fourier"
                        if name == "EPG" and "epg_fourier" in d
                        else "bump phase"
                    )
                    if kind == "phase"
                    else "heading from the bar"
                ),
            )
            ax.plot(x[~read], med[~read], ls, color=hue, lw=0.8, alpha=0.35)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("lag (s)", fontsize=7.5)
        ax.set_title(
            f"{'a' if name == 'FC2' else 'b'}  {NAME[name]}, {b['phase']['flies'][0]} flies",
            fontsize=8,
            loc="left",
            color=INK,
        )
        ax.legend(fontsize=6.5, frameon=False, loc="upper left")
        style(ax)
    axes[0].set_ylabel("variance of the change (square degrees)", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(where / "d266_fig2_drift.png")
    plt.close(fig)


def fig_lights(d: dict[str, Any], where: Path) -> None:
    c4 = d["4c"]
    fig, axes = plt.subplots(
        1, 3, figsize=(7.4, 3.4), dpi=200, gridspec_kw={"width_ratios": [1, 1, 0.8]}
    )
    rng = np.random.default_rng(2)
    for ax, key, title in (
        (axes[0], "landing_vs_site", "a  landing less the site"),
        (axes[1], "landing_vs_pre", "b  landing less the pre-light goal"),
    ):
        for i, line in enumerate(("Chr", "control")):
            for j, site in enumerate(("A", "B")):
                v = [
                    x[key] for x in c4["lights"][line] if x["site"] == site and np.isfinite(x[key])
                ]
                pos = j * 2.6 + i
                ax.scatter(
                    pos + rng.uniform(-0.25, 0.25, len(v)), v, s=4, color=HUE[line], lw=0, alpha=0.6
                )
                if v:
                    ax.hlines(np.median(v), pos - 0.35, pos + 0.35, color=INK, lw=1.2)
        ax.axhline(0, color=MUTED, lw=0.8)
        ax.set_xticks([0, 1, 2.6, 3.6])
        ax.set_xticklabels(["A\nCsChr", "A\ncontrol", "B\nCsChr", "B\ncontrol"], fontsize=6.5)
        ax.set_ylim(-180, 180)
        ax.set_yticks([-180, -90, 0, 90, 180])
        ax.set_ylabel("degrees, first clean frame", fontsize=7.5)
        ax.set_title(title, fontsize=8, loc="left", color=INK)
        style(ax)
    ax = axes[2]
    cls = ("returns", "holds", "neither")
    shade = {"returns": "#2a78d6", "holds": "#eb6834", "neither": RULE}
    for i, line in enumerate(("Chr", "control")):
        counts = c4[line]["both"]["classes"]
        tot = sum(counts[c] for c in cls)
        left = 0.0
        for c in cls:
            w = counts[c] / tot if tot else 0
            ax.barh(i, w, left=left, color=shade[c], height=0.55, label=c if i == 0 else None)
            if w > 0.06:
                ax.text(
                    left + w / 2,
                    i,
                    str(counts[c]),
                    ha="center",
                    va="center",
                    fontsize=6.5,
                    color=INK,
                )
            left += w
    ax.set_yticks([0, 1])
    ax.set_yticklabels(
        [
            f"CsChr\n{c4['Chr']['both']['classed']} lights",
            f"control\n{c4['control']['both']['classed']} lights",
        ],
        fontsize=6.5,
    )
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of classed lights", fontsize=7.5)
    ax.set_title("c  return count", fontsize=8, loc="left", color=INK)
    ax.legend(fontsize=6, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3)
    style(ax)
    fig.tight_layout()
    fig.savefig(where / "d266_fig3_landings.png")
    plt.close(fig)


def fig_jumps(d: dict[str, Any], where: Path) -> None:
    d4 = d["4d"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), dpi=200)
    ax = axes[0]
    for i, size in enumerate(("+90", "-90")):
        for j, name in enumerate(("FC2", "EPG")):
            s = primary(d, "4d", name)["summary"][size]
            x = i * 2.6 + j
            if name == "EPG" and "epg_fourier" in d:
                ax.scatter(
                    [x - 0.28],
                    [d4["EPG"]["summary"][size]["moved_share"]],
                    s=14,
                    facecolor="none",
                    edgecolor=INK,
                    lw=0.7,
                )
            lo, hi = s["moved_interval"]
            ax.bar(x, s["moved_share"], width=0.7, color=HUE[name], alpha=0.85)
            ax.vlines(x, lo, hi, color=INK, lw=1.0)
            ax.scatter([x + 0.28], [s["moved_literal_share"]], marker="_", s=60, color=INK)
    ax.set_xticks([0, 1, 2.6, 3.6])
    ax.set_xticklabels(
        ["+90°\nFC2 flies", "+90°\nEPG flies", "-90°\nFC2 flies", "-90°\nEPG flies"], fontsize=6.5
    )
    ax.set_ylim(0, 1)
    ax.set_ylabel("share of readable jumps on which the phase moves", fontsize=7.5)
    ax.set_title(
        "a  moves beyond the read bound, literal bound as a tick,\n"
        "    EPG on the Fourier phase, the vector's share as a ring",
        fontsize=8,
        loc="left",
        color=INK,
    )
    style(ax)
    ax = axes[1]
    rng = np.random.default_rng(3)
    for j, name in enumerate(("FC2", "EPG")):
        mine = primary(d, "4d", name)["summary"]["both"]["flipped_median_per_fly"]
        v = list(mine.values())
        if name == "EPG" and "epg_fourier" in d:
            w = list(d4["EPG"]["summary"]["both"]["flipped_median_per_fly"].values())
            ax.scatter(
                j - 0.25 + rng.uniform(-0.05, 0.05, len(w)),
                w,
                s=12,
                facecolor="none",
                edgecolor=HUE[name],
                lw=0.7,
                label="EPG median per fly, population vector",
            )
        ax.scatter(
            j + rng.uniform(-0.1, 0.1, len(v)),
            v,
            s=14,
            color=HUE[name],
            lw=0,
            label="median per fly, FC2 vector, EPG Fourier" if j == 0 else None,
        )
        g = "60D05" if name == "EPG" else "VT065306-AD-VT029306-DBD"
        dep = [val for k, val in d["deposited"]["ED_Fig_3e"].items() if k.startswith(g + "|")]
        ax.scatter(
            j + 0.35 + rng.uniform(-0.06, 0.06, len(dep)),
            dep,
            s=12,
            facecolor="none",
            edgecolor=INK,
            lw=0.7,
            label="authors' ED Fig. 3e per fly" if j == 0 else None,
        )
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.axhline(90, color=MUTED, lw=0.8, ls=":")
    ax.set_xticks([0.15, 1.15])
    ax.set_xticklabels(["FC2 flies", "EPG flies"], fontsize=7)
    ax.set_ylabel(
        "phase change 1 to 2 s into the jump,\nflipped to the jump's sign (degrees)", fontsize=7.5
    )
    ax.set_title("b  how far the phase moves", fontsize=8, loc="left", color=INK)
    ax.legend(fontsize=6, frameon=False, loc="upper left")
    style(ax)
    fig.tight_layout()
    fig.savefig(where / "d266_fig4_bar_jumps.png")
    plt.close(fig)


def main(argv: list[str]) -> int:
    d = json.loads((OUT / "step4.json").read_text())
    if (OUT / "step4_epg_fourier.json").exists():
        d["epg_fourier"] = json.loads((OUT / "step4_epg_fourier.json").read_text())
    where = Path(argv[1])
    where.mkdir(parents=True, exist_ok=True)
    fig_read(d, where)
    fig_drift(d, where)
    fig_lights(d, where)
    fig_jumps(d, where)
    print("figures in", where)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
