"""D-253, the engine at the behavioural sigma with the measured lapses, before and after.
Exploratory.

On Aarushi's ruling the engine changes in two parameters, and the record says so plainly so that no
hit is credited to sigma alone: every session's read sigma times 0.453, the factor at which the
ball's error curve fits Inagaki's (D-247), and the comparator's measured lapses, right licks far to
the left and left licks far to the right, 0.122 and 0.127 on Chen and 0.124 and 0.109 on Inagaki
(D-214), Finkelstein taking Chen's as borrowed. Each part runs twice with the same random numbers,
before, at the read sigma with no lapse, and after, so the before column checks itself against the
record it reproduces. Only the engine's runs change: every start, posterior, fitted push and read
is as recorded. The delay-curve preset is a calibration and does not run, since the factor is set
from that curve.

- The presets (``intention.bio.engine.presets``), every one but the delay curve, through
  ``run_preset``, with the parameters before and after.
- Row 2, Inagaki's wrong-side share under bilateral silencing at 0.3 mW, under both start rules of
  the cross-lab spec, posterior starts and stable-point starts (D-169), store only, as
  ``crosslab_prediction_v2_exploratory`` runs it at each Chen session's sigma, with Inagaki's
  lapses since the licks are Inagaki's. Its targets are marked not independent of the sigma's
  calibration, which used Inagaki's undisturbed trials.
- Row 4, Chen's undisturbed error rate from sigma, as ``chen_undisturbed_error_exploratory`` runs
  it, each session's runs from both stable points through the 1.7 s delay, with Chen's lapses.
- Row 5's gate, the right-lick share on Finkelstein's plain lick-left drift trials with no pulse,
  from each trial's posterior at each onset's time, as ``d215_prediction`` runs it, with Chen's
  lapses borrowed. Plain trials only, whose outcomes the lock does not hold, and the score half
  stays unread whatever the gate does.
- 000363's displacements 100 ms after light off, from the presets, against an interval at that
  time computed here from D-206's own run file, over 1,000 resamples of sessions.

Lapses act in expectation where a share is read: a run whose plan ends on the left licks right at
the left-end rate, one on the right licks left at the right-end rate. For the silencing rows the
light-on share less the light-off share is reported beside, where the lapse roughly cancels, as the
cleaner reading of the push.

The readings, fixed before the run, each row by its own recorded rule. Row 2: the gate holds when
the mice's unperturbed 13.82% lies inside the engine's light-off interval, and the row is a hit when
the gate holds and the 0.3 mW target, 20.62%, lies inside the light-on interval, a miss when it
does not, and not a prediction when the gate fails. Beside it, the light-on less light-off change
against the mice's, a hit when the mice's change lies inside the engine's. The inagaki_0.3 preset
by the same rule. Row 4: a hit when the observed 17.79% lies inside the predicted interval. Row 5:
the gate holds when the observed 15.7% lies inside the predicted interval at both onsets. 000363:
a hit when the engine's displacement lies inside the record's interval at 100 ms. The Finkelstein
distractor presets' targets carry no interval, so they are reported without a verdict.

Writes reports/bio/engine/behavioural_sigma_d253.md and its run file.

    caffeinate -i uv run python scripts/bio/engine_behavioural_sigma_d253.py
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
import chen_undisturbed_error_exploratory as ue
import crosslab_prediction_v2_exploratory as cl
import d215_prediction as dp

from intention.bio.data.format import git_commit
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import distractor as dx
from intention.bio.engine import presets as pr
from intention.bio.engine.params import Param, Parameters
from intention.bio.fit import chen_scoring as cs
from intention.bio.fit import crosslab, reading
from intention.bio.toy.config import load_config
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "behavioural_sigma_d253.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "behavioural_sigma_d253.json.gz"
D206 = REPO_ROOT / "reports" / "bio" / "map2024" / "light_off_displacement.json.gz"
RESAMPLES, SEED = 1000, 20261103
LAG_100 = 2  # D-206's lagged bins: at light off, then +50 ms, then +100 ms
KINDS = ("before", "after")


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def params(kind: str) -> Parameters:
    """The load list after D-253, or before it: the factor at one and no lapse row."""
    p = Parameters.load()
    if kind == "after":
        return p
    rows = {k: v for k, v in p.rows.items() if not k.startswith("lapse.")}
    rows["noise.factor"] = Param("noise.factor", 1.0, "C", "the read sigma, before D-253")
    return Parameters(rows, p.source)


def factor_and_lapse(kind: str, dataset: str) -> tuple[float, dict[str, float] | None]:
    p = params(kind)
    key = f"lapse.{dataset}"
    return float(p.get("noise.factor")), (p.get(key) if p.has(key) else None)


def wrong_with_lapse(
    wrong_ball: np.ndarray, side: np.ndarray, lapse: dict[str, float] | None
) -> Any:
    """Each run's chance of licking against its instruction, from whether its plan ended on the
    wrong side, with the lapses in expectation."""
    if lapse is None:
        return wrong_ball.astype(float)
    a, b = lapse["right_far_left"], lapse["left_far_right"]
    right = side == 1  # a right-instructed run is wrong when it licks left
    return np.where(
        right,
        np.where(wrong_ball, 1 - a, b),
        np.where(wrong_ball, 1 - b, a),
    )


# the presets


def preset_job(job: tuple[str, str]) -> dict[str, Any]:
    name, kind = job
    preset = next(x for x in pr.PRESETS if x.name == name)
    return pr.run_preset(preset, params(kind), seed=0)


# row 2, the cross-lab spec's two start rules, store only


def row2_session(job: dict[str, Any]) -> dict[str, Any]:
    """One Chen session's store runs under both start rules, as ``cl.run_session`` draws them."""
    sid, sigma, kind = job["session"], job["sigma"], job["kind"]
    factor, lapse = factor_and_lapse(kind, "inagaki2019")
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

    def share(start: np.ndarray, side: np.ndarray, site: int, g: float) -> float:
        z = ss.ball(land, crosslab.TIMING, side, np.full(side.size, site, dtype=np.int8),
                    sigma * factor, push=ss.Push(collapse={"left": 0.0, "right": 0.0, "both": g}),
                    seed=seed, config=config, start=start, edges=(lo, hi))  # fmt: skip
        end = z[:, -1].astype(float)
        wrong_ball = np.where(side == 1, end < ridge, end > ridge)
        return float(np.mean(wrong_with_lapse(wrong_ball, side, lapse)))

    row: dict[str, Any] = {"session": sid}
    for variant, (start, side) in starts.items():
        row[f"{variant}/off"] = share(start, side, 0, 0.0)
        row[f"{variant}/on"] = [share(start, side, ss.SITE_CODES["both"], g)
                                for g in job["engine_g"][variant]]  # fmt: skip
    return row


def row2_pool(rows: list[dict[str, Any]], engine_g: dict[str, list[float]],
              g: dict[str, Any]) -> dict[str, Any]:  # fmt: skip
    """The store's light-off and light-on shares and their difference over resamples of the
    sessions, the light-on paired with resampled g, its resamples drawn as ``cl.pool`` draws."""
    rng = np.random.default_rng(reading.seed_of("crosslab", "v2/pooled", "all"))
    picks = rng.integers(0, len(rows), size=(cl.RESAMPLES, len(rows)))
    out: dict[str, Any] = {}
    for variant in cl.VARIANTS:
        gs, boot, best = np.asarray(engine_g[variant]), g[variant]["boot"], g[variant]["g"]
        off = np.array([r[f"{variant}/off"] for r in rows])
        on = np.array([r[f"{variant}/on"] for r in rows])
        at = np.array([[np.interp(x, gs, s) for s in on] for x in boot])
        off_b = off[picks].mean(axis=1)
        on_b = np.take_along_axis(at, picks, axis=1).mean(axis=1)
        on_mean = float(np.mean([np.interp(best, gs, s) for s in on]))
        out[variant] = {
            "off": {"mean": float(off.mean()), "interval": _iv(off_b)},
            "on": {"mean": on_mean, "interval": _iv(on_b)},
            "change": {"mean": on_mean - float(off.mean()), "interval": _iv(on_b - off_b)},
        }
    return out


def _iv(x: Any) -> list[float]:
    return [float(v) for v in np.percentile(x, [2.5, 97.5])]


def row2_targets() -> dict[str, Any]:
    """Supplementary Table 2's wrong-side shares and their change, over resamples of its rows."""
    table = crosslab.table_two()
    off = 1.0 - np.array([r["unperturbed"] for r in table]) / 100.0
    on = 1.0 - np.array([r["0.3 mW"] for r in table]) / 100.0
    picks = np.random.default_rng(SEED).integers(0, off.size, size=(RESAMPLES, off.size))
    return {"off": float(off.mean()), "on": float(on.mean()), "change": float((on - off).mean()),
            "change_interval": _iv((on - off)[picks].mean(axis=1))}  # fmt: skip


def row2_read(pooled: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    out = {}
    for variant, x in pooled.items():
        gate = x["off"]["interval"][0] <= target["off"] <= x["off"]["interval"][1]
        holds = x["on"]["interval"][0] <= target["on"] <= x["on"]["interval"][1]
        change = x["change"]["interval"][0] <= target["change"] <= x["change"]["interval"][1]
        out[variant] = {"gate": bool(gate), "row": ("hit" if holds else "miss") if gate
                        else "not a prediction", "change": "hit" if change else "miss"}  # fmt: skip
    return out


# row 4, Chen's undisturbed error rate from sigma


def row4_session(job: tuple[str, float, int, int, str]) -> dict[str, Any]:
    sid, sigma, n, n_right, kind = job
    factor, lapse = factor_and_lapse(kind, "chen2021")
    across = ue._ending_across(sid, sigma * factor)
    right = wrong_with_lapse(np.array([True]), np.array([1]), lapse)[0] * across["right"] + (
        wrong_with_lapse(np.array([False]), np.array([1]), lapse)[0] * (1 - across["right"])
    )
    left = wrong_with_lapse(np.array([True]), np.array([-1]), lapse)[0] * across["left"] + (
        wrong_with_lapse(np.array([False]), np.array([-1]), lapse)[0] * (1 - across["left"])
    )
    return {"session": sid, "predicted": (n_right * right + (n - n_right) * left) / n}


# row 5's gate


def row5_session(job: tuple[str, str]) -> dict[str, Any]:
    """One Finkelstein session's gate as ``dp._gate_job`` runs it, the runs' sigma scaled and
    the borrowed lapses applied to each trial's chance of a right lick."""
    sid, kind = job
    factor, lapse = factor_and_lapse(kind, "finkelstein2021")
    b = dp._bundle(sid, ("plain",))
    if isinstance(b, str):
        return {"session": sid, "failure": b}
    drift, rng = dp.drift(), dp._rng(sid, "gate")
    chain = dx.step(b, drift)
    out: dict[str, Any] = {"session": sid, "failure": "", "weight": b.plain_weight.tolist(),
                           "right": b.plain_right, "total": b.plain_total}  # fmt: skip
    for onset, at in fk.ONSETS.items():
        if not b.plain.shape[0]:
            out[onset] = []
            continue
        post = dx.posterior_at(b.plain, chain, round(at / dx.BIN_S))
        z0 = dx.starts(post, b.grid, dx.DRAWS, drift, rng)
        end, _ = dx.run(z0.ravel(), drift, b.sigma * factor, np.zeros(1), pulse_steps=0,
                        steps=round((fk.DELAY_S - at + b.latency) / dx.DT_S), rng=rng)  # fmt: skip
        p = (end[0] >= drift.boundary).reshape(-1, dx.DRAWS).mean(axis=1)
        if lapse is not None:  # a lick-left trial: a right lick from a plan on the right or a lapse
            p = p * (1 - lapse["left_far_right"]) + (1 - p) * lapse["right_far_left"]
        out[onset] = p.tolist()
    return out


# 000363's intervals at 100 ms


def displacement_intervals() -> dict[str, list[float]]:
    """D-206's displacement 100 ms after light off, its interval over resamples of sessions, as
    D-206 pooled its first bin: every session's silenced and reference trials pooled."""
    rec = _gz(D206)
    ok = [r for r in rec["per_session"] if not r["failure"]]
    draws = np.random.default_rng(SEED).integers(0, len(ok), size=(RESAMPLES, len(ok)))
    out = {}
    for key in rec["lagged"]:

        def shift(rows: list[dict[str, Any]], key: str = key) -> float:
            sil = np.concatenate([r["cells"][key]["by_lag"][LAG_100]["silenced"] for r in rows])
            ref = np.concatenate([r["cells"][key]["by_lag"][LAG_100]["reference"] for r in rows])
            return float(np.mean(sil) - np.mean(ref))

        out[key] = [shift(ok), *_iv([shift([ok[i] for i in d]) for d in draws])]
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    out: dict[str, Any] = {"commit": commit, "factor": params("after").get("noise.factor")}
    names = [p.name for p in pr.PRESETS if p.name != "inagaki_delays"]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(preset_job, [(nm, k) for nm in names for k in KINDS]))
        out["presets"] = {nm: {k: got[2 * i + j] for j, k in enumerate(KINDS)}
                          for i, nm in enumerate(names)}  # fmt: skip
        print(f"presets, {time.time() - start:.0f} s", flush=True)

        paths = [str(p) for p in sorted((PROCESSED_ROOT / cl.DATASET).glob("*.npz"))]
        prepared = [p for p in pool.map(cl.prepare, paths) if p is not None]
        used = [p for p in prepared if not p["failure"]]
        g, engine_g = cl.fit_g(used)
        grids = np.concatenate([p["grid"] for p in used])
        posterior = np.concatenate([p["posterior"] for p in used])
        sides = np.concatenate([p["side"] for p in used])
        fit = cl._load(cl.FIT)
        p_right = {r["session"]: r["right"] / r["trials"] for r in cl._load(cl.SIDES)["sessions"]}
        chen = [s for s in fit["sessions"] if not s["failure"]]
        target = row2_targets()
        out["row2"] = {"target": target, "g": {v: g[v]["g"] for v in cl.VARIANTS}}
        for kind in KINDS:
            jobs = [{"session": s["session"], "sigma": float(s["sigma"]), "kind": kind,
                     "p_right": p_right[s["session"]], "grid": grids, "posterior": posterior,
                     "side": sides, "engine_g": engine_g} for s in chen]  # fmt: skip
            pooled = row2_pool(list(pool.map(row2_session, jobs)), engine_g, g)
            out["row2"][kind] = {"pooled": pooled, "read": row2_read(pooled, target)}
        print(f"row 2, {time.time() - start:.0f} s", flush=True)

        rec4 = _gz(ue.OUT / "runs" / "exploratory_undisturbed_error.json.gz")
        sess = rec4["sessions"]
        observed = rec4["pooled"]["observed"]["mean"]
        draws = np.random.default_rng(SEED).integers(0, len(sess), size=(RESAMPLES, len(sess)))
        out["row4"] = {"observed": observed, "recorded": rec4["pooled"]["from_sigma"]["mean"]}
        for kind in KINDS:
            jobs4 = [(s["session"], float(s["sigma"]), int(s["trials"]), int(s["right"]), kind)
                     for s in sess]  # fmt: skip
            pred = np.array([r["predicted"] for r in pool.map(row4_session, jobs4)])
            iv = _iv([pred[d].mean() for d in draws])
            read = "hit" if iv[0] <= observed <= iv[1] else "miss"
            out["row4"][kind] = {"predicted": float(pred.mean()), "interval": iv, "read": read}
        print(f"row 4, {time.time() - start:.0f} s", flush=True)

        out["row5"] = {}
        for kind in KINDS:
            got5 = list(pool.map(row5_session, [(sid, kind) for sid in dp.sessions()]))
            out["row5"][kind] = dx.pool_gate(got5, dp.SEED)
        print(f"row 5, {time.time() - start:.0f} s", flush=True)
    out["displacement_intervals"] = displacement_intervals()
    out["seconds"] = time.time() - start
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _pc(x: float) -> str:
    return f"{100 * x:.2f}%"


def _pci(x: dict[str, Any]) -> str:
    return f"{_pc(x['mean'])} ({_pc(x['interval'][0])} to {_pc(x['interval'][1])})"


def note(r: dict[str, Any]) -> list[str]:
    lines = [
        "# D-253, the engine at the behavioural sigma with the measured lapses",
        "",
        f"Exploratory, built by `scripts/bio/engine_behavioural_sigma_d253.py` at "
        f"{r['commit'][:7]}. The engine changed in two parameters, every session's read sigma "
        f"times {r['factor']:.3f} and the comparator's measured lapses, Finkelstein's borrowed "
        "from Chen, so no hit is credited to sigma alone. Before is the read sigma with no lapse, "
        "with the same random numbers. Only the engine's runs change.",
        "",
        "## Row 2, Inagaki at 0.3 mW, both start rules",
        "",
        "Not independent of the sigma's calibration, which used Inagaki's undisturbed trials. "
        f"Targets: {_pc(r['row2']['target']['off'])} unperturbed, "
        f"{_pc(r['row2']['target']['on'])} at 0.3 mW, a change of "
        f"{_pc(r['row2']['target']['change'])} ({_pc(r['row2']['target']['change_interval'][0])} "
        f"to {_pc(r['row2']['target']['change_interval'][1])}).",
        "",
        "| start rule | | light off | light on | change | gate | row | change read |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for variant in cl.VARIANTS:
        for kind in KINDS:
            x = r["row2"][kind]["pooled"][variant]
            v = r["row2"][kind]["read"][variant]
            lines.append(
                f"| {variant} | {kind} | {_pci(x['off'])} | {_pci(x['on'])} | {_pci(x['change'])} "
                f"| {'holds' if v['gate'] else 'fails'} | {v['row']} | {v['change']} |"
            )
    r4 = r["row4"]
    lines += [
        "",
        "## Row 4, Chen's undisturbed error rate",
        "",
        f"Observed {_pc(r4['observed'])}, and the record's prediction from sigma "
        f"{_pc(r4['recorded'])}. Before, predicted {_pc(r4['before']['predicted'])} "
        f"({_pc(r4['before']['interval'][0])} to {_pc(r4['before']['interval'][1])}), "
        f"{r4['before']['read']}. After, {_pc(r4['after']['predicted'])} "
        f"({_pc(r4['after']['interval'][0])} to {_pc(r4['after']['interval'][1])}), "
        f"{r4['after']['read']}.",
        "",
        "## Row 5's gate, Finkelstein's plain lick-left trials",
        "",
        "Plain trials only. The score half stays unread whatever the gate does.",
        "",
        "| | observed | early onset | late onset | gate |",
        "|---|---|---|---|---|",
    ]
    for kind in KINDS:
        x = r["row5"][kind]
        lines.append(
            f"| {kind} | {_pc(x['observed'])} | {_pc(x['early']['predicted'])} "
            f"({_pc(x['early']['interval'][0])} to {_pc(x['early']['interval'][1])}) | "
            f"{_pc(x['late']['predicted'])} ({_pc(x['late']['interval'][0])} to "
            f"{_pc(x['late']['interval'][1])}) | {'holds' if x['holds'] else 'fails'} |"
        )
    lines += inagaki_preset(r)
    lines += ["", "## The presets", "", "| preset | before | after |", "|---|---|---|"]
    for nm, x in r["presets"].items():
        lines.append(f"| {nm} | {_brief(x['before'])} | {_brief(x['after'])} |")
    lines += ["", "000363's displacements 100 ms after light off, with the record's interval at "
              "that time computed here from D-206's run file.", "",
              "| site and instructed side | recorded | before | after |",
              "|---|---|---|---|"]  # fmt: skip
    iv = r["displacement_intervals"]
    for site in ("left", "right", "both"):
        x = r["presets"][f"map2024_{site}"]
        for side in ("right", "left"):
            rec = iv[f"alm_{site} {side}"]
            cells = []
            for kind in KINDS:
                res = x[kind].get("engine", {})
                v = res.get(f"{side} instructed")
                cells.append("refused" if v is None else
                             f"{v:+.3f}, {'hit' if rec[1] <= v <= rec[2] else 'miss'}")  # fmt: skip
            lines.append(f"| {site}, {side} | {rec[0]:+.3f} ({rec[1]:+.3f} to {rec[2]:+.3f}) | "
                         f"{cells[0]} | {cells[1]} |")  # fmt: skip
    lines.append("")
    return lines


def inagaki_preset(r: dict[str, Any]) -> list[str]:
    """The inagaki_0.3 preset, at Inagaki's own read sigmas and stable-point starts, read by row
    2's rule, its change's interval taken over runs as if the two arms were independent."""
    t = r["row2"]["target"]
    lines = ["", "## The inagaki_0.3 preset, by row 2's rule", "",
             "| | light off | light on | change | gate | row | change read |",
             "|---|---|---|---|---|---|---|"]  # fmt: skip
    for kind in KINDS:
        e = r["presets"]["inagaki_0.3"][kind]["engine"]
        off, on = e["light off"], e["light on"]
        n = off["runs"]
        diff = on["value"] - off["value"]
        half = 1.96 * np.sqrt(
            (on["value"] * (1 - on["value"]) + off["value"] * (1 - off["value"])) / n
        )
        gate = off["interval"][0] <= t["off"] <= off["interval"][1]
        row = (
            ("hit" if on["interval"][0] <= t["on"] <= on["interval"][1] else "miss")
            if gate
            else ("not a prediction")
        )
        change = "hit" if diff - half <= t["change"] <= diff + half else "miss"
        lines.append(
            f"| {kind} | {_pc(off['value'])} ({_pc(off['interval'][0])} to "
            f"{_pc(off['interval'][1])}) | {_pc(on['value'])} ({_pc(on['interval'][0])} to "
            f"{_pc(on['interval'][1])}) | {_pc(diff)} ({_pc(diff - half)} to {_pc(diff + half)}) "
            f"| {'holds' if gate else 'fails'} | {row} | {change} |"
        )
    return lines


def _brief(x: dict[str, Any]) -> str:
    if x.get("refused"):
        return "refused"
    res = x.get("engine", {})
    parts = []
    for k, v in res.items():
        if isinstance(v, dict) and "value" in v:
            parts.append(f"{k} {_pc(v['value'])}")
        elif isinstance(v, float):
            parts.append(f"{k} {v:+.3f}")
    return ", ".join(parts)


if __name__ == "__main__":
    sys.exit(main())
