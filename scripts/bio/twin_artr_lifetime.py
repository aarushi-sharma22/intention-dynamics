"""D-327's twin check of the lifetime relation in zebrafish ARTR, from published numbers only.

Nothing is fetched and no data is read. The recordings' layout is Wolf et al. 2023's (eLife
12:e79541, CC BY 4.0), Appendix 2 table 1, transcribed below: 32 recordings of 13 fish at 18, 22,
26, 30 and 33 degrees C, each with its fish, line, age, recorded neurons left and right, volume
rate and duration. The relation is D-319's lifetime relation in the fish's form: a recording's
noise, read from the order parameter's spread within a held state, predicts its switch rate,
tested by rank across recordings, one-sided, at D-319's bars, 80% power and 5% false alarm, the
null's false alarm judged by D-298.

The twin. Each recording is the order parameter x, the left minus right mean activity scaled so
that the two held states sit at plus and minus 1, moving in a fixed double well
V(x) = (kappa / 8)(x^2 - 1)^2 with noise sigma, dx = -V'(x) dt + sigma dW, and read once a volume
with read error from its recorded neurons. Each Euler step's drift d is tamed to d / (1 + |d|),
in the bank and the twins alike, so that no walker diverges at the top of the noise range, where
an untamed step did on the first run. Planted, each recording's switch rate comes from its
own sigma: its rate is drawn as below and its sigma is the one at which the well gives that rate,
from a bank simulated in the same well. The read takes the states by hysteresis at plus and minus
0.5, counts switches over the recording, and reads the spread within states, frames within two
volumes of a switch left out, less the read error's variance, which the read computes from the
neuron counts as a real read could.

The rates. A recording's log switch rate is its temperature's log rate, plus its fish's offset,
plus its own residual. The temperature's rate is the behavioural switch rate the paper gives, 0.1
per s at 18 degrees and 0.6 at 33, interpolated linearly in log rate between them (derived), and
taken as the neural rate. The paper reports the neural and behavioural rates agree with a slope of
0.81, and the sensitivity runs scale the neural rate by 0.81 and by 1/0.81. The residual's spread
is solved so that, of the 32 pairs of recordings of one fish at two temperatures, the warmer has
the higher rate in 87.5% on average, the paper's 28 of 32 (derived). The fish offset's spread is
not published: 0.25 in log rate, with 0 and 0.5 as sensitivity runs.

Not published and assumed, each with a sensitivity run: the well's relaxation rate kappa, 20 per s
(10 and 40), and the read error, from each neuron firing in a volume with probability 0.3 in the
held side and 0.02 in the other (0.15 and 0.02), over the recording's own neurons.

Two forms of the test, and two nulls, each null drawing the switches at a sigma other than the
recording's own:

- Pooled: the rank correlation of the read spread against the switch rate over all 32 recordings,
  its null over 5,000 permutations of the recordings' labels.
- Within temperature: the same correlation within each temperature, summed, its null over 5,000
  permutations of the labels within each temperature.
- Null across, D-319's form: each recording's switches come from the sigma of a recording drawn
  from all 32.
- Null within: each recording's switches come from the sigma of a recording at its own
  temperature, so the temperature still sets both the spread and the rate.

Each check is 1,000 planted and 1,000 null draws. Writes
reports/bio/prediction_split/artr_lifetime_twin.json.gz, compressed as the repo's run records are,
since the secret scan reads a full commit hash in plain JSON as a secret.

    caffeinate -i env -u VIRTUAL_ENV uv run python scripts/bio/twin_artr_lifetime.py [--draws N]
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.format import git_commit

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "bio" / "prediction_split" / "artr_lifetime_twin.json.gz"
Arr = npt.NDArray[np.float64]

SOURCE = "Wolf et al. 2023, eLife 12:e79541, CC BY 4.0"
#: Appendix 2 table 1: temperature (C), fish ID, line, age (dpf), NL, NR, volume rate (Hz),
#: duration (s), transcribed from the article's published table
LAYOUT = (
    (18, 12, "NucFast", 6, 146, 180, 5, 1200),
    (18, 13, "NucFast", 7, 37, 96, 8, 1200),
    (18, 14, "NucFast", 6, 179, 174, 8, 1200),
    (22, 2, "Nuc slow", 7, 177, 212, 3, 1106),
    (22, 3, "NucFast", 5, 152, 85, 3, 1812),
    (22, 5, "NucFast", 5, 158, 123, 5, 1500),
    (22, 6, "NucFast", 5, 98, 134, 5, 1500),
    (22, 7, "NucFast", 6, 122, 221, 5, 1500),
    (22, 11, "NucFast", 6, 295, 320, 5, 1200),
    (22, 13, "NucFast", 7, 37, 96, 8, 1200),
    (22, 14, "NucFast", 6, 179, 174, 8, 1200),
    (26, 2, "Nuc slow", 7, 177, 212, 3, 1812),
    (26, 3, "NucFast", 5, 152, 85, 3, 1812),
    (26, 4, "NucFast", 5, 110, 76, 3, 1812),
    (26, 5, "NucFast", 5, 158, 123, 5, 1500),
    (26, 6, "NucFast", 5, 98, 134, 5, 1500),
    (26, 7, "NucFast", 6, 122, 221, 5, 1500),
    (26, 11, "NucFast", 6, 295, 320, 5, 1200),
    (26, 13, "NucFast", 7, 37, 96, 8, 1200),
    (26, 14, "NucFast", 6, 179, 174, 8, 1200),
    (30, 2, "Nuc slow", 7, 177, 212, 3, 1812),
    (30, 4, "NucFast", 5, 110, 76, 3, 1812),
    (30, 5, "NucFast", 5, 158, 123, 5, 1500),
    (30, 6, "NucFast", 5, 98, 134, 5, 1500),
    (30, 7, "NucFast", 6, 122, 221, 5, 1500),
    (30, 13, "NucFast", 7, 37, 96, 8, 1200),
    (30, 14, "NucFast", 6, 179, 174, 8, 1200),
    (30, 15, "NucFast", 7, 202, 252, 8, 1200),
    (33, 14, "NucFast", 6, 179, 174, 8, 1200),
    (33, 15, "NucFast", 7, 202, 252, 8, 1200),
    (33, 16, "NucFast", 6, 127, 123, 7, 1200),
    (33, 17, "NucFast", 5, 62, 170, 10, 1200),
)
#: Appendix 2 table 2's effective sizes K left and right of each recording's mean-field model, in
#: LAYOUT's order, for the record only: the twin does not plant the mean-field model
K_LR = (
    (6.51, 8.03), (3.18, 8.27), (11.04, 10.74), (6.65, 7.96), (9.38, 5.24), (5.56, 4.33),
    (5.21, 7.12), (6.28, 11.39), (8.28, 8.98), (7.11, 18.46), (10.91, 10.60), (9.72, 11.64),
    (8.26, 4.61), (10.37, 7.16), (9.08, 7.06), (8.59, 11.75), (4.45, 8.06), (10.31, 11.18),
    (6.37, 16.55), (11.32, 11.01), (7.02, 8.41), (9.64, 6.66), (9.18, 7.15), (7.53, 10.30),
    (7.09, 12.84), (5.78, 15.00), (9.42, 9.15), (13.83, 17.26), (9.32, 9.06), (14.85, 18.52),
    (14.43, 13.97), (11.92, 32.69),
)  # fmt: skip
TEMP = np.array([r[0] for r in LAYOUT])
FISH = np.array([r[1] for r in LAYOUT])
NL = np.array([r[4] for r in LAYOUT], dtype=float)
NR = np.array([r[5] for r in LAYOUT], dtype=float)
HZ = np.array([r[6] for r in LAYOUT])
DUR = np.array([r[7] for r in LAYOUT], dtype=float)
N = len(LAYOUT)

#: the behavioural switch rate at the range's ends, per s (Figure 1H, text)
RATE_18, RATE_33 = 0.1, 0.6
PAIRS_UP = 28 / 32  # within-fish pairs whose warmer recording switches faster (text)
SALT = "twin ARTR D-327"
ALPHA, POWER_BAR, FA_BAR = 0.05, 0.80, 0.05
PERMS = 5000
THETA = 0.5  # the hysteresis bounds of the states, in units of the state's offset
GAP = 2  # volumes left out on each side of a switch in the spread's read
DEFAULT = {"kappa": 20.0, "fish_sd": 0.25, "neural_ratio": 1.0, "p_on": 0.3, "p_off": 0.02}
CONFIGS = {
    "default": {},
    "kappa 10": {"kappa": 10.0},
    "kappa 40": {"kappa": 40.0},
    "fish spread 0": {"fish_sd": 0.0},
    "fish spread 0.5": {"fish_sd": 0.5},
    "neural rate x 0.81": {"neural_ratio": 0.81},
    "neural rate / 0.81": {"neural_ratio": 1 / 0.81},
    "read p_on 0.15": {"p_on": 0.15},
}


def rng(*parts: object) -> np.random.Generator:
    digest = hashlib.sha256("/".join(map(str, (SALT, *parts))).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big"))


def wilson(k: int, n: int) -> tuple[float, float]:
    z, p = 1.959964, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, c - h), min(1.0, c + h))


def temp_log_rate(neural_ratio: float) -> Arr:
    """Each recording's temperature's log rate, linear in log rate between 18 and 33 degrees."""
    f = (TEMP - 18) / 15
    return np.log(RATE_18) + f * np.log(RATE_33 / RATE_18) + np.log(neural_ratio)


def fish_pairs() -> list[tuple[int, int]]:
    """Every pair of one fish's recordings, cooler first."""
    out = []
    for a in range(N):
        for b in range(N):
            if FISH[a] == FISH[b] and TEMP[a] < TEMP[b]:
                out.append((a, b))
    return out


def residual_sd() -> float:
    """The recording residual's spread at which the warmer of a fish's pairs switches faster in
    87.5% of the 32 pairs on average, by bisection (derived)."""
    pairs = fish_pairs()
    mu = temp_log_rate(1.0)
    gaps = np.array([mu[b] - mu[a] for a, b in pairs])
    phi = NormalDist().cdf
    lo, hi = 1e-3, 5.0
    for _ in range(80):
        mid = (lo + hi) / 2
        up = float(np.mean([phi(g / (math.sqrt(2) * mid)) for g in gaps]))
        lo, hi = (mid, hi) if up > PAIRS_UP else (lo, mid)
    return (lo + hi) / 2


def read_var(p_on: float, p_off: float) -> Arr:
    """Each recording's read error variance in the order parameter's units, from its neurons."""
    per = (p_on * (1 - p_on) + p_off * (1 - p_off)) * (1 / NL + 1 / NR) / 2
    return per / (p_on - p_off) ** 2


def substeps(hz: int, kappa: float) -> tuple[int, float]:
    """Euler steps a volume and their length, near 0.2 / kappa."""
    m = max(1, math.ceil((1 / hz) / (0.2 / kappa)))
    return m, (1 / hz) / m


def simulate(
    sig: Arr,
    hz: int,
    frames: npt.NDArray[np.int64],
    rvar: Arr,
    *,
    kappa: float,
    g: np.random.Generator,
) -> dict[str, Arr]:
    """Walk the well for walkers sharing one volume rate, each with its own sigma, number of
    volumes and read error, and return each one's switch count and spread within states."""
    m, dt = substeps(hz, kappa)
    w = sig.size
    x = np.where(g.random(w) < 0.5, -1.0, 1.0).astype(np.float32)
    s32 = (sig * math.sqrt(dt)).astype(np.float32)
    rsd = np.sqrt(rvar).astype(np.float32)
    half_k = np.float32(kappa / 2 * dt)
    state = np.sign(x).astype(np.int8)
    switches = np.zeros(w, dtype=np.int64)
    since = np.full(w, GAP, dtype=np.int64)
    buf_x = np.zeros((2, w), dtype=np.float32)
    buf_s = np.zeros((2, w), dtype=np.int8)
    buf_ok = np.zeros((2, w), dtype=bool)
    acc = {k: np.zeros((2, w)) for k in ("n", "s", "ss")}
    for f in range(int(frames.max())):
        for _ in range(m):
            drift = -half_k * x * (x * x - 1)
            x += drift / (1 + np.abs(drift)) + s32 * g.standard_normal(w, dtype=np.float32)
        live = f < frames
        xr = x + rsd * g.standard_normal(w, dtype=np.float32)
        to_neg = (state >= 0) & (xr < -THETA)
        to_pos = (state <= 0) & (xr > THETA)
        flip = ((to_neg & (state == 1)) | (to_pos & (state == -1))) & live
        state = np.where(to_neg, -1, np.where(to_pos, 1, state)).astype(np.int8)
        switches += flip
        since = np.where(flip, 0, since + 1)
        buf_ok[:, flip] = False
        old_ok, old_x, old_s = buf_ok[0], buf_x[0], buf_s[0]
        for k, side in ((0, -1), (1, 1)):
            take = old_ok & (old_s == side)
            acc["n"][k] += take
            acc["s"][k] += np.where(take, old_x, 0.0)
            acc["ss"][k] += np.where(take, old_x.astype(np.float64) ** 2, 0.0)
        buf_x[0], buf_s[0], buf_ok[0] = buf_x[1], buf_s[1], buf_ok[1]
        buf_x[1], buf_s[1] = xr, state
        buf_ok[1] = live & (since > GAP) & (state != 0)
    n = acc["n"]
    var = np.where(n > 1, acc["ss"] / np.maximum(n, 1) - (acc["s"] / np.maximum(n, 1)) ** 2, 0.0)
    pooled = (n * var).sum(axis=0) / np.maximum(n.sum(axis=0), 1)
    return {"switches": switches.astype(float), "spread": pooled - rvar, "frames": n.sum(axis=0)}


def bank(kappa: float, seconds: float = 20000.0) -> tuple[Arr, Arr]:
    """The switch rate of the well against sigma, simulated at 5 volumes a s with no read error."""
    grid = np.geomspace(0.3, 6.0, 48) * math.sqrt(kappa / 20)
    frames = np.full(grid.size, int(seconds * 5), dtype=np.int64)
    got = simulate(grid, 5, frames, np.zeros(grid.size), kappa=kappa, g=rng("bank", kappa))
    return grid, got["switches"] / seconds


def sigma_for(rate: Arr, grid: Arr, rates: Arr) -> tuple[Arr, int]:
    """The sigma at which the bank gives each rate, by log interpolation, and how many fell
    outside the bank and were held at its end."""
    ok = rates > 0
    lr, lg = np.log(rates[ok]), np.log(grid[ok])
    order = np.argsort(lr)
    lr, lg = lr[order], lg[order]
    out = (np.log(rate) < lr[0]) | (np.log(rate) > lr[-1])
    return np.exp(np.interp(np.log(rate), lr, lg)), int(out.sum())


def ranks(x: Arr) -> Arr:
    return np.argsort(np.argsort(x, kind="stable"), kind="stable").astype(float)


def strata_ranks(x: Arr) -> Arr:
    out = np.empty(N)
    for t in np.unique(TEMP):
        i = np.flatnonzero(t == TEMP)
        r = ranks(x[i])
        out[i] = r - r.mean()
    return out


def perm_pooled(g: np.random.Generator) -> npt.NDArray[np.int64]:
    return np.stack([g.permutation(N) for _ in range(PERMS)])


def perm_within(g: np.random.Generator) -> npt.NDArray[np.int64]:
    idx = np.tile(np.arange(N), (PERMS, 1))
    for t in np.unique(TEMP):
        i = np.flatnonzero(t == TEMP)
        for row in idx:
            row[i] = i[g.permutation(i.size)]
    return idx


def p_pooled(x: Arr, y: Arr, idx: npt.NDArray[np.int64]) -> float:
    rx, ry = ranks(x), ranks(y)
    rx -= rx.mean()
    ry -= ry.mean()
    return float(np.mean(ry[idx] @ rx >= rx @ ry - 1e-9))


def p_within(x: Arr, y: Arr, idx: npt.NDArray[np.int64]) -> float:
    rx, ry = strata_ranks(x), strata_ranks(y)
    return float(np.mean(ry[idx] @ rx >= rx @ ry - 1e-9))


def summarise(name: str, planted: list[float], null: list[float]) -> dict[str, Any]:
    kp = sum(p <= ALPHA for p in planted)
    kn = sum(p <= ALPHA for p in null)
    power, fa = kp / len(planted), kn / len(null)
    fa_ci = wilson(kn, len(null))
    state = "fails D-298" if fa_ci[1] > 0.10 else "conservative" if fa_ci[1] < 0.05 else "valid"
    return {
        "check": name,
        "draws": len(planted),
        "power": power,
        "power_interval": wilson(kp, len(planted)),
        "false_alarm": fa,
        "false_alarm_interval": fa_ci,
        "null": state,
        "d300_recalibrate": 0.09 <= fa_ci[1] <= 0.11,
        "reaches_bars": power >= POWER_BAR and fa <= FA_BAR and state != "fails D-298",
    }


def within_temp_perm(g: np.random.Generator) -> npt.NDArray[np.int64]:
    out = np.arange(N)
    for t in np.unique(TEMP):
        i = np.flatnonzero(t == TEMP)
        out[i] = i[g.permutation(i.size)]
    return out


def run_config(name: str, over: dict[str, float], draws: int) -> dict[str, Any]:
    c = {**DEFAULT, **over}
    started = time.time()
    grid, rates = bank(c["kappa"])
    rvar = read_var(c["p_on"], c["p_off"])
    r_sd = residual_sd()
    g = rng(name, "draws")
    base = temp_log_rate(c["neural_ratio"])
    fish_ids = np.unique(FISH)
    sig = np.empty((draws, N))
    sig_n1 = np.empty((draws, N))
    sig_n2 = np.empty((draws, N))
    clipped = 0
    for d in range(draws):
        u = dict(zip(fish_ids.tolist(), g.normal(0, c["fish_sd"], fish_ids.size), strict=True))
        rate = np.exp(base + np.array([u[f] for f in FISH]) + g.normal(0, r_sd, N))
        s, out = sigma_for(rate, grid, rates)
        clipped += out
        sig[d] = s
        sig_n1[d] = s[g.permutation(N)]
        sig_n2[d] = s[within_temp_perm(g)]
    # walk every recording three times a draw: its own sigma, and each null's drawn sigma
    res = {k: np.empty((draws, N)) for k in ("sw", "sw1", "sw2", "spread")}
    for hz in np.unique(HZ):
        cols = np.flatnonzero(hz == HZ)
        k = cols.size
        sg = np.concatenate([sig[:, cols], sig_n1[:, cols], sig_n2[:, cols]], axis=1).ravel()
        frames = np.tile(np.concatenate([(DUR[cols] * hz).astype(np.int64)] * 3), draws)
        rv = np.tile(np.concatenate([rvar[cols]] * 3), draws)
        got = simulate(sg, int(hz), frames, rv, kappa=c["kappa"], g=rng(name, "walk", int(hz)))
        sw = got["switches"].reshape(draws, 3 * k)
        sp = got["spread"].reshape(draws, 3 * k)
        res["sw"][:, cols], res["sw1"][:, cols], res["sw2"][:, cols] = np.split(sw, 3, axis=1)
        res["spread"][:, cols] = sp[:, :k]
    bad = sum(int((~np.isfinite(v)).sum()) for v in res.values())
    if bad:
        raise SystemExit(f"{name}: {bad} results are not finite")
    rate_own = res["sw"] / DUR
    gp = rng(name, "perms")
    ip, iw = perm_pooled(gp), perm_within(gp)
    ps: dict[str, list[float]] = defaultdict(list)
    for d in range(draws):
        x = res["spread"][d]
        for form, fn, idx in (("pooled", p_pooled, ip), ("within", p_within, iw)):
            ps[f"{form} planted"].append(fn(x, rate_own[d], idx))
            ps[f"{form} null across"].append(fn(x, res["sw1"][d] / DUR, idx))
            ps[f"{form} null within"].append(fn(x, res["sw2"][d] / DUR, idx))
    checks = [
        summarise(f"{form}, {null}", ps[f"{form} planted"], ps[f"{form} {null}"])
        for form in ("pooled", "within")
        for null in ("null across", "null within")
    ]
    pairs = fish_pairs()
    up = np.mean([[rate_own[d, b] > rate_own[d, a] for a, b in pairs] for d in range(draws)])
    persist = {
        int(t): float(np.median(1 / np.maximum(rate_own[:, t == TEMP], 1e-9)))
        for t in np.unique(TEMP)
    }
    corr = np.median([np.corrcoef(res["spread"][d], sig[d] ** 2)[0, 1] for d in range(draws)])
    return {
        "config": name,
        "settings": c,
        "residual_sd": r_sd,
        "read_sd": {"min": float(np.sqrt(rvar.min())), "max": float(np.sqrt(rvar.max()))},
        "sigma_planted": {
            "median": float(np.median(sig)),
            "p5": float(np.percentile(sig, 5)),
            "p95": float(np.percentile(sig, 95)),
        },
        "rates_outside_bank": clipped,
        "bank_rate_range": [float(rates[rates > 0].min()), float(rates.max())],
        "realism": {
            "median_persistence_s_by_temperature": persist,
            "share_of_fish_pairs_faster_when_warmer": float(up),
            "median_corr_read_spread_with_planted_sigma2": float(corr),
        },
        "checks": checks,
        "seconds": round(time.time() - started, 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--configs", default=",".join(CONFIGS))
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    started = time.time()
    record: dict[str, Any] = {
        "decision": "D-327",
        "source": SOURCE,
        "commit": git_commit(ROOT),
        "draws": a.draws,
        "permutations": PERMS,
        "layout": [
            dict(zip(("temp", "fish", "line", "age", "nl", "nr", "hz", "duration"), r, strict=True))
            for r in LAYOUT
        ],
        "k_effective_median_by_temperature": {
            int(t): float(np.median(np.array(K_LR)[t == TEMP])) for t in np.unique(TEMP)
        },
        "configs": [],
    }
    names = a.configs.split(",")
    with ProcessPoolExecutor(max_workers=3) as pool:
        overs = [CONFIGS[n] for n in names]
        done = list(pool.map(run_config, names, overs, [a.draws] * len(names)))
    for name, got in zip(names, done, strict=True):
        record["configs"].append(got)
        for ck in got["checks"]:
            print(
                f"{name:22s} {ck['check']:22s} power {ck['power']:.3f} fa {ck['false_alarm']:.3f}"
                f" {ck['null']} {'yes' if ck['reaches_bars'] else 'no'}",
                flush=True,
            )
        print(f"  realism {got['realism']} seconds {got['seconds']}", flush=True)
    record["seconds"] = round(time.time() - started, 1)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(a.out, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
