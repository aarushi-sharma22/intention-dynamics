"""D-259, steps 3 to 5 on 000363's late-light set: the light's profile, each site's pull, the
undisturbed sides under the light, the secondary's reset point and rate, and SC043's own pull.
On the fit half, positions only: no outcome of a silenced trial is read and nothing is scored.

The sessions are the late-light sessions with a sigma in `reports/bio/map2024_nuisance_late.md`.
The sites are pooled over the model-based set as D-205 drew it, SC013's sessions reported apart
and SC043's, the mouse with no opsin, read on their own as the registered control.

- Step 3, the late light's profile: the medians over the fit half's silenced trials of the light's
  onset from the delay's start and of its time on, from the trials' light events. The events hold
  a start and a stop and no laser trace, so the ramp is 0, as the early light's row has it.
- Step 4, each site's pull, read the way D-261 read the development rows: each fit-half silenced
  trial at the light's median timing decoded with its session's instrument, its log-likelihood of
  the bins under the light on the grid of g from its instructed side's stable point, through the
  grid filter with Chen's store as the drift and the session's own read sigma
  (``pull_g_d261.tables``), summed over trials and sessions, the best g refined by a parabola. The
  interval is over 1,000 resamples of sessions, and each session's summed table is kept so that
  the prediction reads g again on each of its resamples. Beside it, the undisturbed drift trials'
  mean position on each side over the light's window, to show where the middle sits there.
- The secondary, the reset-point form, read as D-260 reads it: the reset point a share of the
  undisturbed gap over the light's last 300 ms at full power, placed between the engine's wells,
  and its rate from the first read's fit over the light's first 200 ms
  (``reset_points_d258.read``, ``reset_points_share_d258.share``).
- Step 5, SC043's own pull, the same way on its light trials, with D-203's rule beside it: the
  fitted push spans zero.

A stated limit, D-259's: g is read from the fit half's bins under the light, where the decode reads
the silenced population, so it is a phenomenological rate of the decoded collapse.

Writes reports/bio/engine/map_late_d259.md and its run file.

    caffeinate -i uv run python scripts/bio/map_late_d259.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intermediate_conditions as ic
import pull_g_d261 as pg
import reset_points_d258 as rp
import reset_points_share_d258 as rs

from intention.bio.data import lock, map2024
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import crosslab, reading

NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "map2024_nuisance_late.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "engine" / "map_late_d259.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "map_late_d259.json.gz"
SHAM, APART = "SC043", "SC013"
#: how far a trial's light may sit from the median timing and still be read at it, in seconds
TIMING_TOL_S = 0.05
RESAMPLES = 1000
LEFT_WELL, RIGHT_WELL = rs.LEFT_WELL, rs.RIGHT_WELL


def group_of(subject: str) -> str:
    return "SC043" if subject == SHAM else "SC013" if subject == APART else "model-based set"


def _fit_light_rows(s: Session, sid: str) -> npt.NDArray[np.bool_]:
    t = s.trials
    halves = lock.listed(map2024.DATASET, sid)
    half = np.array([halves[int(i)] for i in t["trial_id"]])
    ok = t["perturbed"].astype(bool) & (half == "fit") & np.isfinite(t["t_go"])
    ok &= np.abs(t["delay_length_s"] - reading.MAP_DELAY_S) <= reading.DELAY_TOLERANCE_S
    return np.asarray(ok)


def light_events(sid: str) -> dict[str, list[float]]:
    """The fit half's silenced trials' light onset from the delay's start and time on."""
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    ok = _fit_light_rows(s, sid)
    onset = t["perturbation_onset_s"][ok] - t["t_delay_start"][ok]
    on_for = t["perturbation_offset_s"][ok] - t["perturbation_onset_s"][ok]
    keep = np.isfinite(onset) & np.isfinite(on_for)
    return {"onset": onset[keep].tolist(), "on_for": on_for[keep].tolist()}


def late_one(job: dict[str, Any]) -> dict[str, Any]:
    """One session's summed g tables, undisturbed sides under the light, and the secondary's
    sums, per condition, at the light's median timing."""
    sid, onset, full = job["session"], job["onset"], job["full"]
    s = read_session(PROCESSED_ROOT / map2024.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.map_rows(s)
    inst = reading.instrument(s, rows_u, dataset=map2024.DATASET, span_s=ic.MAP_SPAN_S)
    if isinstance(inst, str) or (sigma := pg._sigma(inst)) is None:
        return {"session": sid, "failure": inst if isinstance(inst, str) else "no sigma"}
    cut = t["t_go"] - ic.MAP_SPAN_S
    on_cut = reading.MAP_SAMPLE_S + onset
    end_cut = on_cut + full
    ok = _fit_light_rows(s, sid) & (t["units_recording"] >= reading.MIN_UNITS)
    ok &= np.abs(t["perturbation_onset_s"] - cut - on_cut) <= TIMING_TOL_S
    ok &= np.abs(t["perturbation_offset_s"] - cut - end_cut) <= TIMING_TOL_S
    rows = np.flatnonzero(ok).astype(np.int64)
    pairs = zip(t["perturbation_site"][rows], t["perturbation_power"][rows], strict=True)
    cond = np.array([f"{x}, {p:g} mW" for x, p in pairs])
    starts, drift = inst.starts, inst.others
    window = np.flatnonzero((starts >= on_cut - 1e-9) & (starts + pg.BIN_S <= end_cut + 1e-9))
    last = np.flatnonzero((starts >= end_cut - rp.LAST_S - 1e-9)
                          & (starts + pg.BIN_S <= end_cut + 1e-9))  # fmt: skip
    under = {sd: float(np.nanmean(inst.ml[np.ix_(drift[inst.side[drift] == sd], window)]))
             for sd in (1, -1)}  # fmt: skip
    ref = {sd: float(np.nanmean(inst.ml[np.ix_(drift[inst.side[drift] == sd], last)]))
           for sd in (1, -1)}  # fmt: skip
    second = rp.read(s, inst, rows, onset=np.full(rows.size, on_cut),
                     full_end=np.full(rows.size, end_cut), condition=cond.tolist())  # fmt: skip
    out: dict[str, Any] = {"session": sid, "subject": s.sidecar.subject_id, "sigma": sigma,
                           "under": {"right": under[1], "left": under[-1]},
                           "ref": {"right": ref[1], "left": ref[-1]},
                           "conditions": {}}  # fmt: skip
    side = t["lick_side_instructed"][rows]
    for c in sorted(set(cond.tolist())):
        mine = rows[cond == c]
        table = pg.tables(s, inst, mine, sigma=sigma, onset=on_cut, full=full, ramp=0.0)
        out["conditions"][c] = {
            "table": table.sum(axis=0).tolist(),
            "trials": {"right": int((side[cond == c] == "right").sum()),
                       "left": int((side[cond == c] == "left").sum())},
            "second": {k.split("|")[1]: v for k, v in second.items() if k.startswith(c + "|")},
        }  # fmt: skip
    return out


def _share_parts(parts: list[dict[str, Any]], c: str) -> list[dict[str, Any]]:
    """The sessions' sums in the shape ``reset_points_share_d258.share`` pools."""
    out = []
    for p in parts:
        sec = p["conditions"][c]["second"]
        out.append({c: {"right ref": p["ref"]["right"], "left ref": p["ref"]["left"],
                        "right": sec["right"]["last"], "left": sec["left"]["last"]}})  # fmt: skip
    return out


def _rate_parts(parts: list[dict[str, Any]], c: str) -> list[dict[str, Any]]:
    return [{f"{c}|{k}": v for k, v in p["conditions"][c]["second"].items()} for p in parts]


def summarise(parts: list[dict[str, Any]], seed: int) -> dict[str, Any]:
    """Per condition: g and its interval over resamples of sessions, each session's table, the
    undisturbed sides under the light, and the secondary's reset point and rate."""
    out: dict[str, Any] = {}
    for c in sorted({c for p in parts for c in p["conditions"]}):
        mine = [p for p in parts if c in p["conditions"]]
        tables = np.array([p["conditions"][c]["table"] for p in mine])
        g = crosslab.best_g(tables, pg.G_GRID)
        draws = np.random.default_rng(seed).integers(0, len(mine), size=(RESAMPLES, len(mine)))
        boot_g = [crosslab.best_g(tables[d], pg.G_GRID) for d in draws]
        under = {k: float(np.mean([p["under"][k] for p in mine])) for k in ("right", "left")}
        share = rs.share(_share_parts(mine, c), c)
        rate = rp.pool(_rate_parts(mine, c), c)
        boot_s, boot_r = [], []
        for d in draws:
            sh = rs.share(_share_parts([mine[i] for i in d], c), c)
            rt = rp.pool(_rate_parts([mine[i] for i in d], c), c)
            if sh is not None and rt is not None:
                boot_s.append(LEFT_WELL + (RIGHT_WELL - LEFT_WELL) * sh["both"])
                boot_r.append(rt["g"])
        trials = {k: sum(p["conditions"][c]["trials"][k] for p in mine) for k in ("right", "left")}
        out[c] = {
            "g": g, "interval": np.percentile(boot_g, [2.5, 97.5]).tolist(),
            "at_bound": bool(g >= pg.G_GRID[-1] * 0.999), "sessions": len(mine),
            "trials": trials, "under": under,
            "per_session": {p["session"]: p["conditions"][c]["table"] for p in mine},
            "sigma": {p["session"]: p["sigma"] for p in mine},
            "secondary": None if share is None or rate is None else {
                "share": share,
                "reset": LEFT_WELL + (RIGHT_WELL - LEFT_WELL) * share["both"],
                "g": rate["g"],
                "intervals": {"reset": np.percentile(boot_s, [2.5, 97.5]).tolist(),
                              "g": np.percentile(boot_r, [2.5, 97.5]).tolist()},
            },
        }  # fmt: skip
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    rows = [r for r in ic._gz(NUISANCE)["sessions"] if not r.get("failure") and r.get("sigma")]
    sids = [r["session"] for r in rows]
    with ProcessPoolExecutor(max_workers=3) as pool:
        events = list(pool.map(light_events, sids))
        onsets = np.concatenate([e["onset"] for e in events])
        on_for = np.concatenate([e["on_for"] for e in events])
        light = {"onset": float(np.median(onsets)), "full": float(np.median(on_for)), "ramp": 0.0,
                 "trials": int(onsets.size),
                 "onset_range": [float(onsets.min()), float(onsets.max())],
                 "full_range": [float(on_for.min()), float(on_for.max())]}  # fmt: skip
        print(f"light {light}, {time.time() - start:.0f} s", flush=True)
        jobs = [{"session": sid, "onset": light["onset"], "full": light["full"]} for sid in sids]
        parts = list(pool.map(late_one, jobs))
    failed = [p for p in parts if "failure" in p]
    out: dict[str, Any] = {"commit": commit, "light": light, "failed": failed, "groups": {}}
    for group in ("model-based set", "SC013", "SC043"):
        mine = [p for p in parts if "failure" not in p and group_of(p["subject"]) == group]
        if mine:
            seed = reading.seed_of("map2024", "d259", group)
            out["groups"][group] = summarise(mine, seed) | {"_sessions": len(mine)}
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _iv(x: list[float]) -> str:
    return f"{x[0]:.3f} to {x[1]:.3f}"


def note(r: dict[str, Any]) -> list[str]:
    li = r["light"]
    lines = [
        "# D-259, steps 3 to 5 on 000363's late-light set",
        "",
        f"Built by `scripts/bio/map_late_d259.py` at {r['commit'][:7]}, on the fit half, "
        "positions only, no outcome of a silenced trial read and nothing scored. Intervals are 95% "
        "over 1,000 resamples of sessions. g is a phenomenological rate of the decoded collapse, "
        "read where the decode reads the silenced population (D-259).",
        "",
        "## Step 3, the late light's profile",
        "",
        f"Over {li['trials']} fit-half silenced trials, the light comes on {li['onset']:.3f} s "
        f"after the delay's start, range {li['onset_range'][0]:.3f} to {li['onset_range'][1]:.3f}, "
        f"and stays on {li['full']:.3f} s, range {li['full_range'][0]:.3f} to "
        f"{li['full_range'][1]:.3f}. The events hold no laser trace, so the ramp is 0, as the "
        "early light's row has it.",
        "",
        "## Step 4, each site's pull, and step 5, SC043's",
        "",
        "| group | condition | sessions | trials, right and left instructed | g per second | "
        "undisturbed sides under the light, right and left |",
        "|---|---|---|---|---|---|",
    ]
    for group, conds in r["groups"].items():
        for c, x in conds.items():
            if c.startswith("_"):
                continue
            bound = ", at the bound" if x["at_bound"] else ""
            lines.append(
                f"| {group} | {c} | {x['sessions']} | {x['trials']['right']} and "
                f"{x['trials']['left']} | {x['g']:.3f} ({_iv(x['interval'])}){bound} | "
                f"{x['under']['right']:+.3f} and {x['under']['left']:+.3f} |"
            )
    lines += ["", "## The secondary, the reset-point form, read as D-260 reads it", "",
              "| group | condition | reset point on the engine's coordinate | share of the gap, "
              "both, right and left instructed | rate g per second |",
              "|---|---|---|---|---|"]  # fmt: skip
    for group, conds in r["groups"].items():
        for c, x in conds.items():
            sec = None if c.startswith("_") else x["secondary"]
            if sec is None:
                continue
            sh, iv = sec["share"], sec["intervals"]
            lines.append(
                f"| {group} | {c} | {sec['reset']:+.3f} ({iv['reset'][0]:+.3f} to "
                f"{iv['reset'][1]:+.3f}) | {sh['both']:+.3f}, {sh['right']:+.3f} and "
                f"{sh['left']:+.3f} | {sec['g']:.2f} ({_iv(iv['g'])}) |"
            )
    sham = r["groups"].get("SC043", {})
    lines += [
        "",
        "D-203's rule for SC043, that its fitted push spans zero: "
        + (
            ", ".join(
                f"{c} {'spans zero' if x['interval'][0] <= 0 else 'does not span zero'}"
                for c, x in sham.items()
                if not c.startswith("_")
            )
            or "no SC043 session"
        )
        + ".",
    ]
    if r["failed"]:
        lines += [
            "",
            "Sessions without an instrument or a sigma: "
            + ", ".join(f"{p['session']} ({p['failure']})" for p in r["failed"])
            + ".",
        ]
    lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main())
