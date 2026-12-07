"""The paper's figures 1 and 2, mouse and fly together, built from the tables and the committed
engine outputs, with a manifest of every value drawn and its source.

Presentation only: no new analysis and no new number. The values come from
`docs/bio/engine_parameters.md` and the engine pages' committed data,
`reports/engine/mouse_v1_data.json` and `reports/engine/fly_v1_data.json`. The two push strengths
in figure 1a are the figure's own choice, one below and one above the strength that carries the
state over the ridge in the push's window, found on the store's drift, and the manifest says so.

Journal format: double column, 180 mm, sans-serif type at 5 to 7 pt, panel letters bold lower case
at 8 pt, one colour-blind-safe pair for the two held options, one colour for the input channel,
one grey for direct pushes and a neutral surface, readable in greyscale, PDF with vector text and
PNG at 300 dpi.

    uv run python scripts/paper/build_figures.py [OUT_DIR]

Writes `fig1_account` and `fig1_account_lean`, each as PDF and PNG, and `figures_manifest.json`
to OUT_DIR, by default `docs/paper/figures/`. Figure 2 is not drawn yet. The PNGs pass the
repository's 1024 KB file limit, so only the PDFs are committed, and the PNGs' SHA-256 is recorded
in `docs/paper/figure_captions.md` so a rebuild can be checked against the images that were seen.
The PDFs carry no creation date, so they too rebuild byte for byte.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects as pe
from matplotlib.colors import LightSource, to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Rectangle

REPO = Path(__file__).resolve().parents[2]
TABLE = REPO / "docs" / "bio" / "engine_parameters.md"
MOUSE = REPO / "reports" / "engine" / "mouse_v1_data.json"
FLY = REPO / "reports" / "engine" / "fly_v1_data.json"
MM = 1 / 25.4

#: Okabe and Ito's colour-blind-safe set: the two held options, the input channel, and a grey for
#: direct pushes, on a neutral surface. Line styles carry the same roles for greyscale.
LEFT, RIGHT = "#0072B2", "#E69F00"
INPUT = "#009E73"
PUSH = "#6E6E6E"
SURFACE = "#D8D5CD"
INK = "#222222"

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 6, "axes.linewidth": 0.5, "pdf.fonttype": 42, "ps.fonttype": 42,
    "svg.fonttype": "none",
})  # fmt: skip


class Manifest:
    """Every value drawn, with its source."""

    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []

    def add(self, figure: str, name: str, value: Any, source: str) -> Any:
        self.rows.append({"figure": figure, "value_name": name, "value": value, "source": source})
        return value


def load_rows() -> dict[str, Any]:
    """The load list's values, key to value, as the engine reads them."""
    out: dict[str, Any] = {}
    for line in TABLE.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| `([^`]+)` \| `(.+?)` \| ", line)
        if m:
            out[m.group(1)] = json.loads(m.group(2))
    return out


def gate_gain(t: np.ndarray, ratio: float, delay: float) -> np.ndarray:
    """The engine's gate gain through the delay (`trial._pulses`): from 2 / (1 + ratio) at the
    delay's start falling linearly to ratio times that at its end, its mean 1."""
    g0 = 2.0 / (1.0 + ratio)
    out: np.ndarray = g0 + (ratio - 1.0) * g0 * t / delay
    return out


def style_3d(ax: Any) -> None:
    """A light box with a faint grid, as a plotting package draws one, and small ticks."""
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.set_pane_color((0.97, 0.97, 0.96, 1.0))
        a.pane.set_edgecolor((0.72, 0.72, 0.72, 1.0))
        a._axinfo["grid"].update(color=(0.83, 0.83, 0.83, 1.0), linewidth=0.3)
        a._axinfo["tick"].update(inward_factor=0.0, outward_factor=0.25)
        a._axinfo["axisline"]["linewidth"] = 0.5
        a.line.set_linewidth(0.5)
    ax.tick_params(labelsize=5.5, pad=-1.5)


def tinted(rgb_base: np.ndarray, height: np.ndarray) -> np.ndarray:
    """A colour that pales with height: deep where the state rests, near white on the crests."""
    w = 0.06 + 0.84 * np.clip(height, 0.0, 1.0)
    out: np.ndarray = rgb_base * (1.0 - w[..., None]) + w[..., None]
    return out


def halo(artist: Any, width: float = 2.2) -> Any:
    artist.set_path_effects([pe.Stroke(linewidth=width, foreground="white"), pe.Normal()])
    return artist


BOX = dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85)
ENG = "#C9CED6"  # the engine's interval in the results panels


def grab(pattern: str, text: str) -> tuple[float, ...]:
    """The numbers a committed result string gives, by pattern, or a stop."""
    m = re.search(pattern, text)
    if m is None:
        raise ValueError(f"the committed text no longer holds {pattern!r}")
    return tuple(float(x) for x in m.groups())


def box(ax: Any, x: float, y: float, w: float, h: float, text: str = "", *, ec: str = INK,  # noqa: PLR0917
        fc: str = "white", lw: float = 0.6, size: float = 6.0, va: str = "center",
        weight: str = "normal") -> None:  # fmt: skip
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.6", ec=ec, fc=fc, lw=lw, zorder=2
        )
    )
    if text:
        ty = y + h / 2 if va == "center" else y + h - 2.2
        ax.text(
            x + w / 2,
            ty,
            text,
            ha="center",
            va=va,
            fontsize=size,
            zorder=3,
            fontweight=weight,
            linespacing=1.15,
        )


def arrow(ax: Any, p0: tuple[float, float], p1: tuple[float, float], color: str = INK,  # noqa: PLR0917
          lw: float = 0.8, ls: Any = "-", rad: float = 0.0) -> None:  # fmt: skip
    ax.annotate(
        "",
        xy=p1,
        xytext=p0,
        zorder=4,
        arrowprops=dict(
            arrowstyle="-|>",
            color=color,
            lw=lw,
            ls=ls,
            mutation_scale=6,
            shrinkA=0,
            shrinkB=0,
            connectionstyle=f"arc3,rad={rad}",
        ),
    )


def flat(ax: Any, fig: Any) -> float:
    """A drawing area 100 wide, its height in the same units, so circles stay round."""
    bb = ax.get_position()
    w_in, h_in = fig.get_size_inches()
    H = 100.0 * (bb.height * h_in) / (bb.width * w_in)  # noqa: N806
    ax.set_xlim(0, 100)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.set_axis_off()
    return float(H)


NOTE = "#444444"


def mouse_circuit(ax: Any, fig: Any, man: Manifest, rows: dict[str, Any],  # noqa: PLR0917
                  pot: tuple[np.ndarray, np.ndarray], lean: bool = False) -> None:  # fmt: skip
    H = flat(ax, fig)  # noqa: N806
    timing = rows["timing.chen2021"]
    sample = man.add(
        "1a", "sample epoch, s", timing["sample"], "engine_parameters.md, timing.chen2021"
    )
    delay = timing["delay"]
    ratio = rows["gate.ratio"]
    top = H - 2
    ax.text(2, top, "The task", fontsize=6.5, fontweight="bold", va="top")
    total = sample + delay + 0.7

    def xs(t: float) -> float:
        return float(2 + 96 * t / total)

    for t0, t1, label, fc in (
        (0, sample, f"cue\n{sample:g} s", "#E2E5EA"),
        (sample, sample + delay, f"delay: hold the plan\n{delay:g} s", "#F0F1F3"),
        (sample + delay, total, "go:\nlick", "#E2E5EA"),
    ):
        ax.add_patch(Rectangle((xs(t0), top - 27), xs(t1) - xs(t0), 15, fc=fc, ec="white", lw=1.0))
        ax.text(
            (xs(t0) + xs(t1)) / 2,
            top - 19.5,
            label,
            ha="center",
            va="center",
            fontsize=5.5,
            linespacing=1.1,
        )
    if not lean:
        ax.text(
            2,
            top - 31,
            "A cue says which side to lick. The mouse\nmust hold that plan through the "
            "delay,\nthen lick at go.",
            fontsize=5.5,
            va="top",
            color=NOTE,
            linespacing=1.2,
        )
    y0 = top - 58
    ax.text(2, y0, "The model", fontsize=6.5, fontweight="bold", va="top")
    by = y0 - 44  # the row of cue, gate and store
    box(ax, 2, by + 9, 16, 16, "cue")
    box(ax, 23, by, 36, 34, ec=INPUT, lw=0.9)
    ax.text(
        41, by + 31.5, "gate", ha="center", va="top", fontsize=6, color=INPUT, fontweight="bold"
    )
    tg = np.linspace(0, delay, 50)
    gg = gate_gain(tg, ratio, delay)
    gx = 27 + 28 * tg / delay
    gy = by + 6 + 13 * gg / gg.max()
    ax.fill_between(gx, by + 6, gy, color=INPUT, alpha=0.3, lw=0, zorder=3)
    ax.plot(gx, gy, color=INPUT, lw=0.9, zorder=3)
    ax.text(27.5, gy[0] + 0.8, f"×{gg[0]:.2f}", fontsize=5.5, va="bottom", ha="left", zorder=3)  # noqa: RUF001
    ax.text(55, gy[-1] + 0.8, f"×{gg[-1]:.2f}", fontsize=5.5, va="bottom", ha="right", zorder=3)  # noqa: RUF001
    ax.text(27, by + 2, "start", fontsize=5, va="bottom", ha="left", color=NOTE, zorder=3)
    ax.text(55, by + 2, "end", fontsize=5, va="bottom", ha="right", color=NOTE, zorder=3)
    box(ax, 64, by, 34, 34, ec=INK)
    ax.text(81, by + 31.5, "store", ha="center", va="top", fontsize=6, fontweight="bold")
    zz, uu = pot
    sel = (zz > -2.3) & (zz < 2.3)
    ax.plot(
        67 + 28 * (zz[sel] + 2.3) / 4.6,
        by + 5 + 18 * np.clip(uu[sel], 0, 1.0),
        color=INK,
        lw=0.8,
        zorder=3,
    )
    for zc, col in ((rows["store.left"], LEFT), (rows["store.right"], RIGHT)):
        ax.scatter(
            [67 + 28 * (zc + 2.3) / 4.6],
            [by + 5 + 18 * float(np.interp(zc, zz, uu)) + 1.6],
            s=10,
            color=col,
            zorder=4,
            edgecolor="white",
            linewidth=0.4,
        )
    arrow(ax, (18, by + 17), (23, by + 17))
    arrow(ax, (59, by + 17), (64, by + 17), color=INPUT)
    ax.text(84, by + 49, "light", fontsize=5.5, color=PUSH, ha="center", va="bottom")
    arrow(ax, (84, by + 48), (84, by + 34), color=PUSH, lw=1.3)
    ax.text(86.5, by + 41, "direct,\nno gate", fontsize=5, color=PUSH, ha="left", va="center")
    cy = by - 30
    box(ax, 56, cy, 42, 22, "comparator:\nwhich side of the\nridge at go", size=5.5)
    arrow(ax, (81, by), (81, cy + 22))
    box(ax, 2, cy + 12, 24, 10, "lick left", ec=LEFT, lw=1.1, size=5.5)
    box(ax, 2, cy, 24, 10, "lick right", ec=RIGHT, lw=1.1, size=5.5)
    arrow(ax, (56, cy + 15), (26, cy + 17))
    arrow(ax, (56, cy + 7), (26, cy + 5))
    if not lean:
        ax.text(
            2,
            cy - 5,
            f"Later inputs reach the plan only through the\ngate, whose gain falls from "
            f"×{gg[0]:.2f} to ×{gg[-1]:.2f}.\nThe same input moves the plan ten times less\nat the "  # noqa: RUF001
            "end of the delay than at its start.",
            fontsize=5.5,
            va="top",
            color=NOTE,
            linespacing=1.2,
        )


def fly_circuit(ax: Any, fig: Any, man: Manifest, rows: dict[str, Any], lean: bool = False  # noqa: PLR0915
                ) -> None:  # fmt: skip
    H = flat(ax, fig)  # noqa: N806
    gate = man.add("1d", "the compass-to-goal gain, derived", rows["fly.gate"]["gain"],
                   "engine_parameters.md, fly.gate")  # fmt: skip
    data = json.loads(FLY.read_text(encoding="utf-8"))
    jp = {r[0]: r for p in data["presets"] if p["name"] == "maimon_jumps" for r in p["readings"]}
    c_move = man.add("1d", "the compass's movement on a 90° bar jump, degrees, flies",
                     float(jp["compass, movement in the jump's direction, median"][2]),
                     "fly_v1_data.json, maimon_jumps, measured")  # fmt: skip
    g_move = man.add("1d", "the goal's movement on a 90° bar jump, degrees, flies",
                     float(jp["goal, movement in the jump's direction, median"][2]),
                     "fly_v1_data.json, maimon_jumps, measured")  # fmt: skip
    top = H - 2
    ax.text(2, top, "The task", fontsize=6.5, fontweight="bold", va="top")
    cx, cy, r = 16, top - 24, 12
    ax.add_patch(Circle((cx, cy), r, fc="#F0F1F3", ec="#9A9A9A", lw=0.6))
    ab = np.radians(20)
    ax.add_patch(
        Rectangle(
            (cx + r * np.cos(ab) - 1.8, cy + r * np.sin(ab) - 2.6),
            3.6,
            5.2,
            angle=0,
            fc=INPUT,
            ec="white",
            lw=0.4,
            zorder=3,
        )
    )
    ax.text(
        cx + r * np.cos(ab) + 2.5,
        cy + r * np.sin(ab) - 3.5,
        "bar",
        fontsize=5.5,
        ha="left",
        va="top",
    )
    ax.add_patch(Circle((cx, cy - 1.5), 4.5, fc="#DADDE2", ec="none", zorder=2))
    for s_ in (-1, 1):
        ax.add_patch(
            Ellipse(
                (cx + s_ * 2.6, cy + 0.2),
                2.2,
                5.6,
                angle=s_ * 22,
                fc="#C3C8CF",
                ec="none",
                zorder=3,
            )
        )
    ax.add_patch(Ellipse((cx, cy), 3.0, 6.4, fc="#4A4A4A", ec="none", zorder=4))
    ax.add_patch(Circle((cx, cy + 3.9), 1.4, fc="#2A2A2A", ec="none", zorder=4))
    arrow(ax, (cx, cy + 5.6), (cx, cy + 12.5), color=INK, lw=0.8)
    ax.text(cx + 1.5, cy + 12.5, "heading", fontsize=5.5, ha="left", va="bottom")
    ga = np.radians(125)
    ax.plot(
        [cx, cx + 10.5 * np.cos(ga)],
        [cy, cy + 10.5 * np.sin(ga)],
        color=LEFT,
        lw=1.1,
        ls=(0, (2, 1.2)),
        zorder=3,
    )
    ax.text(
        cx + 11 * np.cos(ga) - 1,
        cy + 11 * np.sin(ga),
        "goal",
        fontsize=5.5,
        ha="right",
        va="center",
    )
    if not lean:
        ax.text(
            42,
            cy + 10,
            "A fly walks on a ball in a\nring of light, a bar its\nlandmark. It "
            "keeps a goal\ndirection and turns toward\nit, for minutes.",
            fontsize=5.5,
            va="top",
            color=NOTE,
            linespacing=1.2,
        )
    y0 = cy - r - 6
    ax.text(2, y0, "The model", fontsize=6.5, fontweight="bold", va="top")

    def ring(x: float, y: float, label: str, sub: str, bump: float, col: str) -> None:  # noqa: PLR0917
        box(ax, x, y, 38, 22, ec=INK)
        ax.add_patch(Circle((x + 8, y + 11), 5.4, fc="none", ec="#8E8A82", lw=2.2, zorder=3))
        ax.scatter(
            [x + 8 + 5.4 * np.cos(bump)],
            [y + 11 + 5.4 * np.sin(bump)],
            s=12,
            color=col,
            zorder=4,
            edgecolor="white",
            linewidth=0.4,
        )
        ax.text(x + 15.5, y + 12.5, label, fontsize=5.8, fontweight="bold", va="bottom", ha="left")
        ax.text(x + 15.5, y + 11, sub, fontsize=5, va="top", ha="left", color=NOTE, linespacing=1.1)

    ry = y0 - 34
    box(ax, 2, ry + 4, 13, 14, "bar", size=5.5, ec=INPUT)
    ring(18, ry, "compass", "the heading", 1.2, "#555555")
    box(ax, 61, ry + 3, 18, 16, ec=INPUT, lw=0.9)
    ax.text(
        70, ry + 14.5, "gate", ha="center", va="center", fontsize=6, color=INPUT, fontweight="bold"
    )
    ax.text(70, ry + 7.5, f"×{gate:.2f}", ha="center", va="center", fontsize=5.5)  # noqa: RUF001
    arrow(ax, (15, ry + 11), (18, ry + 11), color=INPUT)
    arrow(ax, (56, ry + 11), (61, ry + 11))
    gy = ry - 32
    ring(60, gy, "goal", "the held\ngoal", 2.2, LEFT)
    arrow(ax, (70, ry + 3), (70, gy + 22), color=INPUT)
    ax.text(
        93,
        ry + 21,
        "light,\ndirect",
        fontsize=5.2,
        color=PUSH,
        ha="center",
        va="bottom",
        linespacing=1.05,
    )
    arrow(ax, (93, ry + 20), (93, gy + 22), color=PUSH, lw=1.3)
    box(ax, 2, gy, 53, 22, "comparator:\nturns the fly by\nK sin(goal − heading)", size=5.2)  # noqa: RUF001
    arrow(ax, (60, gy + 11), (55, gy + 11))
    arrow(ax, (24, gy + 22), (31, ry), ls=(0, (2, 1.4)))
    ax.text(29, gy + 26.5, "turning", fontsize=5, color=NOTE, ha="left", va="center")
    if not lean:
        ax.text(
            2,
            gy - 5,
            f"The bar reaches the goal only through the gate.\nOn a 90° bar jump the flies' "
            f"compass moves\n{c_move:g}° and their goal only {g_move:g}°. "
            "A light on the\ngoal ring pushes the goal directly.",
            fontsize=5.5,
            va="top",
            color=NOTE,
            linespacing=1.2,
        )


def mouse_landscape(fig: Any, rect: list[float], man: Manifest, rows: dict[str, Any],  # noqa: PLR0915
                    lean: bool = False) -> None:  # fmt: skip
    data = json.loads(MOUSE.read_text(encoding="utf-8"))
    store = data["store"]
    z = np.asarray(store["z"], dtype=float)
    pot = np.asarray(store["potential"], dtype=float)
    left = man.add(
        "1b", "left stable point", rows["store.left"], "engine_parameters.md, store.left"
    )
    ridge = man.add("1b", "the hill", rows["store.ridge"], "engine_parameters.md, store.ridge")
    man.add("1b", "right stable point", rows["store.right"], "engine_parameters.md, store.right")
    delay = man.add(
        "1b", "delay, s", rows["timing.chen2021"]["delay"], "engine_parameters.md, timing.chen2021"
    )
    man.add("1b", "the store's potential", "801 points", "mouse_v1_data.json, store, at its commit")
    light = rows["light.chen2021"]
    man.add(
        "1b",
        "Chen's light, onset, full and ramp, s",
        [light["onset"], light["full"], light["ramp"]],
        "engine_parameters.md, light.chen2021",
    )
    preset = next(p for p in data["presets"] if p["name"] == "chen_two_sided")
    runs = [
        (np.asarray(s["times"], dtype=float), np.asarray(p_, dtype=float))
        for s in preset["samples"]
        for p_ in s["paths"]
    ]
    man.add(
        "1b", "engine runs drawn", len(runs), "mouse_v1_data.json, presets, chen_two_sided, samples"
    )
    on = man.add(
        "1b",
        "engine runs ending past the ridge, light on, %",
        round(100 * preset["engine"]["light on"]["value"], 1),
        "mouse_v1_data.json, chen_two_sided",
    )
    off = man.add(
        "1b",
        "engine runs ending past the ridge, light off, %",
        round(100 * preset["engine"]["light off"]["value"], 1),
        "mouse_v1_data.json, chen_two_sided",
    )

    ax = fig.add_axes(rect, projection="3d", computed_zorder=False)
    ax.set_facecolor((1, 1, 1, 0))
    style_3d(ax)
    zlo, zhi = -2.8, 2.8
    Zg, Tg = np.meshgrid(np.linspace(zlo, zhi, 113), np.linspace(0.0, delay, 35))  # noqa: N806
    Ug = np.interp(Zg, z, pot)  # noqa: N806
    top = 1.6
    side = 1.0 / (1.0 + np.exp(-(Zg - ridge) / 0.12))
    base = (1 - side)[..., None] * np.array(to_rgb(LEFT)) + side[..., None] * np.array(
        to_rgb(RIGHT)
    )
    ls = LightSource(azdeg=300, altdeg=50)
    ax.plot_surface(
        Zg,
        Tg,
        np.minimum(Ug, top),
        facecolors=tinted(base, Ug / top),
        shade=True,
        lightsource=ls,
        rcount=35,
        ccount=57,
        edgecolor=(0.15, 0.15, 0.15, 0.25),
        linewidth=0.15,
        antialiased=True,
        zorder=1,
    )
    lift = 0.025
    halo(
        ax.plot(
            [ridge, ridge],
            [0.0, delay],
            [float(np.interp(ridge, z, pot)) + lift] * 2,
            color=INK,
            lw=0.6,
            ls=(0, (1, 1.2)),
            zorder=4,
        )[0],
        1.6,
    )
    crossed = {"left": 0, "right": 0}
    for s_ in preset["samples"]:
        start_right = s_["side"] == "right"
        for p_ in s_["paths"]:
            tt, zz = np.asarray(s_["times"], dtype=float), np.asarray(p_, dtype=float)
            zc = np.clip(zz, zlo, zhi)
            uu = np.minimum(np.interp(zc, z, pot), top) + lift
            ends_right = bool(zz[-1] > ridge)
            crossed[s_["side"]] += ends_right != start_right
            col = RIGHT if ends_right else LEFT
            ax.plot(zc, tt, uu, color=col, lw=0.45, alpha=0.9, zorder=5)
            ax.scatter(
                [zc[-1]],
                [tt[-1]],
                [uu[-1]],
                s=6,
                color=col,
                depthshade=False,
                zorder=6,
                edgecolor=INK,
                linewidths=0.3,
            )
    man.add(
        "1b",
        "drawn runs that crossed, cued left and cued right",
        [crossed["left"], crossed["right"]],
        "counted on the drawn runs",
    )
    # the light's window along the time axis
    t_on, t_full = light["onset"], light["onset"] + light["full"]
    ax.plot(
        [zhi, zhi], [t_on, t_full], [0.0, 0.0], color=PUSH, lw=3.2, solid_capstyle="butt", zorder=3
    )
    ax.plot(
        [zhi, zhi],
        [t_full, t_full + light["ramp"]],
        [0.0, 0.0],
        color=PUSH,
        lw=3.2,
        alpha=0.4,
        solid_capstyle="butt",
        zorder=3,
    )
    ax.text(
        left,
        delay * 1.06,
        0.62,
        "lick left",
        fontsize=6,
        ha="center",
        fontweight="bold",
        zorder=10,
        bbox=BOX,
    )
    ax.text(
        rows["store.right"],
        delay * 1.06,
        0.42,
        "lick right",
        fontsize=6,
        ha="center",
        fontweight="bold",
        zorder=10,
        bbox=BOX,
    )
    ax.text(
        ridge,
        -0.06 * delay,
        float(np.interp(ridge, z, pot)) + 0.12,
        "ridge",
        fontsize=6,
        ha="center",
        zorder=10,
        bbox=BOX,
    )
    ax.set_xlim(zlo, zhi)
    ax.set_ylim(0.0, delay)
    ax.set_zlim(0.0, top)
    ax.set_xticks([-2, -1, 0, 1, 2])
    ax.set_yticks([0.0, 0.5, 1.0, 1.5])
    ax.set_zticks([0.0, 0.5, 1.0, 1.5])
    ax.set_xlabel("the plan, left to right", fontsize=6, labelpad=-7)
    ax.set_ylabel("time in the delay (s)", fontsize=6, labelpad=-7)
    ax.set_zlabel("energy", fontsize=6, labelpad=-9)
    ax.view_init(elev=30, azim=-60)
    ax.set_box_aspect((1.6, 1.3, 0.62), zoom=0.92)
    leg = [
        Line2D([], [], color=LEFT, lw=1.0),
        Line2D([], [], color=RIGHT, lw=1.0),
        Line2D([], [], color=PUSH, lw=3),
    ]
    ax.legend(
        leg,
        [
            "a run ending in the left valley",
            "a run ending in the right valley",
            "the light on both sides of ALM",
        ],
        loc="upper left",
        bbox_to_anchor=(0.04, 0.97),
        fontsize=5.5,
        frameon=False,
        handlelength=1.8,
        borderaxespad=0.2,
        labelspacing=0.3,
    )
    n_side = len(preset["samples"][0]["paths"])
    if not lean:
        ax.text2D(
            0.99,
            0.97,
            f"The engine under Chen's light,\n{n_side} runs cued each way. Drawn runs\n"
            f"crossing: {crossed['left']} cued left, {crossed['right']} cued right.\n"
            f"Over 4,000 runs {on:.1f}% end on the wrong\nside, {off:.1f}% without the light.",
            transform=ax.transAxes,
            fontsize=5.5,
            ha="right",
            va="top",
            linespacing=1.2,
        )


def fly_landscape(fig: Any, rect: list[float], man: Manifest, rows: dict[str, Any],
                  lean: bool = False) -> None:  # fmt: skip
    data = json.loads(FLY.read_text(encoding="utf-8"))
    st = rows["fly.goal.stiffness"]
    k = man.add("1e", "goal valley stiffness, per s, the interval's middle",
                round((st["low"] + st["high"]) / 2, 4),
                "engine_parameters.md, fly.goal.stiffness")  # fmt: skip
    width = man.add("1e", "goal valley width, degrees", rows["fly.goal.width"],
                    "engine_parameters.md, fly.goal.width")  # fmt: skip
    preset = next(p for p in data["presets"] if p["name"] == "maimon_light")
    s = preset["sample"]
    lt = s["lights"][0]
    site = man.add(
        "1e",
        "the light's site, degrees from the goal",
        lt["site"],
        "fly_v1_data.json, maimon_light, sample",
    )
    t_on = man.add("1e", "the light on, s", lt["on"], "the same")
    t_off = man.add("1e", "the light off, s", lt["off"], "the same")
    tt = np.asarray(s["times"], dtype=float)
    goals = np.asarray(s["goal"], dtype=float)
    valleys = np.asarray(s["valley"], dtype=float)
    man.add(
        "1e", "engine runs drawn", int(goals.shape[0]), "fly_v1_data.json, maimon_light, sample"
    )
    t_end = float(tt[-1])

    ax = fig.add_axes(rect, projection="3d", computed_zorder=False)
    ax.set_facecolor((1, 1, 1, 0))
    style_3d(ax)
    A, Tg = np.meshgrid(np.linspace(-180, 180, 145), np.linspace(0.0, t_end, 35))  # noqa: N806
    U = 0.5 * k * np.minimum(np.abs(A), width) ** 2  # noqa: N806
    U = U / U.max()  # noqa: N806
    ls = LightSource(azdeg=300, altdeg=50)
    base = np.broadcast_to(np.array(to_rgb(LEFT)), (*U.shape, 3))
    ax.plot_surface(
        A,
        Tg,
        U,
        facecolors=tinted(base, U),
        shade=True,
        lightsource=ls,
        rcount=35,
        ccount=73,
        edgecolor=(0.15, 0.15, 0.15, 0.25),
        linewidth=0.15,
        antialiased=True,
        zorder=1,
    )

    def h(a: Any) -> Any:
        return 0.5 * k * np.minimum(np.abs(a), width) ** 2 / (0.5 * k * width**2)

    lift = 0.02
    # the light: a grey band at its site through its window
    tl = np.linspace(t_on, t_off, 30)
    ax.plot(
        np.full_like(tl, site),
        tl,
        np.full_like(tl, float(h(site)) + lift),
        color=PUSH,
        lw=4.0,
        alpha=0.85,
        solid_capstyle="butt",
        zorder=3,
    )
    ax.text(
        site + 8,
        0.5 * (t_on + t_off),
        float(h(site)) + 0.12,
        f"light at {site:.0f}°",
        fontsize=5.5,
        ha="left",
        zorder=10,
        bbox=BOX,
    )
    for g, v in zip(goals, valleys, strict=True):
        vw = (v + 180.0) % 360.0 - 180.0
        halo(
            ax.plot(vw, tt, h(vw) + lift, color="#00395C", lw=0.9, ls=(0, (1.2, 1.0)), zorder=4)[0],
            2.0,
        )
        a = (g + 180.0) % 360.0 - 180.0
        ax.plot(a, tt, h(a) + lift, color=INK, lw=0.6, zorder=5)
        ax.scatter(
            [a[-1]],
            [tt[-1]],
            [h(a[-1]) + lift],
            s=8,
            color=INK,
            depthshade=False,
            zorder=6,
            edgecolor="white",
            linewidths=0.4,
        )
    ax.text(0, -0.08 * t_end, 0.12, "goal", fontsize=6, ha="center", zorder=10, bbox=BOX)
    ax.set_xlim(-180, 180)
    ax.set_ylim(0.0, t_end)
    ax.set_zlim(0.0, 1.0)
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.set_zticks([])
    ax.set_xlabel("around the ring, degrees from the goal", fontsize=6, labelpad=-7)
    ax.set_ylabel("time (s)", fontsize=6, labelpad=-7)
    ax.set_zlabel("energy", fontsize=6, labelpad=-12)
    ax.view_init(elev=30, azim=-60)
    ax.set_box_aspect((1.6, 1.3, 0.62), zoom=0.92)
    leg = [
        Line2D([], [], color=INK, lw=0.8),
        Line2D([], [], color="#00395C", lw=0.9, ls=(0, (1.2, 1.0))),
        Line2D([], [], color=PUSH, lw=3, alpha=0.85),
    ]
    ax.legend(
        leg,
        [
            f"the goal bump, {goals.shape[0]} engine runs",
            "the valley's centre in each run",
            f"light on the goal ring, {t_on:g} to {t_off:g} s",
        ],
        loc="upper left",
        bbox_to_anchor=(0.04, 0.97),
        fontsize=5.5,
        frameon=False,
        handlelength=1.8,
        borderaxespad=0.2,
        labelspacing=0.3,
    )
    if not lean:
        ax.text2D(
            0.99,
            0.97,
            "The goal ring cut open at its crest\nand laid flat. One bump returns to\n"
            "the old goal. In two runs a goal\nchange moves the valley itself.",
            transform=ax.transAxes,
            fontsize=5.5,
            ha="right",
            va="top",
        )


def forest(ax: Any, rows: list[dict[str, Any]], xlim: tuple[float, float], ticks: list[float],
           xlabel: str) -> None:  # fmt: skip
    n = len(rows)
    for i, r in enumerate(rows):
        y = n - 1 - i
        e = r["engine"]
        ax.add_patch(Rectangle((e[1], y - 0.22), e[2] - e[1], 0.44, fc=ENG, ec="none", zorder=1))
        ax.plot([e[0], e[0]], [y - 0.22, y + 0.22], color="#5A6270", lw=0.9, zorder=2)
        o = r["animal"]
        if len(o) == 3:
            ax.plot([o[1], o[2]], [y, y], color=INK, lw=0.7, zorder=3)
        ax.scatter([o[0]], [y], s=13, color=INK, zorder=4, edgecolor="white", linewidths=0.5)
        ax.text(
            xlim[1] + 0.02 * (xlim[1] - xlim[0]),
            y,
            r["verdict"],
            fontsize=5.5,
            va="center",
            ha="left",
            fontweight="bold" if r["verdict"].startswith("hit") else "normal",
            color=INK,
        )
    ax.set_yticks(range(n))
    ax.set_yticklabels([r["label"] for r in rows][::-1], fontsize=5.5)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(*xlim)
    ax.set_xticks(ticks)
    ax.tick_params(axis="x", labelsize=5.5, length=2, pad=1, width=0.5)
    ax.tick_params(axis="y", length=0, pad=2)
    for sp in ("left", "right", "top"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_linewidth(0.5)
    ax.set_xlabel(xlabel, fontsize=5.5, labelpad=1.5)
    ax.grid(axis="x", color="#E6E6E6", lw=0.4, zorder=0)


def results_key(fig: Any, x: float, y: float, animal: str, title: str) -> None:
    ax = fig.add_axes([x, y, 0.25, 0.05])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 20)
    ax.set_axis_off()
    ax.text(0, 19, title, fontsize=6.5, fontweight="bold", va="top")
    ax.add_patch(Rectangle((0, 7.2), 7, 3.6, fc=ENG, ec="none"))
    ax.plot([3.5, 3.5], [7.2, 10.8], color="#5A6270", lw=0.9)
    ax.text(9, 9, "the engine's prediction and its interval", fontsize=5.5, va="center")
    ax.plot([0.5, 6.5], [3, 3], color=INK, lw=0.7)
    ax.scatter([3.5], [3], s=13, color=INK, edgecolor="white", linewidths=0.5, zorder=3)
    ax.text(9, 3, f"the {animal}, with an interval where one was read", fontsize=5.5, va="center")


def mouse_results(fig: Any, rect: list[float], note_at: tuple[float, float], man: Manifest,
                  lean: bool = False) -> None:  # fmt: skip
    """The prediction table's rows as the engine now stands, after D-253: row 4 at the behavioural
    sigma and the measured lapses, row 6 registered after it. Row 1 is a calibration since D-253
    and is not drawn."""
    data = json.loads(MOUSE.read_text(encoding="utf-8"))
    P = {p["row"]: p for p in data["predictions"]}  # noqa: N806
    D = {r["row"]: r for r in data["predictions_d253"]}  # noqa: N806
    after4 = D["4"]
    if not after4["after_read"].startswith("a miss") or "calibration" not in D["1"]["before"]:
        raise ValueError("the D-253 readings of rows 1 and 4 no longer say what the figure draws")
    e4 = grab(r"(\S+)% \((\S+) to (\S+)\)", after4["after"])
    o4 = grab(r"observed (\S+)% \((\S+) to (\S+)\)", P["4"]["result"])
    rows = [dict(label="no light, Chen 2021", engine=e4, animal=o4, verdict="miss")]
    man.add(
        "1c",
        "row 4 after D-253, engine and mice, %",
        [e4, o4],
        "mouse_v1_data.json, predictions_d253 row 4, and predictions row 4's observed share",
    )
    pred, obs = P["6"]["result"].split("Observed on the score half")
    hits = 0
    for site in ("both ALM", "left ALM", "right ALM"):
        a_ = grab(site + r" (\S+)% \((\S+) to (\S+)\) and (\S+)% \((\S+) to (\S+)\)", pred)
        b_ = grab(site + r" (\S+)% and (\S+)%", obs)
        for j, side in ((0, "right"), (1, "left")):
            e = a_[3 * j : 3 * j + 3]
            hit = e[1] <= b_[j] <= e[2]
            hits += hit
            rows.append(
                dict(
                    label=f"late light, {site}, {side} cue",
                    engine=e,
                    animal=(b_[j],),
                    verdict="hit" if hit else "miss",
                )
            )
            man.add(
                "1c",
                f"row 6, {site}, {side}-instructed, engine and mice, %",
                [e, b_[j]],
                "mouse_v1_data.json, predictions, row 6",
            )
    if hits != 1 or not P["6"]["verdict"].startswith("1 hit of 6"):
        raise ValueError("row 6's hits no longer match its verdict")
    ax = fig.add_axes(rect)
    forest(ax, rows, (8, 34), [10, 15, 20, 25, 30], "wrong licks, % of trials")
    if not lean:
        fig.text(
            *note_at,
            "Undisturbed errors were a hit as registered, and a\n"
            "miss once D-253 set the engine's noise and lapses.\n"
            "The late light was registered after D-253. The rise\n"
            "of errors with delay has been a calibration since\n"
            "D-253 and is not drawn.",
            fontsize=5,
            color=NOTE,
            va="top",
            linespacing=1.2,
        )


def fly_results(fig: Any, rect: list[float], rect2: list[float], man: Manifest) -> None:
    data = json.loads(FLY.read_text(encoding="utf-8"))
    pre = {p["name"]: {r[0]: r for r in p["readings"]} for p in data["presets"]}
    FP = {p["row"]: p for p in data["predictions"]}  # noqa: N806
    lt = pre["maimon_light"]

    def span(txt: str) -> tuple[float, float, float]:
        lo = grab(r"low (\S+) \((\S+) to (\S+)\)", txt)
        hi = grab(r"high (\S+) \((\S+) to (\S+)\)", txt)
        return ((lo[0] + hi[0]) / 2, min(lo[1], hi[1]), max(lo[2], hi[2]))

    land_e, land_o = (
        span(lt["landing share"][1]),
        grab(r"(\S+) \((\S+) to (\S+)\)", lt["landing share"][2]),
    )
    ret_e, ret_o = span(lt["returns"][1]), grab(r"(\S+) \((\S+) to (\S+)\)", lt["returns"][2])
    jp = pre["maimon_jumps"]
    tgt = FP["fly 4"]["target"]
    mov_e = grab(r"(\S+) \((\S+) to (\S+)\)", jp["goal, moved"][1])
    sham_e = grab(r"(\S+) \((\S+) to (\S+)\)", jp["goal, moved at sham onsets"][1])
    mov_o = tuple(
        v / 100 for v in grab(r"moved on (\S+)% \((\S+)% to (\S+)%\) of readable jumps", tgt)
    )
    sham_o = tuple(v / 100 for v in grab(r"and (\S+)% \((\S+)% to (\S+)%\) of sham onsets", tgt))
    rows = [
        dict(
            label="light: landing, share of the way", engine=land_e, animal=land_o, verdict="fitted"
        ),
        dict(label="light: goal returns after", engine=ret_e, animal=ret_o, verdict="miss*"),
        dict(label="bar jump: goal moves", engine=mov_e, animal=mov_o, verdict="miss"),
        dict(label="no jump: goal moves anyway", engine=sham_e, animal=sham_o, verdict="miss"),
    ]
    for r in rows:
        man.add(
            "1f",
            f"{r['label']}, engine and flies",
            [r["engine"], r["animal"]],
            "fly_v1_data.json, maimon_light, maimon_jumps, and predictions fly 4",
        )
    ax = fig.add_axes(rect)
    forest(ax, rows, (0.3, 1.0), [0.4, 0.6, 0.8, 1.0], "share")
    r3 = FP["fly 3"]["result"]
    sg_e = grab(r"signed (\S+)° at 148° from the falloff row, (\S+)° to (\S+)° across", r3)
    sg_o = grab(r"signed outside (\S+)° \((\S+) to (\S+) over", r3)
    ab_e = grab(r"unsigned the engine's own (\S+)° \((\S+) to (\S+)\)", r3)
    ab_o = grab(r"the absolute (\S+)° \((\S+) to (\S+)\)", r3)
    rows2 = [
        dict(label="map change outside, signed", engine=sg_e, animal=sg_o, verdict="hit, weak"),
        dict(label="map change outside, size", engine=ab_e, animal=ab_o, verdict="miss"),
    ]
    for r in rows2:
        man.add(
            "1f",
            f"{r['label']}, engine and flies, degrees",
            [r["engine"], r["animal"]],
            "fly_v1_data.json, predictions, fly 3",
        )
    ax2 = fig.add_axes(rect2)
    forest(ax2, rows2, (-30, 80), [-25, 0, 25, 50, 75], "degrees")


def figure1(out: Path, man: Manifest, lean: bool = False) -> None:
    """Figure 1 with its explanatory text, or lean: the same drawing, the captions carrying it."""
    rows = load_rows()
    data = json.loads(MOUSE.read_text(encoding="utf-8"))
    pot = (
        np.asarray(data["store"]["z"], dtype=float),
        np.asarray(data["store"]["potential"], dtype=float),
    )
    fig = plt.figure(figsize=(180 * MM, 168 * MM))
    # the mouse, top row
    mouse_landscape(fig, [0.225, 0.515, 0.49, 0.47], man, rows, lean)
    mouse_circuit(fig.add_axes((0.03, 0.52, 0.215, 0.455)), fig, man, rows, pot, lean)
    results_key(fig, 0.735, 0.925, "mice", "The engine against the mice")
    mouse_results(fig, [0.865, 0.64, 0.072, 0.27], (0.74, 0.6), man, lean)
    # the fly, bottom row
    fly_landscape(fig, [0.225, 0.015, 0.49, 0.47], man, rows, lean)
    fly_circuit(fig.add_axes((0.03, 0.02, 0.215, 0.455)), fig, man, rows, lean)
    results_key(fig, 0.735, 0.425, "flies", "The engine against the flies")
    fly_results(fig, [0.865, 0.2, 0.072, 0.2], [0.865, 0.065, 0.072, 0.07], man)
    fig.text(
        0.735,
        0.012,
        "* reported beside the engine, not a registered test",
        fontsize=5,
        color=NOTE,
        ha="left",
    )
    for x, y, letter in (
        (0.005, 0.985, "a"),
        (0.235, 0.985, "b"),
        (0.72, 0.985, "c"),
        (0.005, 0.485, "d"),
        (0.235, 0.485, "e"),
        (0.72, 0.485, "f"),
    ):
        fig.text(x, y, letter, fontsize=8, fontweight="bold", va="top")
    fig.text(
        0.008,
        0.75,
        "mouse",
        rotation=90,
        fontsize=7,
        fontweight="bold",
        va="center",
        color="#666666",
    )
    fig.text(
        0.008, 0.25, "fly", rotation=90, fontsize=7, fontweight="bold", va="center", color="#666666"
    )
    fig.add_artist(Line2D([0.02, 0.98], [0.5, 0.5], color="#DDDDDD", lw=0.6))
    stem = "fig1_account_lean" if lean else "fig1_account"
    fig.savefig(out / f"{stem}.pdf", metadata={"CreationDate": None})
    fig.savefig(out / f"{stem}.png", dpi=300)
    plt.close(fig)


def main(argv: list[str]) -> int:
    out = Path(argv[1]) if len(argv) > 1 else REPO / "docs" / "paper" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    man = Manifest()
    figure1(out, man)
    lean = Manifest()
    figure1(out, lean, lean=True)
    if lean.rows != man.rows:
        raise ValueError("the lean figure 1 draws other values than the full one")
    (out / "figures_manifest.json").write_text(
        json.dumps(man.rows, indent=1) + "\n", encoding="utf-8"
    )
    print(f"{len(man.rows)} values drawn, written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
