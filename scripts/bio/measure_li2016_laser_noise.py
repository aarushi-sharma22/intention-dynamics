"""Measure the noise on Li 2016's laser traces, once, for the toy mouse's fake laser (D-85).

Reads only the laser channel of the raw CRCNS data_structure files, each checked against
the manifest, because the processed sessions hold no trace. scipy reads each file's
struct whole. The script touches the laser trace, the trial ids and start times that time
it, and the silencing code that marks a silenced trial, and nothing else: no spikes and no
outcomes. Rule C6 (``li2016.derive_light``) finds each trial's onset and end of full power
on the same trace.

On every silenced trial whose trace holds the whole light, the pre-onset noise is the
standard deviation of the finite samples in the 100 ms that end 10 ms before onset. On
every such trial whose light rises once, a constant step, the plateau noise is the
standard deviation of the finite samples from 50 ms after onset to 50 ms before the end of
full power, also given as a share of the plateau's mean.

Writes reports/toy/laser_noise_li2016.json: the quantiles of each measure, a histogram of
the pre-onset noise on log-spaced bins, each session's median pre-onset noise, the toy's
default noise (the pre-onset median) and its sweep noise (the plateau 95th percentile,
D-85), and the provenance.

    uv run python -I scripts/bio/measure_li2016_laser_noise.py
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data import li2016
from intention.bio.data.format import git_commit
from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REPO_ROOT,
    load_manifest,
    require_verified,
)

OUT = REPO_ROOT / "reports" / "toy" / "laser_noise_li2016.json"
PRE_S = 0.1  # the window before onset
#: The window ends this long before the rule C6 onset, because a sinusoid rises below the
#: 10% line for up to about 5 ms before it (2.6 ms at 40 Hz, 5.1 ms at 20 Hz), and a window
#: that reached the onset would measure that rise as noise.
GAP_S = 0.01
EDGE_S = 0.05  # the plateau starts this long after onset and ends this long before full-power end
HIST_EDGES_MW = np.logspace(-4, 0, 17)  # 1e-4 to 1 mW, four bins per decade
QUANTILES = (5, 25, 50, 75, 95)


def trial_noise(rel: Any, power: Any) -> dict[str, float] | None:
    """The pre-onset and plateau noise of one silenced trial's trace, in mW.

    Takes the trial's sample times in seconds from trial start, sorted, and the laser power
    in mW. Returns None when rule C6 finds no whole light. The plateau values are present
    only when the light rises once and its plateau is longer than the two edges.
    """
    light = li2016.derive_light(rel, power)
    if isinstance(light, str) or not np.isfinite(light[1]):
        return None
    onset, full_end, rises = light[0], light[0] + light[1], light[4]
    keep = np.isfinite(power)
    t, p = rel[keep], power[keep]
    out: dict[str, float] = {}
    before = (t >= onset - GAP_S - PRE_S) & (t < onset - GAP_S)
    if t[0] <= onset - GAP_S - PRE_S and before.sum() >= 2:
        out["pre_sd"] = float(np.std(p[before]))
    plateau = (t >= onset + EDGE_S) & (t <= full_end - EDGE_S)
    if rises == 1 and plateau.sum() >= 2:
        out["plateau_sd"] = float(np.std(p[plateau]))
        out["plateau_share"] = out["plateau_sd"] / float(np.mean(p[plateau]))
    return out


def quantiles(values: list[float]) -> dict[str, float | int]:
    v = np.asarray(values)
    out: dict[str, float | int] = {"n": int(v.size), "min": float(v.min())}
    out |= {f"p{q}": float(np.percentile(v, q)) for q in QUANTILES}
    return out | {"max": float(v.max())}


def measure(
    raw_root: Path, manifest: Path
) -> tuple[dict[str, list[float]], dict[str, Any], dict[int, list[float]]]:
    """Pooled noise values, each session's pre-onset summary, and the pre-onset noise per
    silencing code."""
    files = li2016.session_files(raw_root, manifest)
    require_verified(files, manifest_path=manifest, raw_root=raw_root)
    pooled: dict[str, list[float]] = {"pre_sd": [], "plateau_sd": [], "plateau_share": []}
    sessions: dict[str, Any] = {}
    by_code: dict[int, list[float]] = {}
    for relative in files:
        obj = li2016._struct(raw_root / relative)
        props = obj.trialPropertiesHash
        values = dict(zip([str(k) for k in props.keyNames], props.value, strict=True))
        codes = np.asarray(values["PhotostimulationType"], dtype=float)
        trace, _ = li2016._trace_by_trial(obj)
        ids = np.asarray(obj.trialIds).astype(int).tolist()
        pre = []
        for trial, code in zip(ids, codes.tolist(), strict=True):
            if code == 0 or not np.isfinite(code) or trial not in trace:
                continue
            noise = trial_noise(*trace[trial])
            if noise is None:
                continue
            for key, value in noise.items():
                pooled[key].append(value)
            if "pre_sd" in noise:
                pre.append(noise["pre_sd"])
                by_code.setdefault(int(code), []).append(noise["pre_sd"])
        if pre:
            sessions[li2016.describe(relative).session_id] = {
                "trials": len(pre),
                "median_pre_sd_mw": float(np.median(pre)),
            }
    return pooled, sessions, by_code


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    pooled, sessions, by_code = measure(args.raw_root, args.manifest)
    counts = np.histogram(pooled["pre_sd"], HIST_EDGES_MW)[0]
    files = li2016.session_files(args.raw_root, args.manifest)
    listed = load_manifest(args.manifest).files
    data = {
        "what": (
            "Noise on Li 2016's laser traces, from the laser channel of the raw CRCNS files "
            "only, for the toy mouse's fake laser (D-85)."
        ),
        "rule": (
            f"Pre-onset noise: standard deviation of the finite samples in the {PRE_S:g} s "
            f"that end {GAP_S:g} s before the rule C6 onset, on every silenced trial whose "
            "trace holds the whole light. The gap keeps a sinusoid's rise below the 10% line "
            "out of the window. Plateau noise: standard deviation of the finite samples from "
            f"{EDGE_S:g} s after onset to {EDGE_S:g} s before the end of full power, on "
            "every such trial whose light rises once, and that standard deviation over the "
            "plateau's mean. Powers in mW."
        ),
        "toy_default_noise_mw": float(np.median(pooled["pre_sd"])),
        "toy_sweep_noise_mw": float(np.percentile(pooled["plateau_sd"], 95)),
        "pre_onset_sd_mw": quantiles(pooled["pre_sd"]),
        "plateau_sd_mw": quantiles(pooled["plateau_sd"]),
        "plateau_sd_share_of_mean": quantiles(pooled["plateau_share"]),
        "pre_onset_sd_histogram": {
            "edges_mw": [float(e) for e in HIST_EDGES_MW],
            "counts": [int(c) for c in counts],
            "below_first_edge": int(np.sum(np.asarray(pooled["pre_sd"]) < HIST_EDGES_MW[0])),
        },
        "pre_onset_sd_mw_by_code": {str(code): quantiles(v) for code, v in sorted(by_code.items())},
        "sessions": sessions,
        "provenance": {
            "script": "scripts/bio/measure_li2016_laser_noise.py",
            # "revision" is the key the secret scanner accepts for a 40-hex commit id.
            "revision": git_commit(REPO_ROOT),
            "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "manifest": (
                "Each source file was checked against data/manifest.json at this revision, "
                "which holds its SHA-256."
            ),
            "source_files": [f for f in files if f in listed],
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k not in ("sessions", "provenance")}))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
