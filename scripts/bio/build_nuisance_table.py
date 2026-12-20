"""The nuisance table of the v2 toy, one row per session of Chen and of Inagaki (D-134, #143).

For each session, from its undisturbed trials only, computed the same way on both datasets
(``intention.bio.fit.reading``): the median units recording a trial, the training trials, the
reading error R and sigma of the tuned decode's multi-lag line, and the undisturbed drift after
subtracting blur, k - k_blur, the toy's measure of how still the ball sits. Beside them, the
light's onset from the delay's start, its time at full power and its ramp: for Chen measured
from each silenced trial's laser trace by rule C6, for Inagaki inferred from the label (D-38),
since Inagaki stores no trace. Pooled medians close each dataset. No drift is fitted beyond the
linear blur subtraction, no landscape, and no silenced trial's outcome is read.

Writes reports/bio/nuisance_table.md and reports/bio/runs/nuisance_table.json.gz.

    caffeinate -i uv run python scripts/bio/build_nuisance_table.py chen2021 inagaki2019

The run names the datasets it reads, both of those D-134 named, and refuses any other (D-389
item 1).
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named_datasets as nd

from intention.bio.data import chen2021
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, reading

OUT = REPO_ROOT / "reports" / "bio"
SPAN = {
    "chen2021": reading.CHEN_SAMPLE_S + reading.CHEN_DELAY_S,
    "inagaki2019": analysis_set.SAMPLE_S + analysis_set.DELAY_S,
}


def _light(session: Any, dataset: str, rows: Any) -> dict[str, float | None]:
    """The light's medians over the session's silenced trials of the analysis set: onset from
    the delay's start, time at full power and ramp. Timing only, never an outcome."""
    t = session.trials
    if dataset == "chen2021":
        silenced = t["perturbed"].astype(bool) & ~np.isin(np.arange(len(t)), rows["excluded"])
        onset = t["perturbation_onset_s_derived"] - t["t_delay_start"]
        full, ramp = t["perturbation_full_power_s_derived"], t["perturbation_ramp_s_derived"]
    else:
        silenced = np.zeros(len(t), dtype=bool)
        silenced[np.concatenate([rows["fit half"], rows["score half"]])] = True
        onset = t["perturbation_onset_s_inferred"] - t["t_delay_start"]
        full, ramp = t["perturbation_full_power_s_inferred"], t["perturbation_ramp_s_inferred"]
    out: dict[str, float | None] = {}
    for name, values in (("onset", onset), ("full", full), ("ramp", ramp)):
        v = values[silenced]
        v = v[np.isfinite(v)]
        out[name] = float(np.median(v)) if v.size else None
    return out


def one(job: tuple[str, str]) -> dict[str, Any]:
    dataset, path = job
    s = read_session(Path(path))
    if dataset == "chen2021":
        rows, removed = reading.chen_rows(s)
        excluded = np.flatnonzero(
            np.logical_or.reduce(list(chen2021.analysis_exclusions(s).values()))
        )
        light = _light(s, dataset, {"excluded": excluded})
    else:
        rows, removed = reading.inagaki_rows(s)
        aset = analysis_set.build(s)
        light = _light(s, dataset, aset.rows)
    sid = s.sidecar.session_id
    if rows.size < 20:
        return {"dataset": dataset, "session": sid, "failure": "too few trials",
                "trials": int(rows.size)}  # fmt: skip
    r = reading.reading_error(s, rows, dataset=dataset, span_s=SPAN[dataset])
    return {"dataset": dataset, **r, **light, "removed": removed}


HEADER = ("session", "units recording", "training", "R", "sigma", "k", "k_blur", "k - k_blur",
          "onset (s)", "full (s)", "ramp (s)")  # fmt: skip
KEYS = ("units_recording", "training", "R", "sigma", "k", "k_blur", "k_net", "onset", "full",
        "ramp")  # fmt: skip


def _median(records: list[dict[str, Any]], key: str) -> str:
    v = [r[key] for r in records if r.get(key) is not None and np.isfinite(r[key])]
    return _fmt(float(np.median(v))) if v else "none"


def _fmt(v: Any) -> str:
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "none"
    return f"{v:.3g}" if isinstance(v, float) else str(v)


NAMED = ("chen2021", "inagaki2019")
RULING = "D-134"


def main(argv: list[str]) -> int:
    names = nd.check_all(argv, NAMED, RULING)
    commit = git_commit(REPO_ROOT)
    jobs = [(d, str(p)) for d in names
            for p in sorted((PROCESSED_ROOT / d).glob("*.npz"))]  # fmt: skip
    with ProcessPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(one, jobs))
    OUT.joinpath("runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / "nuisance_table.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps({"commit": commit, "sessions": records}, indent=1, default=float))
    lines = [
        "# The nuisance table of the v2 toy",
        "",
        f"Built at commit {commit[:7]} by `scripts/bio/build_nuisance_table.py` (D-134, #143). "
        "One row per session of Chen and of Inagaki, each from its undisturbed trials only and "
        "computed the same way on both (`intention.bio.fit.reading`). The trials are each "
        "dataset's undisturbed correct and incorrect trials left by its exclusion rules, at its "
        "silenced trials' delay, 1.7 s for Chen and 2 s for Inagaki, with at least 40 units "
        "recording. Half the correct ones train the tuned decode, and the others' bins in the "
        "last 600 ms of the delay give the multi-lag line through lags 1 to 8.",
        "",
        "- units recording: the median, over the trials used, of the units recording a trial.",
        "- training: the trials that train the decode.",
        "- R: the reading error, half the multi-lag intercept, in the rescaled position's units "
        "squared, where the training trials end at -1 and +1.",
        "- sigma: the multi-lag noise, from the slope, per square root of a second. none where "
        "the slope is not positive (D-123).",
        "- k - k_blur: the undisturbed drift after subtracting blur, per second. k is the "
        "least-squares slope, with an intercept, of each step over dt on its start position on "
        "those bins, a pull to the centre when positive, and k_blur = R / (Var(z) dt) is the "
        "pull reading error alone gives (Amendment 2). Their difference is the pull blur does "
        "not account for, the toy's measure of how still the ball sits.",
        "- onset, full, ramp: the light's medians over the session's silenced trials of the "
        "analysis set, in seconds, onset from the delay's start. For Chen they are measured "
        "from each trial's laser trace by rule C6, which counts full power from 90% of the peak "
        "and the ramp down to 10%. For Inagaki they are inferred from the label, 0.6 s at full "
        "power and a 0.4 s ramp from the delay's start, since Inagaki stores no trace (D-38).",
        "",
        "No drift is fitted beyond that linear blur subtraction, no landscape, and no silenced "
        "trial's outcome is read.",
        "",
    ]
    for dataset, title in (("chen2021", "Chen 2021"), ("inagaki2019", "Inagaki 2019")):
        mine = [r for r in records if r["dataset"] == dataset]
        good = [r for r in mine if not r.get("failure") or r["failure"] == "noise"]
        lines += [
            f"## {title}",
            "",
            "| " + " | ".join(HEADER) + " |",
            "|" + "---|" * len(HEADER),
        ]
        for r in mine:
            if r.get("failure") and r["failure"] != "noise":
                cells = [r["session"], f"{r['failure']}, {r.get('trials', 0)} trials"]
                lines.append("| " + " | ".join(cells + [""] * (len(HEADER) - 2)) + " |")
                continue
            values = [r["session"], *[_fmt(r[k]) for k in KEYS]]
            lines.append("| " + " | ".join(values) + " |")
        medians = [_median(good, k) for k in KEYS]
        lines += [
            "| " + " | ".join([f"pooled median, {len(good)} sessions", *medians]) + " |",
            "",
        ]
        short = [r for r in mine if r.get("failure") and r["failure"] != "noise"]
        if short:
            lines += [
                f"{len(short)} sessions hold fewer than 20 such trials and have no row values.",
                "",
            ]
    (OUT / "nuisance_table.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:5]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
