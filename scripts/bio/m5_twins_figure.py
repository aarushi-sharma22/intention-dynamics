"""M5's twins in one figure, for Aarushi's look before the tag.

Top row: E against the lag in each regime for M1, M3's two conditions and the mouse, the fly's
primary lag marked, each fly curve ending at the longest lag where every fly keeps 50 pairs. Bottom
row: the fly's kurtosis at its primary lag in each regime, and the mouse's E and kurtosis against
the switching rate, beside its free and valley twins.

    uv run python scripts/bio/m5_twins_figure.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib as mpl
import matplotlib.ticker

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
DIR = REPO / "reports" / "bio" / "m5_twins"
COL = {"free": "#5B5B66", "valley": "#0072B2", "drift": "#D55E00", "jumps": "#009E73"}
LS = {"free": "-", "valley": "-", "drift": "--", "jumps": ":"}
FLY = (
    ("m1", "M1  Kim 2017, bar, 5 s stretches"),
    ("m3_janelia", "M3  Kim 2019, Janelia scenes"),
    ("m3_unreliable", "M3  Kim 2019, scenes not reliable"),
)
INK, MUTED, RULE = "#222222", "#6B6B76", "#C9C9D1"
mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 7,
    "axes.linewidth": 0.6, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
})  # fmt: skip


def guides(ax: plt.Axes) -> None:
    ax.axhline(1.0, color=RULE, lw=0.7, zorder=0)
    ax.axhline(0.8, color=RULE, lw=0.6, ls=(0, (2, 2)), zorder=0)


def fly_panel(ax: plt.Axes, r: dict[str, Any], title: str) -> None:
    lag = np.array(r["lag_s"])
    keep = np.array(r["regimes"]["valley"]["least_pairs_median"]) >= 50
    sel = (lag >= 5 * r["params"]["dt"] - 1e-9) & keep
    for g in ("free", "valley", "drift", "jumps"):
        e = np.array(r["regimes"][g]["e_median"])
        q = np.array(r["regimes"][g]["e_q05_q95"])
        ax.fill_between(lag[sel], q[0][sel], q[1][sel], color=COL[g], alpha=0.13, lw=0)
        ax.plot(lag[sel], e[sel], color=COL[g], ls=LS[g], lw=1.3, label=g)
    p = r["primary_lag_s"]
    ax.axvline(p, color=MUTED, lw=0.6, ls=(0, (3, 2)))
    ax.text(p, 0.27, f" primary lag {p:.2f} s", fontsize=6, color=MUTED, va="bottom")
    guides(ax)
    ax.set_xlim(0, lag[sel][-1] * 1.02)
    ax.set_ylim(0.2, 2.4)
    ax.set_xlabel("lag (s)")
    ax.set_title(title, fontsize=7, loc="left", color=INK)


def mouse_panel(ax: plt.Axes, m: dict[str, Any]) -> None:
    lag = np.array(m["lag_s"])
    sel = lag >= 0.25 - 1e-9
    conds = (
        ("free 0", "free", "free"),
        ("valley 0", "valley", "valley, 0.28 per s"),
        ("drift 2", "drift", "drift, 2 per s"),
        ("jumps 2", "jumps", "jumps, 2 per s"),
    )
    for cond, g, lab in conds:
        ax.plot(lag[sel], np.array(m["conds"][cond]["e_median"])[sel], color=COL[g], ls=LS[g],
                lw=1.3, label=lab)  # fmt: skip
    guides(ax)
    ax.set_xlim(0, 1.2)
    ax.set_ylim(0.2, 2.4)
    ax.set_xlabel("lag (s), within the 1.2 s delay")
    ax.set_title("mouse  000363, projection", fontsize=7, loc="left", color=INK)
    ax.text(0.04, 0.3, "no lag within the delay\nmeets the rule", fontsize=6, color=MUTED)
    ax.legend(frameon=False, fontsize=5.8, loc="upper left")


def fly_kurtosis(ax: plt.Axes, runs: dict[str, dict[str, Any]]) -> None:
    regs = ("free", "drift", "jumps")
    for i, (name, _) in enumerate(FLY):
        kur = runs[name]["kurtosis_at_primary_lag"]
        for j, g in enumerate(regs):
            if g not in kur:
                continue
            x = i + (j - 1) * 0.22
            lo, hi = kur[g]["q05_q95"]
            ax.plot([x, x], [lo, hi], color=COL[g], lw=1.6, solid_capstyle="round")
            ax.plot(x, kur[g]["median"], "o", ms=4, color=COL[g], mec="white", mew=0.6,
                    label=g if i == 0 else None)  # fmt: skip
            ax.text(x + 0.05, kur[g]["median"], f"{kur[g]['share_excluding_3']:.0%}", fontsize=5.5,
                    color=MUTED, va="center")  # fmt: skip
        # D-293: jump-like only above the free twins' 95th percentile at the subset's size
        thr = kur["free"]["q05_q95"][1]
        ax.text(i - 0.22, 2.05, f"jump-like\nabove {thr:.2f}", fontsize=5.5, color=INK,
                ha="center", va="center")  # fmt: skip
    ax.axhline(3.0, color=RULE, lw=0.7, zorder=0)
    ax.text(2.55, 3.0, "3, Gaussian", fontsize=6, color=MUTED, va="bottom", ha="right")
    ax.set_xticks(range(3), ["M1", "M3, Janelia", "M3, not reliable"])
    ax.set_xlim(-0.5, 2.6)
    ax.set_yscale("log")
    ax.set_ylim(1.75, 34)
    ax.set_yticks([2, 3, 5, 10, 20], ["2", "3", "5", "10", "20"])
    ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.set_ylabel("kurtosis at the primary lag")
    ax.set_title("fly kurtosis, twins' 5th to 95th percentile, share of raw intervals excluding 3",
                 fontsize=7, loc="left", color=INK)  # fmt: skip
    ax.legend(frameon=False, fontsize=6, loc="upper right")


def mouse_rates(ax: plt.Axes, m: dict[str, Any], what: str) -> None:
    rates = (0.2, 0.5, 1.0, 2.0)
    c = m["conds"]
    if what == "e":
        get, ref, lab = (lambda k: c[k]["e_median"][-1]), 1.0, "E at 1.15 s"
    else:
        get, ref, lab = (lambda k: c[k]["kurtosis_median"]["12"]), 3.0, "kurtosis at 0.65 s"
    for g in ("drift", "jumps"):
        ax.plot(rates, [get(f"{g} {r:g}") for r in rates], ls=LS[g], marker="o", ms=3,
                color=COL[g], lw=1.2, label=g)  # fmt: skip
    for g in ("free", "valley"):
        ax.hlines(get(f"{g} 0"), 0.16, 2.3, color=COL[g], lw=0.9, ls=(0, (4, 2)))
        above = get(f"{g} 0") >= get(f"{'valley' if g == 'free' else 'free'} 0")
        ax.text(2.45, get(f"{g} 0"), g, fontsize=5.8, color=COL[g], va="bottom" if above else "top")
    ax.axhline(ref, color=RULE, lw=0.7, zorder=0)
    ax.set_xscale("log")
    ax.set_xticks(rates, ["0.2", "0.5", "1", "2"])
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax.set_xlim(0.16, 3.6)
    ax.set_xlabel("switching rate (per s)")
    ax.set_ylabel(lab)
    if what == "e":
        ax.set_ylim(0.6, 1.1)
        ax.set_title("mouse E against the rate", fontsize=7, loc="left", color=INK)
    else:
        ax.set_ylim(2.5, 5.5)
        ax.set_title("mouse kurtosis against the rate", fontsize=7, loc="left", color=INK)
        ax.legend(frameon=False, fontsize=6, loc="lower left")


def main() -> int:
    runs = {n: json.loads((DIR / f"{n}.json").read_text(encoding="utf-8")) for n, _ in FLY}
    m = json.loads((DIR / "mouse.json").read_text(encoding="utf-8"))
    fig = plt.figure(figsize=(180 / 25.4, 120 / 25.4), layout="constrained")
    gs = fig.add_gridspec(2, 4)
    top = [fig.add_subplot(gs[0, i]) for i in range(4)]
    for ax, (name, title) in zip(top[:3], FLY, strict=True):
        fly_panel(ax, runs[name], title)
    top[0].set_ylabel("E, twins' median")
    top[0].legend(frameon=False, fontsize=6, loc="upper left")
    mouse_panel(top[3], m)
    fly_kurtosis(fig.add_subplot(gs[1, :2]), runs)
    mouse_rates(fig.add_subplot(gs[1, 2]), m, "e")
    mouse_rates(fig.add_subplot(gs[1, 3]), m, "k")
    fig.savefig(DIR / "m5_twins.png", dpi=300)
    print("written", DIR / "m5_twins.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
