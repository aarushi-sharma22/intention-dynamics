"""Two checks on Li 2016's light rises and rise rate, which are descriptive only (D-78).

The first breaks the rise rate down by genotype, by laser, by session and by the trial's
photostimulation code, and gives the share of its variance that lies between the groups
of each. The metadata name the laser's wavelength and no device, so the wavelength stands
for the laser.

The second reads every silenced trial's raw trace again. It gives how long the trace
stays below the 10% line between crossings, counts the crossings that rule C6 ignores
because the dip before them is shorter than 2 ms (T-L25), counts the rises that come
after full power ends, and counts the traces that stop before the light is known to be
off (T-L26). It
also recounts every crossing as a rise, as the rule did before T-L25, and plots sampled
traces from the trials with a single rise, a rate below the lower quartile and a rate
above the upper quartile under that old count, with the lowest rates under the new one.

Reads the processed Li sessions and the raw CRCNS files, each checked against the
manifest. Writes the plot and a summary to outputs/li2016_light_checks/, which git
ignores, and prints the summary.

    uv run python -I scripts/bio/check_li2016_light.py
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from intention.bio.data import li2016
from intention.bio.data.format import read_session
from intention.bio.data.registry import (
    MANIFEST_PATH,
    PROCESSED_ROOT,
    RAW_ROOT,
    REPO_ROOT,
    require_verified,
)

OUT = REPO_ROOT / "outputs" / "li2016_light_checks"
DIP_EDGES_MS = (0, 1, 2, 5, 8, np.inf)  # bins for the time below the 10% line
PER_GROUP = 6  # traces plotted per group
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
RISE, RULE = "#2a78d6", "#eb6834"  # palette slots 1 and 2


def crossings(rel: Any, power: Any) -> tuple[Any, Any, Any, Any]:
    """Finite times and power, every upward crossing of the 10% line, and the time below
    the line before each crossing (infinite for the first). A trace that starts lit counts
    its first sample as a crossing."""
    keep = np.isfinite(power)
    t, p = rel[keep], power[keep]
    lit = p >= li2016.EDGE_FRACTION * float(p.max())
    step = np.diff(lit.astype(np.int8))
    up, down = t[1:][step == 1], t[1:][step == -1]
    if lit[0]:
        up = np.concatenate([t[:1], up])
    before = np.searchsorted(down, up) - 1
    below = np.full(up.size, np.inf)
    below[before >= 0] = up[before >= 0] - down[before[before >= 0]]
    return t, p, up, below


def summarise(values: Any) -> str:
    v = np.asarray(values, dtype=float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return f"n {v.size:,}, median {med:.1f}, quartiles {q1:.1f} to {q3:.1f}"


def share_between(groups: dict[Any, list[float]]) -> float:
    """Share of the total sum of squares that lies between the group means."""
    values = np.concatenate([np.asarray(v) for v in groups.values()])
    grand = values.mean()
    between = sum(len(v) * (np.mean(v) - grand) ** 2 for v in groups.values())
    return float(between / ((values - grand) ** 2).sum())


def grouped(rows: list[dict[str, Any]], *keys: str) -> dict[Any, list[float]]:
    out: dict[Any, list[float]] = {}
    for r in rows:
        out.setdefault(tuple(r[k] for k in keys), []).append(r["rate"])
    return out


def load_rows(
    raw_root: Path, manifest: Path, processed: Path
) -> tuple[list[dict[str, Any]], list[str], Any]:
    """One row per silenced trial with a rise count, the trials whose trace ends lit, and
    every dip below the 10% line in seconds."""
    files = li2016.session_files(raw_root, manifest)
    require_verified([*files, li2016.META_ZIP], manifest_path=manifest, raw_root=raw_root)
    rows, ends_lit, dips = [], [], []
    for relative in files:
        sid = li2016.describe(relative).session_id
        s = read_session(processed / "li2016" / f"{sid}.npz")
        t = s.trials
        ends_lit += [
            f"{sid} trial {trial}"
            for trial, field, reason in s.nan_reasons.tolist()
            if reason == "trace_ends_before_off" and field == "light_rises_derived"
        ]
        done = np.flatnonzero(np.isfinite(t["light_rises_derived"]))
        if not done.size:
            continue
        meta = li2016._meta(raw_root / li2016.META_ZIP, sid)
        genes = np.atleast_1d(meta.animalGeneModification)
        laser = f"{float(np.ravel(meta.photostim.photostimWavelength)[0]):g} nm"
        trace, _ = li2016._trace_by_trial(li2016._struct(raw_root / relative))
        for i in done:
            tid = int(t["trial_id"][i])
            times, power, up, below = crossings(*trace[tid])
            counted = below >= li2016.MIN_DIP_S
            dips.append(below[np.isfinite(below)])
            onset = float(t["perturbation_onset_s_derived"][i])
            full_end = onset + float(t["perturbation_full_power_s_derived"][i])
            off = full_end + float(t["perturbation_ramp_s_derived"][i])
            rows.append(
                {
                    "session": sid,
                    "trial": tid,
                    "genotype": " x ".join(str(g) for g in genes),
                    "laser": laser,
                    "code": li2016.code_of(str(t["perturbation_label_raw"][i])),
                    "rises": int(t["light_rises_derived"][i]),
                    "rate": float(t["modulation_hz_derived"][i]),
                    "onset": onset,
                    "full_end": full_end,
                    "off": off,
                    "old_rises": up.size,
                    "old_rate": up.size / (off - onset) if up.size >= 2 else np.nan,
                    "agrees": int(counted.sum()) == int(t["light_rises_derived"][i]),
                    "ignored": int((~counted).sum()),
                    "after_full": int((up[counted] > full_end).sum()),
                    "trace": (times, power, up, counted),
                }
            )
    return rows, ends_lit, np.concatenate(dips)


def rate_lines(rated: list[dict[str, Any]]) -> list[str]:
    lines = []
    for label, keys in (
        ("genotype", ("genotype",)),
        ("laser wavelength", ("laser",)),
        ("genotype and wavelength together", ("genotype", "laser")),
        ("session", ("session",)),
        ("photostimulation code", ("code",)),
        ("session and code together", ("session", "code")),
    ):
        groups = grouped(rated, *keys)
        lines.append(
            f"By {label}: {len(groups)} groups, share of variance between them "
            f"{share_between(groups):.2f}"
        )
        if len(groups) <= 4:
            lines += [f"  {' / '.join(map(str, k))}: {summarise(v)} Hz" for k, v in groups.items()]
    sessions = grouped(rated, "session")
    medians = [np.median(v) for v in sessions.values()]
    spreads = [np.subtract(*np.percentile(v, [75, 25])) for v in sessions.values()]
    lines += [
        f"Session medians: {summarise(medians)} Hz",
        f"Interquartile range within each session: {summarise(spreads)} Hz",
        "By code, with the sessions holding it:",
    ]
    for (code,), v in sorted(grouped(rated, "code").items()):
        held = len({r["session"] for r in rated if r["code"] == code})
        lines.append(f"  code {code}: {summarise(v)} Hz, {held} sessions")
    return lines


def trace_lines(
    rows: list[dict[str, Any]],
    groups: list[tuple[str, list[dict[str, Any]]]],
    ends_lit: list[str],
    dips: Any,
) -> list[str]:
    counts = np.histogram(dips * 1000, DIP_EDGES_MS)[0]
    bins = zip(DIP_EDGES_MS[:-1], DIP_EDGES_MS[1:], counts, strict=True)
    lines = [
        f"Dips below the 10% line before a crossing, all {dips.size:,}: "
        + ", ".join(f"{a:g} to {b:g} ms {n:,}" for a, b, n in bins),
        f"Trials where the script's count differs from light_rises_derived: "
        f"{sum(not r['agrees'] for r in rows):,}",
        f"Traces that stop before the light is known to be off: {len(ends_lit)}",
    ]
    for name, group in groups:
        noisy = [r["ignored"] for r in group if r["ignored"]]
        after = [r["after_full"] for r in group if r["after_full"]]
        lines.append(
            f"{name}: {len(group):,} trials. {len(noisy):,} hold crossings the rule ignores"
            + (f" (median {np.median(noisy):g} per trial)" if noisy else "")
            + f". {len(after):,} have counted rises after full power ends"
            + (f" (median {np.median(after):g} per trial)" if after else "")
            + "."
        )
    return lines


def plot(groups: list[tuple[str, list[dict[str, Any]]]], path: Path) -> None:
    rng = np.random.default_rng(0)
    fig, axes = plt.subplots(len(groups), PER_GROUP, figsize=(18, 3 * len(groups)))
    fig.patch.set_facecolor(SURFACE)
    for row_axes, (name, group) in zip(axes, groups, strict=True):
        pick = sorted(rng.choice(len(group), size=min(PER_GROUP, len(group)), replace=False))
        for ax, k in zip(row_axes, pick, strict=False):
            r = group[k]
            t, p, up, counted = r["trace"]
            window = (t >= r["onset"] - 0.1) & (t <= r["off"] + 0.1)
            line = li2016.EDGE_FRACTION * float(p.max())
            ax.plot(t[window], p[window], color=INK, lw=0.8)
            ax.axhline(line, color=MUTED, lw=0.8, ls="--")
            for x in (r["onset"], r["full_end"], r["off"]):
                ax.axvline(x, color=RULE, lw=1.0)
            ax.plot(up[counted], np.full(int(counted.sum()), line), "o", ms=3, color=RISE)
            ax.plot(up[~counted], np.full(int((~counted).sum()), line), "x", ms=4, color=MUTED)
            old = f"{r['old_rate']:.1f} Hz" if np.isfinite(r["old_rate"]) else "no rate"
            new = f"{r['rate']:.1f} Hz" if np.isfinite(r["rate"]) else "no rate"
            ax.set_title(
                f"{r['session']} trial {r['trial']} code {r['code']}\n"
                f"old {r['old_rises']} rises, {old}. Now {r['rises']}, {new}",
                fontsize=7,
                color=INK,
            )
            ax.tick_params(labelsize=6, colors=MUTED)
            ax.grid(color=GRID, lw=0.5)
            ax.set_facecolor(SURFACE)
            for spine in ax.spines.values():
                spine.set_color(GRID)
        row_axes[0].set_ylabel(f"{name}\nlaser power (mW)", fontsize=8, color=INK)
    for ax in axes[-1]:
        ax.set_xlabel("time from trial start (s)", fontsize=7, color=MUTED)
    fig.suptitle(
        "Li 2016 laser traces. Dashed line at 10% of the trial's peak. Orange lines at onset, "
        "end of full power and light off by rule C6.\nBlue dots at rises counted now, grey "
        "crosses at crossings after less than 2 ms below the line, which the old count took "
        "as rises and the rule now ignores. Rows are chosen by the old count, except the last.",
        fontsize=9,
        color=INK,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=130, facecolor=SURFACE)
    plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--processed", type=Path, default=PROCESSED_ROOT)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    rows, ends_lit, dips = load_rows(args.raw_root, args.manifest, args.processed)
    rated = [r for r in rows if np.isfinite(r["rate"])]
    q1, q3 = np.percentile([r["rate"] for r in rated], [25, 75])
    groups = [
        ("single rise", [r for r in rows if r["rises"] == 1]),
        ("rate below the lower quartile", [r for r in rated if r["rate"] < q1]),
        ("rate between the quartiles", [r for r in rated if q1 <= r["rate"] <= q3]),
        ("rate above the upper quartile", [r for r in rated if r["rate"] > q3]),
    ]
    lines = [
        f"Silenced trials with a rise count: {len(rows):,}. "
        f"Single rise: {len(groups[0][1]):,}. With a rate: {len(rated):,}.",
        f"Rate quartiles: {q1:.1f} and {q3:.1f} Hz.",
        *rate_lines(rated),
        *trace_lines(rows, groups, ends_lit, dips),
    ]
    old_rated = [r for r in rows if np.isfinite(r["old_rate"])]
    o1, o3 = np.percentile([r["old_rate"] for r in old_rated], [25, 75])
    old_groups = [
        ("old count: single rise", [r for r in rows if r["old_rises"] == 1]),
        ("old rate below its lower quartile", [r for r in old_rated if r["old_rate"] < o1]),
        ("old rate above its upper quartile", [r for r in old_rated if r["old_rate"] > o3]),
    ]
    lines += [
        f"The old count, every crossing a rise, over the same {len(rows):,} trials: "
        f"{len(old_groups[0][1]):,} single rise, rate quartiles {o1:.1f} and {o3:.1f} Hz, "
        f"range {min(r['old_rate'] for r in old_rated):.1f} to "
        f"{max(r['old_rate'] for r in old_rated):.1f} Hz.",
        *[
            f"{name}: {len(g):,} trials, rises now "
            + ", ".join(f"{k} in {n:,}" for k, n in sorted(Counter(r["rises"] for r in g).items()))
            for name, g in old_groups
        ],
    ]
    lowest = sorted(rated, key=lambda r: r["rate"])[:PER_GROUP]
    plot([*old_groups, ("lowest rates now", lowest)], args.out / "li2016_light_traces.png")
    text = "\n".join(lines) + "\n"
    (args.out / "summary.txt").write_text(text, encoding="utf-8")
    print(text, f"wrote {args.out}", sep="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
