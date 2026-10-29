"""Build the results note of the v2 Chen scoring from its record (#168).

Reads reports/bio/chen_fit/runs/score.json.gz and writes reports/bio/chen_fit/results_note.md.
Every number comes from the record. The first paragraph states the primary result as section 7
of prereg-bio1-v2 defines pass and fail, both parts, and the second sets the fixed-point count
beside the likelihood margin. The rest gives the tables, with no interpretation.

    uv run python scripts/bio/build_chen_results_note.py
"""

from __future__ import annotations

import gzip
import json
from typing import Any

import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import exploratory

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
RUN = OUT / "runs" / "score.json.gz"
SITES = {"alm_left": "left ALM", "alm_right": "right ALM", "alm_both": "both ALM"}
TASKS = {
    "Fully reversed task": "fully reversed",
    "Reversed contingency task": "reversed contingency",
    "Reversed tactile stimulus task": "reversed tactile stimulus",
}


def _f(x: Any, digits: int = 1) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "none"
    return f"{x:,.{digits}f}"


def _interval(m: dict[str, Any]) -> str:
    lo, hi = m["interval"]
    return f"{_f(m['margin'])} ({_f(lo)} to {_f(hi)})"


WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}


def _n(k: int) -> str:
    return WORDS.get(k, str(k))


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return out


def main() -> int:
    with gzip.open(RUN, "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    p = run["primary"]
    raw, pen, rule = p["raw"], p["penalised"], p["rule"]
    stable = [x for x in p["fixed_points"] if x["kind"] == "stable"]
    unstable = [x for x in p["fixed_points"] if x["kind"] == "unstable"]
    clear = {r: pen[r]["interval"][0] > 0 for r in ("single_well", "cue_driven")}
    first_part = "passes" if rule["clear_of_zero"] else "fails"
    second_part = "passes" if rule["two_wells"] and rule["data_both_sides"] else "fails"
    verdict = "passes" if rule["passes"] else "fails"
    third = stable[2] if len(stable) > 2 else None

    def word(ok: bool) -> str:
        return "clear of zero" if ok else "not clear of zero"

    para1 = (
        f"The store {verdict} the primary test of section 7 of prereg-bio1-v2, which it passes "
        "only on both parts of the rule together. Scored once at "
        f"{run['commit'][:7]} on {p['trials']:,} held-out silenced trials in {p['sessions']} "
        f"sessions, {p['pairs']:,} transitions, with 95% percentile intervals over 1,000 resamples "
        f"of sessions, its penalised margin is {_interval(pen['single_well'])} over single_well, "
        f"{word(clear['single_well'])}, and {_interval(pen['cue_driven'])} over cue_driven, "
        f"{word(clear['cue_driven'])}. So the first part, an interval wholly above zero against "
        f"every rival (D-153), {first_part}. The store's fitted drift holds {_n(len(stable))} "
        f"stable points and {_n(len(unstable))} unstable points, and the second part, as the toy "
        "applied it, "
        "asks for exactly two stable points with one unstable point between them, each with binned "
        f"data on both sides (D-152, D-155, D-163). So the second part {second_part}"
        + (
            ", although every stable point has binned data on both sides."
            if rule["data_both_sides"] and not rule["two_wells"]
            else "."
        )
    )
    points = _join([_f(x["position"], 2) for x in stable])
    upoints = _join([_f(x["position"], 3) for x in unstable])
    decided = (
        "Both parts fail, so each alone decides the fail: the first on cue_driven's interval, "
        "the second on the count of stable points."
        if first_part == "fails" and second_part == "fails"
        else (
            "The first part decides it." if first_part == "fails" else "The second part decides it."
        )
        if verdict == "fails"
        else "Neither part fails."
    )
    para2 = (
        f"Beside the likelihood margin, raw {_interval(raw['single_well'])} over single_well and "
        f"{_interval(raw['cue_driven'])} over cue_driven, the store's fit holds {_n(len(stable))} "
        f"stable points, at {points}, and {_n(len(unstable))} unstable points, at {upoints}. "
        f"{decided}"
    )
    if third is not None:
        para2 += (
            f" The third stable point, at {_f(third['position'], 2)}, "
            f"{_f(third['from_upper_edge'], 2)} from the range's upper edge, with "
            f"{third['bins_below']} populated bins below it and {third['bins_above']} above, is "
            "reported as found. It was seen on the fit half before the tag (section 7)."
        )
    lo, hi = p["range"]
    lines = [
        "# Chen, the v2 held-out score: results",
        "",
        para1,
        "",
        para2,
        "",
        "## The primary result",
        "",
        "The store's pooled held-out path log-likelihood less each rival's, summed over the "
        f"{p['sessions']} sessions, raw and less the store's effective degrees of freedom over the "
        f"rival's, the store's {p['edf']['store']} against single_well's {p['edf']['single_well']} "
        f"and cue_driven's {p['edf']['cue_driven']}, with each margin's 95% percentile interval "
        "over 1,000 resamples of sessions, the fit held fixed.",
        "",
        *_table(
            ["rival", "raw margin", "edf difference", "penalised margin", "clear of zero"],
            [
                [
                    r,
                    _interval(raw[r]),
                    f"{p['penalty'][r]:g}",
                    _interval(pen[r]),
                    "yes" if clear[r] else "no",
                ]
                for r in ("single_well", "cue_driven")
            ],
        ),
        "",
        "## The pass rule's second part",
        "",
        f"The store's fixed points inside the range of {_f(lo, 2)} to {_f(hi, 2)}, with each one's "
        "distance from the range's edges and D-155's count of populated bins, at least 20 pairs, "
        "centred below and above it. Read as the toy applied it (`routes.filtered.two_wells`), the "
        f"second part asks for exactly two stable points and one unstable point between them: "
        f"{'met' if rule['two_wells'] else 'not met'}. Data on both sides of every stable point: "
        f"{'yes' if rule['data_both_sides'] else 'no'}.",
        "",
        *_table(
            [
                "kind",
                "position",
                "from the lower edge",
                "from the upper edge",
                "bins below",
                "bins above",
                "data on both sides",
            ],
            [
                [
                    x["kind"],
                    _f(x["position"], 3),
                    _f(x["from_lower_edge"], 2),
                    _f(x["from_upper_edge"], 2),
                    x["bins_below"],
                    x["bins_above"],
                    "yes" if x["both_sides"] else "no",
                ]
                for x in p["fixed_points"]
            ],
        ),
        "",
        "## By site and power",
        "",
        "Each site is its own condition at its own power, the median of the scored trials' "
        "measured peaks. The penalty belongs to the shared fit and is not split by site. A site is "
        "set against section 9's minimum of 30 sessions and 2,074 scored trials on its own.",
        "",
        *_table(
            [
                "site",
                "power (mW)",
                "sessions",
                "scored trials",
                "transitions",
                "store less single_well",
                "store less cue_driven",
                "against the minimum",
            ],
            [
                [
                    SITES[s],
                    _f(c["power_mw"], 2),
                    c["sessions"],
                    f"{c['trials']:,}",
                    f"{c['pairs']:,}",
                    _f(c["over single_well"]),
                    _f(c["over cue_driven"]),
                    c["against the minimum"],
                ]
                for s, c in p["conditions"].items()
            ],
        ),
        "",
        "## Per session",
        "",
        "Each session's raw contribution, the store's held-out path log-likelihood less each "
        f"rival's, ordered by the margin over {pen['best_rival']}, the rival with the smaller "
        "penalised pooled margin.",
        "",
        *_table(
            [
                "session",
                "scored trials",
                "transitions",
                "store less single_well",
                "store less cue_driven",
            ],
            [
                [
                    x["session"],
                    x["trials"],
                    f"{x['pairs']:,}",
                    _f(x["over single_well"]),
                    _f(x["over cue_driven"]),
                ]
                for x in p["per_session"]
            ],
        ),
        "",
        "## Secondary outcomes",
        "",
        "### The reversed-task secondary",
        "",
        "cue_driven as fitted on the primary set, scored on each reversed session's score half "
        "with each trial's drift chosen by its instructed lick and, apart, by its pole position "
        "through "
        "the task's mapping (decision 19, T-C21). The margin is the lick-indexed score less the "
        "cue-indexed, summed over sessions, with its 95% percentile interval over 1,000 resamples "
        "of sessions. It is descriptive, with no pass rule (D-160, D-162).",
        "",
    ]
    rv = run["reversed"]
    rows = [
        [
            TASKS[t],
            rv[t]["sessions"],
            f"{rv[t]['trials']:,}",
            _interval(rv[t]),
            rv[t]["against the minimum"],
        ]
        for t in TASKS
    ]
    pooled = rv["pooled"]
    rows.append(
        [
            "pooled, fully reversed and reversed contingency",
            pooled["sessions"],
            f"{pooled['trials']:,}",
            _interval(pooled),
            pooled["against the minimum"],
        ]
    )
    lines += _table(
        [
            "task",
            "sessions",
            "scored trials",
            "lick-indexed less cue-indexed",
            "against the minimum",
        ],
        rows,
    )
    failed = ", ".join(f"{x['session']}, {x['failure']}" for x in rv["failures"]) or "none"
    lines += [
        "",
        f"Reversed-task sessions without a score: {failed}.",
        "",
        "### The recovery endpoint, on the fit half",
        "",
        "From the end of full power to the centre of the first 50 ms bin whose selectivity on the "
        "fit half reaches 80% of the undisturbed drift trials', the mean over the sessions that "
        "recover and its standard error from 1,000 bootstrap resamples, each site its own "
        "condition. A session is read when it holds two trials a side at the site (v1 section 7, "
        "D-161).",
        "",
    ]
    rec = run["secondary"]["recovery"]
    lines += _table(
        ["site", "sessions read", "sessions that recover", "mean (s)", "s.e.m. (s)"],
        [
            [
                SITES[s],
                r["sessions with the site"],
                r["sessions that recover"],
                _f(r["mean_s"], 3),
                _f(r["sem_s"], 3),
            ]
            for s, r in rec.items()
        ],
    )
    bim = run["secondary"]["bimodality"]
    lines += [
        "",
        "### Bimodality",
        "",
        f"On the undisturbed correct drift trials, {bim['endpoints']:,} endpoints, the mean over "
        "the last 100 ms of the delay, each session's right median at 1 and left median at 0: a "
        f"share of {bim['share']:.3f} between 0.25 and 0.75 (v1 section 7, D-161).",
        "",
        "### Lifetime",
        "",
        f"Not defined as registered. Section 7 times first passage between the store's two stable "
        f"points, and v1 computed lifetime only for a store with exactly two. The store holds "
        f"{_n(len(stable))}.",
        "",
        "### Margin in the decoder's coordinate, descriptive",
        "",
        "Not defined as registered, for the same reason: the margin is read for a store with two "
        f"stable points and a ridge between them, and the store holds {_n(len(stable))}.",
        "",
        "## The run",
        "",
        f"Scored once by `scripts/bio/score_chen.py` at {run['commit']}, started {run['started']} "
        f"and finished {run['finished']}, in {run['seconds']} s, after Aarushi wrote score. The v2 "
        f"held-out list's SHA-256 as read at scoring was `{run['list_sha256']}`, D-157's. The "
        f"models are the fit's of {run['fit_commit'][:7]}, rebuilt from its record with the same "
        "fixed points, and each session's sigma matched the fit record's. No outcome of a silenced "
        "trial was read. The record is `reports/bio/chen_fit/runs/score.json.gz`, and the tag "
        "bio1-chen-scored marks the commit (D-165). <!-- pragma: allowlist secret -->",
        "",
        *exploratory.delay_prediction_lines(
            "## Exploratory: Chen's lifetime carried to Inagaki's random delays"
        ),
    ]
    (OUT / "results_note.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {(OUT / 'results_note.md').relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
