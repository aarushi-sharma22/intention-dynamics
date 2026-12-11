"""Twins for the dark holding prediction (D-372, phase 2): a planted twin for every false-hit
threat in the threat table, each judged as a null under D-298 and D-300, and the power at K_HELD,
at half of it and along a sweep of k.

A dataset is 11 flies in the 11 flies' layout, 8 with two dark trials and 3 with one, the trials
708 volumes at 0.126 s except one trial of 826 volumes at 0.108 s (session 20160614c). Each twin
fly's sigma, R and unreadable share are drawn from the instrument the 11 flies share, D-273's 21
read power flies (`reports/bio/kim2017_scout/step4_flies.json`, R 20 to 318 square degrees,
unreadable 0.30 to 0.89), unless the arm's name ends in `_ve`, which draws from Kim 2017's 10
visual-environment flies (D-365, R 0 to 7). The bump moves on the circle by the arm's rule and is
read by the arm's instrument: the vector read (the phase plus Gaussian read error, unreadable at
random at the fly's share) or the wedge read (the bump's von Mises curve over 16 wedges with the
arm's distortions, Gaussian wedge noise set from R, the authors' population vector and the
amplitude floor by D-273's rule on the trial's own permuted amplitudes, so that dropping follows
the state). Then the fit on short lags and the test exactly as on the flies. Each arm's record is
reports/bio/fly_dark_holding/twin_{arm}.json.gz.

    python scripts/bio/fly_dark_holding_twins.py ARM [DATASETS]
"""

from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_dark_holding as dh
import fly_prediction as fp
import fly_prediction_twins as tw

REPO = fp.REPO
OUT = dh.OUT
SEED = 20261211
DT, VOL = 0.126, 708
ODD = (0.108, 826)  # session 20160614c
LAYOUT: list[list[tuple[float, int]]] = (
    [[(DT, VOL), (DT, VOL)]] * 7 + [[ODD, (DT, VOL)]] + [[(DT, VOL)]] * 3
)
CONTROL_LAYOUT: list[list[tuple[float, int]]] = [[(DT, 119)] * 10 for _ in range(10)]
# the positive control's shape: 10 flies, 10 dark trials of 15 s each (the arms ending _short)
KAPPA = tw.KAPPA
ANG = tw.ANG
K_HELD = dh.K_HELD
BAR_FAIL, BAR_CONS, RECAL = 0.10, 0.05, (0.09, 0.11)
HEIGHT_TAU_S, HEIGHT_LOG_SD = 2.0, 0.6
FAINT_SNR, FAINT_DWELL_S = 0.3, 1.0
VE_K = (0.206, 0.158, 0.242, 0.411, 0.077, 0.042, 0.232, 0.535, 0.225, 0.457)  # D-365 per fly

# The arms. "k" is the basin's rate toward the start place, 0 for free drift. The other keys plant
# one threat each and are documented beside the threat they answer in the protocol's table.
NULL_ARMS: dict[str, dict[str, Any]] = {
    "null": {},
    "null_wedge": {"wedges": True},
    "null_colour_t05": {"colour_v": 100.0, "colour_s": 0.5},
    "null_colour_t10": {"colour_v": 400.0, "colour_s": 1.0},
    "null_colour_t02": {"colour_v": 100.0, "colour_s": 0.25},
    "null_excursions": {"excursion_rate": 0.2, "excursion_deg": 60.0, "excursion_vol": 4},
    "null_baseline": {"wedges": True, "baseline": 0.3, "baseline_wedge": 0.5},
    "null_baseline_half": {"wedges": True, "baseline": 0.15, "baseline_wedge": 0.25},
    "null_gains": {"wedges": True, "gain_spread": 0.3},
    "null_floor_state": {"wedges": True, "far_faint_deg": 60.0},
    "null_speed_faint": {"wedges": True, "fast_faint_dps": 60.0},
    "null_bleach": {"wedges": True, "bleach_s": 300.0, "r_ramp": 3.0},
    "null_turning_fix": {"g": 1.0, "head": "fixation"},
    "null_turning_lag": {"g": 0.3, "head": "fixation", "couple_lag_v": 1},
    "null_turning_rotate": {"g": 1.0, "head": "rotate"},
    "null_bar": {"bar_pull": 1.0, "head": "fixation"},
    "null_bar_dim": {"bar_pull": 0.3, "head": "fixation", "g": 0.5},
    "null_rest_all": {"rest": "all", "rest_sigma": 2.0},
    "null_rest_bouts": {"rest": "bouts", "flight_s": 20.0, "rest_s": 10.0, "rest_sigma": 1.0},
    "null_rest_long": {"rest": "bouts", "flight_s": 30.0, "rest_s": 40.0, "rest_sigma": 1.0},
    "null_rest_first10": {"rest": "first", "rest_s": 10.0, "rest_sigma": 1.0},
    "null_rest_wedge": {
        "wedges": True,
        "rest": "bouts",
        "flight_s": 20.0,
        "rest_s": 10.0,
        "rest_sigma": 1.0,
        "rest_height": 0.5,
    },
    "null_afterglow_t10": {"wedges": True, "afterglow": 2.0, "afterglow_s": 1.02},
    "null_afterglow_t20": {"wedges": True, "afterglow": 2.0, "afterglow_s": 2.04},
    "null_gap_runs": {"gap_runs": 3, "gap_s": 5.0},
    "null_refrom": {"gap_runs": 3, "gap_s": 5.0, "refrom": True},
    "null_heavy": {"t_dof": 3.0},
    "null_drift": {"drift_dps": (5.0, 20.0)},
    "null_wrap": {"sigma_x": 4.0},
    "null_smooth": {"smooth_s": 1.0},
    "null_centre_walk3": {"k_centre": K_HELD, "centre_sigma": 3.0},
    "null_centre_walk6": {"k_centre": K_HELD, "centre_sigma": 6.0},
    "null_two_timescale": {"fast_v": 100.0, "fast_k": 2.0, "sigma_fixed": 7.5},
    "null_ve": {"source": "ve"},
    "null_baseline_ve": {"source": "ve", "wedges": True, "baseline": 0.3, "baseline_wedge": 0.5},
    "null_colour_t05_ve": {"source": "ve", "colour_v": 100.0, "colour_s": 0.5},
    "null_ve_short": {"source": "ve", "layout": "control"},
    "null_colour_t05_ve_short": {
        "source": "ve",
        "layout": "control",
        "colour_v": 100.0,
        "colour_s": 0.5,
    },
    "null_two_timescale_ve_short": {
        "source": "ve",
        "layout": "control",
        "fast_v": 100.0,
        "fast_k": 2.0,
        "sigma_fixed": 7.5,
    },
    "null_rest_bouts_ve": {
        "source": "ve",
        "rest": "bouts",
        "flight_s": 20.0,
        "rest_s": 10.0,
        "rest_sigma": 1.0,
    },
}
POWER_ARMS: dict[str, dict[str, Any]] = {
    "power_k229": {"k": K_HELD},
    "power_k229_wedge_ve": {"source": "ve", "wedges": True, "k": K_HELD},
    "power_k229_colour": {"k": K_HELD, "colour_v": 100.0, "colour_s": 0.5},
    "power_k229_colour_ve": {"source": "ve", "k": K_HELD, "colour_v": 100.0, "colour_s": 0.5},
    "power_k229_ve_short": {"source": "ve", "layout": "control", "k": K_HELD},
    "power_k229_colour_ve_short": {
        "source": "ve",
        "layout": "control",
        "k": K_HELD,
        "colour_v": 100.0,
        "colour_s": 0.5,
    },
    "power_k115": {"k": K_HELD / 2},
    "power_k050": {"k": 0.05},
    "power_k100": {"k": 0.10},
    "power_k150": {"k": 0.15},
    "power_k200": {"k": 0.20},
    "power_k500": {"k": 0.50},
    "power_k229_wedge": {"k": K_HELD, "wedges": True},
    "power_spread": {"k": K_HELD, "k_from_ve": True},
    "power_drift3": {"k": K_HELD, "drift_flies": 3, "drift_dps": (3.0, 10.0)},
    "power_bigR": {"k": K_HELD, "R_fixed": 300.0},
    "power_jumps": {"k": K_HELD, "jump_rate": 0.03},
    "power_smooth": {"k": K_HELD, "smooth_s": 1.0},
    "power_rest_bouts": {
        "k": K_HELD,
        "rest": "bouts",
        "flight_s": 20.0,
        "rest_s": 10.0,
        "rest_sigma": 1.0,
    },
    "power_k229_ve": {"k": K_HELD, "source": "ve"},
    "power_k115_ve": {"k": K_HELD / 2, "source": "ve"},
}
ARMS = {**{n: {"k": 0.0} | a for n, a in NULL_ARMS.items()}, **POWER_ARMS}
NULLS = tuple(NULL_ARMS)


def source_flies(which: str = "power") -> list[dict[str, float]]:
    if which == "ve":
        with gzip.open(REPO / "reports/bio/fly_prediction/dark_holding.json.gz") as fh:
            d = json.load(fh)
        return [
            {
                "fly": n,
                "sigma": f["fit"]["sigma"],
                "R": f["fit"]["R"],
                "unreadable": f["fit"]["unreadable"],
            }
            for n, f in sorted(d["flies"].items())
            if n.startswith("kim2017")
        ]
    d = json.loads((REPO / "reports/bio/kim2017_scout/step4_flies.json").read_text())
    return [
        {
            "fly": v["fly"],
            "sigma": v["sigma_used"],
            "R": v["R_used"],
            "unreadable": v["floor_shares"]["unstimulated"],
        }
        for k, v in sorted(d.items())
        if "power" in k
    ]


def ar1(n: int, tau_s: float, sd: float, dt: float, rng: np.random.Generator) -> np.ndarray:
    a = math.exp(-dt / tau_s) if tau_s > 0 else 0.0
    x = np.empty(n)
    x[0] = sd * rng.standard_normal()
    step = sd * math.sqrt(1 - a**2)
    for j in range(1, n):
        x[j] = a * x[j - 1] + step * rng.standard_normal()
    return x


def rest_state(arm: dict[str, Any], n: int, dt: float, rng: np.random.Generator) -> np.ndarray:
    """True where the fly rests: the whole trial, the first rest_s, or bouts with the given mean
    flight and rest durations (geometric dwell)."""
    kind = arm.get("rest")
    if kind is None:
        return np.zeros(n, dtype=bool)
    if kind == "all":
        return np.ones(n, dtype=bool)
    if kind == "first":
        out = np.zeros(n, dtype=bool)
        out[: int(arm["rest_s"] / dt)] = True
        return out
    p_stop, p_go = dt / arm["flight_s"], dt / arm["rest_s"]
    state = rng.random() < arm["rest_s"] / (arm["rest_s"] + arm["flight_s"])
    out = np.empty(n, dtype=bool)
    for j in range(n):
        out[j] = state
        r = rng.random()
        state = (r >= p_go) if state else (r < p_stop)
    return out


def heading(arm: dict[str, Any], n: int, dt: float, rng: np.random.Generator) -> np.ndarray:
    kind = arm.get("head")
    if kind is None:
        return np.zeros(n)
    if kind == "fixation":
        h = ar1(n, 3.0, 30.0, dt, rng)
        for a in np.arange(int(2.0 / dt), n, int(2.0 / dt)):
            h[a:] += rng.choice([-40.0, 40.0])
        return h
    if kind == "rotate":
        h = np.arange(n) * dt * 60.0 * rng.choice([-1.0, 1.0])
        for a in np.arange(int(2.0 / dt), n, int(2.0 / dt)):
            h[a:] += rng.choice([-40.0, 40.0])
        return h
    raise ValueError(kind)


def path(  # noqa: PLR0912
    arm: dict[str, Any],
    f: dict[str, float],
    n: int,
    dt: float,
    *,
    h: np.ndarray,
    rng: np.random.Generator,
    rest: np.ndarray | None = None,
) -> np.ndarray:
    """The bump's true place over the trial, from 0 at the start, by the arm's rule."""
    k = float(arm.get("k_fly", arm["k"]))
    sigma = float(arm.get("sigma_fixed", f["sigma"])) * float(arm.get("sigma_x", 1.0))
    if rest is None:
        rest = rest_state(arm, n, dt, rng)
    sig = np.where(rest, arm.get("rest_sigma", sigma), sigma)
    if "t_dof" in arm:
        nu = arm["t_dof"]
        xi = rng.standard_t(nu, n) * math.sqrt((nu - 2) / nu)
    else:
        xi = rng.standard_normal(n)
    v = 0.0
    if "drift_dps" in arm and arm.get("drift_this", True):
        lo, hi = arm["drift_dps"]
        v = rng.uniform(lo, hi) * rng.choice([-1.0, 1.0])
    centre = np.zeros(n)
    if "centre_sigma" in arm:
        centre = np.cumsum(rng.standard_normal(n) * arm["centre_sigma"] * math.sqrt(dt))
        k = arm["k_centre"]
    if "bar_pull" in arm:
        centre = -h + rng.uniform(-180, 180)
        k = arm["bar_pull"]
    z = np.zeros(n)
    for j in range(1, n):
        keep = math.exp(-k * dt)
        sd = sig[j] * math.sqrt((1 - keep**2) / (2 * k)) if k > 1e-9 else sig[j] * math.sqrt(dt)
        z[j] = centre[j] + (z[j - 1] - centre[j]) * keep + sd * xi[j] + v * dt
    if "fast_v" in arm:
        z = z + ar1(n, 1 / arm["fast_k"], math.sqrt(arm["fast_v"]), dt, rng)
    if "jump_rate" in arm:
        for j in np.flatnonzero(rng.random(n) < arm["jump_rate"] * dt):
            z[j:] += rng.uniform(-180, 180)
    if "smooth_s" in arm:
        a = math.exp(-dt / arm["smooth_s"])
        for j in range(1, n):
            z[j] = a * z[j - 1] + (1 - a) * z[j]
    if "gap_runs" in arm:
        m = int(arm["gap_s"] / dt)
        for a in np.sort(rng.integers(0, n - m, arm["gap_runs"])):
            if arm.get("refrom"):
                z[a + m :] += rng.uniform(-180, 180) - z[a + m] + z[a]
            z[a : a + m] = np.nan
    return z


def bump_of(arm: dict[str, Any], z: np.ndarray, h: np.ndarray) -> np.ndarray:
    g = float(arm.get("g", 0.0))
    if g == 0.0:
        return z
    if "couple_lag_v" in arm:
        lag = arm["couple_lag_v"]
        hl = np.concatenate([np.repeat(h[:1], lag), h[:-lag]]) if lag else h
        return z + g * hl
    return z + g * tw.lag_smooth(h[None])[0]


def vector_read(
    arm: dict[str, Any], bump: np.ndarray, f: dict[str, float], dt: float, rng: np.random.Generator
) -> np.ndarray:
    n = bump.size
    e = math.sqrt(f["R"]) * rng.standard_normal(n)
    if "colour_v" in arm:
        e = e + ar1(n, arm["colour_s"], math.sqrt(arm["colour_v"]), dt, rng)
    if "excursion_rate" in arm:
        for j in np.flatnonzero(rng.random(n) < arm["excursion_rate"] * dt):
            e[j : j + arm["excursion_vol"]] += rng.choice([-1.0, 1.0]) * arm["excursion_deg"]
    ph = np.asarray(fp.wrap(bump + e))
    ph[rng.random(n) < f["unreadable"]] = np.nan
    ph[~np.isfinite(bump)] = np.nan
    return ph


def faint(n: int, share: float, dt: float, rng: np.random.Generator) -> np.ndarray:
    u = min(max(share, 0.0), 0.95)
    p_back = dt / FAINT_DWELL_S
    p_go = p_back * u / (1 - u)
    state = rng.random() < u
    out = np.empty(n, dtype=bool)
    for j in range(n):
        out[j] = state
        r = rng.random()
        state = (r >= p_back) if state else (r < p_go)
    return out


def wedge_read(
    arm: dict[str, Any],
    bump: np.ndarray,
    f: dict[str, float],
    dt: float,
    *,
    rest: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """The wedge read with the arm's distortions, the floor by D-273's rule."""
    n = bump.size
    t = np.arange(n) * dt
    noise = tw.wedge_noise(f["R"])
    h = np.exp(ar1(n, HEIGHT_TAU_S, HEIGHT_LOG_SD, dt, rng) - HEIGHT_LOG_SD**2 / 2)
    h = np.where(faint(n, f["unreadable"], dt, rng), FAINT_SNR * noise, h)
    if "far_faint_deg" in arm:
        h = np.where(
            np.abs(np.asarray(fp.wrap(np.nan_to_num(bump)))) > arm["far_faint_deg"],
            FAINT_SNR * noise,
            h,
        )
    if "fast_faint_dps" in arm:
        speed = np.abs(np.gradient(np.nan_to_num(bump))) / dt
        h = np.where(speed > arm["fast_faint_dps"], FAINT_SNR * noise, h)
    if "rest_height" in arm:
        h = np.where(rest, h * arm["rest_height"], h)
    if "bleach_s" in arm:
        h = h * np.exp(-t / arm["bleach_s"])
    b = np.nan_to_num(bump)
    img = h[:, None] * np.exp(KAPPA * (np.cos(np.deg2rad(ANG - b[:, None])) - 1))
    img[~np.isfinite(bump)] = 0.0
    if "baseline" in arm:
        phi = rng.uniform(0, 360)
        base = arm["baseline"] * (1 + np.cos(np.deg2rad(ANG - phi))) / 2
        base[rng.integers(0, 16)] += arm["baseline_wedge"]
        img = img + base
    if "afterglow" in arm:
        w0 = rng.integers(0, 16)
        glow = arm["afterglow"] * np.exp(-t / arm["afterglow_s"])
        img = img + glow[:, None] * np.exp(KAPPA * (np.cos(np.deg2rad(ANG - ANG[w0])) - 1))
    if "gain_spread" in arm:
        img = img * rng.uniform(1 - arm["gain_spread"], 1 + arm["gain_spread"], 16)
    s = noise * np.ones(n)
    if "r_ramp" in arm:
        s = noise * np.sqrt(np.linspace(1.0, arm["r_ramp"], n))
    img = img + s[:, None] * rng.standard_normal(img.shape)
    return dh.phase_of(img, f"twin{rng.integers(0, 1 << 30)}")[0]


def dataset(
    arm: dict[str, Any], src: list[dict[str, float]], rng: np.random.Generator
) -> dict[str, Any]:
    per: dict[str, Any] = {}
    layout = CONTROL_LAYOUT if arm.get("layout") == "control" else LAYOUT
    picks = rng.integers(0, len(src), len(layout))
    drifting = set(rng.choice(len(layout), arm.get("drift_flies", 0), replace=False).tolist())
    for i, (pick, trials) in enumerate(zip(picks, layout, strict=True)):
        f = dict(src[pick])
        if "R_fixed" in arm:
            f["R"] = arm["R_fixed"]
        a = dict(arm)
        if a.get("k_from_ve"):
            a["k_fly"] = float(rng.choice(VE_K))
        if "drift_flies" in arm:
            a["drift_this"] = i in drifting
        darks = []
        for dt, n in trials:
            hd = heading(a, n, dt, rng)
            rest = rest_state(a, n, dt, rng)
            z = path(a, f, n, dt, h=hd, rng=rng, rest=rest)
            bump = bump_of(a, z, hd)
            if a.get("wedges"):
                phase = wedge_read(a, bump, f, dt, rest=rest, rng=rng)
            else:
                phase = vector_read(a, bump, f, dt, rng)
            darks.append({"phase": phase, "head": hd, "dt": dt, "flying": ~rest})
        per[f"fly{i}"] = dh.score_fly(darks, float(np.median([d["dt"] for d in darks])))
    t = dh.test(per)
    return {
        "test": t,
        "flies_scored": t["flies"],
        "blocks": float(np.median([p["blocks"] for p in per.values()])),
        "unreadable": float(np.median([p["fit"]["unreadable"] for p in per.values()])),
        "sigma_fit": float(np.nanmedian([p["fit"]["sigma"] for p in per.values()])),
        "R_fit": float(np.nanmedian([p["fit"]["R"] for p in per.values()])),
        "sigma_engine_fit": float(np.nanmedian([p["fit"]["sigma_engine"] for p in per.values()])),
        "R_engine_fit": float(np.nanmedian([p["fit"]["R_engine"] for p in per.values()])),
    }


def wilson(x: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    z = 1.959964
    p = x / n
    den = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def verdict(share: float, iv: tuple[float, float]) -> str:
    if iv[1] > BAR_FAIL:
        return "fails"
    if iv[1] < BAR_CONS:
        return "conservative"
    return "recalibrate" if RECAL[0] <= iv[1] <= RECAL[1] else "passes"


def summary(name: str, res: list[dict[str, Any]]) -> dict[str, Any]:
    ran = [r for r in res if r["test"]["run"]]
    hits = sum(1 for r in ran if r["test"]["hit"])
    share = hits / len(res) if res else 0.0
    iv = wilson(hits, len(res))
    out = {
        "datasets": len(res),
        "run": len(ran),
        "hit_share": share,
        "interval": list(iv),
        "flies_scored_median": float(np.median([r["flies_scored"] for r in res])),
        "blocks_median": float(np.median([r["blocks"] for r in res])),
        "unreadable_median": float(np.median([r["unreadable"] for r in res])),
        "sigma_fit_median": float(np.nanmedian([r["sigma_fit"] for r in res])),
        "R_fit_median": float(np.nanmedian([r["R_fit"] for r in res])),
        "sigma_engine_fit_median": float(np.nanmedian([r["sigma_engine_fit"] for r in res])),
        "R_engine_fit_median": float(np.nanmedian([r["R_engine_fit"] for r in res])),
        "mean_D_median": float(np.median([r["test"]["mean_D"] for r in ran])) if ran else None,
    }
    if name in NULLS:
        out["verdict_as_null"] = verdict(share, iv)
    return out


def run_arm(name: str, n: int) -> dict[str, Any]:
    arm = ARMS[name]
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    dirty = subprocess.run(
        [*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    src = source_flies(arm.get("source", "power"))
    rng = np.random.default_rng(
        [SEED, sum(ord(c) * (i + 1) for i, c in enumerate(name)), len(name)]
    )
    t0 = time.time()
    res = [dataset(arm, src, rng) for _ in range(n)]
    out = {
        "arm": name,
        "settings": {k: (list(v) if isinstance(v, tuple) else v) for k, v in arm.items()}
        | {
            "k_held": K_HELD,
            "source": arm.get("source", "power"),
            "layout": [
                [list(t) for t in fly]
                for fly in (CONTROL_LAYOUT if arm.get("layout") == "control" else LAYOUT)
            ],
        },
        "design": dh.design(),
        "null": name in NULLS,
        "summary": summary(name, res),
        "tests": [r["test"] for r in res],
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"twin_{name}.json.gz").write_bytes(
        gzip.compress((json.dumps(out, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print(name, json.dumps(out["summary"], default=float), "in", out["seconds"], "s", flush=True)
    return out


def main(argv: list[str]) -> int:
    n = int(argv[2]) if len(argv) > 2 else 1000
    for name in argv[1].split(","):
        run_arm(name, n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
