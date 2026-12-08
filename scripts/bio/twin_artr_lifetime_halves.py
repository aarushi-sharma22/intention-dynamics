"""D-330's twin check of the lifetime relation in zebrafish ARTR, read by halves, from published
numbers only.

Nothing is fetched and no data is read. The layout, the rates, the read error and the well are
D-327's (`twin_artr_lifetime.py`, whose docstring sets them out and whose functions this script
uses), with the two changes D-330 asks for.

First, the relation is planted at a strength f, the share of the spread of log switch rate between
recordings at one temperature that a recording's own noise carries, run at f = 1, 0.5 and 0.25 and
read as a share of the standard deviation. A recording's deviation from its temperature's log rate
is built from two independent draws of D-327's fish offset plus residual, d and e. Its switch rate
is its temperature's rate times exp(f d) from its noise and times exp(sqrt(1 - f^2) e) from a hidden
time scale, so the total spread is D-327's at every f. The noise part sets sigma from the bank as in
D-327. The hidden part is a time scale c that the data cannot show in a held state: the well runs c
times faster, kappa and sigma squared both scaled by c, which multiplies the switch rate by c and
leaves the distribution within a held state unchanged. The paper's mean-field model has such a
time, its microscopic time scale, which it does not publish. Every walker takes the same Euler step
in the well's own time, kappa dt = 0.2, the bank's step, and is read once a volume, a volume being
c kappa / (0.2 hz) of its steps by a running count, so the step cannot carry c into the read of a
held state. Two more strengths are run for information: f = 0.707, half the variance rather than
half the standard deviation, and f = 0, a control at which nothing is planted, so that the test
fires at its false alarm rate unless c leaks into the read of noise.

Second, each recording is read by halves. Its depth, half the distance between the two held states'
means, and its noise, the spread within held states less the read error's variance, are read from
its first half, and the noise is divided by the depth squared. Its lifetime, as the switch rate, is
read from its second half. Planted, the two halves are one continuous walk at the recording's own
sigma and c. Under each null the first half is the same and the second half is a fresh walk at
another recording's sigma with the recording's own c kept. Null within takes that sigma from a
recording at the same temperature, null across from any of the 32.

The test is D-327's within-temperature form alone: the rank correlation of the read noise against
the switch rate within each temperature, summed over the five, one-sided, its null over 5,000
permutations within each temperature, 1,000 planted and 1,000 null draws a check, the null judged by
D-298 and D-300. D-327's sensitivity runs are run at f = 0.5.

The rule, fixed by D-330 before this run: the set counts as able to test the relation only when the
half-strength plant reaches 80% power with a valid false alarm. Read here as: at f = 0.5 and the
default settings, a power of at least 80% and, against both nulls, a false alarm of at most 5% from
a null that does not fail D-298, a null D-298 calls conservative counting as valid. That is the
reading by which D-327's table judged the bars. The record also states whether the verdict would
change if a conservative null were not counted as valid.

Writes reports/bio/prediction_split/artr_lifetime_halves_twin.json.gz.

    caffeinate -i env -u VIRTUAL_ENV uv run python scripts/bio/twin_artr_lifetime_halves.py
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin_artr_lifetime as d327

from intention.bio.data.format import git_commit

ROOT = d327.ROOT
OUT = ROOT / "reports" / "bio" / "prediction_split" / "artr_lifetime_halves_twin.json.gz"
Arr = npt.NDArray[np.float64]
Ints = npt.NDArray[np.int64]

SALT = "twin ARTR halves D-330"
N, TEMP, FISH, HZ, DUR = d327.N, d327.TEMP, d327.FISH, d327.HZ, d327.DUR
KDT = 0.2  # every walker's Euler step in the well's own time, kappa dt, the bank's step
CHUNK, SPAN = 65536, 1.3  # walkers a chunk, and the widest ratio of steps within one
STRENGTHS = {"f 1": 1.0, "f 0.707": math.sqrt(0.5), "f 0.5": 0.5, "f 0.25": 0.25, "f 0": 0.0}
RULE_CONFIG = "f 0.5"
RULE = (
    "the set counts as able to test the relation only when the half-strength plant reaches 80% "
    "power with a valid false alarm (D-330)"
)
READING = (
    "at f = 0.5 and the default settings, power at least 80% and, against both nulls, a false "
    "alarm of at most 5% from a null that does not fail D-298, a conservative null counting as "
    "valid"
)
CONFIGS: dict[str, dict[str, float]] = {name: {"f": f} for name, f in STRENGTHS.items()}
CONFIGS.update({f"f 0.5 with {k}": {"f": 0.5, **v} for k, v in d327.CONFIGS.items() if v})


def rng(*parts: object) -> np.random.Generator:
    digest = hashlib.sha256("/".join(map(str, (SALT, *parts))).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big"))


def hold(
    buf: dict[str, Any],
    ib: Ints,
    kb: Ints,
    *,
    fb: npt.NDArray[np.bool_],
    sb: npt.NDArray[np.int8],
    xb: npt.NDArray[np.float32],
    half: Ints,
) -> None:
    """D-327's read of the spread within held states for the walkers ib read at frames kb: a
    sample is taken two volumes late, and dropped when a switch falls within two volumes of it."""
    bx, bs, bok, acc = buf["x"], buf["s"], buf["ok"], buf["acc"]
    sn = np.where(fb, 0, buf["since"][ib] + 1)
    take = bok[0, ib] & ~fb & (kb - 2 < half[ib])
    side = (bs[0, ib] > 0).astype(np.intp)
    old = bx[0, ib].astype(np.float64)
    acc[0, side, ib] += take
    acc[1, side, ib] += take * old
    acc[2, side, ib] += take * old**2
    bx[0, ib], bs[0, ib], bok[0, ib] = bx[1, ib], bs[1, ib], bok[1, ib] & ~fb
    bx[1, ib], bs[1, ib], bok[1, ib] = xb, sb, (sn > d327.GAP) & (sb != 0)
    buf["since"][ib] = sn


def walk(
    sig: Arr,
    spf: Arr,
    frames: Ints,
    half: Ints,
    rvar: Arr,
    *,
    kappa: float,
    g: np.random.Generator,
) -> dict[str, Arr]:
    """Walk the well in its own time, every walker with the step kappa dt = KDT, and read each one
    when its next volume falls due, a volume being spf of its own steps by a running count. Return
    each walker's switches before frame `half` and from it, and its count, sum and sum of squares
    within each held state over the frames before `half`, two volumes either side of a switch
    left out as in D-327."""
    w = sig.size
    x = np.where(g.random(w) < 0.5, -1.0, 1.0).astype(np.float32)
    s32 = (sig * math.sqrt(KDT / kappa)).astype(np.float32)
    rsd = np.sqrt(rvar).astype(np.float32)
    pull = np.float32(KDT / 2)
    state = np.sign(x).astype(np.int8)
    since = np.full(w, d327.GAP, dtype=np.int64)
    frame = np.zeros(w, dtype=np.int64)
    due = np.rint(spf).astype(np.int64)
    never = np.iinfo(np.int64).max
    buf: dict[str, Any] = {
        "x": np.zeros((2, w), dtype=np.float32),
        "s": np.zeros((2, w), dtype=np.int8),
        "ok": np.zeros((2, w), dtype=bool),
        "since": since,
        "acc": np.zeros((3, 2, w)),
    }
    sw = np.zeros((2, w))
    last = int(np.rint(frames * spf).max())
    d, e = np.empty(w, dtype=np.float32), np.empty(w, dtype=np.float32)
    for step in range(1, last + 1):
        np.multiply(x, x, out=d)
        d -= 1
        d *= x
        d *= -pull
        np.abs(d, out=e)
        e += 1
        d /= e
        g.standard_normal(dtype=np.float32, out=e)
        e *= s32
        d += e
        x += d
        i = np.flatnonzero(due == step)
        while i.size:
            k = frame[i]
            xr = x[i] + rsd[i] * g.standard_normal(i.size, dtype=np.float32)
            st = state[i]
            to_neg = (st >= 0) & (xr < -d327.THETA)
            to_pos = (st <= 0) & (xr > d327.THETA)
            flip = (to_neg & (st == 1)) | (to_pos & (st == -1))
            st = np.where(to_neg, -1, np.where(to_pos, 1, st)).astype(np.int8)
            sw[(k >= half[i]).astype(np.intp), i] += flip
            state[i] = st
            # the spread's read lags two volumes, so walkers stay in it to two past their half
            j = k < half[i] + 2
            if j.any():
                hold(buf, i[j], k[j], fb=flip[j], sb=st[j], xb=xr[j], half=half)
            frame[i] = k + 1
            nxt = np.rint((k + 2) * spf[i]).astype(np.int64)
            due[i] = np.where(k + 1 < frames[i], nxt, never)
            i = i[due[i] == step]
    acc = buf["acc"]
    return {"sw_first": sw[0], "sw_second": sw[1], "n": acc[0], "s": acc[1], "ss": acc[2]}


def noise_read(n: Arr, s: Arr, ss: Arr, rvar: Arr) -> tuple[Arr, Arr]:
    """Each walker's depth, half the distance between its held states' means, and its noise, the
    pooled spread within held states less the read error's variance, over the depth squared."""
    m = s / np.maximum(n, 1)
    var = np.where(n > 1, ss / np.maximum(n, 1) - m**2, 0.0)
    pooled = (n * var).sum(axis=0) / np.maximum(n.sum(axis=0), 1)
    both = (n[0] > 1) & (n[1] > 1)
    one = np.where(n[1] > 1, np.abs(m[1]), np.abs(m[0]))
    depth = np.where(both, (m[1] - m[0]) / 2, one)
    return depth, (pooled - rvar) / depth**2


def run_walkers(
    name: str,
    parts: dict[str, dict[str, Any]],
    *,
    kappa: float,
) -> dict[str, dict[str, Arr]]:
    """Walk every part's walkers in chunks of similar length and return each part's results."""
    keys = list(parts)
    cat = {f: np.concatenate([parts[k][f] for k in keys]) for f in ("sig", "spf", "frames", "half")}
    cat["rvar"] = np.concatenate([parts[k]["rvar"] for k in keys])
    sizes = [parts[k]["sig"].size for k in keys]
    steps = np.rint(cat["frames"] * cat["spf"])
    order = np.argsort(steps, kind="stable")
    out = {f: np.empty(steps.size) for f in ("sw_first", "sw_second")}
    for f in ("n", "s", "ss"):
        out[f] = np.empty((2, steps.size))
    a, chunk = 0, 0
    while a < order.size:
        b = a + 1
        while b < order.size and b - a < CHUNK and steps[order[b]] <= SPAN * steps[order[a]]:
            b += 1
        idx = order[a:b]
        got = walk(
            cat["sig"][idx],
            cat["spf"][idx],
            cat["frames"][idx].astype(np.int64),
            cat["half"][idx].astype(np.int64),
            cat["rvar"][idx],
            kappa=kappa,
            g=rng(name, "walk", chunk),
        )
        for f, v in got.items():
            out[f][..., idx] = v
        a, chunk = b, chunk + 1
    res: dict[str, dict[str, Arr]] = {}
    start = 0
    for k, size in zip(keys, sizes, strict=True):
        res[k] = {f: v[..., start : start + size] for f, v in out.items()}
        start += size
    return res


def run_config(
    name: str,
    over: dict[str, float],
    draws: int,
    banks: dict[float, tuple[Arr, Arr]],
) -> dict[str, Any]:
    c = {**d327.DEFAULT, **over}
    f = c["f"]
    started = time.time()
    grid, rates = banks[c["kappa"]]
    rvar = d327.read_var(c["p_on"], c["p_off"])
    r_sd = d327.residual_sd()
    g = rng(name, "draws")
    base = d327.temp_log_rate(c["neural_ratio"])
    fish_ids = np.unique(FISH)

    def deviation() -> Arr:
        u = dict(zip(fish_ids.tolist(), g.normal(0, c["fish_sd"], fish_ids.size), strict=True))
        return np.array([u[x] for x in FISH]) + g.normal(0, r_sd, N)

    sig, scale = np.empty((draws, N)), np.empty((draws, N))
    sig_within, sig_across = np.empty((draws, N)), np.empty((draws, N))
    clipped = 0
    for d in range(draws):
        d_noise, d_hidden = deviation(), deviation()
        s, out = d327.sigma_for(np.exp(base + f * d_noise), grid, rates)
        clipped += out
        sig[d] = s
        scale[d] = np.exp(math.sqrt(max(0.0, 1 - f * f)) * d_hidden)
        sig_within[d] = s[d327.within_temp_perm(g)]
        sig_across[d] = s[g.permutation(N)]
    frames = np.rint(DUR * HZ).astype(np.int64)
    first = frames // 2
    second = frames - first
    spf = scale * kappa_steps(c["kappa"]) / HZ
    tile = np.ones((draws, 1))
    parts = {
        "planted": {
            "sig": sig.ravel(),
            "spf": spf.ravel(),
            "frames": (tile * frames).ravel(),
            "half": (tile * first).ravel(),
            "rvar": (tile * rvar).ravel(),
        },
    }
    for key, sg in (("null within", sig_within), ("null across", sig_across)):
        parts[key] = {
            "sig": sg.ravel(),
            "spf": spf.ravel(),
            "frames": (tile * second).ravel(),
            "half": np.zeros(draws * N),
            "rvar": (tile * rvar).ravel(),
        }
    res = run_walkers(name, parts, kappa=c["kappa"])
    pl = res["planted"]
    depth, noise = noise_read(pl["n"], pl["s"], pl["ss"], (tile * rvar).ravel())
    noise, depth = noise.reshape(draws, N), depth.reshape(draws, N)
    t2 = second / HZ
    rate = {
        "planted": pl["sw_second"].reshape(draws, N) / t2,
        "null within": res["null within"]["sw_second"].reshape(draws, N) / t2,
        "null across": res["null across"]["sw_second"].reshape(draws, N) / t2,
    }
    bad = sum(int((~np.isfinite(v)).sum()) for v in (noise, *rate.values()))
    if bad:
        raise SystemExit(f"{name}: {bad} results are not finite")
    gp = rng(name, "perms")
    iw = d327.perm_within(gp)
    ps = {
        k: [d327.p_within(noise[d], rate[k][d], iw) for d in range(draws)]
        for k in ("planted", "null within", "null across")
    }
    checks = [
        d327.summarise(f"within, {null}", ps["planted"], ps[null])
        for null in ("null across", "null within")
    ]
    pairs = d327.fish_pairs()
    rp = rate["planted"]
    up = np.mean([[rp[d, b] > rp[d, a] for a, b in pairs] for d in range(draws)])
    persist = {
        int(t): float(np.median(1 / np.maximum(rp[:, t == TEMP], 1e-9))) for t in np.unique(TEMP)
    }

    def med_corr(a: Arr, b: Arr) -> float:
        return float(np.median([np.corrcoef(a[d], b[d])[0, 1] for d in range(draws)]))

    first_rate = pl["sw_first"].reshape(draws, N) / (first / HZ)
    return {
        "config": name,
        "settings": c,
        "residual_sd": r_sd,
        "rates_outside_bank": clipped,
        "walkers_read_more_than_once_a_step": int((spf < 1).sum()),
        "scale_c": {
            "p5": float(np.percentile(scale, 5)),
            "median": float(np.median(scale)),
            "p95": float(np.percentile(scale, 95)),
        },
        "realism": {
            "median_persistence_s_by_temperature_second_half": persist,
            "share_of_fish_pairs_faster_when_warmer": float(up),
            "median_depth_first_half": float(np.median(depth)),
            "median_corr_noise_with_planted_sigma2": med_corr(noise, sig**2),
            "median_corr_noise_with_log_c": med_corr(noise, np.log(scale)) if f < 1 else None,
            "median_corr_log_rate_halves": med_corr(
                np.log(np.maximum(first_rate, 1e-9)), np.log(np.maximum(rp, 1e-9))
            ),
        },
        "checks": checks,
        "seconds": round(time.time() - started, 1),
    }


def kappa_steps(kappa: float) -> float:
    """Euler steps a second of the well's own time."""
    return kappa / KDT


def verdict(configs: list[dict[str, Any]]) -> dict[str, Any] | None:
    rule = next((x for x in configs if x["config"] == RULE_CONFIG), None)
    if rule is None:
        return None
    able = all(ck["reaches_bars"] for ck in rule["checks"])
    strict = all(ck["reaches_bars"] and ck["null"] == "valid" for ck in rule["checks"])
    return {
        "rule": RULE,
        "reading": READING,
        "able_to_test": able,
        "able_if_a_conservative_null_did_not_count": strict,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--configs", default=",".join(CONFIGS))
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    started = time.time()
    names = a.configs.split(",")
    kappas = sorted({CONFIGS[n].get("kappa", d327.DEFAULT["kappa"]) for n in names})
    record: dict[str, Any] = {
        "decision": "D-330",
        "source": d327.SOURCE,
        "commit": git_commit(ROOT),
        "draws": a.draws,
        "permutations": d327.PERMS,
        "euler_kappa_dt": KDT,
        "configs": [],
    }
    with ProcessPoolExecutor(max_workers=3) as pool:
        banks = dict(zip(kappas, pool.map(d327.bank, kappas), strict=True))
        overs = [CONFIGS[n] for n in names]
        done = list(
            pool.map(run_config, names, overs, [a.draws] * len(names), [banks] * len(names))
        )
    for name, got in zip(names, done, strict=True):
        record["configs"].append(got)
        for ck in got["checks"]:
            print(
                f"{name:30s} {ck['check']:20s} power {ck['power']:.3f} fa {ck['false_alarm']:.3f}"
                f" {ck['null']} {'yes' if ck['reaches_bars'] else 'no'}",
                flush=True,
            )
        print(f"  realism {got['realism']} seconds {got['seconds']}", flush=True)
    record["verdict"] = verdict(record["configs"])
    print(f"verdict {record['verdict']}", flush=True)
    record["seconds"] = round(time.time() - started, 1)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(a.out, "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
