"""The simulation layer's twins (docs/bio/2027-01-01_simulation_layer_spec.md section 7): each
reading's power on one trained network, from its fitting set's measured noise and its sets' counts,
reported before the reading runs.

    uv run python scripts/bio/sim_twins.py power TASK SEED [without-b]

Only the fitting sets are read, as section 5 allows for every setting, and each read set's counts
come from its design without running the network. A reading below 40% power is description
(section 7). Choices the spec leaves open, fixed here before any twin runs:

1. The line. Twins of the scoring set's last positions, each side's mean and spread copied from
   the fitting set's last positions. The power is the share of 1,000 twins whose share told right
   less one half has its lower end at the floor of 0.10 or above, and the false pass is the same
   share with the sides dealt at random.
2. (b). The noise the twins copy comes from the fitting set's positions over the span that every
   fitting trial's wait covers: each block's reading noise r^2, V0 and the flat s, the s that a fit
   with k held at zero gives. The flat line is the reading's, five levels of 1,000 twins each, with
   the (b) set's counts. 100 twins are planted at each of Chen 2021's 1.47, 3.38 and 6.10 per
   second at the flat s. The power is the share whose k clears the flat line, and the recovery the
   share whose k and s both come back within a factor of 1.5. A k is readable only where the
   recovery is 0.8 or more.
3. The push. Each trial's early shift is the condition's planted size, 1, 2 or 3 noise units, plus
   noise of one noise unit, and its late shift is the size times the share left plus noise of one
   noise unit correlated with the early noise by that share. The share left is exp(-k t) for a
   return at each of Chen's three rates, t being the time from the middle of (c)'s window to the
   middle of the last 100 ms, and 1 for a stay. 1,000 twins each, with (d)'s calls counted. The
   network's paired runs share their noise, so their shifts are less noisy than one noise unit and
   this power is a lower bound.
4. Position against choice. Mouse network: at the strengths chosen on the fitting sets as the
   reading chooses them, each cell's share of last positions on the plus side and of choices of
   the plus side are copied, and the choice leans on the position's side by 0, 0.1 and 0.3 of its
   largest size, a slope of 0.5. Monkey network: each target's spread of the last position and of
   the landing are copied from the fitting set, and the landing leans on the position by 0, 0.1
   and 0.3 of its largest size, the ratio of the two spreads. 200 twins each with 400 deals.
5. Removal. Mouse network: choices correct at the fitting set's share correct, less 0 and 5 points
   when removed. Monkey network: angle errors drawn from the fitting set's, plus 0 and 5 degrees
   when removed. 1,000 twins each. The twins draw the intact and removed trials apart, where the
   network's are paired and share their noise, so this power is a lower bound too.

The record is `reports/bio/sim/twins_TASK_seedSEED.json`.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_networks as sn
import sim_readings as sr

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.floating[Any]]
CHEN_K = (1.47, 3.38, 6.10)
LEANS = (0.0, 0.1, 0.3)
COSTS = {"mouse": (0.0, 0.05), "monkey": (0.0, 5.0)}
POWER_FLOOR = 0.40
TWINS = 1000
LEAN_TWINS = 200
B_PLANTED = 100
SEED = 7
HELD_B = sr.HELD_B


def design(task: str, seed: int, key: int, n: int, **kw: Any) -> Array:
    """A set's angles as its chunks draw them, without running the network."""
    angles = []
    for c in range(math.ceil(n / sn.CHUNK)):
        m = min(sn.CHUNK, n - c * sn.CHUNK)
        rng = np.random.default_rng([sn.TRIAL_SEEDS[task] + seed, key, c])
        waits = None if kw.get("wait") is None else np.full(m, int(kw["wait"]))
        st = None if kw.get("strength") is None else np.full(m, float(kw["strength"]))
        angles.append(sn.make_batch(task, rng, m, waits=waits, strength=st).angle)
    return np.concatenate(angles)


def told_floor(pos: Array, side: Array, blocks: npt.NDArray[np.int64]) -> bool:
    _, lo, _ = sr.t_interval(sr.told_share(pos, side, blocks))
    return bool(lo >= sr.FLOOR)


def line_twins(fitted: sr.Fitted, seed: int, n: int, rng: np.random.Generator,
               twins: int) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    angle = design(task, seed, sr.KEYS["score"], n)
    blocks = sr.block_of(n)
    out = []
    for p, side_all in enumerate(sr.sides(task, angle)):
        idx = np.flatnonzero(side_all != 0)
        side, bl = side_all[idx], blocks[idx]
        fit_pos, fs = fitted.lines[p].pos(fitted.last[p]), fitted.side[p]
        hi, lo = float(fit_pos[fs > 0].mean()), float(fit_pos[fs < 0].mean())
        spread = float(np.sqrt(np.mean([fit_pos[fs == s].var(ddof=1) for s in (1.0, -1.0)])))
        share = {}
        for name, dealt in (("power", False), ("false_pass", True)):
            got = []
            for _ in range(twins):
                s = rng.permutation(side) if dealt else side
                pos = np.where(s > 0, hi, lo) + spread * rng.standard_normal(idx.size)
                got.append(told_floor(pos, side, bl))
            share[name] = float(np.mean(got))
        out.append({"pair": list(sr.PAIRS[task][p]), "mean_plus": hi, "mean_minus": lo,
                    "spread_within_side": spread} | share)  # fmt: skip
    return {"lines": out}


def b_twins(net: sn.LeakyRNN, fitted: sr.Fitted, seed: int, n: int, rng: np.random.Generator, *,
            flat: int, planted: int, coarse: bool = False) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    pos, sd, correct, blocks = sr.wait_positions(net, task, seed, sr.KEYS["fit"], n,
                                                 lines=fitted.lines)  # fmt: skip
    span = (sn.MOUSE_L // 2 if task == "mouse" else min(sn.MONKEY_WAITS)) // sr.BIN
    pos = [p[s != 0][:, :span] for p, s in zip(pos, sd, strict=True)]
    corr = [correct[s != 0] for s in sd]
    bls = [blocks[s != 0] for s in sd]
    sd = [s[s != 0] for s in sd]
    t_span = sr.table_for(span, coarse=coarse)
    bins = sr.L[task] // sr.BIN
    table = sr.table_for(bins, coarse=coarse)
    b_sides = sr.sides(task, design(task, seed, sr.KEYS["b"], n, wait=sr.L[task]))
    b_blocks = sr.block_of(n)
    fits = {"together": tuple(range(len(fitted.lines)))}
    if len(fitted.lines) > 1:
        fits |= {f"{int(a)}/{int(b)}": (p,) for p, (a, b) in enumerate(sr.PAIRS[task])}
    out: dict[str, Any] = {"span_bins": span, "bins": bins}
    for name, which in fits.items():
        parts, _ = sr.b_parts(pos, sd, corr, bls, lines=fitted.lines, which=which)
        if len(parts) < 2:
            out[name] = {"reading": "unreadable, under 2 fitting blocks with both sides correct"}
            continue
        s_flat = sr.flat_s(t_span, parts)
        curve, _, _ = ff.pool(parts)
        v0 = float(curve[0])
        r2 = float(np.mean([p.r2 for p in parts]))
        lay = [ff.Layout(f"block{k}", 2 * int(((b_sides[p] > 0) & (b_blocks == k)).sum()),
                         2 * int(((b_sides[p] < 0) & (b_blocks == k)).sum()), r2)
               for p in which for k in range(sr.BLOCKS)]  # fmt: skip
        lines_k = []
        for level in sr.FLAT_LEVELS:
            plant = ff.Plant(0.0, level * s_flat, v0)
            ks = [sr.quick_fit(table, ff.twin_sessions(lay, plant, bins, sr.BIN_S, rng))[0]
                  for _ in range(flat)]  # fmt: skip
            lines_k.append(float(np.percentile(ks, sr.LEVEL)))
        line = max(lines_k)
        at_k = {}
        for k in CHEN_K:
            clears, back = [], []
            for _ in range(planted):
                k2, s2 = sr.quick_fit(table, ff.twin_sessions(lay, ff.Plant(k, s_flat, v0), bins,
                                                              sr.BIN_S, rng))  # fmt: skip
                clears.append(k2 > line)
                back.append(1 / 1.5 <= k2 / k <= 1.5 and 1 / 1.5 <= s2 / s_flat <= 1.5)
            at_k[str(k)] = {"power": float(np.mean(clears)), "recovered": float(np.mean(back))}
        out[name] = {"flat_s": s_flat, "v0": v0, "r2": r2, "flat_line": line, "planted": at_k}
    return out


def push_twins(fitted: sr.Fitted, seed: int, n: int, rng: np.random.Generator,
               twins: int) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    ss = sr.sides(task, design(task, seed, sr.KEYS["push"], n, wait=sr.L[task]))
    line_of = np.argmax(np.abs(np.vstack(ss)), axis=0)
    side = np.vstack(ss)[line_of, np.arange(n)]
    cells = (line_of * 2 + (side > 0)).astype(np.int64)
    s0 = sr.pulse_start(task) - sr.wait_start(task)
    t_gap = (sr.L[task] - sr.WIN / 2 - (s0 + sum(sr.EARLY) / 2)) * sn.STEP_S
    plants = {f"return at {k}": math.exp(-k * t_gap) for k in CHEN_K} | {"stay": 1.0}
    out: dict[str, Any] = {"seconds_between_windows": t_gap}
    for name, q in plants.items():
        calls = []
        for _ in range(twins):
            early_all: list[Array] = []
            late_all: list[Array] = []
            for size in sr.PUSH_SIZES:
                e_noise = rng.standard_normal(n)
                fresh = math.sqrt(1 - q**2) * rng.standard_normal(n)
                early_all.append(size + e_noise)
                late_all.append(q * (size + e_noise) + fresh)
            calls.append(sr.d_call(early_all, late_all, cells=cells, blocks=sr.block_of(n),
                                   rng=rng)["call"])  # fmt: skip
        right = "carried" if name == "stay" else "returned"
        wrong = "returned" if name == "stay" else "carried"
        out[name] = {"share_left": q, "called_right": float(np.mean([c == right for c in calls])),
                     "called_wrong": float(np.mean([c == wrong for c in calls]))}  # fmt: skip
    return out


def choice_twins(net: sn.LeakyRNN, fitted: sr.Fitted, seed: int, n: int, rng: np.random.Generator,
                 *, n_fit: int, twins: int, deals: int) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    if task == "mouse":
        line = fitted.lines[0]
        cells_p: dict[tuple[int, bool], tuple[float, float]] = {}
        chosen = []
        for si, st in enumerate(sr.WEAK):
            feats, ss, resp = sr.collect(task, sr.runs(net, task, seed, sr.KEYS["weak_fit"] + si,
                                                       n_fit, strength=st))  # fmt: skip
            if not sr.WEAK_RANGE[0] <= resp["correct"].mean() <= sr.WEAK_RANGE[1]:
                continue
            chosen.append(si)
            on_plus = line.pos(feats["last"]) > 0
            chose_plus = np.cos(resp["angle"]) > 0
            for plus in (True, False):
                mine = (ss[0] > 0) == plus
                cells_p[(si, plus)] = (float(on_plus[mine].mean()), float(chose_plus[mine].mean()))
        if not chosen:
            return {"reading": "unreadable, no strength where choices vary"}
        sides_all, cells_all = [], []
        for si in chosen:
            s = sr.sides(task, design(task, seed, sr.KEYS["weak"] + si, n,
                                      strength=sr.WEAK[si]))[0]  # fmt: skip
            sides_all.append(s)
            cells_all.append(si * 2 + (s > 0))
        cells = np.concatenate(cells_all).astype(np.int64)
        blocks = np.concatenate([sr.block_of(n) for _ in chosen])
        px = np.array([cells_p[(int(c) // 2, bool(c % 2))][0] for c in cells])
        py = np.array([cells_p[(int(c) // 2, bool(c % 2))][1] for c in cells])
        out: dict[str, Any] = {"strengths": [sr.WEAK[i] for i in chosen]}
        for lam in LEANS:
            passes = []
            for _ in range(twins):
                x = np.where(rng.random(cells.size) < px, 1.0, -1.0)
                p = np.clip(py + lam * 0.5 * (x - (2 * px - 1)), 0.0, 1.0)
                y = (rng.random(cells.size) < p).astype(float)
                passes.append(sr.lean(x, y, cells, blocks, rng=rng, deals=deals)["passes"])
            out[str(lam)] = float(np.mean(passes))
        return out
    feats, ss, resp = sr.collect(task, sr.runs(net, task, seed, sr.KEYS["fit"], n_fit))
    sx, sy = {}, {}
    for p, line in enumerate(fitted.lines):
        first = np.deg2rad(sr.PAIRS[task][p][0])
        toward = np.array([np.sin(first), np.cos(first)])
        for sign, deg in zip((1.0, -1.0), sr.PAIRS[task][p], strict=True):
            mine = ss[p] == sign
            sx[int(deg)] = float(line.pos(feats["last"][mine]).std(ddof=1))
            sy[int(deg)] = float((resp["v"][mine] @ toward).std(ddof=1))
    tgt = np.round(np.rad2deg(design(task, seed, sr.KEYS["score"], n))).astype(np.int64) % 360
    blocks = sr.block_of(n)
    ax, ay = np.array([sx[t] for t in tgt]), np.array([sy[t] for t in tgt])
    out = {}
    for lam in LEANS:
        passes = []
        for _ in range(twins):
            x = ax * rng.standard_normal(tgt.size)
            y = lam * (ay / ax) * x + math.sqrt(1 - lam**2) * ay * rng.standard_normal(tgt.size)
            passes.append(sr.lean(x, y, tgt, blocks, rng=rng, deals=deals)["passes"])
        out[str(lam)] = float(np.mean(passes))
    return out


def removal_twins(net: sn.LeakyRNN, fitted: sr.Fitted, seed: int, n: int, *,
                  rng: np.random.Generator, twins: int) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    _, _, resp = sr.collect(task, sr.runs(net, task, seed, sr.KEYS["fit"], n))
    blocks = sr.block_of(n)
    out: dict[str, Any] = {}
    for c in COSTS[task]:
        passes = []
        for _ in range(twins):
            if task == "mouse":
                p = float(resp["correct"].mean())
                intact = (rng.random(n) < p).astype(float)
                removed = (rng.random(n) < p - c).astype(float)
                per = intact - removed
            else:
                err = np.rad2deg(np.abs(resp["err"]))
                per = rng.choice(err, n) + c - rng.choice(err, n)
            _, lo, _ = sr.t_interval(sr.by_block(per, blocks))
            passes.append(bool(lo > 0))
        out[str(c)] = float(np.mean(passes))
    return out


def power_all(net: sn.LeakyRNN, task: str, seed: int, **kw: Any) -> dict[str, Any]:
    """Every reading's twins on one network. ``kw`` sets smaller sizes for the tests."""
    n = kw.get("n", sr.N_SET)
    twins = kw.get("twins", TWINS)
    rng = np.random.default_rng([sn.TRIAL_SEEDS[task] + seed, SEED])
    fitted = sr.fit_lines(net, task, seed, n)
    rec: dict[str, Any] = {"task": task, "seed": seed, "power_floor": POWER_FLOOR}
    rec["line"] = line_twins(fitted, seed, n, rng, twins)
    if kw.get("hold_b", False):
        rec["b"] = {"held": HELD_B}
    else:
        rec["b"] = b_twins(net, fitted, seed, n, rng, flat=kw.get("flat", TWINS),
                           planted=kw.get("planted", B_PLANTED),
                           coarse=kw.get("coarse", False))  # fmt: skip
    rec["push"] = push_twins(fitted, seed, n, rng, twins)
    rec["choice"] = choice_twins(net, fitted, seed, n, rng, n_fit=kw.get("n_fit", sr.FIT_PUSH_N),
                                 twins=kw.get("lean_twins", LEAN_TWINS),
                                 deals=kw.get("deals", sr.DEALS))  # fmt: skip
    rec["removal"] = removal_twins(net, fitted, seed, n, rng=rng, twins=twins)
    return rec


def run_power(task: str, seed: str, *, hold_b: bool = False) -> int:
    rec = power_all(sr.load_net(task, int(seed)), task, int(seed), hold_b=hold_b)
    sn.RECORDS.mkdir(parents=True, exist_ok=True)
    (sn.RECORDS / f"twins_{task}_seed{seed}.json").write_text(json.dumps(rec, indent=1) + "\n",
                                                             encoding="utf-8")  # fmt: skip
    return 0


if __name__ == "__main__":
    held = sys.argv[4:] == ["without-b"]
    ok = len(sys.argv) == 4 or (len(sys.argv) == 5 and held)
    if ok and sys.argv[1] == "power" and sys.argv[2] in sn.TRIAL_SEEDS:
        raise SystemExit(run_power(sys.argv[2], sys.argv[3], hold_b=held))
    raise SystemExit(str(__doc__))
