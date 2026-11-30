"""The visual-shifting toy's figure: each truth's predicted share of the jump followed against time,
one panel per jump size, with the twins' median standard error from resampled flies around the
basin, and the cells of the landscape's pass rule marked.

    uv run python scripts/bio/fly_visual_shifting_toy_figure.py

Writes reports/bio/fly_visual_shifting_toy/figures/toy_predictions.png.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
TOY = REPO / "reports" / "bio" / "fly_visual_shifting_toy"
COLOURS = {"basin": "#2a6fdb", "sine": "#d9822b", "flat": "#5b8c3a"}
LABELS = {"basin": "basin, kept", "sine": "sine, sensitivity", "flat": "flat ring, rival"}


def main() -> int:
    r = json.loads((TOY / "toy.json").read_text(encoding="utf-8"))
    main_set = r["settings"]["main"]
    sizes, times, rule = r["sizes"], np.array(r["times"]), set(r["rule_times"])
    se = np.array(main_set["under"]["basin"]["se_median"])
    fig, axes = plt.subplots(1, len(sizes), figsize=(12, 3.6), sharey=True)
    for k, (ax, size) in enumerate(zip(axes, sizes, strict=True)):
        for name, pred in main_set["predictions"].items():
            y = np.array(pred)[k]
            ax.plot(times, y, marker="o", ms=4, lw=2, color=COLOURS[name], label=LABELS[name])
            if name == "basin":
                ax.fill_between(times, y - se[k], y + se[k], color=COLOURS[name], alpha=0.15,
                                lw=0)  # fmt: skip
        for t in times:
            if t in rule:
                ax.axvspan(t - 0.12, t + 0.12, color="#888888", alpha=0.12, lw=0)
        ax.axhline(1.0, color="#999999", lw=0.8, ls=":")
        ax.set_title(f"jumps of ±{size:g}°", fontsize=10)
        ax.set_xlabel("time after the jump (s)")
        ax.set_xticks(times)
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("share of the jump followed")
    axes[-1].legend(frameon=False, fontsize=8, loc="lower right")
    u = main_set["under"]
    fig.suptitle(
        "Visual shifting toy, twins at 10 flies and 64 jumps a fly, 0.60 unreadable. Claim 1 "
        f"passes {u['basin']['claim_1_passes']:.0%} under the basin, "
        f"{u['flat']['claim_1_passes']:.0%} under the flat ring, "
        f"{u['sine']['claim_1_passes']:.0%} under the sine.\nGrey: the rule's "
        "cells at 2 s and 4 s. Blue band: one standard error over resampled flies around the "
        "basin's prediction.",
        fontsize=9,
    )
    fig.tight_layout()
    out = TOY / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "toy_predictions.png", dpi=150)
    print(out / "toy_predictions.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
