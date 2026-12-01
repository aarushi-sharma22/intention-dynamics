"""The engine's fly presets, fly v1 (`docs/bio/2026-11-30_engine_fly_v1_spec.md`, "The presets"):
each a reproduction of a scout's reading, run by the engine and read by the scout's own rule beside
the record's number, labelled a reproduction and not a prediction. The measured numbers are read
from the scouts' records, none typed here.

- Maimon's light on the goal, 30.1 s at sites A and B with 60 s between lights, read by D-266's
  rules: the landing's share, the return to the old goal, the hold at the site, and the return
  rule's rate at the antipode, at both ends of the goal valley's stiffness.
- Maimon's bar jumps of 90° either way, 1.99 s each, read by D-266's movement between the 1 s
  before and 1 s to 2 s after, against sham onsets, on the compass and on the goal.
- Kim 2017's bump shifting by distance, its three-site power by setting and distance with the
  share against time after the light, and its control flies, read by D-273's share of readable
  landings at the site and its time course.
- Kim 2019's training on one bar and in the natural scene, the trained shift's share of the
  attempted shift after training and at 195 s, read as D-274's actual over attempted.
"""

from __future__ import annotations

import gzip
import json
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import Any

import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine.fly import FlyTrial, Jump, Light, Training, run_fly
from intention.bio.engine.params import Parameters
from intention.bio.engine.ring import wrap

MP = REPO_ROOT / "reports" / "bio" / "mussellspires2024_scout"
K17 = REPO_ROOT / "reports" / "bio" / "kim2017_scout"
K19 = REPO_ROOT / "reports" / "bio" / "kim2019_scout"
BINS = ("45 to 90", "90 to 135", "135 to 180")
ANTIPODE = 157.5
AT_SITE = (0.75, 1.25)
APART = 45.0
RESAMPLES = 1000


@dataclass(frozen=True)
class FlyPreset:
    name: str
    title: str
    channel: str  # direct, input, training
    source: str
    compute: Callable[[Parameters, int, int], dict[str, Any]]  # params, runs, seed


@cache
def _record(path: str) -> Any:
    p = REPO_ROOT / path
    if p.suffix == ".gz":
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    return json.loads(p.read_text(encoding="utf-8"))


def cmean(a: np.ndarray, axis: int = -1) -> np.ndarray:
    """The circular mean of the finite angles along ``axis``, NaN where none is finite."""
    ok = np.isfinite(a)
    z = np.where(ok, np.exp(1j * np.deg2rad(np.nan_to_num(a))), 0).sum(axis=axis)
    return np.where(ok.any(axis=axis), np.rad2deg(np.angle(z)), np.nan)


def five_mean(read: np.ndarray) -> np.ndarray:
    """D-266's five-frame circular mean of the readable reads, per run."""
    ok = np.isfinite(read)
    z = np.where(ok, np.exp(1j * np.deg2rad(np.nan_to_num(read))), 0)
    k = np.ones(5)
    c = np.apply_along_axis(lambda r: np.convolve(r, k, mode="same"), 1, z)
    n = np.apply_along_axis(lambda r: np.convolve(r, k, mode="same"), 1, ok.astype(float))
    return np.where(n > 0, np.rad2deg(np.angle(c)), np.nan)


def _boot(x: np.ndarray, stat: Callable[[np.ndarray], float], seed: int) -> dict[str, Any]:
    """A statistic over runs with its 95% interval over resampled runs."""
    x = x[np.isfinite(x)]
    rng = np.random.default_rng(seed)
    boots = [stat(rng.choice(x, x.size)) for _ in range(RESAMPLES)] if x.size else [np.nan]
    return {
        "value": float(stat(x)) if x.size else float("nan"),
        "interval": [float(v) for v in np.nanpercentile(boots, [2.5, 97.5])],
        "runs": int(x.size),
    }


def _mean(x: np.ndarray) -> float:
    return float(np.mean(x))


def _median(x: np.ndarray) -> float:
    return float(np.median(x))


def at_site(land: np.ndarray, apart: np.ndarray) -> np.ndarray:
    """D-273's landing at the site, a share from 0.75 to 1.25, both sides near 180°."""
    s = np.asarray(wrap(land)) / apart
    plain = (s > AT_SITE[0]) & (s <= AT_SITE[1])
    sp = (land % 360.0) / (apart % 360.0)
    sn = ((-land) % 360.0) / ((-apart) % 360.0)
    both = (sp > AT_SITE[0]) & (sp <= AT_SITE[1]) & (sn > AT_SITE[0]) & (sn <= AT_SITE[1])
    return np.asarray(np.where(np.abs(apart) > ANTIPODE, both, plain))


# ------------------------------------------------------------------ Maimon's light on the goal


def maimon_light_read(
    p: Parameters, runs: int, seed: int, stiffness: str, gap_s: float = 60.0
) -> dict[str, Any]:
    """Maimon's light at sites A and B, ``runs`` each, read by D-266's rules: per classed light the
    landing's share of the way from the pre-light goal to the site at the first frame after the
    light, the class, returns, holds, neither or unreadable, and whether the return rule fires at
    the pre-light goal's antipode."""
    s4 = _record("reports/bio/mussellspires2024_scout/step4.json")
    chr_ = s4["4c"]["Chr"]
    band = 1.96 * np.sqrt(float(np.median([x["R"] for x in s4["4c"]["lights"]["Chr"]])))
    pre_s, light_s, settled_s = 20.0, 30.1, 20.0
    # both sites in one run of the engine: the light at 0 and each run's goal at minus its site's
    # distance, the ring having no preferred place
    dist = np.repeat([float(chr_[site]["pre_to_site_abs_median"]) for site in ("A", "B")], runs)
    spec = FlyTrial(
        "mussellspires2024_chr", pre_s + light_s + gap_s, stiffness=stiffness,
        lights=(Light("goal", 0.0, pre_s, pre_s + light_s),),
    )  # fmt: skip
    o = run_fly(spec, dist.size, seed=seed, params=p, starts={"goal": -dist, "valley": -dist})
    t, rd = o.times, o.read["goal"]
    pre = cmean(np.where((t >= 0) & (t < pre_s), rd, np.nan))
    land = rd[:, int(np.searchsorted(t, pre_s + light_s - 1e-9))]
    gap = t >= pre_s + light_s
    end = pre_s + light_s + gap_s
    settled = cmean(np.where(gap & (t >= end - settled_s), rd, np.nan))
    sm = five_mean(np.where(gap, rd, np.nan))
    apart = np.asarray(wrap(0.0 - pre))
    classed = np.isfinite(apart) & (np.abs(apart) >= APART)
    ret = np.any(np.abs(wrap(sm - pre[:, None])) <= band, axis=1)
    back = np.any(np.abs(wrap(sm - pre[:, None] - 180.0)) <= band, axis=1)
    hold = np.abs(wrap(settled - 0.0)) <= band
    c = np.where(~np.isfinite(settled), "unreadable",
                 np.where(ret, "returns", np.where(hold, "holds", "neither")))  # fmt: skip
    shares = [np.where(classed & np.isfinite(land), wrap(land - pre) / apart, np.nan)]
    cls, anti = [c[classed]], [back[classed]]
    return {"share": np.concatenate(shares), "class": np.concatenate(cls),
            "antipode": np.concatenate(anti), "band_deg": band}  # fmt: skip


def maimon_light(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    s4 = _record("reports/bio/mussellspires2024_scout/step4.json")
    checks = _record("reports/bio/mussellspires2024_scout/checks_outside_spec.json")
    both = s4["4c"]["Chr"]["both"]
    out: dict[str, Any] = {
        "measured": {
            "landing share": {"value": both["share_median"],
                              "interval": both["share_interval_flies"]},
            "returns": {"value": both["returns_share"], "interval": both["returns_interval"]},
            "holds": {"value": both["holds_share"], "interval": both["holds_interval"]},
            "return rule at the antipode": checks["return_check_Chr"][
                "comes_within_the_bound_of_its_antipode"],
        },
    }  # fmt: skip
    for stiffness in ("low", "high"):
        r = maimon_light_read(p, runs, seed, stiffness)
        cl = r["class"]
        read = cl != "unreadable"
        out["band_deg"] = r["band_deg"]
        out[f"stiffness {stiffness}"] = {
            "landing share": _boot(r["share"], _median, seed),
            "returns": _boot((cl[read] == "returns").astype(float), _mean, seed),
            "holds": _boot((cl[read] == "holds").astype(float), _mean, seed),
            "return rule at the antipode": _boot(r["antipode"].astype(float), _mean, seed),
        }
    return out


# ------------------------------------------------------------------ Maimon's bar jumps


def maimon_jumps(p: Parameters, runs: int, seed: int, stiffness: str = "middle") -> dict[str, Any]:
    s4 = _record("reports/bio/mussellspires2024_scout/step4.json")
    epg = _record("reports/bio/mussellspires2024_scout/step4_epg_fourier.json")
    checks = _record("reports/bio/mussellspires2024_scout/checks_outside_spec.json")
    reads = p.get("fly.read.mussellspires2024")
    at, held = 2.0, 1.99
    out: dict[str, Any] = {"measured": {}, "engine": {}}
    per_ring = {"compass": (epg["4d"], epg["sham_onsets"]["moves"]),
                "goal": (s4["4d"]["FC2"], checks["sham_onsets_FC2"]["moves"])}  # fmt: skip
    for ring, (rec, sham) in per_ring.items():
        by: dict[str, list[float]] = {}
        for j in rec["jumps"]:
            if j["readable"]:
                by.setdefault(j["fly"], []).append(
                    (1 if j["size"] == "+90" else -1) * j["movement"]
                )
        out["measured"][ring] = {
            "moved": rec["summary"]["both"]["moved_share"],
            "moved at sham onsets": sham["share"],
            "movement, median per fly": float(np.median([np.median(v) for v in by.values()])),
        }
    moved: dict[str, list[np.ndarray]] = {"compass": [], "goal": []}
    sham_moved: dict[str, list[np.ndarray]] = {"compass": [], "goal": []}
    movement: dict[str, list[np.ndarray]] = {"compass": [], "goal": []}
    read_check: dict[str, list[tuple[float, float]]] = {}
    for k, sign in enumerate((1.0, -1.0)):
        jumps = (Jump(at, 90.0 * sign), Jump(at + held, -90.0 * sign))
        for sham, js in ((False, jumps), (True, ())):
            o = run_fly(FlyTrial("mussellspires2024", at + 2.5, jumps=js, stiffness=stiffness),
                        runs, seed=seed + 2 * k + sham, params=p)  # fmt: skip
            t = o.times
            before, after = (t >= at - 1) & (t < at), (t >= at + 1) & (t <= at + 2)
            for ring in ("compass", "goal"):
                rd = o.read[ring]
                path = o.compass if ring == "compass" else o.goal
                ok = np.isfinite(rd)
                read_check.setdefault(ring, []).append(
                    (float(np.std(np.asarray(wrap(rd[ok] - path[ok])))), float(1 - ok.mean()))
                )
                b, a = np.where(before, rd, np.nan), np.where(after, rd, np.nan)
                nb, na = np.isfinite(b).sum(axis=1), np.isfinite(a).sum(axis=1)
                mv = np.asarray(wrap(cmean(a) - cmean(b)))
                r = float(reads[ring]["sqrt_r"]) ** 2
                with np.errstate(divide="ignore", invalid="ignore"):
                    bound = 1.96 * np.sqrt(r / nb + r / na)
                have = (nb > 0) & (na > 0)
                hit = np.where(have, (np.abs(mv) > bound).astype(float), np.nan)
                if sham:
                    sham_moved[ring].append(hit)
                else:
                    moved[ring].append(hit)
                    movement[ring].append(np.where(have, sign * mv, np.nan))
    # the flies' sham rate carries the read error and the mask, so the engine's reads must too
    out["read check"] = {
        ring: {
            "read error, sd of read less path": float(np.mean([c[0] for c in v])),
            "row's square root of R": float(reads[ring]["sqrt_r"]),
            "unreadable share": float(np.mean([c[1] for c in v])),
            "row's unreadable share": float(reads[ring]["unreadable"]),
        }
        for ring, v in read_check.items()
    }
    for ring in ("compass", "goal"):
        out["engine"][ring] = {
            "moved": _boot(np.concatenate(moved[ring]), _mean, seed),
            "moved at sham onsets": _boot(np.concatenate(sham_moved[ring]), _mean, seed),
            "movement, median": _boot(np.concatenate(movement[ring]), _median, seed),
        }
    return out


# ------------------------------------------------------------------ Kim 2017


def _lights(prot: str) -> list[dict[str, Any]]:
    return [
        r
        for r in _record("reports/bio/kim2017_scout/step4_lights.json.gz")
        if r["protocol"] == prot and r.get("classed")
    ]


def _light_s(prot: str, key: str | None = None) -> float:
    """The light's duration: the rows' fit's for a fitted cell, so the strength meets the light it
    was solved for, or the protocol's median."""
    rows = _record("reports/bio/engine_fly_rows.json")["lights"]
    ds = {"bump shifting": "kim2017_bump_shifting", "three-site power": "kim2017_three_site_power"}
    if key is not None and prot in ds and f"fly.light.compass.{ds[prot]}.{key}" in rows:
        return float(rows[f"fly.light.compass.{ds[prot]}.{key}"]["light_s"])
    inv = _record("reports/bio/kim2017_scout/inventory.json")
    dts = [s["frame_dt_s"]["median"] for s in inv["sessions"]
           if s["protocol"] == prot and s.get("frame_dt_s")]  # fmt: skip
    return float(np.median([r["e"] - r["s"] for r in _lights(prot)]) * np.median(dts))


def _landings(  # noqa: PLR0917  # the light's own settings, positional as each caller passes them
    p: Parameters, ds: str, cell: str, apart: np.ndarray, dur: float, seed: int, after: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Each run's reads relative to its start from the light's end, the site at 0 and the start
    at minus the distance, as the rows' fit ran the light, and the frame times from the end."""
    zeros = np.zeros(apart.size)
    o = run_fly(
        FlyTrial(ds, dur + after, scene=False, lights=(Light("compass", 0.0, 0.0, dur, cell),)),
        apart.size, seed=seed, params=p,
        starts={"compass": -apart, "anchor": -apart, "goal": zeros, "valley": zeros},
    )  # fmt: skip
    k = int(np.searchsorted(o.times, dur - 1e-9))
    rel = np.asarray(wrap(o.read["compass"][:, k:] + apart[:, None]))
    return rel, o.times[k:] - o.times[k], apart


def _cell_name(db: str, tert: str | None) -> tuple[str, str]:
    key = db.replace(" to ", "-")
    if tert is None:
        return db, key
    return f"{db} | {tert}", f"{key}.{tert.replace(' ', '-')}"


def kim2017_at_site(  # noqa: PLR0917  # the protocol's own settings
    prot: str, ds: str, runs_per_light: int, seed: int, p: Parameters,
                    tertiles: bool) -> dict[str, Any]:  # fmt: skip
    rec = _record("reports/bio/kim2017_scout/step4.json")["protocols"][prot]["cells"]
    lights = _lights(prot)
    terts = sorted({r["strength_bin"] for r in lights if r["strength_bin"]}) if tertiles else [None]
    out: dict[str, Any] = {"light_s": {}, "cells": {}, "by distance": {}}
    for i, db in enumerate(BINS):
        pooled = []
        for j, tert in enumerate(terts):
            name, key = _cell_name(db, tert)
            sel = [r for r in lights if r["distance_bin"] == db
                   and (tert is None or r["strength_bin"] == tert)]  # fmt: skip
            if not sel:
                continue
            apart = np.repeat([r["apart_deg"] for r in sel], runs_per_light)
            dur = _light_s(prot, key)
            out["light_s"][name] = dur
            rel, _t, apart = _landings(p, ds, key, apart, dur, seed + 10 * i + j, 0.2)
            land = rel[:, 0]
            ok = np.isfinite(land)
            hit = np.where(ok, at_site(np.nan_to_num(land), apart).astype(float), np.nan)
            pooled.append(hit)
            m = rec[name]["push_form_main"]["at the site, over readable landings"]
            mv = {"value": m["share"], "interval": m["interval"]}
            out["cells"][name] = {"engine": _boot(hit, _mean, seed), "measured": mv}
        if tertiles:
            m = rec[db]["push_form_main"]["at the site, over readable landings"]
            mv = {"value": m["share"], "interval": m["interval"]}
            out["by distance"][db] = {"engine": _boot(np.concatenate(pooled), _mean, seed),
                                      "measured": mv}  # fmt: skip
    return out


def kim2017_bump_shifting(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    return kim2017_at_site("bump shifting", "kim2017_bump_shifting", max(runs // 50, 4), seed, p,
                           tertiles=False)  # fmt: skip


def kim2017_control(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    return kim2017_at_site("control, no CsChrimson", "kim2017_control", max(runs // 50, 4), seed,
                           p, tertiles=False)  # fmt: skip


def kim2017_three_site(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    out = kim2017_at_site("three-site power", "kim2017_three_site_power", max(runs // 100, 3),
                          seed, p, tertiles=True)  # fmt: skip
    out["share against time"] = kim2017_time_course(p, runs, seed)
    return out


def kim2017_time_course(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    """D-273's fourth amendment on the engine's own landings: the mean share of the moved lights,
    those not landing at the start, at the first clean volume, 1 s, 3 s and 4 s after it."""
    prot, ds = "three-site power", "kim2017_three_site_power"
    tc = _record("reports/bio/kim2017_scout/step4.json")["timecourse_fourth_amendment"][prot]
    lights = _lights(prot)
    times = (0.0, 1.0, 3.0, 4.0)
    out: dict[str, Any] = {}
    for i, db in enumerate(("90 to 135", "135 to 180")):
        shares, rels = [], []
        for j, tert in enumerate(sorted({r["strength_bin"] for r in lights if r["strength_bin"]})):
            _name, key = _cell_name(db, tert)
            sel = [r for r in lights if r["distance_bin"] == db and r["strength_bin"] == tert]
            apart = np.repeat([r["apart_deg"] for r in sel], max(runs // 100, 3))
            dur = _light_s(prot, key)
            rel, t, apart = _landings(p, ds, key, apart, dur, seed + 100 + 10 * i + j, 4.2)
            s = rel / apart[:, None]
            s = np.where(np.abs(apart)[:, None] > ANTIPODE, np.abs(s), s)
            first = s[:, 0]
            moved = np.isfinite(first) & ~((first >= -0.25) & (first < 0.25))
            shares.append(s[moved])
            rels.append(t)
        sh = np.concatenate(shares)
        t = rels[0]
        vol = tc["volume_s"]
        eng, mea = {}, {}
        for tt in times:
            k = int(np.argmin(np.abs(t - tt)))
            eng[f"{tt:g} s"] = _boot(sh[:, k], _mean, seed)
            mea[f"{tt:g} s"] = tc[db]["mean"][round(tt / vol)]
        out[db] = {"engine": eng, "measured": mea}
    return out


# ------------------------------------------------------------------ Kim 2019


def kim2019_training(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    groups = {
        "one_bar": "CsChrimson | Experimental group 1-bar: SS96 x 3",
        "natural_scene": "CsChrimson | OFFSET04: Optogenetic bump shift with a natural scene",
    }
    rec = _record("reports/bio/kim2019_scout/step4.json")["groups"]
    out: dict[str, Any] = {}
    for k, (short, grp) in enumerate(groups.items()):
        first = rec[grp]["authors"]["first"]
        # the flies were shifted both ways, so the signed median is no size: the attempted shift's
        # size is the median absolute actual shift over the median share, the record's two numbers
        share = float(first["share_of_attempted_read_under_training_light"]["median"])
        attempted = -float(first["abs_actual"]["median"]) / share
        ds = f"kim2019_{short}"
        res: dict[str, Any] = {"attempted_deg": attempted}
        base = run_fly(FlyTrial(ds, 10.0), runs, seed=seed + 10 * k, params=p)
        b = cmean(np.asarray(wrap(base.read["compass"] - base.heading)))
        for j, when in enumerate(("after", "195 s")):
            tr = Training(short, attempted, when=when)
            o = run_fly(FlyTrial(ds, 10.0, training=tr), runs, seed=seed + 10 * k + j + 1,
                        params=p)  # fmt: skip
            a = cmean(np.asarray(wrap(o.read["compass"] - o.heading)))
            res[f"share {when}"] = _boot(np.asarray(wrap(a - b)) / attempted, _median, seed)
        sh = first["share_of_attempted_read_under_training_light"]
        res["measured"] = {
            "share after": {"value": sh["median"], "interval": sh["interval"]},
            "share 195 s": {"value": first["retained"]["16"]["share"]["median"],
                            "interval": first["retained"]["16"]["share"]["interval"]},
        }  # fmt: skip
        out[short] = res
    return out


def kim2019_partial(p: Parameters, runs: int, seed: int) -> dict[str, Any]:
    """D-274's partial mapping, the 60° group: per fly the mean change of the offset at two probe
    angles inside the span and two outside it, from a probe before the half map to one after,
    absolute as D-274 read it and signed along the inside shift (D-281). The inside shift is set
    by construction to the measured change. The outside probes sit at ±178°, 148° from the span's
    edge, where the flies' outside probes sat, and the outside is the engine's own under the
    trained map's falloff, Test B's prediction across groups (D-281, D-282). Each probe reads the
    offset over 5 s at a fixed heading, an assumption of the preset."""
    g = _record("reports/bio/kim2019_scout/step4.json")["groups"][
        "partial mapping | OFFSET07v2: 60d span only"
    ]
    inside_deg = float(g["inside"]["abs_change_per_fly_mean"]["median"])
    train = Training("partial_60", inside_deg, span_deg=(-30.0, 30.0), when="set")
    probes = {"inside": (-15.0, 15.0), "outside": (178.0, -178.0)}
    out: dict[str, Any] = {
        "measured": {k: {"value": g[k]["abs_change_per_fly_mean"]["median"],
                         "interval": g[k]["abs_change_per_fly_mean"]["interval"]}
                     for k in ("inside", "outside")},
        "probes_deg": probes, "inside_set_deg": inside_deg,
    }  # fmt: skip
    for i, (where, angles) in enumerate(probes.items()):
        per_fly, signed = np.zeros(runs), np.zeros(runs)
        for j, a in enumerate(angles):
            course = ((0.0, a), (5.0, a))
            change = []
            for k, tr in enumerate((None, train)):
                o = run_fly(FlyTrial("kim2019_partial_60", 5.0, course=course, training=tr), runs,
                            seed=seed + 100 * i + 10 * j + k, params=p)  # fmt: skip
                change.append(cmean(np.asarray(wrap(o.read["compass"] - o.heading))))
            moved = np.asarray(wrap(change[1] - change[0]))
            per_fly += np.abs(moved) / len(angles)
            signed += np.sign(train.attempted_deg) * moved / len(angles)
        out[where] = _boot(per_fly, _median, seed)
        out[f"{where}, signed"] = _boot(signed, _median, seed)
    return out


#: One full turn of the heading over the page's training trials, in quarter turns so that the course
#: unwraps as a turn and not as standing still.
TURN = tuple((6.0 * k, -180.0 + 90.0 * k) for k in range(5))
#: One trial for each preset that the engine's page draws, a few runs of it, the light's site, the
#: jump's size and the course the presets' own readings use.
SAMPLE_TRIALS: dict[str, FlyTrial] = {
    "maimon_light": FlyTrial(
        "mussellspires2024_chr", 50.0, lights=(Light("goal", 111.3, 5.0, 35.1),),
    ),
    "maimon_jumps": FlyTrial("mussellspires2024", 6.0, jumps=(Jump(2.0, 90.0), Jump(3.99, -90.0))),
    "kim2017_bump_shifting": FlyTrial(
        "kim2017_bump_shifting", 6.0, scene=False,
        lights=(Light("compass", 112.5, 1.0, 1.99, "90-135"),),
    ),
    "kim2017_three_site": FlyTrial(
        "kim2017_three_site_power", 9.0, scene=False,
        lights=(Light("compass", 157.5, 1.0, 4.04, "135-180.10-and-above"),),
    ),
    "kim2017_control": FlyTrial(
        "kim2017_control", 6.0, scene=False,
        lights=(Light("compass", 112.5, 1.0, 1.99, "90-135"),),
    ),
    "kim2019_partial": FlyTrial(
        "kim2019_partial_60", 24.0, course=TURN,
        training=Training("partial_60", 82.3, span_deg=(-30.0, 30.0), when="set"),
    ),
    "kim2019_training": FlyTrial(
        "kim2019_one_bar", 24.0, course=TURN,
        training=Training("one_bar", -101.8, when="after"),
    ),
}  # fmt: skip
SAMPLE_RUNS = 3


def sample(name: str, p: Parameters, seed: int) -> dict[str, Any]:
    """A few runs of the preset's page trial, every path at the dataset's frames, the scene's
    angle beside, and the trial's lights, jumps and trained span for the page to mark."""
    spec = SAMPLE_TRIALS[name]
    o = run_fly(spec, SAMPLE_RUNS, seed=seed, params=p)
    jumped = np.zeros(o.times.size)
    for j in spec.jumps:
        jumped += np.where(o.times >= j.at_s, j.size_deg, 0.0)
    scene = np.asarray(wrap(o.heading + jumped[None, :])) if spec.scene else None

    def r(x: np.ndarray) -> list[list[float]]:
        return [[round(float(v), 1) for v in row] for row in np.atleast_2d(x)]

    tr = spec.training
    return {
        "dataset": spec.dataset,
        "loop": spec.loop,
        "scene": spec.scene,
        "times": [round(float(t), 3) for t in o.times],
        "goal": r(o.goal),
        "valley": r(o.valley),
        "compass": r(o.compass),
        "anchor": r(o.anchor),
        "heading": r(o.heading),
        "scene_angle": r(scene) if scene is not None else None,
        "turning": r(o.turning),
        "lights": [{"ring": li.ring, "site": li.site_deg, "on": li.on_s, "off": li.off_s}
                   for li in spec.lights],
        "jumps": [{"at": j.at_s, "size": j.size_deg} for j in spec.jumps],
        "span": list(tr.span_deg) if tr is not None and tr.span_deg is not None else None,
        "trained": tr is not None,
    }  # fmt: skip


FLY_PRESETS: tuple[FlyPreset, ...] = (
    FlyPreset("maimon_light", "Mussells Pires 2024, a 30 s light on the goal at sites A and B",
              "direct", "D-266, `reports/bio/mussellspires2024_scout/step4.json`, 4c",
              maimon_light),
    FlyPreset("maimon_jumps", "Mussells Pires 2024, bar jumps of 90° either way, compass and goal",
              "input", "D-266, D-267, `step4.json` and `step4_epg_fourier.json`, 4d", maimon_jumps),
    FlyPreset("kim2017_bump_shifting", "Kim 2017, bump shifting at setting 35, by distance",
              "direct", "D-273, `reports/bio/kim2017_scout/step4.json`, 4b", kim2017_bump_shifting),
    FlyPreset("kim2017_three_site", "Kim 2017, three-site power by setting and distance, and the "
              "share against time", "direct", "D-273, `step4.json`, 4b and 4c", kim2017_three_site),
    FlyPreset("kim2017_control", "Kim 2017, the control flies' light, by distance", "direct",
              "D-273, `step4.json`, 4b", kim2017_control),
    FlyPreset("kim2019_partial", "Kim 2019, partial mapping over a 60° span, inside and outside",
              "training", "D-274, `reports/bio/kim2019_scout/step4.json`, 4e", kim2019_partial),
    FlyPreset("kim2019_training", "Kim 2019, training on one bar and in a natural scene",
              "training", "D-274, `reports/bio/kim2019_scout/step4.json`, 4c and 4d",
              kim2019_training),
)  # fmt: skip
