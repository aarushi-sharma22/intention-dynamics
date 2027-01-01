"""The registered drive test's cells (`prereg/bio_mouse_drive.md`): each reserve session's
declared silenced trials, from label fields and the lock's halves alone, kept by the trial rules of
the read cell its prediction came from on the behaviour and the light (threat review of 12
December 2026, I7, I8 and R8). It is the one source of the twins' sizes (``mouse_drive_twins``)
and of the score stage's declared trials (``mouse_drive_score``). Nothing here decodes an outcome.

The read cells' rule that at least 40 units record (decision 5) is left out, as D-391 item 2
rules: the drive share is read from licks alone. With the rule the reserve all but empties, since
the unread late-light 000363 sessions and the unread Inagaki sessions are the ones recorded with
few units. Each entry counts the trials that rule would also remove, and carries the session's
median units and whether it is a 40-unit session, for D-391 item 2's check and described line.

- 000363: D-264's rule (``d259_prediction._late_rows``) less decision 5: a go cue, the standard
  delay within tolerance, and the light within 0.05 s of its median onset and time on. The late
  cells use D-259's late light. The early cells use the early light's medians, taken as D-259 took
  the late light's: over the early-light sessions' fit-half silenced trials with a go cue and the
  standard delay. Two mice that are not VGAT-ChR2-EYFP leave every cell, and so does SC043, with
  no opsin, whose sham cells D-397 removed: they held SC043's 107 trials marked for D-259.
- Inagaki 2019: D-131's analysis-set rules (``analysis_set.build``) less decision 5: E1 to E4, an
  early lick, no light off, and the 2 s delay. Both ALM at 0.2 or 0.3 mW with the fixed task's
  half-delay light, less the trials D-131 read.
- Chen 2021: D-137's rules CE5 to CE8, the 1.7 s delay within tolerance, a known instructed side
  and a go cue, as ``reading.chen_rows`` applies them to undisturbed trials, less its steps on
  outcomes and on units. Score half alone, since the lock decodes nothing else and Chen's fit half
  is closed too.

Each entry also counts the session's declared trials before the rule, so the dry run can set them
against the bookkeeping, and the trials the rule removed.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d259_prediction as d259
import intermediate_conditions as ic
import map_late_d259 as ml
import mouse_drive as md
import mouse_drive_twins as mdt
import own_choice as oc

from intention.bio.data import chen2021, inagaki2019, lock
from intention.bio.data import format as fmt
from intention.bio.fit import analysis_set, reading

SITES = ("both", "left", "right")
ALM = tuple(f"alm_{x}" for x in SITES)
Entry = dict[str, Any]


def _labels(session: fmt.Session, rows: np.ndarray, cells: list[str]) -> dict[int, Any]:
    """Each declared trial's cell and instructed side, from label fields alone."""
    t = session.trials
    ids = [int(i) for i in t["trial_id"][rows]]
    side = np.asarray(t["lick_side_instructed"])[rows]
    return {i: (c, str(s)) for i, c, s in zip(ids, cells, side, strict=True)}


def _halves(dataset: str, session: fmt.Session) -> np.ndarray:
    halves = lock.listed(dataset, session.sidecar.session_id)
    return np.array([halves.get(int(i), "") for i in session.trials["trial_id"]])


# --- 000363 -----------------------------------------------------------------------------------


def _bookkeeping() -> list[dict[str, Any]]:
    """The reserve's 000363 sessions: early light, and late light not scored by D-264."""
    rows = json.loads(mdt.UNSEEN.read_text(encoding="utf-8"))["map2024"]
    out = []
    for r in rows:
        epoch = {"early light": "early", "late light": "late"}.get(r["protocol"])
        if epoch is None or (epoch == "late" and r["scored_d264"]) or r["mouse"] in mdt.NOT_VGAT:
            continue
        if r["mouse"] in mdt.SHAM:  # the sham cells, removed under D-397
            continue
        out.append(r | {"epoch": epoch})
    return out


def late_light() -> dict[str, float]:
    gate = d259.read("gate")
    if gate is None:
        raise FileNotFoundError("D-259's gate record is missing")
    return {"onset": float(gate["light"]["onset"]), "full": float(gate["light"]["full"])}


def early_light(root: Path) -> dict[str, float]:
    """The early light's median onset from the delay's start and its median time on, over the
    early-light sessions' fit-half silenced trials with a go cue and the standard delay, as D-259
    took the late light's (``map_late_d259.light_events``). Label fields only."""
    onsets, on_for = [], []
    for r in _bookkeeping():
        if r["epoch"] != "early":
            continue
        s = fmt.read_session(root / "map2024" / f"{r['session']}.npz")
        t = s.trials
        ok = ml._fit_light_rows(s, r["session"]) & np.isin(t["perturbation_site"], ALM)
        on = t["perturbation_onset_s"][ok] - t["t_delay_start"][ok]
        dur = t["perturbation_offset_s"][ok] - t["perturbation_onset_s"][ok]
        keep = np.isfinite(on) & np.isfinite(dur)
        onsets.append(on[keep])
        on_for.append(dur[keep])
    on, dur = np.concatenate(onsets), np.concatenate(on_for)
    return {"onset": float(np.median(on)), "full": float(np.median(dur)), "trials": int(on.size)}


def map_rule(session: fmt.Session, light: dict[str, float]) -> np.ndarray:
    """D-264's per-trial rule (``d259_prediction._late_rows``) less decision 5: a go cue, the
    standard delay, and the light within 0.05 s of ``light``'s onset and time on."""
    t = session.trials
    cut = t["t_go"] - ic.MAP_SPAN_S
    on_cut = reading.MAP_SAMPLE_S + light["onset"]
    ok = np.isfinite(t["t_go"])
    ok &= np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S
    ok &= np.abs(t["perturbation_onset_s"] - cut - on_cut) <= ml.TIMING_TOL_S
    ok &= np.abs(t["perturbation_offset_s"] - cut - on_cut - light["full"]) <= ml.TIMING_TOL_S
    return np.asarray(ok)


def few_units(session: fmt.Session) -> np.ndarray:
    """Decision 5, left out of the cells' rule and counted beside."""
    return np.asarray(session.trials["units_recording"] < reading.MIN_UNITS)


def forty(session: fmt.Session) -> dict[str, Any]:
    """D-391 item 2: a 40-unit session is one whose median trial records at least 40 units. The
    sessions are nearly all or none on units, so the median splits them cleanly. A label field."""
    med = float(np.median(np.asarray(session.trials["units_recording"], dtype=float)))
    return {"units_median": med, "forty": bool(med >= reading.MIN_UNITS)}


def map_entries(root: Path, light: dict[str, dict[str, float]]) -> list[Entry]:
    """The 000363 reserve by D-264's rule, each session's declared count before the rule set
    against the bookkeeping."""
    out = []
    for r in _bookkeeping():
        session = fmt.read_session(root / "map2024" / f"{r['session']}.npz")
        t = session.trials
        site = np.asarray(t["perturbation_site"])
        alm = np.isin(site, ALM)
        before = np.asarray(t["perturbed"], dtype=bool) & (_halves("map2024", session) == "score")
        before &= alm
        rows = np.flatnonzero(before & map_rule(session, light[r["epoch"]]))
        labels = _labels(session, rows, [f"map_{r['epoch']}_{x[4:]}" for x in site[rows]])
        unruled = {x: int((before & (site == x)).sum()) for x in ALM}
        want = {k: int(v) for k, v in r["score_silenced"].items() if k in unruled}
        out.append({
            "dataset": "map2024", "session": r["session"], "mouse": r["mouse"], "labels": labels,
            "group": f"000363 {r['epoch']}",
            "unruled": unruled, "bookkeeping": want, "matches_bookkeeping": unruled == want,
            "removed_by_rule": int(before.sum()) - len(labels),
            "few_units": int(few_units(session)[rows].sum()),
            "control": md.undisturbed_by_side(session, fit_only=True),
        } | forty(session))  # fmt: skip
    return out


# --- Inagaki 2019 -----------------------------------------------------------------------------


def inagaki_rule(session: fmt.Session) -> np.ndarray:
    """D-131's analysis-set rules on silenced trials (``analysis_set.build``) less decision 5:
    E1 to E4, an early lick, no light off, and the 2 s delay. Label fields only."""
    t = session.trials
    ok = np.ones(len(t["trial_id"]), dtype=bool)
    for mask in inagaki2019.analysis_exclusions(session).values():
        ok &= ~mask
    reasons = session.nan_reasons
    blank = reasons["trial_id"][
        (reasons["field"] == "perturbation_onset_s_inferred")
        & (reasons["reason"] == "early_lick_reference_unknown")
    ]
    ok &= ~np.isin(t["trial_id"], blank)
    onset = t["perturbation_onset_s_inferred"].astype(float)
    off = onset + t["perturbation_full_power_s_inferred"] + t["perturbation_ramp_s_inferred"]
    ok &= np.isfinite(off)
    delay = t["t_go"] - t["t_delay_start"]
    ok &= np.abs(delay - analysis_set.DELAY_S) <= analysis_set.DELAY_TOLERANCE_S
    return np.asarray(ok)


def inagaki_entries(root: Path) -> list[Entry]:
    """Inagaki's reserve by D-131's rules less decision 5, less the trials D-131 read."""
    with gzip.open(md.INAGAKI_RECORD, "rt", encoding="utf-8") as fh:
        read = {s["session"] for s in json.load(fh)["sessions"]}
    out = []
    for npz in sorted((root / "inagaki2019").glob("*.npz")):
        session = fmt.read_session(npz)
        sid = session.sidecar.session_id
        t = session.trials
        label = np.asarray(t["perturbation_label_raw"])
        fixed = np.array(["half_delay" in x and "dd_" not in x for x in label], dtype=bool)
        power = np.round(np.asarray(t["perturbation_power"], dtype=float), 2)
        want = fixed & (np.asarray(t["perturbation_site"]) == "alm_both")
        want &= np.isin(power, md.POWERS)
        before = want & (_halves("inagaki2019", session) == "score")
        if not before.any():
            continue
        rule = inagaki_rule(session)
        was_read = np.zeros(rule.size, dtype=bool)
        if sid in read:
            was_read[analysis_set.build(session).rows["score half"]] = True
        rows = np.flatnonzero(before & rule & ~was_read)
        out.append({
            "dataset": "inagaki2019", "session": sid, "mouse": session.sidecar.subject_id,
            "labels": _labels(session, rows, [f"inagaki_early_{p:g}" for p in power[rows]]),
            "unruled": {f"inagaki_early_{p:g}": int((before & (power == p)).sum())
                        for p in md.POWERS},
            "group": "Inagaki", "read_by_d131": sid in read,
            "removed_as_read": int((before & was_read).sum()),
            "removed_by_rule": int((before & ~was_read & ~rule).sum()),
            "few_units": int(few_units(session)[rows].sum()),
            "control": md.undisturbed_by_side(session, fit_only=False),
        } | forty(session))  # fmt: skip
    return out


# --- Chen 2021 --------------------------------------------------------------------------------


def chen_rule(session: fmt.Session) -> np.ndarray:
    """Chen's trials that pass D-137's rules and ``reading.chen_rows``' steps other than those on
    outcomes and units: the delay and a known side and go cue. Label fields only."""
    t = session.trials
    out = np.ones(len(t["trial_id"]), dtype=bool)
    for mask in chen2021.analysis_exclusions(session).values():
        out &= ~mask
    out &= np.abs(t["delay_length_s"] - reading.CHEN_DELAY_S) <= reading.DELAY_TOLERANCE_S
    out &= (t["lick_side_instructed"] != "unknown") & np.isfinite(t["t_go"])
    return np.asarray(out)


def chen_entries(root: Path) -> tuple[list[Entry], list[str]]:
    """Chen's reserve by mapping and site, score half and D-137's rule, with the closed fit
    half counted beside, and the sessions skipped because their task has no mapping."""
    out, skipped = [], []
    for npz in sorted((root / "chen2021").glob("*.npz")):
        session = fmt.read_session(npz)
        t = session.trials
        sid = session.sidecar.session_id
        _, dropped = oc.candidate_mask(session)
        mapping = mdt.CHEN_MAPPING.get(oc.task_group(session, dropped))
        if mapping is None:
            skipped.append(sid)
            continue
        half = _halves("chen2021", session)
        site = np.asarray(t["perturbation_site"])
        alm = np.isin(site, ALM) & np.asarray(t["perturbed"], dtype=bool)
        before = alm & (half == "score")
        rows = np.flatnonzero(before & chen_rule(session))
        out.append({
            "dataset": "chen2021", "session": sid, "mouse": session.sidecar.subject_id,
            "group": "Chen",
            "labels": _labels(session, rows, [f"chen_early_{mapping}_{x[4:]}" for x in site[rows]]),
            "unruled": {f"chen_early_{mapping}_{x[4:]}": int((before & (site == x)).sum())
                        for x in ALM},
            "removed_by_rule": int(before.sum()) - rows.size,
            "fit_half_closed": int((alm & (half == "fit")).sum()),
            "few_units": int(few_units(session)[rows].sum()),
            "control": md.undisturbed_by_side(session, fit_only=False),
        } | forty(session))  # fmt: skip
    return out, skipped


# --- all of them ------------------------------------------------------------------------------


def entries(root: Path, names: tuple[str, ...]) -> tuple[list[Entry], dict[str, Any]]:
    """Every reserve session's entry, and what the rules used and skipped."""
    out: list[Entry] = []
    info: dict[str, Any] = {}
    if "map2024" in names:
        light = {"late": late_light(), "early": early_light(root)}
        info["light"] = light
        out += map_entries(root, light)
    if "inagaki2019" in names:
        out += inagaki_entries(root)
    if "chen2021" in names:
        chen, skipped = chen_entries(root)
        info["chen_sessions_skipped"] = skipped
        out += chen
    return out, info


def sizes(found: list[Entry]) -> dict[str, list[dict[str, Any]]]:
    """The twins' cells from the entries: per cell and session its mouse, its declared count and
    its control count."""
    cells: dict[str, list[dict[str, Any]]] = {}
    for e in found:
        per: dict[str, int] = {}
        for cell, _side in e["labels"].values():
            per[cell] = per.get(cell, 0) + 1
        control = sum(sum(v.values()) for v in e["control"].values())
        for cell, n in sorted(per.items()):
            cells.setdefault(cell, []).append({
                "session": e["session"], "mouse": e["mouse"], "silenced": n,
                "control": control, "dataset": e["dataset"],
            })  # fmt: skip
    return cells
