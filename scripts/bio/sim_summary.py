"""The simulation layer's readings of record (docs/bio/2027-01-01_simulation_layer_spec.md section 4
item 5 and section 14): each reading's mean over a task's five networks with its 95% t interval
over networks, each network's own reading beside it, and whether each is a test or description by
its twins' power.

    uv run python scripts/bio/sim_summary.py TASK

It reads `reports/bio/sim/read_TASK_seedSEED.json` and `twins_TASK_seedSEED.json` for seeds 1 to 5
and writes `reports/bio/sim/summary_TASK.json`. Choices the spec leaves open, fixed here before any
reading runs:

1. Each reading's bar is applied to the interval over the five networks in place of the interval
   over blocks, and a dealt or flat line is the mean of the networks' lines.
2. A network whose reading is unreadable is left out of the mean. The record is unreadable where
   fewer than 3 of the 5 networks are readable.
3. A network's reading is a test where its own twins give 40% power or more, and description below.
   The record is a test where the mean of the five networks' powers is 40% or more. The power is
   taken at these points: the line at its measured separation, (b) at Chen 2021's 3.38 per second
   with 80% of its twins recovered there, the push at a return of 3.38 per second and at a stay,
   the smaller of the two shares called right, position against choice at a lean of 0.1 of its
   largest, and removal at a cost of 5 points. The other planted points are reported beside.
4. The line passes where, for every line, the share told right less one half has its lower end at
   0.10 or above and its mean above the dealt line, and every window from the third on has its mean
   above its dealt line.
5. (b) is readable where the mean k is above the mean flat line and the mean recovery is 0.8 or
   more, at L and at 2 L apart, from the fit of both lines together, with each line's fit beside.
6. The push's call is returned where the share left's upper end is below one half, carried where
   its lower end is above, and cannot tell otherwise, over the networks whose (d) could be judged.
7. Position against choice passes where the slope's lower end is above 0 and its mean above the
   dealt line. Removal passes where the cost at 50% of the units has its lower end above 0.
8. No ceiling passes where the mean margin at 3 L is at or above half the mean margin at L, and the
   ratio of each network's two margins has its lower end at one half or above.

No figure is drawn here.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_networks as sn
import sim_readings as sr

SEEDS = (1, 2, 3, 4, 5)
POWER = 0.40
FEWEST = 3
K_AT = "3.38"
LEAN_AT = "0.1"
COST_AT = {"mouse": "0.05", "monkey": "5.0"}


def interval(v: list[float]) -> dict[str, Any]:
    x = np.array([a for a in v if a is not None and np.isfinite(a)], dtype=float)
    if x.size < FEWEST:
        mean = float(x.mean()) if x.size else None
        return {"mean": mean, "interval": None, "networks": int(x.size)}
    h = float(stats.t.ppf(0.975, x.size - 1) * x.std(ddof=1) / np.sqrt(x.size))
    m = float(x.mean())
    return {"mean": m, "interval": [m - h, m + h], "networks": int(x.size)}


def powers(tw: dict[str, Any]) -> dict[str, float | None]:
    """Each reading's power of record on one network, from its twins."""
    out: dict[str, float | None] = {"line": min(x["power"] for x in tw["line"]["lines"])}
    if "held" in tw["b"]:
        out["b"] = None
    else:
        b = tw["b"]["together"]
        ok = "planted" in b and b["planted"][K_AT]["recovered"] >= 0.8
        out["b"] = b["planted"][K_AT]["power"] if ok else 0.0
    push = tw["push"]
    out["push"] = min(push[f"return at {K_AT}"]["called_right"], push["stay"]["called_right"])
    ch = tw["choice"]
    out["choice"] = float(ch[LEAN_AT]) if LEAN_AT in ch else 0.0
    out["removal"] = float(tw["removal"][COST_AT[tw["task"]]])
    return out


def status(p: list[float | None]) -> str:
    if any(x is None for x in p):
        return "held"
    return "test" if float(np.mean([x for x in p if x is not None])) >= POWER else (
        "description, under 40% power")  # fmt: skip


def line_record(reads: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {"lines": []}
    ok = True
    for p in range(len(reads[0]["a_line"]["lines"])):
        got = [r["a_line"]["lines"][p] for r in reads]
        rec = interval([g["last_share_less_half"] for g in got])
        dealt = float(np.mean([g["last_dealt_line"] for g in got]))
        wins = np.nanmean(np.array([g["windows"] for g in got], dtype=float), axis=0)
        wl = np.nanmean(np.array([g["window_dealt_lines"] for g in got], dtype=float), axis=0)
        late = slice(sr.FROM_WINDOW, None)
        live = np.isfinite(wins[late])
        ci = rec["interval"]
        last_ok = ci is not None and ci[0] >= sr.FLOOR and rec["mean"] > dealt
        win_ok = bool(np.all(wins[late][live] > wl[late][live]))
        ok = ok and last_ok and win_ok
        out["lines"].append({"pair": got[0]["pair"], "last": rec, "dealt_line": dealt,
                             "windows": wins.tolist(), "window_dealt_lines": wl.tolist(),
                             "last_passes": bool(last_ok), "windows_pass": win_ok})  # fmt: skip
    out["passes"] = bool(ok)
    out["by_network"] = [r["a_line"]["passes"] for r in reads]
    return out


def b_record(reads: list[dict[str, Any]], key: str) -> dict[str, Any]:
    if any("held" in r[key] for r in reads):
        return {"held": sr.HELD_B}
    out: dict[str, Any] = {}
    for name in reads[0][key]:
        if name in ("wait_steps", "bins"):
            continue
        got = [r[key][name] for r in reads if "k" in r[key][name]]
        if len(got) < FEWEST:
            out[name] = {"reading": f"unreadable, {len(got)} of 5 networks readable"}
            continue
        k = interval([g["k"] for g in got])
        line = float(np.mean([g["flat_line"] for g in got]))
        back = float(np.mean([g["recovered"] for g in got]))
        out[name] = {"k": k, "s_option_spacings": interval([g["s_option_spacings"] for g in got]),
                     "flat_line": line, "recovered": back,
                     "readable": bool(k["mean"] > line and back >= 0.8),
                     "by_network": [r[key][name].get("k") for r in reads]}  # fmt: skip
    return out


def push_record(reads: list[dict[str, Any]]) -> dict[str, Any]:
    judged = [r["push"]["d"] for r in reads if isinstance(r["push"]["d"], dict)]
    out: dict[str, Any] = {"passing_conditions": [r["push"]["passing"] for r in reads],
                           "calls": [r["push"]["d"]["call"] if isinstance(r["push"]["d"], dict)
                                     else r["push"]["d"] for r in reads]}  # fmt: skip
    if len(judged) < FEWEST:
        out["reading"] = f"unreadable, {len(judged)} of 5 networks judged"
        return out
    share = interval([d["share_left"] for d in judged])
    lo, hi = share["interval"]
    out["share_left"] = share
    out["call"] = "returned" if hi < 0.5 else "carried" if lo > 0.5 else "cannot tell"
    f = [[c["f_size"] for c in r["push"]["conditions"]] for r in reads]
    out["f_size_description"] = [interval([x[i] for x in f]) for i in range(len(sr.PUSH_SIZES))]
    return out


def choice_record(reads: list[dict[str, Any]]) -> dict[str, Any]:
    got = [r["choice"] for r in reads if "slope" in r["choice"]]
    if len(got) < FEWEST:
        return {"reading": f"unreadable, {len(got)} of 5 networks readable"}
    slope = interval([g["slope"] for g in got])
    line = float(np.mean([g["dealt_line"] for g in got]))
    return {"slope": slope, "dealt_line": line,
            "passes": bool(slope["interval"][0] > 0 and slope["mean"] > line),
            "by_network": [r["choice"].get("slope") for r in reads]}  # fmt: skip


def removal_record(reads: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for share in ("0.25", "0.5", "1.0"):
        for kind in ("random", "largest_weights_description"):
            out[f"{share} {kind}"] = interval([r["removal"][share][kind]["cost"] for r in reads])
    main = out["0.5 random"]
    out["passes"] = bool(main["interval"] is not None and main["interval"][0] > 0)
    return out


def ceiling_record(reads: list[dict[str, Any]]) -> dict[str, Any]:
    waits = reads[0]["ceiling"]["waits_steps"]
    base = [r["ceiling"][str(waits[0])]["margin"] for r in reads]
    far = [r["ceiling"][str(waits[3])]["margin"] for r in reads]
    ratio = interval([f / b for f, b in zip(far, base, strict=True)])
    margin = {str(w): interval([r["ceiling"][str(w)]["margin"] for r in reads]) for w in waits}
    out: dict[str, Any] = {"waits_steps": waits, "margin": margin, "ratio_3L": ratio}
    out["passes"] = bool(np.mean(far) >= 0.5 * np.mean(base) and ratio["interval"] is not None
                         and ratio["interval"][0] >= 0.5)  # fmt: skip
    return out


def summary(task: str, reads: list[dict[str, Any]], twins: list[dict[str, Any]]) -> dict[str, Any]:
    pw = [powers(t) for t in twins]
    by = {k: [p[k] for p in pw] for k in pw[0]}
    rec: dict[str, Any] = {"task": task, "seeds": list(SEEDS), "power_of_record": by,
                           "status": {k: status(v) for k, v in by.items()}}  # fmt: skip
    if any("held" in r["b"] for r in reads):
        rec["status"]["b"] = "held"
    rec["line"] = line_record(reads)
    rec["b"] = b_record(reads, "b")
    rec["b_2L"] = b_record(reads, "b_2L")
    rec["push"] = push_record(reads)
    rec["choice"] = choice_record(reads)
    rec["removal"] = removal_record(reads)
    rec["ceiling"] = ceiling_record(reads)
    if task == "mouse":
        rec["flip_description"] = {
            t: interval([r["flip_description"][t]["share_correct"] for r in reads])
            for t in ("start", "middle", "end")
        }
    return rec


def run_summary(task: str) -> int:
    reads = [json.loads((sn.RECORDS / f"read_{task}_seed{s}.json").read_text()) for s in SEEDS]
    twins = [json.loads((sn.RECORDS / f"twins_{task}_seed{s}.json").read_text()) for s in SEEDS]
    (sn.RECORDS / f"summary_{task}.json").write_text(
        json.dumps(summary(task, reads, twins), indent=1) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in sn.TRIAL_SEEDS:
        raise SystemExit(run_summary(sys.argv[1]))
    raise SystemExit(str(__doc__))
