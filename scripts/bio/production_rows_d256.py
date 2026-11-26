"""D-256's rows: the rows D-253 ran, with the starts supplied by the engine's own production.
Exploratory, on undisturbed trials' records and the engine, no outcome of a silenced trial read.

The engine now carries one more measured part, production, the cue's pull toward the instructed
well fitted by shape to the measured mean path on Chen, Inagaki and Finkelstein's plain trials
(``production_fit_d256``), each run starting at the sample's onset from the measured distribution
there with the read error removed. Before is D-253's after, read from its record. After, the engine
with its production rows and everything else as D-253 left it, the behavioural sigma and the
measured lapses, each run's sigma that of the session it stands for times 0.453.

- Row 2, Inagaki at 0.3 mW, under both lights: each Chen session's sigma in turn on Inagaki's
  trial, as the cross-lab spec ran it, both instructed sides weighted by the session's share of
  right-instructed trials, Inagaki's production and lapses, the light off, and the light on at the
  engine's pull g and at the nine values spanning its resampled g under stable point starts
  (D-169), pooled over sessions and paired with the resampled g as D-253 pooled them. Its targets
  are not independent of the sigma's calibration nor of Inagaki's production, both taken from
  Inagaki's undisturbed trials.
- Row 4, Chen's undisturbed error rate: each session's runs of both sides through its sample and
  delay, weighted by its trials of each side, pooled over sessions.
- Row 5's gate, Finkelstein's plain lick-left trials with no pulse: each session's runs, weighted as
  D-215's gate weighted its plain trials, Chen's lapses borrowed. With production the starts no
  longer depend on a pulse's onset, so there is one gate where D-215 had two. The score half stays
  unread whatever the gate does.
- The inagaki_0.3 preset at Inagaki's own read sigmas.

The readings, fixed before the run, each row by its own rule as D-253 read it. Row 2: the gate
holds when the mice's 13.82% lies inside the light-off interval, the row is a hit when the gate
holds and 20.62% lies inside the light-on interval, a miss when it does not, and not a prediction
when the gate fails, and the light-on less light-off change is a hit when the mice's change lies
inside the engine's. Row 4: a hit when the observed 17.79% lies inside the predicted interval.
Row 5: the gate holds when the observed share lies inside the predicted interval, and if it holds,
the predictions that follow it are the engine's first with every part supplied by data rather than
by a start rule. The preset by row 2's rule. Intervals are 95% over 1,000 resamples of sessions.

Writes reports/bio/engine/production_rows_d256.md and its run file.

    caffeinate -i uv run python scripts/bio/production_rows_d256.py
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
import engine_behavioural_sigma_d253 as d253

from intention.bio.data.format import git_commit
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import Direct, TrialSpec, run_trial
from intention.bio.engine import presets as pr
from intention.bio.engine.params import Param, Parameters
from intention.bio.fit import reading

OUT = REPO_ROOT / "reports" / "bio" / "engine" / "production_rows_d256.md"
RUN = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "production_rows_d256.json.gz"
D253 = d253.RUN
GATE = dp.RUNS / "gate.json.gz"
RUNS, RESAMPLES, SEED = 1000, 1000, 20261103
DIRECT = "direct.inagaki2019.both.0.3"


def _gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def with_g(g: float) -> Parameters:
    p = Parameters.load()
    row = Param(DIRECT, {"form": "pull to zero", "g": g}, "B", "the engine's g, resampled")
    return Parameters(p.rows | {DIRECT: row}, p.source)


def flip(dataset: str, side: str, *, sigma: float, p: Parameters, seed: int,
         direct: Direct | None = None) -> float:  # fmt: skip
    """The share of runs licking against their instruction, at a sigma set for the session."""
    spec = TrialSpec(dataset, side, direct=direct, noise=float(sigma))
    return run_trial(spec, RUNS, seed=seed, params=p).flip_share


def row2_session(job: tuple[str, float, float, list[float]]) -> dict[str, Any]:
    sid, sigma, p_right, gs = job
    factor = float(Parameters.load().get("noise.factor"))
    seed = reading.seed_of("d256", sid, "engine") % 2**31

    def both(p: Parameters, direct: Direct | None) -> float:
        right = flip("inagaki2019", "right", sigma=sigma * factor, p=p, seed=seed, direct=direct)
        left = flip("inagaki2019", "left", sigma=sigma * factor, p=p, seed=seed, direct=direct)
        return p_right * right + (1 - p_right) * left

    off = both(Parameters.load(), None)
    on = [both(with_g(g), Direct("both", 0.3)) for g in gs]
    return {"session": sid, "off": off, "on": on}


def row4_session(job: tuple[str, float, int, int]) -> float:
    sid, sigma, n, n_right = job
    p = Parameters.load()
    sig = sigma * float(p.get("noise.factor"))
    seed = reading.seed_of("d256", sid, "engine") % 2**31
    right = flip("chen2021", "right", sigma=sig, p=p, seed=seed)
    left = flip("chen2021", "left", sigma=sig, p=p, seed=seed)
    return (n_right * right + (n - n_right) * left) / n


def row5_session(job: tuple[str, float]) -> float:
    sid, sigma = job
    p = Parameters.load()
    seed = reading.seed_of("d256", sid, "engine") % 2**31
    return flip(
        "finkelstein2021", "left", sigma=sigma * float(p.get("noise.factor")), p=p, seed=seed
    )


def _iv(x: Any) -> list[float]:
    return [float(v) for v in np.percentile(x, [2.5, 97.5])]


def row2_part(pool: ProcessPoolExecutor) -> dict[str, Any]:
    """Row 2 under both lights, the resampled g under stable point starts, as D-253 paired it."""
    paths = [str(p) for p in sorted((PROCESSED_ROOT / cl.DATASET).glob("*.npz"))]
    used = [p for p in pool.map(cl.prepare, paths) if p is not None and not p["failure"]]
    g, engine_g = cl.fit_g(used)
    gs, boot = np.asarray(engine_g["stable points"]), g["stable points"]["boot"]
    chen = [s for s in cl._load(cl.FIT)["sessions"] if not s["failure"]]
    p_right = {r["session"]: r["right"] / r["trials"] for r in cl._load(cl.SIDES)["sessions"]}
    jobs = [(s["session"], float(s["sigma"]), p_right[s["session"]], gs.tolist()) for s in chen]
    rows = list(pool.map(row2_session, jobs))
    picks = np.random.default_rng(SEED).integers(0, len(rows), size=(RESAMPLES, len(rows)))
    off = np.array([r["off"] for r in rows])
    on = np.array([r["on"] for r in rows])
    at = np.array([[np.interp(x, gs, s) for s in on] for x in boot])
    on_b = np.take_along_axis(at, picks[: at.shape[0]], axis=1).mean(axis=1)
    off_b = off[picks].mean(axis=1)
    on_mean = float(np.mean([np.interp(g["stable points"]["g"], gs, s) for s in on]))
    target = d253.row2_targets()
    change = {"mean": on_mean - float(off.mean()), "interval": _iv(on_b - off_b)}
    x = {"off": {"mean": float(off.mean()), "interval": _iv(off_b)},
         "on": {"mean": on_mean, "interval": _iv(on_b)}, "change": change}  # fmt: skip
    read = d253.row2_read({"production": x}, target)["production"]
    return {"after": x, "read": read, "target": target, "g": g["stable points"]["g"]}


def row4_part(pool: ProcessPoolExecutor) -> dict[str, Any]:
    rec4 = _gz(ue.OUT / "runs" / "exploratory_undisturbed_error.json.gz")
    jobs4 = [(s["session"], float(s["sigma"]), int(s["trials"]), int(s["right"]))
             for s in rec4["sessions"]]  # fmt: skip
    pred = np.array(list(pool.map(row4_session, jobs4)))
    draws = np.random.default_rng(SEED).integers(0, pred.size, size=(RESAMPLES, pred.size))
    iv4 = _iv([pred[d].mean() for d in draws])
    observed = rec4["pooled"]["observed"]["mean"]
    read = "hit" if iv4[0] <= observed <= iv4[1] else "miss"
    return {"after": {"predicted": float(pred.mean()), "interval": iv4}, "read": read,
            "observed": observed}  # fmt: skip


def row5_part(pool: ProcessPoolExecutor) -> dict[str, Any]:
    gate = [r for r in _gz(GATE)["per_session"] if not r["failure"] and r["weight"]]
    record = _gz(REPO_ROOT / Parameters.load().get("noise.finkelstein2021")["record"])
    pool_f = {s["session"]: float(s["sigma"]) for s in record["sessions"]
              if not s.get("failure") and s.get("sigma")}  # fmt: skip
    jobs = [(r["session"], pool_f[r["session"]]) for r in gate]
    share = np.array(list(pool.map(row5_session, jobs)))
    w = np.array([float(np.sum(r["weight"])) for r in gate])
    observed = sum(r["right"] for r in gate) / sum(r["total"] for r in gate)
    draws = np.random.default_rng(SEED).integers(0, w.size, size=(RESAMPLES, w.size))
    iv5 = _iv([np.dot(share[d], w[d]) / w[d].sum() for d in draws])
    after = {"predicted": float(np.dot(share, w) / w.sum()), "interval": iv5}
    return {"after": after, "holds": bool(iv5[0] <= observed <= iv5[1]), "observed": observed}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if not all(Parameters.load().has(f"production.{d}")
               for d in ("chen2021", "inagaki2019", "finkelstein2021")):  # fmt: skip
        print("the load list has no production rows")
        return 1
    start = time.time()
    before = _gz(D253)
    out: dict[str, Any] = {"commit": commit}
    with ProcessPoolExecutor(max_workers=3) as pool:
        out["row2"] = row2_part(pool)
        print(f"row 2, {time.time() - start:.0f} s", flush=True)
        out["row4"] = row4_part(pool)
        print(f"row 4, {time.time() - start:.0f} s", flush=True)
        out["row5"] = row5_part(pool)
        print(f"row 5, {time.time() - start:.0f} s", flush=True)
    preset = next(p for p in pr.PRESETS if p.name == "inagaki_0.3")
    out["preset"] = {"after": pr.run_preset(preset, Parameters.load(), seed=0)}
    out["before"] = {"row2": before["row2"]["after"], "row4": before["row4"]["after"],
                     "row5": before["row5"]["after"],
                     "preset": before["presets"]["inagaki_0.3"]["after"]}  # fmt: skip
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


def _pci(x: dict[str, Any], key: str = "mean") -> str:
    return f"{_pc(x[key])} ({_pc(x['interval'][0])} to {_pc(x['interval'][1])})"


def note(r: dict[str, Any]) -> list[str]:
    b, t = r["before"], r["row2"]["target"]
    r2, v = r["row2"]["after"], r["row2"]["read"]
    lines = [
        "# D-256's rows, the starts supplied by the engine's own production",
        "",
        f"Exploratory, built by `scripts/bio/production_rows_d256.py` at {r['commit'][:7]}. The "
        "engine changed in one more measured part, production, beside D-253's behavioural sigma "
        "and measured lapses. Before is D-253's after. Intervals are 95% over 1,000 resamples of "
        "sessions.",
        "",
        "## Row 2, Inagaki at 0.3 mW, both lights",
        "",
        "Not independent of the sigma's calibration nor of Inagaki's production. Targets "
        f"{_pc(t['off'])} with no light, {_pc(t['on'])} at 0.3 mW, a change of {_pc(t['change'])}.",
        "",
        "| starts | light off | light on | change | gate | row | change read |",
        "|---|---|---|---|---|---|---|",
    ]
    for variant in ("posterior", "stable points"):
        x, rd = b["row2"]["pooled"][variant], b["row2"]["read"][variant]
        lines.append(
            f"| before, {variant} | {_pci(x['off'])} | {_pci(x['on'])} | {_pci(x['change'])} | "
            f"{'holds' if rd['gate'] else 'fails'} | {rd['row']} | {rd['change']} |"
        )
    lines.append(
        f"| after, production | {_pci(r2['off'])} | {_pci(r2['on'])} | {_pci(r2['change'])} | "
        f"{'holds' if v['gate'] else 'fails'} | {v['row']} | {v['change']} |"
    )
    b4, a4 = b["row4"], r["row4"]["after"]
    b5, a5 = b["row5"], r["row5"]["after"]
    lines += [
        "",
        "## Row 4, Chen's undisturbed error rate",
        "",
        f"Observed {_pc(r['row4']['observed'])}. Before {_pci(b4, 'predicted')}, {b4['read']}. "
        f"After {_pci(a4, 'predicted')}, {r['row4']['read']}.",
        "",
        "## Row 5's gate, Finkelstein's plain lick-left trials",
        "",
        f"Observed {_pc(r['row5']['observed'])}. Before, {_pc(b5['early']['predicted'])} at the "
        f"early onset and {_pc(b5['late']['predicted'])} at the late, the gate "
        f"{'holding' if b5['holds'] else 'failing'}. After, one gate, {_pci(a5, 'predicted')}, "
        f"the gate {'holding' if r['row5']['holds'] else 'failing'}. The score half stays unread.",
        "",
        "## The inagaki_0.3 preset",
        "",
        f"Before, {_brief(b['preset'])}. After, {_brief(r['preset']['after'])}.",
        "",
    ]
    if r["row5"]["holds"]:
        lines += ["The gate holds, so the predictions that follow it are the engine's first with "
                  "every part supplied by data rather than by a start rule.", ""]  # fmt: skip
    return lines


def _brief(x: dict[str, Any]) -> str:
    e = x.get("engine", {})
    if not e:
        return "refused"
    return ", ".join(f"{k} {_pc(v['value'])} ({_pc(v['interval'][0])} to {_pc(v['interval'][1])})"
                     for k, v in e.items())  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
