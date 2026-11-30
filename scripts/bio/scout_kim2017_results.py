"""D-273, step 4's four figures, from reports/bio/kim2017_scout/step4.json and step4_lights.json.gz,
as the approved and amended spec sets them, drawn into the directory given, outside git until
Aarushi's look (D-37).

    python -I scripts/bio/scout_kim2017_results.py FIGURE_DIR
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

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2017_scout"
PROTS = ("bump shifting", "control, no CsChrimson", "two-site power", "three-site power")
HUE = dict(zip(PROTS, ("#2a78d6", "#7a7974", "#eb6834", "#1baf7a"), strict=True))
SHORT = dict(
    zip(PROTS, ("bump shifting", "control", "two-site power", "three-site power"), strict=True)
)
CLASS_HUE = {"returns": "#6b4fbb", "holds": "#1baf7a", "neither": "#c9c7c0"}
INK, MUTED, RULE = "#28251d", "#6f6c64", "#d9d8d2"
DBINS = ("45 to 90", "90 to 135", "135 to 180")


def style(ax: Any) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=7)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_color(INK)


def fig_read(d: dict[str, Any], flies: dict[str, Any], where: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.3), dpi=200)
    rng = np.random.default_rng(1)
    ax = axes[0]
    names = [*PROTS, "visual environments"]
    for i, p in enumerate(names):
        v = [
            np.sqrt(f["read_noise"]["R"]) / 180
            for f in flies.values()
            if f["protocol"] == p and f["read_noise"].get("R", 0) > 0
        ]
        col = HUE.get(p, MUTED)
        face = col if p != "visual environments" else "none"
        ax.scatter(
            i + rng.uniform(-0.12, 0.12, len(v)), v, s=12, facecolor=face, edgecolor=col, lw=0.7
        )
        if v:
            ax.hlines(np.median(v), i - 0.25, i + 0.25, color=INK, lw=1.2)
    refs = (
        ("Chen 2021", np.sqrt(0.542) / 2),
        ("Inagaki 2019", np.sqrt(1.83) / 2),
        ("FC2, D-266", 7.0 / 180),
        ("EPG, D-267", 12.1 / 180),
    )
    for j, (_n, y) in enumerate(refs):
        ax.scatter([5.4 + j * 0.7], [y], marker="D", s=20, color=INK)
    ax.set_xticks([*range(5), *(5.4 + 0.7 * np.arange(4))])
    ax.set_xticklabels(
        [
            "bump shifting",
            "control",
            "two-site power",
            "three-site power",
            "dark trials, other flies",
            "Chen 2021",
            "Inagaki 2019",
            "FC2, D-266",
            "EPG, D-267",
        ],
        fontsize=5.5,
        rotation=40,
        ha="right",
    )
    ax.set_ylabel("read error, √R as a share of the largest separation", fontsize=7)
    ax.set_title("a. read noise on unstimulated stretches", fontsize=8, color=INK, loc="left")
    style(ax)
    ax = axes[1]
    for i, p in enumerate(PROTS):
        for j, k in enumerate(("unstimulated", "under a light", "after a light")):
            v = [
                f["floor_shares"][k]
                for f in flies.values()
                if f["protocol"] == p and f["floor_shares"][k] is not None
            ]
            x = i + (j - 1) * 0.25
            ax.scatter(
                x + rng.uniform(-0.05, 0.05, len(v)),
                v,
                s=8,
                color=HUE[p],
                alpha=(1.0, 0.6, 0.35)[j],
                lw=0,
            )
            ax.hlines(np.median(v), x - 0.1, x + 0.1, color=INK, lw=1)
    ax.set_xticks(range(4))
    ax.set_xticklabels([SHORT[p].replace(" ", "\n", 1) for p in PROTS], fontsize=6)
    ax.set_ylim(0, 1)
    ax.set_ylabel("per fly: unstimulated, under a light, after a light", fontsize=7)
    ax.set_title("b. share of volumes under the floor", fontsize=8, color=INK, loc="left")
    style(ax)
    ax = axes[2]
    for i, p in enumerate(PROTS):
        v = [f["code_phase_median_abs_diff"] for f in flies.values() if f["protocol"] == p]
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=12, color=HUE[p], lw=0)
    ax.axhline(11.25, color=INK, lw=0.8, ls="--")
    ax.text(3.45, 11.6, "11.25°, half a wedge", fontsize=6, color=MUTED, ha="right")
    ax.set_xticks(range(4))
    ax.set_xticklabels([SHORT[p].replace(" ", "\n", 1) for p in PROTS], fontsize=6)
    ax.set_ylim(0, 14)
    ax.set_ylabel("median distance from the code's phase, per fly (°)", fontsize=7)
    ax.set_title("c. the check: the code's 21-frame smoothing", fontsize=8, color=INK, loc="left")
    style(ax)
    fig.tight_layout()
    fig.savefig(where / "d273_fig1_read.png")
    plt.close(fig)


def fig_landings(lights: list[dict[str, Any]], where: Path) -> None:
    fig, axes = plt.subplots(1, 4, figsize=(10.4, 2.9), dpi=200, sharey=True)
    for ax, p in zip(axes, PROTS, strict=True):
        rs = [
            r
            for r in lights
            if r["protocol"] == p and r["classed"] and np.isfinite(r["landing_deg"])
        ]
        x = np.array([r["apart_deg"] for r in rs])
        y = np.array([r["landing_vs_start"] for r in rs])
        anti = np.array([bool(r.get("antipodal")) for r in rs])
        xs = np.linspace(-180, 180, 3)
        ax.fill_between(xs, 0.25 * xs, 0.75 * xs, color=RULE, alpha=0.6, lw=0)
        ax.plot(xs, xs, color=INK, lw=0.6)
        ax.axhline(0, color=MUTED, lw=0.6)
        ax.scatter(x[~anti], y[~anti], s=5, color=HUE[p], lw=0, alpha=0.7)
        ax.scatter(x[anti], y[anti], s=6, facecolor="none", edgecolor=HUE[p], lw=0.5, alpha=0.7)
        ax.set_xlim(-185, 185)
        ax.set_ylim(-185, 185)
        ax.set_xticks([-180, -90, 0, 90, 180])
        ax.set_yticks([-180, -90, 0, 90, 180])
        ax.set_xlabel("site less start (°)", fontsize=7)
        ax.set_title(f"{SHORT[p]}, {len(rs)} lights", fontsize=8, color=INK, loc="left")
        style(ax)
    axes[0].set_ylabel("landing less start (°)", fontsize=7)
    axes[-1].text(
        178,
        -150,
        "line: at the site\n0: at the start\nshaded: between, 0.25 to 0.75\n"
        "hollow: within 22.5° of 180°",
        fontsize=5.5,
        color=MUTED,
        ha="right",
    )
    fig.tight_layout()
    fig.savefig(where / "d273_fig2_landings.png")
    plt.close(fig)


def share(c: dict[str, Any] | None) -> tuple[float, float, float]:
    if not c or not c.get("n"):
        return (np.nan, np.nan, np.nan)
    iv = c.get("interval") or [c["share"], c["share"]]
    return c["share"], iv[0], iv[1]


def readable_share(lights: list[dict[str, Any]], p: str, db: str, sb: str | None) -> float:
    """The share at the site over classed lights whose landing is readable, pooled per fly."""
    rs = [
        r
        for r in lights
        if r["protocol"] == p
        and r["classed"]
        and r["distance_bin"] == db
        and (sb is None or r["strength_bin"] == sb)
        and np.isfinite(r["landing_deg"])
    ]
    if not rs:
        return float("nan")
    at = [
        (r.get("class_positive_side") == r.get("class_negative_side") == "at the site")
        if r.get("antipodal")
        else r.get("landing_class") == "at the site"
        for r in rs
    ]
    return float(np.mean(at))


def fig_push(d: dict[str, Any], lights: list[dict[str, Any]], where: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.1), dpi=200, sharey=True)
    ax = axes[0]
    for j, p in enumerate(("bump shifting", "control, no CsChrimson")):
        cells = d["protocols"][p]["cells"]
        for i, db in enumerate(DBINS):
            m, lo, hi = share(
                cells.get(db, {})
                .get("push_form_main", {})
                .get("at the site, over readable landings")
            )
            x = i + (j - 0.5) * 0.25
            ax.errorbar(
                x,
                m,
                yerr=[[m - lo], [hi - m]],
                fmt="o",
                ms=4,
                color=HUE[p],
                lw=1,
                capsize=0,
                label=SHORT[p] if i == 0 else None,
            )
            ax.scatter(
                [x + 0.07],
                [share(cells.get(db, {}).get("push_form", {}).get("at the site"))[0]],
                s=14,
                facecolor="none",
                edgecolor=HUE[p],
                lw=0.8,
            )
    ax.set_xticks(range(3))
    ax.set_xticklabels([f"{b}°" for b in DBINS], fontsize=6.5)
    ax.set_ylim(0, 1)
    ax.set_ylabel("share landing at the site", fontsize=7)
    ax.text(
        0.02,
        0.2,
        "filled: over lights with a readable landing, the main reading\n"
        "hollow: over all classed lights, as first run",
        fontsize=5.5,
        color=MUTED,
        transform=ax.transAxes,
    )
    ax.set_title("a. one strength, setting 35, by distance", fontsize=8, color=INK, loc="left")
    ax.legend(fontsize=6, frameon=False, loc="upper left")
    style(ax)
    for ax, p in zip(axes[1:], ("two-site power", "three-site power"), strict=True):
        cells = d["protocols"][p]["cells"]
        sbins = sorted(
            {k.split(" | ")[1] for k in cells if " | " in k},
            key=lambda s: (
                float(s.split()[1] if s.startswith("below") else s.split()[0])
                - (100 if s.startswith("below") else 0)
            ),
        )
        for i, db in enumerate(DBINS):
            pts = [
                share(
                    cells.get(f"{db} | {sb}", {})
                    .get("push_form_main", {})
                    .get("at the site, over readable landings")
                )
                for sb in sbins
            ]
            xs = np.arange(len(sbins)) + (i - 1) * 0.12
            mv = np.array([q[0] for q in pts])
            lov = np.array([q[1] for q in pts])
            hiv = np.array([q[2] for q in pts])
            shade = (0.45, 0.7, 1.0)[i]
            ax.errorbar(
                xs,
                mv,
                yerr=[mv - lov, hiv - mv],
                fmt="-o",
                ms=3.5,
                lw=1,
                color=HUE[p],
                alpha=shade,
                capsize=0,
                label=f"{db}°",
            )
            rd = [
                share(cells.get(f"{db} | {sb}", {}).get("push_form", {}).get("at the site"))[0]
                for sb in sbins
            ]
            ax.plot(
                xs + 0.04,
                rd,
                ls=":",
                marker="o",
                ms=3.5,
                mfc="none",
                lw=0.8,
                color=HUE[p],
                alpha=shade,
            )
        ax.set_xticks(range(len(sbins)))
        ax.set_xticklabels(
            [s.replace(" to below ", " to ").replace(" and above", " and up") for s in sbins],
            fontsize=6,
        )
        ax.set_xlabel("second light's setting", fontsize=7)
        ax.set_title(
            f"{'b' if p.startswith('two') else 'c'}. {p}, by strength and distance",
            fontsize=8,
            color=INK,
            loc="left",
        )
        ax.legend(
            fontsize=6,
            frameon=False,
            title="start to site",
            title_fontsize=6,
            loc="upper right" if p.startswith("two") else "lower right",
        )
        style(ax)
    fig.tight_layout()
    fig.savefig(where / "d273_fig3_push_form.png")
    plt.close(fig)


def fig_landscape(d: dict[str, Any], lights: list[dict[str, Any]], where: Path) -> None:
    fig, axes = plt.subplots(
        1, 5, figsize=(12.0, 3.1), dpi=200, gridspec_kw={"width_ratios": [1, 1, 1, 1, 1.2]}
    )
    for ax, p in zip(axes[:4], PROTS, strict=True):
        cells = d["protocols"][p]["cells"]
        for i, db in enumerate(DBINS):
            ls = cells.get(db, {}).get("landscape", {})
            bottom = 0.0
            for cls in ("returns", "holds", "neither"):
                m = share(ls.get(cls))[0]
                if not np.isfinite(m):
                    continue
                ax.bar(
                    i,
                    m,
                    bottom=bottom,
                    color=CLASS_HUE[cls],
                    width=0.6,
                    edgecolor="white",
                    lw=0.8,
                    label=cls if i == 0 else None,
                )
                if cls == "neither":
                    n_read = ls["neither"]["n"]
                    held = ls["held where it landed, inside neither"] / n_read if n_read else 0
                    ax.bar(
                        i,
                        held,
                        bottom=bottom,
                        color="none",
                        width=0.6,
                        edgecolor=INK,
                        hatch="////",
                        lw=0,
                        label="held where it landed" if i == 0 else None,
                    )
                bottom += m
            bt = share(ls.get("between, not antipodal"))[0]
            ax.scatter(
                [i + 0.38],
                [bt],
                marker="_",
                s=60,
                color=INK,
                lw=1.4,
                label="between at the landing" if i == 0 else None,
            )
        labels = []
        for db in DBINS:
            ls = cells.get(db, {}).get("landscape", {})
            um = ls.get("unmoved lights, the control's case", {}).get("lights", 0)
            labels.append(f"{db}°\nmoved {ls.get('moved lights', 0)}\nunmoved {um}")
        ax.set_xticks(range(3))
        ax.set_xticklabels(labels, fontsize=5.5)
        ax.set_ylim(0, 1)
        ax.set_title(SHORT[p], fontsize=8, color=INK, loc="left")
        style(ax)
    axes[0].set_ylabel("share of moved lights with a readable return", fontsize=7)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(
        h, lab, fontsize=6, frameon=False, loc="lower center", ncol=5, bbox_to_anchor=(0.42, 0.0)
    )
    ax = axes[4]
    for p in PROTS:
        v = np.sort(
            [r["settle_s"] for r in lights if r["protocol"] == p and r["settle_s"] is not None]
        )
        ax.step(
            v, np.arange(1, v.size + 1) / v.size, where="post", color=HUE[p], lw=1.2, label=SHORT[p]
        )
    ax.axvline(2.0, color=MUTED, lw=0.7, ls="--")
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1)
    ax.set_xlabel("time to settle after the light (s)", fontsize=7)
    ax.set_ylabel("share of lights that settle", fontsize=7)
    ax.set_title("frames to settle", fontsize=8, color=INK, loc="left")
    ax.legend(fontsize=5.5, frameon=False, loc="lower right")
    style(ax)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(where / "d273_fig4_landscape.png")
    plt.close(fig)


def moved(r: dict[str, Any]) -> bool:
    if not r["classed"] or not np.isfinite(r["landing_deg"]):
        return False
    if r.get("antipodal"):
        return not (r.get("class_positive_side") == r.get("class_negative_side") == "at the start")
    return r.get("landing_class") != "at the start"


def settled_share(r: dict[str, Any]) -> float:
    """D-260's share at the settled phase. Within 22.5° of 180° the shorter arc's side is
    unstable, so there the share is unsigned, the distance from the start over the distance to
    the site."""
    s = r.get("settled_share")
    if s is None or not np.isfinite(s):
        return float("nan")
    return float(abs(s)) if r.get("antipodal") else float(s)


def fig_settled(lights: list[dict[str, Any]], where: Path) -> None:
    """By Aarushi's ruling after the figures were seen: the settled share of the moved lights per
    protocol and distance bin, the control flies' moved lights beside as the null."""
    pushed = ("bump shifting", "two-site power", "three-site power")
    fig, axes = plt.subplots(3, 3, figsize=(9.0, 6.6), dpi=200, sharex=True)
    edges = np.arange(-1.5, 2.0001, 0.125)
    for i, p in enumerate(pushed):
        for j, db in enumerate(DBINS):
            ax = axes[i, j]
            for prot, face, lab in (
                (p, HUE[p], SHORT[p]),
                ("control, no CsChrimson", "none", "control"),
            ):
                v = np.array(
                    [
                        settled_share(r)
                        for r in lights
                        if r["protocol"] == prot and r["distance_bin"] == db and moved(r)
                    ]
                )
                v = v[np.isfinite(v)]
                if not v.size:
                    continue
                w = np.full(v.size, 1.0 / v.size)
                ax.hist(
                    np.clip(v, edges[0], edges[-1] - 1e-9),
                    bins=edges,
                    weights=w,
                    histtype="stepfilled" if face != "none" else "step",
                    color=HUE[prot] if face != "none" else INK,
                    alpha=0.55 if face != "none" else 1.0,
                    lw=0.9,
                    label=f"{lab}, {v.size}",
                )
            ax.axvline(0, color=MUTED, lw=0.6, ls="--")
            ax.axvline(1, color=MUTED, lw=0.6, ls="--")
            ax.set_xlim(-1.5, 2.0)
            if i == 0:
                ax.set_title(f"start to site {db}°", fontsize=8, color=INK, loc="left")
            if j == 0:
                ax.set_ylabel(f"{SHORT[p]}\nshare of moved lights", fontsize=7)
            if i == 2:
                ax.set_xlabel("settled share: 0 the start, 1 the site", fontsize=7)
            ax.legend(fontsize=5.5, frameon=False, loc="upper left")
            style(ax)
    fig.tight_layout()
    fig.savefig(where / "d273_fig4_settled_share.png")
    plt.close(fig)


def fig_timecourse(d: dict[str, Any], where: Path) -> None:
    """D-273's fourth amendment, after figure 4 was seen: the moved lights' mean share against time
    since the first clean volume, with its 2.5th and 97.5th percentiles over resampled flies, per
    protocol and distance bin, the control flies' moved lights beside. Drawn where at least 5 flies
    have a value, D-266's rule for long lags."""
    tc = d["timecourse_fourth_amendment"]
    pushed = ("bump shifting", "two-site power", "three-site power")
    fig, axes = plt.subplots(3, 3, figsize=(9.6, 6.8), dpi=200, sharey=True)
    for i, p in enumerate(pushed):
        for j, db in enumerate(DBINS):
            ax = axes[i, j]
            for prot, col, lab in (
                (p, HUE[p], SHORT[p]),
                ("control, no CsChrimson", INK, "control"),
            ):
                c = tc.get(prot, {}).get(db)
                if not c:
                    continue
                vs = tc[prot]["volume_s"]
                keep = np.flatnonzero(np.array(c["flies_at_volume"]) >= 5)
                if not keep.size:
                    continue
                k = np.arange(keep.max() + 1)
                x = k * vs
                mean = np.array(c["mean"])[k]
                lo = np.array(c["p2_5"])[k]
                hi = np.array(c["p97_5"])[k]
                if prot == p:
                    ax.fill_between(x, lo, hi, color=col, alpha=0.25, lw=0)
                    ax.plot(x, mean, color=col, lw=1.2, label=f"{lab}, {c['moved_lights']} lights")
                else:
                    ax.plot(x, lo, color=col, lw=0.5, ls=":")
                    ax.plot(x, hi, color=col, lw=0.5, ls=":")
                    ax.plot(
                        x,
                        mean,
                        color=col,
                        lw=1.0,
                        ls="--",
                        label=f"{lab}, {c['moved_lights']} lights",
                    )
            ax.axhline(0, color=MUTED, lw=0.5)
            ax.axhline(1, color=MUTED, lw=0.5)
            ax.set_ylim(-1.0, 1.6)
            if i == 0:
                ax.set_title(f"start to site {db}°", fontsize=8, color=INK, loc="left")
            if j == 0:
                ax.set_ylabel(f"{SHORT[p]}\nmean share, 0 start, 1 site", fontsize=7)
            if i == 2:
                ax.set_xlabel("s since the first clean volume", fontsize=7)
            ax.legend(fontsize=5.5, frameon=False, loc="upper right")
            style(ax)
    fig.tight_layout()
    fig.savefig(where / "d273_fig5_share_against_time.png")
    plt.close(fig)


def main(argv: list[str]) -> int:
    where = Path(argv[1])
    where.mkdir(parents=True, exist_ok=True)
    d = json.loads((OUT / "step4.json").read_text())
    lights = json.loads(gzip.decompress((OUT / "step4_lights.json.gz").read_bytes()))
    flies = {k: v for k, v in json.loads((OUT / "step4_flies.json").read_text()).items()}
    fig_read(d, flies, where)
    fig_landings(lights, where)
    fig_push(d, lights, where)
    fig_settled(lights, where)
    fig_timecourse(d, where)
    print("figures in", where)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
