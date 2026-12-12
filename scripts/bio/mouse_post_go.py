"""The post-go reading (`docs/bio/2026-12-01_b1_b2_spec.md`, its B2, D-286): the mouse's plan from
0.5 s before the go cue to 2 s after it, on Chen 2021's and Inagaki 2019's undisturbed trials, none
held out.

The primary is the trial-averaged projection on each session's late-delay coding direction, the
instrument's own (`reading.instrument`, `projection._project`), rebuilt from the same training
trials, in its rescaled coordinate. Per session and class, the separation at each 50 ms bin is the
mean projection on one side less the other, the instructed side on correct and no-lick trials and
the licked side on error trials, and its share is that separation over the class's own separation
in the delay's last 100 ms. Correct trials come from the instrument's drift trials, error trials
from all, and no-lick trials from every undisturbed trial that passes the instrument's filters with
the behaved filter replaced by `no_response`. Two alignments, the go cue and, on Inagaki, the first
lick, `Behavior.First_lick` in the raw units files. A trial counts only if a unit spikes in it at
or after 2 s past its alignment. The time at which the share first falls to one half, by straight
lines between bins. No-lick trials are read first for their held separation as a share of the
correct trials', per session from 20 trials and otherwise pooled within the dataset, with fewer
than 50 pooled not readable and a held share under one half read as no plan held. The decode path
is a secondary with its share of post-go bins at the grid's ends, and carries no conclusion.

    uv run python scripts/bio/mouse_post_go.py DATASET [DATASET ...]
    uv run python scripts/bio/mouse_post_go.py --rows

Writes `reports/bio/mouse_post_go/post_go.json` and the figure `mouse_post_go.png` beside it. With
--rows it writes the reading's rows under the mouse in `docs/bio/engine_parameters.md` from the
committed record, replacing only its own rows, since the mouse's rows have no rows script (D-287).
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named_datasets as nd
import noise_colour_d248 as d248

from intention.bio.data import chen2021, inagaki2019, lock
from intention.bio.data.format import Session, read_session
from intention.bio.data.registry import PROCESSED_ROOT, RAW_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS, _rates, log_likelihoods
from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.routes import projection, tuned

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mouse_post_go"
PRE_S, POST_S = 0.5, 2.0
SPAN = {"chen2021": chen.SPAN_S, "inagaki2019": analysis_set.SAMPLE_S + analysis_set.DELAY_S}
MIN_PER_SESSION, MIN_POOLED, MIN_SIDE = 20, 50, 2
SEED, RESAMPLES = 20261201, 1000
N_BINS = round((PRE_S + POST_S) / SETTINGS.bin_s)
CENTRES = -PRE_S + (np.arange(N_BINS) + 0.5) * SETTINGS.bin_s
PRE = (CENTRES > -0.1) & (CENTRES < 0.0)  # the delay's last 100 ms, two bins


#: The datasets D-286 named for the post-go reading. A run names its own from these and fails on
#: any other (D-389 item 1).
NAMED_DATASETS = ("chen2021", "inagaki2019")
RULING = "D-286"


def no_lick_rows(s: Session, dataset: str) -> np.ndarray:
    """The instrument's filters with the behaved filter replaced by `no_response`."""
    t = s.trials
    if dataset == "chen2021":
        excluded = np.zeros(len(t), dtype=bool)
        for mask in chen2021.analysis_exclusions(s).values():
            excluded |= mask
        out = (
            t["perturbed"].astype(bool)
            | excluded
            | (t["outcome"] != "no_response")
            | ~(np.abs(t["delay_length_s"] - reading.CHEN_DELAY_S) <= reading.DELAY_TOLERANCE_S)
            | (t["units_recording"] < reading.MIN_UNITS)
            | (t["lick_side_instructed"] == "unknown")
            | ~np.isfinite(t["t_go"])
        )
    else:
        rules = inagaki2019.analysis_exclusions(s)
        delay = t["t_go"] - t["t_delay_start"]
        out = (
            rules["E1"]
            | rules["E2"]
            | rules["E3"]
            | rules["E4"]
            | t["perturbed"].astype(bool)
            | (t["outcome"] != "no_response")
            | ~(np.abs(delay - analysis_set.DELAY_S) <= analysis_set.DELAY_TOLERANCE_S)
            | (t["units_recording"] < analysis_set.MIN_UNITS)
            | (t["lick_side_instructed"] == "unknown")
            | ~np.isfinite(t["t_go"])
        )
    return np.flatnonzero(~out).astype(np.int64)


def first_licks(s: Session) -> dict[int, float]:
    """Inagaki's first lick per trial id, from the raw units file the session was built from."""
    path = RAW_ROOT / next(f.path for f in s.sidecar.source_files if f.path.endswith("_units.mat"))
    unit = np.atleast_1d(loadmat(path, squeeze_me=True, struct_as_record=False)["unit"])[0]
    lick = np.atleast_1d(np.asarray(unit.Behavior.First_lick, dtype=float))
    return {i + 1: float(v) for i, v in enumerate(lick)}


def last_spike(s: Session) -> dict[int, float]:
    """Each trial's latest spike over every unit, on the trial's own clock."""
    out: dict[int, float] = {}
    for tid, ts in zip(s.spike_trial_id.tolist(), s.spike_time_s.tolist(), strict=True):
        if ts > out.get(tid, -np.inf):
            out[tid] = ts
    return out


def project(
    s: Session, rows: np.ndarray, align: np.ndarray, direction: np.ndarray, ab: tuple[float, float]
) -> np.ndarray:
    """Trials x bins: each trial's rescaled projection from 0.5 s before its alignment to 2 s
    after, by the instrument's rates."""
    counts = analysis_set.base_counts(
        s, rows, align - PRE_S, round((PRE_S + POST_S) / BASE_BIN_S), BASE_BIN_S
    )
    rates, _ = _rates(counts, analysis_set.recording(s, rows), SETTINGS)
    a, b = ab
    out: np.ndarray = a * np.einsum("c,ctb->tb", direction, rates) + b
    return out


def separation(x: np.ndarray, side: np.ndarray) -> np.ndarray | None:
    if (side == 1).sum() < MIN_SIDE or (side == -1).sum() < MIN_SIDE:
        return None
    out: np.ndarray = x[side == 1].mean(axis=0) - x[side == -1].mean(axis=0)
    return out


def half_time(share: np.ndarray) -> float | None:
    """The first time after the alignment at which the share falls to one half."""
    after = np.flatnonzero(CENTRES >= 0)
    for k in after:
        if share[k] <= 0.5:
            if k == after[0]:
                return float(CENTRES[k])
            x0, x1, y0, y1 = CENTRES[k - 1], CENTRES[k], share[k - 1], share[k]
            return float(x0 + (0.5 - y0) * (x1 - x0) / (y1 - y0))
    return None


def one(job: tuple[str, str]) -> dict[str, Any]:  # noqa: PLR0915  # one session's reading
    dataset, sid = job
    s = read_session(PROCESSED_ROOT / dataset / f"{sid}.npz")
    t = s.trials
    if dataset == "chen2021":
        rows, _ = reading.chen_rows(s)
    else:
        rows, _ = reading.inagaki_rows(s)
    nl = no_lick_rows(s, dataset)
    listed = lock.listed(dataset, sid)
    every = np.concatenate([rows, nl])
    if t["perturbed"][every].astype(bool).any() or any(
        int(i) in listed for i in t["trial_id"][every]
    ):
        return {"session": sid, "failure": "a trial read is silenced or held out"}
    inst = reading.instrument(s, rows, dataset=dataset, span_s=SPAN[dataset])
    if isinstance(inst, str):
        return {"session": sid, "failure": inst}
    counts = analysis_set.base_counts(
        s, rows, t["t_go"][rows] - SPAN[dataset], round(SPAN[dataset] / BASE_BIN_S), BASE_BIN_S
    )
    rates, _ = _rates(counts, analysis_set.recording(s, rows), SETTINGS)
    projected = projection._project(rates, inst.side, inst.train, inst.window, inst.end)
    if isinstance(projected, str):
        return {"session": sid, "failure": projected}
    direction, _, ab = projected
    drift = rows[inst.others]
    classes = {
        "correct": drift[t["outcome"][drift] == "correct"],
        "error": rows[t["outcome"][rows] == "incorrect"],
        "no lick": nl,
    }
    sides = {
        "correct": t["lick_side_instructed"],
        "error": t["lick_side_actual"],
        "no lick": t["lick_side_instructed"],
    }
    ends = last_spike(s)
    licks = first_licks(s) if dataset == "inagaki2019" else {}
    out: dict[str, Any] = {"session": sid, "failure": None, "classes": {}}
    mid: dict[str, np.ndarray] = {}
    for name, class_rows in classes.items():
        cr = class_rows
        side = np.where(sides[name][cr] == "right", 1, np.where(sides[name][cr] == "left", -1, 0))
        keep = side != 0
        cr, side = cr[keep], side[keep]
        go = t["t_go"][cr].astype(float)
        covered = np.array(
            [
                ends.get(int(i), -np.inf) >= g + POST_S
                for i, g in zip(t["trial_id"][cr], go, strict=True)
            ],
            dtype=bool,
        )
        c_go = {"trials": int(cr.size), "dropped_for_coverage": int((~covered).sum())}
        x = (
            project(s, cr[covered], go[covered], direction, ab)
            if covered.any()
            else np.zeros((0, N_BINS))
        )
        sv = side[covered]
        sep = separation(x, sv)
        if name == "correct" and x.size and sep is not None:
            mid["correct"] = 0.5 * (x[sv == 1].mean(axis=0) + x[sv == -1].mean(axis=0))
        rec: dict[str, Any] = {
            "go": c_go
            | {"read": int(sv.size), "right": int((sv == 1).sum()), "left": int((sv == -1).sum())}
        }
        if sep is not None:
            pre = float(sep[PRE].mean())
            share = sep / pre if pre != 0 else np.full(N_BINS, np.nan)
            rec["go"] |= {
                "separation_pre": pre,
                "share": share.tolist(),
                "half_time_s": half_time(share),
            }
        rec["go_trials"] = {"x": x.tolist(), "side": sv.tolist()} if name == "no lick" else None
        # the decode secondary, its pinned share beside it
        if sv.size:
            dc = analysis_set.base_counts(
                s,
                cr[covered],
                go[covered] - PRE_S,
                round((PRE_S + POST_S) / BASE_BIN_S),
                BASE_BIN_S,
            )
            binned = coarsen(dc, round(SETTINGS.bin_s / BASE_BIN_S))
            ll = log_likelihoods(
                inst.curves, binned, analysis_set.recording(s, cr[covered]), SETTINGS.bin_s
            )
            z = inst.rescaled(tuned.ml_decode(inst.curves, ll))
            grid = inst.grid
            post = CENTRES >= 0
            pinned = np.isclose(z[:, post], grid.min()) | np.isclose(z[:, post], grid.max())
            signed = z * sv[:, None]
            pre_z = float(signed[:, PRE].mean())
            rec["decode"] = {
                "pinned_share_post": float(pinned.mean()),
                "share": (signed.mean(axis=0) / pre_z).tolist() if pre_z else None,
            }
        if dataset == "inagaki2019" and name in ("correct", "error"):
            lk = np.array([licks.get(int(i), np.nan) for i in t["trial_id"][cr]])
            ok = np.isfinite(lk)
            cov = np.array(
                [
                    ends.get(int(i), -np.inf) >= v + POST_S if np.isfinite(v) else False
                    for i, v in zip(t["trial_id"][cr], lk, strict=True)
                ],
                dtype=bool,
            )
            use = ok & cov
            rec["lick"] = {
                "with_lick_time": int(ok.sum()),
                "dropped_for_coverage": int((ok & ~cov).sum()),
                "latency_median_s": float(np.median(lk[ok] - go[ok])) if ok.any() else None,
            }
            if use.any():
                xl = project(s, cr[use], lk[use], direction, ab)
                sepl = separation(xl, side[use])
                pre = rec["go"].get("separation_pre")
                if sepl is not None and pre:
                    shl = sepl / pre
                    rec["lick"] |= {
                        "share": shl.tolist(),
                        "half_time_s": half_time(shl),
                        "read": int(use.sum()),
                    }
        out["classes"][name] = rec
    out["correct_midpoint"] = mid.get("correct", np.full(N_BINS, np.nan)).tolist()
    return out


def boot_median(values: list[float], rng: np.random.Generator) -> dict[str, Any]:
    arr = np.array([v for v in values if v is not None and np.isfinite(v)])
    if arr.size < 2:
        return {
            "median": float(arr[0]) if arr.size else None,
            "interval": None,
            "sessions": int(arr.size),
        }
    meds = [np.median(arr[rng.integers(0, arr.size, arr.size)]) for _ in range(RESAMPLES)]
    return {
        "median": float(np.median(arr)),
        "interval": np.percentile(meds, [2.5, 97.5]).tolist(),
        "sessions": int(arr.size),
    }


def no_lick(sessions: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    """The no-lick trials' held separation first, then their persistence where it is readable."""
    per, pooled_x, pooled_side = [], [], []
    for r in sessions:
        c, n = r["classes"]["correct"]["go"], r["classes"]["no lick"]["go"]
        cpre = c.get("separation_pre")
        trials = r["classes"]["no lick"]["go_trials"]
        if not cpre or trials is None or not trials["side"]:
            continue
        held = n["separation_pre"] / cpre if n.get("separation_pre") is not None else None
        per.append(
            {
                "session": r["session"],
                "trials": n["read"],
                "held_share": held,
                "half_time_s": n.get("half_time_s") if n["read"] >= MIN_PER_SESSION else None,
            }
        )
        x = (np.array(trials["x"]) - np.array(r["correct_midpoint"])[None, :]) / cpre
        pooled_x.append(x)
        pooled_side.append(np.array(trials["side"]))
    out: dict[str, Any] = {
        "per_session": per,
        "sessions_with_20": sum(1 for p in per if p["trials"] >= MIN_PER_SESSION),
    }
    if pooled_x:
        x, side = np.concatenate(pooled_x), np.concatenate(pooled_side)
        out["pooled"] = {"trials": int(side.size), "sessions": len(pooled_x)}
        sep = separation(x, side)
        if side.size >= MIN_POOLED and sep is not None:
            held = float(sep[PRE].mean())
            out["pooled"] |= {"held_share": held, "readable": True}
            if held >= 0.5:
                share = sep / held
                out["pooled"] |= {"share": share.tolist(), "half_time_s": half_time(share)}
            else:
                out["pooled"]["finding"] = "no plan held on the no-lick trials, no persistence read"
        else:
            out["pooled"] |= {"readable": False}
    return out


TABLE = Path(__file__).resolve().parents[2] / "docs" / "bio" / "engine_parameters.md"
RECORD = "`reports/bio/mouse_post_go/post_go.json`"
#: The row the reading's rows follow, in the readout section's comparator table.
AFTER = "| comparator | its form: the side the plan sits on at the go cue, read instantly |"
NAMED = "BAYLORGC50_2018_12_07"


def iv(x: dict[str, Any]) -> str:
    return f"{x['median']:.2f} s ({x['interval'][0]:.2f} to {x['interval'][1]:.2f})"


def rows_text(record: dict[str, Any]) -> list[str]:
    c, i = record["datasets"]["chen2021"], record["datasets"]["inagaki2019"]
    nl = c["no_lick"]["pooled"]
    named = next(p for p in c["no_lick"]["per_session"] if p["session"] == NAMED)
    chen_named = next(r for r in c["per_session"] if r["session"] == NAMED)
    share = np.array(chen_named["classes"]["no lick"]["go"]["share"])
    at2 = float(np.interp(1.95, np.array(record["bins_s"]), share))
    part = "the plan after the outcome"
    what = (
        "the delay's separation of the two sides on its late-delay coding direction, "
        "trial-averaged per session, as a share of its separation in the delay's last 100 ms, "
        "read from the go cue with the delay's direction in another epoch (D-256, D-257)"
    )
    by = f"{RECORD}, D-286, D-287, written by `scripts/bio/mouse_post_go.py`"
    chen = (
        f"falls to one half {iv(c['correct']['half_time_s'])} after the go cue on correct trials "
        f"and {iv(c['error']['half_time_s'])} on error trials, the collapse after the lick "
        "reproduced on this axis and not predicted. On no-lick trials the delay held "
        f"{nl['held_share']:.2f} of the correct trials' separation over {nl['trials']} trials in "
        f"{nl['sessions']} sessions, so no plan was held where no lick followed. One session, "
        f"{NAMED}, held {named['held_share']:.2f} over its {named['trials']} no-lick trials and "
        f"{at2:.2f} at 2 s after the go cue, listed and not interpreted"
    )
    ina = (
        f"falls to one half {iv(i['correct']['half_time_s'])} after the go cue on correct trials "
        f"and {iv(i['error']['half_time_s'])} on error trials, and "
        f"{iv(i['correct']['lick']['half_time_s'])} and {iv(i['error']['lick']['half_time_s'])} "
        f"after the first lick, {i['correct']['lick']['latency_median_s']:.2f} s after the go cue, "
        f"in the {i['correct']['half_time_s']['sessions']} sessions with trials recorded 2 s past "
        "it, the collapse reproduced on this axis. The error trials' separation rises above its "
        "delay value after the go cue, movement-related activity on the delay's axis. The "
        f"no-lick trials, {i['no_lick']['pooled']['trials']}, are too few to read"
    )
    return [
        f"| {part} | {what} | {chen} | Chen 2021, {c['sessions']} sessions | {by} | B |",
        f"| {part} | the same | {ina} | Inagaki 2019, {i['sessions']} sessions | {by} | B |",
    ]


def write_rows(record: dict[str, Any]) -> None:
    lines = [ln for ln in TABLE.read_text(encoding="utf-8").split("\n") if RECORD not in ln]
    k = next(n for n, ln in enumerate(lines) if ln.startswith(AFTER))
    lines[k + 1 : k + 1] = rows_text(record)
    TABLE.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str]) -> int:
    if "--rows" in argv:
        write_rows(json.loads((OUT / "post_go.json").read_text(encoding="utf-8")))
        return 0
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    record: dict[str, Any] = {
        "spec": "docs/bio/2026-12-01_b1_b2_spec.md",
        "decision": "D-286",
        "bins_s": CENTRES.tolist(),
        "datasets": {},
    }
    names = nd.check(argv, NAMED_DATASETS, RULING)
    jobs = [(ds, sid) for ds in names for sid in d248.sessions(ds)]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, jobs))
    for ds in names:
        rs = [r for (d, _), r in zip(jobs, got, strict=True) if d == ds]
        ok = [r for r in rs if not r["failure"]]
        summ: dict[str, Any] = {
            "sessions": len(rs),
            "failures": {r["session"]: r["failure"] for r in rs if r["failure"]},
        }
        for name in ("correct", "error"):
            shares = [r["classes"][name]["go"].get("share") for r in ok]
            shares = [np.array(v) for v in shares if v is not None]
            summ[name] = {
                "trials_read": sum(r["classes"][name]["go"]["read"] for r in ok),
                "dropped_for_coverage": sum(
                    r["classes"][name]["go"]["dropped_for_coverage"] for r in ok
                ),
                "half_time_s": boot_median(
                    [r["classes"][name]["go"].get("half_time_s") for r in ok], rng
                ),
                "share_median_over_sessions": np.median(np.stack(shares), axis=0).tolist()
                if shares
                else None,
                "decode_pinned_share_post": float(
                    np.median(
                        [
                            r["classes"][name]["decode"]["pinned_share_post"]
                            for r in ok
                            if "decode" in r["classes"][name]
                        ]
                    )
                ),
            }
            if ds == "inagaki2019":
                ls = [
                    np.array(r["classes"][name]["lick"]["share"])
                    for r in ok
                    if "share" in r["classes"][name].get("lick", {})
                ]
                summ[name]["lick"] = {
                    "half_time_s": boot_median(
                        [r["classes"][name].get("lick", {}).get("half_time_s") for r in ok], rng
                    ),
                    "latency_median_s": float(
                        np.median(
                            [
                                r["classes"][name]["lick"]["latency_median_s"]
                                for r in ok
                                if r["classes"][name]["lick"]["latency_median_s"] is not None
                            ]
                        )
                    ),
                    "share_median_over_sessions": np.median(np.stack(ls), axis=0).tolist()
                    if ls
                    else None,
                }
        summ["no_lick"] = no_lick(ok, rng)
        record["datasets"][ds] = summ
        record["datasets"][ds]["per_session"] = [
            {k: v for k, v in r.items() if k != "correct_midpoint"}
            | {
                "classes": {
                    n: {k: v for k, v in c.items() if k != "go_trials"}
                    for n, c in r.get("classes", {}).items()
                }
            }
            for r in rs
        ]
    record["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "post_go.json").write_text(
        json.dumps(record, indent=1, default=float) + "\n", encoding="utf-8"
    )
    figure(record)
    for ds, v in record["datasets"].items():
        print(
            ds,
            json.dumps(
                {
                    k: (
                        x
                        if k in ("sessions", "failures")
                        else {
                            kk: vv
                            for kk, vv in x.items()
                            if kk not in ("share_median_over_sessions", "per_session")
                        }
                        if isinstance(x, dict)
                        else x
                    )
                    for k, x in v.items()
                    if k != "per_session"
                },
                indent=1,
                default=float,
            )[:3000],
        )
    print("seconds", record["seconds"])
    return 0


def figure(record: dict[str, Any]) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
    colours = {"correct": "#2b6fd9", "error": "#c8562a", "no lick": "#4a8f3c"}
    panels = (
        ("chen2021", "go", "a. Chen 2021, aligned to the go cue"),
        ("inagaki2019", "go", "b. Inagaki 2019, aligned to the go cue"),
        ("inagaki2019", "lick", "c. Inagaki 2019, aligned to the first lick"),
    )
    x = np.array(record["bins_s"])
    for ax, (ds, align, title) in zip(axes, panels, strict=True):
        d = record["datasets"][ds]
        for name in ("correct", "error"):
            v = (
                d[name]["share_median_over_sessions"]
                if align == "go"
                else d[name].get("lick", {}).get("share_median_over_sessions")
            )
            if v is not None:
                ax.plot(x, v, color=colours[name], lw=2, label=f"{name}, median over sessions")
        nl = d["no_lick"].get("pooled", {})
        if align == "go" and nl.get("share") is not None:
            ax.plot(x, nl["share"], color=colours["no lick"], lw=2, label="no lick, pooled")
        ax.axvline(0, color="0.4", lw=0.8)
        ax.axhline(0.5, color="0.4", lw=0.6, ls=":")
        ax.axhline(0, color="0.7", lw=0.6)
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlabel("s from the go cue" if align == "go" else "s from the first lick")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=8)
    axes[0].set_ylabel("separation on the coding direction,\nas a share of the delay's last 100 ms")
    fig.tight_layout()
    fig.savefig(OUT / "mouse_post_go.png", dpi=150)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
