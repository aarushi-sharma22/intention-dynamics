"""The fly's ring-instrument toy (D-268, `docs/bio/fly_instrument_design.md` section 3): twins of
the Mussells Pires deposit's own recordings, the calibration, and the pooled grid.

Each twin keeps a real recording's skeleton: its frame clock, its stable stretches by the
authors' rule, its lights or jumps, and its bump's amplitude and baseline frame by frame. A truth
replaces only the goal's path, and the heading's where a claim needs it. The columns are drawn
around that path with the recording's own column noise, read by the population vector, and given
their own permutation floor. The calibration reads the deposit's columns for their noise and shape
only and tests nothing.

    python -I scripts/bio/fly_ring_toy.py calibrate EXTRACTED_SHARED_DATA
    python -I scripts/bio/fly_ring_toy.py pooled EXTRACTED_SHARED_DATA

Writes reports/bio/fly_ring_toy/.
"""

from __future__ import annotations

import json
import pickle
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import curve_fit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024 as inv
import scout_mussellspires2024_bouts as bt
import scout_mussellspires2024_step4 as s4

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "fly_ring_toy"
#: the twins' skeletons hold data derived from the deposit, so they live under the data root,
#: outside git, like the deposit itself
SKELETONS = Path(
    "/Users/aarushisharma/Programming/rp3-flat/data/processed/fly_ring_toy/skeletons.pkl"
)
SCOUT = s4.OUT
COL = np.arange(16) * 22.5 + 11.25
SIGMA = 11.5  # degrees per square root of a second, the unlit FC2 multi-lag sigma (D-266)
STEER_TAU, STEER_SD = 1.0, 28.0  # the heading's steering on the goal, from the heading curve
DATASETS, RESAMPLES, WORKERS = 100, 1000, 3
LAG_MAX_S = 39.4  # the longest lag read on the unlit curve, 5 flies (D-266, 4b)


def wrap(a: Any) -> Any:
    return s4.wrap(a)


def vm(theta: np.ndarray, kappa: float) -> np.ndarray:
    """The bump's profile over the columns at each phase in ``theta``, frames by columns."""
    d = np.deg2rad(COL[None, :] - np.asarray(theta, dtype=float)[:, None])
    return np.asarray(np.exp(kappa * (np.cos(d) - 1.0)))


# ------------------------------------------------------------------ the skeletons


def skeleton(row: dict[str, Any], root: Path, bouts: list[dict[str, Any]]) -> dict[str, Any]:
    g, rec = row["genotype"], row["recording"]
    folder = root / s4.FOLDER[g] / g
    im, abf = inv.table(folder / f"{rec}_im.h5"), inv.table(folder / f"{rec}_abf.h5")
    t = im["t"].astype(float)
    x = s4.dff(np.stack([im[f"fb_c1_roi_{j}_F"] for j in range(1, 17)], axis=1).astype(float))
    phase, amp = s4.pva(x)
    light = np.zeros(t.size, dtype=bool)
    lights = []
    if "stim_pos" in im:
        light = im["stim_pos"] != "inter-trial"
        share = np.stack([im[f"fb_roi_{j}_photostim"] for j in range(1, 17)], axis=1)
        site, _ = s4.pva(share.astype(float))
        for a, b in inv.runs(light):
            lights.append({"start": int(a), "end": int(b), "site": s4.cmean(site[a:b])})
    ta = abf["t"].astype(float)
    sid = abf["stimid"].astype(float)
    jumps = []
    for name, (lo, hi) in inv.JUMPS.items():
        for a, _ in inv.runs((sid > lo) & (sid < hi)):
            jumps.append({"onset": float(ta[a]), "sign": 1 if name == "+90" else -1})
    stretch = np.full(t.size, -1)
    for k, b in enumerate(bouts):
        stretch[(t > b["start_s"]) & (t < b["end_s"])] = k
    stable = stretch >= 0
    return {
        "set": s4.SET[g],
        "recording": rec,
        "fly": row["fly"],
        "t": t,
        "x": x,
        "phase": phase,
        "amp": amp,
        "light": light,
        "lights": lights,
        "jumps": sorted(jumps, key=lambda j: j["onset"]),
        "bouts": bouts,
        "stable": stable,
        "stretch": stretch,
        "dt": float(np.median(np.diff(t))),
        "excluded": after_lights(t, lights, light),
        "abf_t": ta,
        "forw": abf["forw"].astype(float),
        "side": abf["side"].astype(float),
    }


def after_lights(t: np.ndarray, lights: list[dict[str, Any]], light: np.ndarray) -> np.ndarray:
    """The frames the read error leaves out in the stimulation set, under a light and in the
    30 s after it, as the scout did (D-266, 4a)."""
    out = light.copy()
    dt = float(np.median(np.diff(t)))
    for li in lights:
        end = t[li["end"] - 1] + dt
        out |= (t >= t[li["start"]]) & (t < end + s4.AFTER_LIGHT_S)
    return out


def fit_shape(recs: list[dict[str, Any]], floor_of: dict[str, float]) -> float:
    """The bump's width, a von Mises concentration fitted to the fly's phase-aligned mean
    profile over its readable frames outside the lights."""
    rows = []
    for r in recs:
        ok = (~r["light"]) & (r["amp"] >= floor_of[r["recording"]])
        k = np.round((np.mod(r["phase"][ok], 360.0) - 11.25) / 22.5).astype(int) % 16
        xs = r["x"][ok]
        rows.append(np.stack([np.roll(xs[i], -k[i]) for i in range(xs.shape[0])]))
    prof = np.concatenate(rows).mean(axis=0)
    prof = np.roll(prof, 8)  # the peak at index 8, offsets -8 to 7 columns
    d = np.deg2rad((np.arange(16) - 8) * 22.5)

    def model(dd: np.ndarray, base: float, height: float, kappa: float) -> np.ndarray:
        return np.asarray(base + height * np.exp(kappa * (np.cos(dd) - 1.0)))

    (_, _, kappa), _ = curve_fit(model, d, prof, p0=[prof.min(), np.ptp(prof), 2.0], maxfev=20000)
    return float(abs(kappa))


def fit_course(r: dict[str, Any], kappa: float, smoothed: bool = True) -> dict[str, Any]:
    """Each frame's bump height and baseline by least squares at a time-smoothed phase, the
    five-frame centred circular mean of the read phase with each frame weighted by its amplitude
    (D-269), and each column's residual spread over the frames outside the lights."""
    if smoothed:
        z = r["amp"] * np.exp(1j * np.deg2rad(r["phase"]))
        at = np.rad2deg(np.angle(np.convolve(z, np.ones(5), mode="same")))
    else:  # the first calibration's fit, at each frame's own read phase
        at = r["phase"]
    v = vm(at, kappa)
    n = v.shape[0]
    a11, a12, a22 = 16.0, v.sum(axis=1), (v * v).sum(axis=1)
    b1, b2 = r["x"].sum(axis=1), (v * r["x"]).sum(axis=1)
    det = a11 * a22 - a12 * a12
    base = (a22 * b1 - a12 * b2) / det
    height = (a11 * b2 - a12 * b1) / det
    resid = r["x"] - base[:, None] - height[:, None] * v
    ok = ~r["light"]
    return {"base": base, "height": height, "noise": resid[ok].std(axis=0), "frames": n}


def floor_of(x: np.ndarray, light: np.ndarray, seed: int) -> tuple[float, np.ndarray]:
    rng = np.random.default_rng(seed)
    n = x.shape[0]
    perm = rng.permuted(np.tile(np.arange(16), (n, 1)), axis=1)
    _, null = s4.pva(np.take_along_axis(x, perm, axis=1))
    return float(np.percentile(null[~light], s4.FLOOR_Q)), null


def build(root: Path, smoothed: bool = True) -> dict[str, Any]:
    inventory = json.loads((SCOUT / "inventory.json").read_text())["recordings"]
    bouts = {
        r["recording"]: r["bouts"]
        for r in json.loads((SCOUT / "bouts.json").read_text())["recordings"]
    }
    recs = [
        skeleton(row, root, bouts[row["recording"]])
        for row in inventory
        if s4.SET[row["genotype"]] != "EPG"
    ]
    floors = {}
    for r in recs:
        floors[r["recording"]], _ = floor_of(r["x"], r["light"], s4.seed(r["recording"], "floor"))
    shapes = {}
    for key, group in groupby_fly(recs).items():
        shapes[key] = fit_shape(group, floors)
    for r in recs:
        r["kappa"] = shapes[(r["set"], r["fly"])]
        r.update(fit_course(r, r["kappa"], smoothed))
        r["floor_data"] = floors[r["recording"]]
        # the data's own readability mask, frame by frame, which the twins carry from D-271
        r["readable_data"] = (~r["light"]) & (r["amp"] >= r["floor_data"])
        del r["x"]
    return {"recordings": recs, "kappa": {f"{k[0]}|{k[1]}": v for k, v in shapes.items()}}


def groupby_fly(recs: list[dict[str, Any]]) -> dict[tuple[str, str], list[dict[str, Any]]]:
    out: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in recs:
        out[(r["set"], r["fly"])].append(r)
    return dict(out)


# ------------------------------------------------------------------ the paths


def ou_step(x: float, centre: float, tau: float, dt: float, rng: np.random.Generator) -> float:
    """One exact step of a pull toward ``centre`` at time constant ``tau`` on the circle, at the
    noise SIGMA, or a free step when ``tau`` is infinite."""
    if not np.isfinite(tau):
        return float(wrap(x + SIGMA * np.sqrt(dt) * rng.standard_normal()))
    e = np.exp(-dt / tau)
    sd = SIGMA * np.sqrt(tau / 2 * (1 - e * e))
    return float(wrap(centre + wrap(x - centre) * e + sd * rng.standard_normal()))


def steer(h: float, target: float, dt: float, rng: np.random.Generator) -> float:
    e = np.exp(-dt / STEER_TAU)
    sd = STEER_SD * np.sqrt(1 - e * e)
    return float(wrap(target + wrap(h - target) * e + sd * rng.standard_normal()))


def path_unlit(r: dict[str, Any], tau: float, g: float, rng: np.random.Generator) -> np.ndarray:
    """The goal's path on an unlit recording: a valley around the goal chosen at each stretch's
    start, a free drift between stretches, and at each jump a shift of g times the jump."""
    t = r["t"]
    theta = np.empty(t.size)
    theta[0] = rng.uniform(-180, 180)
    goal, inside = theta[0], False
    jump_at = {int(np.searchsorted(t, j["onset"])): j["sign"] for j in r["jumps"]}
    for k in range(1, t.size):
        dt = t[k] - t[k - 1]
        now = bool(r["stable"][k])
        if now and not inside:
            goal = theta[k - 1]
        inside = now
        theta[k] = ou_step(theta[k - 1], goal, tau if inside else np.inf, dt, rng)
        if k in jump_at and g:
            shift = g * 90.0 * jump_at[k]
            theta[k] = wrap(theta[k] + shift)
            goal = wrap(goal + shift)
    return theta


def path_lit(  # noqa: PLR0917  # the path's settings, positional as every caller passes them
    r: dict[str, Any], truth: str, tau: float, f: float, offset: float, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """The goal's path and the heading, in the world, on a stimulation recording. Under a light
    the phase is held at the site and the heading turns a fraction f of the way to the site's
    direction. After it the valley returns the phase to the pre-light goal, the reset pulls it to
    the heading, and the flat ring leaves it to drift."""
    t = r["t"]
    theta, head = np.empty(t.size), np.empty(t.size)
    theta[0] = rng.uniform(-180, 180)
    head[0] = wrap(theta[0] - offset)
    goal = theta[0]
    starts = {li["start"]: li for li in r["lights"]}
    lit, current = False, None
    for k in range(1, t.size):
        dt = t[k] - t[k - 1]
        if k in starts:
            current = starts[k]
            lit = True
            pre_head = head[k - 1]
            if truth != "valley":
                goal = theta[k - 1]
        if lit and current is not None and k >= current["end"]:
            lit = False
        if lit and current is not None:
            theta[k] = current["site"]
            target = wrap(pre_head + f * wrap(wrap(current["site"] - offset) - pre_head))
            head[k] = steer(head[k - 1], target, dt, rng)
            continue
        if truth == "valley":
            theta[k] = ou_step(theta[k - 1], goal, tau, dt, rng)
        elif truth == "reset":
            theta[k] = ou_step(theta[k - 1], wrap(head[k - 1] + offset), tau, dt, rng)
        else:
            theta[k] = ou_step(theta[k - 1], 0.0, np.inf, dt, rng)
        head[k] = steer(head[k - 1], wrap(theta[k] - offset), dt, rng)
    return theta, head


def heading_on(
    r: dict[str, Any], theta: np.ndarray, offset: float, rng: np.random.Generator
) -> np.ndarray:
    head = np.empty(theta.size)
    head[0] = wrap(theta[0] - offset)
    for k in range(1, theta.size):
        head[k] = steer(head[k - 1], wrap(theta[k] - offset), r["t"][k] - r["t"][k - 1], rng)
    return head


def stretches_from(r: dict[str, Any], head: np.ndarray) -> np.ndarray:
    """The selection control: the authors' rule on a path built from the recording's own
    forward and side velocity with the toy's heading as the bar's position."""
    unwrapped = np.rad2deg(np.unwrap(np.deg2rad(head)))
    xstim = -wrap(np.interp(r["abf_t"], r["t"], unwrapped))
    fake = {"t": r["abf_t"], "forw": r["forw"], "side": r["side"], "xstim": xstim}
    span = (float(r["t"][0]), float(r["t"][-1]))
    stable = np.zeros(r["t"].size, dtype=bool)
    for b in bt.bouts(fake, span):
        stable |= (r["t"] > b["start_s"]) & (r["t"] < b["end_s"])
    return stable


# ------------------------------------------------------------------ the read


def read(
    r: dict[str, Any], theta: np.ndarray, rng: np.random.Generator, seed: int
) -> dict[str, Any]:
    v = vm(theta, r["kappa"])
    noise = r["noise"] * r.get("noise_scale", 1.0)
    x = r["base"][:, None] + r["height"][:, None] * v + rng.standard_normal(v.shape) * noise
    phase, amp = s4.pva(x)
    if r.get("mask_from_data"):
        # D-271: the data's readability mask, frame by frame, in place of the twin's own floor
        return {"phase": phase, "amp": amp, "readable": r["readable_data"], "floor": float("nan")}
    fl, _ = floor_of(x, r["light"], seed)
    readable = (~r["light"]) & (amp >= fl)
    return {"phase": phase, "amp": amp, "readable": readable, "floor": fl}


# ------------------------------------------------------------------ the pooled rules


def runs_in(mask: np.ndarray, label: np.ndarray) -> list[np.ndarray]:
    return s4.runs_of(mask, label)


def curve(recs: list[dict[str, Any]], dt: float) -> tuple[np.ndarray, dict[str, dict[int, float]]]:
    top = round(60.0 / dt)
    lags = np.unique(np.round(np.logspace(0, np.log10(top), 28)).astype(int))
    per_fly: dict[str, dict[int, float]] = {}
    for fly, rr in s4.by_fly(recs).items():
        changes: dict[int, list[np.ndarray]] = {int(k): [] for k in lags}
        for r in rr:
            label = np.cumsum(np.concatenate([[0], np.diff(r["stable_used"].astype(int)) != 0]))
            for run in runs_in(r["readable"] & r["stable_used"], label):
                if run.size < 2:
                    continue
                p = r["phase"][run]
                p = p[0] + np.concatenate([[0.0], np.cumsum(wrap(np.diff(p)))])
                for k in lags:
                    if run.size > k:
                        changes[int(k)].append(p[k:] - p[:-k])
        per_fly[fly] = {
            k: float(np.concatenate(v).var(ddof=1))
            for k, v in changes.items()
            if v and sum(len(a) for a in v) > 1
        }
    return lags, per_fly


def saturating(lag: np.ndarray, base: float, c: float, tau: float) -> np.ndarray:
    return np.asarray(base + c * (1 - np.exp(-lag / tau)))


def fit_tau(x: np.ndarray, y: np.ndarray) -> float:
    try:
        (_, _, tau), _ = curve_fit(
            saturating,
            x,
            y,
            p0=[max(y[0], 1.0), max(np.ptp(y), 1.0), 4.0],
            bounds=([0, 0, 0.05], [np.inf, np.inf, 1000.0]),
            maxfev=5000,
        )
        return float(tau)
    except (RuntimeError, ValueError):
        return float("nan")


def claim3_unlit(recs: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    dt = float(np.median([np.median(np.diff(r["t"])) for r in recs]))
    lags, per_fly = curve(recs, dt)
    flies = [f for f in per_fly if per_fly[f]]
    secs = lags * dt
    use = secs <= LAG_MAX_S

    def tau_of(pick: list[str]) -> float:
        # a lag is read when at least 5 flies reach it, the scout's 4b rule
        med = []
        for k in lags[use]:
            v = [per_fly[f][int(k)] for f in pick if int(k) in per_fly[f]]
            med.append(np.median(v) if len(v) >= s4.MIN_FLIES else np.nan)
        y = np.array(med, dtype=float)
        ok = np.isfinite(y)
        return fit_tau(secs[use][ok], y[ok]) if ok.sum() >= 4 else float("nan")

    tau = tau_of(flies)
    boots = [tau_of(list(rng.choice(flies, len(flies)))) for _ in range(RESAMPLES)] if flies else []
    return {
        "tau": tau,
        "interval": np.nanpercentile(boots, [2.5, 97.5]).tolist() if boots else [np.nan, np.nan],
        "flies": len(flies),
    }


def decay_rows(recs: list[dict[str, Any]], frames: int) -> dict[str, list[np.ndarray]]:
    """Per fly, each light's distance of the phase from its pre-light goal at each frame of the
    gap after it, NaN where the frame is not readable."""
    out: dict[str, list[np.ndarray]] = defaultdict(list)
    for r in recs:
        t, ph, ok = r["t"], r["phase"], r["readable"]
        for li in r["lights"]:
            s, e = li["start"], li["end"]
            pre = s4.cmean(ph[ok & (t >= t[s] - s4.PRE_S) & (t < t[s])])
            if not np.isfinite(pre):
                continue
            seg = np.full(frames, np.nan)
            idx = np.arange(e, min(e + frames, t.size))
            d = np.abs(wrap(ph[idx] - pre))
            d[~ok[idx]] = np.nan
            seg[: idx.size] = d
            out[r["fly"]].append(seg)
    return out


def claim3_lit(recs: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    dt = float(np.median([np.median(np.diff(r["t"])) for r in recs]))
    frames = round(60.0 / dt)
    rows = decay_rows(recs, frames)
    flies = sorted(rows)
    tt = np.arange(frames) * dt

    def tau_of(pick: list[str]) -> float:
        stack = np.concatenate([np.stack(rows[f]) for f in pick])
        y = np.nanmean(stack, axis=0)
        ok = np.isfinite(y)
        if ok.sum() < 10:
            return float("nan")
        try:
            (_, _, tau), _ = curve_fit(
                lambda tt_, inf, d0, tau_: inf + (d0 - inf) * np.exp(-tt_ / tau_),
                tt[ok],
                y[ok],
                p0=[np.nanmean(y[-20:]), np.nanmean(y[:3]), 4.0],
                bounds=([0, 0, 0.05], [180, 180, 1000.0]),
                maxfev=5000,
            )
            return float(tau)
        except (RuntimeError, ValueError):
            return float("nan")

    tau = tau_of(flies)
    boots = [tau_of(list(rng.choice(flies, len(flies)))) for _ in range(RESAMPLES)] if flies else []
    return {
        "tau": tau,
        "interval": np.nanpercentile(boots, [2.5, 97.5]).tolist() if boots else [np.nan, np.nan],
        "flies": len(flies),
    }


def claim3_pass(u: dict[str, Any], s: dict[str, Any]) -> bool:
    a, b = u["interval"], s["interval"]
    ok = all(np.isfinite([u["tau"], s["tau"], *a, *b]))
    return bool(
        ok and u["tau"] < LAG_MAX_S and s["tau"] < LAG_MAX_S and a[0] <= b[1] and b[0] <= a[1]
    )


def offset_without(r: dict[str, Any], gap: np.ndarray) -> float:
    """The phase-to-heading offset, leaving out the gap under test and every lit frame."""
    keep = r["readable"].copy()
    keep[gap] = False
    return s4.cmean(wrap(r["phase"][keep] - r["head"][keep]))


def first_within(series: np.ndarray, target: float, band: float) -> int | None:
    hit = np.flatnonzero(np.abs(wrap(series - target)) <= band)
    return int(hit[0]) if hit.size else None


def five_mean_of(x: np.ndarray, ok: np.ndarray) -> np.ndarray:
    return s4.five_mean(x, ok)


def claim1_stat(
    recs: list[dict[str, Any]], band: float, rng: np.random.Generator
) -> dict[str, Any]:
    per_fly: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for r in recs:
        t, ph, ok = r["t"], r["phase"], r["readable"]
        sm = five_mean_of(ph, ok)
        for k, li in enumerate(r["lights"]):
            s, e = li["start"], li["end"]
            nxt = r["lights"][k + 1]["start"] if k + 1 < len(r["lights"]) else t.size
            gap = np.arange(e, nxt)
            pre_m = ok & (t >= t[s] - s4.PRE_S) & (t < t[s])
            pre = s4.cmean(ph[pre_m])
            if not np.isfinite(pre):
                continue
            off = offset_without(r, gap)
            head_col = wrap(r["head"] + off)
            pre_head = s4.cmean(head_col[(t >= t[s] - s4.PRE_S) & (t < t[s])])
            if abs(wrap(head_col[e - 1] - pre)) < s4.APART_DEG:
                continue
            hm = s4.five_mean(head_col, np.ones(t.size, dtype=bool))
            fp = first_within(sm[gap], pre, band)
            fh = first_within(hm[gap], pre_head, band)
            c = per_fly[r["fly"]]
            c[2] += 1
            if fp is not None and (fh is None or fp < fh):
                c[0] += 1
            elif fh is not None and (fp is None or fh < fp):
                c[1] += 1
    flies = sorted(per_fly)

    def stat(pick: list[str]) -> float:
        n = sum(per_fly[f][2] for f in pick)
        return (
            (sum(per_fly[f][0] for f in pick) - sum(per_fly[f][1] for f in pick)) / n
            if n
            else np.nan
        )

    value = stat(flies)
    boots = [stat(list(rng.choice(flies, len(flies)))) for _ in range(RESAMPLES)] if flies else []
    iv = np.nanpercentile(boots, [2.5, 97.5]).tolist() if boots else [np.nan, np.nan]
    return {
        "value": value,
        "interval": iv,
        "classed": sum(v[2] for v in per_fly.values()),
        "passes": bool(np.isfinite(iv[0]) and iv[0] > 0),
    }


def claim2_stat(recs: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    per_fly: dict[str, list[list[float]]] = defaultdict(lambda: [[], []])
    for r in recs:
        t, ph, ok = r["t"], r["phase"], r["readable"]
        onsets = [j["onset"] for j in r["jumps"]]
        for j in r["jumps"]:
            for which, at in ((0, j["onset"]), (1, j["onset"] - 30.0)):
                if which == 1 and any(at - 6 < o < at + 7 for o in onsets):
                    continue
                rel = t - at
                b, a = ok & (rel >= -1) & (rel < 0), ok & (rel >= 1) & (rel <= 2)
                if b.any() and a.any():
                    per_fly[r["fly"]][which].append(
                        j["sign"] * wrap(s4.cmean(ph[a]) - s4.cmean(ph[b]))
                    )
    flies = sorted(per_fly)

    def stat(pick: list[str]) -> float:
        jj = [x for f in pick for x in per_fly[f][0]]
        ss = [x for f in pick for x in per_fly[f][1]]
        return float(np.mean(jj) - np.mean(ss)) if jj and ss else np.nan

    value = stat(flies)
    boots = [stat(list(rng.choice(flies, len(flies)))) for _ in range(RESAMPLES)] if flies else []
    return {
        "value": value,
        "interval": np.nanpercentile(boots, [2.5, 97.5]).tolist() if boots else [np.nan, np.nan],
    }


# ------------------------------------------------------------------ the twins of one dataset


def half(
    recs: list[dict[str, Any]], rng: np.random.Generator, scale: float
) -> list[dict[str, Any]]:
    """The score half's flies, or ``scale`` times them drawn again from the same flies."""
    flies = sorted({r["fly"] for r in recs}, key=int)
    n = max(1, round(len(flies) / 2 * scale))
    pick = rng.choice(flies, n, replace=n > len(flies) // 2 * 2 or scale > 1)
    out = []
    for i, f in enumerate(pick):
        for r in recs:
            if r["fly"] == f:
                out.append(r | {"fly": str(i + 1), "source_fly": f})
    return out


def dataset(job: tuple[str, dict[str, Any], int, float]) -> dict[str, Any]:
    claim, cell, rep, scale = job
    sk = load_skeletons()
    rng = np.random.default_rng(
        s4.seed("fly ring toy", claim, json.dumps(cell, sort_keys=True), rep, scale)
    )
    if claim == "claim2":
        recs = half([r for r in sk if r["set"] == "FC2"], rng, scale)
        made = []
        for r in recs:
            theta = path_unlit(r, 4.0, cell["g"], rng)
            made.append(r | read(r, theta, rng, int(rng.integers(2**31))))
        st = claim2_stat(made, rng)
        return {"claim": claim, "cell": cell, "rep": rep, "scale": scale, **st}
    if claim == "claim1":
        recs = half([r for r in sk if r["set"] == "Chr"], rng, scale)
        made = []
        for r in recs:
            off = float(rng.uniform(-180, 180))
            theta, head = path_lit(r, cell["truth"], cell["tau"], cell["f"], off, rng)
            made.append(r | read(r, theta, rng, int(rng.integers(2**31))) | {"head": head})
        band = 1.96 * np.sqrt(CHR_R)
        st = claim1_stat(made, band, rng)
        return {"claim": claim, "cell": cell, "rep": rep, "scale": scale, **st}
    # claim 3, split by D-270: the plateau time constant on the unlit stretches alone
    tau = cell["tau"] if cell["truth"] == "valley" else np.inf
    unlit = half([r for r in sk if r["set"] == "FC2"], rng, scale)
    made = []
    for r in unlit:
        if cell["truth"] == "selection":
            theta = path_unlit(r | {"stable": np.zeros(r["t"].size, dtype=bool)}, np.inf, 0.0, rng)
            head = heading_on(r, theta, float(rng.uniform(-180, 180)), rng)
            used = stretches_from(r, head)
        else:
            theta = path_unlit(r, tau, 0.0, rng)
            used = r["stable"]
        made.append(r | read(r, theta, rng, int(rng.integers(2**31))) | {"stable_used": used})
    u = claim3_unlit(made, rng)
    return {
        "claim": claim,
        "cell": cell,
        "rep": rep,
        "scale": scale,
        "unlit": u,
        "passes": claim3_unlit_pass(u),
    }


def claim3_unlit_pass(u: dict[str, Any]) -> bool:
    """D-270: the plateau's time constant is fitted, and its 95% interval over resampled flies
    lies wholly below the longest lag read."""
    iv = u["interval"]
    return bool(np.isfinite([u["tau"], *iv]).all() and iv[1] < LAG_MAX_S)


_SK: list[dict[str, Any]] | None = None
CHR_R = 239.6  # the control flies' median R that 15 of 16 CsChrimson flies took (D-266, 4a)


def load_skeletons() -> list[dict[str, Any]]:
    global _SK  # noqa: PLW0603  # one load a worker
    if _SK is None:
        with SKELETONS.open("rb") as fh:
            _SK = pickle.load(fh)  # written by this script's own fc2 stage
    return _SK


# ------------------------------------------------------------------ the stages


#: D-269's targets and tolerances, written into the design before the run
TUNE_TARGET = {"FC2": 7.03, "control": 15.48, "Chr": 15.48}
CHECKS = {
    "floor_unlit_FC2": (0.341, 0.05),
    "floor_between_lights_Chr": (0.866, 0.05),
    "iqr_sqrtR_FC2": (1.14, (0.5, 2.0)),
    "iqr_sqrtR_control": (5.21, (0.5, 2.0)),
    "amplitude_within": (0.05, 0.8),
}
TUNE_REPS, CHECK_REPS, BISECTIONS = 3, 5, 14


def paths_for(recs: list[dict[str, Any]], key: str, reps: int) -> list[list[np.ndarray]]:
    """The calibration's goal paths, a valley at tau of 4 s, drawn once per run of the twins so
    that every noise scale reads the same paths."""
    out = []
    for rep in range(reps):
        rng = np.random.default_rng(s4.seed("fly ring toy", "paths", key, rep))
        run = []
        for r in recs:
            if r["set"] == "FC2":
                run.append(path_unlit(r, 4.0, 0.0, rng))
            else:
                run.append(path_lit(r, "valley", 4.0, 1.0, 0.0, rng)[0])
        out.append(run)
    return out


def twins(
    recs: list[dict[str, Any]], paths: list[np.ndarray], key: str, rep: int, scale: float
) -> list[dict[str, Any]]:
    made = []
    for r, theta in zip(recs, paths, strict=True):
        rng = np.random.default_rng(s4.seed("fly ring toy", "noise", key, rep, r["recording"]))
        made.append(
            r | read(r | {"noise_scale": scale}, theta, rng, s4.seed(r["recording"], key, rep))
        )
    return made


def per_fly_sqrt_r(made: list[dict[str, Any]], use: str) -> dict[str, float]:
    out = {}
    for fly, rr in s4.by_fly(made).items():
        m = s4.multi_lag(rr, use)
        if "R" in m and m["R"] > 0:
            out[fly] = float(np.sqrt(m["R"]))
    return out


def tune(recs: list[dict[str, Any]], target: float, key: str) -> dict[str, Any]:
    use = "all" if recs[0]["set"] == "FC2" else "outside"
    paths = paths_for(recs, key, TUNE_REPS)

    def level(scale: float) -> float:
        meds = []
        for rep in range(TUNE_REPS):
            got = per_fly_sqrt_r(twins(recs, paths[rep], key, rep, scale), use)
            meds.append(np.median(list(got.values())) if got else np.nan)
        return float(np.nanmedian(meds))

    lo, hi = 0.05, 2.0
    at_lo, at_hi = level(lo), level(hi)
    if not at_lo <= target <= at_hi:
        return {"scale": None, "bracket": [at_lo, at_hi], "target": target}
    for _ in range(BISECTIONS):
        mid = (lo + hi) / 2
        if level(mid) < target:
            lo = mid
        else:
            hi = mid
    scale = (lo + hi) / 2
    return {"scale": scale, "level": level(scale), "bracket": [at_lo, at_hi], "target": target}


def calibrate(root: Path) -> dict[str, Any]:  # noqa: PLR0912  # the second calibration as it ran
    built = build(root)
    recs = built["recordings"]
    sets = {name: [r for r in recs if r["set"] == name] for name in ("FC2", "control", "Chr")}
    tuned = {name: tune(sets[name], TUNE_TARGET[name], f"tune {name}") for name in sets}
    out: dict[str, Any] = {"kappa_per_fly": built["kappa"], "tuned": tuned}
    if any(v["scale"] is None for v in tuned.values()):
        out["accepted"] = False
        out["reason"] = "a set's target lies outside the noise scales searched"
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "calibration_second.json").write_text(
            json.dumps(out, indent=1) + "\n", encoding="utf-8"
        )
        return out
    for r in recs:
        r["noise_scale"] = tuned[r["set"]]["scale"]
    data = json.loads((SCOUT / "step4.json").read_text())["4a"]
    floor_fc2, floor_chr, iqr_fc2, iqr_ctl = [], [], [], []
    amp: dict[str, dict[str, list[float]]] = {n: defaultdict(list) for n in sets}
    for name, group in sets.items():
        paths = paths_for(group, f"check {name}", CHECK_REPS)
        for rep in range(CHECK_REPS):
            made = twins(group, paths[rep], f"check {name}", rep, tuned[name]["scale"])
            if name == "FC2":
                floor_fc2.append(np.median([((~m["readable"]) & ~m["light"]).mean() for m in made]))
                v = list(per_fly_sqrt_r(made, "all").values())
                iqr_fc2.append(float(np.subtract(*np.percentile(v, [75, 25]))))
            if name == "Chr":
                floor_chr.append(
                    np.median(
                        [((~m["readable"]) & ~m["light"]).sum() / (~m["light"]).sum() for m in made]
                    )
                )
            if name == "control":
                v = list(per_fly_sqrt_r(made, "outside").values())
                iqr_ctl.append(float(np.subtract(*np.percentile(v, [75, 25]))))
            for fly, rr in s4.by_fly(made).items():
                a = np.concatenate([m["amp"][m["stable"] & ~m["light"]] for m in rr])
                if a.size:
                    amp[name][fly].append(float(np.median(a)))
    checks: dict[str, Any] = {}
    target, tol = CHECKS["floor_unlit_FC2"]
    checks["floor_unlit_FC2"] = {
        "toy": float(np.median(floor_fc2)),
        "data": target,
        "passes": bool(abs(np.median(floor_fc2) - target) <= tol),
    }
    target, tol = CHECKS["floor_between_lights_Chr"]
    checks["floor_between_lights_Chr"] = {
        "toy": float(np.median(floor_chr)),
        "data": target,
        "passes": bool(abs(np.median(floor_chr) - target) <= tol),
    }
    for key, vals in (("iqr_sqrtR_FC2", iqr_fc2), ("iqr_sqrtR_control", iqr_ctl)):
        target, (lo, hi) = CHECKS[key]
        checks[key] = {
            "toy": float(np.median(vals)),
            "data": target,
            "passes": bool(lo * target <= np.median(vals) <= hi * target),
        }
    within, share = CHECKS["amplitude_within"]
    for name in sets:
        rows = {}
        for fly, d in data[name]["flies"].items():
            if d.get("amp_quartiles_stable") and fly in amp[name]:
                toy = float(np.median(amp[name][fly]))
                rows[fly] = {
                    "toy": toy,
                    "data": d["amp_quartiles_stable"][1],
                    "within": bool(abs(toy - d["amp_quartiles_stable"][1]) <= within),
                }
        frac = sum(v["within"] for v in rows.values()) / len(rows)
        checks[f"amplitude_{name}"] = {
            "flies": rows,
            "share_within": frac,
            "passes": bool(frac >= share),
        }
    out["checks"] = checks
    out["accepted"] = all(c["passes"] for c in checks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    SKELETONS.parent.mkdir(parents=True, exist_ok=True)
    with SKELETONS.open("wb") as fh:
        pickle.dump(recs, fh)
    (OUT / "calibration_second.json").write_text(
        json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8"
    )
    return out


def calibrate_first(root: Path) -> dict[str, Any]:
    """The first calibration of 25 November 2026 as it ran, the heights fitted at each frame's
    read phase and the noise unscaled, rerun only to regenerate its record, which the second
    calibration's record overwrote. Its seeds are the ones it ran with."""
    built = build(root, smoothed=False)
    recs = built["recordings"]
    rng = np.random.default_rng(s4.seed("fly ring toy", "calibration"))
    unlit = [r for r in recs if r["set"] == "FC2"]
    sq, below = [], []
    for rep in range(3):
        made = []
        for r in unlit:
            theta = path_unlit(r, 4.0, 0.0, rng)
            made.append(r | read(r, theta, rng, s4.seed(r["recording"], "cal", rep)))
        for _fly, rr in s4.by_fly(made).items():
            m = s4.multi_lag([x | {"excluded": np.zeros(x["t"].size, dtype=bool)} for x in rr])
            if "R" in m and m["R"] > 0:
                sq.append(np.sqrt(m["R"]))
        below += [float(((~x["readable"]) & ~x["light"]).mean()) for x in made]
    lit_below = []
    for r in [r for r in recs if r["set"] == "Chr"]:
        theta, _ = path_lit(r, "valley", 4.0, 1.0, 0.0, rng)
        x = r | read(r, theta, rng, s4.seed(r["recording"], "cal lit"))
        lit_below.append(float(((~x["readable"]) & ~x["light"]).sum() / (~x["light"]).sum()))
    out = {
        "run": "2026-11-25, the first calibration, rerun to regenerate this record",
        "kappa_per_fly": built["kappa"],
        "toy_sqrtR_median": float(np.median(sq)),
        "toy_unlit_below_floor_median": float(np.median(below)),
        "toy_between_lights_below_floor_median": float(np.median(lit_below)),
        "targets": {"sqrtR": 7.0, "floor_unlit": 0.34, "floor_between_lights": 0.87},
        "accepted": False,
    }
    (OUT / "calibration_first.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def fc2_checks(root: Path) -> dict[str, Any]:
    """D-269's checks on the unlit FC2 twins alone, at the noise scale the second calibration
    tuned, with that calibration's seeds, against the tolerances written before it ran."""
    second = json.loads((OUT / "calibration_second.json").read_text())
    scale = second["tuned"]["FC2"]["scale"]
    built = build(root)
    group = [r for r in built["recordings"] if r["set"] == "FC2"]
    for r in group:
        r["noise_scale"] = scale
    data = json.loads((SCOUT / "step4.json").read_text())["4a"]["FC2"]["flies"]
    paths = paths_for(group, "check FC2", CHECK_REPS)
    floors, iqrs = [], []
    amp: dict[str, list[float]] = defaultdict(list)
    for rep in range(CHECK_REPS):
        made = twins(group, paths[rep], "check FC2", rep, scale)
        floors.append(float(np.median([((~m["readable"]) & ~m["light"]).mean() for m in made])))
        v = list(per_fly_sqrt_r(made, "all").values())
        iqrs.append(float(np.subtract(*np.percentile(v, [75, 25]))))
        for fly, rr in s4.by_fly(made).items():
            a = np.concatenate([m["amp"][m["stable"] & ~m["light"]] for m in rr])
            if a.size:
                amp[fly].append(float(np.median(a)))
    target, tol = CHECKS["floor_unlit_FC2"]
    checks: dict[str, Any] = {
        "floor_unlit_FC2": {
            "toy": float(np.median(floors)),
            "data": target,
            "runs": floors,
            "passes": bool(abs(np.median(floors) - target) <= tol),
        }
    }
    target, (lo, hi) = CHECKS["iqr_sqrtR_FC2"]
    checks["iqr_sqrtR_FC2"] = {
        "toy": float(np.median(iqrs)),
        "data": target,
        "runs": iqrs,
        "passes": bool(lo * target <= np.median(iqrs) <= hi * target),
    }
    within, share = CHECKS["amplitude_within"]
    rows = {}
    for fly, d in data.items():
        if d.get("amp_quartiles_stable") and fly in amp:
            toy = float(np.median(amp[fly]))
            rows[fly] = {
                "toy": toy,
                "data": d["amp_quartiles_stable"][1],
                "within": bool(abs(toy - d["amp_quartiles_stable"][1]) <= within),
            }
    frac = sum(v["within"] for v in rows.values()) / len(rows)
    checks["amplitude_FC2"] = {"flies": rows, "share_within": frac, "passes": bool(frac >= share)}
    out = {
        "noise_scale": scale,
        "checks": checks,
        "accepted": all(c["passes"] for c in checks.values()),
    }
    (OUT / "fc2_checks.json").write_text(
        json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8"
    )
    if out["accepted"]:
        SKELETONS.parent.mkdir(parents=True, exist_ok=True)
        with SKELETONS.open("wb") as fh:
            pickle.dump(group, fh)
    return out


def fc2_mask_checks(root: Path) -> dict[str, Any]:
    """D-271's two checks, run once on the unlit FC2 twins carrying the data's readability mask, at
    the tuned noise scale, with the paths and seeds of D-270's checks so that only the mask
    differs, against the tolerances D-269 committed. The square root of R is reported beside."""
    second = json.loads((OUT / "calibration_second.json").read_text())
    scale = second["tuned"]["FC2"]["scale"]
    built = build(root)
    group = [r for r in built["recordings"] if r["set"] == "FC2"]
    for r in group:
        r["noise_scale"] = scale
        r["mask_from_data"] = True
    data = json.loads((SCOUT / "step4.json").read_text())["4a"]["FC2"]["flies"]
    paths = paths_for(group, "check FC2", CHECK_REPS)
    iqrs, medians = [], []
    amp: dict[str, list[float]] = defaultdict(list)
    for rep in range(CHECK_REPS):
        made = twins(group, paths[rep], "check FC2", rep, scale)
        v = list(per_fly_sqrt_r(made, "all").values())
        iqrs.append(float(np.subtract(*np.percentile(v, [75, 25]))))
        medians.append(float(np.median(v)))
        for fly, rr in s4.by_fly(made).items():
            a = np.concatenate([m["amp"][m["stable"] & ~m["light"]] for m in rr])
            if a.size:
                amp[fly].append(float(np.median(a)))
    target, (lo, hi) = CHECKS["iqr_sqrtR_FC2"]
    checks: dict[str, Any] = {
        "iqr_sqrtR_FC2": {
            "toy": float(np.median(iqrs)),
            "data": target,
            "runs": iqrs,
            "passes": bool(lo * target <= np.median(iqrs) <= hi * target),
        }
    }
    within, share = CHECKS["amplitude_within"]
    rows = {}
    for fly, d in data.items():
        if d.get("amp_quartiles_stable") and fly in amp:
            toy = float(np.median(amp[fly]))
            dv = d["amp_quartiles_stable"][1]
            rows[fly] = {"toy": toy, "data": dv, "within": bool(abs(toy - dv) <= within)}
    frac = sum(v["within"] for v in rows.values()) / len(rows)
    checks["amplitude_FC2"] = {"flies": rows, "share_within": frac, "passes": bool(frac >= share)}
    out = {
        "amendment": "D-271, the data's readability mask",
        "noise_scale": scale,
        "beside_sqrtR_median_per_fly": {
            "toy": float(np.median(medians)),
            "runs": medians,
            "data": 7.03,
        },
        "checks": checks,
        "accepted": all(c["passes"] for c in checks.values()),
    }
    (OUT / "fc2_mask_checks.json").write_text(
        json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8"
    )
    if out["accepted"]:
        SKELETONS.parent.mkdir(parents=True, exist_ok=True)
        with SKELETONS.open("wb") as fh:
            pickle.dump(group, fh)
    return out


CELLS: dict[str, list[dict[str, Any]]] = {
    # claim 1 is closed as not registrable on this dataset (D-270), so the grid holds claims 2 and 3
    "claim2": [{"g": g} for g in (0.0, 0.05, 0.1, 0.2, 0.3)],
    "claim3": [{"truth": "valley", "tau": tau} for tau in (2.0, 4.0, 8.0)]
    + [{"truth": "flat"}, {"truth": "selection"}],
}


def timing() -> dict[str, Any]:
    """One dataset of each kind, timed, for the compute estimate before the grid."""
    import time  # noqa: PLC0415

    out = {}
    for claim, cell in (
        ("claim2", {"g": 0.0}),
        ("claim3", {"truth": "valley", "tau": 4.0}),
        ("claim3", {"truth": "selection"}),
    ):
        t0 = time.perf_counter()
        dataset((claim, cell, -1, 1.0))
        out[f"{claim} {json.dumps(cell)}"] = time.perf_counter() - t0
    return out


def pooled(
    scales: tuple[float, ...] = (1.0,),
    only: dict[str, list[dict[str, Any]]] | None = None,
    name: str = "pooled_datasets.json",
) -> dict[str, Any]:
    checks = json.loads((OUT / "fc2_mask_checks.json").read_text())
    if not checks["accepted"]:
        raise SystemExit("the unlit FC2 twins' D-271 checks did not pass, so the grid does not run")
    cells = only or CELLS
    jobs = [
        (c, cell, rep, sc)
        for c, cl in cells.items()
        for cell in cl
        for sc in scales
        for rep in range(DATASETS)
    ]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        got = list(pool.map(dataset, jobs, chunksize=4))
    (OUT / name).write_text(json.dumps(got, default=float) + "\n", encoding="utf-8")
    return {"datasets": len(got)}


def main(argv: list[str]) -> int:
    stage = argv[1]
    if stage == "first":
        print(json.dumps(calibrate_first(Path(argv[2])), indent=1))
    elif stage == "calibrate":
        print(json.dumps(calibrate(Path(argv[2])), indent=1))
    elif stage == "fc2":
        print(json.dumps(fc2_checks(Path(argv[2])), indent=1))
    elif stage == "fc2_mask":
        print(json.dumps(fc2_mask_checks(Path(argv[2])), indent=1))
    elif stage == "time":
        print(json.dumps(timing(), indent=1))
    elif stage == "pooled":
        print(json.dumps(pooled(), indent=1))
    elif stage == "sizes3":
        # the power rule's sizes for claim 3, unpowered at the score half: its claim at the setting
        # nearest the scout's and both rivals, at twice and four times the score half's flies
        only = {
            "claim3": [{"truth": "valley", "tau": 4.0}, {"truth": "flat"}, {"truth": "selection"}]
        }
        print(json.dumps(pooled((2.0, 4.0), only, "pooled_sizes_claim3_datasets.json"), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
