"""The simulation layer's readings on one trained network
(docs/bio/2027-01-01_simulation_layer_spec.md sections 5 and 6, D-516 item b, D-517 item 1).

    uv run python scripts/bio/sim_readings.py read TASK SEED [without-b]

With without-b, (b) at L and at 2 L is held and recorded as held (spec section 15).

No reading uses a trial the network was trained on. Every set is drawn from its own key after
training, and runs that are compared trial by trial, with and without a push or a removal, use the
same trials and the same noise. The fitting set fixes every line and setting, the other sets are
read, and each set is split in order into 10 blocks of 409 or 410 trials, which stand in for
sessions. Under D-517 this code is tested on a network of 8 units before any trained network is
read, and under spec section 7 no reading runs before its twins' power is reported.

Choices the spec leaves open, fixed here before any trained network is read:

1. A network's unit is one of its 256 states. A state's value in a 50 ms bin is its mean over the
   bin's two steps, with no square root, since the states are rates and not counts.
2. (a) The line is fitted on the fitting set's last 300 ms before the go cue, six 50 ms bins a
   trial, by the monkey rules' ridge with its penalty chosen by five inner folds over trials. Its
   400 deals deal the sides among the fitting set's trials, refit the line at the same penalty and
   read the scoring set against its true sides.
3. (b) runs on its own sets at the trained length L, mouse 68 steps and monkey 62, and at 2 L, with
   the forward model of Chen 2021 (D-437, D-442). A block is a session, the two sides of a line are
   the two options, and the unit is the fitting set's correct trials' mean over the last 100 ms.
   The twins' sessions carry twice a block's trials, half of which set the twin's unit, as the
   fitting set does for the network.
4. The push runs on its own sets at L. The pulse starts 3 steps before the middle of the wait, on
   a tenth of the units chosen with seed 3, along the trial's line restricted to those units and
   away from the trial's own side. Its three strengths are set on a fitting push set so that the
   state's mean displacement along the line at the pulse's end is 1, 2 and 3 noise units. A
   condition is a strength, its cells the sides of each line, and its halves are dealt with seed 5.
5. The mouse's position against choice runs at the strengths of 0.025, 0.05, 0.1 and 0.2 where the
   fitting set's share correct lies between 0.55 and 0.95. The last position's side and the choice
   are each taken about their cell's mean, the cell being the strength and the sample's side, and
   the slope of the choice on the side is read.
6. Removal runs on its own set at the training design. The removed units are silenced from the
   end of the stimulus to the go cue.
7. No ceiling runs on one set at each wait, with the go cue at its end.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import torch
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_nudge as nudge
import monkey_tier1 as t1
import sim_networks as sn

from intention.bio import forward_fit as ff

Array = npt.NDArray[np.floating[Any]]
Mask = npt.NDArray[np.bool_]

N_SET = 4096
FIT_PUSH_N = 2048
BLOCKS = 10
DEALS = 400
LEVEL = 95.0
FLOOR = 0.10
BIN = 2  # steps in 50 ms
WIN = 4  # steps in 100 ms
LAST = 12  # steps in 300 ms
BIN_S = BIN * sn.STEP_S
FROM_WINDOW = 3  # windows from 300 ms after the stimulus's end must pass, as for the monkey
PAIRS = {"mouse": ((0.0, 180.0),), "monkey": ((45.0, 225.0), (135.0, 315.0))}
L = {"mouse": sn.MOUSE_L, "monkey": max(sn.MONKEY_WAITS)}
KEYS = {"fit": 10, "score": 11, "b": 12, "b2": 13, "push": 14, "remove": 15, "weak_fit": 170,
        "weak": 180, "push_fit": 19, "flip": 20, "ceiling": 30}  # fmt: skip
PUSH_UNITS_SEED = 3
REMOVE_SEED = 4
HALVES_SEED = 5
B_SEED = 6
PUSH_STEPS = 6
PUSH_SIZES = (1.0, 2.0, 3.0)
EARLY = (8, 12)  # steps from the pulse's start, 0.2 to 0.3 s
GATE = 0.5
REMOVE_SHARES = (0.25, 0.5, 1.0)
CEILING = (1.0, 1.5, 2.0, 3.0)
MOUSE_EXTRA_WAIT = 48  # DANDI 000363's 1.2 s
WEAK = (0.025, 0.05, 0.1, 0.2)
WEAK_RANGE = (0.55, 0.95)
FULL = 1.6
FLAT_LEVELS = (0.5, 0.71, 1.0, 1.41, 2.0)
HELD_B = ("held for a ruling: the forward model's grid does not hold the networks' curves "
          "(spec section 15)")  # fmt: skip


# --- runs ---------------------------------------------------------------------------------------


def stim_len(task: str) -> int:
    return sn.SAMPLE if task == "mouse" else sn.TARGET


def wait_start(task: str) -> int:
    return sn.FIX + stim_len(task)


def block_of(n: int) -> npt.NDArray[np.int64]:
    return (np.arange(n) * BLOCKS) // n


@dataclass
class Run:
    b: sn.Batch
    z: Array  # time x trials x 3
    h: Array  # time x trials x units


Edit = Callable[[sn.Batch], None]
Mod = Callable[[sn.Batch], torch.Tensor]


def run_chunk(
    net: sn.LeakyRNN,
    task: str,
    seed: int,
    key: int,
    *,
    c: int,
    m: int,
    wait: int | None = None,
    strength: float | None = None,
    edit: Edit | None = None,
    silence: Mod | None = None,
    push: Mod | None = None,
) -> Run:
    """One chunk of a set: the same key and chunk give the same trials and the same noise."""
    rng = np.random.default_rng([sn.TRIAL_SEEDS[task] + seed, key, c])
    waits = None if wait is None else np.full(m, int(wait))
    st = None if strength is None else np.full(m, float(strength))
    b = sn.make_batch(task, rng, m, waits=waits, strength=st)
    if edit is not None:
        edit(b)
    noise = sn.noise_for(net, b, rng)
    with torch.no_grad():
        z, h = net(b.u, noise, silence=None if silence is None else silence(b),
                   push=None if push is None else push(b))  # fmt: skip
    return Run(b, z.numpy(), h.numpy())


def runs(net: sn.LeakyRNN, task: str, seed: int, key: int, n: int, **kw: Any) -> Iterator[Run]:
    for c in range(math.ceil(n / sn.CHUNK)):
        yield run_chunk(net, task, seed, key, c=c, m=min(sn.CHUNK, n - c * sn.CHUNK), **kw)


def sides(task: str, angle: Array) -> list[Array]:
    """Each trial's side on each line: 1 for the pair's first target, -1 for its second, else 0."""
    deg = np.rad2deg(angle) % 360.0
    return [np.where(np.isclose(deg, a), 1.0, np.where(np.isclose(deg, b), -1.0, 0.0))
            for a, b in PAIRS[task]]  # fmt: skip


def response(task: str, r: Run) -> dict[str, Array]:
    """Each trial's response vector after the grace, its angle, error, correctness and margin."""
    n = r.z.shape[1]
    v, margin = np.empty((n, 2)), np.empty(n)
    for i, g in enumerate(r.b.go):
        seg = r.z[g + sn.GRACE : g + sn.RESPONSE, i, 1:3]
        v[i] = seg.mean(axis=0)
        margin[i] = float(
            (seg[:, 0] * np.sin(r.b.angle[i]) + seg[:, 1] * np.cos(r.b.angle[i])).mean()
        )
    ang = np.arctan2(v[:, 0], v[:, 1])
    err = np.angle(np.exp(1j * (ang - r.b.angle)))
    tol = math.pi / 2 if task == "mouse" else math.pi / 10
    return {"v": v, "angle": ang, "err": err, "correct": np.abs(err) < tol, "margin": margin}


def features(task: str, r: Run) -> dict[str, Array]:
    """Each trial's states over the last 100 ms, in the six 50 ms bins of the last 300 ms, and in
    each 100 ms window from the stimulus's end while the wait lasts."""
    n, k = r.h.shape[1], r.h.shape[2]
    start, j_all = wait_start(task), L[task] // WIN
    last, rows = np.empty((n, k)), np.empty((n, LAST // BIN, k))
    win = np.full((n, j_all, k), np.nan)
    for i, g in enumerate(r.b.go):
        last[i] = r.h[g - WIN : g, i].mean(axis=0)
        rows[i] = r.h[g - LAST : g, i].reshape(LAST // BIN, BIN, k).mean(axis=1)
        for j in range(j_all):
            a = start + WIN * j
            if a + WIN <= g:
                win[i, j] = r.h[a : a + WIN, i].mean(axis=0)
    return {"last": last, "rows": rows, "win": win}


def t_interval(v: Array) -> tuple[float, float, float]:
    v = v[np.isfinite(v)]
    m = float(v.mean())
    if v.size < 2:
        return m, float("nan"), float("nan")
    h = float(stats.t.ppf(0.975, v.size - 1) * v.std(ddof=1) / np.sqrt(v.size))
    return m, m - h, m + h


def by_block(values: Array, blocks: npt.NDArray[np.int64]) -> Array:
    return np.array([np.nanmean(values[blocks == k]) if (blocks == k).any() else np.nan
                     for k in range(BLOCKS)])  # fmt: skip


# --- the lines ----------------------------------------------------------------------------------


def fit_line(x: Array, y: Array, trial: npt.NDArray[np.int64]) -> tuple[Array, float, float]:
    """The monkey rules' ridge line with its penalty chosen by inner folds over trials, and the
    penalty."""
    ids = np.unique(trial)
    fold = {t: i % t1.INNER for i, t in enumerate(ids)}
    rows_fold = np.array([fold[t] for t in trial])
    err = np.zeros(t1.ALPHAS.size)
    for f in range(t1.INNER):
        test = rows_fold == f
        if not test.any() or test.all():
            continue
        mx, my = x[~test].mean(axis=0), y[~test].mean()
        u, s, vt = np.linalg.svd(x[~test] - mx, full_matrices=False)
        w = vt.T @ ((s / (s**2 + t1.ALPHAS[:, None])) * (u.T @ (y[~test] - my))).T
        err += ((((x[test] - mx) @ w + my) - y[test][:, None]) ** 2).sum(axis=0)
    alpha = float(t1.ALPHAS[err.argmin()])
    w, b = t1.ridge(np.asarray(x, dtype=float), np.asarray(y, dtype=float), alpha)
    return w, b, alpha


@dataclass
class Line:
    w: Array
    b: float
    alpha: float
    mid: float
    spread: float
    hi: float = 0.0
    lo: float = 0.0
    noise: float = 1.0

    def pos(self, feat: Array) -> Array:
        out: Array = (feat @ self.w + self.b - self.mid) / self.spread
        return out

    def scale(self, raw: Array, side: Array) -> tuple[float, float]:
        return float(raw[side > 0].mean()), float(raw[side < 0].mean())


@dataclass
class Fitted:
    task: str
    lines: list[Line]
    rows: list[Array]  # per line: the fitting trials' 50 ms bins, stacked
    side: list[Array]  # per line: the fitting trials' sides
    last: list[Array]  # per line: the fitting trials' last 100 ms
    units: int = 0
    extra: dict[str, Any] = field(default_factory=dict)


def collect(task: str, rs: Iterator[Run]) -> tuple[dict[str, Array], list[Array], dict[str, Array]]:
    feats: dict[str, list[Array]] = {"last": [], "rows": [], "win": []}
    resp: dict[str, list[Array]] = {}
    angles = []
    for r in rs:
        f = features(task, r)
        for k, got in feats.items():
            got.append(f[k])
        for k, v in response(task, r).items():
            resp.setdefault(k, []).append(v)
        angles.append(r.b.angle)
    angle = np.concatenate(angles)
    return ({k: np.concatenate(v) for k, v in feats.items()}, sides(task, angle),
            {k: np.concatenate(v) for k, v in resp.items()} | {"angle_true": angle})  # fmt: skip


def wait_positions(
    net: sn.LeakyRNN, task: str, seed: int, key: int, n: int, *, lines: list[Line],
    wait: int | None = None,
) -> tuple[list[Array], list[Array], Array, npt.NDArray[np.int64]]:  # fmt: skip
    """Each line's trials' positions in 50 ms bins from the stimulus's end, nan after the go cue,
    their sides, every trial's correctness and block."""
    bins = (L[task] if wait is None else wait) // BIN
    start = wait_start(task)
    pos: list[list[Array]] = [[] for _ in lines]
    sd: list[list[Array]] = [[] for _ in lines]
    correct = []
    for r in runs(net, task, seed, key, n, wait=wait):
        ss = sides(task, r.b.angle)
        correct.append(response(task, r)["correct"])
        m = r.h.shape[1]
        z = np.full((m, bins, r.h.shape[2]), np.nan)
        for i, g in enumerate(r.b.go):
            nb = min(bins, (g - start) // BIN)
            z[i, :nb] = r.h[start : start + nb * BIN, i].reshape(nb, BIN, -1).mean(axis=1)
        for p, line in enumerate(lines):
            pos[p].append(line.pos(z))
            sd[p].append(ss[p])
    return ([np.concatenate(p) for p in pos], [np.concatenate(s) for s in sd],
            np.concatenate(correct), block_of(n))  # fmt: skip


def side_mean(p: Array, on_side: Mask, ok: Mask) -> float:
    """A side's mean over its correct trials, or over all its trials where none is correct."""
    mine = on_side & ok
    return float(p[mine].mean()) if mine.any() else float(p[on_side].mean())


def fit_lines(net: sn.LeakyRNN, task: str, seed: int, n: int = N_SET) -> Fitted:
    """The lines on the fitting set, their scales, their correct trials' means and noise units."""
    feats, ss, resp = collect(task, runs(net, task, seed, KEYS["fit"], n))
    fitted = Fitted(task, [], [], [], [], units=net.units)
    for side in ss:
        idx = np.flatnonzero(side != 0)
        nb = LAST // BIN
        x = feats["rows"][idx].reshape(-1, net.units)
        y = np.repeat(side[idx], nb)
        w, b, alpha = fit_line(x, y, np.repeat(np.arange(idx.size), nb))
        raw = feats["last"][idx] @ w + b
        hi, lo = float(raw[side[idx] > 0].mean()), float(raw[side[idx] < 0].mean())
        line = Line(w, b, alpha, 0.5 * (hi + lo), hi - lo)
        p = line.pos(feats["last"][idx])
        ok = resp["correct"][idx].astype(bool)
        line.hi = side_mean(p, side[idx] > 0, ok)
        line.lo = side_mean(p, side[idx] < 0, ok)
        fitted.lines.append(line)
        fitted.rows.append(x)
        fitted.side.append(side[idx])
        fitted.last.append(feats["last"][idx])
    pos, sd, _, _ = wait_positions(net, task, seed, KEYS["fit"], n, lines=fitted.lines)
    for line, z, side in zip(fitted.lines, pos, sd, strict=True):
        spreads = []
        for sign in (1.0, -1.0):
            zz = z[side == sign]
            ok = np.isfinite(zz).sum(axis=0) >= 2
            spreads.append(np.nanstd(zz[:, ok], axis=0, ddof=1))
        line.noise = float(np.mean(np.concatenate(spreads)))
    fitted.extra["fit_share_correct"] = float(resp["correct"].mean())
    return fitted


# --- (a) the line -------------------------------------------------------------------------------


def told_share(pos: Array, side: Array, blocks: npt.NDArray[np.int64]) -> Array:
    """By block, the share of trials on their own side less one half, nan where not read."""
    right = np.where(np.isfinite(pos), (np.sign(pos) == side).astype(float), np.nan)
    return by_block(right, blocks) - 0.5


def read_line(net: sn.LeakyRNN, fitted: Fitted, seed: int, *, n: int = N_SET,
              deals: int = DEALS) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    feats, ss, _ = collect(task, runs(net, task, seed, KEYS["score"], n))
    blocks = block_of(n)
    out: dict[str, Any] = {"lines": []}
    for p, line in enumerate(fitted.lines):
        idx = np.flatnonzero(ss[p] != 0)
        side, bl = ss[p][idx], blocks[idx]
        last = told_share(line.pos(feats["last"][idx]), side, bl)
        win_pos = line.pos(feats["win"][idx])
        wins = np.array([np.nanmean(told_share(win_pos[:, j], side, bl))
                         for j in range(win_pos.shape[1])])  # fmt: skip
        x = fitted.rows[p]
        mx = x.mean(axis=0)
        u, s, vt = np.linalg.svd(x - mx, full_matrices=False)
        filt = s / (s**2 + line.alpha)
        rng = np.random.default_rng([sn.TRIAL_SEEDS[task] + seed, 900, p])
        nb = LAST // BIN
        d_last, d_win = np.empty(deals), np.empty((deals, win_pos.shape[1]))
        for d in range(deals):
            dealt = rng.permutation(fitted.side[p])
            y = np.repeat(dealt, nb)
            w = vt.T @ (filt * (u.T @ (y - y.mean())))
            b = float(y.mean() - mx @ w)
            raw = fitted.last[p] @ w + b
            hi, lo = raw[dealt > 0].mean(), raw[dealt < 0].mean()
            dl = Line(w, b, line.alpha, 0.5 * (hi + lo), hi - lo)
            d_last[d] = float(np.nanmean(told_share(dl.pos(feats["last"][idx]), side, bl)))
            dw = dl.pos(feats["win"][idx])
            d_win[d] = [np.nanmean(told_share(dw[:, j], side, bl)) for j in range(dw.shape[1])]
        mean, lo_, hi_ = t_interval(last)
        line_last = float(np.percentile(d_last, LEVEL))
        win_lines = np.nanpercentile(d_win, LEVEL, axis=0)
        late = slice(FROM_WINDOW, None)
        out["lines"].append({
            "pair": list(PAIRS[task][p]), "penalty": line.alpha, "noise_unit": line.noise,
            "last_share_less_half": mean, "last_interval": [lo_, hi_], "last_dealt_line": line_last,
            "windows": wins.tolist(), "window_dealt_lines": win_lines.tolist(),
            "last_passes": bool(lo_ >= FLOOR and mean > line_last),
            "windows_pass": bool(np.all(wins[late][np.isfinite(wins[late])]
                                        > win_lines[late][np.isfinite(wins[late])])),
        })  # fmt: skip
    out["passes"] = all(x["last_passes"] and x["windows_pass"] for x in out["lines"])
    return out


# --- (b) the return rate from wandering ---------------------------------------------------------


def table_for(bins: int, *, coarse: bool = False) -> ff.Table:
    """The forward model's table for ``bins`` 50 ms bins, or a small one for the tests."""
    if not coarse:
        return ff.Table.build(bins)
    root_k, log_s = np.linspace(0.0, 4.0, 5), np.linspace(np.log(0.15), np.log(5.0), 5)
    state = np.concatenate([np.linspace(0.01, 1.0, 8), np.linspace(1.15, 4.0, 6)])
    v = np.linspace(0.01, 1.2, 20)
    grid = np.empty((root_k.size, log_s.size, v.size, bins))
    for i, rk in enumerate(root_k):
        for j, ls in enumerate(log_s):
            var, unit = ff.curves(rk**2, float(np.exp(ls)), state, bins, 1.0 / bins)
            seen = var / unit[:, None] ** 2
            for b in range(bins):
                grid[i, j, :, b] = np.interp(v, seen[:, 0], seen[:, b])
    return ff.Table(bins, root_k, log_s, v, grid)


def b_parts(
    pos: list[Array], sd: list[Array], correct_by_line: list[Array], blocks_by_line: list[Array],
    *, lines: list[Line], which: tuple[int, ...],
) -> tuple[list[ff.Session], list[ff.Layout]]:  # fmt: skip
    parts, lay = [], []
    for p in which:
        z = (2 * pos[p] - lines[p].hi - lines[p].lo) / (lines[p].hi - lines[p].lo)
        for k in range(BLOCKS):
            mine = blocks_by_line[p] == k
            if not mine.any():
                continue
            zz = z[mine]
            keep = np.isfinite(zz).all(axis=1)
            side = sd[p][mine][keep].astype(np.int8)
            part = ff.session_part(f"block{k}", zz[keep], side, correct_by_line[p][mine][keep],
                                   np.zeros(int(keep.sum()), dtype=bool))  # fmt: skip
            if part is not None:
                parts.append(part)
                lay.append(ff.Layout(f"block{k}", 2 * int((side > 0).sum()),
                                     2 * int((side < 0).sum()), part.r2))  # fmt: skip
    return parts, lay


def quick_fit(table: ff.Table, parts: list[ff.Session]) -> tuple[float, float]:
    """k per second and s per root second of the pooled curve, with no resampling."""
    curve, _, weight = ff.pool(parts)
    raw = sum((p.raw for p in parts), np.zeros(curve.size)) / weight.sum()
    ks, ss, _ = table.fit(curve[None, :], 1.0 / raw**2)
    span = table.bins * BIN_S
    return float(ks[0] / span), float(ss[0] / np.sqrt(span))


def flat_s(table: ff.Table, parts: list[ff.Session]) -> float:
    """The s per root second that a fit with k held at zero gives."""
    curve, _, weight = ff.pool(parts)
    raw = sum((p.raw for p in parts), np.zeros(curve.size)) / weight.sum()
    g = table.at(np.array([curve[0]]))[0, 0]
    fine = np.linspace(table.log_s[0], table.log_s[-1], 2001)
    rows = np.array([np.interp(fine, table.log_s, g[:, b]) for b in range(g.shape[1])]).T
    err = ((rows - curve) ** 2 / raw**2).sum(axis=1)
    return float(np.exp(fine[err.argmin()]) / np.sqrt(table.bins * BIN_S))


def read_b(
    net: sn.LeakyRNN, fitted: Fitted, seed: int, *, mult: float = 1.0, n: int = N_SET,
    flat: int = 1000, recover: int = 100, resamples: int = 1000, coarse: bool = False,
) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    wait = round(mult * L[task])
    key = KEYS["b"] if mult == 1.0 else KEYS["b2"]
    pos, sd, correct, blocks = wait_positions(
        net, task, seed, key, n, lines=fitted.lines, wait=wait
    )
    corr = [correct[s != 0] for s in sd]
    bls = [blocks[s != 0] for s in sd]
    pos = [p[s != 0] for p, s in zip(pos, sd, strict=True)]
    sd = [s[s != 0] for s in sd]
    bins = wait // BIN
    table = table_for(bins, coarse=coarse)
    fits = {"together": tuple(range(len(fitted.lines)))}
    if len(fitted.lines) > 1:
        fits |= {f"{int(a)}/{int(b)}": (p,) for p, (a, b) in enumerate(PAIRS[task])}
    out: dict[str, Any] = {"wait_steps": wait, "bins": bins}
    base = sn.TRIAL_SEEDS[task] + seed
    for fi, (name, which) in enumerate(fits.items()):
        parts, lay = b_parts(pos, sd, corr, bls, lines=fitted.lines, which=which)
        if len(parts) < 2:
            out[name] = {"reading": "unreadable, under 2 blocks with correct trials on both sides"}
            continue
        f = ff.fit(table, parts, BIN_S, resamples, B_SEED)
        s_mid = flat_s(table, parts)
        rng = np.random.default_rng([base, 901, int(mult * 10), fi])
        lines_k = []
        for level in FLAT_LEVELS:
            plant = ff.Plant(0.0, level * s_mid, f.v0)
            ks = [quick_fit(table, ff.twin_sessions(lay, plant, bins, BIN_S, rng))[0]
                  for _ in range(flat)]  # fmt: skip
            lines_k.append(float(np.percentile(ks, LEVEL)))
        back = []
        for _ in range(recover):
            k2, s2 = quick_fit(table, ff.twin_sessions(lay, ff.Plant(f.k, f.s, f.v0), bins, BIN_S,
                                                       rng))  # fmt: skip
            ok_k = f.k > 0 and 1 / 1.5 <= k2 / f.k <= 1.5
            back.append(bool(ok_k and 1 / 1.5 <= s2 / f.s <= 1.5))
        share = float(np.mean(back))
        line_k = max(lines_k)
        out[name] = {"k": f.k, "k_ci": list(f.k_ci), "s_option_spacings": f.s / 2,
                     "s_ci_option_spacings": [x / 2 for x in f.s_ci], "v0": f.v0,
                     "misfit": f.misfit, "flat_s": s_mid, "flat_lines": lines_k,
                     "flat_line": line_k, "recovered": share,
                     "readable": bool(f.k > line_k and share >= 0.8),
                     "half_return_s_derived": float(math.log(2) / f.k) if f.k > 0 else None,
                     "curve": f.curve.tolist(), "model": f.model.tolist()}  # fmt: skip
    return out


# --- the push: (c), (d) and (f) -----------------------------------------------------------------


def push_units(units: int) -> npt.NDArray[np.int64]:
    return np.sort(np.random.default_rng(PUSH_UNITS_SEED).permutation(units)[: max(1, units // 10)])


def pulse_start(task: str) -> int:
    return wait_start(task) + L[task] // 2 - PUSH_STEPS // 2


def push_fn(task: str, fitted: Fitted, amp: float) -> Mod:
    chosen = push_units(fitted.units)
    dirs = []
    for line in fitted.lines:
        q = np.zeros(fitted.units)
        q[chosen] = line.w[chosen]
        dirs.append(q / max(float(np.linalg.norm(q)), 1e-12))
    s0 = pulse_start(task)

    def make(b: sn.Batch) -> torch.Tensor:
        out = np.zeros((b.u.shape[0], b.u.shape[1], fitted.units), dtype=np.float32)
        for p, side in enumerate(sides(task, b.angle)):
            mine = side != 0
            out[s0 : s0 + PUSH_STEPS, mine] = (amp * -side[mine, None] * dirs[p][None, :])[None]
        return torch.from_numpy(out)

    return make


def own_positions(task: str, fitted: Fitted, r: Run) -> tuple[Array, Array, Array]:
    """Each trial's position on its own line at every step, its side and its line's noise unit."""
    ss = sides(task, r.b.angle)
    pos = np.zeros(r.h.shape[:2])
    side, noise = np.zeros(r.h.shape[1]), np.ones(r.h.shape[1])
    for p, line in enumerate(fitted.lines):
        mine = ss[p] != 0
        pos[:, mine] = line.pos(r.h[:, mine])
        side[mine], noise[mine] = ss[p][mine], line.noise
    return pos, side, noise


def displacement(task: str, fitted: Fitted, net: sn.LeakyRNN, seed: int, *, amp: float, n: int,
                 base: list[Array]) -> float:  # fmt: skip
    """The mean displacement along the line at the pulse's end, away from the own side, in noise
    units, on the fitting push set."""
    at = pulse_start(task) + PUSH_STEPS
    vals = []
    for c, r in enumerate(runs(net, task, seed, KEYS["push_fit"], n, wait=L[task],
                               push=push_fn(task, fitted, amp))):  # fmt: skip
        pos, side, noise = own_positions(task, fitted, r)
        vals.append(-side * (pos[at] - base[c]) / noise)
    return float(np.mean(np.concatenate(vals)))


def calibrate(net: sn.LeakyRNN, fitted: Fitted, seed: int, n: int) -> list[float]:
    task = fitted.task
    at = pulse_start(task) + PUSH_STEPS
    base = [own_positions(task, fitted, r)[0][at]
            for r in runs(net, task, seed, KEYS["push_fit"], n, wait=L[task])]  # fmt: skip
    amps, lo = [], 0.0
    for target in PUSH_SIZES:
        hi = max(lo * 2, 1.0)
        for _ in range(30):
            if displacement(task, fitted, net, seed, amp=hi, n=n, base=base) >= target:
                break
            lo, hi = hi, hi * 2
        for _ in range(20):
            mid = 0.5 * (lo + hi)
            if displacement(task, fitted, net, seed, amp=mid, n=n, base=base) >= target:
                hi = mid
            else:
                lo = mid
        amps.append(hi)
        lo = hi
    return amps


def half_split(cells: npt.NDArray[np.int64], rng: np.random.Generator) -> Mask:
    second = np.zeros(cells.size, dtype=bool)
    for c in np.unique(cells):
        idx = np.flatnonzero(cells == c)
        second[idx[rng.permutation(idx.size)[1::2]]] = True
    return second


@dataclass
class PushBase:
    pos: list[Array]  # per chunk: time x trials, each trial on its own line
    side: Array
    line_of: npt.NDArray[np.int64]
    early_h: Array  # trials x units, the unpushed states over (c)'s window


def push_base(net: sn.LeakyRNN, fitted: Fitted, seed: int, n: int) -> PushBase:
    task = fitted.task
    s0 = pulse_start(task)
    pos, side, line_of, early = [], [], [], []
    for r in runs(net, task, seed, KEYS["push"], n, wait=L[task]):
        p, sd, _ = own_positions(task, fitted, r)
        pos.append(p)
        side.append(sd)
        line_of.append(np.argmax(np.abs(np.vstack(sides(task, r.b.angle))), axis=0))
        early.append(r.h[s0 + EARLY[0] : s0 + EARLY[1]].mean(axis=0))
    return PushBase(pos, np.concatenate(side), np.concatenate(line_of), np.vstack(early))


def pushed_shifts(net: sn.LeakyRNN, fitted: Fitted, seed: int, n: int, *, amp: float,
                  base: PushBase) -> tuple[Array, Array, Array, Array]:  # fmt: skip
    """Each trial's early and late shifts along its line away from its side in noise units, and
    its early shift in the states along the line and off it."""
    task = fitted.task
    s0 = pulse_start(task)
    dirs = [ln.w / np.linalg.norm(ln.w) for ln in fitted.lines]
    early, late, along, off = [], [], [], []
    at = 0
    for c, r in enumerate(runs(net, task, seed, KEYS["push"], n, wait=L[task],
                               push=push_fn(task, fitted, amp))):  # fmt: skip
        pos, sd, noise = own_positions(task, fitted, r)
        d = -sd * (pos - base.pos[c]) / noise
        early.append(d[s0 + EARLY[0] : s0 + EARLY[1]].mean(axis=0))
        late.append(np.array([d[g - WIN : g, i].mean() for i, g in enumerate(r.b.go)]))
        m = r.h.shape[1]
        dh = r.h[s0 + EARLY[0] : s0 + EARLY[1]].mean(axis=0) - base.early_h[at : at + m]
        u = np.vstack([dirs[p] for p in base.line_of[at : at + m]])
        a = (dh * u).sum(axis=1)
        along.append(a)
        off.append(dh - a[:, None] * u)
        at += m
    return np.concatenate(early), np.concatenate(late), np.concatenate(along), np.vstack(off)


def off_spread(fitted: Fitted, base: PushBase, cells: npt.NDArray[np.int64]) -> float:
    """The root of the total variance of the unpushed states off the line, within cells."""
    resid = base.early_h.astype(float).copy()
    for cc in np.unique(cells):
        resid[cells == cc] -= resid[cells == cc].mean(axis=0)
    dirs = [ln.w / np.linalg.norm(ln.w) for ln in fitted.lines]
    u = np.vstack([dirs[p] for p in base.line_of])
    resid -= (resid * u).sum(axis=1)[:, None] * u
    return float(np.sqrt((resid**2).sum(axis=1).mean()))


def condition(e: Array, la: Array, al: Array, o: Array, *, cells: npt.NDArray[np.int64],
              rng: np.random.Generator, spread: float) -> dict[str, Any]:  # fmt: skip
    """(c)'s size, the root mean product of the halves' shifts over the cells, and (f)'s."""
    second = half_split(cells, rng)
    prods, offs = [], []
    for cc in np.unique(cells):
        one, two = (cells == cc) & ~second, (cells == cc) & second
        prods.append(e[one].mean() * e[two].mean())
        offs.append(float(o[one].mean(axis=0) @ o[two].mean(axis=0)))
    size = float(np.sqrt(max(np.mean(prods), 0.0)))
    return {"c_size": size, "c_passes": bool(size >= GATE),
            "f_size": float(np.sqrt(max(float(np.mean(offs)), 0.0)) / spread),
            "off_over_along_raw": float(np.linalg.norm(o.mean(axis=0)))
            / max(abs(float(al.mean())), 1e-12),
            "share_left_mean": float(la.mean() / e.mean())}  # fmt: skip


def d_call(early: list[Array], late: list[Array], *, cells: npt.NDArray[np.int64],
           blocks: npt.NDArray[np.int64], rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    """(d): the share left at the go cue over the passing conditions' cells and blocks, the early
    shift of one half the instrument for the other, the interval leaving out a block at a time."""
    early_h, late_h, sess = [], [], []
    cell_b = cells * BLOCKS + blocks
    for e, la in zip(early, late, strict=True):
        second = half_split(cell_b, rng)
        for cb in np.unique(cell_b):
            one, two = (cell_b == cb) & ~second, (cell_b == cb) & second
            if one.any() and two.any():
                early_h.append([e[one].mean(), e[two].mean()])
                late_h.append([la[one].mean(), la[two].mean()])
                sess.append(cb % BLOCKS)
    est, hw = nudge.read_d(np.array(early_h)[None], np.array(late_h)[None], np.array(sess))
    share, half_w = float(est[0]), float(hw[0])
    lo, hi = share - half_w, share + half_w
    call = "returned" if hi < 0.5 else "carried" if lo > 0.5 else "cannot tell"
    return {"share_left": share, "interval": [lo, hi], "call": call}


def read_push(net: sn.LeakyRNN, fitted: Fitted, seed: int, *, n: int = N_SET,
              n_fit: int = FIT_PUSH_N) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    amps = calibrate(net, fitted, seed, n_fit)
    base = push_base(net, fitted, seed, n)
    cells = (base.line_of * 2 + (base.side > 0)).astype(np.int64)
    spread = off_spread(fitted, base, cells)
    rng = np.random.default_rng([sn.TRIAL_SEEDS[task] + seed, 902])
    conds, early_all, late_all = [], [], []
    for ai, amp in enumerate(amps):
        e, la, al, o = pushed_shifts(net, fitted, seed, n, amp=amp, base=base)
        conds.append({"noise_units": PUSH_SIZES[ai], "amplitude": amp}
                     | condition(e, la, al, o, cells=cells, rng=rng, spread=spread))  # fmt: skip
        early_all.append(e)
        late_all.append(la)
    passing = [i for i, c in enumerate(conds) if c["c_passes"]]
    out: dict[str, Any] = {"pulse_start_step": pulse_start(task), "conditions": conds,
                           "passing": len(passing)}  # fmt: skip
    out["d"] = (d_call([early_all[i] for i in passing], [late_all[i] for i in passing],
                       cells=cells, blocks=block_of(n), rng=rng)
                if passing else "cannot be judged")  # fmt: skip
    return out


def read_flip(net: sn.LeakyRNN, fitted: Fitted, seed: int, *, n: int = N_SET) -> dict[str, Any]:
    """The mouse's second sample of the other side, 100 ms at the wait's start, middle and end, at
    full strength on trials of full strength, as description."""
    task = fitted.task
    start = wait_start(task)
    times = {
        "start": start,
        "middle": start + L[task] // 2 - WIN // 2,
        "end": start + L[task] - WIN,
    }
    kw: dict[str, Any] = {"wait": L[task], "strength": FULL}
    base = [response(task, r)["correct"] for r in runs(net, task, seed, KEYS["flip"], n, **kw)]
    out: dict[str, Any] = {"share_correct_unpushed": float(np.concatenate(base).mean())}
    for name, t0 in times.items():
        got = [
            response(task, r)["correct"]
            for r in runs(net, task, seed, KEYS["flip"], n, edit=flip_edit(t0), **kw)
        ]
        out[name] = {"step": t0, "share_correct": float(np.concatenate(got).mean())}
    return out


def flip_edit(t0: int) -> Edit:
    def edit(b: sn.Batch) -> None:
        other = np.stack([-FULL * np.sin(b.angle), -FULL * np.cos(b.angle)], axis=1)
        b.u[t0 : t0 + WIN, :, 1:3] += torch.from_numpy(other.astype(np.float32))[None]

    return edit


# --- (e) position against choice ----------------------------------------------------------------


def centred(v: Array, cells: npt.NDArray[np.int64]) -> Array:
    out = v.astype(float).copy()
    for c in np.unique(cells):
        out[cells == c] -= out[cells == c].mean()
    return out


def slope_by_block(x: Array, y: Array, blocks: npt.NDArray[np.int64]) -> Array:
    return np.array([float(x[blocks == k] @ y[blocks == k]) / float(x[blocks == k] @ x[blocks == k])
                     if (blocks == k).any() and float(x[blocks == k] @ x[blocks == k]) > 0
                     else np.nan for k in range(BLOCKS)])  # fmt: skip


def lean(x: Array, y: Array, cells: npt.NDArray[np.int64], blocks: npt.NDArray[np.int64], *,
         rng: np.random.Generator, deals: int) -> dict[str, Any]:  # fmt: skip
    """The slope of y on x about their cells' means, by block, against deals of y within cells."""
    xc, yc = centred(x, cells), centred(y, cells)
    real = slope_by_block(xc, yc, blocks)
    dealt = np.empty(deals)
    for d in range(deals):
        yd = yc.copy()
        for c in np.unique(cells):
            idx = np.flatnonzero(cells == c)
            yd[idx] = yc[idx[rng.permutation(idx.size)]]
        dealt[d] = float(np.nanmean(slope_by_block(xc, yd, blocks)))
    mean, lo, hi = t_interval(real)
    line = float(np.percentile(dealt, LEVEL))
    return {"slope": mean, "interval": [lo, hi], "dealt_line": line,
            "passes": bool(lo > 0 and mean > line), "trials": int(x.size)}  # fmt: skip


def read_choice(net: sn.LeakyRNN, fitted: Fitted, seed: int, *, n: int = N_SET,
                n_fit: int = FIT_PUSH_N, deals: int = DEALS) -> dict[str, Any]:  # fmt: skip
    task = fitted.task
    rng = np.random.default_rng([sn.TRIAL_SEEDS[task] + seed, 903])
    if task == "mouse":
        line = fitted.lines[0]
        chosen, shares = [], {}
        for si, st in enumerate(WEAK):
            ok = np.concatenate([response(task, r)["correct"]
                                 for r in runs(net, task, seed, KEYS["weak_fit"] + si, n_fit,
                                               strength=st)])  # fmt: skip
            shares[str(st)] = float(ok.mean())
            if WEAK_RANGE[0] <= ok.mean() <= WEAK_RANGE[1]:
                chosen.append(si)
        out: dict[str, Any] = {"fit_share_correct_by_strength": shares,
                               "strengths": [WEAK[i] for i in chosen]}  # fmt: skip
        if not chosen:
            out["reading"] = "unreadable, no strength where choices vary"
            return out
        xs, ys, cs, bs = [], [], [], []
        for si in chosen:
            for r in runs(net, task, seed, KEYS["weak"] + si, n, strength=WEAK[si]):
                res, f = response(task, r), features(task, r)
                side = sides(task, r.b.angle)[0]
                xs.append(np.sign(line.pos(f["last"])))
                ys.append((np.cos(res["angle"]) > 0).astype(float))
                cs.append(si * 2 + (side > 0))
            bs.append(block_of(n))
        out |= lean(np.concatenate(xs), np.concatenate(ys), np.concatenate(cs).astype(np.int64),
                    np.concatenate(bs), rng=rng, deals=deals)  # fmt: skip
        return out
    xs, ys, cs, bs = [], [], [], []
    blocks_all = block_of(n)
    offset = 0
    for r in runs(net, task, seed, KEYS["score"], n):
        res, f = response(task, r), features(task, r)
        ss = sides(task, r.b.angle)
        for p, line in enumerate(fitted.lines):
            mine = np.flatnonzero(ss[p] != 0)
            first = np.deg2rad(PAIRS[task][p][0])
            xs.append(line.pos(f["last"][mine]))
            ys.append(res["v"][mine] @ np.array([np.sin(first), np.cos(first)]))
            cs.append(np.round(np.rad2deg(r.b.angle[mine])).astype(np.int64) % 360)
            bs.append(blocks_all[offset + mine])
        offset += r.z.shape[1]
    return lean(np.concatenate(xs), np.concatenate(ys), np.concatenate(cs), np.concatenate(bs),
                rng=rng, deals=deals)  # fmt: skip


# --- removal and no ceiling ---------------------------------------------------------------------


def silence_fn(task: str, units: npt.NDArray[np.int64], n_units: int) -> Mod:
    start = wait_start(task)

    def make(b: sn.Batch) -> torch.Tensor:
        out = np.ones((b.u.shape[0], b.u.shape[1], n_units), dtype=np.float32)
        for i, g in enumerate(b.go):
            out[start:g, i, units] = 0.0
        return torch.from_numpy(out)

    return make


def cost(task: str, intact: dict[str, Array], removed: dict[str, Array],
         blocks: npt.NDArray[np.int64]) -> dict[str, Any]:  # fmt: skip
    if task == "mouse":
        per = intact["correct"].astype(float) - removed["correct"].astype(float)
    else:
        per = np.rad2deg(np.abs(removed["err"]) - np.abs(intact["err"]))
    mean, lo, hi = t_interval(by_block(per, blocks))
    return {"cost": mean, "interval": [lo, hi], "above_zero": bool(lo > 0)}


def read_removal(net: sn.LeakyRNN, fitted: Fitted, seed: int, *, n: int = N_SET) -> dict[str, Any]:
    task = fitted.task
    blocks = block_of(n)

    def resp_all(silence: Mod | None) -> dict[str, Array]:
        got: dict[str, list[Array]] = {}
        for r in runs(net, task, seed, KEYS["remove"], n, silence=silence):
            for k, v in response(task, r).items():
                got.setdefault(k, []).append(v)
        return {k: np.concatenate(v) for k, v in got.items()}

    intact = resp_all(None)
    order = np.random.default_rng(REMOVE_SEED).permutation(fitted.units)
    weight = np.sqrt(sum(ln.w**2 for ln in fitted.lines))
    top = np.argsort(-weight)
    out: dict[str, Any] = {"share_correct_intact": float(intact["correct"].mean())}
    for share in REMOVE_SHARES:
        k = round(share * fitted.units)
        rnd = cost(task, intact, resp_all(silence_fn(task, order[:k], fitted.units)), blocks)
        big = cost(task, intact, resp_all(silence_fn(task, top[:k], fitted.units)), blocks)
        out[str(share)] = {"random": rnd, "largest_weights_description": big}
    out["passes"] = out["0.5"]["random"]["above_zero"]
    return out


def read_ceiling(net: sn.LeakyRNN, fitted: Fitted, seed: int, *, n: int = N_SET) -> dict[str, Any]:
    task = fitted.task
    blocks = block_of(n)
    waits = [round(m * L[task]) for m in CEILING]
    if task == "mouse":
        waits.append(MOUSE_EXTRA_WAIT)
    out: dict[str, Any] = {"waits_steps": waits}
    margins = {}
    for wi, wait in enumerate(waits):
        res: dict[str, list[Array]] = {}
        told = []
        for r in runs(net, task, seed, KEYS["ceiling"] + wi, n, wait=wait):
            for k, v in response(task, r).items():
                res.setdefault(k, []).append(v)
            f = features(task, r)
            ss = sides(task, r.b.angle)
            right = np.zeros(r.z.shape[1])
            for p, line in enumerate(fitted.lines):
                mine = ss[p] != 0
                right[mine] = np.sign(line.pos(f["last"][mine])) == ss[p][mine]
            told.append(right)
        rr = {k: np.concatenate(v) for k, v in res.items()}
        margins[wait] = by_block(rr["margin"], blocks)
        out[str(wait)] = {"margin": float(rr["margin"].mean()),
                          "share_correct": float(rr["correct"].mean()),
                          "line_told_right": float(np.concatenate(told).mean())}  # fmt: skip
    base, far = margins[waits[0]], margins[waits[3]]
    mean, lo, hi = t_interval(far / base)
    out["ratio_3L"] = {"mean": mean, "interval": [lo, hi]}
    out["passes"] = bool(far.mean() >= 0.5 * base.mean() and lo >= 0.5)
    return out


# --- one network --------------------------------------------------------------------------------


def load_net(task: str, seed: int) -> sn.LeakyRNN:
    net = sn.LeakyRNN(seed)
    net.load_state_dict(torch.load(sn.WEIGHTS / f"{task}_seed{seed}.pt", weights_only=True))
    net.sigma_rec = sn.sigma_for(task)
    return net


def read_all(net: sn.LeakyRNN, task: str, seed: int, **kw: Any) -> dict[str, Any]:
    """Every reading of spec section 6 on one network. ``kw`` sets smaller sizes for the tests."""
    n = kw.get("n", N_SET)
    deals = kw.get("deals", DEALS)
    fitted = fit_lines(net, task, seed, n)
    rec: dict[str, Any] = {"task": task, "seed": seed, "n": n, "deals": deals,
                           "fit_share_correct": fitted.extra["fit_share_correct"]}  # fmt: skip
    rec["a_line"] = read_line(net, fitted, seed, n=n, deals=deals)
    small = {k: kw[k] for k in ("flat", "recover", "resamples", "coarse") if k in kw}
    if kw.get("hold_b", False):
        rec["b"] = rec["b_2L"] = {"held": HELD_B}
    else:
        rec["b"] = read_b(net, fitted, seed, n=n, **small)
        rec["b_2L"] = read_b(net, fitted, seed, mult=2.0, n=n, **small)
    rec["push"] = read_push(net, fitted, seed, n=n, n_fit=kw.get("n_fit", FIT_PUSH_N))
    if task == "mouse":
        rec["flip_description"] = read_flip(net, fitted, seed, n=n)
    rec["choice"] = read_choice(net, fitted, seed, n=n, n_fit=kw.get("n_fit", FIT_PUSH_N),
                                deals=deals)  # fmt: skip
    rec["removal"] = read_removal(net, fitted, seed, n=n)
    rec["ceiling"] = read_ceiling(net, fitted, seed, n=n)
    return rec


def run_read(task: str, seed: str, *, hold_b: bool = False) -> int:
    rec = read_all(load_net(task, int(seed)), task, int(seed), hold_b=hold_b)
    sn.RECORDS.mkdir(parents=True, exist_ok=True)
    (sn.RECORDS / f"read_{task}_seed{seed}.json").write_text(json.dumps(rec, indent=1) + "\n",
                                                            encoding="utf-8")  # fmt: skip
    return 0


if __name__ == "__main__":
    held = sys.argv[4:] == ["without-b"]
    ok = len(sys.argv) == 4 or (len(sys.argv) == 5 and held)
    if ok and sys.argv[1] == "read" and sys.argv[2] in sn.TRIAL_SEEDS:
        raise SystemExit(run_read(sys.argv[2], sys.argv[3], hold_b=held))
    raise SystemExit(str(__doc__))
