"""D-222: Inagaki 2019 reproduced with the authors' own method on our loaded data, reading what
the authors read: no per-trial decode, no filter and no held-out outcome.

The method is the preprint's, bioRxiv 10.1101/203448 v3 (S-I1), quoted in the note this writes:
the coding direction from a random 20% of unperturbed correct trials, contra minus ipsi, averaged
over the last 600 ms of the delay and normalised by its norm, the remaining trials projected onto
it, each session's projections normalised so the ipsi median of unperturbed correct endpoints is 0
and the contra median 1, trials pooled over sessions, and recovery as the first time bin after the
light's full power when the silenced trials' selectivity reaches 80% of the control's. The rates
are the repository's reproduction module's (``reproduction.inagaki``): 100 ms windows ending every
10 ms.

What it reads. The 20 fixed-delay sessions, every trial through the lock, so that every listed
silenced trial's outcome reads locked and none is read. Unperturbed trials with a response, correct
or incorrect, the authors' codes 1 to 4, and silenced trials of the early bilateral light at 0.2
and 0.3 mW, whatever their outcome, each with the 2 s delay and every unit of the session covering
it (T-I18). Contra is lick-right and ipsi lick-left, as the preprint's Figure 2 legend defines them.

What it reports, pooled over sessions with 95% intervals over 1,000 resamples of sessions: the
trial-averaged projections through the trial, the recovery of selectivity after light off, the
endpoint distributions and medians, and the push's size along the coding direction as a share of
the choice separation at light off and at the go cue.

Writes reports/bio/inagaki_reproduction_d222.md and its run file.

    uv run python scripts/bio/reproduce_inagaki_d222.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.reproduction import inagaki as rep

OUT = REPO_ROOT / "reports" / "bio"
SEED, RESAMPLES = 20261030, 1000
SPAN_S = 3.15  # the sample's start to the go cue: a 1.15 s sample and the 2 s delay
DELAY_S, FULL_S, RAMP_S = 2.0, 0.6, 0.4
POWERS = (0.2, 0.3)
LIGHT_OFF = -DELAY_S + FULL_S + RAMP_S  # seconds before the go cue
HIST = np.round(np.arange(-0.5, 1.5001, 0.1), 2)
#: The preprint's words, bioRxiv 10.1101/203448 v3, read on 30 October 2026 from its full text.
QUOTES = (
    ("Methods, Coding direction analysis", "For each neuron, we calculated average spike rates in "
     "the contra and ipsi trials separately"),
    ("Methods, Coding direction analysis", "We averaged wt during the last 600 ms of the delay "
     "epoch and normalized by its own norm to obtain the CD."),
    ("Methods, Coding direction analysis", "We calculated CD based on randomly selected 20 % of "
     "unperturbed correct trials."),
    ("Methods, Coding direction analysis", "To obtain trajectories along CD, we projected the "
     "spike rate in the remaining trials to the CD as an inner product."),
    ("Methods, Coding direction analysis", "We calculated the median of each distribution (contra "
     "and ipsi) in unperturbed correct trials."),
    ("Methods, Coding direction analysis", "The projection to CD was normalized by the difference "
     "of these two medians (ipsi peak at 0; contra peak at 1)"),
    ("Methods, Coding direction analysis", "For Fig. 6e-h, and Extended Data Fig. 9e-g, we pooled "
     "trials from all sessions (with preparatory cells)"),
    ("Methods, Coding direction analysis", "To analyze CD trajectories in incorrect trials, for "
     "Fig. 6 and Extended Data Fig. 9, we only analyzed sessions with more than 5 preparatory "
     "neurons"),
    ("Methods, Extracellular recording data analysis", "Spikes were averaged over 100 ms with a 1 "
     "ms sliding window."),
    ("Methods, Extracellular recording data analysis", "(600 ms after the onset of "
     "photoinhibition, see main text), we looked for the first time bin when selectivity in "
     "photoinhibition trials reached 80 % of the control selectivity."),
    ("Methods, Photoinhibition (T-I29)", "we photostimulated for 0.6 s (40 Hz photostimulation "
     "with a sinusoidal temporal profile) with 0.4 s ramping down, starting at the beginning of "
     "the delay epoch"),
    ("Figure 2 legend", "Blue, contra trials (correct lick-right trials); red, ipsi trials "
     "(correct lick-left trials)."),
    ("Figure 6 legend, e", "Trajectories along CD. Grand mean trajectories of unperturbed correct "
     "trials (left)."),
    ("Figure 6 legend, g and h", "Distribution of endpoints in e. ... Median of the endpoint "
     "distributions in g."),
    ("Results", "selectivity recovered (784 ± 259 ms, mean ± s.e.m.) to the trajectories of "
     "unperturbed trials on average"),
    ("Results", "Endpoints of activity along CD were discrete for both perturbed and unperturbed "
     "trials with peaks at identical locations"),
    ("Results, page 9 (T-I30)", "(Performance, 87.0 ± 8.4 %, mean ± s.d.)"),
)  # fmt: skip
#: The trial groups pooled over sessions.
GROUPS = (
    "unperturbed correct, contra", "unperturbed correct, ipsi",
    "unperturbed incorrect, licked right", "unperturbed incorrect, licked left",
    "unperturbed, instructed right", "unperturbed, instructed left",
    "0.2 mW, instructed right", "0.2 mW, instructed left",
    "0.3 mW, instructed right", "0.3 mW, instructed left",
)  # fmt: skip


def fixed_delay_sessions() -> list[Path]:
    out = []
    for npz in sorted((PROCESSED_ROOT / "inagaki2019").glob("*.npz")):
        side = json.loads(npz.with_suffix(".json").read_text(encoding="utf-8"))
        if "/FixedDelayTask/" in side["source_files"][0]["path"]:
            out.append(npz)
    return out


def analyse(job: tuple[int, str]) -> dict[str, Any]:
    index, path = job
    s = read_session(Path(path))
    t = s.trials
    n_units = len(s.units)
    covered = t["units_recording"] == n_units
    delay_ok = np.abs(t["delay_length_s"] - DELAY_S) <= 0.01
    perturbed = t["perturbed"].astype(bool)
    responded = np.isin(t["outcome"], ["correct", "incorrect"])
    unp = ~perturbed & responded & covered & delay_ok
    onset = t["perturbation_onset_s_inferred"] - t["t_delay_start"]
    early = np.isfinite(onset) & (np.abs(onset) < 1e-3)
    power = np.round(np.asarray(t["perturbation_power"], dtype=float), 3)
    sil = perturbed & (t["perturbation_site"] == "alm_both") & early & np.isin(power, POWERS)
    sil &= covered & delay_ok
    if np.any(t["outcome"][sil] != "locked"):
        raise RuntimeError(f"{s.sidecar.session_id}: a silenced trial's outcome is not locked")
    right = t["lick_side_instructed"] == "right"
    correct = t["outcome"] == "correct"
    rng = np.random.default_rng([SEED, index])
    pool = np.flatnonzero(unp & correct)
    cd_rows = np.sort(rng.choice(pool, size=round(rep.CD_SHARE * pool.size), replace=False))
    rest = np.setdiff1d(np.flatnonzero(unp | sil), cd_rows)
    rows = np.concatenate([cd_rows, rest])
    e = rep.window_ends(-SPAN_S + rep.WINDOW_S, 0.0)
    rates = rep.window_rates(
        s.spike_time_s, s.spike_trial_id, s.spike_unit_index, t["trial_id"][rows],
        n_units=n_units, ends=t["t_go"][rows][:, None] + e[None, :],
    )  # fmt: skip
    last = e - rep.WINDOW_S >= -rep.CD_LAST_S - 1e-9
    n_cd = cd_rows.size
    cd = rep.coding_direction(rates[:, :n_cd], right[cd_rows], last)
    proj = rep.project(rates[:, n_cd:], cd)
    u, r, c = unp[rest], right[rest], correct[rest]
    lick_right = t["lick_side_actual"][rest] == "right"
    ends = rep.endpoint_medians(proj[u & c, -1], r[u & c])
    norm = ends.normalise(proj)
    p = power[rest]
    sv = sil[rest]
    masks = {
        GROUPS[0]: u & c & r, GROUPS[1]: u & c & ~r,
        GROUPS[2]: u & ~c & lick_right, GROUPS[3]: u & ~c & ~lick_right,
        GROUPS[4]: u & r, GROUPS[5]: u & ~r,
        GROUPS[6]: sv & (p == 0.2) & r, GROUPS[7]: sv & (p == 0.2) & ~r,
        GROUPS[8]: sv & (p == 0.3) & r, GROUPS[9]: sv & (p == 0.3) & ~r,
    }  # fmt: skip
    control = rep.selectivity(norm[u], r[u])
    recovery = {}
    for pw in POWERS:
        mine = sv & (p == pw)
        if min(int(np.sum(mine & r)), int(np.sum(mine & ~r))) < 2:
            continue
        sel = rep.selectivity(norm[mine], r[mine])
        recovery[f"{pw:g}"] = rep.recovery_time(sel, control, e, -DELAY_S + FULL_S)
    return {
        "session": s.sidecar.session_id,
        "units": n_units,
        "cd_trials": int(n_cd),
        "performance": float(np.mean(correct[unp])),
        "groups": {
            g: {
                "n": int(m.sum()),
                "sum": norm[m].sum(axis=0).tolist(),
                "endpoints": norm[m, -1].tolist(),
            }
            for g, m in masks.items()
        },
        "recovery": recovery,
    }


def _ci(x: Any) -> list[float]:
    lo, hi = np.nanpercentile(np.asarray(x, dtype=float), [2.5, 97.5])
    return [float(lo), float(hi)]


def curves(sessions: list[dict[str, Any]], picks: Any = None) -> dict[str, np.ndarray]:
    use = sessions if picks is None else [sessions[i] for i in picks]
    out = {}
    for g in GROUPS:
        n = sum(s["groups"][g]["n"] for s in use)
        total = np.sum([s["groups"][g]["sum"] for s in use], axis=0)
        out[g] = total / n if n else np.full(len(total), np.nan)
    return out


def shares(c: dict[str, np.ndarray], col: int) -> dict[str, float]:
    """Each silenced group's mean shift from the unperturbed trials of its instructed side, toward
    the other side, as a share of the unperturbed sides' separation at the window ``col``."""
    sep = c[GROUPS[4]][col] - c[GROUPS[5]][col]
    out = {"separation": float(sep)}
    for pw in ("0.2", "0.3"):
        out[f"{pw} mW, instructed right"] = float(
            (c[GROUPS[4]][col] - c[f"{pw} mW, instructed right"][col]) / sep
        )
        out[f"{pw} mW, instructed left"] = float(
            (c[f"{pw} mW, instructed left"][col] - c[GROUPS[5]][col]) / sep
        )
    return out


def recovery_pooled(c: dict[str, np.ndarray], e: np.ndarray) -> dict[str, float | None]:
    control = c[GROUPS[4]] - c[GROUPS[5]]
    return {
        pw: rep.recovery_time(
            c[f"{pw} mW, instructed right"] - c[f"{pw} mW, instructed left"], control, e,
            -DELAY_S + FULL_S,
        )
        for pw in ("0.2", "0.3")
    }  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    paths = fixed_delay_sessions()
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(analyse, list(enumerate(map(str, paths)))))
    e = rep.window_ends(-SPAN_S + rep.WINDOW_S, 0.0)
    off_col = int(np.argmin(np.abs(e - rep.WINDOW_S / 2 - LIGHT_OFF)))
    go_col = e.size - 1
    c = curves(got)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(got), size=(RESAMPLES, len(got)))
    boot_c = [curves(got, d) for d in draws]
    marks = {
        "sample start": -SPAN_S + rep.WINDOW_S / 2,
        "delay start": -DELAY_S,
        "full power ends": -DELAY_S + FULL_S,
        "light off": LIGHT_OFF,
        "go cue": -0.05,
    }
    cols = {k: int(np.argmin(np.abs(e - rep.WINDOW_S / 2 - v))) for k, v in marks.items()}
    table = {
        g: {k: {"value": float(c[g][col]), "interval": _ci([b[g][col] for b in boot_c])}
            for k, col in cols.items()}
        for g in GROUPS
    }  # fmt: skip
    push = {}
    for name, col in (("light off", off_col), ("go cue", go_col)):
        point = shares(c, col)
        boot = [shares(b, col) for b in boot_c]
        push[name] = {
            k: {"value": v, "interval": _ci([b[k] for b in boot])} for k, v in point.items()
        }
    rec_sessions = {}
    for pw in ("0.2", "0.3"):
        times = [s["recovery"].get(pw) for s in got if pw in s["recovery"]]
        done = np.array([x for x in times if x is not None])
        mean, sem = rep.bootstrap_sem(done, RESAMPLES, SEED) if done.size else (None, None)
        rec_sessions[pw] = {"sessions": len(times), "recovered": int(done.size), "mean_s": mean,
                            "sem_s": sem}  # fmt: skip
    per_session = [float(np.mean(v)) for s in got
                   if (v := [x for x in s["recovery"].values() if x is not None])]  # fmt: skip
    rec_all = rep.bootstrap_sem(np.array(per_session), RESAMPLES, SEED)
    rec_pool = recovery_pooled(c, e)
    endpoints = {}
    for g in GROUPS:
        x = np.concatenate([np.asarray(s["groups"][g]["endpoints"]) for s in got])
        boot_med = [np.median(np.concatenate([np.asarray(got[i]["groups"][g]["endpoints"])
                                              for i in d])) for d in draws[:200]]  # fmt: skip
        endpoints[g] = {
            "trials": int(x.size), "median": float(np.median(x)), "median_interval": _ci(boot_med),
            "middle_share": float(np.mean((x > 0.25) & (x < 0.75))),
            "histogram": np.histogram(np.clip(x, HIST[0], HIST[-1] - 1e-9), bins=HIST)[0].tolist(),
        }  # fmt: skip
    perf = np.array([s["performance"] for s in got])
    result = {
        "commit": commit, "sessions": [{k: s[k] for k in ("session", "units", "cd_trials",
                                                           "performance", "recovery")}
                                        | {"n": {g: s["groups"][g]["n"] for g in GROUPS}}
                                        for s in got],
        "times_s": (e - rep.WINDOW_S / 2).tolist(), "curves": {g: c[g].tolist() for g in GROUPS},
        "table": table, "push": push, "recovery_sessions": rec_sessions,
        "recovery_per_session_pooled": {"sessions": len(per_session), "mean_s": rec_all[0],
                                        "sem_s": rec_all[1]},
        "recovery_grand_mean": rec_pool, "endpoints": endpoints,
        "histogram_edges": HIST.tolist(),
        "performance": {"mean": float(perf.mean()), "sd": float(perf.std(ddof=1))},
    }  # fmt: skip
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(
        OUT / "runs" / "inagaki_reproduction_d222.json.gz", "wt", encoding="utf-8"
    ) as fh:
        fh.write(json.dumps(result) + "\n")
    write_note(result)
    return 0


def _pc(x: float) -> str:
    return f"{100 * x:.1f}%"


def _v(x: dict[str, Any], f: str = "+.3f") -> str:
    return f"{x['value']:{f}} ({x['interval'][0]:{f}} to {x['interval'][1]:{f}})"


def write_note(r: dict[str, Any]) -> None:
    sessions = r["sessions"]
    n = {g: sum(s["n"][g] for s in sessions) for g in GROUPS}
    lines = [
        "# D-222: Inagaki 2019 reproduced with the authors' method",
        "",
        f"Built by `scripts/bio/reproduce_inagaki_d222.py` at {r['commit'][:7]}, on our loaded "
        f"data, the {len(sessions)} fixed-delay sessions, reading what the authors read: spikes "
        "projected on a coding direction, with no per-trial decode, no filter and no held-out "
        "outcome. Every listed silenced trial's outcome reads locked and none is read. Intervals "
        "are 95% over 1,000 resamples of sessions.",
        "",
        "## The method, in the authors' words",
        "",
        "From bioRxiv 10.1101/203448 v3, read on 30 October 2026. Each line is one passage, "
        "verbatim.",
        "",
        *[f'- {where}: "{text}"' for where, text in QUOTES],
        "",
        "## Differences from the authors' method",
        "",
        "- Silenced trials are read whatever their outcome, since every listed silenced trial's "
        "outcome is locked. So they are not split into correct and incorrect as Figure 6e splits "
        "them, and they are not restricted to trials with a response, the authors' codes 1 to 4, "
        "as the unperturbed trials are. Their groups are by instructed side.",
        "- Every unit of each session enters, and every session, where the authors pooled "
        "sessions with preparatory cells and read incorrect trials only in sessions with more "
        "than 5 preparatory neurons. The preprint's definition of a preparatory cell was not read "
        "here.",
        "- Rates are 100 ms windows ending every 10 ms, where the authors slid the window by 1 ms. "
        "Each window covers the 100 ms before its end, and the preprint does not say where its "
        "window sits.",
        "- Only trials that every unit of the session covers are kept (T-I18). The authors' "
        "handling of units that do not span the session is not stated.",
        "- The 20% of unperturbed correct trials that build the coding direction are our own "
        "seeded draw, not the authors'.",
        "- The powers, 0.2 and 0.3 mW, come from the data's trial labels (T-I05). The preprint's "
        'text names no power for this light and describes it by activity, "median activity 20 ~ '
        '60 % of baseline".',
        "- Recovery's control selectivity is the unperturbed trials with a response by instructed "
        "side, and a silenced condition's selectivity is its trials by instructed side, as the "
        "Stage 2 reproduction read them (D-105). The preprint does not name the trials of either.",
        "- Contra is lick-right and ipsi lick-left, as the Figure 2 legend defines them, so the "
        "recording hemisphere, which the files do not give (T-I13), does not enter.",
        "",
        "## Their stated numbers beside ours",
        "",
        "| quantity | theirs | ours |",
        "|---|---|---|",
        f"| performance on unperturbed trials | 87.0% ± 8.4% (mean ± s.d.) | "
        f"{_pc(r['performance']['mean'])} ± {_pc(r['performance']['sd'])} over "
        f"{len(sessions)} sessions |",
        f"| recovery time after the light | 784 ± 259 ms (mean ± s.e.m.), powers not named | "
        f"{1000 * r['recovery_per_session_pooled']['mean_s']:.0f} ± "
        f"{1000 * r['recovery_per_session_pooled']['sem_s']:.0f} ms over "
        f"{r['recovery_per_session_pooled']['sessions']} sessions, each session's mean over its "
        "powers |",
        '| endpoints | "discrete for both perturbed and unperturbed trials with peaks at '
        'identical locations" | the medians below |',
        "",
        "## Trial-averaged projections along the coding direction",
        "",
        "Normalised so the ipsi median of unperturbed correct endpoints is 0 and the contra median "
        "1, trials pooled over sessions, as Figure 6e. Times are the windows' centres.",
        "",
        "| trials | n | sample start | delay start | full power ends | light off | go cue |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {g} | {n[g]} | "
            + " | ".join(
                _v(r["table"][g][k], "+.2f")
                for k in ("sample start", "delay start", "full power ends", "light off", "go cue")
            )
            + " |"
            for g in GROUPS
        ],
        "",
        "## Recovery along the coding direction after the light",
        "",
        "From the end of full power, 0.6 s after the light's onset, to the first window whose "
        "silenced selectivity reaches 80% of the control's.",
        "",
        "| power | sessions | recovered | mean ± s.e.m. over sessions | from the grand-mean "
        "selectivity |",
        "|---|---|---|---|---|",
        *[
            f"| {pw} mW | {x['sessions']} | {x['recovered']} | "
            + (
                f"{1000 * x['mean_s']:.0f} ± {1000 * x['sem_s']:.0f} ms"
                if x["mean_s"] is not None
                else "none"
            )
            + " | "
            + (
                f"{1000 * r['recovery_grand_mean'][pw]:.0f} ms"
                if r["recovery_grand_mean"][pw] is not None
                else "not reached by the go cue"
            )
            + " |"
            for pw, x in r["recovery_sessions"].items()
        ],
        "",
        "## Endpoints after bilateral silencing, against Figure 6g and 6h",
        "",
        "The endpoint is the window ending at the go cue. The middle share is the share between "
        "0.25 and 0.75.",
        "",
        "| trials | n | median | middle share |",
        "|---|---|---|---|",
        *[
            f"| {g} | {x['trials']} | {x['median']:+.2f} ({x['median_interval'][0]:+.2f} to "
            f"{x['median_interval'][1]:+.2f}) | {_pc(x['middle_share'])} |"
            for g, x in r["endpoints"].items()
        ],
        "",
        "Counts in bins of 0.1, the end bins holding everything beyond -0.5 and 1.5.",
        "",
        "| bin | " + " | ".join(GROUPS[k] for k in (0, 1, 6, 7, 8, 9)) + " |",
        "|---|" + "---|" * 6,
        *[
            f"| {r['histogram_edges'][i]:+.1f} to {r['histogram_edges'][i + 1]:+.1f} | "
            + " | ".join(str(r["endpoints"][GROUPS[k]]["histogram"][i]) for k in (0, 1, 6, 7, 8, 9))
            + " |"
            for i in range(len(r["histogram_edges"]) - 1)
        ],
        "",
        "## The push along the coding direction",
        "",
        "Each silenced group's mean shift from the unperturbed trials of its instructed side, "
        "toward the other side, as a share of the two unperturbed sides' separation at the same "
        "time. Light off is the window centred on the end of the ramp, 1.0 s into the delay, and "
        "the go cue the window ending at it.",
        "",
        "| trials | at light off | at the go cue |",
        "|---|---|---|",
        f"| the unperturbed sides' separation | {_v(r['push']['light off']['separation'], '.2f')} "
        f"| {_v(r['push']['go cue']['separation'], '.2f')} |",
        *[
            f"| {k} | {_v(r['push']['light off'][k], '+.2f')} | "
            f"{_v(r['push']['go cue'][k], '+.2f')} |"
            for k in r["push"]["light off"]
            if k != "separation"
        ],
        "",
    ]
    (OUT / "inagaki_reproduction_d222.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[30:]))


if __name__ == "__main__":
    sys.exit(main())
