"""Audit the processed Chen sessions before any exclusion rule applies (#136).

Reads every processed Chen session, blinded at load (CH2), and the few raw fields the card needs
beside it, and writes reports/bio/chen_audit.md with, per session: the mouse, the task, the units
by hemisphere, the trials, the silenced trials by site with their measured peak, the
undisturbed correct performing trials that a training split would draw from, how many silenced
trials name their hemisphere, and the count each draft rule CE5 to CE8 would exclude. It also
checks the scouting note's expectations the counts can settle (T-C01 to T-C10). No rule is
applied, and no silenced trial's outcome is read, since the processed files hold none.

    caffeinate -i uv run python scripts/bio/audit_chen2021.py
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np

from intention.bio.data import chen2021
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import MANIFEST_PATH, PROCESSED_ROOT, REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio"
SITES = ("alm_left", "alm_right", "alm_both", "other")


def one(relative: str) -> dict[str, Any]:
    sid = chen2021.describe(relative).session_id
    s = read_session(PROCESSED_ROOT / chen2021.DATASET / f"{sid}.npz")
    t, u = s.trials, s.units
    perturbed = t["perturbed"].astype(bool)
    if np.any(t["outcome"][perturbed] != chen2021.LOCKED):
        raise ValueError(f"{sid}: a silenced trial's outcome is in the processed file")
    peak = t["perturbation_power_derived"]
    by_site = {}
    for site in SITES:
        mine = perturbed & (t["perturbation_site"] == site)
        p = peak[mine & np.isfinite(peak)]
        by_site[site] = {
            "trials": int(mine.sum()),
            "peak_median": float(np.median(p)) if p.size else None,
            "peak_range": [float(p.min()), float(p.max())] if p.size else None,
        }
    rules = chen2021.draft_exclusions(s)
    info = chen2021.audit_info(relative)
    return {
        "session": sid,
        "subject": s.sidecar.subject_id,
        "task": info["task"],
        "opsin": s.sidecar.opsin_status,
        "surgery": s.sidecar.surgery,
        "units": {h: int(np.sum(u["hemisphere"] == h)) for h in ("left", "right", "unknown")},
        "cell_types": dict(Counter(str(c) for c in u["cell_type"])),
        "trials": int(t["trial_id"].size),
        "performing": int(np.sum(t["performing"] == "yes")),
        "silenced": int(perturbed.sum()),
        "by_site": by_site,
        "site_readable": int(chen2021.site_readable(s).sum()),
        "training_pool": int(
            np.sum(~perturbed & (t["performing"] == "yes") & (t["outcome"] == "correct"))
        ),
        "rules": {k: int(v.sum()) for k, v in rules.items()},
        "delay_s": float(np.nanmedian(t["delay_length_s"])),
        "units_recording_median": float(np.median(t["units_recording"])),
        **{
            k: info[k]
            for k in (
                "stim_row_disagrees",
                "cue_columns_differ",
                "cue_first_nan",
                "trace_fields",
                "trace_channels",
                "trace_channels_detailed",
                "trace_sample_s",
            )
        },
        "photostim_location": info["meta"]["photostim_location"],
        "waveform_mismatch": info["waveform_mismatch"],
    }


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]


def main() -> int:
    commit = git_commit(REPO_ROOT)
    files = chen2021.session_files(manifest_path=MANIFEST_PATH)
    with ProcessPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(one, files))
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "chen_audit.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"commit": commit, "sessions": records}, fh, indent=1, default=float)

    rows = []
    for r in records:
        sites = " / ".join(str(r["by_site"][k]["trials"]) for k in SITES)
        rows.append(
            [
                r["session"],
                r["subject"],
                r["task"],
                f"{r['units']['left']} / {r['units']['right']} / {r['units']['unknown']}",
                r["trials"],
                r["silenced"],
                sites,
                r["site_readable"],
                r["training_pool"],
                " / ".join(str(r["rules"][k]) for k in ("CE5", "CE6", "CE7", "CE8")),
                r["stim_row_disagrees"],
            ]
        )
    total = {
        k: sum(r[k] for r in records)
        for k in ("trials", "silenced", "site_readable", "training_pool")
    }
    units = {h: sum(r["units"][h] for r in records) for h in ("left", "right", "unknown")}
    cells: Counter[str] = Counter()
    for r in records:
        cells.update(r["cell_types"])
    tasks = Counter(r["task"] for r in records)
    rule_totals = {k: sum(r["rules"][k] for r in records) for k in ("CE5", "CE6", "CE7", "CE8")}
    peaks = {
        site: [
            r["by_site"][site]["peak_median"]
            for r in records
            if r["by_site"][site]["peak_median"] is not None
        ]
        for site in SITES
    }
    first = records[0]
    lines = [
        "# Chen 2021: the audit before any exclusion",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/audit_chen2021.py` from the processed "
        "sessions, blinded at load (CH2, #136). No exclusion rule is applied. Every silenced "
        "trial's outcome reads locked in the processed files, and the audit reads outcomes of "
        "undisturbed trials only.",
        "",
        f"{len(records)} sessions from {len({r['subject'] for r in records})} mice, "
        f"{total['trials']:,} trials, {total['silenced']:,} silenced. Tasks: "
        + ", ".join(f"{k} {v}" for k, v in sorted(tasks.items()))
        + f". Units: {units['left']:,} left, {units['right']:,} right, {units['unknown']:,} "
        "without a hemisphere. Cell types: "
        + ", ".join(f"{k} {v:,}" for k, v in sorted(cells.items()))
        + ".",
        "",
        "## Draft exclusion rules, not applied",
        "",
        *[
            f"- {code}, from Li's {li}: {what}. {rule_totals[code]:,} trials."
            for code, li, what in chen2021.DRAFT_RULES
        ],
        "",
        "## The site check",
        "",
        f"{total['site_readable']:,} of {total['silenced']:,} silenced trials name their "
        "hemisphere, left, right or both, from the code's line in the file's description. The "
        "others carry a code the description lists only as NaN and others.",
        "",
        "## Silencing by site, the median of each session's median measured peak in mW",
        "",
        *_table(
            ["site", "sessions", "median peak (mW)"],
            [[s, len(v), f"{np.median(v):.2f}" if v else "none"] for s, v in peaks.items()],
        ),
        "",
        "## EphusVars, field by field, as the first session holds it",
        "",
        f"Channels {first['trace_channels']} ({first['trace_channels_detailed']}), sampled every "
        f"{first['trace_sample_s'] * 1000:.3g} ms. Fields and shapes: "
        + ", ".join(f"{k} {v}" for k, v in first["trace_fields"].items())
        + ". Sessions whose fields differ from the first's: "
        + str(sum(r["trace_fields"].keys() != first["trace_fields"].keys() for r in records))
        + ".",
        "",
        "## Units whose waveform count differs from their spike count (T-C16)",
        "",
        f"{sum(len(r['waveform_mismatch']) for r in records):,} units in "
        f"{sum(bool(r['waveform_mismatch']) for r in records)} sessions. Every unit is named, with "
        "its counts, in `reports/bio/runs/chen_audit.json.gz`, under each session's "
        "waveform_mismatch. Per session:",
        "",
        *_table(
            ["session", "units", "units mismatched"],
            [
                [r["session"], sum(r["units"].values()), len(r["waveform_mismatch"])]
                for r in records
                if r["waveform_mismatch"]
            ],
        ),
        "",
        "## CueTime",
        "",
        "t_go is CueTime's first column where it is set. The second column is set on every "
        "trial and equals the first wherever the first is set, a duplicate. Trials where only "
        f"the second is set: {sum(r['cue_first_nan'] for r in records):,}. Trials where the two "
        f"differ: {sum(r['cue_columns_differ'] for r in records):,} (T-C15).",
        "",
        "## Photostimulation location, as the metadata states it",
        "",
        *sorted({"- " + "; ".join(r["photostim_location"]) for r in records}),
        "",
        "## Per session",
        "",
        "Units are left / right / without a hemisphere. Silenced by site is left / right / both / "
        "other. The training pool is the undisturbed correct performing trials. Draft rules are "
        "CE5 / CE6 / CE7 / CE8. StimTrials disagrees counts the trials whose StimTrials row "
        "disagrees with a nonzero code.",
        "",
        *_table(
            [
                "session",
                "mouse",
                "task",
                "units",
                "trials",
                "silenced",
                "silenced by site",
                "site readable",
                "training pool",
                "draft rules",
                "StimTrials disagrees",
            ],
            rows,
        ),
        "",
    ]
    (OUT / "chen_audit.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:20]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
