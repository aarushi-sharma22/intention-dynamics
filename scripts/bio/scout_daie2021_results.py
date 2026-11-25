"""D-265, step 4's tables and figures, from the records of `scout_daie2021_step4.py` and
`scout_daie2021_blur.py`, as the approved spec sets them. Medians over sessions with 95% intervals
over 1,000 resamples of sessions throughout.

Writes reports/bio/daie2021_scout/step4_results.json and the two figures to the directory given,
outside git until Aarushi's look (D-37).

    uv run python -I scripts/bio/scout_daie2021_results.py FIGURE_DIR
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

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "daie2021_scout"
RESAMPLES, SEED = 1000, 20261125
BAND = (0.25, 0.75)
CLASSES = (("0.1 s", -0.5, 0.5), ("1.0 to 1.1 s", 0.5, 1.5), ("1.8 to 2.6 s", 1.5, 9.0))
#: the records' half-gap times, D-213, seconds into the delay
RECORD_HALF = {"Chen 2021": 0.56, "Inagaki 2019": 0.22}


def boot_median(values: list[float], groups: list[int], rng: np.random.Generator) -> list[float]:
    """The median's 95% interval over resamples of the sessions the values came from."""
    v, g = np.asarray(values, dtype=float), np.asarray(groups)
    ids = np.unique(g)
    out = []
    for _ in range(RESAMPLES):
        pick = rng.choice(ids, ids.size)
        out.append(np.nanmedian(np.concatenate([v[g == i] for i in pick])))
    interval: list[float] = np.nanpercentile(out, [2.5, 97.5]).tolist()
    return interval


def onset_class(onset: float) -> str:
    return next(name for name, lo, hi in CLASSES if lo <= onset < hi)


def blur(step4: dict[str, Any], other: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    rows: dict[str, dict[str, Any]] = {}
    d = step4["sessions"]
    rows["Daie 2021, unfiltered"] = {
        "sessions": len(d),
        "frame_ms": sorted({round(1000 * s["dt_s"], 1) for s in d}),
        "cells": float(np.median([s["cells_kept"] for s in d])),
        "items": [(s["read_at_cue"], s["half_gap_s"], s["session"]) for s in d],
        "curves": [s["read_curve"] for s in d],
    }
    for dataset, name in (("chen2021", "Chen 2021"), ("inagaki2019", "Inagaki 2019")):
        ok = [s for s in other["sessions"] if s["dataset"] == dataset and not s["failure"]]
        for kind in ("unfiltered", "filtered"):
            rows[f"{name}, {kind}"] = {
                "sessions": len(ok),
                "frame_ms": [50.0],
                "items": [
                    (s[kind]["read_at_cue"], s[kind]["half_gap_s"], k) for k, s in enumerate(ok)
                ],
                "curves": [s[kind]["curve"] for s in ok],
            }
    out = {}
    for name, r in rows.items():
        cue = [x[0] for x in r["items"]]
        half = [x[1] if x[1] is not None else np.nan for x in r["items"]]
        sid = [x[2] for x in r["items"]]
        curves = np.array(
            [[np.nan if v is None else v for v in c] for c in r["curves"]], dtype=float
        )
        out[name] = {
            "sessions": r["sessions"],
            "frame_ms": r["frame_ms"],
            "cells": r.get("cells"),
            "read_at_cue": float(np.median(cue)),
            "read_at_cue_interval": boot_median(cue, sid, rng),
            "half_gap_s": float(np.nanmedian(half)),
            "half_gap_interval": boot_median(half, sid, rng),
            "curve_median": np.nanmedian(curves, axis=0).tolist(),
        }
    return out


def landings(step4: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    items = []
    for s in step4["sessions"]:
        for g in s["groups"]:
            for role in ("pushed", "same"):
                side = g["sides"][g[role]]
                items.append(
                    {
                        "session": s["session"],
                        "dt": s["dt_s"],
                        "class": onset_class(g["onset_s"]),
                        "direction": "mixed" if g["class"] == "mixed" else "clear",
                        "role": role,
                        "landing": side["landing"],
                        "interval": side["landing_interval"],
                        "num": side["num"],
                        "den": side["den"],
                        "trials": side["trials"],
                        "group_trials": sum(v["trials"] for v in g["sides"].values()),
                        "return": side["return_frames"],
                        "clean_after_cue": g["clean_s_from_cue"] >= 0,
                    }
                )
    out: dict[str, Any] = {}
    for direction in ("clear", "mixed"):
        for role in ("pushed", "same"):
            if direction == "mixed" and role == "same":
                continue
            for name, _, _ in CLASSES:
                mine = [
                    x
                    for x in items
                    if x["direction"] == direction and x["role"] == role and x["class"] == name
                ]
                if not mine:
                    continue
                lv = [x["landing"] for x in mine]
                sid = [x["session"] for x in mine]
                in_point = sum(BAND[0] <= v <= BAND[1] for v in lv)
                in_iv = sum(
                    BAND[0] <= x["interval"][0] and x["interval"][1] <= BAND[1] for x in mine
                )
                num, den = np.array([x["num"] for x in mine]), np.array([x["den"] for x in mine])
                ids = np.unique(sid)
                pooled = []
                for _ in range(RESAMPLES):
                    pick = rng.choice(ids, ids.size)
                    k = np.concatenate([np.flatnonzero(np.asarray(sid) == i) for i in pick])
                    pooled.append(num[k].sum() / den[k].sum())
                outside = [
                    x
                    for x in mine
                    if not BAND[0] <= x["landing"] <= BAND[1] and not x["clean_after_cue"]
                ]
                ret_s = [
                    x["return"] * x["dt"] if x["return"] is not None else np.nan for x in outside
                ]
                out[f"{direction}|{role}|{name}"] = {
                    "group_sides": len(mine),
                    "sessions": int(ids.size),
                    "landing_quartiles": np.percentile(lv, [25, 50, 75]).tolist(),
                    "landing_range": [float(min(lv)), float(max(lv))],
                    "in_band_point": int(in_point),
                    "in_band_interval": int(in_iv),
                    "pooled_share": float(num.sum() / den.sum()),
                    "pooled_interval": np.percentile(pooled, [2.5, 97.5]).tolist(),
                    "trials_per_group_quartiles": np.percentile(
                        [x["group_trials"] for x in mine], [25, 50, 75]
                    ).tolist(),
                    "trials_per_group_range": [
                        int(min(x["group_trials"] for x in mine)),
                        int(max(x["group_trials"] for x in mine)),
                    ],
                    "side_trials_quartiles": np.percentile(
                        [x["trials"] for x in mine], [25, 50, 75]
                    ).tolist(),
                    "returns_outside_band": len(outside),
                    "returned": int(np.sum(np.isfinite(ret_s))),
                    "return_s_median": float(np.nanmedian(ret_s))
                    if np.isfinite(ret_s).any()
                    else None,
                    "return_s_interval": boot_median(ret_s, [x["session"] for x in outside], rng)
                    if np.isfinite(ret_s).any()
                    else None,
                    "clean_frame_after_cue": int(sum(x["clean_after_cue"] for x in mine)),
                    "values": [
                        {
                            "session": x["session"],
                            "landing": x["landing"],
                            "interval": x["interval"],
                        }
                        for x in mine
                    ],
                }
    return out


def figures(table: dict[str, Any], land: dict[str, Any], grid: list[float], where: Path) -> None:
    hues = {"Daie 2021": "#2a78d6", "Chen 2021": "#eb6834", "Inagaki 2019": "#1baf7a"}
    fig, ax = plt.subplots(figsize=(7.0, 3.6), dpi=200)
    g = np.asarray(grid)
    for name, row in table.items():
        ds, kind = name.split(", ")
        ax.plot(
            g,
            row["curve_median"],
            color=hues[ds],
            lw=1.6,
            ls="-" if kind == "unfiltered" else "--",
            label=f"{ds}, {kind}, {row['sessions']} sessions",
        )
    ax.axhline(0.5, color="#9a9992", lw=0.8, ls=":")
    ax.axvline(0, color="#9a9992", lw=0.8)
    ax.set_xlabel("seconds from the delay's start")
    ax.set_ylabel("held-out trials on their instructed side")
    ax.set_ylim(0.4, 1.0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(where / "d265_fig1_single_frame_read.png")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(7.0, 3.8), dpi=200)
    roles = (
        ("clear|pushed", "#2a78d6", "clear groups, pushed side"),
        ("clear|same", "#eb6834", "clear groups, same side"),
        ("mixed|pushed", "#7a7974", "mixed groups, direction from the landing"),
    )
    ax.axhspan(*BAND, color="#d9d8d2", zorder=0)
    rng = np.random.default_rng(1)
    for ci, (name, _, _) in enumerate(CLASSES):
        for ri, (key, hue, label) in enumerate(roles):
            cell = land.get(f"{key}|{name}")
            if not cell:
                continue
            v = np.clip([x["landing"] for x in cell["values"]], -3, 3)
            x = ci + (ri - 1) * 0.25 + rng.uniform(-0.06, 0.06, v.size)
            ax.scatter(x, v, s=9, color=hue, alpha=0.75, lw=0, label=label if ci == 0 else None)
    ax.set_xticks(
        range(len(CLASSES)), [f"onset {n} into the delay" for n, _, _ in CLASSES], fontsize=8
    )
    ax.set_ylabel("landing, share of the gap\n(0 own side, 1 other side, clipped at ±3)")
    ax.axhline(0, color="#9a9992", lw=0.8)
    ax.axhline(1, color="#9a9992", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    fig.tight_layout()
    fig.savefig(where / "d265_fig2_landings.png")
    plt.close(fig)


def main(argv: list[str]) -> int:
    rng = np.random.default_rng(SEED)
    step4 = json.loads((OUT / "step4.json").read_text())
    other = json.loads((OUT / "blur_chen_inagaki.json").read_text())
    table = blur(step4, other, rng)
    land = landings(step4, rng)
    out = {
        "blur": {
            k: {kk: vv for kk, vv in v.items() if kk != "curve_median"} for k, v in table.items()
        },
        "record_half_gap_s": RECORD_HALF,
        "landings": land,
    }
    (OUT / "step4_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    where = Path(argv[1])
    where.mkdir(parents=True, exist_ok=True)
    figures(table, land, step4["grid_s"], where)
    print(
        json.dumps(
            {
                "blur": out["blur"],
                "landings": {
                    k: {kk: vv for kk, vv in v.items() if kk != "values"} for k, v in land.items()
                },
            },
            indent=1,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
