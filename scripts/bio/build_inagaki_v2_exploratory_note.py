"""Build the note of the exploratory v2 read on Inagaki from its record (#178). Exploratory: it
reports the read and declares no pass or fail.

Reads reports/bio/inagaki_v2_exploratory/runs/exploratory_read.json.gz and writes
reports/bio/inagaki_v2_exploratory/exploratory_note.md.

    uv run python scripts/bio/build_inagaki_v2_exploratory_note.py
"""

from __future__ import annotations

import gzip
import json
from typing import Any

from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "inagaki_v2_exploratory"
MINIMUM_SESSIONS, MINIMUM_TRIALS = 30, 2074


def _iv(m: dict[str, Any]) -> str:
    lo, hi = m["interval"]
    return f"{m['margin']:.1f} ({lo:.1f} to {hi:.1f})"


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def main() -> int:
    with gzip.open(OUT / "runs" / "exploratory_read.json.gz", "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    raw, pen, rule = run["raw"], run["penalised"], run["rule"]
    scored = run["scored"]
    trials = sum(s["trials"] for s in scored)
    pairs = sum(s["pairs"] for s in scored)
    failed = [s for s in run["sessions"] if s["failure"]]
    stable = [p for p in run["fixed_points"] if p["kind"] == "stable"]
    unstable = [p for p in run["fixed_points"] if p["kind"] == "unstable"]
    below = len(scored) < MINIMUM_SESSIONS or trials < MINIMUM_TRIALS
    cond: dict[str, dict[str, float]] = {}
    for s in scored:
        for power, c in s["conditions"].items():
            d = cond.setdefault(
                power,
                {
                    "sessions": 0,
                    "trials": 0,
                    "pairs": 0,
                    "store": 0.0,
                    "single_well": 0.0,
                    "cue_driven": 0.0,
                },
            )
            d["sessions"] += int(c["trials"] > 0)
            for k in ("trials", "pairs", "store", "single_well", "cue_driven"):
                d[k] += c[k]
    lo, hi = run["range"]
    lines = [
        "# Exploratory: v2's instrument read on Inagaki 2019",
        "",
        "Exploratory, as section 10 of prereg-bio1-v2 registers it (D-135), and labelled so "
        "because v1 already used Inagaki's held-out trials (D-131). It is a read, not a test, and "
        "declares "
        "no pass or fail. The sessions, trials and halves are v1's, with v1's inferred light off, "
        "and the instrument is v2's as the Chen fit ran it. Run by "
        f"`scripts/bio/inagaki_v2_exploratory.py` at {run['commit'][:7]} in {run['seconds']:.0f} s "
        "and written up by `scripts/bio/build_inagaki_v2_exploratory_note.py`.",
        "",
        f"Of {len(run['sessions'])} sessions with silenced trials in v1's analysis set, "
        f"{len(scored)} have a sigma. Without one: "
        + ", ".join(f"{s['session']}" for s in failed)
        + ". The first two had none in v1 either. v2's instrument reads sigma from the "
        "undisturbed drift trials alone, as the nuisance table does, which gives HI152_060718 none "
        "as well, where v1's fit read it from its own fitting bins and found one. The score half "
        "holds "
        f"{trials} trials and {pairs:,} transitions, "
        + (
            f"below the minimum of section 9, {MINIMUM_SESSIONS} sessions and "
            f"{MINIMUM_TRIALS:,} scored trials."
            if below
            else "at or above the minimum of section 9."
        ),
        "",
        "## The margins",
        "",
        "The store's held-out path log-likelihood less each rival's, summed over the sessions, raw "
        f"and less the store's effective degrees of freedom over the rival's, the store's "
        f"{run['edf']['store']} against single_well's {run['edf']['single_well']} and "
        f"cue_driven's {run['edf']['cue_driven']}, with 95% percentile intervals over 1,000 "
        "resamples of sessions.",
        "",
        *_table(
            ["rival", "raw margin", "edf difference", "penalised margin", "clear of zero"],
            [
                [
                    r,
                    _iv(raw[r]),
                    f"{run['penalty'][r]:g}",
                    _iv(pen[r]),
                    "yes" if pen[r]["interval"][0] > 0 else "no",
                ]
                for r in ("single_well", "cue_driven")
            ],
        ),
        "",
        "## The two counts, read as the toy applied them",
        "",
        f"The penalised interval clear of zero against every rival: "
        f"{'yes' if rule['clear_of_zero'] else 'no'}. Exactly two stable points with one unstable "
        f"point between them: {'yes' if rule['two_wells'] else 'no'}. Binned data on both sides of "
        f"each stable point: {'yes' if rule['data_both_sides'] else 'no'}. The store's fit holds "
        f"{len(stable)} stable points and {len(unstable)} unstable, inside the range of "
        f"{lo:.2f} to {hi:.2f}.",
        "",
        *_table(
            [
                "kind",
                "position",
                "from the lower edge",
                "from the upper edge",
                "bins below",
                "bins above",
            ],
            [
                [
                    p["kind"],
                    f"{p['position']:.3f}",
                    f"{p['from_lower_edge']:.2f}",
                    f"{p['from_upper_edge']:.2f}",
                    p["bins_below"],
                    p["bins_above"],
                ]
                for p in run["fixed_points"]
            ],
        ),
        "",
        "## By power",
        "",
        *_table(
            [
                "power",
                "sessions",
                "scored trials",
                "transitions",
                "store less single_well",
                "store less cue_driven",
            ],
            [
                [
                    f"{p} mW",
                    d["sessions"],
                    d["trials"],
                    f"{d['pairs']:,}",
                    f"{d['store'] - d['single_well']:.1f}",
                    f"{d['store'] - d['cue_driven']:.1f}",
                ]
                for p, d in sorted(cond.items())
            ],
        ),
        "",
        "## The fit",
        "",
        *_table(
            ["shape", "edf", "log-likelihood on the fitting trials", "evaluations", "converged"],
            [
                [
                    m,
                    run["shapes"]["edf"][m],
                    f"{run['shapes']['log_likelihood'][m]:,.1f}",
                    run["shapes"]["evaluations"][m],
                    "yes" if run["shapes"]["converged"][m] else "no",
                ]
                for m in ("store", "single_well", "cue_driven")
            ],
        ),
        "",
        "No outcome of a silenced trial was read. v1's held-out list, whose SHA-256 the run "
        f"read as `{run['v1_list_sha256']}`, gave the halves.",
        "",
    ]
    (OUT / "exploratory_note.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {(OUT / 'exploratory_note.md').relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
