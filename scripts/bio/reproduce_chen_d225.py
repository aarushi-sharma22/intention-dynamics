"""Chen 2021 reproduced with the authors' own method on our loaded data (D-222's rule, D-224,
D-225): no per-trial decode, no filter and no held-out outcome.

The method is the paper's STAR Methods (Chen, Kang, Lindsey, Druckmann and Li 2021, Cell 184:3717,
the PMC author manuscript PMC8312479), quoted in the note this writes. Per session and hemisphere,
putative pyramidal units only:

- Delay-selective neurons: spike counts of correct lick-right against correct lick-left control
  trials, Wilcoxon rank sum in the sample, delay and response epochs, Bonferroni-Holm over the
  three, selective in the delay at p < 0.05.
- Selectivity: each neuron's preferred trial type from a random half of the correct control
  trials, then the rate of the preferred less the non-preferred on the remaining trials, correct
  and incorrect, in 200 ms windows, averaged over 30 splits and over the hemisphere's
  delay-selective neurons.
- Modularity: a hemisphere's selectivity over the light's first 0.8 s of the delay while the other
  hemisphere is silenced, over its control selectivity then, capped at 0 and 1, sessions with fewer
  than 5 delay-selective neurons in a hemisphere or control selectivity below 0.5 spikes per
  second early in the delay or 1 late left out.
- Recovery: the selectivity in the delay's last 200 ms on silenced trials over the control's, per
  hemisphere and averaged over the two, for left and right ALM silencing apart.
- The choice decoder: per hemisphere, from a random half of the correct control trials, the
  lick-right less lick-left mean spike counts in 400 ms windows every 10 ms through the delay,
  averaged into one CD, every other trial projected as CD'x.

Silenced trials are grouped by their instructed lick, the trial type, as the authors group "lick
right" and "lick left" trials, and are read whatever their outcome, which the lock holds. Their
positions along each hemisphere's CD are given as a share of the choice separation, 0 at the
control trials' left mean and 1 at their right mean in the same window: where the state sits
during the light, the collapse point D-224 asks for, and how far each side is moved toward the
other at light off and at the go cue.

Writes reports/bio/chen_reproduction_d225.md and its run file.

    uv run python scripts/bio/reproduce_chen_d225.py
"""

from __future__ import annotations

import gzip
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import mannwhitneyu

from intention.bio.data import chen2021
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import chen

Array = npt.NDArray[np.float64]
OUT = REPO_ROOT / "reports" / "bio"
SEED, RESAMPLES, SPLITS = 20261030, 1000, 30
TASKS = ("Standard task", "Fully reversed task")
SAMPLE_S, DELAY_S, RESPONSE_S = 1.3, 1.7, 1.0  # the response epoch's length is not stated
STEP_S, SEL_W, CD_W = 0.01, 0.2, 0.4
SITES = {"alm_left": "left ALM", "alm_right": "right ALM", "alm_both": "both ALM"}
CONDITIONS = ("control", "left ALM", "right ALM", "both ALM")
HEMIS = ("left", "right")


def ends(width: float) -> Array:
    """Window ends from the sample's start plus ``width`` to the go cue, seconds from the go cue."""
    n = round((SAMPLE_S + DELAY_S - width) / STEP_S)
    out: Array = (-(SAMPLE_S + DELAY_S) + width + STEP_S * np.arange(n + 1)).astype(np.float64)
    return out


def spike_index(s: Any) -> tuple[Array, Array, Array]:
    """The session's spikes sorted by trial, unit and time, for ``counts``."""
    order = np.lexsort((s.spike_time_s, s.spike_unit_index, s.spike_trial_id))
    return s.spike_trial_id[order], s.spike_unit_index[order], s.spike_time_s[order]


def counts(
    s: Any,
    index: tuple[Array, Array, Array],
    *,
    rows: npt.NDArray[np.int64],
    units: npt.NDArray[np.int64],
    e: Array,
    width: float,
) -> Array:
    """Spike counts (units, trials, windows) in the windows [end - width, end) on each trial's
    clock, ``e`` from its go cue."""
    t = s.trials
    st, su, sp = index
    out = np.zeros((units.size, rows.size, e.size))
    for j, row in enumerate(rows.tolist()):
        tid = t["trial_id"][row]
        lo, hi = np.searchsorted(st, tid, "left"), np.searchsorted(st, tid, "right")
        uu, tt = su[lo:hi], sp[lo:hi]
        when = t["t_go"][row] + e
        for k, u in enumerate(units.tolist()):
            a, b = np.searchsorted(uu, u, "left"), np.searchsorted(uu, u, "right")
            x = tt[a:b]
            out[k, j] = np.searchsorted(x, when, "left") - np.searchsorted(x, when - width, "left")
    return out


def holm(p: Array) -> Array:
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (p.size - rank) * p[i])
        adj[i] = min(running, 1.0)
    return adj


def hemisphere(
    s: Any,
    index: tuple[Array, Array, Array],
    *,
    rows: npt.NDArray[np.int64],
    units: npt.NDArray[np.int64],
    c: npt.NDArray[Any],
    r: npt.NDArray[np.bool_],
    k: npt.NDArray[np.bool_],
    rng: np.random.Generator,
) -> dict[str, Any] | str:
    """One hemisphere's delay-selective neurons, its selectivity by condition and its choice
    decoder's trajectories, or why it has none."""
    if units.size < 5:
        return f"{units.size} pyramidal units"
    e_sel, e_cd = ends(SEL_W), ends(CD_W)
    rate = counts(s, index, rows=rows, units=units, e=e_sel, width=SEL_W) / SEL_W
    epoch = np.stack(
        [
            counts(s, index, rows=rows, units=units, e=np.array([end]), width=w)[:, :, 0]
            for end, w in ((-DELAY_S, SAMPLE_S), (0.0, DELAY_S), (RESPONSE_S, RESPONSE_S))
        ],
        axis=2,
    )
    cr, cl = (c == "control") & k & r, (c == "control") & k & ~r
    if min(cr.sum(), cl.sum()) < 5:
        return "fewer than 5 correct control trials a side"
    delay_sel = delay_selective(epoch, cr, cl)
    pool = np.flatnonzero((c == "control") & k)
    sel = selectivity(rate, e_sel, c=c, r=r, pool=pool, chosen=delay_sel, rng=rng)
    counts_cd = counts(s, index, rows=rows, units=units, e=e_cd, width=CD_W)
    half = rng.choice(pool, size=pool.size // 2, replace=False)
    in_delay = e_cd >= -DELAY_S + CD_W - 1e-9
    cd_t = counts_cd[:, half[r[half]]].mean(axis=1) - counts_cd[:, half[~r[half]]].mean(axis=1)
    cd = cd_t[:, in_delay].mean(axis=1)
    early = in_delay & (e_cd <= -DELAY_S / 2 + 1e-9)
    late = in_delay & ~early
    corr = float(np.corrcoef(cd_t[:, early].mean(axis=1), cd_t[:, late].mean(axis=1))[0, 1])
    rest = np.ones(rows.size, dtype=bool)
    rest[half] = False
    proj = np.einsum("utw,u->tw", counts_cd, cd)
    traj: dict[str, Any] = {}
    for name in CONDITIONS:
        for side, m in (("right", r), ("left", ~r)):
            mine = rest & (c == name) & m
            traj[f"{name}|{side}"] = proj[mine].mean(axis=0).tolist() if mine.any() else None
            traj[f"{name}|{side}|n"] = int(mine.sum())
    return {
        "units": int(units.size), "delay_selective": int(delay_sel.sum()),
        "selectivity": {k_: v.tolist() for k_, v in sel.items()}, "cd": traj,
        "cd_early_late_r": corr,
    }  # fmt: skip


def delay_selective(epoch: Array, cr: npt.NDArray[np.bool_], cl: npt.NDArray[np.bool_]) -> Any:
    """Each unit selective in the delay at p < 0.05 after Bonferroni-Holm over three epochs."""
    out = []
    for u in range(epoch.shape[0]):
        p = np.ones(3)
        for j in range(3):
            a, b = epoch[u, cr, j], epoch[u, cl, j]
            if np.ptp(np.concatenate([a, b])):
                p[j] = mannwhitneyu(a, b).pvalue
        out.append(holm(p)[1] < 0.05)
    return np.array(out)


def selectivity(
    rate: Array,
    e: Array,
    *,
    c: npt.NDArray[Any],
    r: npt.NDArray[np.bool_],
    pool: npt.NDArray[np.int64],
    chosen: npt.NDArray[np.bool_],
    rng: np.random.Generator,
) -> dict[str, Array]:
    """The chosen neurons' mean selectivity by condition, preferred less non-preferred, each
    neuron's preference from a random half of the correct control trials, over SPLITS splits."""
    sel = {name: np.zeros(e.size) for name in CONDITIONS}
    if not chosen.any():
        return sel
    in_delay = e >= -DELAY_S + SEL_W - 1e-9
    for _ in range(SPLITS):
        half = rng.choice(pool, size=pool.size // 2, replace=False)
        rest = np.ones(rate.shape[1], dtype=bool)
        rest[half] = False
        mean_r = rate[:, half[r[half]]][:, :, in_delay].mean(axis=(1, 2))
        mean_l = rate[:, half[~r[half]]][:, :, in_delay].mean(axis=(1, 2))
        pref_right = mean_r >= mean_l
        for name in CONDITIONS:
            mine = rest & (c == name)
            if (mine & r).sum() < 1 or (mine & ~r).sum() < 1:
                continue
            diff = rate[:, mine & r].mean(axis=1) - rate[:, mine & ~r].mean(axis=1)
            signed = np.where(pref_right[:, None], diff, -diff)
            sel[name] += signed[chosen].mean(axis=0) / SPLITS
    return sel


def analyse(path: str) -> dict[str, Any]:
    s = read_session(Path(path))
    t = s.trials
    task = chen.task(s)
    out: dict[str, Any] = {"session": s.sidecar.session_id, "task": task}
    if task not in TASKS:
        return out | {"failure": "task"}
    excluded = np.zeros(len(t), dtype=bool)
    for mask in chen2021.analysis_exclusions(s).values():
        excluded |= mask
    ok = (~excluded & np.isfinite(t["t_go"]) & (t["lick_side_instructed"] != "unknown")
          & (np.abs(t["delay_length_s"] - DELAY_S) <= 0.01))  # fmt: skip
    perturbed = t["perturbed"].astype(bool)
    control = ok & ~perturbed & np.isin(t["outcome"], ["correct", "incorrect"])
    off = chen.light_off(s) - (t["t_go"] - DELAY_S)  # light off from the delay's start
    silenced = (
        ok & perturbed & np.isin(t["perturbation_site"], list(SITES)) & (off > 0.6) & (off < 1.0)
    )
    if np.any(t["outcome"][silenced] != "locked"):
        raise RuntimeError(f"{out['session']}: a silenced trial's outcome is not locked")
    right = t["lick_side_instructed"] == "right"
    correct = t["outcome"] == "correct"
    cond = np.full(len(t), "", dtype=object)
    cond[control] = "control"
    for site, name in SITES.items():
        cond[silenced & (t["perturbation_site"] == site)] = name
    rows = np.flatnonzero(control | silenced)
    rng = np.random.default_rng([SEED, zlib.crc32(out["session"].encode())])
    index = spike_index(s)
    result: dict[str, Any] = {}
    for hemi in HEMIS:
        units = np.flatnonzero(
            (s.units["hemisphere"] == hemi) & (s.units["cell_type"] == "pyramidal")
        )
        got = hemisphere(s, index, rows=rows, units=units, c=cond[rows], r=right[rows],
                         k=correct[rows], rng=rng)  # fmt: skip
        if isinstance(got, str):
            return out | {"failure": f"{hemi} hemisphere: {got}"}
        result[hemi] = got
    behaved = control & np.isin(t["outcome"], ["correct", "incorrect"])
    return out | {
        "failure": "", "hemispheres": result,
        "trials": {n: int((cond == n).sum()) for n in CONDITIONS},
        "light_off_s": float(np.median(off[silenced])) if silenced.any() else None,
        "control_correct": float(np.mean(correct[behaved])),
    }  # fmt: skip


QUOTES = (
    ("STAR Methods, Choice decoder (CD)", "we first esimated CDt at different time points during "
     "the delay epoch (in 10 ms steps) using part of control trials (correct trials only). Average "
     "spike counts were computed in 400-ms windows in 10-ms steps."),
    ("STAR Methods, Choice decoder (CD)", "CDt is the difference in the mean response vectors"),
    ("STAR Methods, Choice decoder (CD)", "We averaged the CDt's from the delay epoch to obtain "
     "one "
     "CD. This fixed CD was used for activity projections in all relevant analysis."),
    ("STAR Methods, Choice decoder (CD)", "During the delay epoch, the direction of CDt was stable "
     "(correlation of CDt's between the early delay epoch vs. late delay epoch, 0.80 ± 0.01, mean "
     "± s.e.m.)."),
    ("STAR Methods, Neuronal selectivity", "we first determined each neuron's preferred trial type "
     "using spike counts from a subset of the control trials (a random split half of the control "
     "trials"),
    ("STAR Methods, Neuronal selectivity", "correct trials only), selectivity was calculated as "
     "the spike rate difference between preferred over non-preferred trial type on the remaining "
     "data (both correct and incorrect trials)."),
    ("STAR Methods, Neuronal selectivity", "the selectivity calculation was performed 30 times"),
    ("STAR Methods, Neuronal selectivity", "This selectivity calculation was performed in analysis "
     "windows of 200ms during different times of the task (in 1 ms steps)."),
    ("STAR Methods, Neuronal selectivity", "(Wilcoxon rank sum test, p<0.05, corrected by "
     "Bonferroni-Holm correction for multiple comparisons)"),
    ("STAR Methods, Modularity", "we calculated the fraction of trial-type selectivity retained in "
     "a hemisphere during photoinhibition of the other hemisphere (the first 0.8 s of the delay "
     "epoch)."),
    ("STAR Methods, Modularity", "Sessions in which recording in one of the hemispheres had poor "
     "yield (n<5 delay selective single units, 6 sessions) or poor control trial selectivity "
     "(average selectivity <0.5 spikes/s during the early delay epoch or <1 spikes/s during the "
     "late delay epoch, 15 sessions) were not included in the analysis."),
    ("STAR Methods, Recovery of selectivity after photoinhibition", "we calculated trial-type "
     "selectivity during the last time bin before the 'go' cue (last 200 ms of the delay epoch)."),
    ("STAR Methods, Recovery of selectivity after photoinhibition", "for each session we averaged "
     "the fraction of selectivity recovered in both hemispheres."),
    ("STAR Methods, Photoinhibition", "We photoinhibited for 0.8 s, including a 200 ms linear ramp "
     "during offset"),
    ("STAR Methods, Spiking activity", "We concentrated our analyses on the putative pyramidal "
     "neurons."),
    ("Results, Figure 4", "Selectivity recovered on average at the end of the delay epoch (control "
     "trial selectivity, 2.87 spikes/s; photoinhibition, 2.24 spikes/s), and behavioral choice was "
     "only slightly affected (control, 83.9% correct, photoinhibition 77.3%, n=79 sessions, 27 "
     "mice)."),
    ("Results, Figure 4", "Recovery of selectivity was coordinated across hemispheres where "
     "selectivity recovered to the same degree in both hemispheres"),
    ("Results, Figure S2G", "After bilateral photoinhibition, trial-type selectivity in both "
     "hemispheres was abolished"),
    ("Figure 2 legend, D", "Modularity of left ALM versus right ALM. Dots, sessions. 49 sessions, "
     "17 mice."),
)  # fmt: skip
OWN = {"left ALM": "left", "right ALM": "right"}
CORR = "hemispheres' fractions correlate"
OTHER = {"left ALM": "right", "right ALM": "left"}


def _boot(values: Any, rng: np.random.Generator) -> dict[str, Any]:
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    if not v.size:
        return {"value": float("nan"), "interval": [float("nan")] * 2, "n": 0}
    draws = rng.integers(0, v.size, size=(RESAMPLES, v.size))
    lo, hi = np.percentile(v[draws].mean(axis=1), [2.5, 97.5])
    return {"value": float(v.mean()), "interval": [float(lo), float(hi)], "n": int(v.size)}


def _ratio(num: Array, den: Array, rng: np.random.Generator) -> dict[str, Any]:
    """The pooled share sum(num) / sum(den) over sessions, its interval over resamples of them."""
    keep = np.isfinite(num) & np.isfinite(den)
    num, den = num[keep], den[keep]
    if not num.size:
        return {"value": float("nan"), "interval": [float("nan")] * 2, "n": 0}
    draws = rng.integers(0, num.size, size=(RESAMPLES, num.size))
    boot = num[draws].sum(axis=1) / den[draws].sum(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"value": float(num.sum() / den.sum()), "interval": [float(lo), float(hi)],
            "n": int(num.size)}  # fmt: skip


def summarise(record: dict[str, Any]) -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    e = np.array(record["sel_ends"])
    early = (e >= -DELAY_S + SEL_W - 1e-9) & (e <= -DELAY_S + 0.8 + 1e-9)
    late = e >= -0.9 + SEL_W - 1e-9
    ok = [g for g in record["sessions"] if g.get("failure") == ""]

    def sel(g: dict[str, Any], h: str, name: str) -> Array:
        return np.array(g["hemispheres"][h]["selectivity"][name])

    def passes(g: dict[str, Any]) -> bool:
        for h in HEMIS:
            ctrl = sel(g, h, "control")
            if g["hemispheres"][h]["delay_selective"] < 5:
                return False
            if ctrl[early].mean() < 0.5 or ctrl[late].mean() < 1.0:
                return False
        return True

    kept = [g for g in ok if passes(g)]
    out: dict[str, Any] = {
        "analysed": {t: sum(g["task"] == t for g in ok) for t in TASKS},
        "kept": {t: sum(g["task"] == t for g in kept) for t in TASKS},
        "failed": {g["session"]: g["failure"] for g in record["sessions"]
                   if g.get("failure") not in ("", "task")},
    }  # fmt: skip
    standard = [g for g in kept if g["task"] == TASKS[0]]
    mod = {h: [float(np.clip(sel(g, h, f"{'right' if h == 'left' else 'left'} ALM")[early].mean()
                              / sel(g, h, "control")[early].mean(), 0, 1)) for g in standard]
           for h in HEMIS}  # fmt: skip
    out["modularity"] = {h: _boot(v, rng) | {"median": float(np.median(v))} for h, v in mod.items()}
    rec: dict[str, Any] = {}
    for site in ("left ALM", "right ALM"):
        frac = {h: np.array([sel(g, h, site)[-1] / sel(g, h, "control")[-1] for g in kept])
                for h in HEMIS}  # fmt: skip
        during = {h: np.array([sel(g, h, site)[early].mean() / sel(g, h, "control")[early].mean()
                               for g in kept]) for h in HEMIS}  # fmt: skip
        rec[site] = {
            "session": _boot((frac["left"] + frac["right"]) / 2, rng),
            "silenced hemisphere at the go cue": _boot(frac[OWN[site]], rng),
            "other hemisphere at the go cue": _boot(frac[OTHER[site]], rng),
            "silenced hemisphere during the light": _boot(during[OWN[site]], rng),
            "other hemisphere during the light": _boot(during[OTHER[site]], rng),
            CORR: float(np.corrcoef(frac["left"], frac["right"])[0, 1]),
        }
    both = {}
    for h in HEMIS:
        dur = [
            sel(g, h, "both ALM")[early].mean() / sel(g, h, "control")[early].mean() for g in kept
        ]
        end = [sel(g, h, "both ALM")[-1] / sel(g, h, "control")[-1] for g in kept]
        both[h] = {"during the light": _boot(dur, rng), "at the go cue": _boot(end, rng)}
    out["recovery"] = rec
    out["bilateral"] = both
    ctrl_abs = [np.mean([sel(g, h, "control")[-1] for h in HEMIS]) for g in kept]
    photo_abs = [np.mean([sel(g, h, x)[-1] for h in HEMIS for x in ("left ALM", "right ALM")])
                 for g in kept]  # fmt: skip
    out["absolute"] = {"control": _boot(ctrl_abs, rng), "unilateral": _boot(photo_abs, rng)}
    out["control_correct"] = _boot([g["control_correct"] for g in kept], rng)
    out["cd_early_late_r"] = _boot([g["hemispheres"][h]["cd_early_late_r"] for g in ok
                                    for h in HEMIS], rng)  # fmt: skip
    offs = [g["light_off_s"] for g in ok if g["light_off_s"] is not None]
    light_off = float(np.median(offs))
    ce = np.array(record["cd_ends"])
    cols = {
        "during the light": int(np.argmin(np.abs(ce - (-DELAY_S + 0.5)))),
        "light off": int(np.argmin(np.abs(ce - (-DELAY_S + light_off + CD_W / 2)))),
        "go cue": ce.size - 1,
    }
    shares: dict[str, Any] = {}
    for h in HEMIS:
        for site in ("left ALM", "right ALM", "both ALM"):
            for when, col in cols.items():
                vals: dict[str, list[float]] = {k: [] for k in ("mR", "mL", "cR", "cL")}
                for g in ok:
                    tr = g["hemispheres"][h]["cd"]
                    need = (f"{site}|right", f"{site}|left", "control|right", "control|left")
                    if any(tr[k] is None or tr[f"{k}|n"] < 5 for k in need):
                        continue
                    for key, k in zip(("mR", "mL", "cR", "cL"), need, strict=True):
                        vals[key].append(tr[k][col])
                v = {k: np.array(x) for k, x in vals.items()}
                sep = v["cR"] - v["cL"]
                shares[f"{h}|{site}|{when}"] = {
                    "right position": _ratio(v["mR"] - v["cL"], sep, rng),
                    "left position": _ratio(v["mL"] - v["cL"], sep, rng),
                    "right moved": _ratio(v["cR"] - v["mR"], sep, rng),
                    "left moved": _ratio(v["mL"] - v["cL"], sep, rng),
                }
    out["shares"] = shares
    out["light_off_s"] = light_off
    return out


def _v(x: dict[str, Any], f: str = "+.2f") -> str:
    return f"{x['value']:{f}} ({x['interval'][0]:{f}} to {x['interval'][1]:{f}})"


def write_note(commit: str, r: dict[str, Any]) -> None:
    lines = [
        "# D-225: Chen 2021 reproduced with the authors' method",
        "",
        f"Built by `scripts/bio/reproduce_chen_d225.py` at {commit[:7]}, on our loaded data, the "
        f"standard and fully reversed sessions, {r['analysed'][TASKS[0]]} and "
        f"{r['analysed'][TASKS[1]]} analysed, {r['kept'][TASKS[0]]} and {r['kept'][TASKS[1]]} "
        "kept by the authors' exclusions. Spikes only, with no per-trial decode, no filter and no "
        "held-out outcome: every silenced trial's outcome reads locked and none is read. Intervals "
        "are 95% over 1,000 resamples of sessions.",
        "",
        "## The method, in the authors' words",
        "",
        "From Chen, Kang, Lindsey, Druckmann and Li 2021, Cell 184:3717, the PMC author manuscript "
        "PMC8312479, read on 30 October 2026 through NCBI's E-utilities. Each line is one passage, "
        "verbatim.",
        "",
        *[f'- {where}: "{text}"' for where, text in QUOTES],
        "",
        "## Differences from the authors' method",
        "",
        "- Silenced trials are grouped by their instructed lick, the trial type, and read whatever "
        "their outcome, since the lock holds every silenced trial's outcome. Trials without a lick "
        "or with an early lick cannot be told apart among them and stay in.",
        "- Selectivity is in 200 ms windows ending every 10 ms, where the authors stepped by 1 ms. "
        "A neuron's preferred side is set from its mean rate over the delay in the half, a window "
        "the paper does not name.",
        "- The response epoch for the delay-selectivity test is the 1.0 s after the go cue, a "
        "length "
        "the paper does not state.",
        "- The choice decoder is built on a random half of the correct control trials, where the "
        "paper says part of them, and its early and late halves of the delay give the correlation "
        "the paper reports between early and late.",
        f"- The light's end comes from the laser trace, {r['light_off_s']:.3f} s after the delay's "
        "start at the median, against the stated 0.8 s.",
        "- The data description's exclusions CE5 to CE8 are applied to every trial (D-137), and "
        "only "
        "trials with the 1.7 s delay enter.",
        "",
        "## Their stated numbers beside ours",
        "",
        "| quantity | theirs | ours |",
        "|---|---|---|",
        f"| selectivity at the delay's end, control and after unilateral silencing | 2.87 and 2.24 "
        f"spikes per second, 79 sessions | {_v(r['absolute']['control'])} and "
        f"{_v(r['absolute']['unilateral'])}, {r['absolute']['control']['n']} sessions |",
        f"| correct on control trials and on silenced trials | 83.9% and 77.3% | "
        f"{100 * r['control_correct']['value']:.1f}% on control trials. The silenced trials' "
        "outcomes are locked and not read |",
        f"| correlation of the decoder between early and late delay | 0.80 ± 0.01 | "
        f"{_v(r['cd_early_late_r'])} over sessions and hemispheres |",
        f"| modularity, standard task | 49 sessions, a continuum (Figure 2D) | left ALM "
        f"{_v(r['modularity']['left'])}, median {r['modularity']['left']['median']:.2f}, right ALM "
        f"{_v(r['modularity']['right'])}, median {r['modularity']['right']['median']:.2f}, "
        f"{r['modularity']['left']['n']} sessions |",
        '| bilateral silencing | selectivity "abolished" in both hemispheres (Figure S2G) | the '
        "table below |",
        '| recovery coordinated across hemispheres | "to the same degree in both hemispheres" | '
        "the correlation in the table below |",
        "",
        "## Recovery after unilateral silencing, per hemisphere",
        "",
        "Selectivity as a fraction of the control's, during the light's first 0.8 s of the delay "
        "and in the delay's last 200 ms.",
        "",
        "| silenced | the silenced hemisphere during the light | the other hemisphere during the "
        "light | the silenced hemisphere at the go cue | the other hemisphere at the go cue | the "
        "session, both averaged | correlation of the two hemispheres' fractions |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {site} | {_v(x['silenced hemisphere during the light'])} | "
            f"{_v(x['other hemisphere during the light'])} | "
            f"{_v(x['silenced hemisphere at the go cue'])} | "
            f"{_v(x['other hemisphere at the go cue'])} "
            f"| {_v(x['session'])} | {x[CORR]:+.2f} |"
            for site, x in r["recovery"].items()
        ],
        "",
        "| both ALM silenced | during the light | at the go cue |",
        "|---|---|---|",
        *[
            f"| {h} ALM | {_v(x['during the light'])} | {_v(x['at the go cue'])} |"
            for h, x in r["bilateral"].items()
        ],
        "",
        "## Along each hemisphere's choice decoder",
        "",
        "Positions as a share of the choice separation, 0 at the control trials' left mean and "
        "1 at "
        "their right mean in the same 400 ms window, pooled as the sum over sessions of each "
        "session's difference over the sum of its separations. During the light is the window from "
        "0.1 to 0.5 s into the delay, inside full power. Light off is the window centred on the "
        "median light off. Moved is each side's shift toward the other side.",
        "",
        "| hemisphere | silenced | right-instructed during the light | left-instructed during "
        "the light | right moved at light off | left moved at light off | right moved at the go "
        "cue | left moved at the go cue |",
        "|---|---|---|---|---|---|---|---|",
        *[
            f"| {h} ALM | {site} | "
            f"{_v(r['shares'][f'{h}|{site}|during the light']['right position'])} "
            f"| {_v(r['shares'][f'{h}|{site}|during the light']['left position'])} | "
            f"{_v(r['shares'][f'{h}|{site}|light off']['right moved'])} | "
            f"{_v(r['shares'][f'{h}|{site}|light off']['left moved'])} | "
            f"{_v(r['shares'][f'{h}|{site}|go cue']['right moved'])} | "
            f"{_v(r['shares'][f'{h}|{site}|go cue']['left moved'])} |"
            for h in HEMIS
            for site in ("left ALM", "right ALM", "both ALM")
        ],
        "",
    ]
    (OUT / "chen_reproduction_d225.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[30:]))


KEEP_EVERY = 5  # the run file keeps every fifth window, 50 ms apart, to stay under 1 MB


def thin(record: dict[str, Any]) -> None:
    """The per-session curves kept every KEEP_EVERY windows to four decimals, after the summary
    has read them in full."""

    def cut(x: Any) -> Any:
        return None if x is None else [round(v, 4) for v in x[::KEEP_EVERY]]

    record["sel_ends"] = cut(record["sel_ends"])
    record["cd_ends"] = cut(record["cd_ends"])
    record["kept_every"] = KEEP_EVERY
    for g in record["sessions"]:
        for h in g.get("hemispheres", {}).values():
            h["selectivity"] = {k: cut(v) for k, v in h["selectivity"].items()}
            h["cd"] = {k: (v if k.endswith("|n") else cut(v)) for k, v in h["cd"].items()}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    paths = [str(p) for p in sorted((PROCESSED_ROOT / chen.DATASET).glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(analyse, paths))
    record = {"commit": commit, "sel_ends": ends(SEL_W).tolist(), "cd_ends": ends(CD_W).tolist(),
              "sessions": got}  # fmt: skip
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    record["summary"] = summarise(record)
    thin(record)
    with gzip.open(OUT / "runs" / "chen_reproduction_d225.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    write_note(commit, record["summary"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
