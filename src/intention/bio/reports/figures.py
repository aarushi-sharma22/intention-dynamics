"""The data-card figures: a trial timeline and figures (a) to (d) of the card.

Every function takes already-selected data and returns nothing but a saved PNG. Choices of
session, trial and unit are made by the card builder, which states each rule in the
caption. Bin widths here are for display only and are not preregistered settings.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.figure import Figure

DPI = 150
LEFT, RIGHT = "#d62728", "#1f77b4"


def _save(fig: Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


@dataclass(frozen=True)
class Epoch:
    name: str
    start: float
    end: float
    label: str  # the measured duration and its trial count, written on the bar


def timeline(rows: Mapping[str, Sequence[Epoch]], notes: Mapping[str, str], path: Path) -> None:
    """One horizontal bar per epoch, one row per group of sessions."""
    colours = {"pre-sample": "#dddddd", "sample": "#9ecae1", "delay": "#fdd0a2"}
    fig, axes = plt.subplots(len(rows), 1, figsize=(9, 2.1 * len(rows)), squeeze=False)
    for ax, (group, epochs) in zip(axes[:, 0], rows.items(), strict=True):
        for k, ep in enumerate(epochs):
            colour = colours.get(ep.name, "#eeeeee")
            ax.barh(0, ep.end - ep.start, left=ep.start, height=0.5,
                    color=colour, edgecolor="black", linewidth=0.6)  # fmt: skip
            ax.text((ep.start + ep.end) / 2, 0.42 if k % 2 else -0.42, f"{ep.name}\n{ep.label}",
                    ha="center", va="center", fontsize=7)  # fmt: skip
        go = epochs[-1].end
        ax.axvline(go, color="black", linewidth=1.2)
        ax.text(go, 0.32, " go cue", fontsize=7, va="bottom")
        ax.set_yticks([])
        ax.set_ylim(-0.8, 0.8)
        ax.set_title(f"{group}\n{notes.get(group, '')}", fontsize=8, loc="left")
        ax.spines[["left", "right", "top"]].set_visible(False)
    axes[-1, 0].set_xlabel("time from trial start (s)")
    fig.tight_layout()
    _save(fig, path)


def raster(
    times: Sequence[npt.NDArray[np.float64]],
    events: Mapping[str, float],
    title: str,
    path: Path,
) -> None:
    """Figure (a): spikes of every unit in one trial, one row per unit."""
    fig, ax = plt.subplots(figsize=(8, max(2.5, 0.12 * len(times) + 1)))
    ax.eventplot(list(times), colors="black", linelengths=0.8, linewidths=0.7)
    for name, t in events.items():
        ax.axvline(t, color="grey", linestyle=":", linewidth=1)
        ax.text(t, len(times) - 0.3, f" {name}", fontsize=7, color="grey", va="bottom")
    ax.set_xlabel("time from trial start (s)")
    ax.set_ylabel("unit (row)")
    ax.set_ylim(-1, len(times) + 1)
    ax.set_title(title, fontsize=9, loc="left")
    fig.tight_layout()
    _save(fig, path)


def unit_rates(
    *,
    edges: npt.NDArray[np.float64],
    left: npt.NDArray[np.float64],
    right: npt.NDArray[np.float64],
    n_left: int,
    n_right: int,
    delay_span: tuple[float, float],
    title: str,
    path: Path,
) -> None:
    """Figure (b): trial-averaged firing rate of one unit, left versus right trials."""
    centres = (edges[:-1] + edges[1:]) / 2
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.axvspan(*delay_span, color="#fdd0a2", alpha=0.6, label="delay (median start to go cue)")
    ax.plot(centres, left, color=LEFT, label=f"lick-left correct (n = {n_left} trials)")
    ax.plot(centres, right, color=RIGHT, label=f"lick-right correct (n = {n_right} trials)")
    ax.axvline(0, color="black", linewidth=1)
    ax.set_xlabel("time from go cue (s)")
    ax.set_ylabel("firing rate (spikes/s)")
    ax.set_title(title, fontsize=9, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.tight_layout()
    _save(fig, path)


def histogram(
    values: Sequence[int], xlabel: str, title: str, path: Path, ylabel: str = "sessions"
) -> None:
    """Figures (c) and (d): integer counts per session, one bar per bin of width 1 or more."""
    arr = np.asarray(values)
    width = max(1, int(np.ceil((arr.max() - arr.min() + 1) / 30))) if arr.size else 1
    low = int(arr.min()) if arr.size else 0
    high = int(arr.max()) if arr.size else 1
    bins = [float(b) - 0.5 for b in range(low, high + width + 1, width)]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.hist(arr, bins=bins, color="#636363", edgecolor="white")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=9, loc="left")
    fig.tight_layout()
    _save(fig, path)


def condition_counts(counts: Mapping[str, int], title: str, path: Path) -> None:
    """Figure (d), second panel: perturbed trials by condition label."""
    names = list(counts)
    fig, ax = plt.subplots(figsize=(8, 0.3 * len(names) + 1.2))
    ax.barh(range(len(names)), [counts[n] for n in names], color="#636363")
    ax.set_yticks(range(len(names)), names, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("perturbed trials, all sessions")
    ax.set_title(title, fontsize=9, loc="left")
    fig.tight_layout()
    _save(fig, path)
