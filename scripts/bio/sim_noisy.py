"""The noisy networks (docs/bio/2027-01-01_simulation_layer_spec.md sections 19 and 20, D-523
item 1, D-524 item 1). Run with SIM_VARIANT=noisy in the environment, so that weights and records
go under data/sim/noisy/ and reports/bio/sim/noisy/.

    SIM_VARIANT=noisy uv run python scripts/bio/sim_noisy.py calibrate TASK BUDGET_S [battery]
    SIM_VARIANT=noisy uv run python scripts/bio/sim_noisy.py compare TASK
    SIM_VARIANT=noisy uv run python scripts/bio/sim_noisy.py chain BUDGET_S [battery]

calibrate trains seed 1 at the private unit noise 0.158 times 2 to the power j over 2, j from 1 to
8, climbing from the lowest, each level stopping at D-517's bar or at 20,000 steps, a level not at
the bar by then being recorded as "not trainable at that noise" and the climb stopping there. After
each trained level it reads (b)'s free fit s on seed 1's fitting set at that noise, over the span
every fitting trial's wait covers, both lines together, on the animals' table with 1,000 resamples
on seed 6, and its share of the gap, s over 2 times the root of the wait at L. The climb stops at
the first level whose share reaches the target, 0.73 for the mouse and 0.43 for the monkey. Where
two trained levels bracket the target, one more level is trained between them by straight-line
interpolation of log share on log noise. The chosen level is the trained level whose share is
nearest the target in log, and seed 1's weights and record at that level become seed 1's. A
level whose s sits at the table's edge counts in the climb but neither anchors the bracket nor is
chosen (section 21). The record, `calibration_TASK.json`, is written after every level, so a
stopped calibration resumes.

compare reads (b) at L and the contraction rate on each network and calls the two rates agreeing
where each lies within the other's 95% interval, per network, and over five where each mean lies
within the other's 95% t interval over networks, with 3 readable networks or more for each.

chain runs everything in order, the two tasks side by side: calibration, the other four seeds under
D-517's rule, then each network's twins and readings, the contraction twins and reading, the
summary and the comparison. It starts no step off mains, and it starts no step that its longest
expected time would carry past BUDGET_S seconds from the chain's start, so it stops at a step's end
and reports where each task stopped. Training steps get the time left as their block.

With `battery`, on Aarushi's word of 1 January (spec section 22), the chain may run off mains and
past 4 hours: BUDGET_S may be inf, training runs in sim_networks' battery mode, blocks of at most
30 minutes that pause when the charge falls below 20%, and the chain waits, starting no step, while
the Mac is off mains with a charge below 20%.
"""

from __future__ import annotations

import itertools
import json
import math
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff

LEVELS = [sn.SIGMA_REC * 2 ** (j / 2) for j in range(1, 9)]
CAL_STEPS = 20_000
TARGET = {"mouse": 0.73, "monkey": 0.43}
TARGET_FROM = {
    "mouse": "D-443's s of 1.1155 per root second over Chen 2021's 1.7 s delay, 0.727",
    "monkey": "monkey W's s of 0.685 (0.08 to 0.97) per root second over the 1.55 s wait, 0.43 "
    "(0.05 to 0.60), reports/bio/monkey_soldado/tier2.json",
}
NOT_TRAINABLE = "not trainable at that noise"
RESAMPLES = 1000
#: Time kept in hand at the end of a calibration level, for its reading.
READ_MARGIN_S = 600.0
#: Each step's longest expected time in seconds, so the chain does not start a step it cannot end
#: inside the budget. Training steps take the time left as their block and stop themselves.
NEED = {"train": 900.0, "twins": 1200.0, "read": 1200.0, "small": 600.0}
POLL_S = 60.0
SCRIPTS = Path(__file__).resolve().parent


def span_bins(task: str) -> int:
    """The span every fitting trial's wait covers, in 50 ms bins, as sim_b_bar_twins has it."""
    return (sn.MOUSE_L // 2 if task == "mouse" else min(sn.MONKEY_WAITS)) // sr.BIN


def share_of_gap(task: str, s: float) -> float:
    """s per root second as a share of the gap between the options, which sit at plus and minus 1,
    over the wait at L."""
    return s * math.sqrt(sr.L[task] * sn.STEP_S) / 2.0


def wandering(net: sn.LeakyRNN, task: str, table: ff.Table, *, n: int = sr.N_SET,
              resamples: int = RESAMPLES) -> dict[str, Any]:  # fmt: skip
    """(b)'s free fit on seed 1's fitting set at the network's noise, both lines together."""
    span = table.bins
    fitted = sr.fit_lines(net, task, 1, n)
    pos, sd, correct, blocks = sr.wait_positions(net, task, 1, sr.KEYS["fit"], n,
                                                 lines=fitted.lines)  # fmt: skip
    keep = [s != 0 for s in sd]
    parts, _ = sr.b_parts([p[k][:, :span] for p, k in zip(pos, keep, strict=True)],
                          [s[k] for s, k in zip(sd, keep, strict=True)],
                          [correct[k] for k in keep], [blocks[k] for k in keep],
                          lines=fitted.lines, which=tuple(range(len(fitted.lines))))  # fmt: skip
    if len(parts) < 2:
        return {"reading": "under 2 blocks"}
    f = ff.fit(table, parts, sr.BIN_S, resamples, sr.B_SEED)
    wait = span * sr.BIN_S
    s_wait = f.s * math.sqrt(wait)
    lo, hi = float(np.exp(table.log_s[0])), float(np.exp(table.log_s[-1]))
    return {"s": f.s, "s_ci": list(f.s_ci), "k": f.k, "k_ci": list(f.k_ci), "v0": f.v0,
            "misfit": f.misfit, "share_of_gap": share_of_gap(task, f.s),
            "share_of_gap_ci": [share_of_gap(task, x) for x in f.s_ci],
            "s_at_table_edge": bool(s_wait <= lo * 1.001 or s_wait >= hi * 0.999),
            "v0_at_table_edge": bool(f.v0 >= float(table.v[-1]) * 0.999),
            "fit_share_correct": fitted.extra["fit_share_correct"]}  # fmt: skip


def level_run(task: str, sigma: float, tag: str, *, table: ff.Table, block_s: float,
              n: int = sr.N_SET, resamples: int = RESAMPLES,
              **train_kw: Any) -> dict[str, Any]:  # fmt: skip
    """Seed 1 at one noise level, to D-517's bar or CAL_STEPS, then its wandering if trained. A
    level trained before its reading ended is read from its saved weights, not trained on."""
    cal = sn.WEIGHTS / "calibration"
    weights, record = cal / f"{task}_{tag}.pt", cal / f"train_{task}_{tag}.json"
    out: dict[str, Any] = {"tag": tag, "sigma": sigma}
    if weights.exists() and record.exists():
        got = json.loads(record.read_text(encoding="utf-8"))
        net = sn.LeakyRNN(1, train_kw.get("units", sn.N_UNITS))
        net.load_state_dict(torch.load(weights, weights_only=True))
    else:
        got = sn.train(task, 1, ckpt=cal / f"checkpoint_{task}_{tag}.pt",
                       max_steps=train_kw.pop("max_steps", CAL_STEPS), block_s=block_s,
                       sigma_rec=sigma, **train_kw)  # fmt: skip
        net = got.pop("net")
        if got["status"] in ("block", "battery"):
            return out | {"status": got["status"]}
        cal.mkdir(parents=True, exist_ok=True)
        if got["status"] == "trained":
            torch.save(net.state_dict(), weights)
        record.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8")
    out |= {"status": got["status"], "train": got}
    if got["status"] == "cap":
        out["reading"] = NOT_TRAINABLE
        return out
    net.sigma_rec = sigma
    out |= wandering(net, task, table, n=n, resamples=resamples)
    return out


def read_levels(levels: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The levels read inside the table. A level whose s sits at the table's edge has a share that
    is only a bound, so it counts in the climb but neither anchors the bracket nor is chosen."""
    ok = (x for x in levels if x.get("share_of_gap", 0) > 0 and not x.get("s_at_table_edge"))
    return sorted(ok, key=lambda x: x["sigma"])


def choose(task: str, levels: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The trained and read level whose share of the gap is nearest the target in log."""
    ok = read_levels(levels)
    if not ok:
        return None
    return min(ok, key=lambda x: abs(math.log(x["share_of_gap"] / TARGET[task])))


def bracket(task: str, levels: list[dict[str, Any]]) -> float | None:
    """The noise between the two neighbouring read levels that bracket the target, by straight-line
    interpolation of log share on log noise."""
    ok = read_levels(levels)
    for a, b in itertools.pairwise(ok):
        lo, hi = sorted((a["share_of_gap"], b["share_of_gap"]))
        if lo < TARGET[task] <= hi:
            la, lb = math.log(a["share_of_gap"]), math.log(b["share_of_gap"])
            frac = (math.log(TARGET[task]) - la) / (lb - la)
            ls = math.log(a["sigma"]) + frac * (math.log(b["sigma"]) - math.log(a["sigma"]))
            return float(math.exp(ls))
    return None


def fresh(task: str) -> dict[str, Any]:
    return {"task": task, "target_share_of_gap": TARGET[task], "target_from": TARGET_FROM[task],
            "levels_declared": LEVELS, "cal_steps": CAL_STEPS, "span_bins": span_bins(task),
            "resamples": RESAMPLES, "levels": []}  # fmt: skip


def calibrate(task: str, budget_s: float, *, table: ff.Table | None = None, battery: bool = False,
              **kw: Any) -> dict[str, Any]:  # fmt: skip
    """Climb the levels on seed 1 within budget_s seconds, writing the record after each. With
    battery, each call trains for one block of at most 30 minutes under the 20% charge floor."""
    if battery:
        kw.setdefault("power", sn.charge_ok)
    path = sn.RECORDS / f"calibration_{task}.json"
    rec = json.loads(path.read_text(encoding="utf-8")) if path.exists() else fresh(task)
    if "chosen_sigma" in rec or "chosen" in rec:
        return rec
    table = ff.Table.build(span_bins(task)) if table is None else table
    t0 = time.time()

    def save() -> None:
        sn.RECORDS.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")

    def run_level(sigma: float, tag: str) -> bool:
        """True when the level ended, trained or at the cap, False when time or mains ran out."""
        left = budget_s - (time.time() - t0) - READ_MARGIN_S
        if left <= 0:
            rec["stopped"] = "budget"
            save()
            return False
        block = min(left, sn.BATTERY_BLOCK_S) if battery else left
        got = level_run(task, sigma, tag, table=table, block_s=block, **kw)
        if got["status"] in ("block", "battery"):
            ends = {"block": "block" if battery else "budget",
                    "battery": "low charge" if battery else "off mains"}  # fmt: skip
            rec["stopped"] = ends[got["status"]]
            save()
            return False
        rec["levels"].append(got)
        rec.pop("stopped", None)
        save()
        return True

    for j, sigma in enumerate(LEVELS, start=1):
        levels = rec["levels"]
        if any(x.get("reading") == NOT_TRAINABLE for x in levels) or any(
            x.get("share_of_gap", 0) >= TARGET[task] for x in levels
        ):
            break
        if any(x["tag"] == f"j{j}" for x in levels):
            continue
        if not run_level(sigma, f"j{j}"):
            return rec
    mid = bracket(task, rec["levels"])
    tried = any(x["tag"] == "mid" for x in rec["levels"])
    if mid is not None and not tried and not run_level(mid, "mid"):
        return rec
    best = choose(task, rec["levels"])
    if best is None:
        rec["chosen"] = "no level trained and read inside the table"
        save()
        return rec
    rec |= {"chosen_sigma": best["sigma"], "chosen_tag": best["tag"],
            "chosen_share_of_gap": best["share_of_gap"],
            "chosen_ratio_to_target": best["share_of_gap"] / TARGET[task]}  # fmt: skip
    sn.WEIGHTS.mkdir(parents=True, exist_ok=True)
    shutil.copy(sn.WEIGHTS / "calibration" / f"{task}_{best['tag']}.pt",
                sn.WEIGHTS / f"{task}_seed1.pt")  # fmt: skip
    (sn.RECORDS / f"train_{task}_seed1.json").write_text(
        json.dumps({**best["train"], "calibration_level": best["tag"]}, indent=1) + "\n",
        encoding="utf-8",
    )
    save()
    return rec


def compare(task: str) -> dict[str, Any]:
    """Section 19 item 7: (b)'s k at L against the contraction rate, per network and over five."""
    con = json.loads((sn.RECORDS / f"contraction_{task}.json").read_text(encoding="utf-8"))
    by_seed = {x["seed"]: x for x in con["networks"]}
    nets, ks, cs = [], [], []
    for seed in range(1, 6):
        b = json.loads((sn.RECORDS / f"read_{task}_seed{seed}.json").read_text(encoding="utf-8"))
        bk = b["b"].get("together", {})
        ct = by_seed.get(seed, {}).get("together", {})
        row: dict[str, Any] = {"seed": seed, "b_readable": bool(bk.get("readable")),
                               "c_readable": bool(ct.get("readable"))}  # fmt: skip
        if row["b_readable"]:
            row |= {"k": bk["k"], "k_ci": bk["k_ci"]}
            ks.append(bk["k"])
        if row["c_readable"]:
            row |= {"c": ct["c_per_s"], "c_ci": ct["c_ci_per_s"]}
            cs.append(ct["c_per_s"])
        if row["b_readable"] and row["c_readable"]:
            row["agree"] = bool(ct["c_ci_per_s"][0] <= bk["k"] <= ct["c_ci_per_s"][1]
                                and bk["k_ci"][0] <= ct["c_per_s"] <= bk["k_ci"][1])  # fmt: skip
        nets.append(row)
    out: dict[str, Any] = {"task": task, "networks": nets}
    if len(ks) >= 3 and len(cs) >= 3:
        mk, mc = sr.t_interval(np.array(ks)), sr.t_interval(np.array(cs))
        agree = bool(mc[1] <= mk[0] <= mc[2] and mk[1] <= mc[0] <= mk[2])
        out["over_five"] = {"k": list(mk), "c": list(mc), "readable": [len(ks), len(cs)],
                            "agree": agree}  # fmt: skip
    else:
        why = "unreadable, a rate with under 3 readable networks"
        out["over_five"] = {"readable": [len(ks), len(cs)], "reading": why}
    (sn.RECORDS / f"compare_{task}.json").write_text(json.dumps(out, indent=1) + "\n",
                                                     encoding="utf-8")  # fmt: skip
    return out


class Chain:
    """The budget in wall clock from the chain's start, shared by the two tasks."""

    def __init__(self, budget_s: float, *, power: Any = sn.on_mains, wait: bool = False) -> None:
        self.budget_s, self.t0, self.power, self.wait = budget_s, time.time(), power, wait
        self.lock = threading.Lock()

    def left(self) -> float:
        return self.budget_s - (time.time() - self.t0)

    def step(self, kind: str, args: list[str], log: Path) -> str:
        """Run one script as a child process: ok, failed, budget or off mains. With wait, it waits
        for the power to allow a step instead of stopping."""
        while self.wait and not self.power():
            time.sleep(POLL_S)
        with self.lock:
            if self.left() < NEED[kind]:
                return "budget"
            if not self.power():
                return "off mains"
        env = {**os.environ, "SIM_VARIANT": "noisy"}
        with log.open("a", encoding="utf-8") as fh:
            fh.write(f"== {time.strftime('%H:%M:%S')} {' '.join(args)}\n")
            fh.flush()
            got = subprocess.run([sys.executable, *args], env=env, stdout=fh, stderr=fh,
                                 check=False)  # fmt: skip
        return "ok" if got.returncode == 0 else "failed"


def calibration_step(task: str, chain: Chain, log: Path, *, battery: bool) -> str:
    """Calibration through the chain, block after block on battery: chosen, or where it ended."""
    cal = sn.RECORDS / f"calibration_{task}.json"
    mode = ["battery"] if battery else []

    def record() -> dict[str, Any]:
        return json.loads(cal.read_text(encoding="utf-8")) if cal.exists() else {}

    while "chosen_sigma" not in (rec := record()):
        if "chosen" in rec:
            return f"calibration: {rec['chosen']}"
        got = chain.step("train", [str(SCRIPTS / "sim_noisy.py"), "calibrate", task,
                                   str(max(0.0, chain.left() - 60)), *mode], log)  # fmt: skip
        if got != "ok":
            return f"calibration: {got}"
        stopped = record().get("stopped")
        if stopped and (not battery or stopped == "budget"):
            return f"calibration: {stopped}"
    return "chosen"


def pipeline(task: str, chain: Chain, log: Path, *, battery: bool = False) -> str:
    def script(name: str) -> str:
        return str(SCRIPTS / name)

    def done(name: str) -> bool:
        return (sn.RECORDS / f"{name}.json").exists()

    if (cal := calibration_step(task, chain, log, battery=battery)) != "chosen":
        return cal
    for seed in range(2, 6):
        while not (sn.WEIGHTS / f"{task}_seed{seed}.pt").exists():
            block = ["battery"] if battery else ["block", str(max(60.0, chain.left() - 60))]
            got = chain.step("train", [script("sim_networks.py"), "train", task, str(seed),
                                       *block], log)  # fmt: skip
            if got != "ok":
                return f"training seed {seed}: {got}"
            if chain.left() < NEED["train"] and not (sn.WEIGHTS / f"{task}_seed{seed}.pt").exists():
                return f"training seed {seed}: budget"
    steps = []
    for seed in range(1, 6):
        steps += [("twins", ["sim_twins.py", "power", task, str(seed)], f"twins_{task}_seed{seed}"),
                  ("read", ["sim_readings.py", "read", task, str(seed)],
                   f"read_{task}_seed{seed}")]  # fmt: skip
    steps += [("small", ["sim_contraction.py", "twins", task], f"contraction_twins_{task}"),
              ("small", ["sim_contraction.py", "read", task], f"contraction_{task}"),
              ("small", ["sim_summary.py", task], f"summary_{task}"),
              ("small", ["sim_noisy.py", "compare", task], f"compare_{task}")]  # fmt: skip
    for kind, args, out in steps:
        if done(out):
            continue
        got = chain.step(kind, [script(args[0]), *args[1:]], log)
        if got != "ok" or not done(out):
            return f"{out}: {got}"
    return "done"


def run_chain(budget_s: float, *, battery: bool = False) -> int:
    sn.WEIGHTS.mkdir(parents=True, exist_ok=True)
    chain = Chain(budget_s, power=sn.charge_ok if battery else sn.on_mains, wait=battery)
    with ThreadPoolExecutor(2) as pool:
        futs = {t: pool.submit(pipeline, t, chain, sn.WEIGHTS / f"chain_{t}.log", battery=battery)
                for t in ("mouse", "monkey")}  # fmt: skip
        ends = {t: f.result() for t, f in futs.items()}
    print(json.dumps({"ends": ends, "seconds": round(time.time() - chain.t0, 1)}), flush=True)
    return 0


if __name__ == "__main__":
    if sn.VARIANT != "noisy":
        raise SystemExit("run with SIM_VARIANT=noisy")
    a = sys.argv[1:]
    on_battery = a[-1:] == ["battery"]
    if on_battery:
        a = a[:-1]
    if len(a) == 3 and a[0] == "calibrate" and a[1] in sn.TRIAL_SEEDS:
        out = calibrate(a[1], float(a[2]), battery=on_battery)
        print(json.dumps({k: v for k, v in out.items() if k != "levels"}), flush=True)
        raise SystemExit(0)
    if len(a) == 2 and a[0] == "compare" and a[1] in sn.TRIAL_SEEDS:
        compare(a[1])
        raise SystemExit(0)
    if len(a) == 2 and a[0] == "chain":
        raise SystemExit(run_chain(float(a[1]), battery=on_battery))
    raise SystemExit(str(__doc__))
