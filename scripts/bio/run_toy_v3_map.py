"""Run the v3 toy twins of DANDI 000363 (D-205, D-206). Nothing here is a result about mice.

Each stage writes reports/toy/runs/toy_v3_map_{stage}.json.gz and prints its table.

- twins: one twin per session of the model-based set (D-205), from the nuisance record and each
  session's silenced trials by site, counted in its processed file as the twins' only real read,
  no outcome. Written to the record the toy reads.
- calibrate: each twin's knob on each truth, matching its undisturbed R to its session's
  (``map.knob_for``), with the read sigma and the share correct beside it.
- push: the constant force per site on two_wells whose decoded displacement 100 ms after light off
  matches the fit half's (D-206, `reports/bio/map2024/light_off_displacement.md`), by least squares
  over each site's two instructed sides, read on a grid of forces and refined.
- a1: A1 on each truth at nested draws of 8, 16 and every usable twin, in one seeded order, a
  twin whose decode gives no sigma dropped and named (D-123): D-148's shapes fitted through the
  grid filter on the fit halves and scored on the score halves, the store's penalised margin over
  single_well and its stable points under v2's count and v3's (D-199, D-201), and at the full size
  the margins without the flagged session (D-119, D-205).

    caffeinate -i uv run python scripts/bio/run_toy_v3_map.py twins
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np

from intention.bio.data import map2024
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import reading
from intention.bio.toy.routes import filtered, shared
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v3 import map as mp
from intention.bio.toy.v3 import pooled as pl

OUT = REPO_ROOT / "reports" / "toy" / "runs"
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "map2024_nuisance.json.gz"
DISPLACEMENT = REPO_ROOT / "reports" / "bio" / "map2024" / "light_off_displacement.json.gz"
SENSITIVITY = ("SC013",)
JOBS = 3
FORCES = tuple(float(f) for f in np.arange(-12.0, 12.01, 2.0))
SIZES = (8, 16, 23)
COEFFICIENTS = 10
#: The truths with the controls rebuilt with memory (D-209).
TRUTHS_MEM = ("two_wells", "single_well_mem", "cue_driven", "line_mem")


def twins_for(truth: str) -> list[Any]:
    """The twins on ``truth``, each sigma scaled by the truth's noise, one but on a control
    rebuilt with memory (D-209)."""
    noise = mp.noise_of(truth)
    return [mp.scaled(t, noise) for t in mp.load()]


def _gz(path: Any) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def write(stage: str, payload: dict[str, Any], commit: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"toy_v3_map_{stage}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump({"revision": commit, **payload}, fh, default=float)


def read(stage: str) -> dict[str, Any]:
    out: dict[str, Any] = _gz(OUT / f"toy_v3_map_{stage}.json.gz")
    return out


# --- twins ------------------------------------------------------------------------------------


def _twin_row(r: dict[str, Any]) -> dict[str, Any]:
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{r['session']}.npz")
    t = s.trials
    ok = (
        t["perturbed"].astype(bool)
        & np.isfinite(t["t_go"])
        & (np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S)
        & (t["units_recording"] >= reading.MIN_UNITS)
    )
    site = t["perturbation_site"].astype(str)
    return {
        "session": r["session"],
        "subject": r["subject"],
        "units": round(float(r["units_recording"])),
        "left_share": float(r["left_share"]),
        "undisturbed": int(r["trials"]),
        "silenced": {s_: int((ok & (site == f"alm_{s_}")).sum()) for s_ in mp.SITES},
        "R": float(r["R"]),
        "sigma": float(r["sigma"]),
        "training": int(r["training"]),
        "k_net": float(r["k_net"]),
        "flagged": r["session"] in mp.FLAGGED,
    }


def stage_twins(args: argparse.Namespace, commit: str) -> None:
    rows = [
        r
        for r in _gz(NUISANCE)["sessions"]
        if not r.get("failure") and r["subject"] not in SENSITIVITY
    ]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        twins = list(pool.map(_twin_row, rows))
    mp.TWINS.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(mp.TWINS, "wt", encoding="utf-8") as fh:
        json.dump({"revision": commit, "twins": twins}, fh)
    print(f"{len(twins)} twins from {len({t['subject'] for t in twins})} mice")
    print("| session | mouse | units | undisturbed | left / right / both | R | sigma |")
    print("|---|---|---|---|---|---|---|")
    for t in twins:
        s_ = t["silenced"]
        print(f"| {t['session']} | {t['subject']} | {t['units']} | {t['undisturbed']} | "
              f"{s_['left']} / {s_['right']} / {s_['both']} | {t['R']:.3g} | "
              f"{t['sigma']:.3g} |")  # fmt: skip


# --- calibrate --------------------------------------------------------------------------------


def _calibrate_job(job: tuple[str, str]) -> dict[str, Any]:
    truth, session = job
    cfg = mp.config()
    twin = next(t for t in twins_for(truth) if t.session == session)
    got = mp.knob_for(twin, mp.landscape(truth, cfg), cfg)
    rd = got["reading"] or {}
    return {
        "truth": truth,
        "twin": session,
        "target_R": twin.R,
        "lam": got["lam"],
        "R": got["R"],
        "tried": got["tried"],
        "sigma_read": rd.get("sigma"),
        "sigma_model": twin.sigma,
        "correct": rd.get("correct"),
        "k_net": rd.get("k_net"),
    }


def stage_calibrate(args: argparse.Namespace, commit: str) -> None:
    twins = mp.load()
    truths = tuple(args.truths or mp.TRUTHS)
    jobs = [(truth, t.session) for truth in truths for t in twins]
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(_calibrate_job, jobs))
    seconds = time.perf_counter() - started
    write("calibrate" + args.suffix, {"rows": rows, "seconds": seconds}, commit)
    print(f"{len(rows)} calibrations in {seconds / 60:.1f} min")
    print("| truth | calibrated | median R reached over target | median sigma read over model | "
          "median share correct |")  # fmt: skip
    print("|---|---|---|---|---|")
    for truth in truths:
        mine = [r for r in rows if r["truth"] == truth]
        ok = [r for r in mine if r["R"] is not None]
        ratio = np.median([r["R"] / r["target_R"] for r in ok]) if ok else float("nan")
        sig = [r["sigma_read"] / r["sigma_model"] for r in ok if r["sigma_read"]]
        cor = [r["correct"] for r in ok if r["correct"] is not None]
        print(f"| {truth} | {len(ok)} of {len(mine)} | {ratio:.3f} | "
              f"{np.median(sig) if sig else float('nan'):.3f} | "
              f"{np.median(cor) if cor else float('nan'):.3f} |")  # fmt: skip


def knobs(truth: str) -> dict[str, float]:
    stage = "calibrate_mem" if truth in mp.MEMORY_BASE else "calibrate"
    return {r["twin"]: r["lam"] for r in read(stage)["rows"] if r["truth"] == truth}


# --- push -------------------------------------------------------------------------------------


def _push_job(force: float) -> dict[str, Any]:
    cfg = mp.config()
    land = mp.landscape("two_wells", cfg)
    lam = knobs("two_wells")
    push = mp.push_of({s: force for s in mp.SITES})
    built = [
        mp.build(t, "two_wells", land, cfg, push, lam=lam[t.session], emissions=False)
        for t in mp.load()
    ]
    return {"force": force, "displacement": mp.displacement(built)}


def target() -> dict[str, float]:
    real = _gz(DISPLACEMENT)["lagged"]
    return {k: float(v[mp.PUSH_LAG_BINS]) for k, v in real.items()}


def stage_push(args: argparse.Namespace, commit: str) -> None:
    goal = target()
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        grid = list(pool.map(_push_job, FORCES))
    chosen: dict[str, float] = {}
    for s in mp.SITES:
        keys = [f"alm_{s} right", f"alm_{s} left"]
        sse = [sum((g["displacement"][k]["shift"] - goal[k]) ** 2 for k in keys) for g in grid]
        best = int(np.argmin(sse))
        lo, hi = max(best - 1, 0), min(best + 1, len(grid) - 1)
        x = np.array([grid[i]["force"] for i in (lo, best, hi)])
        y = np.array([sse[i] for i in (lo, best, hi)])
        if lo < best < hi and np.polyfit(x, y, 2)[0] > 0:
            a, b, _ = np.polyfit(x, y, 2)
            chosen[s] = float(np.clip(-b / (2 * a), x[0], x[2]))
        else:
            chosen[s] = float(grid[best]["force"])
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        checks = list(pool.map(_push_check, [chosen]))
    matched = checks[0]
    seconds = time.perf_counter() - started
    write("push", {"target": goal, "grid": grid, "force": chosen, "matched": matched,
                   "seconds": seconds}, commit)  # fmt: skip
    print(f"push fitted in {seconds / 60:.1f} min: force "
          + ", ".join(f"{s} {chosen[s]:+.2f}" for s in mp.SITES))  # fmt: skip
    print("| site | instructed | real, +100 ms | toy at the fitted force |")
    print("|---|---|---|---|")
    for k, v in goal.items():
        print(f"| {k.split(' ')[0]} | {k.split(' ')[1]} | {v:+.3f} | "
              f"{matched[k]['shift']:+.3f} |")  # fmt: skip


def _push_check(force: dict[str, float]) -> dict[str, Any]:
    cfg = mp.config()
    land = mp.landscape("two_wells", cfg)
    lam = knobs("two_wells")
    push = mp.push_of(force)
    built = [
        mp.build(t, "two_wells", land, cfg, push, lam=lam[t.session], emissions=False)
        for t in mp.load()
    ]
    return mp.displacement(built)


# --- a1 ---------------------------------------------------------------------------------------


def order() -> list[str]:
    names = sorted(t.session for t in mp.load())
    out: list[str] = (
        np.random.default_rng(ss.seed_of("v3 map sizes", "nested")).permutation(names).tolist()
    )
    return out


def count_v3(points: dict[str, list[float]], bins: tuple[Any, Any], lo: float, hi: float,
             width: float) -> dict[str, Any]:  # fmt: skip
    """v3's count (D-199, D-201): at least two stable points with an unstable point between them,
    each with binned data on both sides, the two on opposite sides of the hill, any fixed point
    within a bin's width of the range's edge not counted, the others reported."""
    near = [p for p in points["both stable"] + points["both unstable"]
            if min(p - lo, hi - p) < width]  # fmt: skip
    stable = sorted(p for p in points["both stable"] if p not in near)
    unstable = sorted(p for p in points["both unstable"] if p not in near)
    centres, pairs = (np.asarray(x, dtype=float) for x in bins)
    kept = centres[pairs >= 20]

    def sided(s: float) -> bool:
        return bool(np.any(kept < s) and np.any(kept > s))

    found = [
        (a, u, b)
        for u in unstable
        for a in stable
        for b in stable
        if a < u < b and not any(a < x < b for x in stable) and sided(a) and sided(b)
    ]
    return {"passes": bool(found), "triples": found, "edge": near,
            "stable": stable, "unstable": unstable}  # fmt: skip


def _a1_job(truth: str, recovery_only: bool = False) -> list[dict[str, Any]]:
    cfg = mp.config()
    land = mp.landscape(truth, cfg)
    lam = knobs(truth)
    push = mp.push_of(read("push")["force"])
    twins = {t.session: t for t in twins_for(truth)}
    built = {n: mp.build(t, truth, land, cfg, push, lam=lam[n]) for n, t in twins.items()}
    reasons = {n: mp.paths(b) for n, b in built.items()}
    dropped = {n: r for n, r in reasons.items() if isinstance(r, str)}  # D-123, named
    names = [n for n in order() if n not in dropped]
    sizes = [s for s in SIZES[:-1] if s < len(names)] + [len(names)]
    out = []
    for n_twins in sizes:
        mine = names[:n_twins]
        print(f"{truth}: {n_twins} twins started", flush=True)
        started = time.perf_counter()
        fit_set = [mp.filter_trials(built[n], "fit", recovery_only) for n in mine]
        score_set = [mp.filter_trials(built[n], "score") for n in mine]
        keep = [i for i, (f, s_) in enumerate(zip(fit_set, score_set, strict=True))
                if not isinstance(f, str) and not isinstance(s_, str)]  # fmt: skip
        fit_set, score_set = [fit_set[i] for i in keep], [score_set[i] for i in keep]
        used = [mine[i] for i in keep]
        paths = [p for p in (mp.paths(built[n]) for n in used) if not isinstance(p, str)]
        start, binned = mp.start(paths)
        lo, hi = start["store"].lo, start["store"].hi
        rivals, _ = filtered.fit_rivals(fit_set, start)
        models, info = filtered.fit_shapes(fit_set, COEFFICIENTS, lo=lo, hi=hi,
                                           line_k=rivals["single_well"].k)  # fmt: skip
        scored = [filtered.score(models, s_) for s_ in score_set]
        edf = info["edf"]
        penalty = {r: float(edf["store"] - edf[r]) for r in ("single_well", "cue_driven")}
        seed = ss.seed_of("v3 map a1", truth, n_twins)
        margins = filtered.margins(scored, penalty, seed)
        points = info["fixed_points"]["store"]
        bins = (binned.centres, binned.pairs)
        width = (hi - lo) / ss.SETTINGS.bins
        row = {
            "truth": truth,
            "twins": len(used),
            "names": used,
            "range": [lo, hi],
            "fit": info,
            "margins": margins,
            "raw_margins": filtered.margins(scored, {r: 0.0 for r in penalty}, seed),
            "v2_count": filtered.store_passes(margins, points, bins),
            "v3_count": count_v3(points, bins, lo, hi, width),
            "dropped": dropped,
            "seconds": time.perf_counter() - started,
        }
        if n_twins == len(names):
            flagged = [s_ for s_ in scored if s_["session"] not in mp.FLAGGED]
            row["without_flagged"] = filtered.margins(flagged, penalty, seed)
        out.append(row)
    return out


def stage_a1(args: argparse.Namespace, commit: str) -> None:
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = [r for part in pool.map(_a1_job, args.truths or mp.TRUTHS) for r in part]
    seconds = time.perf_counter() - started
    write(
        "a1" + args.suffix, {"coefficients": COEFFICIENTS, "rows": rows, "seconds": seconds}, commit
    )
    print(f"A1 in {seconds / 60:.1f} min")
    print("| truth | twins | store over single_well, penalised | clear of zero | stable / "
          "unstable | v2 count | v3 count | store over cue_driven |")  # fmt: skip
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        m = r["margins"]["single_well"]
        c = r["margins"]["cue_driven"]
        fp = r["fit"]["fixed_points"]["store"]
        print(f"| {r['truth']} | {r['twins']} | {m['margin']:+.1f} ({m['interval'][0]:+.1f} to "
              f"{m['interval'][1]:+.1f}) | {m['interval'][0] > 0} | {len(fp['both stable'])} / "
              f"{len(fp['both unstable'])} | {r['v2_count']['two_wells']} | "
              f"{r['v3_count']['passes']} | {c['margin']:+.1f} ({c['interval'][0]:+.1f} to "
              f"{c['interval'][1]:+.1f}) |")  # fmt: skip


# --- pooled -----------------------------------------------------------------------------------

UNIT_LEVELS = (10, 20, 40, 0)  # 0, each twin's own units (D-209)
P_RANGE = (0.60, 0.65)
WIDTHS = (0.1, 0.2)


def _flip(side: int) -> Any:
    if side == 1:
        return lambda x: float(np.mean(x < 0.5))
    return lambda x: float(np.mean(x > 0.5))


def _pooled_job(job: tuple[str, int]) -> dict[str, Any]:
    """A2, C1 and B2 on one truth with every twin's cells cut to ``units``."""
    truth, units = job
    cfg = mp.config()
    land = mp.landscape(truth, cfg)
    lam = knobs(truth)
    push = mp.push_of(read("push")["force"])
    eps, failed = [], {}
    for t in twins_for(truth):
        e = mp.endpoints(t, truth, land, cfg, push, lam=lam[t.session], units=units or t.units)
        if isinstance(e, str):
            failed[t.session] = e
        else:
            eps.append(e)
    seed = ss.seed_of("v3 map pooled", truth, units)
    sil = [e.endpoint[e.site > 0] for e in eps if (e.site > 0).any()]
    und = [e.endpoint[e.drift] for e in eps]
    a2 = {
        name: {
            "trials": int(sum(g.size for g in groups)),
            "middle_share": pl.by_sessions(groups, pl.middle_share, seed),
            **{f"width {w}": pl.inagaki_test(groups, w, seed + j) for j, w in enumerate(WIDTHS)},
        }
        for name, groups in (("silenced", sil), ("undisturbed", und))
    }
    c1: dict[str, Any] = {}
    for k, (name, code) in enumerate(ss.SITE_CODES.items()):
        for sd, label in ((1, "right"), (-1, "left")):
            pairs = []
            for e in eps:
                mine = (e.site == code) & (e.side == sd)
                ref = e.drift & (e.side == sd)
                pairs.append((e.endpoint[mine], e.endpoint[ref], (e.lick != e.side)[mine] * 1.0))
            pairs = [p for p in pairs if p[0].size and p[1].size]
            if not pairs:
                continue
            base = seed + 10 * k + (sd > 0)
            c1[f"{name} {label}"] = {
                "trials": int(sum(p[0].size for p in pairs)),
                "shift": pl.median_shift([p[0] for p in pairs], [p[1] for p in pairs], base),
                "flip": pl.by_sessions([p[0] for p in pairs], _flip(sd), base + 100),
                "flip_outcome": pl.by_sessions([p[2] for p in pairs], np.mean, base + 200),
            }
    b2: dict[str, Any] = {}
    for p in P_RANGE:
        rng = np.random.default_rng([seed, round(100 * p)])
        groups, n_switch, n_other = [], 0, 0
        for e in eps:
            switch = np.flatnonzero(e.drift & (e.lick != e.side))
            right = np.flatnonzero(e.drift & (e.lick == e.side))
            n = min(round(switch.size * (1 - p) / p), right.size)
            other = rng.choice(right, size=n, replace=False) if n else np.zeros(0, dtype=int)
            lick = np.concatenate([e.lick[switch], -e.side[other]])
            end = np.concatenate([e.endpoint[switch], e.endpoint[other]])
            on = np.where(lick == 1, end > 0.5, end < 0.5).astype(float)
            if on.size:
                groups.append(on)
            n_switch, n_other = n_switch + switch.size, n_other + other.size
        b2[f"{p:.2f}"] = {
            "switch": n_switch,
            "other": n_other,
            "share": pl.by_sessions(groups, np.mean, seed + 7) if groups else None,
        }
    rs = [e.R for e in eps if e.R is not None]
    return {"truth": truth, "units": units, "twins": len(eps), "failed": failed,
            "R": {"median": float(np.median(rs)) if rs else None, "read": len(rs)},
            "a2": a2, "c1": c1, "b2": b2}  # fmt: skip


def stage_pooled(args: argparse.Namespace, commit: str) -> None:
    jobs = [(truth, u) for truth in args.truths or mp.TRUTHS for u in UNIT_LEVELS]
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(_pooled_job, jobs))
    seconds = time.perf_counter() - started
    write("pooled" + args.suffix, {"rows": rows, "seconds": seconds}, commit)
    print(f"pooled tests in {seconds / 60:.1f} min")
    print("| truth | units | twins | median R | A2 p, 0.1 / 0.2, silenced | A2 p, undisturbed | "
          "C1 shift, both ALM right / left | flip share, both ALM right / left | B2 at 0.60 / "
          "0.65 |")  # fmt: skip
    print("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        a2s, a2u, c1 = r["a2"]["silenced"], r["a2"]["undisturbed"], r["c1"]
        both_r, both_l = c1.get("both right"), c1.get("both left")
        b2 = [r["b2"][f"{p:.2f}"]["share"] for p in P_RANGE]

        def iv(x: Any) -> str:
            return "none" if x is None else f"{x[0]:.2f} ({x[1][0]:.2f} to {x[1][1]:.2f})"

        print(f"| {r['truth']} | {r['units']} | {r['twins']} | "
              f"{r['R']['median'] if r['R']['median'] is None else round(r['R']['median'], 2)} | "
              f"{a2s['width 0.1']['p']:.3f} / {a2s['width 0.2']['p']:.3f} | "
              f"{a2u['width 0.1']['p']:.3f} / {a2u['width 0.2']['p']:.3f} | "
              f"{iv(both_r['shift']) if both_r else 'none'} / "
              f"{iv(both_l['shift']) if both_l else 'none'} | "
              f"{iv(both_r['flip']) if both_r else 'none'} / "
              f"{iv(both_l['flip']) if both_l else 'none'} | "
              f"{iv(b2[0])} / {iv(b2[1])} |")  # fmt: skip


# --- D-207's diagnostics ----------------------------------------------------------------------

W_CEILING = (1.0, 0.0)


def _diagnostics_job(truth: str) -> dict[str, Any]:
    """On one truth at full size: v2's cheap stage 4, the shared fit on binned pairs, on the
    ball's positions and on the decode's at w = 1 and w = 0, and each twin's separation of the
    two sides at the delay's end before rescaling."""
    cfg = mp.config()
    land = mp.landscape(truth, cfg)
    lam = knobs(truth)
    push = mp.push_of(read("push")["force"])
    built = [mp.build(t, truth, land, cfg, push, lam=lam[t.session], emissions=False)
             for t in twins_for(truth)]  # fmt: skip
    runs = {}
    for kind, true in (("decoded", False), ("true", True)):
        paths = [p for p in (mp.paths(b, true) for b in built) if not isinstance(p, str)]
        for w in W_CEILING:
            seed = ss.seed_of("v3 map ceiling", truth, kind, w)
            got = shared.run(paths, w, seed)
            got.pop("scored", None)
            got.pop("bins", None)
            runs[f"{kind} w {w:g}"] = got | {"sessions": len(paths)}
    seps = [x for x in (mp.separation(b) for b in built) if not isinstance(x, str)]

    def med(key: str, part: str) -> float:
        return float(np.median([x[part][key] for x in seps]))

    separation: dict[str, Any] = {
        part: {k: med(k, part) for k in ("right", "left", "sd", "separation")}
        for part in ("ball", "decode")
    }
    separation["stretch"] = float(np.median([x["stretch"] for x in seps]))
    return {"truth": truth, "runs": runs, "separation": separation, "per_twin": seps}


def stage_diagnostics(args: argparse.Namespace, commit: str) -> None:
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(_diagnostics_job, args.truths or mp.TRUTHS))
    seconds = time.perf_counter() - started
    write("diagnostics" + args.suffix, {"rows": rows, "seconds": seconds}, commit)
    print(f"diagnostics in {seconds / 60:.1f} min")
    print("| truth | positions | w | sessions | store over single_well | stable | ridges |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        for key, g in r["runs"].items():
            kind, _, w = key.split(" ")
            if "margins" not in g:
                print(f"| {r['truth']} | {kind} | {w} | {g.get('sessions')} | failed: "
                      f"{g.get('failure')} | | |")  # fmt: skip
                continue
            m = g["margins"]["single_well"]
            print(f"| {r['truth']} | {kind} | {w} | {g['sessions']} | {m['margin']:+.1f} "
                  f"({m['interval'][0]:+.1f} to {m['interval'][1]:+.1f}) | "
                  f"{', '.join(f'{x:.2f}' for x in g['stable'])} | "
                  f"{', '.join(f'{x:.2f}' for x in g['ridges'])} |")  # fmt: skip
    print()
    print("| truth | ball: right, left, sd, separation | decode before rescaling: right, left, "
          "sd, separation | stretch |")  # fmt: skip
    print("|---|---|---|---|")
    for r in rows:
        b, d = r["separation"]["ball"], r["separation"]["decode"]
        print(f"| {r['truth']} | {b['right']:+.2f}, {b['left']:+.2f}, {b['sd']:.2f}, "
              f"{b['separation']:.2f} | {d['right']:+.2f}, {d['left']:+.2f}, {d['sd']:.2f}, "
              f"{d['separation']:.2f} | {r['separation']['stretch']:.2f} |")  # fmt: skip


def _a1w0_job(truth: str) -> list[dict[str, Any]]:
    return _a1_job(truth, recovery_only=True)


def stage_a1w0(args: argparse.Namespace, commit: str) -> None:
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = [r for part in pool.map(_a1w0_job, args.truths or mp.TRUTHS) for r in part]
    seconds = time.perf_counter() - started
    write(
        "a1w0" + args.suffix,
        {"coefficients": COEFFICIENTS, "rows": rows, "seconds": seconds},
        commit,
    )
    print(f"A1 on recovery pairs only in {seconds / 60:.1f} min")
    _a1_table(rows)


def _a1_table(rows: list[dict[str, Any]]) -> None:
    print("| truth | twins | store over single_well, penalised | clear of zero | stable / "
          "unstable | v2 count | v3 count |")  # fmt: skip
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        m = r["margins"]["single_well"]
        fp = r["fit"]["fixed_points"]["store"]
        print(f"| {r['truth']} | {r['twins']} | {m['margin']:+.1f} ({m['interval'][0]:+.1f} to "
              f"{m['interval'][1]:+.1f}) | {m['interval'][0] > 0} | {len(fp['both stable'])} / "
              f"{len(fp['both unstable'])} | {r['v2_count']['two_wells']} | "
              f"{r['v3_count']['passes']} |")  # fmt: skip


# --- D-208's mixture test ---------------------------------------------------------------------


def _mixture_job(job: tuple[str, int, bool]) -> dict[str, Any]:
    truth, units, free_width = job
    cfg = mp.config()
    land = mp.landscape(truth, cfg)
    lam = knobs(truth)
    push = mp.push_of(read("push")["force"])
    eps = [e for e in (mp.endpoints(t, truth, land, cfg, push, lam=lam[t.session],
                                    units=units or t.units)
                       for t in twins_for(truth)) if not isinstance(e, str)]  # fmt: skip
    seed = ss.seed_of("v3 map mixture", truth, units)
    out: dict[str, Any] = {"truth": truth, "units": units, "twins": len(eps), "conditions": {}}
    for k, (name, code) in enumerate(ss.SITE_CODES.items()):
        for sd, label in ((1, "right"), (-1, "left")):
            terms = []
            for e in eps:
                x = e.endpoint[(e.site == code) & (e.side == sd)]
                ref = e.drift & (e.lick == e.side)
                left, right = e.endpoint[ref & (e.side == -1)], e.endpoint[ref & (e.side == 1)]
                if x.size < 2 or left.size < 2 or right.size < 2:
                    continue
                sd_l, sd_r = float(left.std(ddof=1)), float(right.std(ddof=1))
                terms.append(pl.mixture_lr(x, sd_l, sd_r, sd_r if sd == 1 else sd_l, free_width))
            if not terms:
                continue
            total, interval = pl.summed(np.array(terms), seed + 10 * k + (sd > 0))
            out["conditions"][f"{name} {label}"] = {
                "sessions": len(terms),
                "lr": total,
                "interval": interval,
                "mixture": interval[0] > 0,
                "one": interval[1] < 0,
            }
    return out


def stage_mixture(args: argparse.Namespace, commit: str) -> None:
    jobs = [(truth, u, args.free_width) for truth in args.truths or mp.TRUTHS for u in UNIT_LEVELS]
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(_mixture_job, jobs))
    seconds = time.perf_counter() - started
    write("mixture" + args.suffix, {"rows": rows, "seconds": seconds,
                                    "free_width": args.free_width}, commit)  # fmt: skip
    print(f"the mixture test in {seconds / 60:.1f} min")
    names = [f"{n} {s}" for n in ss.SITE_CODES for s in ("right", "left")]
    print("| truth | units | " + " | ".join(names) + " |")
    print("|---|---|" + "---|" * len(names))
    for r in rows:
        cells = []
        for n in names:
            c = r["conditions"].get(n)
            cells.append("none" if c is None else f"{c['lr']:+.1f} ({c['interval'][0]:+.1f} to "
                         f"{c['interval'][1]:+.1f})")  # fmt: skip
        print(f"| {r['truth']} | {r['units']} | " + " | ".join(cells) + " |")


# --- D-207's regression of v2 -----------------------------------------------------------------

V2_SETTING, V2_VARIANT, V2_SIZES = "Li", "A", ("small", "n23")


def _v2() -> Any:
    import importlib.util  # noqa: PLC0415
    import os  # noqa: PLC0415

    os.environ["TOY_V2"] = "realistic"
    spec = importlib.util.spec_from_file_location("run_toy_v2", REPO_ROOT / "scripts" / "bio" /
                                                  "run_toy_v2.py")  # fmt: skip
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _v2_build(job: tuple[str, str]) -> dict[str, Any]:
    session, name = job
    out: dict[str, Any] = _v2()._build_job((session, name, V2_SETTING))
    return out


def _v2_stage4(job: tuple[str, str]) -> dict[str, Any]:
    name, size = job
    out: dict[str, Any] = _v2()._stage4f_job((V2_SETTING, name, V2_VARIANT, size))
    return out


def stage_v2regression(args: argparse.Namespace, commit: str) -> None:
    import pickle  # noqa: PLC0415

    v2 = _v2()
    names = sorted(set(v2.size_names("small")) | set(v2.size_names("n23")))
    landscapes = v2.active()
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for name in landscapes:
            built = list(pool.map(_v2_build, [(n, name) for n in names]))
            path = v2.cache_path(V2_SETTING, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("wb") as fh:
                pickle.dump({"revision": commit, "sessions": built}, fh)
        rows = list(pool.map(_v2_stage4, [(n, s) for n in landscapes for s in V2_SIZES]))
    record = {r["landscape"]: r for r in v2.read("stage4f")["results"]
              if r["setting"] == V2_SETTING and r["kind"] == V2_VARIANT
              and r["size"] == "small"}  # fmt: skip
    seconds = time.perf_counter() - started
    write("v2regression", {"rows": rows, "seconds": seconds, "record": record}, commit)
    print(f"v2 regression in {seconds / 60:.1f} min")
    print("| landscape | size | twins | store over single_well now | recorded at 20 | "
          "stable now | passes now |")  # fmt: skip
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        m = r["margins"]["single_well"]
        rec = record.get(r["landscape"]) if r["size"] == "small" else None
        recorded = "" if rec is None else f"{rec['margins']['single_well']['margin']:+.2f}"
        fp = r["fit"]["fixed_points"]["store"]
        print(f"| {r['landscape']} | {r['size']} | {r['twins']} | {m['margin']:+.2f} "
              f"({m['interval'][0]:+.2f} to {m['interval'][1]:+.2f}) | {recorded} | "
              f"{len(fp['both stable'])} | {r['store']['passes']} |")  # fmt: skip


# --- D-209's controls with memory -------------------------------------------------------------

TARGETS = REPO_ROOT / "reports" / "bio" / "map2024" / "memory_targets.json.gz"
PULL_GRID = {
    "single_well_mem": (0.05, 0.1, 0.2, 0.4, 0.8),
    "line_mem": (0.4, 0.6, 0.8, 1.0, 1.2),
}
NOISE_GRID = (0.1, 0.2, 0.35, 0.5, 0.75)


def _memory_job(job: tuple[str, float, float]) -> dict[str, Any]:
    """One point of a control's grid: every twin with its sigma times ``noise`` on the control
    at ``pull``, its knob calibrated to its R, and the kept memory and separation at that knob."""
    truth, pull, noise = job
    cfg = mp.config()
    land = mp.landscape(truth, cfg, pull)
    kept, sep = [], []
    for t in mp.load():
        twin = mp.scaled(t, noise)
        lam = mp.knob_for(twin, land, cfg)["lam"]
        got = mp.kept_and_separation(twin, land, cfg, lam)
        kept.append(got["kept"])
        if got["separation"] is not None:
            sep.append(got["separation"])
    return {"truth": truth, "pull": pull, "noise": noise, "kept": float(np.median(kept)),
            "separation": float(np.median(sep)) if sep else None}  # fmt: skip


def _distance(row: dict[str, Any], goal: dict[str, float]) -> float:
    if row["separation"] is None:
        return float("inf")
    kept = (row["kept"] - goal["kept"]) / goal["kept"]
    sep = (row["separation"] - goal["separation"]) / goal["separation"]
    return float(kept**2 + sep**2)


def stage_memory(args: argparse.Namespace, commit: str) -> None:
    goal = _gz(TARGETS)["targets"]
    started = time.perf_counter()
    grid: list[dict[str, Any]] = []
    chosen: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for truth, pulls in PULL_GRID.items():
            rows = list(pool.map(_memory_job, [(truth, a, b) for a in pulls for b in NOISE_GRID]))
            best = min(rows, key=lambda r: _distance(r, goal))
            fine = [(truth, best["pull"] * f, best["noise"] * g)
                    for f in (0.75, 1.0, 1.33) for g in (0.8, 1.0, 1.25)
                    if (f, g) != (1.0, 1.0)]  # fmt: skip
            rows += list(pool.map(_memory_job, fine))
            best = min(rows, key=lambda r: _distance(r, goal))
            chosen[truth] = best
            grid += rows
    seconds = time.perf_counter() - started
    write("memory", {"targets": goal, "grid": grid, "chosen": chosen, "seconds": seconds}, commit)
    print(f"controls with memory calibrated in {seconds / 60:.1f} min, targets kept "
          f"{goal['kept']:.3f} and separation {goal['separation']:.2f}")  # fmt: skip
    print("| control | pull | noise | kept memory | separation |")
    print("|---|---|---|---|---|")
    for truth, r in chosen.items():
        print(f"| {truth} | {r['pull']:.3g} | {r['noise']:.3g} | {r['kept']:.3f} | "
              f"{r['separation']:.2f} |")  # fmt: skip


# --- D-209's filter ceiling -------------------------------------------------------------------

CEILING_POINTS = 401
CEILING_WIDTH_STEPS = 2.0


def _filterceiling_job(truth: str) -> dict[str, Any]:
    """A1 through the filter on the ball's binned positions at full size."""
    cfg = mp.config()
    land = mp.landscape(truth, cfg)
    lam = knobs(truth)
    push = mp.push_of(read("push")["force"])
    built = {t.session: mp.build(t, truth, land, cfg, push, lam=lam[t.session], emissions=False)
             for t in twins_for(truth)}  # fmt: skip
    usable = [b for b in built.values() if not isinstance(b.decoded, str)]
    z_all = np.concatenate([b.z_true.ravel() for b in usable])
    grid = np.linspace(float(z_all.min()), float(z_all.max()), CEILING_POINTS)
    width = CEILING_WIDTH_STEPS * float(grid[1] - grid[0])
    fit_set, score_set, used = [], [], []
    for b in usable:
        f, s_ = mp.true_trials(b, "fit", grid, width), mp.true_trials(b, "score", grid, width)
        if not isinstance(f, str) and not isinstance(s_, str):
            fit_set.append(f)
            score_set.append(s_)
            used.append(b)
    paths = [p for p in (mp.paths(b, True) for b in used) if not isinstance(p, str)]
    start, binned = mp.start(paths)
    lo, hi = start["store"].lo, start["store"].hi
    started = time.perf_counter()
    rivals, _ = filtered.fit_rivals(fit_set, start)
    models, info = filtered.fit_shapes(fit_set, COEFFICIENTS, lo=lo, hi=hi,
                                       line_k=rivals["single_well"].k)  # fmt: skip
    scored = [filtered.score(models, s_) for s_ in score_set]
    edf = info["edf"]
    penalty = {r: float(edf["store"] - edf[r]) for r in ("single_well", "cue_driven")}
    seed = ss.seed_of("v3 map filter ceiling", truth)
    margins = filtered.margins(scored, penalty, seed)
    points = info["fixed_points"]["store"]
    bins = (binned.centres, binned.pairs)
    return {
        "truth": truth,
        "twins": len(used),
        "grid": [float(grid[0]), float(grid[-1]), CEILING_POINTS],
        "width": width,
        "range": [lo, hi],
        "fit": info,
        "margins": margins,
        "v2_count": filtered.store_passes(margins, points, bins),
        "v3_count": count_v3(points, bins, lo, hi, (hi - lo) / ss.SETTINGS.bins),
        "seconds": time.perf_counter() - started,
    }


def stage_filterceiling(args: argparse.Namespace, commit: str) -> None:
    truths = tuple(args.truths or mp.TRUTHS)
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(_filterceiling_job, truths))
    seconds = time.perf_counter() - started
    write("filterceiling" + args.suffix, {"rows": rows, "seconds": seconds}, commit)
    print(f"the filter's ceiling in {seconds / 60:.1f} min")
    _a1_table(rows)


# --- D-210's replication ----------------------------------------------------------------------

REPLICATION = "replication 1"
NAMED = ("right", 1)  # right-ALM silencing, right-instructed trials (D-210)


def _replicate_job(truth: str) -> dict[str, Any]:
    """The named condition on fresh seeds: each twin's knob recalibrated, its post-push endpoints
    at its own units, and the free-width mixture's ratio summed over sessions."""
    cfg = mp.config()
    land = mp.landscape(truth, cfg)
    push = mp.push_of(read("push")["force"])
    code, side = ss.SITE_CODES[NAMED[0]], NAMED[1]
    terms, knob_rows = [], []
    for t in twins_for(truth):
        got = mp.knob_for(t, land, cfg)
        knob_rows.append({"twin": t.session, "lam": got["lam"], "R": got["R"], "target": t.R})
        e = mp.endpoints(t, truth, land, cfg, push, lam=got["lam"], units=t.units)
        if isinstance(e, str):
            continue
        x = e.endpoint[(e.site == code) & (e.side == side)]
        ref = e.drift & (e.lick == e.side)
        left, right = e.endpoint[ref & (e.side == -1)], e.endpoint[ref & (e.side == 1)]
        if x.size < 2 or left.size < 2 or right.size < 2:
            continue
        sd_l, sd_r = float(left.std(ddof=1)), float(right.std(ddof=1))
        terms.append(pl.mixture_lr(x, sd_l, sd_r, sd_r, free_width=True))
    total, interval = pl.summed(np.array(terms), ss.seed_of("v3 map replication", truth))
    return {"truth": truth, "sessions": len(terms), "lr": total, "interval": interval,
            "knobs": knob_rows}  # fmt: skip


def stage_replicate(args: argparse.Namespace, commit: str) -> None:
    os.environ[mp.SEEDS_ENV] = REPLICATION  # before the pool, so every worker reads it
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(_replicate_job, TRUTHS_MEM))
    seconds = time.perf_counter() - started
    by = {r["truth"]: r for r in rows}
    store = by["two_wells"]["interval"][0] > 0
    controls = {t: by[t]["interval"][0] <= 0 for t in TRUTHS_MEM if t != "two_wells"}
    verdict = {"two_wells clear of zero": store,
               "every control not clear on the positive side": all(controls.values()),
               "controls": controls, "registered": store and all(controls.values())}  # fmt: skip
    write("replication", {"seeds": REPLICATION, "condition": "right ALM, right-instructed, own "
                          "units, free width", "rows": rows, "verdict": verdict,
                          "seconds": seconds}, commit)  # fmt: skip
    print(f"the replication in {seconds / 60:.1f} min, seeds {REPLICATION!r}")
    print("| truth | sessions | mixture over one component, summed | 95% interval |")
    print("|---|---|---|---|")
    for r in rows:
        print(f"| {r['truth']} | {r['sessions']} | {r['lr']:+.1f} | {r['interval'][0]:+.1f} to "
              f"{r['interval'][1]:+.1f} |")  # fmt: skip
    print(json.dumps(verdict, indent=1))


STAGES = {
    "twins": stage_twins,
    "calibrate": stage_calibrate,
    "push": stage_push,
    "a1": stage_a1,
    "pooled": stage_pooled,
    "diagnostics": stage_diagnostics,
    "a1w0": stage_a1w0,
    "mixture": stage_mixture,
    "v2regression": stage_v2regression,
    "memory": stage_memory,
    "filterceiling": stage_filterceiling,
    "replicate": stage_replicate,
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stage", choices=sorted(STAGES))
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--truths", nargs="+", default=None, help="the truths, else the stage's")
    ap.add_argument("--suffix", default="", help="added to the record's name")
    ap.add_argument("--free-width", action="store_true", help="the mixture's free width (D-209)")
    args = ap.parse_args(argv)
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    STAGES[args.stage](args, commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
