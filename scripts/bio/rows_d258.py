"""D-258's rows: Inagaki's bilateral row and the presets with the direct channel in the reset-point
form. Exploratory, on records and the engine, no outcome of a silenced trial read.

Before is D-253's after, read from its record: the behavioural sigma, the measured lapses, and the
pull toward zero at g 1.997. After, the engine as D-258 leaves it, the only change the direct
channel's form: a pull toward Inagaki's measured reset point at 0.3 mW at its measured rate, both
read from the fit half's positions (`reports/bio/engine/reset_points_d258.md`), nothing fitted to
a flip rate.

- Row 2, Inagaki at 0.3 mW, under both start rules of the cross-lab spec, posterior starts and
  stable point starts (D-169), each Chen session's sigma times 0.453 in turn as D-253 ran it, with
  Inagaki's lapses. The light runs at a 3 by 3 grid of the read's rate g and reset point, at the
  ends of their 95% intervals and at the point, and each of 1,000 resamples of Chen's sessions is
  paired with one of the read's own 1,000 resampled pairs, the light-on share carried between the
  grid's points bilinearly in log g and the reset point. Its targets are marked not independent
  of the sigma's calibration, which used Inagaki's undisturbed trials.
- Every preset but the delay curve, through ``run_preset``, beside D-253's after, the three Chen
  presets and Inagaki's 0.2 mW preset running for the first time.

The readings, fixed before the run, as D-253 read each. Row 2: the gate holds when the mice's
13.82% lies inside the light-off interval, a hit when it holds and 20.62% lies inside the light-on
interval, a miss when it does not, not a prediction when the gate fails, and the light-on less
light-off change a hit when the mice's change lies inside the engine's. The inagaki_0.3 preset by
row 2's rule. 000363's displacements a hit when the engine's lies inside the record's interval at
100 ms (D-253). The Chen presets and Inagaki's 0.2 mW preset are reported without a verdict, their
targets being positions or shares with no recorded interval.

Writes reports/bio/engine/rows_d258.md and its run file.

    caffeinate -i uv run python scripts/bio/rows_d258.py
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crosslab_prediction_v2_exploratory as cl
import engine_behavioural_sigma_d253 as d253
import reset_points_d258 as rp

from intention.bio.data.format import git_commit
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import presets as pr
from intention.bio.fit import chen_scoring as cs
from intention.bio.fit import crosslab, reading
from intention.bio.toy.config import load_config
from intention.bio.toy.v2 import session as ss

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "rows_d258.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "rows_d258.json.gz"
CONDITION = "alm_both, 0.3 mW"
RESAMPLES, SEED = 1000, 20261103


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def row2_session(job: dict[str, Any]) -> dict[str, Any]:
    """One Chen session's runs under both start rules, as ``d253.row2_session`` draws them, the
    light a pull toward the reset point at each grid point."""
    sid, sigma = job["session"], job["sigma"]
    factor, lapse = d253.factor_and_lapse("after", "inagaki2019")
    fit = cl._load(cl.FIT)
    lo, hi = fit["pooled"]["range"]
    left, ridge, right = crosslab.ridge(fit)
    store = cs.models_from(fit["pooled"])["store"]
    config = load_config()
    seed = reading.seed_of("crosslab", sid, "v2/ball") % 2**63
    rng = np.random.default_rng(reading.seed_of("crosslab", sid, "v2/starts"))
    pick = rng.integers(0, job["side"].size, cl.RUNS)
    cdf = job["posterior"][pick].cumsum(axis=1)
    point = np.minimum((cdf < rng.random(cl.RUNS)[:, None]).sum(axis=1), cdf.shape[1] - 1)
    drawn = job["grid"][pick, point]
    side_b = np.where(rng.random(cl.RUNS) < job["p_right"], 1, -1).astype(np.int8)
    starts = {
        "posterior": (np.clip(drawn, lo, hi), job["side"][pick]),
        "stable points": (np.where(side_b == 1, right, left), side_b),
    }
    land = crosslab.Fitted("store", {}, max(abs(lo), abs(hi)), 0.0, 2.0, model=store)

    def share(start: np.ndarray, side: np.ndarray, g: float, reset: float) -> float:
        site = ss.SITE_CODES["both"] if g > 0 else 0
        push = ss.Push(collapse={"left": 0.0, "right": 0.0, "both": g},
                       force={"left": 0.0, "right": 0.0, "both": g * reset})  # fmt: skip
        z = ss.ball(land, crosslab.TIMING, side, np.full(side.size, site, dtype=np.int8),
                    sigma * factor, push=push, seed=seed, config=config, start=start,
                    edges=(lo, hi))  # fmt: skip
        end = z[:, -1].astype(float)
        wrong_ball = np.where(side == 1, end < ridge, end > ridge)
        return float(np.mean(d253.wrong_with_lapse(wrong_ball, side, lapse)))

    row: dict[str, Any] = {"session": sid}
    for variant, (start, side) in starts.items():
        row[f"{variant}/off"] = share(start, side, 0.0, 0.0)
        row[f"{variant}/on"] = [[share(start, side, g, r) for r in job["resets"]]
                                for g in job["gs"]]  # fmt: skip
    return row


def on_at(grid: np.ndarray, gs: np.ndarray, rs: np.ndarray, g: float, r: float) -> float:
    """A session's light-on share, (g, reset) grid, carried bilinearly in log g and the reset."""
    lg = np.log(gs)
    x = float(np.clip(np.log(g), lg[0], lg[-1]))
    y = float(np.clip(r, rs[0], rs[-1]))
    along = np.array([np.interp(y, rs, grid[i]) for i in range(gs.size)])
    return float(np.interp(x, lg, along))


def row2_part(pool: ProcessPoolExecutor, read: dict[str, Any]) -> dict[str, Any]:
    paths = [str(p) for p in sorted((PROCESSED_ROOT / cl.DATASET).glob("*.npz"))]
    used = [p for p in pool.map(cl.prepare, paths) if p is not None and not p["failure"]]
    grids = np.concatenate([p["grid"] for p in used])
    posterior = np.concatenate([p["posterior"] for p in used])
    sides = np.concatenate([p["side"] for p in used])
    p_right = {r["session"]: r["right"] / r["trials"] for r in cl._load(cl.SIDES)["sessions"]}
    chen = [s for s in cl._load(cl.FIT)["sessions"] if not s["failure"]]
    iv = read["intervals"]
    gs = np.array(sorted({iv["g"][0], read["g"], iv["g"][1]}))
    rs = np.array(sorted({iv["reset"][0], read["reset"], iv["reset"][1]}))
    jobs = [{"session": s["session"], "sigma": float(s["sigma"]), "p_right": p_right[s["session"]],
             "grid": grids, "posterior": posterior, "side": sides, "gs": gs.tolist(),
             "resets": rs.tolist()} for s in chen]  # fmt: skip
    rows = list(pool.map(row2_session, jobs))
    picks = np.random.default_rng(SEED).integers(0, len(rows), size=(RESAMPLES, len(rows)))
    pairs = np.array(read["boot"])[:RESAMPLES]
    target = d253.row2_targets()
    out: dict[str, Any] = {"target": target, "g": read["g"], "reset": read["reset"],
                           "grid": {"g": gs.tolist(), "reset": rs.tolist()}}  # fmt: skip
    pooled = {}
    for variant in cl.VARIANTS:
        off = np.array([r[f"{variant}/off"] for r in rows])
        grid = [np.array(r[f"{variant}/on"]) for r in rows]
        on_point = np.array([on_at(gd, gs, rs, read["g"], read["reset"]) for gd in grid])
        on_b = np.array([np.mean([on_at(grid[i], gs, rs, *pairs[b]) for i in picks[b]])
                         for b in range(RESAMPLES)])  # fmt: skip
        off_b = off[picks].mean(axis=1)
        pooled[variant] = {
            "off": {"mean": float(off.mean()), "interval": d253._iv(off_b)},
            "on": {"mean": float(on_point.mean()), "interval": d253._iv(on_b)},
            "change": {"mean": float(on_point.mean() - off.mean()),
                       "interval": d253._iv(on_b - off_b)},
        }  # fmt: skip
    out["pooled"] = pooled
    out["read"] = d253.row2_read(pooled, target)
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    read = _gz(rp.RUN)["datasets"]["inagaki2019"][CONDITION]
    before = _gz(d253.RUN)
    names = [p.name for p in pr.PRESETS if p.name != "inagaki_delays"]
    with ProcessPoolExecutor(max_workers=3) as pool:
        out: dict[str, Any] = {"commit": commit, "row2": row2_part(pool, read)}
        print(f"row 2, {time.time() - start:.0f} s", flush=True)
        after = list(pool.map(d253.preset_job, [(nm, "after") for nm in names]))
    out["presets"] = {nm: {"before": before["presets"][nm]["after"], "after": a}
                      for nm, a in zip(names, after, strict=True)}  # fmt: skip
    out["before_row2"] = before["row2"]["after"]
    out["displacement_intervals"] = before["displacement_intervals"]
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    t = r["row2"]["target"]
    lines = [
        "# D-258's rows, the direct channel as a pull toward the measured reset point",
        "",
        f"Exploratory, built by `scripts/bio/rows_d258.py` at {r['commit'][:7]}. Before is D-253's "
        "after, the pull toward zero at g 1.997. After, the pull toward Inagaki's reset point at "
        f"0.3 mW, {r['row2']['reset']:+.3f}, at its rate, {r['row2']['g']:.2f} per second, both "
        "read from the fit half's positions, nothing fitted to a flip rate. Intervals are 95% over "
        "1,000 resamples of sessions, each paired with one of the read's resampled pairs.",
        "",
        "## Row 2, Inagaki at 0.3 mW",
        "",
        "Not independent of the sigma's calibration. Targets "
        f"{d253._pc(t['off'])} with no light, {d253._pc(t['on'])} at 0.3 mW, a change of "
        f"{d253._pc(t['change'])}.",
        "",
        "| start rule | | light off | light on | change | gate | row | change read |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for variant in cl.VARIANTS:
        for label, block in (("before", r["before_row2"]), ("after", r["row2"])):
            x, v = block["pooled"][variant], block["read"][variant]
            lines.append(
                f"| {variant} | {label} | {d253._pci(x['off'])} | {d253._pci(x['on'])} | "
                f"{d253._pci(x['change'])} | {'holds' if v['gate'] else 'fails'} | {v['row']} | "
                f"{v['change']} |"
            )
    lines += ["", "## The presets", "", "| preset | before | after |", "|---|---|---|"]
    for nm, x in r["presets"].items():
        lines.append(f"| {nm} | {d253._brief(x['before'])} | {d253._brief(x['after'])} |")
    iv = r["displacement_intervals"]
    lines += ["", "000363's displacements 100 ms after light off against the record's interval at "
              "that time (D-253).", "", "| site and instructed side | recorded | before | after |",
              "|---|---|---|---|"]  # fmt: skip
    for site in ("left", "right", "both"):
        x = r["presets"][f"map2024_{site}"]
        for side in ("right", "left"):
            rec = iv[f"alm_{site} {side}"]
            cells = []
            for kind in ("before", "after"):
                v = x[kind].get("engine", {}).get(f"{side} instructed")
                cells.append("refused" if v is None else
                             f"{v:+.3f}, {'hit' if rec[1] <= v <= rec[2] else 'miss'}")  # fmt: skip
            lines.append(f"| {site}, {side} | {rec[0]:+.3f} ({rec[1]:+.3f} to {rec[2]:+.3f}) | "
                         f"{cells[0]} | {cells[1]} |")  # fmt: skip
    lines.append("")
    return lines


if __name__ == "__main__":
    sys.exit(main())
