"""D-274, step 4's five figures, from reports/bio/kim2019_scout/step4.json and step4_flies.json.gz,
as the approved and amended spec sets them, drawn into the directory given, outside git until
Aarushi's look (D-37). Readings taken during training are reads under the training light and are
named so.

    python -I scripts/bio/scout_kim2019_results.py FIGURE_DIR
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2019_scout"
INK, MUTED, RULE = "#28251d", "#6f6c64", "#d9d8d2"
GROUPS = (
    ("OFFSET04: Optogenetic bump shift with a natural scene", "natural scene", "#2a78d6"),
    ("Experimental group 1-bar: SS96 x 3", "one bar", "#eb6834"),
    ("opposite stim rotation direction", "opposite rotation", "#6b4fbb"),
    ("control: 1-bar Without CsChrimson", "no CsChrimson", "#7a7974"),
    ("Control 1-bar: with CsChrimson, without visual stim", "light in darkness", "#a8a59c"),
    ("Two-bar Without CsChrimson", "two bars, no training", "#1baf7a"),
)
PARTIAL = (
    ("OFFSET07: half ring remapping", "180°"),
    ("OFFSET07v2: 60d span only", "60°"),
    ("OFFSET07v4 60d with some testing begin in the stim domain", "60°, testing in the span"),
    ("OFFSET07v5, 180d with natural scene", "180°, natural scene"),
)


def style(ax: Any) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=6.5)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_color(INK)


def wrap(a: Any) -> Any:
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def of_group(flies: dict[str, Any], g: str) -> list[dict[str, Any]]:
    return [v for v in flies.values() if v["group"] == g]


def fig_read(flies: dict[str, Any], where: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4), dpi=200, sharey=True)
    rng = np.random.default_rng(1)
    cols = [(g, n, c) for g, n, c in GROUPS] + [(g, f"partial, {n}", "#c98a1b") for g, n in PARTIAL]
    for ax, key, title in (
        (axes[0], "read_noise_dark", "a. the phase in the dark trials"),
        (axes[1], "read_noise_offset_scene", "b. the offset in the scene before training"),
    ):
        for i, (g, _n, c) in enumerate(cols):
            v = [
                np.sqrt(f["reads"][key]["R"]) / 180
                for f in of_group(flies, g)
                if f["reads"][key].get("R") is not None and f["reads"][key]["R"] > 0
            ]
            ax.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=10, color=c, lw=0)
            if v:
                ax.hlines(np.median(v), i - 0.25, i + 0.25, color=INK, lw=1.1)
        for j, y in enumerate((np.sqrt(0.542) / 2, np.sqrt(1.83) / 2, 7.0 / 180, 12.1 / 180)):
            ax.scatter([len(cols) + 0.4 + j * 0.7], [y], marker="D", s=18, color=INK)
        ax.set_xticks([*range(len(cols)), *(len(cols) + 0.4 + 0.7 * np.arange(4))])
        ax.set_xticklabels(
            [n for _g, n, _c in cols] + ["Chen 2021", "Inagaki 2019", "FC2, D-266", "EPG, D-267"],
            fontsize=5.5,
            rotation=40,
            ha="right",
        )
        ax.set_title(title, fontsize=8, color=INK, loc="left")
        style(ax)
    axes[0].set_ylabel("read error, √R as a share of the largest separation", fontsize=7)
    axes[0].text(
        len(cols) - 4,
        0.25,
        "partial mapping's dark trials\nare 3 s, too short for the read",
        fontsize=5.5,
        color=MUTED,
    )
    fig.tight_layout()
    fig.savefig(where / "d274_fig1_read.png")
    plt.close(fig)


def fig_places(flies: dict[str, Any], where: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 5.0), dpi=200, sharex=True, sharey=True)
    for ax, (g, n, c) in zip(axes.ravel(), GROUPS, strict=True):
        for f in of_group(flies, g):
            places = f["cs"]["places"]["authors"]
            ref = places.get("8", {}).get("place")
            if ref is None or not np.isfinite(ref):
                continue
            ks = sorted(int(k) for k in places)
            y = [wrap(places[str(k)]["place"] - ref) for k in ks]
            ax.plot(ks, y, color=c, lw=0.6, alpha=0.6, marker="o", ms=1.5)
        for tk in (10, 18):
            ax.axvspan(tk - 0.5, tk + 0.5, color=RULE, alpha=0.7, lw=0)
        ax.axhline(0, color=MUTED, lw=0.5)
        ax.set_title(n, fontsize=8, color=INK, loc="left")
        ax.set_ylim(-185, 185)
        ax.set_yticks([-180, -90, 0, 90, 180])
        ax.set_xticks([2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22])
        style(ax)
    for ax in axes[1]:
        ax.set_xlabel("trial", fontsize=7)
    for ax in axes[:, 0]:
        ax.set_ylabel("mapping's place less trial 8's (°)", fontsize=7)
    axes[1, 0].text(
        14, -170, "shaded: training, read under the light", fontsize=5.5, color=MUTED, ha="center"
    )
    fig.tight_layout()
    fig.savefig(where / "d274_fig2_places.png")
    plt.close(fig)


def fig_shift(flies: dict[str, Any], where: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(9.0, 5.8), dpi=200, sharex=True, sharey=True)
    for ax, (g, n, c) in zip(axes.ravel(), GROUPS, strict=True):
        xs = np.linspace(-180, 180, 3)
        ax.plot(xs, xs, color=INK, lw=0.6)
        ax.axhline(0, color=MUTED, lw=0.5)
        for f in of_group(flies, g):
            for tn, mk in (("first", "o"), ("second", "s")):
                t = f["cs"]["authors"].get(tn)
                if not t:
                    continue
                a, b = t["attempted_read_under_training_light"], t["actual"]
                if np.isfinite(a) and np.isfinite(b):
                    face = c if t["outside_baselines"] else "none"
                    ax.scatter([a], [b], marker=mk, s=16, facecolor=face, edgecolor=c, lw=0.8)
        ax.set_title(n, fontsize=8, color=INK, loc="left")
        ax.set_xlim(-185, 185)
        ax.set_ylim(-185, 185)
        ax.set_xticks([-180, -90, 0, 90, 180])
        ax.set_yticks([-180, -90, 0, 90, 180])
        style(ax)
    for ax in axes[1]:
        ax.set_xlabel("attempted shift, read under the training light (°)", fontsize=6.5)
    for ax in axes[:, 0]:
        ax.set_ylabel("actual shift, trial after less before (°)", fontsize=6.5)
    axes[0, 0].text(
        178,
        -170,
        "circles: first training\nsquares: second\nfilled: outside the fly's baselines",
        fontsize=5.5,
        color=MUTED,
        ha="right",
    )
    fig.tight_layout()
    fig.savefig(where / "d274_fig3_attempted_actual.png")
    plt.close(fig)


def fig_retained(flies: dict[str, Any], where: Path) -> None:
    fig, axes = plt.subplots(2, 6, figsize=(12.0, 4.6), dpi=200, sharex=True, sharey="row")
    for j, (g, n, c) in enumerate(GROUPS):
        for f in of_group(flies, g):
            t = f["cs"]["authors"].get("first")
            if not t:
                continue
            ks = sorted(t["retained"], key=int)
            tm = [t["retained"][k]["from_training_end_s"] for k in ks]
            sh = [t["retained"][k]["share"] for k in ks]
            dg = [t["retained"][k]["shift_deg"] for k in ks]
            if t["outside_baselines"]:
                axes[0, j].plot(tm, sh, color=c, lw=0.7, marker="o", ms=2)
            axes[1, j].plot(
                tm,
                dg,
                color=c,
                lw=0.7,
                marker="o",
                ms=2,
                alpha=1.0 if t["outside_baselines"] else 0.35,
            )
        axes[0, j].axhline(1, color=MUTED, lw=0.5, ls="--")
        axes[0, j].axhline(0, color=MUTED, lw=0.5)
        axes[1, j].axhline(0, color=MUTED, lw=0.5)
        axes[0, j].set_title(n, fontsize=7.5, color=INK, loc="left")
        axes[1, j].set_xlabel("s after the first training", fontsize=6.5)
        style(axes[0, j])
        style(axes[1, j])
    axes[0, 0].set_ylim(-1.5, 2.2)
    axes[1, 0].set_ylim(-185, 185)
    axes[0, 0].set_ylabel("retained share", fontsize=7)
    axes[1, 0].set_ylabel("retained shift (°)", fontsize=7)
    fig.tight_layout()
    fig.savefig(where / "d274_fig4_retained.png")
    plt.close(fig)


def fig_partial(flies: dict[str, Any], where: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.2), dpi=200, sharey=True)
    rng = np.random.default_rng(2)
    for ax, key, title in (
        (axes[0], "change", "a. first probe after less the probe before"),
        (axes[1], "first_to_second_after", "b. second probe after less the first"),
    ):
        for i, (g, _n) in enumerate(PARTIAL):
            for side, dx, face in ((True, -0.15, "#c98a1b"), (False, 0.15, "none")):
                per = []
                for f in of_group(flies, g):
                    v = [
                        abs(ch[key])
                        for ch in f["partial"]["changes"]
                        if ch["inside"] == side and key in ch
                    ]
                    if v:
                        per.append(float(np.mean(v)))
                ax.scatter(
                    i + dx + rng.uniform(-0.05, 0.05, len(per)),
                    per,
                    s=12,
                    facecolor=face,
                    edgecolor="#c98a1b",
                    lw=0.8,
                )
                if per:
                    ax.hlines(np.median(per), i + dx - 0.1, i + dx + 0.1, color=INK, lw=1)
        ax.set_xticks(range(len(PARTIAL)))
        ax.set_xticklabels([n for _g, n in PARTIAL], fontsize=6, rotation=20, ha="right")
        ax.set_title(title, fontsize=8, color=INK, loc="left")
        style(ax)
    axes[0].set_ylabel("|change| at the probe angles, mean per fly (°)", fontsize=7)
    axes[0].text(
        0.02,
        0.92,
        "filled: angles inside the half map's span\nhollow: outside",
        fontsize=5.5,
        color=MUTED,
        transform=axes[0].transAxes,
    )
    fig.tight_layout()
    fig.savefig(where / "d274_fig5_partial.png")
    plt.close(fig)


def main(argv: list[str]) -> int:
    where = Path(argv[1])
    where.mkdir(parents=True, exist_ok=True)
    flies = json.loads(gzip.decompress((OUT / "step4_flies.json.gz").read_bytes()))
    fig_read(flies, where)
    fig_places(flies, where)
    fig_shift(flies, where)
    fig_retained(flies, where)
    fig_partial(flies, where)
    print("figures in", where)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
